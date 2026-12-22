"""Nguồn Chatbox. Chỉ tra ID do máy chủ lưu, kiểm tra lại quyền khi mở liên kết."""

import hmac
import re
from dataclasses import dataclass
from urllib.parse import quote, urlsplit
from uuid import UUID

from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet

from . import kho, tep
from .kho import rows

ROOT = "/api/v1/d8/cong-khai"
NO_SOURCE = 'Bạn chưa đặt câu hỏi nào có dẫn chứng nguồn trong phiên này. Hãy hỏi một thông tin trước rồi nhắn "xem nguồn" nhé.'


def asks_source(question):
    words = " ".join(re.findall(r"\w+", bo_dau_tieng_viet(question.lower())))
    return bool(
        re.fullmatch(
            r"(?:(?:cho|toi|minh|em|xin|muon|vui long|xem|mo|lay|gui|lai) )*"
            r"(?:link(?: nguon)?|nguon(?: tham khao)?|dan chung|van ban goc|quyet dinh goc)"
            r"(?: (?:o dau|dau|nay|voi|nhe|a|di|duoc khong))?",
            words,
        )
    )


def web_url(value):
    if not value or re.search(r"[\s\\\x00-\x1f]", value):
        return ""
    try:
        url = urlsplit(value)
        if (
            url.scheme in ("http", "https")
            and url.hostname
            and not url.username
            and not url.password
            and url.port != 0
        ):
            return quote(value, safe=":/?#@!$&'+,;=%-._~")
    except ValueError:
        pass
    return ""


def _la_trang_chu_chung(value):
    if not value:
        return False
    try:
        parsed = urlsplit(value)
    except ValueError:
        return False
    return (
        parsed.path.strip("/").lower() in ("", "vn", "vi", "en")
        and not parsed.query
        and not parsed.fragment
    )


_PDF_VALID_CACHE: dict[tuple[str, int, str], bool] = {}


def _pdf_hop_le_hien_thi(path, expected_size, expected_sha):
    key = (str(path), expected_size, expected_sha)
    cached = _PDF_VALID_CACHE.get(key)
    if cached is not None:
        return cached
    valid = False
    try:
        with path.open("rb") as fh:
            head = fh.read(128)
        if head.startswith(b"%PDF-") and b"\xef\xbf\xbd" not in head:
            from pypdf import PdfReader

            reader = PdfReader(str(path), strict=True)
            valid = len(reader.pages) > 0
    except Exception:
        valid = False
    _PDF_VALID_CACHE[key] = valid
    return valid


def plain(text):
    return re.sub(r"([\\\[\]*_\x60<>])", r"\\\1", " ".join(text.split()))


@dataclass(frozen=True)
class Source:
    title: str
    link: str = ""
    page: int | None = None
    section: str = ""
    content: str = ""
    reason: str = "Nguồn không còn công khai hoặc đã hết hiệu lực."

    def markdown(self):
        name = plain(self.title)
        item = f"**[{name}]({self.link})**" if self.link else f"**{name}**"
        location = f"Trang {self.page}" if self.page else self.section
        if location:
            item += f" · **{plain(location)}**"
        if not self.link:
            item += " — " + self.reason
        return item


def active_d8(db, version):
    docs = kho.active(kho.released(db), kho.today())
    if any(d["cu"] == version and d["loai"] != kho.PART for d in docs):
        return None
    return next(
        (
            d
            for d in docs
            if d["id"] == version
            and d["trang_thai"] == "DA_PHAT_HANH"
            and d["pham_vi_truy_cap"] == "CONG_KHAI"
        ),
        None,
    )


def pdf_path(doc):
    name = tep.location(doc["sha256"], True)
    if doc["duong_dan_luu"] != name:
        return None
    path, reason = tep.giai_ma_va_kiem_tra_duong_dan_tep_goc(name, tep.ROOT)
    if reason == "TEP_VAT_LY_KHONG_TON_TAI":
        return None
    return tep.verify(doc)


def d6_pdf_path(db, phien_ban_id):
    """Tra cứu và xác minh tệp PDF gốc của phiên bản D6 từ public.tep_tai_lieu + đĩa."""
    recs = rows(
        db,
        """SELECT duong_dan_luu, loai_tep, kich_thuoc_bytes, ma_bam_sha256
           FROM public.tep_tai_lieu
           WHERE phien_ban_id=:v""",
        v=phien_ban_id,
    ).all()
    if len(recs) != 1:
        return None
    rec = recs[0]
    if (rec["loai_tep"] or "").strip().lower() != "pdf":
        return None
    expected_sha = (rec["ma_bam_sha256"] or "").strip().lower()
    expected_size = rec["kich_thuoc_bytes"]
    if (
        not re.fullmatch(r"[0-9a-f]{64}", expected_sha)
        or not isinstance(expected_size, int)
        or expected_size <= 0
    ):
        return None
    path, reason = tep.giai_ma_va_kiem_tra_duong_dan_tep_goc(
        rec["duong_dan_luu"], tep.ROOT
    )
    if reason != "OK" or not path or path.suffix.lower() != ".pdf":
        return None
    try:
        actual_sha, actual_size = tep.tinh_sha256_va_kich_thuoc_tep(path)
    except OSError:
        return None
    if actual_size != expected_size or not hmac.compare_digest(actual_sha, expected_sha):
        return None
    if not _pdf_hop_le_hien_thi(path, expected_size, expected_sha):
        return None
    return path, expected_sha


def d8_ref(db, ref, allowed):
    doc = kho.version(db, ref["phien_ban_id"])
    if doc["pham_vi_truy_cap"] not in allowed:
        return Source("Tài liệu nội bộ", reason="Bạn không có quyền mở tài liệu này.")
    title = f"{doc['tieu_de']} ({doc['so_hieu']})"
    if doc["pham_vi_truy_cap"] != "CONG_KHAI":
        return Source(
            title,
            page=ref["so_trang"],
            reason="Tài liệu nội bộ không có liên kết công khai.",
        )
    link = ""
    if active_d8(db, doc["id"]):
        from fastapi import HTTPException

        try:
            anchor = "page=" if pdf_path(doc) else "page-"
            link = f"{ROOT}/tai-lieu/{doc['tai_lieu_id']}/phien-ban/{doc['id']}#{anchor}{ref['so_trang']}"
        except (HTTPException, OSError):
            pass
    return Source(title, link, ref["so_trang"])


D6 = """
 SELECT t.tieu_de,t.so_hieu,t.url_nguon,p.ma_phien_ban,p.nhan_phien_ban,
 t.pham_vi_truy_cap, (NOT t.da_xoa AND NOT t.la_thu_nghiem AND
 t.pham_vi_truy_cap='CONG_KHAI' AND p.trang_thai_hieu_luc='DA_XAC_MINH_HIEU_LUC'
 AND p.trang_thai_xu_ly='HOAN_TAT' AND p.phien_ban_thay_the_id IS NULL
 AND (p.ngay_hieu_luc IS NULL OR p.ngay_hieu_luc<=:day)
 AND (p.ngay_het_hieu_luc IS NULL OR p.ngay_het_hieu_luc>=:day)
 AND NOT EXISTS(SELECT 1 FROM d8.quan_he_tai_lieu r
 JOIN d8.phien_ban v ON v.id=r.phien_ban_moi_id
 JOIN d8.dot_phat_hanh x ON x.phien_ban_id=v.id AND x.hoan_tac_id IS NULL
 WHERE r.phien_ban_d6_id=p.ma_phien_ban AND v.loai<>:partial AND v.ngay_hieu_luc<=:day
 AND NOT EXISTS(SELECT 1 FROM d8.dot_phat_hanh y WHERE y.hoan_tac_id=x.id))) AS ok
 FROM public.phien_ban_tai_lieu p JOIN public.tai_lieu t ON t.ma_tai_lieu=p.tai_lieu_id
"""


def document(db, version):
    return rows(
        db,
        D6 + " WHERE p.ma_phien_ban=:v",
        v=version,
        day=kho.today(),
        partial=kho.PART,
    ).first()


def public_qa(db, kind, key):
    if kind == "qa":
        item = rows(
            db,
            """SELECT cau_hoi AS title,cau_tra_loi AS body,url_nguon,so_trang,dieu_khoan
          FROM public.kho_hoi_dap WHERE ma_qa=:k AND NOT la_thu_nghiem
          AND pham_vi_truy_cap='CONG_KHAI' AND trang_thai_xac_minh='DA_XAC_MINH'
          AND trang_thai_hieu_luc='CON_HIEU_LUC'""",
            k=key,
        ).first()
        field = "qa_id"
        if item:
            for link in rows(
                db,
                """SELECT h.*, d.phien_ban_id AS v FROM public.hoi_dap_nguon h
                       LEFT JOIN public.doan_tai_lieu d ON d.ma_doan=h.doan_id WHERE h.qa_id=:k""",
                k=key,
            ):
                if (
                    link["tai_lieu_id"]
                    and not rows(
                        db,
                        """SELECT 1 FROM public.tai_lieu WHERE
                  ma_tai_lieu=:t AND pham_vi_truy_cap='CONG_KHAI' AND NOT da_xoa AND NOT la_thu_nghiem""",
                        t=link["tai_lieu_id"],
                    ).first()
                ):
                    return None
                for v in {link["v"], link["phien_ban_id"]} - {None}:
                    doc = document(db, v)
                    if not doc or not doc["ok"]:
                        return None
    elif kind == "d7" and lay_cau_hinh().BAT_XUAT_BAN_QA_LIVE_CHAT and kho.has_d7(db):
        from ung_dung.live_chat.kho_de_xuat import pii, sources_ok

        item = rows(
            db,
            """SELECT d.*,d.cau_hoi_chuan AS title,d.cau_tra_loi_chuan AS body,
          NULL AS url_nguon,NULL AS so_trang,NULL AS dieu_khoan FROM public.de_xuat_hoi_dap d
          JOIN public.nguoi_dung u ON u.ma_nguoi_dung=d.nguoi_duyet_id
          WHERE d.ma_de_xuat=:k AND d.trang_thai='DA_XUAT_BAN' AND u.dang_hoat_dong
          AND d.doi_tuong IN ('SINH_VIEN','TAT_CA') AND d.thoi_diem_xuat_ban<=now()
          AND (d.ngay_het_han IS NULL OR d.ngay_het_han>now())""",
            k=key,
        ).first()
        if item and (pii(item) or not sources_ok(db, item)):
            return None
        field = "de_xuat_id"
    else:
        return None
    if (
        not item
        or rows(
            db,
            f"""SELECT 1 FROM d8.tac_dong_qa a JOIN d8.dot_phat_hanh x ON x.id=a.dot_id
      WHERE a.{field}=:k AND a.trang_thai='CHO_RA_SOAT'
      AND NOT EXISTS(SELECT 1 FROM d8.dot_phat_hanh y WHERE y.hoan_tac_id=x.id)""",
            k=key,
        ).first()
    ):
        return None
    return item


def legacy_refs(db, msg, tag, allowed):
    refs = []
    if tag and tag.startswith(("qa:", "d7:")):
        kind, value = tag.split(":")
        key = UUID(value)
        item = public_qa(db, kind, key)
        if not item:
            return [Source("Hỏi đáp đã được kiểm duyệt")]
        url = web_url(item["url_nguon"])
        if (
            url
            or kind == "d7"
            or not rows(
                db,
                "SELECT 1 FROM public.trich_dan_tin_nhan WHERE tin_nhan_id=:m",
                m=msg,
            ).first()
        ):
            refs.append(
                Source(
                    item["title"],
                    url or f"{ROOT}/can-cu/{kind}/{key}",
                    item["so_trang"],
                    item["dieu_khoan"],
                    item["body"],
                )
            )
            if url or kind == "qa":
                return refs
    if tag and tag.startswith("d7:"):
        sql = """SELECT d.* FROM public.de_xuat_hoi_dap_nguon r JOIN public.doan_tai_lieu d ON d.ma_doan=r.doan_id
                 WHERE r.de_xuat_id=:m ORDER BY r.thu_tu_uu_tien"""
        msg = key
    else:
        sql = """SELECT d.* FROM public.trich_dan_tin_nhan r JOIN public.doan_tai_lieu d ON d.ma_doan=r.doan_id
                 WHERE r.tin_nhan_id=:m ORDER BY r.thu_tu_uu_tien,r.ma_trich_dan"""
    d6_pdf_cache = {}
    for chunk in rows(db, sql, m=msg):
        doc = document(db, chunk["phien_ban_id"])
        if not doc or doc["pham_vi_truy_cap"] not in allowed:
            refs.append(
                Source("Tài liệu nội bộ", reason="Bạn không có quyền mở tài liệu này.")
            )
            continue
        title = f"{doc['tieu_de']} ({doc['so_hieu']})"
        page = chunk["so_trang"]
        link = ""
        if doc["ok"]:
            pb_id = doc["ma_phien_ban"]
            if pb_id not in d6_pdf_cache:
                d6_pdf_cache[pb_id] = d6_pdf_path(db, pb_id) is not None
            if d6_pdf_cache[pb_id]:
                link = f"{ROOT}/can-cu/d6/{pb_id}" + (f"#page={page}" if page else "")
            else:
                ext_url = web_url(doc["url_nguon"])
                if ext_url and _la_trang_chu_chung(ext_url):
                    ext_url = ""
                link = ext_url or f"{ROOT}/can-cu/d6/{pb_id}" + (
                    f"#page-{page}" if page else ""
                )
        refs.append(
            Source(
                title,
                link,
                page,
                chunk["duong_dan_tieu_de"],
                chunk["noi_dung"] if link else "",
            )
        )
    return refs


def latest(db, session, allowed):
    if not session:
        return NO_SOURCE
    msg = rows(
        db,
        """SELECT m.ma_tin_nhan,m.y_dinh_truy_van FROM public.tin_nhan m
       JOIN public.phien_hoi_thoai s ON s.ma_phien=m.phien_id
       WHERE s.khoa_phien=:session AND m.vai_tro='tro_ly'
       AND m.y_dinh_truy_van IS DISTINCT FROM 'XEM_NGUON'
       ORDER BY m.thoi_gian_tao DESC,m.ma_tin_nhan DESC LIMIT 1""",
        session=session,
    ).first()
    if not msg:
        return NO_SOURCE
    key = msg["ma_tin_nhan"]
    refs = [
        d8_ref(db, r, allowed)
        for r in rows(
            db,
            """SELECT * FROM d8.trich_dan_tin_nhan
      WHERE tin_nhan_id=:k ORDER BY so_trang,id""",
            k=key,
        )
    ]
    if not refs:
        refs = legacy_refs(db, key, msg["y_dinh_truy_van"], allowed)
    items = list(dict.fromkeys(r.markdown() for r in refs))
    if not items:
        return NO_SOURCE
    if len(items) == 1:
        return (
            ("Nguồn chính thức là " if refs[0].link else "")
            + items[0].rstrip(".")
            + "."
        )
    return "\n".join("- " + item for item in items)
