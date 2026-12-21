"""API D7. Mọi quyết định quyền lấy từ JWT và tài khoản hiện tại trong DB."""
import hmac
from typing import Literal, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.live_chat.kho_de_xuat import (
    Model, Sua, Tao, answer, audit, cfg, detail, expire, pii, query, receipt,
    require, save, sources_ok, write_content,
)
from ung_dung.luoc_do.khuon_mau import YeuCauGuiCauHoi
from ung_dung.tien_ich.bao_mat import (
    co_quyen_kiem_duyet_qa, kiem_tra_quyen_kiem_duyet_qa,
    lay_nguoi_dung_hien_tai_tuy_chon, lay_nguoi_dung_xac_thuc,
)

router = APIRouter(prefix="/api/v1/de-xuat-qa", tags=["Đề xuất QA"])


class Version(Model):
    phien_ban: int = Field(ge=1)


class Reason(Version):
    ly_do: str = Field(min_length=1, max_length=500)


class Publish(Version):
    da_xoa_pii: Literal[True]
    da_kiem_tra_can_cu: Literal[True]
    da_chon_pham_vi_han_dung: Literal[True]
    che_do: Literal["MOI", "THAY_THE_DE_XUAT_CU"] = "MOI"
    thay_the_id: UUID | None = None


class Report(Model):
    khoa_phien: str = Field(min_length=1, max_length=256)
    ma_phan_hoi: str = Field(pattern="^[a-f0-9]{64}$")


def actor(user):
    return UUID(str(user["ma_nguoi_dung"]))


def reviewer(user):
    return cfg.BAT_KIEM_DUYET_QA and co_quyen_kiem_duyet_qa(user)


def staff(user=Depends(lay_nguoi_dung_xac_thuc)):
    require(reviewer(user) or (cfg.BAT_DE_XUAT_QA_LIVE_CHAT and user["la_can_bo"]),
            "Không có quyền truy cập hàng đợi.", 403)
    return user


def review(user=Depends(kiem_tra_quyen_kiem_duyet_qa)):
    require(cfg.BAT_KIEM_DUYET_QA, "Chưa bật kiểm duyệt.", 404)
    require(not cfg.DONG_BANG_KHO_TRI_THUC, "Kho tri thức đang đóng băng.", 503)
    return user


def get_row(db, key, user, version=None):
    row = query(db, "SELECT * FROM public.de_xuat_hoi_dap WHERE ma_de_xuat=:id"
                + (" FOR UPDATE" if version is not None else ""), id=key).first()
    require(row and (reviewer(user) or row["nguoi_de_xuat_id"] == actor(user)), "Không tìm thấy đề xuất.", 404)
    require(version is None or version == row["phien_ban"], "Bản đã thay đổi. Hãy tải lại.", 409)
    return row


def transition(db, row, action, status, who, reason=None, feedback=None):
    result = query(db, """UPDATE public.de_xuat_hoi_dap SET trang_thai=:status,
        phien_ban=phien_ban+1, thoi_gian_cap_nhat=clock_timestamp(), ly_do_xu_ly=:reason,
        nguoi_duyet_id=CASE WHEN :publish THEN :who ELSE nguoi_duyet_id END,
        thoi_diem_xuat_ban=CASE WHEN :publish THEN now() ELSE thoi_diem_xuat_ban END,
        so_lan_bao_sai=CASE WHEN :publish THEN 0 ELSE so_lan_bao_sai END
        WHERE ma_de_xuat=:id RETURNING *""", status=status, reason=reason,
                   who=who, publish=status == "DA_XUAT_BAN", id=row["ma_de_xuat"]).one()
    audit(db, result, action, who, row["trang_thai"], reason, feedback)
    return result


@router.get("/thong-ke")
def stats(db: Session = Depends(lay_phien_csdl), user=Depends(lay_nguoi_dung_xac_thuc)):
    can_review = reviewer(user)
    can_create = cfg.BAT_DE_XUAT_QA_LIVE_CHAT and user["la_can_bo"]
    n = 0
    if can_review or can_create:
        expire(db)
        n = query(db, """SELECT count(*) AS n FROM public.de_xuat_hoi_dap
            WHERE trang_thai='CHO_RA_SOAT' AND (:all_rows OR nguoi_de_xuat_id=:uid)""",
                  all_rows=can_review, uid=actor(user)).one()["n"]
    return dict(cho_ra_soat=n, tao=can_create, duyet=can_review,
                xuat_ban=cfg.BAT_XUAT_BAN_QA_LIVE_CHAT, dong_bang=cfg.DONG_BANG_KHO_TRI_THUC)


@router.post("/tu-live-chat", status_code=201)
def create(body: Tao, db: Session = Depends(lay_phien_csdl), user=Depends(staff)):
    require(cfg.BAT_DE_XUAT_QA_LIVE_CHAT and user["la_can_bo"], "Chưa mở đề xuất.", 403)
    expire(db)
    allowed = query(db, """SELECT 1 FROM public.phien_ho_tro_truc_tiep p
        JOIN public.tin_nhan_ho_tro q ON q.phien_ho_tro_id=p.ma_phien_ho_tro
        JOIN public.tin_nhan_ho_tro a ON a.phien_ho_tro_id=p.ma_phien_ho_tro
        WHERE p.ma_phien_ho_tro=:session AND p.can_bo_phu_trach_id=:uid
          AND q.ma_tin_nhan=:question AND q.nguoi_gui_loai='NGUOI_DUNG'
          AND a.ma_tin_nhan=:reply AND a.nguoi_gui_loai='CAN_BO'
          AND a.nguoi_gui_id=:uid AND q.thoi_gian_gui<=a.thoi_gian_gui
        FOR SHARE OF p,q,a""", session=body.phien_ho_tro_id, question=body.tin_nhan_hoi_id,
                    reply=body.tin_nhan_tra_loi_id, uid=actor(user)).first()
    require(allowed, "Cần đúng phiên, câu hỏi và tin trả lời của bạn.", 403)
    return write_content(db, body, actor(user))


@router.get("/")
def listing(db: Session = Depends(lay_phien_csdl), user=Depends(staff)):
    expire(db)
    return query(db, """SELECT ma_de_xuat,cau_hoi_chuan,trang_thai,loai_kien_thuc,doi_tuong,
        so_lan_su_dung,so_lan_bao_sai,ngay_het_han,nguoi_de_xuat_id=:uid AS cua_toi
        FROM public.de_xuat_hoi_dap WHERE :can_review OR nguoi_de_xuat_id=:uid
        ORDER BY thoi_gian_cap_nhat DESC""", can_review=reviewer(user), uid=actor(user)).all()


@router.get("/tim-nguon")
def find_source(q: str, db: Session = Depends(lay_phien_csdl), user=Depends(staff)):
    expire(db)
    require(2 <= len(q.strip()) <= 100, "Nhập từ 2 đến 100 ký tự.")
    return query(db, """SELECT d.ma_doan AS doan_id,t.so_hieu,d.so_trang,
        d.duong_dan_tieu_de AS dieu_khoan, left(d.noi_dung,240) AS noi_dung
        FROM public.doan_tai_lieu d JOIN public.phien_ban_tai_lieu p ON p.ma_phien_ban=d.phien_ban_id
        JOIN public.tai_lieu t ON t.ma_tai_lieu=p.tai_lieu_id
        WHERE NOT t.da_xoa AND NOT t.la_thu_nghiem AND t.pham_vi_truy_cap='CONG_KHAI'
        AND p.trang_thai_hieu_luc='DA_XAC_MINH_HIEU_LUC' AND p.trang_thai_xu_ly='HOAN_TAT'
        AND (p.ngay_hieu_luc IS NULL OR p.ngay_hieu_luc<=CURRENT_DATE)
        AND (p.ngay_het_hieu_luc IS NULL OR p.ngay_het_hieu_luc>=CURRENT_DATE)
        AND EXISTS (SELECT 1 FROM public.tep_tai_lieu f WHERE f.phien_ban_id=p.ma_phien_ban
                    AND lower(f.loai_tep)='pdf')
        AND strpos(lower(concat_ws(' ',t.so_hieu,d.duong_dan_tieu_de,d.noi_dung)),lower(:q))>0
        ORDER BY t.so_hieu,d.so_trang,d.ma_doan LIMIT 40""", q=q.strip()).all()


@router.get("/{key}")
def read(key: UUID, db: Session = Depends(lay_phien_csdl), user=Depends(staff)):
    expire(db)
    return detail(db, get_row(db, key, user))


@router.get("/{key}/lich-su")
def history(key: UUID, db: Session = Depends(lay_phien_csdl), user=Depends(staff)):
    expire(db)
    get_row(db, key, user)
    return query(db, """SELECT h.hanh_dong,h.trang_thai_cu,h.trang_thai_moi,h.thoi_gian,
        h.ghi_chu,u.ho_va_ten FROM public.lich_su_duyet_hoi_dap h LEFT JOIN public.nguoi_dung u
        ON u.ma_nguoi_dung=h.nguoi_thuc_hien_id WHERE de_xuat_id=:id ORDER BY thoi_gian DESC""", id=key).all()


@router.patch("/{key}")
def edit(key: UUID, body: Sua, db: Session = Depends(lay_phien_csdl), user=Depends(staff)):
    expire(db)
    row = get_row(db, key, user, body.phien_ban)
    require(row["trang_thai"] in ("CHO_RA_SOAT", "YEU_CAU_CHINH_SUA"), "Không thể sửa bản này.", 409)
    require((row["nguoi_de_xuat_id"] == actor(user) and cfg.BAT_DE_XUAT_QA_LIVE_CHAT)
            or (reviewer(user) and not cfg.DONG_BANG_KHO_TRI_THUC), "Không có quyền chỉnh sửa.", 403)
    return write_content(db, body, actor(user), row)


@router.post("/{key}/gui-lai")
def resend(key: UUID, body: Version, db: Session = Depends(lay_phien_csdl), user=Depends(staff)):
    expire(db)
    row = get_row(db, key, user, body.phien_ban)
    require(cfg.BAT_DE_XUAT_QA_LIVE_CHAT and actor(user) == row["nguoi_de_xuat_id"], "Chỉ người đề xuất được gửi lại.", 403)
    require(row["trang_thai"] == "YEU_CAU_CHINH_SUA", "Không ở trạng thái cần sửa.", 409)
    result = transition(db, row, "GUI_LAI", "CHO_RA_SOAT", actor(user))
    save(db)
    return result


def independent(row, user):
    require(row["nguoi_de_xuat_id"] != actor(user), "Không thể tự duyệt đề xuất của mình.", 403)


@router.post("/{key}/duyet-xuat-ban")
def publish(key: UUID, body: Publish, db: Session = Depends(lay_phien_csdl), user=Depends(review)):
    require(cfg.BAT_XUAT_BAN_QA_LIVE_CHAT, "Chưa bật xuất bản.", 503)
    expire(db)
    row = get_row(db, key, user, body.phien_ban)
    independent(row, user)
    require(row["trang_thai"] == "CHO_RA_SOAT", "Bản không chờ duyệt.", 409)
    require(not pii(row), "Hãy xóa thông tin cá nhân trước khi duyệt.")
    until = row["ngay_het_han"]
    require(until or row["loai_kien_thuc"] != "HUONG_DAN_NGHIEP_VU", "Hướng dẫn cần hạn dùng.")
    require(not until or until > db.scalar(text("SELECT clock_timestamp()")), "Hạn dùng phải ở tương lai.")
    require(sources_ok(db, row), "Cần nguồn PDF công khai, đúng phiên bản và đã xác minh.")
    if body.che_do == "THAY_THE_DE_XUAT_CU":
        require(body.thay_the_id and body.thay_the_id != key, "Chọn bản cũ.")
        previous = query(db, "SELECT * FROM public.de_xuat_hoi_dap WHERE ma_de_xuat=:id FOR UPDATE",
                         id=body.thay_the_id).first()
        require(previous, "Không tìm thấy bản cũ.", 404)
        independent(previous, user)
        require(previous["trang_thai"] == "DA_XUAT_BAN", "Bản cũ đã ngừng sử dụng.", 409)
        transition(db, previous, "THU_HOI", "DA_THU_HOI", actor(user), f"Thay bằng {key}")
    try:
        result = transition(db, row, "DUYET_XUAT_BAN", "DA_XUAT_BAN", actor(user),
                            "Đã kiểm tra PII, căn cứ, phạm vi và hạn dùng.")
        save(db)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Đã có bản cùng câu hỏi và phạm vi. Hãy chọn thay thế.") from None
    return result


def decide(key, body, db, user, action, status):
    expire(db)
    row = get_row(db, key, user, body.phien_ban)
    independent(row, user)
    expected = "DA_XUAT_BAN" if action == "THU_HOI" else "CHO_RA_SOAT"
    require(row["trang_thai"] == expected, "Trạng thái không hợp lệ.", 409)
    result = transition(db, row, action, status, actor(user), body.ly_do)
    save(db)
    return result


@router.post("/{key}/yeu-cau-sua")
def request_edit(key: UUID, body: Reason, db: Session = Depends(lay_phien_csdl), user=Depends(review)):
    return decide(key, body, db, user, "YEU_CAU_SUA", "YEU_CAU_CHINH_SUA")


@router.post("/{key}/tu-choi")
def reject(key: UUID, body: Reason, db: Session = Depends(lay_phien_csdl), user=Depends(review)):
    return decide(key, body, db, user, "TU_CHOI", "TU_CHOI")


@router.post("/{key}/thu-hoi")
def withdraw(key: UUID, body: Reason, db: Session = Depends(lay_phien_csdl), user=Depends(review)):
    return decide(key, body, db, user, "THU_HOI", "DA_THU_HOI")


@router.post("/{key}/bao-sai")
def report(key: UUID, body: Report, db: Session = Depends(lay_phien_csdl)):
    require(cfg.BAT_XUAT_BAN_QA_LIVE_CHAT, "Chưa bật nguồn cán bộ.", 404)
    expire(db)
    row = query(db, """SELECT * FROM public.de_xuat_hoi_dap WHERE ma_de_xuat=:id
        AND trang_thai='DA_XUAT_BAN' FOR UPDATE""", id=key).first()
    require(row, "Bản đã ngừng sử dụng.", 404)
    require(hmac.compare_digest(receipt(row, body.khoa_phien), body.ma_phan_hoi),
            "Phản hồi không thuộc phiên này.", 403)
    require(not query(db, "SELECT 1 FROM public.lich_su_duyet_hoi_dap WHERE ma_bam_phan_hoi=:token",
                      token=body.ma_phan_hoi).first(), "Phiên này đã báo sai.", 409)
    count = row["so_lan_bao_sai"] + 1
    query(db, "UPDATE public.de_xuat_hoi_dap SET so_lan_bao_sai=:n WHERE ma_de_xuat=:id", n=count, id=key)
    if count >= 2:
        transition(db, row, "SINH_VIEN_BAO_SAI", "CHO_RA_SOAT", None,
                   "Hai phiên đã báo sai. Cần rà soát lại.", body.ma_phan_hoi)
    else:
        audit(db, row, "SINH_VIEN_BAO_SAI", old=row["trang_thai"], feedback=body.ma_phan_hoi)
    save(db)
    return {"da_ghi_nhan": True}


def question(yeu_cau: YeuCauGuiCauHoi, db: Session = Depends(lay_phien_csdl),
             nguoi_dung_xac_thuc: Optional[dict] = Depends(lay_nguoi_dung_hien_tai_tuy_chon)):
    result = xu_ly_cau_hoi_sinh_vien(yeu_cau, db=db, nguoi_dung_xac_thuc=nguoi_dung_xac_thuc)
    return answer(db, yeu_cau, result)
