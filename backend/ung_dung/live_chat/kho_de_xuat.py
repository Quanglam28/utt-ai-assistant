"""Kho D7 tách biệt. Không khai báo ORM để create_all không thể tạo bảng."""
import hashlib
import hmac
import json
import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from itertools import pairwise
from typing import Literal
from uuid import UUID

from fastapi import HTTPException
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import xac_minh_tep_goc_theo_phien_ban
from ung_dung.tien_ich import guard_1545
from ung_dung.tien_ich.phan_dinh_khoa import (
    doan_phu_hop_khoa, nhan_dien_khoa_tuyen_sinh, phan_loai_cau_hoi_thoi_khoa_bieu,
)

cfg = lay_cau_hinh()
PII = {
    "MSSV": r"\b\d{2}[a-z]{1,8}\d{3,10}\b|\b(?:mssv|msv|mã sinh viên)\s*[:#-]?\s*\d{6,12}\b|\b\d{8,11}\b",
    "SĐT": r"(?<!\d)(?:\+?84|0)[ .()-]*[235789](?:[ .()-]*\d){8,9}(?!\d)",
    "email": r"[\w.+-]+\s*@\s*[\w.-]+\.[a-z]{2,}",
    "CCCD": r"(?<!\d)\d(?:[\s.-]*\d){11}(?!\d)",
}


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class PhamVi(Model):
    khoa: str = Field(default="", pattern=r"^(K[0-9]{2})?$")
    he: Literal["TAT_CA", "CHINH_QUY", "TU_XA", "VUA_LAM_VUA_HOC"] = "TAT_CA"


class NoiDung(Model):
    cau_hoi_chuan: str = Field(min_length=2, max_length=500)
    cau_tra_loi_chuan: str = Field(min_length=1, max_length=2000)
    loai_kien_thuc: Literal["QUY_CHE", "HUONG_DAN_NGHIEP_VU"]
    doi_tuong: Literal["SINH_VIEN", "THI_SINH", "PHU_HUYNH", "HOC_SINH_THPT", "GIANG_VIEN", "KHAC"]
    pham_vi_ap_dung: PhamVi
    ngay_het_han: AwareDatetime | None = None
    doan_ids: list[UUID] = Field(default_factory=list, max_length=8)


class Tao(NoiDung):
    phien_ho_tro_id: UUID
    tin_nhan_hoi_id: UUID
    tin_nhan_tra_loi_id: UUID


class Sua(NoiDung):
    phien_ban: int = Field(ge=1)


def query(db, sql, **params):
    return db.execute(text(sql), params).mappings()


def require(ok, detail, code=422):
    if not ok:
        raise HTTPException(code, detail)


def save(db):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Dữ liệu trùng hoặc vừa thay đổi.") from None


def audit(db, row, action, actor=None, old=None, note=None, feedback=None):
    query(db, """INSERT INTO public.lich_su_duyet_hoi_dap
        (de_xuat_id, nguoi_thuc_hien_id, hanh_dong, trang_thai_cu, trang_thai_moi,
         ma_bam_noi_dung, ghi_chu, ma_bam_phan_hoi)
        VALUES (:id,:actor,:action,:old,:new,:digest,:note,:feedback)""",
          id=row["ma_de_xuat"], actor=actor, action=action, old=old, new=row["trang_thai"],
          digest=row["ma_bam_noi_dung"], note=note, feedback=feedback)


def expire(db):
    expired = query(db, """UPDATE public.de_xuat_hoi_dap
        SET trang_thai='HET_HAN', phien_ban=phien_ban+1, thoi_gian_cap_nhat=now()
        WHERE trang_thai='DA_XUAT_BAN' AND ngay_het_han<=now() RETURNING *""").all()
    for row in expired:
        audit(db, row, "TU_DONG_HET_HAN", old="DA_XUAT_BAN")
    if expired:
        save(db)


def pii(row):
    content = unicodedata.normalize("NFKC", row["cau_hoi_chuan"] + "\n" + row["cau_tra_loi_chuan"])
    content = "".join(c for c in content if unicodedata.category(c) != "Cf")
    return [label for label, pattern in PII.items() if re.search(pattern, content, re.I)]


def normalize(question):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFC", question).casefold()))


def suggestions(db, row):
    choices = query(db, """SELECT cau_hoi AS q, 'QA' AS loai, ma_qa AS id
        FROM public.kho_hoi_dap WHERE pham_vi_truy_cap='CONG_KHAI'
        AND trang_thai_hieu_luc='CON_HIEU_LUC' AND NOT la_thu_nghiem
        UNION ALL SELECT cau_hoi_chuan, 'D7', ma_de_xuat FROM public.de_xuat_hoi_dap
        WHERE trang_thai='DA_XUAT_BAN' AND ma_de_xuat<>:id
        AND (ngay_het_han IS NULL OR ngay_het_han>now())""", id=row["ma_de_xuat"])
    needle = normalize(row["cau_hoi_chuan"])
    scored = [dict(item, diem=round(100*SequenceMatcher(None, needle, normalize(item["q"])).ratio()))
              for item in choices]
    return sorted(scored, key=lambda item: -item["diem"])[:5]


def source(db, chunk):
    return query(db, """SELECT t.ma_tai_lieu AS tai_lieu_id, t.so_hieu, p.ma_phien_ban AS phien_ban_id,
        d.ma_doan AS doan_id, d.duong_dan_tieu_de AS dieu_khoan, d.so_trang, d.noi_dung
        FROM public.doan_tai_lieu d JOIN public.phien_ban_tai_lieu p ON p.ma_phien_ban=d.phien_ban_id
        JOIN public.tai_lieu t ON t.ma_tai_lieu=p.tai_lieu_id
        WHERE d.ma_doan=:chunk AND NOT t.da_xoa AND NOT t.la_thu_nghiem
        AND t.pham_vi_truy_cap='CONG_KHAI' AND p.trang_thai_hieu_luc='DA_XAC_MINH_HIEU_LUC'
        AND p.trang_thai_xu_ly='HOAN_TAT'
        AND (p.ngay_hieu_luc IS NULL OR p.ngay_hieu_luc<=CURRENT_DATE)
        AND (p.ngay_het_hieu_luc IS NULL OR p.ngay_het_hieu_luc>=CURRENT_DATE)
        AND EXISTS (SELECT 1 FROM public.tep_tai_lieu f WHERE f.phien_ban_id=p.ma_phien_ban
                    AND lower(f.loai_tep)='pdf')""", chunk=chunk).first()


def sources_ok(db, row):
    links = query(db, """SELECT * FROM public.de_xuat_hoi_dap_nguon
        WHERE de_xuat_id=:id""", id=row["ma_de_xuat"]).all()
    if not links:
        return row["loai_kien_thuc"] == "HUONG_DAN_NGHIEP_VU"
    for link in links:
        doc = source(db, link["doan_id"])
        if not doc or any(doc[k] != link[k] for k in ("tai_lieu_id", "phien_ban_id", "so_trang")):
            return False
        check = xac_minh_tep_goc_theo_phien_ban(db, doc["phien_ban_id"], so_hieu=doc["so_hieu"], che_do="DB_ONLY")
        if not check["hop_le"] or check["nguon_xac_minh"] != "DB_PHYSICAL":
            return False
        scope = row["pham_vi_ap_dung"].get("khoa", "")
        group = nhan_dien_khoa_tuyen_sinh(row["cau_hoi_chuan"] + " " + scope)
        if group == "SO_SANH" or not doan_phu_hop_khoa(doc["so_hieu"], group):
            return False
    return True


def detail(db, row):
    links = query(db, """SELECT doan_id FROM public.de_xuat_hoi_dap_nguon
        WHERE de_xuat_id=:id ORDER BY thu_tu_uu_tien""", id=row["ma_de_xuat"])
    ids = [r["doan_id"] for r in links]
    return dict(row, doan_ids=ids, canh_bao_pii=pii(row), trung_lap=suggestions(db, row),
                nguon=[source(db, key) for key in ids])


def write_content(db, form, actor, old=None):
    payload = form.model_dump()
    digest = hashlib.sha256(json.dumps(NoiDung(**{k: payload[k] for k in NoiDung.model_fields})
                                       .model_dump(mode="json"), sort_keys=True).encode()).hexdigest()
    payload.update(ma_bam_noi_dung=digest, pham_vi_ap_dung=form.pham_vi_ap_dung.model_dump_json())
    require(len(set(form.doan_ids)) == len(form.doan_ids), "Đoạn nguồn bị lặp.")
    if old:
        stmt = """UPDATE public.de_xuat_hoi_dap SET cau_hoi_chuan=:cau_hoi_chuan,
          cau_tra_loi_chuan=:cau_tra_loi_chuan, loai_kien_thuc=:loai_kien_thuc,
          doi_tuong=:doi_tuong, pham_vi_ap_dung=cast(:pham_vi_ap_dung as jsonb),
          ma_bam_noi_dung=:ma_bam_noi_dung, ngay_het_han=:ngay_het_han,
          phien_ban=phien_ban+1, thoi_gian_cap_nhat=now()
          WHERE ma_de_xuat=:id RETURNING *"""
        payload["id"] = old["ma_de_xuat"]
    else:
        stmt = """INSERT INTO public.de_xuat_hoi_dap
          (phien_ho_tro_id,tin_nhan_hoi_id,tin_nhan_tra_loi_id,nguoi_de_xuat_id,
           cau_hoi_chuan,cau_tra_loi_chuan,loai_kien_thuc,doi_tuong,pham_vi_ap_dung,
           ngay_het_han,ma_bam_noi_dung)
          VALUES (:phien_ho_tro_id,:tin_nhan_hoi_id,:tin_nhan_tra_loi_id,:actor,
           :cau_hoi_chuan,:cau_tra_loi_chuan,:loai_kien_thuc,:doi_tuong,
           cast(:pham_vi_ap_dung as jsonb),:ngay_het_han,:ma_bam_noi_dung) RETURNING *"""
        payload["actor"] = actor
    try:
        row = query(db, stmt, **payload).one()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Tin nhắn đã có đề xuất.") from None
    if old:
        query(db, "DELETE FROM public.de_xuat_hoi_dap_nguon WHERE de_xuat_id=:id", id=row["ma_de_xuat"])
    for rank, chunk in enumerate(form.doan_ids, 1):
        doc = source(db, chunk)
        require(doc, "Không tìm thấy đoạn công khai, còn hiệu lực.")
        query(db, """INSERT INTO public.de_xuat_hoi_dap_nguon
             (de_xuat_id,tai_lieu_id,phien_ban_id,doan_id,dieu_khoan,so_trang,thu_tu_uu_tien)
             VALUES (:id,:tai_lieu_id,:phien_ban_id,:doan_id,:dieu_khoan,:so_trang,:rank)""",
              id=row["ma_de_xuat"], rank=rank, **doc)
    audit(db, row, "CHINH_SUA" if old else "DE_XUAT", actor, old["trang_thai"] if old else None)
    result = detail(db, row)
    save(db)
    return result


# Chỉ các lý do thiếu dữ liệu chung được phép dùng kho phụ. Lý do mới
# hoặc từ chối do ACL, khóa học, học phí, xung đột... giữ nguyên câu gốc.
THIEU_DU_LIEU = (
    "Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.",
    "Các đoạn văn bản truy xuất được không có điều khoản nào trực tiếp giải đáp",
    "Đoạn văn bản có điểm tin cậy (",
    "Không tìm thấy căn cứ xác thực cho khái niệm",
    "Độ phủ ngữ nghĩa giữa câu hỏi",
    "Cụm điều kiện và đối tượng trong câu hỏi không xuất hiện",
    "Các cụm hành động và điều kiện chính trong câu hỏi",
    "Các đoạn văn bản truy xuất được không trực tiếp hỗ trợ",
    "Đoạn căn cứ truy xuất không chứng minh được mối liên hệ",
)


def soft_miss(question, result):
    from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
    if result.co_trang_thai != "THIEU_CAN_CU" or not result.noi_dung_cau_tra_loi.startswith(THIEU_DU_LIEU):
        return False
    if guard_1545.route(question) is not None or BoDanhGiaCanCu.nhan_dien_out_of_scope(question)[0]:
        return False
    if phan_loai_cau_hoi_thoi_khoa_bieu(question) == "LICH_HOC_CU_THE":
        return False
    return not re.search(
        r"\b(noi bo|tai khoan ngan hang|chuyen khoan|thanh toan|stk|thu vien|3318|102|"
        r"hoc phi|hoc bong|mien giam|chuan dau ra|tuyen sinh|placement test|ielts|"
        r"so sanh|dt[t]?x|tu xa|1892|512|368|bao mat)\b", guard_1545.norm(question))


_LOI_MO_DAU = re.compile(
    r"^(?:(?:cho (?:em|mình|tôi) hỏi|(?:em|mình|tôi) muốn hỏi|xin hỏi|ad ơi|thầy cô ơi)\b *)+"
)
_LOI_KET = re.compile(r"(?:\b(?:được không|với ạ|ạ|nhé|nhỉ|vậy|ơi) *)+$")
_TU_DEM = re.compile(r"\b(?:có thể|thì|là)\b")
_GIU_THU_TU = frozenset({
    "không", "chưa", "chẳng", "đừng", "cấm", "trừ", "trước", "sau", "từ", "đến", "sang",
})


def _tu_cot_loi(value):
    # Chỉ bỏ lời chào ở đầu và đuôi nghi vấn ở cuối. Giữ "không" trong câu phủ định.
    value = _LOI_MO_DAU.sub("", " ".join(value.split()))
    value = _LOI_KET.sub("", value)
    return _TU_DEM.sub(" ", value).split()


def _khop_cum_tu(words, template):
    if not words or not template:
        return False
    if words == template:
        return True
    # Phủ đủ từ lõi cả hai chiều, kể cả số lần lặp. Không bù một động từ
    # khác nghĩa (mượn/trả) bằng điểm cao của những từ còn lại.
    if Counter(words) != Counter(template):
        return False
    if any(w in _GIU_THU_TU or any(c.isdigit() for c in w) for w in words):
        return False
    # Đảo cụm nhẹ vẫn giữ phần lớn cặp từ liền nhau theo đúng thứ tự.
    common = Counter(pairwise(words)) & Counter(pairwise(template))
    return sum(common.values()) / (len(words) - 1) >= 0.60


def match(question, row):
    # Chỉ tách khóa/hệ đã được xác nhận khớp, giữ nguyên phủ định và số liệu khác.
    scope = row["pham_vi_ap_dung"]
    modes = {"CHINH_QUY": "chính quy", "TU_XA": "từ xa", "VUA_LAM_VUA_HOC": "vừa làm vừa học"}
    mode = modes.get(scope["he"])
    cohort = scope.get("khoa")
    plain = guard_1545.norm(question)
    cohorts = set(re.findall(r"\bk(?:hoa)?\s*(\d{2})\b", plain))
    if len(cohorts) > 1 or (cohort and cohorts != {cohort[1:]}):
        return False
    systems = {k for k, v in modes.items() if guard_1545.norm(v) in plain}
    if len(systems) > 1 or (mode and systems != {scope["he"]}):
        return False

    def tokens(value):
        value = normalize(value)
        if cohort:
            value = re.sub(r"\bk(?:hóa|hoá|hoa)?\s*" + cohort[1:] + r"\b", "", value)
        if mode:
            value = re.sub(r"\b(?:hệ )?" + mode + r"\b", "", value)
        return _tu_cot_loi(value)

    return _khop_cum_tu(tokens(question), tokens(row["cau_hoi_chuan"]))


def receipt(row, session):
    data = f"d7:{row['ma_de_xuat']}:{row['phien_ban']}:{session}"
    return hmac.new(cfg.KHOA_BI_MAT_JWT.encode(), data.encode(), "sha256").hexdigest()


def answer(db, req, result):
    from ung_dung.luoc_do.khuon_mau import PhanHoiCoNguon, XacNhanCanBo
    if not cfg.BAT_XUAT_BAN_QA_LIVE_CHAT:
        return result
    expire(db)
    if result.co_trang_thai == "DA_TRA_LOI":
        if result.danh_sach_trich_dan and all(td.da_xac_minh_tep_goc for td in result.danh_sach_trich_dan):
            return PhanHoiCoNguon(**result.model_dump(), loai_nguon_tra_loi="QUY_CHE_PDF")
        return result
    if not soft_miss(req.cau_hoi, result) or result.danh_sach_trich_dan:
        return result
    hits = query(db, """SELECT d.*, u.ho_va_ten FROM public.de_xuat_hoi_dap d
        JOIN public.nguoi_dung u ON u.ma_nguoi_dung=d.nguoi_duyet_id
        WHERE d.trang_thai='DA_XUAT_BAN' AND (d.ngay_het_han IS NULL OR d.ngay_het_han>now())
        AND d.doi_tuong=:target AND u.dang_hoat_dong""", target=req.doi_tuong or "KHAC")
    # Không tự chọn giữa hai bản đủ gần, kể cả khi một bản trùng nguyên văn.
    candidates = (row for row in hits if match(req.cau_hoi, row))
    row = next(candidates, None)
    if row is None or next(candidates, None) is not None:
        return result
    if pii(row) or not sources_ok(db, row):
        return result
    updated = query(db, """UPDATE public.de_xuat_hoi_dap SET so_lan_su_dung=so_lan_su_dung+1
        WHERE ma_de_xuat=:id AND phien_ban=:version AND trang_thai='DA_XUAT_BAN'
        AND (ngay_het_han IS NULL OR ngay_het_han>clock_timestamp()) RETURNING ma_de_xuat""",
                    id=row["ma_de_xuat"], version=row["phien_ban"]).first()
    if not updated:
        return result
    confirmation = XacNhanCanBo(
        ma_de_xuat=row["ma_de_xuat"], ten_nguoi_duyet=row["ho_va_ten"],
        loai_kien_thuc=row["loai_kien_thuc"], thoi_diem_xuat_ban=row["thoi_diem_xuat_ban"],
        ngay_het_han=row["ngay_het_han"], ma_phan_hoi=receipt(row, result.khoa_phien))
    # D6 đã lưu tin thiếu căn cứ. Đồng bộ đúng tin đó, không tạo trích dẫn PDF.
    changed = query(db, """UPDATE public.tin_nhan SET noi_dung=:body, co_trang_thai='DA_TRA_LOI'
        WHERE ma_tin_nhan=:msg AND vai_tro='tro_ly' AND co_trang_thai='THIEU_CAN_CU'
        RETURNING ma_tin_nhan""", msg=result.ma_tin_nhan, body=row["cau_tra_loi_chuan"]).first()
    if not changed:
        db.rollback()
        return result
    save(db)
    return PhanHoiCoNguon(**dict(result.model_dump(), noi_dung_cau_tra_loi=row["cau_tra_loi_chuan"],
                                  co_trang_thai="DA_TRA_LOI", loai_nguon_tra_loi="CAN_BO_XAC_NHAN",
                                  thong_tin_xac_nhan_can_bo=confirmation))
