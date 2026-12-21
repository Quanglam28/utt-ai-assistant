"""Truy vấn và quy tắc áp dụng. Phiên bản đã phát hành luôn được giữ để tra lịch sử."""

import json
import re
from datetime import date, datetime, timezone
from hashlib import sha256
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import text
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh

from . import tep

PART = "SUA_DOI_MOT_PHAN"
FIX = "DINH_CHINH_PDF"
NEW = "THEM_MOI"
FULL = "THAY_THE_TOAN_BO"


def today():
    return datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()


def rows(db, sql, **params):
    return db.execute(text(sql), params).mappings()


def require(ok, msg, status=409):
    if not ok:
        raise HTTPException(status, msg)


def lock(db, shared=False):
    # Cùng một khóa cho cả phiên bản mới, bản đích và thao tác chuyển chỉ mục.
    db.execute(
        text(
            "SELECT pg_advisory_xact_lock_shared(807712)"
            if shared
            else "SELECT pg_advisory_xact_lock(807712)"
        )
    )


def _digest_default(obj):
    if isinstance(obj, datetime):
        if obj.tzinfo is not None and obj.utcoffset() is not None:
            obj = obj.astimezone(timezone.utc)
        return obj.isoformat()
    if isinstance(obj, date):
        return obj.isoformat()
    return str(obj)


def digest(value):
    return sha256(
        json.dumps(value, sort_keys=True, default=_digest_default, ensure_ascii=False).encode()
    ).hexdigest()


DOC = """
SELECT p.*,t.so_hieu,t.tai_lieu_goc_id,f.sha256,f.kich_thuoc_bytes,f.duong_dan_luu,
 f.ten_tep_goc,k.chu_de,k.pham_vi_truy_cap,s.dieu_khoan,s.khoa_tu,s.khoa_den,
 s.he_dao_tao,s.doi_tuong,r.phien_ban_d6_id,r.phien_ban_cu_id,
 coalesce(r.phien_ban_d6_id,r.phien_ban_cu_id) AS cu,
 a.tong_so_trang,a.tong_so_doan,a.trang_thai AS xu_ly,
 x.id AS dot_id,y.id AS hoan_tac_id
FROM d8.phien_ban p JOIN d8.tai_lieu t ON p.tai_lieu_id=t.id
 JOIN d8.tep f ON f.phien_ban_id=p.id
 JOIN d8.phan_loai k ON k.phien_ban_id=p.id
 JOIN d8.pham_vi_ap_dung s ON s.phien_ban_id=p.id
 JOIN d8.tac_vu_xu_ly a ON a.phien_ban_id=p.id
 LEFT JOIN d8.quan_he_tai_lieu r ON r.phien_ban_moi_id=p.id
 LEFT JOIN d8.dot_phat_hanh x ON x.phien_ban_id=p.id AND x.hoan_tac_id IS NULL
 LEFT JOIN d8.dot_phat_hanh y ON y.hoan_tac_id=x.id
"""
BASE = """
 SELECT p.ma_phien_ban AS id,p.tai_lieu_id,t.so_hieu,t.tieu_de,p.nhan_phien_ban,
 p.trang_thai_hieu_luc,p.ngay_hieu_luc,p.ngay_het_hieu_luc,t.pham_vi_truy_cap,
 t.don_vi_ban_hanh,p.ngay_ban_hanh,p.phien_ban_thay_the_id,
 t.la_thu_nghiem,p.trang_thai_xu_ly,f.ma_bam_sha256 AS sha256
 FROM public.phien_ban_tai_lieu p JOIN public.tai_lieu t ON t.ma_tai_lieu=p.tai_lieu_id
 LEFT JOIN public.tep_tai_lieu f ON f.phien_ban_id=p.ma_phien_ban WHERE NOT t.da_xoa
"""


def version(db, key):
    doc = rows(db, DOC + " WHERE p.id=:v", v=key).first()
    require(doc, "Không tìm thấy phiên bản D8.", 404)
    return dict(doc)


def previous(db, key):
    d6 = rows(db, BASE + " AND p.ma_phien_ban=:v", v=key).first()
    if d6:
        require(
            d6["trang_thai_hieu_luc"] == "DA_XAC_MINH_HIEU_LUC"
            and not d6["la_thu_nghiem"]
            and d6["trang_thai_xu_ly"] == "HOAN_TAT",
            "Bản gốc chưa xác minh hoặc đã hết hiệu lực.",
        )
        return dict(d6, kho="D6")
    doc = version(db, key)
    require(doc["dot_id"] and not doc["hoan_tac_id"], "Bản đích chưa phát hành hoặc đã thu hồi.")
    return dict(doc, kho="D8")


def released(db):
    return [dict(r) for r in rows(db, DOC + " WHERE x.id IS NOT NULL AND y.id IS NULL ORDER BY x.stt")]


def active(docs, day):
    return [d for d in docs if d["ngay_hieu_luc"] <= day]


def article(s):
    m = re.search(r"(?i)\b(?:điều|dieu)\s*(\d+[a-z]?)\b", s or "")
    return m[1].lower() if m else None


def overlaps(a, b):
    return (
        article(a["dieu_khoan"]) == article(b["dieu_khoan"])
        and max(a["khoa_tu"] or 0, b["khoa_tu"] or 0) <= min(a["khoa_den"] or 99, b["khoa_den"] or 99)
        and all("TAT_CA" in (a[k], b[k]) or a[k] == b[k] for k in ("doi_tuong", "he_dao_tao"))
    )


def validate_scope(d):
    if d["loai"] == PART:
        require(article(d["dieu_khoan"]), "Cần chỉ rõ Điều được sửa đổi.", 422)
    elif d["loai"] in (FIX, FULL):
        require(
            not d["dieu_khoan"]
            and not d["khoa_tu"]
            and not d["khoa_den"]
            and d["he_dao_tao"] == "TAT_CA",
            "Dùng sửa đổi một phần nếu chỉ áp dụng cho một phạm vi.",
            422,
        )
    require(
        not (d["khoa_tu"] and d["khoa_den"] and d["khoa_tu"] > d["khoa_den"]),
        "Khoảng khóa không hợp lệ.",
        422,
    )


def check_target(db, d):
    validate_scope(d)
    if not d["cu"]:
        return
    old = previous(db, d["cu"])
    require(
        old["pham_vi_truy_cap"] in ("CONG_KHAI", d["pham_vi_truy_cap"]),
        "Không được mở rộng quyền truy cập bản nội bộ.",
    )
    if d["loai"] in (FULL, FIX) and old.get("doi_tuong", "TAT_CA") != "TAT_CA":
        require(
            old["doi_tuong"] == d["doi_tuong"], "Cần giữ đối tượng của bản gốc hoặc sửa đổi một phần."
        )
    require(
        not old["ngay_hieu_luc"] or old["ngay_hieu_luc"] <= d["ngay_hieu_luc"],
        "Ngày áp dụng trước văn bản đích.",
    )
    require(
        not old.get("ngay_het_hieu_luc") or old["ngay_het_hieu_luc"] >= d["ngay_hieu_luc"],
        "Bản đích hết hạn.",
    )
    for rule in released(db):
        if rule["cu"] == d["cu"]:
            require(
                d["loai"] == rule["loai"] == PART and not overlaps(rule, d),
                "Bản đích đã được thay thế hoặc có phạm vi chồng lấn.",
            )


def has_d7(db):
    return db.scalar(text("SELECT to_regclass('public.de_xuat_hoi_dap_nguon')")) is not None


def content(db, key, d6=False):
    if d6:
        pages = "SELECT so_trang,van_ban_tho,canh_bao_scan FROM public.trang_tai_lieu"
        chunks = (
            "SELECT ma_doan AS id,thu_tu_doan AS thu_tu,so_trang,noi_dung FROM public.doan_tai_lieu"
        )
    else:
        pages = "SELECT so_trang,van_ban_tho,canh_bao_scan FROM d8.trang"
        if lay_cau_hinh().BAT_OCR_PDF_SCAN:
            pages = """SELECT so_trang,van_ban_tho,canh_bao_scan,nguon_trich_xuat,trang_thai_ocr,
                van_ban_ocr_tho,van_ban_hieu_dinh,lech_so_hieu,nguoi_soat_ocr_id,thoi_gian_soat_ocr
                FROM d8.trang"""
        chunks = "SELECT id,thu_tu,so_trang,noi_dung FROM d8.doan"
    return {
        k: [dict(r) for r in rows(db, sql + " WHERE phien_ban_id=:v ORDER BY " + order, v=key)]
        for k, sql, order in (("trang", pages, "so_trang"), ("doan", chunks, "thu_tu"))
    }


def impact(db, doc):
    """Băm cả liên kết và nội dung, kể cả khi số lượng không thay đổi."""
    tep.verify(doc, bool(doc["dot_id"]))
    old = previous(db, doc["cu"]) if doc["cu"] else None
    data = content(db, doc["id"])
    inputs = [doc, old, data, [d["dot_id"] for d in released(db)]]
    qa, proposals, history = [], [], []
    if old:
        d6 = old["kho"] == "D6"
        inputs.append(content(db, old["id"], d6))
        if d6:
            params = dict(v=old["id"], t=old["tai_lieu_id"])
            qa = list(
                rows(
                    db,
                    """
                SELECT h.*,k.trang_thai_hieu_luc,k.thoi_gian_cap_nhat,k.cau_hoi,k.cau_tra_loi
                FROM public.hoi_dap_nguon h JOIN public.kho_hoi_dap k ON h.qa_id=k.ma_qa
                LEFT JOIN public.doan_tai_lieu d ON d.ma_doan=h.doan_id
                WHERE h.phien_ban_id=:v OR d.phien_ban_id=:v OR
                (h.tai_lieu_id=:t AND h.phien_ban_id IS NULL AND h.doan_id IS NULL)
                ORDER BY h.ma_lien_ket""",
                    **params,
                )
            )
            if has_d7(db):
                proposals = list(
                    rows(
                        db,
                        """
                  SELECT h.*,p.trang_thai,p.phien_ban,p.ma_bam_noi_dung FROM public.de_xuat_hoi_dap_nguon h
                  JOIN public.de_xuat_hoi_dap p ON p.ma_de_xuat=h.de_xuat_id
                  JOIN public.doan_tai_lieu d ON d.ma_doan=h.doan_id
                  WHERE h.phien_ban_id=:v OR d.phien_ban_id=:v OR h.tai_lieu_id=:t
                  ORDER BY h.ma_lien_ket""",
                        **params,
                    )
                )
            history = rows(
                db,
                """SELECT ma_trich_dan AS id FROM public.trich_dan_tin_nhan c
                JOIN public.doan_tai_lieu d ON c.doan_id=d.ma_doan
                WHERE d.phien_ban_id=:v ORDER BY 1""",
                **params,
            ).all()
        else:
            tep.verify(old)
            history = rows(
                db, "SELECT id FROM d8.trich_dan_tin_nhan WHERE phien_ban_id=:v ORDER BY 1", v=old["id"]
            ).all()
            for link in rows(
                db,
                """SELECT n.*,t.qa_id,t.de_xuat_id FROM d8.nguon_qa n
                    JOIN d8.doan d ON d.id=n.doan_d8_id JOIN d8.tac_dong_qa t ON t.id=n.tac_dong_id
                    WHERE d.phien_ban_id=:v ORDER BY n.id""",
                v=old["id"],
            ):
                (qa if link["qa_id"] else proposals).append(link)
    inputs.extend([[dict(r) for r in links] for links in (qa, proposals)])
    inputs.append([r["id"] for r in history])
    return dict(
        preview_hash=digest(inputs),
        phien_ban=doc["phien_ban"],
        qa_ids=sorted({r["qa_id"] for r in qa}),
        so_lien_ket=len(qa),
        de_xuat_ids=sorted({r["de_xuat_id"] for r in proposals}),
        so_lien_ket_d7=len(proposals),
        so_trich_dan=len(history),
        trang_scan=[r["so_trang"] for r in data["trang"] if r["canh_bao_scan"]],
    )
