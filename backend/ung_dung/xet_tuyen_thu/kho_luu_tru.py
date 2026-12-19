"""Lưu trạng thái và nhật ký trong cùng giao dịch. Không ghi thông tin thí sinh ra log."""

import json
import re
import secrets
from typing import get_args

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from . import nghiep_vu as nv
from . import ocr_bang_diem as ocr

NHAN_TRANG_THAI = {
    "MOI_GUI": "Mới gửi",
    "DANG_RA_SOAT": "Đang rà soát",
    "DU_DIEU_KIEN_SO_BO": "Đủ điều kiện sơ bộ",
    "CAN_BO_SUNG": "Cần bổ sung",
    "DA_TU_VAN": "Đã tư vấn",
}


def _chuan_hoa_sdt(sdt: str | None) -> str:
    digits = re.sub(r"\D+", "", sdt or "")
    if digits.startswith("84") and len(digits) >= 10:
        digits = "0" + digits[2:]
    return digits


def _che_ho_ten(ho_ten: str | None) -> str:
    parts = [p for p in (ho_ten or "").strip().split() if p]
    if len(parts) >= 3:
        return f"{parts[0]} *** {parts[-1]}"
    if len(parts) == 2:
        return f"{parts[0]} ***"
    return "***"


def query(db, sql, **args):
    return db.execute(text(sql), args).mappings()


def history(db, hs, old, new, note, actor):
    query(
        db,
        """INSERT INTO public.lich_su_ho_so_tuyen_sinh
        (ho_so_id,trang_thai_cu,trang_thai_moi,ghi_chu,nguoi_thuc_hien)
        VALUES (:hs,:old,:new,:note,:actor)""",
        hs=hs,
        old=old,
        new=new,
        note=note,
        actor=actor,
    )


def create(db, data, result):
    try:
        with ocr.claim(data.ma_tep_tam) as (name, mime, summary):
            params = data.model_dump(
                exclude={"ma_tep_tam", "bang_diem", "nam_diem_chuan"}
            )
            params.update(
                scores=json.dumps(data.bang_diem, default=float),
                original=result["diem_goc"],
                bonus=result["diem_uu_tien"],
                total=result["tong_diem"],
                suggested=json.dumps(result["goi_y"], ensure_ascii=False),
                name=name,
                mime=mime,
                summary=json.dumps(summary) if summary else None,
            )
            for _ in range(8):
                suffix = "".join(
                    secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(4)
                )
                row = query(
                    db,
                    """INSERT INTO public.ho_so_tuyen_sinh
                    (ma_ho_so,phien_chat_id,ho_ten,so_dien_thoai,email,phuong_thuc,to_hop_mon,bang_diem_json,
                     khu_vuc_uu_tien,doi_tuong_uu_tien,diem_goc,diem_uu_tien,tong_diem,nhom_nganh_quan_tam,
                     ket_qua_goi_y_json,ten_tep_minh_chung,loai_tep_minh_chung,ocr_tom_tat_json,dong_y_lien_he)
                    VALUES (:code,:phien_chat_id,:ho_ten,:so_dien_thoai,:email,:phuong_thuc,:to_hop_mon,
                       CAST(:scores AS jsonb),:khu_vuc_uu_tien,:doi_tuong_uu_tien,:original,:bonus,:total,
                       :nhom_nganh_quan_tam,CAST(:suggested AS jsonb),:name,:mime,CAST(:summary AS jsonb),:dong_y_lien_he)
                    ON CONFLICT(ma_ho_so) DO NOTHING RETURNING id,ma_ho_so,trang_thai""",
                    code=f"HS-UTT-{nv.nam_hien_tai()}-{suffix}",
                    **params,
                ).first()
                if row:
                    break
            else:
                raise HTTPException(503, "Chưa cấp được mã hồ sơ. Vui lòng thử lại.")
            history(db, row["id"], None, row["trang_thai"], None, "THI_SINH")
            db.commit()
            return dict(
                ma_ho_so=row["ma_ho_so"], trang_thai=row["trang_thai"], loi_nhac=nv.NHAC
            )
    except (OSError, SQLAlchemyError):
        db.rollback()
        raise HTTPException(503, "Chưa thể lưu hồ sơ. Vui lòng thử lại.") from None


def listing(db, page, size, status, method, keyword):
    conditions = """ WHERE (CAST(:method AS text) IS NULL OR phuong_thuc=:method)
        AND (:kw='' OR strpos(lower(concat_ws(' ',ma_ho_so,ho_ten,so_dien_thoai,email)),lower(:kw))>0)"""
    args = dict(method=method, kw=(keyword or "").strip())
    counts = dict.fromkeys(get_args(nv.TrangThai), 0)
    for r in query(
        db,
        "SELECT trang_thai,count(*) AS n FROM public.ho_so_tuyen_sinh"
        + conditions
        + " GROUP BY trang_thai",
        **args,
    ):
        counts[r["trang_thai"]] = r["n"]
    records = query(
        db,
        """SELECT id,ma_ho_so,ho_ten,so_dien_thoai,email,phuong_thuc,to_hop_mon,tong_diem,
             nhom_nganh_quan_tam,trang_thai,can_bo_phu_trach,tao_luc,cap_nhat_luc,
             ten_tep_minh_chung IS NOT NULL AS co_anh_minh_chung
             FROM public.ho_so_tuyen_sinh"""
        + conditions
        + """ AND (CAST(:status AS text) IS NULL OR trang_thai=:status)
             ORDER BY tao_luc DESC,id DESC LIMIT :size OFFSET :offset""",
        status=status,
        size=size,
        offset=(page - 1) * size,
        **args,
    )
    return dict(
        trang=page,
        kich_thuoc=size,
        tong=counts[status] if status else sum(counts.values()),
        thong_ke=counts,
        danh_sach=[dict(r) for r in records],
    )


def get(db, key, lock=False):
    row = query(
        db,
        "SELECT * FROM public.ho_so_tuyen_sinh WHERE id=:k"
        + (" FOR UPDATE" if lock else ""),
        k=key,
    ).first()
    if not row:
        raise HTTPException(404, "Không tìm thấy hồ sơ.")
    return dict(row)


def detail(db, key):
    row = get(db, key)
    row["co_anh_minh_chung"] = bool(row.pop("ten_tep_minh_chung"))
    row["lich_su"] = [
        dict(r)
        for r in query(
            db,
            """SELECT * FROM public.lich_su_ho_so_tuyen_sinh
             WHERE ho_so_id=:k ORDER BY id""",
            k=key,
        )
    ]
    return row


def update(db, key, change, staff):
    row = get(db, key, lock=True)
    note = (
        change.ghi_chu_can_bo
        if "ghi_chu_can_bo" in change.model_fields_set
        else row["ghi_chu_can_bo"]
    )
    query(
        db,
        """UPDATE public.ho_so_tuyen_sinh SET trang_thai=:s,ghi_chu_can_bo=:note,
               can_bo_phu_trach=:actor,cap_nhat_luc=clock_timestamp() WHERE id=:k""",
        s=change.trang_thai,
        note=note,
        actor=staff,
        k=key,
    )
    history(db, key, row["trang_thai"], change.trang_thai, change.ghi_chu_can_bo, staff)
    result = detail(db, key)
    db.commit()
    return result


def lookup(db, ma_ho_so: str, so_dien_thoai: str | None = None):
    code = (ma_ho_so or "").strip().upper()
    if not code:
        raise HTTPException(404, "Không tìm thấy hồ sơ tuyển sinh phù hợp.")
    row = query(
        db,
        """SELECT id, ma_ho_so, ho_ten, so_dien_thoai, phuong_thuc, to_hop_mon,
                  diem_goc, diem_uu_tien, tong_diem, nhom_nganh_quan_tam,
                  trang_thai, ghi_chu_can_bo, ten_tep_minh_chung, tao_luc, cap_nhat_luc
           FROM public.ho_so_tuyen_sinh
           WHERE upper(ma_ho_so) = :code""",
        code=code,
    ).first()
    if not row:
        raise HTTPException(
            404,
            f"Không tìm thấy hồ sơ tuyển sinh có mã {code}. Vui lòng kiểm tra lại mã hồ sơ.",
        )
    logs = [
        dict(r)
        for r in query(
            db,
            """SELECT trang_thai_cu, trang_thai_moi, ghi_chu, thoi_gian
               FROM public.lich_su_ho_so_tuyen_sinh
               WHERE ho_so_id = :k
               ORDER BY id""",
            k=row["id"],
        )
    ]
    sdt_nhap = _chuan_hoa_sdt(so_dien_thoai)
    da_xac_thuc = bool(sdt_nhap and sdt_nhap == _chuan_hoa_sdt(row["so_dien_thoai"]))
    res = {
        "ma_ho_so": row["ma_ho_so"],
        "trang_thai": row["trang_thai"],
        "nhan_trang_thai": NHAN_TRANG_THAI.get(row["trang_thai"], row["trang_thai"]),
        "phuong_thuc": row["phuong_thuc"],
        "nhom_nganh_quan_tam": row["nhom_nganh_quan_tam"],
        "ghi_chu_can_bo": row["ghi_chu_can_bo"],
        "tao_luc": row["tao_luc"],
        "cap_nhat_luc": row["cap_nhat_luc"],
        "lich_su": logs,
        "da_xac_thuc_sdt": da_xac_thuc,
    }
    if da_xac_thuc:
        res.update(
            ho_ten_che=_che_ho_ten(row["ho_ten"]),
            to_hop_mon=row["to_hop_mon"],
            tong_diem=float(row["tong_diem"]),
            diem_goc=float(row["diem_goc"]),
            diem_uu_tien=float(row["diem_uu_tien"]),
            thang_diem=nv.THANG.get(row["phuong_thuc"], 30),
            co_anh_minh_chung=bool(row["ten_tep_minh_chung"]),
        )
    return res
