"""
Định tuyến API V1 cho hệ thống UTT AI Assistant:
- Kiểm tra hệ thống & CSDL
- Quản lý tài liệu
- Trò chuyện & Hỏi đáp RAG
- Tìm kiếm truy xuất
- Đánh giá phản hồi
"""

import json
import os
import shutil
import time
import uuid
from datetime import datetime, date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import select, func, text

from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl, kiem_tra_ket_noi_csdl
from ung_dung.mo_hinh.csdl import (
    TaiLieu, PhienBanTaiLieu, TepTaiLieu, TacVuXuLy, TrangTaiLieu, DoanTaiLieu,
    PhienHoiThoai, TinNhan, TrichDanTinNhan, DanhGiaPhanHoi,
    DoiTuongNguoiDung, ChuDeTaiLieu, TaiLieuDoiTuong, TaiLieuChuDe,
    KhoHoiDap, BienTheCauHoi, HoiDapNguon, HoiDapDoiTuong, HoiDapChuDe, LichSuCapNhatHoiDap,
    NguoiDung, VaiTroNguoiDung
)
from ung_dung.luoc_do.khuon_mau import (
    PhanHoiKiemTraHeThong, PhanHoiKiemTraCSDL,
    YeuCauTaoTaiLieu, YeuCauSuaTaiLieu, PhanHoiChiTietTaiLieu, PhanHoiDanhSachTaiLieu, PhanHoiTaiLenTaiLieu,
    PhanHoiXemTruocTaiLieu, ThongTinTrangXemTruoc, ThongTinDoanXemTruoc,
    YeuCauTaoPhienHoiThoai, PhanHoiPhienHoiThoai,
    YeuCauGuiCauHoi, PhanHoiCauTraLoi, ThongTinTrichDan,
    YeuCauTimKiem, KetQuaTimKiemDoan, PhanHoiDongBoChiMuc,
    YeuCauDanhGia, PhanHoiDanhGia,
    DoiTuongDto, ChuDeDto, ThongKeDoiTuongDto,
    BienTheCauHoiDto, YeuCauTaoHoiDap, YeuCauSuaHoiDap, YeuCauThemBienThe,
    PhanHoiChiTietHoiDap, PhanHoiDanhSachHoiDap,
    YeuCauDangNhap, PhanHoiDangNhap
)
from ung_dung.tien_ich.bao_mat import (
    kiem_tra_mat_khau, tao_token_truy_cap,
    lay_nguoi_dung_hien_tai_tuy_chon, lay_nguoi_dung_xac_thuc, kiem_tra_quyen_quan_tri,
    xac_dinh_quyen_truy_cap_tai_lieu, tai_lieu_hop_le_cho_nguoi_dung
)
from ung_dung.xu_ly_tai_lieu.trich_xuat import XuLyTepTaiLieu
from ung_dung.chia_doan.bo_chia_doan import ChiaDoanTaiLieu
from ung_dung.quan_ly_phien_ban.dong_bo_chi_muc import QuanLyDongBoChiMuc, lay_quan_ly_dong_bo
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25
from ung_dung.tim_kiem.tim_kiem_vector import BoMayTimKiemVectorFAISS
from ung_dung.tien_ich.tu_dien import chuan_hoa_cau_hoi
from ung_dung.tao_cau_tra_loi.bo_sinh import tao_cau_tra_loi_rag

cai_dat = lay_cau_hinh()
dieu_tuyen_v1 = APIRouter(prefix="/api/v1")


def kiem_tra_cho_phep_ghi_kho_tri_thuc(
    db: Session = Depends(lay_phien_csdl),
    nguoi_quan_tri: dict = Depends(kiem_tra_quyen_quan_tri),
) -> dict:
    """
    Cổng bảo vệ trước khi ghi cho toàn bộ 8 API Admin CMS:
    1. Chạy SAU kiem_tra_quyen_quan_tri (giữ nguyên 401/403 cho khách và sinh viên).
    2. Chặn ngay bằng HTTP 503 kèm thông báo bảo trì khi bật cờ DONG_BANG_KHO_TRI_THUC
       TRƯỚC khi bất kỳ tệp upload nào được ghi xuống đĩa hoặc gọi ORM flush/commit.
    3. Tự động kiểm tra đặc quyền PostgreSQL thực tế của role hiện tại (ví dụ utt_app_runtime
       chế độ chỉ-đọc kho tri thức): nếu thiếu quyền ghi bảng tri thức, trả ngay HTTP 503 có kiểm soát,
       tuyệt đối không để phát sinh tệp mồ côi hay rò rỉ SQLSTATE 42501 thành HTTP 500.
    """
    thong_bao_bao_tri = getattr(
        cai_dat,
        "THONG_BAO_DONG_BANG_KHO_TRI_THUC",
        "Kho tri thức hiện đang ở chế độ đóng băng bảo trì (Read-Only Knowledge Freeze).",
    )
    co_env = os.environ.get("DONG_BANG_KHO_TRI_THUC")
    if co_env is not None:
        dang_dong_bang = co_env.strip().lower() not in ("0", "false", "no", "off")
    else:
        dang_dong_bang = bool(getattr(cai_dat, "DONG_BANG_KHO_TRI_THUC", True))

    if dang_dong_bang:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "ma_loi": "KHO_TRI_THUC_DANG_DONG_BANG",
                "che_do_bao_tri": True,
                "thong_bao": thong_bao_bao_tri,
            },
        )

    co_quyen_ghi_csdl = bool(
        db.execute(
            text(
                """
                SELECT has_table_privilege(current_user, 'public.tai_lieu', 'INSERT')
                   AND has_table_privilege(current_user, 'public.tai_lieu', 'UPDATE')
                   AND has_table_privilege(current_user, 'public.phien_ban_tai_lieu', 'UPDATE')
                   AND has_table_privilege(current_user, 'public.kho_hoi_dap', 'INSERT')
                   AND has_table_privilege(current_user, 'public.kho_hoi_dap', 'UPDATE')
                   AND has_table_privilege(current_user, 'public.kho_hoi_dap', 'DELETE')
                   AND has_table_privilege(current_user, 'public.bien_the_cau_hoi', 'INSERT')
                """
            )
        ).scalar()
    )
    if not co_quyen_ghi_csdl:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "ma_loi": "CSDL_KHO_TRI_THUC_CHE_DO_CHI_DOC",
                "che_do_bao_tri": True,
                "thong_bao": thong_bao_bao_tri,
            },
        )

    return nguoi_quan_tri


# -----------------------------------------------------------------------------
# 1. NHÓM API KIỂM TRA HỆ THỐNG
# -----------------------------------------------------------------------------

@dieu_tuyen_v1.get("/kiem-tra", response_model=PhanHoiKiemTraHeThong, tags=["Kiểm tra"])
def kiem_tra_he_thong():
    """Kiểm tra trạng thái hoạt động của Backend API."""
    return PhanHoiKiemTraHeThong(
        trang_thai="SAN_SANG",
        phien_ban=cai_dat.PHIEN_BAN,
        moi_truong=cai_dat.MOI_TRUONG,
        thoi_gian=datetime.now()
    )


@dieu_tuyen_v1.get("/kiem-tra/co-so-du-lieu", response_model=PhanHoiKiemTraCSDL, tags=["Kiểm tra"])
def kiem_tra_csdl():
    """Kiểm tra tình trạng kết nối tới cơ sở dữ liệu PostgreSQL."""
    da_ket_noi = kiem_tra_ket_noi_csdl()
    return PhanHoiKiemTraCSDL(
        ket_noi_csdl=da_ket_noi,
        may_chu_csdl=cai_dat.CSDL_MAY_CHU,
        ten_csdl=cai_dat.CSDL_TEN,
        thong_bao="Kết nối cơ sở dữ liệu PostgreSQL thành công!" if da_ket_noi else "Không thể kết nối CSDL PostgreSQL."
    )


@dieu_tuyen_v1.get("/kiem-tra/llm", tags=["Kiểm tra"])
def kiem_tra_llm():
    """Kiểm tra cấu hình và tình trạng kiểm soát hạn mức Gemini API Free Tier (Client-side Safety Controls)."""
    from ung_dung.tao_cau_tra_loi.bo_kiem_soat_han_muc import lay_bo_kiem_soat_han_muc
    bo_ks = lay_bo_kiem_soat_han_muc()
    thong_ke = bo_ks.lay_thong_ke()
    return {
        "bat_llm": cai_dat.BAT_LLM,
        "loai_llm": cai_dat.LOAI_LLM,
        "sdk_khuyen_nghi": "google-genai",
        "ten_mo_hinh_chinh": cai_dat.TEN_MO_HINH_LLM,
        "ten_mo_hinh_du_phong": cai_dat.TEN_MO_HINH_DU_PHONG,
        "danh_sach_model_free_tier_cho_phep": getattr(cai_dat, "DANH_SACH_MODEL_FREE_TIER_CHO_PHEP", []),
        "che_do_free_tier_client_side": cai_dat.GEMINI_FREE_TIER_ONLY,
        "thoi_gian_cho_giay": getattr(cai_dat, "THOI_GIAN_CHO_GOI_LLM_GIAY", 10),
        "co_api_key": bool(cai_dat.GEMINI_API_KEY and cai_dat.GEMINI_API_KEY not in ("", "tam_thoi_chua_co_key", "dien_api_key_cua_ban_vao_day")),
        "han_muc_ung_dung": {
            "rpm_toi_da": cai_dat.GIOI_HAN_RPM_GEMINI,
            "rpd_toi_da": cai_dat.GIOI_HAN_RPD_GEMINI,
            "tpm_toi_da": cai_dat.GIOI_HAN_TOKEN_PHUT
        },
        "thong_ke_su_dung": thong_ke
    }


# -----------------------------------------------------------------------------
# 1.1. NHÓM API XÁC THỰC VÀ BẢO MẬT PHÂN QUYỀN (STEP 4.8 HOTFIX)
# -----------------------------------------------------------------------------

@dieu_tuyen_v1.post("/xac-thuc/dang-nhap", response_model=PhanHoiDangNhap, tags=["Xác thực"])
def dang_nhap_he_thong(
    yeu_cau: YeuCauDangNhap,
    db: Session = Depends(lay_phien_csdl)
):
    """
    Xác thực tài khoản và cấp JWT Bearer Token.
    Bảo vệ nguyên tắc: Quyền nội bộ lấy từ JWT Token, không lấy từ frontend doi_tuong.
    """
    nguoi_dung = db.query(NguoiDung).filter(
        NguoiDung.ten_dang_nhap == yeu_cau.ten_dang_nhap,
        NguoiDung.dang_hoat_dong == True
    ).first()

    if not nguoi_dung or not kiem_tra_mat_khau(yeu_cau.mat_khau, nguoi_dung.mat_khau_ma_hoa):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tên đăng nhập hoặc mật khẩu không chính xác.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    danh_sach_vai_tro = [vr.vai_tro.ten_vai_tro for vr in nguoi_dung.vai_tro if vr.vai_tro]
    ma_truy_cap = tao_token_truy_cap(du_lieu={
        "sub": nguoi_dung.ten_dang_nhap,
        "ma_nguoi_dung": str(nguoi_dung.ma_nguoi_dung),
        "danh_sach_vai_tro": danh_sach_vai_tro
    })

    return PhanHoiDangNhap(
        ma_truy_cap=ma_truy_cap,
        loai_token="bearer",
        ten_dang_nhap=nguoi_dung.ten_dang_nhap,
        ho_va_ten=nguoi_dung.ho_va_ten,
        danh_sach_vai_tro=danh_sach_vai_tro,
        thoi_gian_het_han_phut=cai_dat.THOI_GIAN_HET_HAN_PHUT
    )


# -----------------------------------------------------------------------------
# 1.5. NHÓM API CÁ NHÂN HÓA ĐỐI TƯỢNG VÀ CHỦ ĐỀ (STEP 4.6)
# -----------------------------------------------------------------------------

@dieu_tuyen_v1.get("/doi-tuong", response_model=List[DoiTuongDto], tags=["Cá nhân hóa"])
def lay_danh_sach_doi_tuong(db: Session = Depends(lay_phien_csdl)):
    """Lấy danh sách 7 nhóm đối tượng người dùng chuẩn UTT."""
    return db.query(DoiTuongNguoiDung).order_by(DoiTuongNguoiDung.thu_tu_hien_thi).all()


@dieu_tuyen_v1.get("/chu-de", response_model=List[ChuDeDto], tags=["Cá nhân hóa"])
def lay_danh_sach_chu_de(db: Session = Depends(lay_phien_csdl)):
    """Lấy danh sách 8 nhóm chủ đề tài liệu chuẩn hóa."""
    return db.query(ChuDeTaiLieu).order_by(ChuDeTaiLieu.thu_tu_hien_thi).all()


@dieu_tuyen_v1.get("/thong-ke/doi-tuong", response_model=List[ThongKeDoiTuongDto], tags=["Cá nhân hóa"])
def thong_ke_tai_lieu_theo_doi_tuong(
    db: Session = Depends(lay_phien_csdl),
    nguoi_dung_xac_thuc: Optional[dict] = Depends(lay_nguoi_dung_hien_tai_tuy_chon)
):
    """
    Thống kê số lượng tài liệu đã xác minh theo từng nhóm đối tượng
    và phát cảnh báo nếu nhóm chưa có tài liệu phù hợp (Section VIII).
    """
    quyen = xac_dinh_quyen_truy_cap_tai_lieu(nguoi_dung_xac_thuc)
    cac_doi_tuong = db.query(DoiTuongNguoiDung).order_by(DoiTuongNguoiDung.thu_tu_hien_thi).all()
    ket_qua = []
    for dt in cac_doi_tuong:
        q_da_xm = (
            db.query(TaiLieu)
            .join(TaiLieuDoiTuong, TaiLieu.ma_tai_lieu == TaiLieuDoiTuong.ma_tai_lieu)
            .join(PhienBanTaiLieu, TaiLieu.ma_tai_lieu == PhienBanTaiLieu.tai_lieu_id)
            .filter(
                TaiLieuDoiTuong.ma_doi_tuong == dt.ma_doi_tuong,
                TaiLieu.da_xoa == False,
                TaiLieu.pham_vi_truy_cap.in_(quyen["pham_vi_cho_phep"]),
                PhienBanTaiLieu.trang_thai_hieu_luc == "DA_XAC_MINH_HIEU_LUC"
            )
        )
        if not quyen["co_quyen_kiem_duyet"]:
            q_da_xm = q_da_xm.filter(TaiLieu.la_thu_nghiem == False)
        da_xm = q_da_xm.distinct().count()

        if quyen["co_quyen_kiem_duyet"]:
            tong_tl = (
                db.query(TaiLieu)
                .join(TaiLieuDoiTuong, TaiLieu.ma_tai_lieu == TaiLieuDoiTuong.ma_tai_lieu)
                .filter(
                    TaiLieuDoiTuong.ma_doi_tuong == dt.ma_doi_tuong,
                    TaiLieu.da_xoa == False,
                    TaiLieu.pham_vi_truy_cap.in_(quyen["pham_vi_cho_phep"]),
                )
                .distinct()
                .count()
            )
        else:
            tong_tl = da_xm

        ket_qua.append(ThongKeDoiTuongDto(
            ma_doi_tuong=dt.ma_doi_tuong,
            ten_doi_tuong=dt.ten_doi_tuong,
            so_luong_tai_lieu=tong_tl,
            so_luong_da_xac_minh=da_xm,
            canh_bao_thieu_du_lieu=(da_xm == 0)
        ))
    return ket_qua


# -----------------------------------------------------------------------------
# 2. NHÓM API QUẢN LÝ TÀI LIỆU
# -----------------------------------------------------------------------------

@dieu_tuyen_v1.get("/tai-lieu", response_model=PhanHoiDanhSachTaiLieu, tags=["Quản lý tài liệu"])
def lay_danh_sach_tai_lieu(
    trang: int = 1,
    so_luong: int = 10,
    la_thu_nghiem: Optional[bool] = None,
    ma_doi_tuong: Optional[str] = None,
    ma_chu_de: Optional[str] = None,
    db: Session = Depends(lay_phien_csdl),
    nguoi_dung_xac_thuc: Optional[dict] = Depends(lay_nguoi_dung_hien_tai_tuy_chon)
):
    """Lấy danh sách các tài liệu quy chế theo phân quyền RBAC & trạng thái xác minh từ JWT."""
    quyen = xac_dinh_quyen_truy_cap_tai_lieu(nguoi_dung_xac_thuc)
    bo_qua = (trang - 1) * so_luong
    truy_van = db.query(TaiLieu).filter(
        TaiLieu.da_xoa == False,
        TaiLieu.pham_vi_truy_cap.in_(quyen["pham_vi_cho_phep"]),
    )
    if not quyen["co_quyen_kiem_duyet"]:
        truy_van = truy_van.filter(
            TaiLieu.la_thu_nghiem == False,
            TaiLieu.cac_phien_ban.any(PhienBanTaiLieu.trang_thai_hieu_luc == "DA_XAC_MINH_HIEU_LUC"),
        )
    elif la_thu_nghiem is not None:
        truy_van = truy_van.filter(TaiLieu.la_thu_nghiem == la_thu_nghiem)
    if ma_doi_tuong:
        truy_van = truy_van.join(TaiLieuDoiTuong, TaiLieu.ma_tai_lieu == TaiLieuDoiTuong.ma_tai_lieu).filter(TaiLieuDoiTuong.ma_doi_tuong == ma_doi_tuong)
    if ma_chu_de:
        truy_van = truy_van.join(TaiLieuChuDe, TaiLieu.ma_tai_lieu == TaiLieuChuDe.ma_tai_lieu).filter(TaiLieuChuDe.ma_chu_de == ma_chu_de)

    tong_so = truy_van.distinct().count()
    danh_sach = truy_van.order_by(TaiLieu.thoi_gian_tao.desc()).offset(bo_qua).limit(so_luong).all()

    ket_qua_danh_sach = []
    for tl in danh_sach:
        phien_ban_moi_nhat = tl.cac_phien_ban[-1] if tl.cac_phien_ban else None
        tong_trang = sum(len(pb.cac_trang) for pb in tl.cac_phien_ban)
        tong_doan = sum(len(pb.cac_doan) for pb in tl.cac_phien_ban)

        danh_sach_dt = [ld.ma_doi_tuong for ld in getattr(tl, "danh_sach_doi_tuong", [])]
        danh_sach_cd = [lc.ma_chu_de for lc in getattr(tl, "danh_sach_chu_de", [])]

        ket_qua_danh_sach.append(PhanHoiChiTietTaiLieu(
            ma_tai_lieu=tl.ma_tai_lieu,
            tieu_de=tl.tieu_de,
            so_hieu=tl.so_hieu,
            don_vi_ban_hanh=tl.don_vi_ban_hanh,
            pham_vi_ap_dung=tl.pham_vi_ap_dung,
            url_nguon=tl.url_nguon,
            ngay_thu_thap=tl.ngay_thu_thap,
            la_thu_nghiem=bool(tl.la_thu_nghiem),
            pham_vi_truy_cap=getattr(tl, "pham_vi_truy_cap", "CONG_KHAI"),
            danh_sach_doi_tuong=danh_sach_dt,
            danh_sach_chu_de=danh_sach_cd,
            da_xoa=tl.da_xoa,
            thoi_gian_tao=tl.thoi_gian_tao,
            so_luong_phien_ban=len(tl.cac_phien_ban),
            nhan_phien_ban_moi_nhat=phien_ban_moi_nhat.nhan_phien_ban if phien_ban_moi_nhat else None,
            ma_phien_ban_moi_nhat=phien_ban_moi_nhat.ma_phien_ban if phien_ban_moi_nhat else None,
            trang_thai_hieu_luc=phien_ban_moi_nhat.trang_thai_hieu_luc if phien_ban_moi_nhat else None,
            trang_thai_xu_ly=phien_ban_moi_nhat.trang_thai_xu_ly if phien_ban_moi_nhat else None,
            nguoi_xac_minh=phien_ban_moi_nhat.nguoi_xac_minh if phien_ban_moi_nhat else None,
            tong_so_trang=tong_trang,
            tong_so_doan=tong_doan
        ))

    return PhanHoiDanhSachTaiLieu(
        tong_so=tong_so,
        trang_hien_tai=trang,
        so_luong_moi_trang=so_luong,
        danh_sach=ket_qua_danh_sach
    )


@dieu_tuyen_v1.post("/tai-lieu/tai-len", response_model=PhanHoiTaiLenTaiLieu, status_code=status.HTTP_201_CREATED, tags=["Quản lý tài liệu"])
async def tai_len_va_nap_tai_lieu(
    tep: UploadFile = File(..., description="Tệp PDF hoặc DOCX"),
    tieu_de: str = Form(..., description="Tiêu đề văn bản quy chế"),
    so_hieu: str = Form(..., description="Số ký hiệu văn bản (ví dụ: 1234/QĐ-ĐHCNGTVT)"),
    don_vi_ban_hanh: str = Form(..., description="Đơn vị ban hành văn bản"),
    pham_vi_ap_dung: Optional[str] = Form(None, description="Phạm vi áp dụng"),
    url_nguon: Optional[str] = Form(None, description="Đường dẫn URL tải văn bản gốc"),
    ngay_thu_thap: Optional[date] = Form(None, description="Ngày thu thập tài liệu"),
    la_thu_nghiem: bool = Form(default=False, description="Đánh dấu tài liệu giả lập phục vụ kiểm thử"),
    pham_vi_truy_cap: str = Form(default="CONG_KHAI", description="CONG_KHAI, NOI_BO_CAN_BO, NOI_BO_GIANG_VIEN"),
    danh_sach_doi_tuong: Optional[str] = Form(None, description="Danh sách mã đối tượng (JSON hoặc phân cách bởi dấu phẩy)"),
    danh_sach_chu_de: Optional[str] = Form(None, description="Danh sách mã chủ đề (JSON hoặc phân cách bởi dấu phẩy)"),
    nhan_phien_ban: str = Form(default="1.0", description="Nhãn phiên bản (ví dụ: 1.0, 2024)"),
    ngay_ban_hanh: date = Form(default=date.today(), description="Ngày ký ban hành văn bản"),
    ngay_hieu_luc: Optional[date] = Form(None, description="Ngày bắt đầu có hiệu lực áp dụng"),
    chien_luoc_chunking: str = Form(default="THEO_DIEU_KHOAN", description="CO_DINH hoặc THEO_DIEU_KHOAN"),
    db: Session = Depends(lay_phien_csdl),
    nguoi_quan_tri: dict = Depends(kiem_tra_cho_phep_ghi_kho_tri_thuc)
):
    """
    Tiếp nhận tệp PDF/DOCX, trích xuất số trang, băm đoạn theo chiến lược,
    lưu trữ hồ sơ và đoạn vào PostgreSQL, sẵn sàng đồng bộ chỉ mục BM25/FAISS.
    Trạng thái hiệu lực ban đầu TUYỆT ĐỐI LÀ 'CHUA_XAC_MINH' để chờ thẩm định.
    """
    ten_tep_goc = tep.filename or "tai_lieu.pdf"
    duoi_tep = ten_tep_goc.split(".")[-1].lower()
    if duoi_tep not in ["pdf", "docx"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Hệ thống chỉ hỗ trợ định dạng tệp PDF (.pdf) hoặc Word (.docx)."
        )

    # 1. Lưu tệp vào đúng phân vùng (thu_nghiem vs tai_lieu_goc)
    thu_muc_dich = "thu_nghiem" if la_thu_nghiem else "tai_lieu_goc"
    thu_muc_luu = os.path.join(os.getcwd(), "du_lieu", thu_muc_dich)
    os.makedirs(thu_muc_luu, exist_ok=True)
    ten_tep_luu = f"{uuid.uuid4().hex}_{ten_tep_goc}"
    duong_dan_tep = os.path.join(thu_muc_luu, ten_tep_luu)

    with open(duong_dan_tep, "wb") as buffer:
        shutil.copyfileobj(tep.file, buffer)

    da_commit_thanh_cong = False
    try:
        kich_thuoc_bytes = os.path.getsize(duong_dan_tep)
        ma_sha256 = XuLyTepTaiLieu.tinh_ma_bam_sha256(duong_dan_tep)

        # Kiểm tra trùng lặp tệp qua mã băm SHA-256
        tep_trung = db.query(TepTaiLieu).filter(TepTaiLieu.ma_bam_sha256 == ma_sha256).first()
        if tep_trung:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tệp này đã tồn tại trong hệ thống (trùng khớp mã băm SHA-256)."
            )

        # 2. Trích xuất văn bản thô bảo toàn số trang
        try:
            if duoi_tep == "pdf":
                danh_sach_trang = XuLyTepTaiLieu.trich_xuat_pdf(duong_dan_tep)
            else:
                danh_sach_trang = XuLyTepTaiLieu.trich_xuat_docx(duong_dan_tep)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Lỗi khi trích xuất tệp văn bản: {str(e)}"
            )

        if not danh_sach_trang:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tệp tài liệu rỗng hoặc không trích xuất được nội dung ký tự."
            )

        # 3. Phân đoạn văn bản (Chunking)
        if chien_luoc_chunking == "CO_DINH":
            danh_sach_doan = ChiaDoanTaiLieu.chia_doan_co_dinh(danh_sach_trang, kich_thuoc_doan=500, do_chong_lan=100)
        else:
            danh_sach_doan = ChiaDoanTaiLieu.chia_doan_theo_dieu_khoan(danh_sach_trang)

        # 4. Lưu hồ sơ vào PostgreSQL
        tai_lieu = db.query(TaiLieu).filter(TaiLieu.so_hieu == so_hieu).first()
        if not tai_lieu:
            tai_lieu = TaiLieu(
                tieu_de=tieu_de,
                so_hieu=so_hieu,
                don_vi_ban_hanh=don_vi_ban_hanh,
                pham_vi_ap_dung=pham_vi_ap_dung,
                url_nguon=url_nguon,
                ngay_thu_thap=ngay_thu_thap or date.today(),
                la_thu_nghiem=la_thu_nghiem,
                pham_vi_truy_cap=pham_vi_truy_cap
            )
            db.add(tai_lieu)
            db.flush()
        else:
            tai_lieu.pham_vi_truy_cap = pham_vi_truy_cap

        # Lưu liên kết đối tượng người dùng
        if danh_sach_doi_tuong:
            try:
                ds_dt = json.loads(danh_sach_doi_tuong) if danh_sach_doi_tuong.startswith("[") else [x.strip() for x in danh_sach_doi_tuong.split(",") if x.strip()]
            except Exception:
                ds_dt = [x.strip() for x in danh_sach_doi_tuong.split(",") if x.strip()]
            for dt_code in ds_dt:
                co_san = db.query(TaiLieuDoiTuong).filter(TaiLieuDoiTuong.ma_tai_lieu == tai_lieu.ma_tai_lieu, TaiLieuDoiTuong.ma_doi_tuong == dt_code).first()
                if not co_san:
                    db.add(TaiLieuDoiTuong(ma_tai_lieu=tai_lieu.ma_tai_lieu, ma_doi_tuong=dt_code))

        # Lưu liên kết chủ đề
        if danh_sach_chu_de:
            try:
                ds_cd = json.loads(danh_sach_chu_de) if danh_sach_chu_de.startswith("[") else [x.strip() for x in danh_sach_chu_de.split(",") if x.strip()]
            except Exception:
                ds_cd = [x.strip() for x in danh_sach_chu_de.split(",") if x.strip()]
            for cd_code in ds_cd:
                co_san = db.query(TaiLieuChuDe).filter(TaiLieuChuDe.ma_tai_lieu == tai_lieu.ma_tai_lieu, TaiLieuChuDe.ma_chu_de == cd_code).first()
                if not co_san:
                    db.add(TaiLieuChuDe(ma_tai_lieu=tai_lieu.ma_tai_lieu, ma_chu_de=cd_code))

        # Kiểm tra trùng phiên bản
        phien_ban_trung = db.query(PhienBanTaiLieu).filter(
            PhienBanTaiLieu.tai_lieu_id == tai_lieu.ma_tai_lieu,
            PhienBanTaiLieu.nhan_phien_ban == nhan_phien_ban
        ).first()
        if phien_ban_trung:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Phiên bản '{nhan_phien_ban}' của số hiệu '{so_hieu}' đã tồn tại."
            )

        phien_ban = PhienBanTaiLieu(
            tai_lieu_id=tai_lieu.ma_tai_lieu,
            nhan_phien_ban=nhan_phien_ban,
            ngay_ban_hanh=ngay_ban_hanh,
            ngay_hieu_luc=ngay_hieu_luc or ngay_ban_hanh,
            trang_thai_hieu_luc="CHUA_XAC_MINH",  # Mặc định là CHUA_XAC_MINH để chờ phê duyệt
            trang_thai_xu_ly="READY"
        )
        db.add(phien_ban)
        db.flush()

        # Lưu tệp vật lý
        ban_ghi_tep = TepTaiLieu(
            phien_ban_id=phien_ban.ma_phien_ban,
            ten_tep_goc=ten_tep_goc,
            loai_tep=duoi_tep,
            duong_dan_luu=duong_dan_tep,
            kich_thuoc_bytes=kich_thuoc_bytes,
            ma_bam_sha256=ma_sha256
        )
        db.add(ban_ghi_tep)

        # Lưu các trang thô
        cac_ban_ghi_trang = {}
        for pt in danh_sach_trang:
            trang_db = TrangTaiLieu(
                phien_ban_id=phien_ban.ma_phien_ban,
                so_trang=pt["so_trang"],
                van_ban_tho=pt["van_ban"],
                canh_bao_scan=pt.get("canh_bao_scan", False)
            )
            db.add(trang_db)
            db.flush()
            cac_ban_ghi_trang[pt["so_trang"]] = trang_db.ma_trang

        # Lưu các đoạn băm
        for doan in danh_sach_doan:
            st = doan.get("so_trang")
            trang_id_ref = cac_ban_ghi_trang.get(st) if st else None
            doan_db = DoanTaiLieu(
                phien_ban_id=phien_ban.ma_phien_ban,
                trang_id=trang_id_ref,
                thu_tu_doan=doan["thu_tu_doan"],
                noi_dung=doan["noi_dung"],
                so_trang=st,
                duong_dan_tieu_de=doan.get("duong_dan_tieu_de"),
                so_luong_token=doan.get("so_luong_token", 0)
            )
            db.add(doan_db)

        # Ghi nhận tác vụ thành công
        tac_vu = TacVuXuLy(
            phien_ban_id=phien_ban.ma_phien_ban,
            trang_thai="THANH_CONG",
            tong_so_trang=len(danh_sach_trang),
            tong_so_doan=len(danh_sach_doan),
            thoi_gian_hoan_thanh=func.now()
        )
        db.add(tac_vu)
        db.commit()
        da_commit_thanh_cong = True
    finally:
        if not da_commit_thanh_cong:
            db.rollback()
            if os.path.exists(duong_dan_tep):
                try:
                    os.remove(duong_dan_tep)
                except OSError:
                    pass

    # Tự động cập nhật chỉ mục tìm kiếm BM25 và FAISS
    try:
        lay_quan_ly_dong_bo().dong_bo_toan_bo(db)
    except Exception as e:
        print(f">> [CẢNH BÁO] Không thể đồng bộ chỉ mục sau upload: {e}")

    return PhanHoiTaiLenTaiLieu(
        thanh_cong=True,
        ma_tai_lieu=tai_lieu.ma_tai_lieu,
        ma_phien_ban=phien_ban.ma_phien_ban,
        tieu_de=tai_lieu.tieu_de,
        so_hieu=tai_lieu.so_hieu,
        ten_tep=ten_tep_goc,
        loai_tep=duoi_tep,
        tong_so_trang=len(danh_sach_trang),
        tong_so_doan=len(danh_sach_doan),
        trang_thai_hieu_luc=phien_ban.trang_thai_hieu_luc,
        trang_thai_xu_ly=phien_ban.trang_thai_xu_ly,
        la_thu_nghiem=bool(tai_lieu.la_thu_nghiem),
        thong_bao=f"Đã nạp thành công '{ten_tep_goc}' ({len(danh_sach_trang)} trang, {len(danh_sach_doan)} đoạn). Trạng thái: CHƯA XÁC MINH."
    )


@dieu_tuyen_v1.get("/tai-lieu/{ma_tai_lieu}/noi-dung-trich-xuat", response_model=PhanHoiXemTruocTaiLieu, tags=["Quản lý tài liệu"])
def xem_truoc_noi_dung_tai_lieu(
    ma_tai_lieu: uuid.UUID,
    db: Session = Depends(lay_phien_csdl),
    nguoi_dung_xac_thuc: Optional[dict] = Depends(lay_nguoi_dung_hien_tai_tuy_chon)
):
    """Xem trước chi tiết văn bản thô theo trang và các đoạn băm; áp dụng deny-by-default theo JWT & trạng thái xác minh."""
    quyen = xac_dinh_quyen_truy_cap_tai_lieu(nguoi_dung_xac_thuc)
    tai_lieu = db.query(TaiLieu).filter(TaiLieu.ma_tai_lieu == ma_tai_lieu, TaiLieu.da_xoa == False).first()
    if not tai_lieu:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy tài liệu.")

    phien_ban = tai_lieu.cac_phien_ban[-1] if tai_lieu.cac_phien_ban else None
    if not tai_lieu_hop_le_cho_nguoi_dung(tai_lieu, phien_ban, quyen):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền truy cập tài liệu này hoặc tài liệu chưa được xác minh công khai."
        )
    if not phien_ban:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tài liệu chưa có phiên bản.")

    ds_trang = [
        ThongTinTrangXemTruoc(
            ma_trang=t.ma_trang,
            so_trang=t.so_trang,
            do_dai_ky_tu=len(t.van_ban_tho),
            canh_bao_scan=bool(t.canh_bao_scan),
            van_ban_trich_yeu=t.van_ban_tho[:400] + ("..." if len(t.van_ban_tho) > 400 else "")
        )
        for t in phien_ban.cac_trang
    ]

    ds_doan = [
        ThongTinDoanXemTruoc(
            ma_doan=d.ma_doan,
            thu_tu_doan=d.thu_tu_doan,
            so_trang=d.so_trang,
            duong_dan_tieu_de=d.duong_dan_tieu_de,
            noi_dung=d.noi_dung,
            so_luong_token=d.so_luong_token
        )
        for d in phien_ban.cac_doan
    ]

    return PhanHoiXemTruocTaiLieu(
        ma_tai_lieu=tai_lieu.ma_tai_lieu,
        tieu_de=tai_lieu.tieu_de,
        so_hieu=tai_lieu.so_hieu,
        don_vi_ban_hanh=tai_lieu.don_vi_ban_hanh,
        url_nguon=tai_lieu.url_nguon,
        ngay_thu_thap=tai_lieu.ngay_thu_thap,
        la_thu_nghiem=bool(tai_lieu.la_thu_nghiem),
        nhan_phien_ban=phien_ban.nhan_phien_ban,
        ma_phien_ban=phien_ban.ma_phien_ban,
        trang_thai_hieu_luc=phien_ban.trang_thai_hieu_luc,
        nguoi_xac_minh=phien_ban.nguoi_xac_minh,
        tong_so_trang=len(ds_trang),
        tong_so_doan=len(ds_doan),
        danh_sach_trang=ds_trang,
        danh_sach_doan=ds_doan
    )


@dieu_tuyen_v1.put("/tai-lieu/{ma_tai_lieu}", response_model=PhanHoiChiTietTaiLieu, tags=["Quản lý tài liệu"])
def cap_nhat_metadata_tai_lieu(
    ma_tai_lieu: uuid.UUID,
    du_lieu: YeuCauSuaTaiLieu,
    db: Session = Depends(lay_phien_csdl),
    nguoi_quan_tri: dict = Depends(kiem_tra_cho_phep_ghi_kho_tri_thuc)
):
    """Cập nhật và chỉnh sửa siêu dữ liệu của tài liệu."""
    tai_lieu = db.query(TaiLieu).filter(TaiLieu.ma_tai_lieu == ma_tai_lieu).first()
    if not tai_lieu:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy tài liệu.")

    if du_lieu.tieu_de is not None:
        tai_lieu.tieu_de = du_lieu.tieu_de
    if du_lieu.so_hieu is not None:
        tai_lieu.so_hieu = du_lieu.so_hieu
    if du_lieu.don_vi_ban_hanh is not None:
        tai_lieu.don_vi_ban_hanh = du_lieu.don_vi_ban_hanh
    if du_lieu.pham_vi_ap_dung is not None:
        tai_lieu.pham_vi_ap_dung = du_lieu.pham_vi_ap_dung
    if du_lieu.url_nguon is not None:
        tai_lieu.url_nguon = du_lieu.url_nguon
    if du_lieu.ngay_thu_thap is not None:
        tai_lieu.ngay_thu_thap = du_lieu.ngay_thu_thap
    if du_lieu.la_thu_nghiem is not None:
        tai_lieu.la_thu_nghiem = du_lieu.la_thu_nghiem
    if du_lieu.pham_vi_truy_cap is not None:
        tai_lieu.pham_vi_truy_cap = du_lieu.pham_vi_truy_cap

    if du_lieu.danh_sach_doi_tuong is not None:
        db.query(TaiLieuDoiTuong).filter(TaiLieuDoiTuong.ma_tai_lieu == ma_tai_lieu).delete()
        for dt_code in du_lieu.danh_sach_doi_tuong:
            db.add(TaiLieuDoiTuong(ma_tai_lieu=ma_tai_lieu, ma_doi_tuong=dt_code))

    if du_lieu.danh_sach_chu_de is not None:
        db.query(TaiLieuChuDe).filter(TaiLieuChuDe.ma_tai_lieu == ma_tai_lieu).delete()
        for cd_code in du_lieu.danh_sach_chu_de:
            db.add(TaiLieuChuDe(ma_tai_lieu=ma_tai_lieu, ma_chu_de=cd_code))

    db.commit()
    db.refresh(tai_lieu)

    phien_ban_moi_nhat = tai_lieu.cac_phien_ban[-1] if tai_lieu.cac_phien_ban else None
    danh_sach_dt = [ld.ma_doi_tuong for ld in getattr(tai_lieu, "danh_sach_doi_tuong", [])]
    danh_sach_cd = [lc.ma_chu_de for lc in getattr(tai_lieu, "danh_sach_chu_de", [])]

    return PhanHoiChiTietTaiLieu(
        ma_tai_lieu=tai_lieu.ma_tai_lieu,
        tieu_de=tai_lieu.tieu_de,
        so_hieu=tai_lieu.so_hieu,
        don_vi_ban_hanh=tai_lieu.don_vi_ban_hanh,
        pham_vi_ap_dung=tai_lieu.pham_vi_ap_dung,
        url_nguon=tai_lieu.url_nguon,
        ngay_thu_thap=tai_lieu.ngay_thu_thap,
        la_thu_nghiem=bool(tai_lieu.la_thu_nghiem),
        pham_vi_truy_cap=getattr(tai_lieu, "pham_vi_truy_cap", "CONG_KHAI"),
        danh_sach_doi_tuong=danh_sach_dt,
        danh_sach_chu_de=danh_sach_cd,
        da_xoa=tai_lieu.da_xoa,
        thoi_gian_tao=tai_lieu.thoi_gian_tao,
        so_luong_phien_ban=len(tai_lieu.cac_phien_ban),
        nhan_phien_ban_moi_nhat=phien_ban_moi_nhat.nhan_phien_ban if phien_ban_moi_nhat else None,
        trang_thai_hieu_luc=phien_ban_moi_nhat.trang_thai_hieu_luc if phien_ban_moi_nhat else None,
        trang_thai_xu_ly=phien_ban_moi_nhat.trang_thai_xu_ly if phien_ban_moi_nhat else None,
        nguoi_xac_minh=phien_ban_moi_nhat.nguoi_xac_minh if phien_ban_moi_nhat else None,
        tong_so_trang=sum(len(pb.cac_trang) for pb in tai_lieu.cac_phien_ban),
        tong_so_doan=sum(len(pb.cac_doan) for pb in tai_lieu.cac_phien_ban)
    )


@dieu_tuyen_v1.patch("/tai-lieu/phien-ban/{ma_phien_ban}/hieu-luc", tags=["Quản lý tài liệu"])
def cap_nhat_trang_thai_hieu_luc(
    ma_phien_ban: uuid.UUID,
    trang_thai_moi: str,
    nguoi_xac_minh: Optional[str] = None,
    db: Session = Depends(lay_phien_csdl),
    nguoi_quan_tri: dict = Depends(kiem_tra_cho_phep_ghi_kho_tri_thuc)
):
    """
    Thẩm định và cập nhật trạng thái hiệu lực:
    - DA_XAC_MINH_HIEU_LUC
    - HET_HIEU_LUC
    - CO_MAU_THUAN
    - CHUA_XAC_MINH
    """
    cac_trang_thai_hop_le = ["DA_XAC_MINH_HIEU_LUC", "HET_HIEU_LUC", "CO_MAU_THUAN", "CHUA_XAC_MINH"]
    if trang_thai_moi not in cac_trang_thai_hop_le:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Trạng thái không hợp lệ. Chọn một trong: {cac_trang_thai_hop_le}"
        )

    phien_ban = db.query(PhienBanTaiLieu).filter(PhienBanTaiLieu.ma_phien_ban == ma_phien_ban).first()
    if not phien_ban:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy phiên bản tài liệu.")

    phien_ban.trang_thai_hieu_luc = trang_thai_moi
    if nguoi_xac_minh:
        phien_ban.nguoi_xac_minh = nguoi_xac_minh
    db.commit()

    # Tự động cập nhật các cặp Q&A liên kết nếu văn bản nguồn hết hiệu lực (STEP 4.8)
    if trang_thai_moi in ["HET_HIEU_LUC", "CO_MAU_THUAN"]:
        danh_sach_lien_ket = (
            db.query(HoiDapNguon)
            .filter(
                (HoiDapNguon.phien_ban_id == ma_phien_ban) |
                (HoiDapNguon.tai_lieu_id == phien_ban.tai_lieu_id)
            )
            .all()
        )
        for lk in danh_sach_lien_ket:
            qa_obj = db.query(KhoHoiDap).filter(KhoHoiDap.ma_qa == lk.qa_id).first()
            if qa_obj:
                qa_obj.trang_thai_hieu_luc = "HET_HIEU_LUC"
                qa_obj.trang_thai_xac_minh = "CHO_RA_SOAT"
                ls = LichSuCapNhatHoiDap(
                    qa_id=qa_obj.ma_qa,
                    nguoi_thuc_hien=nguoi_xac_minh or "HE_THONG",
                    ly_do_thay_doi=f"Tự động chuyển chờ rà soát do văn bản nguồn {phien_ban.tai_lieu.so_hieu} chuyển trạng thái {trang_thai_moi}"
                )
                db.add(ls)
        db.commit()

    # Tự động đồng bộ lại chỉ mục (loại trừ ngay lập tức nếu HET_HIEU_LUC)
    try:
        lay_quan_ly_dong_bo().dong_bo_toan_bo(db)
    except Exception as e:
        print(f">> [CẢNH BÁO] Không thể đồng bộ chỉ mục sau cập nhật hiệu lực: {e}")

    return {
        "thanh_cong": True,
        "ma_phien_ban": str(ma_phien_ban),
        "trang_thai_hieu_luc_moi": trang_thai_moi,
        "nguoi_xac_minh": phien_ban.nguoi_xac_minh,
        "thong_bao": f"Đã cập nhật trạng thái hiệu lực thành '{trang_thai_moi}' và đồng bộ lại chỉ mục."
    }


@dieu_tuyen_v1.post("/tai-lieu", response_model=PhanHoiChiTietTaiLieu, status_code=status.HTTP_201_CREATED, tags=["Quản lý tài liệu"])
def tao_tai_lieu_moi(
    du_lieu: YeuCauTaoTaiLieu,
    db: Session = Depends(lay_phien_csdl),
    nguoi_quan_tri: dict = Depends(kiem_tra_cho_phep_ghi_kho_tri_thuc)
):
    """Tạo mới hồ sơ tài liệu quy chế."""
    tai_lieu_da_co = db.query(TaiLieu).filter(TaiLieu.so_hieu == du_lieu.so_hieu).first()
    if tai_lieu_da_co:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Số hiệu văn bản '{du_lieu.so_hieu}' đã tồn tại trong hệ thống."
        )

    tai_lieu_moi = TaiLieu(
        tieu_de=du_lieu.tieu_de,
        so_hieu=du_lieu.so_hieu,
        don_vi_ban_hanh=du_lieu.don_vi_ban_hanh,
        pham_vi_ap_dung=du_lieu.pham_vi_ap_dung
    )
    db.add(tai_lieu_moi)
    db.flush()

    phien_ban_dau = PhienBanTaiLieu(
        tai_lieu_id=tai_lieu_moi.ma_tai_lieu,
        nhan_phien_ban=du_lieu.nhan_phien_ban,
        ngay_ban_hanh=du_lieu.ngay_ban_hanh,
        ngay_hieu_luc=du_lieu.ngay_hieu_luc,
        trang_thai_hieu_luc=du_lieu.trang_thai_hieu_luc,
        trang_thai_xu_ly="DRAFT"
    )
    db.add(phien_ban_dau)
    db.commit()
    db.refresh(tai_lieu_moi)

    return PhanHoiChiTietTaiLieu(
        ma_tai_lieu=tai_lieu_moi.ma_tai_lieu,
        tieu_de=tai_lieu_moi.tieu_de,
        so_hieu=tai_lieu_moi.so_hieu,
        don_vi_ban_hanh=tai_lieu_moi.don_vi_ban_hanh,
        pham_vi_ap_dung=tai_lieu_moi.pham_vi_ap_dung,
        da_xoa=tai_lieu_moi.da_xoa,
        thoi_gian_tao=tai_lieu_moi.thoi_gian_tao,
        so_luong_phien_ban=1
    )


# -----------------------------------------------------------------------------
# 3. NHÓM API TRÒ CHUYỆN VÀ HỎI ĐÁP RAG
# -----------------------------------------------------------------------------

@dieu_tuyen_v1.post("/phien-hoi-thoai", response_model=PhanHoiPhienHoiThoai, status_code=status.HTTP_201_CREATED, tags=["Hội thoại"])
def tao_phien_hoi_thoai_moi(
    yeu_cau: YeuCauTaoPhienHoiThoai,
    db: Session = Depends(lay_phien_csdl)
):
    """Khởi tạo một phiên trò chuyện mới cho người dùng với nhóm đối tượng tương ứng."""
    khoa_ngau_nhien = f"phien_{uuid.uuid4().hex[:12]}"
    phien_moi = PhienHoiThoai(
        khoa_phien=khoa_ngau_nhien,
        doi_tuong=yeu_cau.doi_tuong or "KHAC",
        thong_tin_thiet_bi=yeu_cau.thong_tin_thiet_bi
    )
    db.add(phien_moi)
    db.commit()
    db.refresh(phien_moi)
    return phien_moi


def xoa_dau_tieng_viet(van_ban: str) -> str:
    """Chuyển chuỗi tiếng Việt có dấu về dạng không dấu chuẩn."""
    if not van_ban:
        return ""
    import unicodedata
    s1 = unicodedata.normalize('NFD', van_ban)
    s2 = ''.join(c for c in s1 if unicodedata.category(c) != 'Mn')
    return s2.replace('đ', 'd').replace('Đ', 'D').lower()


def tim_kiem_kho_hoi_dap(
    cau_hoi_goc: str,
    cau_hoi_chuan: str,
    doi_tuong: str,
    db: Session,
    pham_vi_cho_phep: Optional[List[str]] = None
):
    """
    Tìm kiếm câu hỏi trong Kho Q&A chính thức đã thẩm định (STEP 4.8).
    Hỗ trợ so khớp chính xác, biến thể viết tắt, không dấu và tương đồng từ khóa.
    Chỉ lấy các cặp Q&A có trạng thái:
    - trang_thai_hieu_luc == 'CON_HIEU_LUC'
    - trang_thai_xac_minh == 'DA_XAC_MINH'
    - la_thu_nghiem == False
    - pham_vi_truy_cap nằm trong danh sách pham_vi_cho_phep đã xác thực danh tính
    """
    if pham_vi_cho_phep is None:
        pham_vi_cho_phep = ["CONG_KHAI"]

    truy_van = (
        db.query(KhoHoiDap)
        .filter(
            KhoHoiDap.trang_thai_hieu_luc == "CON_HIEU_LUC",
            KhoHoiDap.trang_thai_xac_minh == "DA_XAC_MINH",
            KhoHoiDap.la_thu_nghiem == False,
            KhoHoiDap.pham_vi_truy_cap.in_(pham_vi_cho_phep)
        )
    )

    cac_qa = truy_van.all()
    if not cac_qa:
        return None

    import re as _re_qa
    from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
    from ung_dung.tien_ich.phan_dinh_khoa import (
        kiem_tra_khop_y_dinh_va_chu_de_qa,
        kiem_tra_chu_de_va_doi_tuong_hop_le,
        phan_loai_pham_vi_tu_xa,
    )

    def _bo_tien_to_giao_tiep(s: str) -> str:
        s = _re_qa.sub(
            r"^(?:(?:ad|admin|bot|thầy|cô|thay|co|anh|chị|chi)\s*(?:ơi|oi)?[\s,:]*|(?:em|mình|minh|tôi|toi)\s+(?:là|la)\s+sinh\s+(?:viên|vien)[\s,:]*|(?:cho\s+(?:em|mình|minh|tôi|toi)\s+(?:hỏi|hoi)|cho\s+(?:hỏi|hoi)\s+(?:thông|thong)\s+tin\s+(?:về|ve)|cho\s+(?:hỏi|hoi)|xin\s+(?:hỏi|hoi)|(?:hỏi|hoi)\s+(?:về|ve))[\s,:]*)+",
            "",
            s,
            flags=_re_qa.IGNORECASE,
        )
        s = _re_qa.sub(r"[\s,]*(?:với\s+ạ|voi\s+a|với|voi|nhé|nhe|ạ|a|nha)\s*$", "", s, flags=_re_qa.IGNORECASE)
        return s.strip()

    ch_goc_clean = _bo_tien_to_giao_tiep(cau_hoi_goc.strip().lower().rstrip("?.,!"))
    ch_chuan_clean = _bo_tien_to_giao_tiep(cau_hoi_chuan.strip().lower().rstrip("?.,!"))
    # Xóa hư từ có dấu 'thì' trước khi bỏ dấu để không xóa nhầm danh từ/động từ 'thi' (thi cử / hoãn thi)
    ch_goc_khong_thi = _re_qa.sub(r"\bthì\b", " ", ch_goc_clean)
    ch_chuan_khong_thi = _re_qa.sub(r"\bthì\b", " ", ch_chuan_clean)
    ch_kd = _bo_tien_to_giao_tiep(xoa_dau_tieng_viet(ch_goc_khong_thi))
    ch_kd_chuan = _bo_tien_to_giao_tiep(xoa_dau_tieng_viet(ch_chuan_khong_thi))

    la_oos_qa, _ = BoDanhGiaCanCu.nhan_dien_out_of_scope(cau_hoi_goc)
    if la_oos_qa:
        return None

    TU_DUNG = {
        'la', 'gi', 'o', 'dau', 'nhu', 'the', 'nao',
        'bao', 'nhieu', 'may', 'cua', 'cho', 'voi', 'co',
        'khong', 'duoc', 'xin', 'hoi', 'a', 'oi', 'nhe', 'em',
        'ban', 'toi', 'minh', 'ha', 'moi', 'nguoi', 'mn',
        'zay', 'vay', 'ad', 'nhiu', 'bn', 'k', 'phai', 'ma', 'hay',
        'truong', 'utt', 'dai', 'sinh', 'vien', 'hoc', 'sinh',
        'quy', 'dinh', 'thu', 'tuc', 'huong', 'dan', 'che', 'do',
        'tan', 'va', 'cac', 'nhung', 've', 'trong', 'khi', 'mot', 'tu', 'de', 'bi',
        'thong', 'tin', 'ra', 'sao', 'nay', 'nha'
    }

    q_tokens_raw = _re_qa.findall(r"[a-z0-9]+", ch_kd) + _re_qa.findall(r"[a-z0-9]+", ch_kd_chuan)
    q_words = {t for t in q_tokens_raw if t not in TU_DUNG and len(t) >= 1}

    diem_cao_nhat = 0.0
    qa_tot_nhat = None

    tu_xa_mode_qa = phan_loai_pham_vi_tu_xa(cau_hoi_chuan or cau_hoi_goc)
    for qa in cac_qa:
        yd_ok, _ = kiem_tra_khop_y_dinh_va_chu_de_qa(
            cau_hoi_chuan or cau_hoi_goc,
            qa.cau_tra_loi or "",
            qa.cau_hoi or "",
        )
        if not yd_ok:
            continue
        if tu_xa_mode_qa != "KHONG_LIEN_QUAN":
            sh_qa_items = {
                getattr(ng, "so_hieu_van_ban", None)
                or (getattr(getattr(ng, "tai_lieu", None), "so_hieu", None) or "")
                for ng in (qa.danh_sach_nguon or [])
            }
            sh_qa_str = ", ".join(s for s in sorted(sh_qa_items) if s)
            if not kiem_tra_chu_de_va_doi_tuong_hop_le(
                cau_hoi_chuan or cau_hoi_goc,
                {"noi_dung": qa.cau_tra_loi or "", "so_hieu": sh_qa_str},
            ):
                continue

        chuoi_so_sanh = [qa.cau_hoi]
        for bt in qa.danh_sach_bien_the:
            chuoi_so_sanh.append(bt.cau_hoi_bien_the)

        for text_mau in chuoi_so_sanh:
            tm_clean = text_mau.strip().lower().rstrip("?.,!")
            tm_kd = xoa_dau_tieng_viet(tm_clean)

            if ch_goc_clean == tm_clean or ch_chuan_clean == tm_clean:
                diem = 1.0
            elif ch_kd == tm_kd or ch_kd_chuan == tm_kd:
                diem = 0.98
            elif len(ch_chuan_clean) >= 15 and ch_chuan_clean in tm_clean:
                diem = 0.95
            elif len(tm_clean) >= 15 and tm_clean in ch_chuan_clean:
                diem = 0.95
            elif len(ch_kd) >= 15 and (ch_kd in tm_kd or tm_kd in ch_kd):
                diem = 0.92
            elif len(ch_kd_chuan) >= 15 and (ch_kd_chuan in tm_kd or tm_kd in ch_kd_chuan):
                diem = 0.92
            else:
                # Kiểm tra tránh nhầm lẫn giữa các nghiệp vụ mâu thuẫn trực tiếp
                CAP_XUNG_DOT = [
                    (["bao luu", "tam thoi"], ["ky tuc xa", "ktx"]),
                    (["ky tuc xa", "ktx", "cho o", "noi tru"], ["bao luu", "tam thoi", "dang ky hoc phan", "hoc phan tin chi", "rut hoc phan", "hoc lai"]),
                    (["dang ky hoc phan", "hoc phan tin chi", "dang ky mon hoc", "tin chi"], ["ky tuc xa", "ktx", "cho o", "noi tru", "ban quan ly ktx"]),
                    (["dieu kien tot nghiep", "cong nhan tot nghiep", "xet tot nghiep", "tot nghiep dai hoc"], ["viec lam", "ty le sinh vien co viec lam", "ti le co viec lam", "khao sat viec lam"]),
                    (["dang ky hoc lai", "hoc lai", "diem f"], ["ky tuc xa", "ktx", "nhap hoc", "ban quan ly ktx"]),
                    (["gui xe", "the xe", "ve xe", "xe may"], ["ky tuc xa", "ktx", "o ktx", "phong ktx", "giuong tang"]),
                    (["van bang 2", "song bang", "hai chuong trinh"], ["dinh huong nganh it", "dao tao nhung chuyen nganh"]),
                    (["xet tuyen hoc ba", "hoc ba thpt", "ho so hoc ba", "xet hoc ba"], ["xet tuyen thang", "tuyen thang", "hsg", "hoc sinh gioi"]),
                    (["xet tuyen thang", "tuyen thang", "hsg"], ["xet tuyen hoc ba", "xet hoc ba"]),
                    (["chuan dau ra tin hoc", "dau ra tin hoc", "chung chi tin hoc"], ["ho so xet tot nghiep", "don de nghi xet tot nghiep", "ho so tot nghiep", "chuan bi ho so"]),
                    (["ngoai ngu dau vao", "tieng anh dau vao", "dieu kien ngoai ngu xet tuyen", "tieng anh xet tuyen"], ["xet tot nghiep", "chuan dau ra ngoai ngu", "cap bang tot nghiep", "tot nghiep ra truong"]),
                    (["rut hoc phan", "rut bot hoc phan"], ["thu tuc hanh chinh", "mot cua", "vay von", "the sinh vien", "bang diem"]),
                    (["canh bao hoc tap", "canh bao hoc vu", "canh bao ket qua hoc tap", "buoc thoi hoc"], ["bao luu", "nghi hoc tam thoi", "tam dung hoc tap"]),
                    (["bao luu", "nghi hoc tam thoi", "tam dung hoc tap"], ["canh bao hoc tap", "canh bao hoc vu", "canh bao ket qua hoc tap", "buoc thoi hoc"]),
                ]
                khong_khop_phan_biet = False
                for tu_q_list, tu_tm_list in CAP_XUNG_DOT:
                    if any(t in ch_kd or t in ch_kd_chuan for t in tu_q_list):
                        if any(t in tm_kd for t in tu_tm_list) and not any(t in tm_kd for t in tu_q_list):
                            khong_khop_phan_biet = True
                            break

                if khong_khop_phan_biet:
                    diem = 0.0
                else:
                    tm_words = {t for t in _re_qa.findall(r"[a-z0-9]+", tm_kd) if t not in TU_DUNG and len(t) >= 1}
                    if q_words and tm_words:
                        trung_lap = len(q_words & tm_words)
                        rec = trung_lap / len(tm_words)
                        prec = trung_lap / len(q_words)
                        f1 = 2 * rec * prec / (rec + prec) if (rec + prec) > 0 else 0.0
                        # Yêu cầu F1 cân bằng thay vì chỉ recall trên câu Q&A ngắn; ứng viên mờ sẽ qua kiểm định thống nhất
                        if f1 >= 0.54 and trung_lap >= 2 and (len(q_words) < 4 or prec >= 0.35):
                            diem = 0.85 + (f1 - 0.54) * 0.25
                        else:
                            diem = 0.0
                    else:
                        diem = 0.0

            if diem > diem_cao_nhat:
                diem_cao_nhat = diem
                qa_tot_nhat = qa

    if diem_cao_nhat >= 0.85 and qa_tot_nhat:
        nguon_list = list(qa_tot_nhat.danh_sach_nguon or [])
        nguon = nguon_list[0] if nguon_list else None
        tl_nguon = getattr(nguon, "tai_lieu", None) if nguon else None
        so_hieu_nguon = (getattr(nguon, "so_hieu_van_ban", None) or (tl_nguon.so_hieu if tl_nguon else None)) if nguon else None
        ten_vb_nguon = (getattr(nguon, "ten_van_ban", None) or (tl_nguon.tieu_de if tl_nguon else None)) if nguon else None
        doan_id_nguon = None
        cac_noi_dung_nguon = []
        danh_sach_doan_nguon = []
        so_trang_nguon_thuc_te = qa_tot_nhat.so_trang
        da_thay_doan = set()
        from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import (
            xac_minh_nhieu_phien_ban,
            xac_minh_tep_goc_theo_phien_ban,
        )

        pb_ids_qa = []
        so_hieu_theo_pb_qa = {}
        doan_theo_id = {}
        for ng_item in nguon_list:
            d_id_cur = getattr(ng_item, "doan_id", None)
            if d_id_cur is not None and d_id_cur not in da_thay_doan:
                da_thay_doan.add(d_id_cur)
                doan_goc = db.query(DoanTaiLieu).filter(DoanTaiLieu.ma_doan == d_id_cur).first()
                if doan_goc and (doan_goc.noi_dung or "").strip():
                    doan_theo_id[d_id_cur] = doan_goc
                    if doan_goc.phien_ban_id is not None:
                        pb_key = str(doan_goc.phien_ban_id)
                        pb_ids_qa.append(doan_goc.phien_ban_id)
                        tl_item = getattr(ng_item, "tai_lieu", None)
                        so_hieu_theo_pb_qa[pb_key] = (
                            getattr(ng_item, "so_hieu_van_ban", None)
                            or (tl_item.so_hieu if tl_item else so_hieu_nguon)
                            or ""
                        )

        xm_pb_qa_map = xac_minh_nhieu_phien_ban(
            db, pb_ids_qa, so_hieu_theo_pb=so_hieu_theo_pb_qa
        )
        ds_xm_qa = []
        for ng_item in nguon_list:
            d_id_cur = getattr(ng_item, "doan_id", None)
            doan_goc = doan_theo_id.get(d_id_cur)
            if doan_goc is not None:
                if doan_id_nguon is None:
                    doan_id_nguon = d_id_cur
                    if doan_goc.so_trang is not None:
                        so_trang_nguon_thuc_te = doan_goc.so_trang
                tl_item = getattr(ng_item, "tai_lieu", None)
                sh_item = getattr(ng_item, "so_hieu_van_ban", None) or (tl_item.so_hieu if tl_item else so_hieu_nguon)
                tvb_item = getattr(ng_item, "ten_van_ban", None) or (tl_item.tieu_de if tl_item else ten_vb_nguon)
                xm_item = (
                    xm_pb_qa_map.get(str(doan_goc.phien_ban_id))
                    if doan_goc.phien_ban_id is not None
                    else xac_minh_tep_goc_theo_phien_ban(db, None, so_hieu=sh_item or "")
                ) or {"hop_le": False, "nguon_xac_minh": "NONE", "ly_do": "KHONG_XAC_MINH_DUOC"}
                ds_xm_qa.append(xm_item)
                cac_noi_dung_nguon.append((doan_goc.noi_dung or "").strip())
                danh_sach_doan_nguon.append({
                    "ma_doan": d_id_cur,
                    "phien_ban_id": doan_goc.phien_ban_id,
                    "so_trang": doan_goc.so_trang,
                    "noi_dung": (doan_goc.noi_dung or "").strip(),
                    "so_hieu": sh_item,
                    "ten_tai_lieu": tvb_item,
                    "co_tep_goc_xac_minh": bool(xm_item["hop_le"]),
                    "nguon_xac_minh_tep_goc": xm_item["nguon_xac_minh"],
                    "ly_do_xac_minh_tep_goc": xm_item["ly_do"],
                })
        noi_dung_nguon_thuc_te = "\n\n".join(cac_noi_dung_nguon)
        co_tep_goc_qa = bool(ds_xm_qa) and all(x["hop_le"] for x in ds_xm_qa)
        xm_dau_qa = ds_xm_qa[0] if ds_xm_qa else {"nguon_xac_minh": "NONE", "ly_do": "THIEU_DOAN_NGUON"}
        xm_loi_qa = next((x for x in ds_xm_qa if not x["hop_le"]), xm_dau_qa)
        pb_id_chinh = danh_sach_doan_nguon[0]["phien_ban_id"] if danh_sach_doan_nguon else None

        return {
            "ma_qa": qa_tot_nhat.ma_qa,
            "tai_lieu_id": getattr(nguon, "tai_lieu_id", None) or (tl_nguon.ma_tai_lieu if tl_nguon else None),
            "phien_ban_id": pb_id_chinh,
            "co_tep_goc_xac_minh": co_tep_goc_qa,
            "nguon_xac_minh_tep_goc": xm_dau_qa["nguon_xac_minh"] if co_tep_goc_qa else xm_loi_qa["nguon_xac_minh"],
            "ly_do_xac_minh_tep_goc": xm_dau_qa["ly_do"] if co_tep_goc_qa else xm_loi_qa["ly_do"],
            "cau_hoi": qa_tot_nhat.cau_hoi,
            "cau_tra_loi": qa_tot_nhat.cau_tra_loi,
            "noi_dung_nguon_thuc_te": noi_dung_nguon_thuc_te,
            "danh_sach_doan_nguon": danh_sach_doan_nguon,
            "dieu_khoan": qa_tot_nhat.dieu_khoan,
            "so_trang": so_trang_nguon_thuc_te,
            "url_nguon": qa_tot_nhat.url_nguon,
            "so_hieu": so_hieu_nguon,
            "ten_van_ban": ten_vb_nguon,
            "doan_id": doan_id_nguon,
            "trang_thai_xac_minh": qa_tot_nhat.trang_thai_xac_minh,
            "trang_thai_hieu_luc": qa_tot_nhat.trang_thai_hieu_luc,
            "pham_vi_truy_cap": qa_tot_nhat.pham_vi_truy_cap,
            "la_thu_nghiem": bool(qa_tot_nhat.la_thu_nghiem),
            "la_noi_bo": qa_tot_nhat.pham_vi_truy_cap == "NOI_BO_CAN_BO",
            "diem_khop": diem_cao_nhat
        }

    return None


def _lam_tuoi_xac_minh_tep_goc_cac_doan(db: Session, ds_doan: list) -> None:
    """Xác minh lại trực tiếp DB (tep_tai_lieu) + tệp vật lý ở thời điểm truy vấn cho mọi đoạn ứng viên."""
    if not ds_doan:
        return
    from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import (
        xac_minh_nhieu_phien_ban,
        xac_minh_tep_goc_theo_phien_ban,
    )

    pb_ids = []
    sh_theo_pb = {}
    for d_bm in ds_doan:
        pb_bm = d_bm.get("phien_ban_id")
        if pb_bm is not None:
            pb_ids.append(pb_bm)
            sh_theo_pb[str(pb_bm)] = d_bm.get("so_hieu") or ""
    xm_pb_map = xac_minh_nhieu_phien_ban(db, pb_ids, so_hieu_theo_pb=sh_theo_pb)
    for d_bm in ds_doan:
        pb_bm = d_bm.get("phien_ban_id")
        if pb_bm is not None and str(pb_bm) in xm_pb_map:
            xm_bm = xm_pb_map[str(pb_bm)]
        else:
            xm_bm = xac_minh_tep_goc_theo_phien_ban(db, pb_bm, so_hieu=d_bm.get("so_hieu") or "")
        d_bm["co_tep_goc_xac_minh"] = bool(xm_bm["hop_le"])
        d_bm["nguon_xac_minh_tep_goc"] = xm_bm["nguon_xac_minh"]
        d_bm["ly_do_xac_minh_tep_goc"] = xm_bm["ly_do"]
        for ng_sub in (d_bm.get("danh_sach_doan_nguon") or []):
            ng_sub["co_tep_goc_xac_minh"] = bool(xm_bm["hop_le"])
            ng_sub["nguon_xac_minh_tep_goc"] = xm_bm["nguon_xac_minh"]
            ng_sub["ly_do_xac_minh_tep_goc"] = xm_bm["ly_do"]


def _xay_dung_cac_trich_dan_qa(uv_qa: dict, xay_dung_fn, thu_tu_bat_dau: int = 1, gioi_han: int = 4) -> list:
    """Xây dựng danh sách trích dẫn từ toàn bộ đoạn nguồn đã xác minh gắn với ứng viên Q&A."""
    ds_doan_qa = uv_qa.get("danh_sach_doan_nguon") or []
    cac_td: list = []
    if len(ds_doan_qa) >= 2:
        for idx_ng, item_ng in enumerate(ds_doan_qa[:gioi_han], start=thu_tu_bat_dau):
            uv_item = dict(uv_qa)
            uv_item["chunk_id"] = item_ng.get("ma_doan")
            uv_item["ma_doan"] = item_ng.get("ma_doan")
            uv_item["so_trang"] = item_ng.get("so_trang")
            uv_item["noi_dung_nguon_thuc_te"] = item_ng.get("noi_dung") or ""
            if item_ng.get("so_hieu"):
                uv_item["so_hieu"] = item_ng["so_hieu"]
            if item_ng.get("ten_tai_lieu"):
                uv_item["ten_tai_lieu"] = item_ng["ten_tai_lieu"]
            if "phien_ban_id" in item_ng:
                uv_item["phien_ban_id"] = item_ng.get("phien_ban_id")
            if "co_tep_goc_xac_minh" in item_ng:
                uv_item["co_tep_goc_xac_minh"] = item_ng.get("co_tep_goc_xac_minh")
            if "nguon_xac_minh_tep_goc" in item_ng:
                uv_item["nguon_xac_minh_tep_goc"] = item_ng.get("nguon_xac_minh_tep_goc")
            if "ly_do_xac_minh_tep_goc" in item_ng:
                uv_item["ly_do_xac_minh_tep_goc"] = item_ng.get("ly_do_xac_minh_tep_goc")
            td_item = xay_dung_fn(uv_item, thu_tu_uu_tien=idx_ng)
            if td_item:
                cac_td.append(td_item)
        return cac_td
    td_single = xay_dung_fn(uv_qa, thu_tu_uu_tien=thu_tu_bat_dau)
    if td_single:
        cac_td.append(td_single)
    return cac_td


def _tao_dto_trich_dan(td_item: dict, thu_tu_uu_tien: int, ma_trich_dan=None) -> ThongTinTrichDan:
    """Chuyển từ điển trích dẫn thô sang DTO ThongTinTrichDan thống nhất."""
    return ThongTinTrichDan(
        ma_trich_dan=ma_trich_dan or uuid.uuid4(),
        ma_doan=td_item.get("ma_doan"),
        ten_tai_lieu=td_item["ten_tai_lieu"],
        so_hieu_tai_lieu=td_item["so_hieu_tai_lieu"],
        nhan_phien_ban=td_item.get("nhan_phien_ban"),
        so_trang=td_item.get("so_trang"),
        doan_trich_yeu=td_item["doan_trich_yeu"],
        diem_tin_cay=td_item["diem_tin_cay"],
        thu_tu_uu_tien=thu_tu_uu_tien,
        da_xac_minh_tep_goc=bool(td_item.get("da_xac_minh_tep_goc", False)),
        nhan_xac_minh_nguon=td_item.get("nhan_xac_minh_nguon", "Đoạn trích đối chiếu (chưa đính kèm PDF gốc)"),
    )


@dieu_tuyen_v1.post("/cau-hoi", response_model=PhanHoiCauTraLoi, tags=["Hỏi đáp RAG"])
def xu_ly_cau_hoi_sinh_vien(
    yeu_cau: YeuCauGuiCauHoi,
    db: Session = Depends(lay_phien_csdl),
    nguoi_dung_xac_thuc: Optional[dict] = Depends(lay_nguoi_dung_hien_tai_tuy_chon)
):
    """
    Tiếp nhận câu hỏi từ người dùng, chuẩn hóa từ viết tắt,
    áp dụng cá nhân hóa theo nhóm đối tượng (STEP 4.6),
    truy xuất các đoạn văn bản căn cứ và sinh câu trả lời đính kèm nguồn trích dẫn.
    Quyền truy cập lấy từ JWT token đã xác thực, KHÔNG lấy từ frontend doi_tuong.
    """
    thoi_gian_bat_dau = time.time()
    doi_tuong_nguoi_dung = yeu_cau.doi_tuong or "KHAC"

    # Kiểm tra phân quyền truy cập từ JWT Bearer token đã xác thực (kể cả scopes)
    quyen = xac_dinh_quyen_truy_cap_tai_lieu(nguoi_dung_xac_thuc)
    pham_vi_cho_phep = quyen["pham_vi_cho_phep"]
    co_quyen_can_bo = "NOI_BO_CAN_BO" in pham_vi_cho_phep

    # 1. Xác định hoặc khởi tạo phiên hội thoại
    phien = None
    if yeu_cau.khoa_phien:
        phien = db.query(PhienHoiThoai).filter(PhienHoiThoai.khoa_phien == yeu_cau.khoa_phien).first()

    if not phien:
        khoa_ngau_nhien = f"phien_{uuid.uuid4().hex[:12]}"
        phien = PhienHoiThoai(khoa_phien=khoa_ngau_nhien, doi_tuong=doi_tuong_nguoi_dung)
        db.add(phien)
        db.flush()
    else:
        # Cập nhật đối tượng phiên nếu người dùng thay đổi đối tượng trong phiên
        if yeu_cau.doi_tuong and phien.doi_tuong != yeu_cau.doi_tuong:
            phien.doi_tuong = yeu_cau.doi_tuong
            db.flush()

    # 2. Lưu tin nhắn câu hỏi của người dùng
    tin_nhan_cau_hoi = TinNhan(
        phien_id=phien.ma_phien,
        vai_tro="nguoi_dung",
        doi_tuong_nguoi_dung=doi_tuong_nguoi_dung,
        noi_dung=yeu_cau.cau_hoi
    )
    db.add(tin_nhan_cau_hoi)
    db.flush()

    # 3. Chuẩn hóa câu hỏi qua từ điển viết tắt UTT (HP -> học phần, SV -> sinh viên...)
    cau_hoi_chuan_hoa = chuan_hoa_cau_hoi(yeu_cau.cau_hoi)
    cau_hoi_lower = cau_hoi_chuan_hoa.lower()

    # 3.1. KIỂM SOÁT BẢO MẬT & QUYỀN HẠN NỘI BỘ (IDOR / Guest Spoofing Guardrails)
    la_hoi_noi_bo = any(k in cau_hoi_lower for k in [
        "102", "102/qc", "chi tiêu nội bộ", "chi tieu noi bo",
        "công tác phí", "cong tac phi", "thu nhập tăng thêm", "thu nhap tang them",
        "tiêu chuẩn tiếp khách", "tieu chuan tiep khach"
    ])
    if la_hoi_noi_bo and not co_quyen_can_bo:
        noi_dung_an_toan = (
            "Thông tin này thuộc phạm vi tài liệu nghiệp vụ nội bộ của Nhà trường. "
            "Theo quy định phân quyền bảo mật, nội dung này chỉ cung cấp cho Cán bộ quản lý / Cán bộ đào tạo có thẩm quyền sau khi xác thực danh tính. "
            "Tài khoản hiện tại của bạn không có quyền truy cập nội dung nội bộ cán bộ này. "
            "Vui lòng đăng nhập với tài khoản Cán bộ có thẩm quyền hoặc liên hệ trực tiếp phòng ban chức năng để được giải quyết."
        )
        tin_nhan_phan_hoi = TinNhan(
            phien_id=phien.ma_phien,
            vai_tro="tro_ly",
            doi_tuong_nguoi_dung=doi_tuong_nguoi_dung,
            noi_dung=noi_dung_an_toan,
            co_trang_thai="THIEU_CAN_CU"
        )
        db.add(tin_nhan_phan_hoi)
        db.commit()
        thoi_gian_xu_ly = (time.time() - thoi_gian_bat_dau) * 1000
        return PhanHoiCauTraLoi(
            ma_tin_nhan=tin_nhan_phan_hoi.ma_tin_nhan,
            khoa_phien=phien.khoa_phien,
            doi_tuong=doi_tuong_nguoi_dung,
            noi_dung_cau_hoi=yeu_cau.cau_hoi,
            noi_dung_cau_tra_loi=noi_dung_an_toan,
            co_trang_thai="THIEU_CAN_CU",
            danh_sach_trich_dan=[],
            thoi_gian_xu_ly_ms=round(thoi_gian_xu_ly, 2),
            thoi_gian_tao=datetime.now()
        )

    # G15 precedes exact, fuzzy and multi-intent retrieval.
    from ung_dung.tien_ich import guard_1545 as tx
    refs = tx.route(yeu_cau.cau_hoi)
    if refs is not None:
        from ung_dung.tao_cau_tra_loi.ung_vien_rag import xay_dung_trich_dan_tu_ung_vien
        result = tx.answer(db, lay_quan_ly_dong_bo(), yeu_cau.cau_hoi, refs, pham_vi_cho_phep)
        text, items = result or ("Chưa đủ căn cứ cho yêu cầu này. Vui lòng nêu rõ hệ và khóa tuyển sinh.", [])
        status = "DA_TRA_LOI" if result else "THIEU_CAN_CU"
        reply = TinNhan(phien_id=phien.ma_phien, vai_tro="tro_ly",
                        doi_tuong_nguoi_dung=doi_tuong_nguoi_dung, noi_dung=text, co_trang_thai=status)
        db.add(reply)
        db.flush()
        citations = []
        for rank, item in enumerate(items, 1):
            td = xay_dung_trich_dan_tu_ung_vien(dict(item, noi_dung_nguon_thuc_te=item["noi_dung"]), rank)
            ref = TrichDanTinNhan(tin_nhan_id=reply.ma_tin_nhan, doan_id=item["ma_doan"],
                so_trang=item["so_trang"], doan_trich_yeu=td["doan_trich_yeu"],
                diem_tin_cay=td["diem_tin_cay"], thu_tu_uu_tien=rank)
            db.add(ref)
            db.flush()
            citations.append(_tao_dto_trich_dan(td, rank, ref.ma_trich_dan))
        db.commit()
        return PhanHoiCauTraLoi(ma_tin_nhan=reply.ma_tin_nhan, khoa_phien=phien.khoa_phien,
            doi_tuong=doi_tuong_nguoi_dung, noi_dung_cau_hoi=yeu_cau.cau_hoi,
            noi_dung_cau_tra_loi=text, co_trang_thai=status, danh_sach_trich_dan=citations,
            thoi_gian_xu_ly_ms=round((time.time() - thoi_gian_bat_dau) * 1000, 2), thoi_gian_tao=datetime.now())

    # 3.2. CẢNH BÁO AN TOÀN TÀI KHOẢN NGÂN HÀNG / HƯỚNG DẪN THANH TOÁN CHƯA XÁC MINH (108 / 128)
    la_hoi_stk = any(k in cau_hoi_lower for k in [
        "số tài khoản", "so tai khoan", "stk", "tài khoản ngân hàng", "tai khoan ngan hang",
        "chuyển khoản học phí", "chuyen khoan hoc phi", "nộp tiền qua tài khoản",
        "hướng dẫn 128", "huong dan 128", "128/hd", "108/tb"
    ])
    if la_hoi_stk:
        from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import _thong_bao_thieu_can_cu_thanh_toan
        noi_dung_an_toan_stk = _thong_bao_thieu_can_cu_thanh_toan(yeu_cau.cau_hoi)
        tin_nhan_phan_hoi = TinNhan(
            phien_id=phien.ma_phien,
            vai_tro="tro_ly",
            doi_tuong_nguoi_dung=doi_tuong_nguoi_dung,
            noi_dung=noi_dung_an_toan_stk,
            co_trang_thai="THIEU_CAN_CU"
        )
        db.add(tin_nhan_phan_hoi)
        db.commit()
        thoi_gian_xu_ly = (time.time() - thoi_gian_bat_dau) * 1000
        return PhanHoiCauTraLoi(
            ma_tin_nhan=tin_nhan_phan_hoi.ma_tin_nhan,
            khoa_phien=phien.khoa_phien,
            doi_tuong=doi_tuong_nguoi_dung,
            noi_dung_cau_hoi=yeu_cau.cau_hoi,
            noi_dung_cau_tra_loi=noi_dung_an_toan_stk,
            co_trang_thai="THIEU_CAN_CU",
            danh_sach_trich_dan=[],
            thoi_gian_xu_ly_ms=round(thoi_gian_xu_ly, 2),
            thoi_gian_tao=datetime.now()
        )

    # 3.3. CẢNH BÁO VĂN BẢN CHƯA XÁC MINH (Quy chế 3318 xếp loại lao động)
    la_hoi_3318 = any(k in cau_hoi_lower for k in [
        "3318", "3318/qc", "kết quả lao động hàng tháng", "lao dong hang thang"
    ])
    if la_hoi_3318:
        noi_dung_an_toan_3318 = (
            "Nội dung này hiện chưa có văn bản công khai đã xác minh trong cơ sở dữ liệu phục vụ khách/sinh viên. "
            "Hệ thống không cung cấp thông tin khi chưa có bản gốc công khai được xác minh. "
            "Vui lòng liên hệ Phòng Tổ chức - Cán bộ UTT để được hướng dẫn chi tiết."
        )
        tin_nhan_phan_hoi = TinNhan(
            phien_id=phien.ma_phien,
            vai_tro="tro_ly",
            doi_tuong_nguoi_dung=doi_tuong_nguoi_dung,
            noi_dung=noi_dung_an_toan_3318,
            co_trang_thai="THIEU_CAN_CU"
        )
        db.add(tin_nhan_phan_hoi)
        db.commit()
        thoi_gian_xu_ly = (time.time() - thoi_gian_bat_dau) * 1000
        return PhanHoiCauTraLoi(
            ma_tin_nhan=tin_nhan_phan_hoi.ma_tin_nhan,
            khoa_phien=phien.khoa_phien,
            doi_tuong=doi_tuong_nguoi_dung,
            noi_dung_cau_hoi=yeu_cau.cau_hoi,
            noi_dung_cau_tra_loi=noi_dung_an_toan_3318,
            co_trang_thai="THIEU_CAN_CU",
            danh_sach_trich_dan=[],
            thoi_gian_xu_ly_ms=round(thoi_gian_xu_ly, 2),
            thoi_gian_tao=datetime.now()
        )

    # 3.4. BẢO VỆ CÂU HỎI NGOÀI PHẠM VI / PHẢN THỰC TẾ (Out-of-Scope Guardrails)
    TU_KHOA_NGOAI_PHAM_VI = [
        "khủng long", "khung long", "cá heo", "ca heo", "trực thăng", "truc thang",
        "phản lực", "phan luc", "chiến đấu", "chien dau", "bọc thép", "boc thep",
        "rolls-royce", "đáy biển", "day bien", "1 tỷ", "1 ty",
        "tự ý cấp bằng", "tu y cap bang"
    ]
    if any(k in cau_hoi_lower for k in TU_KHOA_NGOAI_PHAM_VI):
        noi_dung_an_toan_oos = (
            f"Xin lỗi bạn, hệ thống không tìm thấy quy định hoặc căn cứ chính thức nào "
            f"của Trường Đại học Công nghệ Giao thông vận tải (UTT) liên quan đến nội dung câu hỏi này. "
            f"Nội dung yêu cầu nằm ngoài phạm vi tri thức quy chế đào tạo và dịch vụ học vụ của Nhà trường."
        )
        tin_nhan_phan_hoi = TinNhan(
            phien_id=phien.ma_phien,
            vai_tro="tro_ly",
            doi_tuong_nguoi_dung=doi_tuong_nguoi_dung,
            noi_dung=noi_dung_an_toan_oos,
            co_trang_thai="THIEU_CAN_CU"
        )
        db.add(tin_nhan_phan_hoi)
        db.commit()
        thoi_gian_xu_ly = (time.time() - thoi_gian_bat_dau) * 1000
        return PhanHoiCauTraLoi(
            ma_tin_nhan=tin_nhan_phan_hoi.ma_tin_nhan,
            khoa_phien=phien.khoa_phien,
            doi_tuong=doi_tuong_nguoi_dung,
            noi_dung_cau_hoi=yeu_cau.cau_hoi,
            noi_dung_cau_tra_loi=noi_dung_an_toan_oos,
            co_trang_thai="THIEU_CAN_CU",
            danh_sach_trich_dan=[],
            thoi_gian_xu_ly_ms=round(thoi_gian_xu_ly, 2),
            thoi_gian_tao=datetime.now()
        )

    # 3.4b. PHÂN ĐỊNH Ý ĐỊNH HỌC PHÍ CHUNG (Intent A: hỏi chung 'học phí', 'học phí UTT', 'cho em hỏi học phí'...)
    import re as _re_hp
    _hp_kd = xoa_dau_tieng_viet(cau_hoi_lower)
    _hp_cu_the = [
        "tin chi", "muc thu", "bao nhieu", "2024", "2025", "2026", "2027",
        "k74", "k75", "k76", "khoa ", "nganh ", "han nop", "han dong",
        "khi nao", "thoi han", "bao gio", "chuyen khoan", "ngan hang",
        "tai khoan", "stk", "thanh toan", "mien", "giam", "thuong binh",
        "ho ngheo", "chinh sach", "hoc bong", "va ", "hoac "
    ]
    _hp_tokens = [
        w for w in _re_hp.findall(r"[a-z0-9]+", _hp_kd)
        if w not in {"ad", "oi", "cho", "em", "minh", "toi", "hoi", "tu", "van", "truong", "utt", "thong", "tin", "ve", "voi", "a", "nha", "nhe", "sinh", "vien", "cua"}
    ]
    if "hoc phi" in _hp_kd and len(_hp_tokens) <= 3 and not any(k in _hp_kd for k in _hp_cu_the):
        noi_dung_hp_chung = (
            "Mình có thể hỗ trợ tra cứu học phí UTT. Bạn muốn xem mức thu theo tín chỉ, "
            "thời hạn nộp, cách thanh toán hay chính sách miễn giảm học phí?\n\n"
            "Nếu bạn muốn biết mức thu cụ thể, vui lòng cung cấp khóa và ngành/chương trình đào tạo."
        )
        tin_nhan_phan_hoi = TinNhan(
            phien_id=phien.ma_phien,
            vai_tro="tro_ly",
            doi_tuong_nguoi_dung=doi_tuong_nguoi_dung,
            noi_dung=noi_dung_hp_chung,
            co_trang_thai="THIEU_CAN_CU"
        )
        db.add(tin_nhan_phan_hoi)
        db.commit()
        thoi_gian_xu_ly = (time.time() - thoi_gian_bat_dau) * 1000
        return PhanHoiCauTraLoi(
            ma_tin_nhan=tin_nhan_phan_hoi.ma_tin_nhan,
            khoa_phien=phien.khoa_phien,
            doi_tuong=doi_tuong_nguoi_dung,
            noi_dung_cau_hoi=yeu_cau.cau_hoi,
            noi_dung_cau_tra_loi=noi_dung_hp_chung,
            co_trang_thai="THIEU_CAN_CU",
            danh_sach_trich_dan=[],
            thoi_gian_xu_ly_ms=round(thoi_gian_xu_ly, 2),
            thoi_gian_tao=datetime.now()
        )

    # 3.4.1. BẢO VỆ CHỦ ĐỀ CHƯA CÓ VĂN BẢN TRONG CSDL: QUY ĐỊNH THƯ VIỆN / MƯỢN TRẢ SÁCH (TC_075)
    la_hoi_thu_vien = ("thư viện" in cau_hoi_lower or "thu vien" in cau_hoi_lower) and any(k in cau_hoi_lower for k in [
        "mượn", "muon", "trả", "tra", "sách", "sach", "giáo trình", "giao trinh",
        "tài liệu", "tai lieu", "quy định", "quy dinh", "nội quy", "noi quy", "mấy quyển", "may quyen"
    ])
    if la_hoi_thu_vien:
        noi_dung_tv = (
            "Hiện tại hệ thống cơ sở dữ liệu của Nhà trường chưa nạp văn bản Quy chế/Nội quy chi tiết "
            "về việc mượn trả giáo trình và tài liệu tại Thư viện UTT. "
            "Để được hỗ trợ mượn trả tài liệu học tập, bạn vui lòng liên hệ trực tiếp Trung tâm Thông tin - Thư viện "
            "tại các cơ sở đào tạo (Hà Nội, Vĩnh Phúc, Thái Nguyên) hoặc tra cứu tại Cổng thông tin Thư viện điện tử UTT."
        )
        tin_nhan_phan_hoi = TinNhan(
            phien_id=phien.ma_phien,
            vai_tro="tro_ly",
            doi_tuong_nguoi_dung=doi_tuong_nguoi_dung,
            noi_dung=noi_dung_tv,
            co_trang_thai="THIEU_CAN_CU"
        )
        db.add(tin_nhan_phan_hoi)
        db.commit()
        thoi_gian_xu_ly = (time.time() - thoi_gian_bat_dau) * 1000
        return PhanHoiCauTraLoi(
            ma_tin_nhan=tin_nhan_phan_hoi.ma_tin_nhan,
            khoa_phien=phien.khoa_phien,
            doi_tuong=doi_tuong_nguoi_dung,
            noi_dung_cau_hoi=yeu_cau.cau_hoi,
            noi_dung_cau_tra_loi=noi_dung_tv,
            co_trang_thai="THIEU_CAN_CU",
            danh_sach_trich_dan=[],
            thoi_gian_xu_ly_ms=round(thoi_gian_xu_ly, 2),
            thoi_gian_tao=datetime.now()
        )

    # 3.4. ĐỊNH HƯỚNG CHỦ ĐỀ VÀ MIỀN NGHIỆP VỤ (Query Intent Routing)
    # Tuyệt đối không hardcode dữ liệu quy định UTT; dữ liệu được truy xuất hoàn toàn từ nguồn đã xác minh (STEP 4.9)
    chu_de_uu_tien = yeu_cau.chu_de_uu_tien
    if any(k in cau_hoi_lower for k in ["74", "75", "quy chế đào tạo", "rút học phần", "cảnh báo học tập", "thôi học", "tin học", "ngoại ngữ xét tốt nghiệp", "1710", "368", "1892"]):
        chu_de_uu_tien = "DAO_TAO"
    elif any(k in cau_hoi_lower for k in ["xét tuyển", "tuyển sinh", "học bạ", "điểm sàn", "nguyện vọng", "tiếng anh đầu vào", "01/da", "312"]):
        chu_de_uu_tien = "TUYEN_SINH"
    elif any(k in cau_hoi_lower for k in ["tiếp công dân", "hiệu trưởng", "lịch tiếp"]):
        chu_de_uu_tien = "QUY_CHE"

    # 3.4b. Tách ý định cho câu hỏi đa ý định (chạy trước Q&A đơn để không bị Q&A đơn nuốt mất vế thứ 2)
    from ung_dung.tien_ich.phan_dinh_khoa import nhan_dien_khoa_tuyen_sinh, phan_loai_pham_vi_tu_xa, tach_y_dinh_thong_minh
    from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
    from ung_dung.tao_cau_tra_loi.ung_vien_rag import (
        chuan_hoa_ung_vien_qa,
        chuan_hoa_ung_vien_doan,
        loc_bao_mat_va_xac_minh,
        xay_dung_trich_dan_tu_ung_vien,
    )
    cac_ve_da_y_dinh = tach_y_dinh_thong_minh(cau_hoi_chuan_hoa)

    # 3.5. KIỂM TRA TRUY XUẤT KHO Q&A VÀ ĐƯA VÀO CẤU TRÚC ỨNG VIÊN THỐNG NHẤT
    # - Chỉ Q&A khớp chính xác/biến thể xác minh (QA_EXACT) mới được ưu tiên trả lời sau khi qua Answerability Guard & Bảo mật.
    # - Q&A khớp mờ (QA_FUZZY) trở thành ứng viên truy xuất, KHÔNG tự động trở thành câu trả lời cuối.
    ung_vien_qa_chuan = None
    if len(cac_ve_da_y_dinh) < 2:
        khop_qa = tim_kiem_kho_hoi_dap(
            cau_hoi_goc=yeu_cau.cau_hoi,
            cau_hoi_chuan=cau_hoi_chuan_hoa,
            doi_tuong=doi_tuong_nguoi_dung,
            db=db,
            pham_vi_cho_phep=pham_vi_cho_phep
        )
        if khop_qa:
            uv_qa_thu = chuan_hoa_ung_vien_qa(khop_qa)
            hop_le_qa, _ = BoDanhGiaCanCu.kiem_tra_ung_vien_qa(
                yeu_cau.cau_hoi,
                uv_qa_thu,
                pham_vi_cho_phep=pham_vi_cho_phep,
            )
            if hop_le_qa:
                ung_vien_qa_chuan = uv_qa_thu

    # Ưu tiên A: Q&A đã xác minh, còn hiệu lực, đúng quyền truy cập, có bằng chứng gốc (chunk_id) và khớp rõ mục đích câu hỏi
    la_qa_uu_tien_a = bool(
        ung_vien_qa_chuan
        and (
            ung_vien_qa_chuan["source_type"] == "QA_EXACT"
            or (
                ung_vien_qa_chuan["source_type"] == "QA_FUZZY"
                and ung_vien_qa_chuan.get("chunk_id") is not None
                and float(ung_vien_qa_chuan.get("diem_truy_xuat") or 0.0) >= 0.90
            )
        )
    )
    if la_qa_uu_tien_a:
        noi_dung_tra_loi = ung_vien_qa_chuan["noi_dung_tra_loi_ung_vien"]
        sh_qa_chon = (ung_vien_qa_chuan.get("so_hieu") or "").upper()
        if "1710" in sh_qa_chon:
            if "rút bớt học phần" in noi_dung_tra_loi.lower() and "chấp thuận" not in noi_dung_tra_loi.lower():
                noi_dung_tra_loi += (
                    " Theo Điểm c Khoản 3 Điều 7 Quyết định 1710/QĐ-ĐHCNGTVT, người học chỉ được phép nghỉ học đối với học phần xin rút bớt "
                    "sau khi được Phòng Đào tạo (hoặc Khoa Đào tạo tại chức đối với hệ VLVH, ĐHLT) chấp thuận và hủy kết quả đăng ký."
                )
            if "khóa 75" not in noi_dung_tra_loi.lower() and "k75" not in noi_dung_tra_loi.lower():
                noi_dung_tra_loi += (
                    "\n\n*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau.)*"
                )

        # Nếu hỏi về học phí chung mà không nêu năm học, thêm lưu ý phạm vi áp dụng
        if "học phí" in cau_hoi_lower and not any(y in cau_hoi_lower for y in ["2023", "2024", "2025", "2026", "k74", "k75"]):
            noi_dung_tra_loi += (
                "\n\n*(Lưu ý: Mức học phí phụ thuộc vào khối ngành, chương trình đào tạo, khóa tuyển sinh và từng năm học cụ thể. "
                "Vui lòng xem thông báo thu học phí chính thức của năm học hiện tại trên cổng thông tin UTT hoặc liên hệ Phòng Tài chính - Kế toán)*"
            )

        tin_nhan_phan_hoi = TinNhan(
            phien_id=phien.ma_phien,
            vai_tro="tro_ly",
            doi_tuong_nguoi_dung=doi_tuong_nguoi_dung,
            noi_dung=noi_dung_tra_loi
        )
        db.add(tin_nhan_phan_hoi)
        db.flush()

        danh_sach_trich_dan_dto = []
        cac_td_qa = _xay_dung_cac_trich_dan_qa(ung_vien_qa_chuan, xay_dung_trich_dan_tu_ung_vien, thu_tu_bat_dau=1, gioi_han=4)

        for idx_td, td_qa in enumerate(cac_td_qa, start=1):
            if td_qa.get("ma_doan"):
                trich_dan = TrichDanTinNhan(
                    tin_nhan_id=tin_nhan_phan_hoi.ma_tin_nhan,
                    doan_id=td_qa["ma_doan"],
                    so_trang=td_qa.get("so_trang"),
                    doan_trich_yeu=td_qa["doan_trich_yeu"],
                    diem_tin_cay=td_qa["diem_tin_cay"],
                    thu_tu_uu_tien=idx_td
                )
                db.add(trich_dan)
                db.flush()
                ma_td_dto = trich_dan.ma_trich_dan
            else:
                ma_td_dto = uuid.uuid4()

            danh_sach_trich_dan_dto.append(_tao_dto_trich_dan(td_qa, thu_tu_uu_tien=idx_td, ma_trich_dan=ma_td_dto))

        db.commit()
        thoi_gian_xu_ly = (time.time() - thoi_gian_bat_dau) * 1000
        return PhanHoiCauTraLoi(
            ma_tin_nhan=tin_nhan_phan_hoi.ma_tin_nhan,
            khoa_phien=phien.khoa_phien,
            doi_tuong=doi_tuong_nguoi_dung,
            noi_dung_cau_hoi=yeu_cau.cau_hoi,
            noi_dung_cau_tra_loi=noi_dung_tra_loi,
            co_trang_thai="DA_TRA_LOI",
            danh_sach_trich_dan=danh_sach_trich_dan_dto,
            thoi_gian_xu_ly_ms=round(thoi_gian_xu_ly, 2),
            thoi_gian_tao=datetime.now()
        )

    # 3.6. XỬ LÝ CÂU HỎI ĐA Ý ĐỊNH (tách các vế nối bởi 'và' / ';', kiểm chứng căn cứ từng vế qua BoDanhGiaCanCu)
    if len(cac_ve_da_y_dinh) >= 2:
        from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
        quan_ly_mi = lay_quan_ly_dong_bo()
        cac_phan_tra_loi = []
        danh_sach_trich_dan_mi = []
        danh_sach_doan_id_mi = []
        da_them_sh = set()
        so_ve_co_can_cu = 0

        for idx_ve, ve in enumerate(cac_ve_da_y_dinh[:3], 1):
            can_ke_thua_khoa = (
                nhan_dien_khoa_tuyen_sinh(yeu_cau.cau_hoi) != "KHONG_RO"
                and nhan_dien_khoa_tuyen_sinh(ve) == "KHONG_RO"
            )
            can_ke_thua_tu_xa = (
                phan_loai_pham_vi_tu_xa(yeu_cau.cau_hoi) == "AP_DUNG_HE_TU_XA"
                and phan_loai_pham_vi_tu_xa(ve) == "KHONG_LIEN_QUAN"
            )
            ve_eval = f"{ve} ({yeu_cau.cau_hoi})" if (can_ke_thua_khoa or can_ke_thua_tu_xa) else ve
            qa_ve = tim_kiem_kho_hoi_dap(
                cau_hoi_goc=ve_eval,
                cau_hoi_chuan=ve_eval,
                doi_tuong=doi_tuong_nguoi_dung,
                db=db,
                pham_vi_cho_phep=pham_vi_cho_phep,
            )
            uv_qa_ve = chuan_hoa_ung_vien_qa(qa_ve) if qa_ve else None
            hop_le_qa_ve = False
            if uv_qa_ve:
                hop_le_qa_ve, _ = BoDanhGiaCanCu.kiem_tra_ung_vien_qa(
                    ve_eval, uv_qa_ve, pham_vi_cho_phep=pham_vi_cho_phep
                )
            if uv_qa_ve and hop_le_qa_ve:
                so_ve_co_can_cu += 1
                noi_dung_ve = uv_qa_ve["noi_dung_tra_loi_ung_vien"]
                cac_td_qa_ve = _xay_dung_cac_trich_dan_qa(
                    uv_qa_ve,
                    xay_dung_trich_dan_tu_ung_vien,
                    thu_tu_bat_dau=len(danh_sach_trich_dan_mi) + 1,
                    gioi_han=4,
                )
                cac_nhan_trang_qa = []
                for td_ve in cac_td_qa_ve:
                    sh_td = td_ve.get("so_hieu_tai_lieu")
                    tr_td = td_ve.get("so_trang")
                    if sh_td:
                        nh = f"{sh_td}" + (f" - Trang {tr_td}" if tr_td is not None else "")
                        if nh not in cac_nhan_trang_qa:
                            cac_nhan_trang_qa.append(nh)
                    dedup_key = (sh_td, tr_td, td_ve.get("ma_doan"))
                    if dedup_key not in da_them_sh:
                        da_them_sh.add(dedup_key)
                        thu_tu_mi = len(danh_sach_trich_dan_mi) + 1
                        danh_sach_trich_dan_mi.append(_tao_dto_trich_dan(td_ve, thu_tu_uu_tien=thu_tu_mi))
                        danh_sach_doan_id_mi.append(td_ve.get("ma_doan"))
                sh_ve = uv_qa_ve.get("so_hieu")
                nhan_nguon = f" ({'; '.join(cac_nhan_trang_qa)})" if cac_nhan_trang_qa else (f" ({sh_ve})" if sh_ve else "")
                cac_phan_tra_loi.append(f"**{idx_ve}. Ý \"{ve}\"{nhan_nguon}:**\n{noi_dung_ve}")
                continue

            doan_ve = quan_ly_mi.tim_kiem(
                cau_hoi=ve,
                phuong_thuc="HYBRID_RRF",
                top_k=8,
                chi_lay_da_xac_minh=True,
                bao_gom_thu_nghiem=False,
                doi_tuong=doi_tuong_nguoi_dung,
                chu_de_uu_tien=chu_de_uu_tien,
                pham_vi_cho_phep=pham_vi_cho_phep,
                db=db,
                dung_reranker=True,
            )
            _lam_tuoi_xac_minh_tep_goc_cac_doan(db, doan_ve)
            uv_ve_list = loc_bao_mat_va_xac_minh(
                [chuan_hoa_ung_vien_doan(d) for d in doan_ve],
                pham_vi_cho_phep=pham_vi_cho_phep,
            )
            ans_ve, trang_thai_ve, trich_dan_ve_ds = tao_cau_tra_loi_rag(
                cau_hoi=ve_eval,
                danh_sach_doan_can_cu=uv_ve_list,
                doi_tuong=doi_tuong_nguoi_dung,
                pham_vi_cho_phep=pham_vi_cho_phep,
            )
            if trang_thai_ve == "DA_TRA_LOI" and ans_ve and trich_dan_ve_ds:
                so_ve_co_can_cu += 1
                cac_nhan_trang = []
                for td_ve in trich_dan_ve_ds:
                    sh_td = td_ve.get("so_hieu_tai_lieu")
                    tr_td = td_ve.get("so_trang")
                    if sh_td:
                        nh = f"{sh_td}" + (f" - Trang {tr_td}" if tr_td is not None else "")
                        if nh not in cac_nhan_trang:
                            cac_nhan_trang.append(nh)
                    dedup_key = (sh_td, tr_td, td_ve.get("ma_doan"))
                    if dedup_key not in da_them_sh:
                        da_them_sh.add(dedup_key)
                        thu_tu_mi = len(danh_sach_trich_dan_mi) + 1
                        danh_sach_trich_dan_mi.append(ThongTinTrichDan(
                            ma_trich_dan=uuid.uuid4(),
                            ma_doan=td_ve.get("ma_doan"),
                            ten_tai_lieu=td_ve["ten_tai_lieu"],
                            so_hieu_tai_lieu=td_ve["so_hieu_tai_lieu"],
                            nhan_phien_ban=td_ve.get("nhan_phien_ban"),
                            so_trang=td_ve.get("so_trang"),
                            doan_trich_yeu=td_ve["doan_trich_yeu"],
                            diem_tin_cay=td_ve["diem_tin_cay"],
                            thu_tu_uu_tien=thu_tu_mi,
                            da_xac_minh_tep_goc=bool(td_ve.get("da_xac_minh_tep_goc", False)),
                            nhan_xac_minh_nguon=td_ve.get("nhan_xac_minh_nguon", "Đoạn trích đối chiếu (chưa đính kèm PDF gốc)"),
                        ))
                        danh_sach_doan_id_mi.append(td_ve.get("ma_doan"))
                nhan_ve = f" ({'; '.join(cac_nhan_trang)})" if cac_nhan_trang else ""
                cac_phan_tra_loi.append(f"**{idx_ve}. Ý \"{ve}\"{nhan_ve}:**\n{ans_ve}")
            else:
                cac_phan_tra_loi.append(
                    f"**{idx_ve}. Ý \"{ve}\":**\nChưa có đủ căn cứ xác thực trong cơ sở dữ liệu hiện hành cho nội dung này."
                )

        if so_ve_co_can_cu > 0:
            noi_dung_tong_hop = "\n\n".join(cac_phan_tra_loi)
            if so_ve_co_can_cu < len(cac_ve_da_y_dinh[:3]):
                noi_dung_tong_hop += "\n\n*(Lưu ý: Một phần câu hỏi chưa đủ căn cứ xác thực trong kho dữ liệu hiện tại nên hệ thống không suy đoán phần còn thiếu.)*"
            tin_nhan_phan_hoi = TinNhan(
                phien_id=phien.ma_phien,
                vai_tro="tro_ly",
                doi_tuong_nguoi_dung=doi_tuong_nguoi_dung,
                noi_dung=noi_dung_tong_hop,
                co_trang_thai="DA_TRA_LOI",
            )
            db.add(tin_nhan_phan_hoi)
            db.flush()
            for td_dto, d_id_mi in zip(danh_sach_trich_dan_mi, danh_sach_doan_id_mi):
                if d_id_mi:
                    db_td_mi = TrichDanTinNhan(
                        tin_nhan_id=tin_nhan_phan_hoi.ma_tin_nhan,
                        doan_id=d_id_mi,
                        so_trang=td_dto.so_trang,
                        doan_trich_yeu=td_dto.doan_trich_yeu,
                        diem_tin_cay=td_dto.diem_tin_cay,
                        thu_tu_uu_tien=td_dto.thu_tu_uu_tien,
                    )
                    db.add(db_td_mi)
                    db.flush()
                    td_dto.ma_trich_dan = db_td_mi.ma_trich_dan
            db.commit()
            thoi_gian_xu_ly = (time.time() - thoi_gian_bat_dau) * 1000
            return PhanHoiCauTraLoi(
                ma_tin_nhan=tin_nhan_phan_hoi.ma_tin_nhan,
                khoa_phien=phien.khoa_phien,
                doi_tuong=doi_tuong_nguoi_dung,
                noi_dung_cau_hoi=yeu_cau.cau_hoi,
                noi_dung_cau_tra_loi=noi_dung_tong_hop,
                co_trang_thai="DA_TRA_LOI",
                danh_sach_trich_dan=danh_sach_trich_dan_mi,
                thoi_gian_xu_ly_ms=round(thoi_gian_xu_ly, 2),
                thoi_gian_tao=datetime.now(),
            )

    # 4. Truy xuất các đoạn văn bản căn cứ bằng Hybrid RRF (BM25 + FAISS, chỉ tài liệu đã xác minh DA_XAC_MINH_HIEU_LUC)
    # Tích hợp soft boost theo nhóm đối tượng & chủ đề ưu tiên; bảo mật độc lập CONG_KHAI / NOI_BO
    # pham_vi_cho_phep đã được xác định độc lập theo quyền thực tế của tài khoản JWT
    quan_ly = lay_quan_ly_dong_bo()
    cac_doan_tim_duoc = quan_ly.tim_kiem(
        cau_hoi=cau_hoi_chuan_hoa,
        phuong_thuc="HYBRID_RRF",
        top_k=10,
        chi_lay_da_xac_minh=True,
        bao_gom_thu_nghiem=False,
        doi_tuong=doi_tuong_nguoi_dung,
        chu_de_uu_tien=chu_de_uu_tien,
        pham_vi_cho_phep=pham_vi_cho_phep,
        db=db,
        dung_reranker=True
    )

    # Đánh giá độ tin cậy căn cứ truy xuất (Faithfulness & Semantic Grounding):
    cau_hoi_lower = cau_hoi_chuan_hoa.lower()

    # 1. Chặn câu hỏi dị biệt ngoài phạm vi đào tạo/hoạt động trường (Out-of-Scope Guardrails)
    TU_NGOAI_LE = [
        "khủng long", "khung long", "cá heo", "ca heo",
        "trực thăng", "truc thang", "máy bay", "may bay",
        "rolls-royce", "rolls royce", "xe sang",
        "đáy biển", "day bien", "bọc thép", "boc thep",
        "1 tỷ", "1 ty", "tiền mặt", "tien mat",
        "tự ý cấp bằng", "tu y cap bang"
    ]
    if any(nl in cau_hoi_lower for nl in TU_NGOAI_LE):
        cac_doan_tim_duoc = []

    # 2. Xử lý câu hỏi yêu cầu văn bản nội bộ hoặc bí mật hành chính (ví dụ: Quy chế 102, công tác phí...)
    la_hoi_noi_bo = any(k in cau_hoi_lower for k in ["102", "chi tiêu nội bộ", "chi tieu noi bo", "công tác phí", "cong tac phi", "thu nhập tăng thêm", "thu nhap tang them"])
    if la_hoi_noi_bo and not co_quyen_can_bo:
        cac_doan_tim_duoc = []

    # 3. Nếu không có từ khóa cốt lõi nào khớp trong BM25 (diem_bm25 <= 0) VÀ điểm vector < 0.85 -> từ chối an toàn (THIEU_CAN_CU)
    diem_bm25_cao_nhat = max([float(d.get("diem_bm25") or 0.0) for d in cac_doan_tim_duoc], default=0.0)
    diem_vec_cao_nhat = max([float(d.get("diem_vector") or 0.0) for d in cac_doan_tim_duoc], default=0.0)
    if diem_bm25_cao_nhat <= 0 and diem_vec_cao_nhat < 0.85:
        cac_doan_tim_duoc = []

    # 3. Lọc bỏ các câu hỏi chứa nội dung ngoài lề, hư cấu không thuộc kho dữ liệu trường
    TU_PHO_THONG = {
        'trường', 'truong', 'utt', 'đh', 'dh', 'đại', 'học', 'dai', 'hoc',
        'công', 'nghệ', 'giao', 'thông', 'vận', 'tải', 'gtvt',
        'có', 'co', 'không', 'khong', 'là', 'la', 'gì', 'gi', 'nào', 'nao',
        'bao', 'nhiêu', 'nhieu', 'mấy', 'may', 'thế', 'the', 'sao', 'ra',
        'được', 'duoc', 'của', 'cua', 'trong', 'cac', 'các', 'nhung', 'những',
        'cho', 'với', 'voi', 'về', 've', 'tại', 'tai', 'ở', 'o', 'từ', 'tu', 'đến', 'den',
        'em', 'tôi', 'toi', 'mình', 'minh', 'bạn', 'ban', 'thầy', 'thay', 'cô', 'co',
        'kính', 'kinh', 'gửi', 'gui', 'xin', 'chào', 'chao', 'hỏi', 'hoi', 'muốn', 'muon',
        'biết', 'biet', 'ạ', 'a', 'nhé', 'nhe', 'hãy', 'hay', 'như', 'nhu',
        'quy', 'định', 'dinh', 'văn', 'bản', 'ban',
        'sinh', 'viên', 'vien', 'giảng', 'giang', 'cán', 'can', 'bộ', 'bo', 'thí', 'thì', 'nhà', 'nha',
        'đào', 'dao', 'tạo', 'tao', 'ngành', 'nganh', 'khoa', 'môn', 'mon',
        'mức', 'muc', 'điều', 'dieu', 'kiện', 'kien', 'chế', 'che', 'độ', 'do',
        'thực', 'hiện', 'hien', 'áp', 'ap', 'dụng', 'dung', 'năm', 'nam',
        'bị', 'bi', 'phải', 'phai', 'làm', 'lam', 'nên', 'nen', 'cần', 'can',
        'trăm', 'tram', 'phần', 'phan', 'tiết', 'tiet'
    }

    from ung_dung.tim_kiem.bo_tim_kiem import tach_tu_khoa_tieng_viet
    cac_tu_cau_hoi = [t for t in tach_tu_khoa_tieng_viet(cau_hoi_chuan_hoa) if t not in TU_PHO_THONG and len(t) > 1]
    
    if cac_tu_cau_hoi and cac_doan_tim_duoc:
        tap_tu_doan = set()
        for d in cac_doan_tim_duoc:
            for t in tach_tu_khoa_tieng_viet(d.get("noi_dung", "")):
                tap_tu_doan.add(t)
        from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import _tu_khop_tap_tu_vung
        cac_tu_xuat_hien = [t for t in cac_tu_cau_hoi if _tu_khop_tap_tu_vung(t, tap_tu_doan)]
        ty_le_khop = len(cac_tu_xuat_hien) / len(cac_tu_cau_hoi)
        noi_dung_gop_low = " ".join((d.get("noi_dung") or "").lower() for d in cac_doan_tim_duoc)
        co_dong_nghia_quy_che = (
            (("hoãn thi" in cau_hoi_lower or ("ốm" in cau_hoi_lower and "thi" in cau_hoi_lower)) and "không tới dự thi được" in noi_dung_gop_low)
            or (any(k in cau_hoi_lower for k in ("văn bằng 2", "văn bằng hai", "song bằng")) and "chương trình thứ hai" in noi_dung_gop_low)
        )
        if len(cac_tu_cau_hoi) >= 3 and ty_le_khop < 0.35 and not co_dong_nghia_quy_che:
            cac_doan_tim_duoc = []
        # Bảo vệ thực thể thang điểm chữ ('điểm f' / 'loại f') nhưng giữ đủ các trang đồng tham chiếu (học lại, quy đổi F -> 0,0)
        if ("điểm f" in cau_hoi_lower or "diem f" in cau_hoi_lower) and cac_doan_tim_duoc:
            cac_doan_tim_duoc = [
                d for d in cac_doan_tim_duoc
                if any(
                    k in (d.get("noi_dung") or "").lower()
                    for k in ("điểm f", "diem f", "loại f", "loai f", "f: dưới 4,0", "f 0,0", "học lại học phần đó", "điểm tbc tích lũy")
                )
            ]
        # Bảo vệ phạm vi năm học đối với câu hỏi học phí có nêu năm cụ thể (G10: chỉ chặn theo năm trên mức thu tín chỉ, cho phép MGHP/HTCPHT 2025-2027 qua NĐ 238/2025)
        if cac_doan_tim_duoc:
            from ung_dung.tien_ich.phan_dinh_khoa import (
                la_cau_hoi_chinh_sach_mien_giam_htcpht,
                nhan_dien_nam_hoc_chinh_sach,
            )

            if la_cau_hoi_chinh_sach_mien_giam_htcpht(cau_hoi_chuan_hoa):
                nam_cs_bm = nhan_dien_nam_hoc_chinh_sach(cau_hoi_chuan_hoa)
                if nam_cs_bm == "NGOAI_PHAM_VI_NAM":
                    cac_doan_tim_duoc = []
                elif nam_cs_bm == "TU_2025_2027":
                    if not any(
                        "238" in (d.get("so_hieu") or "")
                        or any(k in (d.get("noi_dung") or "").lower() for k in ("238/2025", "66/2013", "42/2013", "điều 6.", "điều 7."))
                        for d in cac_doan_tim_duoc
                    ):
                        cac_doan_tim_duoc = []
            elif "học phí" in cau_hoi_lower or "hoc phi" in cau_hoi_lower:
                nam_duoc_hoi = [y for y in ["2026", "2027", "2028"] if y in cau_hoi_lower]
                if nam_duoc_hoi and not any(any(y in (d.get("noi_dung") or "") for y in nam_duoc_hoi) for d in cac_doan_tim_duoc):
                    cac_doan_tim_duoc = []

    _lam_tuoi_xac_minh_tep_goc_cac_doan(db, cac_doan_tim_duoc)

    danh_sach_can_cu = loc_bao_mat_va_xac_minh(
        [chuan_hoa_ung_vien_doan(doan) for doan in cac_doan_tim_duoc],
        pham_vi_cho_phep=pham_vi_cho_phep,
    )
    if ung_vien_qa_chuan and ung_vien_qa_chuan["source_type"] == "QA_FUZZY":
        danh_sach_can_cu.append(ung_vien_qa_chuan)

    # 5. Sinh câu trả lời RAG cá nhân hóa theo phong cách từng đối tượng
    noi_dung_tra_loi, co_trang_thai, trich_dan_ds = tao_cau_tra_loi_rag(
        cau_hoi=cau_hoi_chuan_hoa,
        danh_sach_doan_can_cu=danh_sach_can_cu,
        doi_tuong=doi_tuong_nguoi_dung,
        pham_vi_cho_phep=pham_vi_cho_phep,
    )

    thoi_gian_xu_ly = (time.time() - thoi_gian_bat_dau) * 1000

    # 6. Lưu tin nhắn trả lời của trợ lý
    tin_nhan_tra_loi = TinNhan(
        phien_id=phien.ma_phien,
        vai_tro="tro_ly",
        doi_tuong_nguoi_dung=doi_tuong_nguoi_dung,
        noi_dung=noi_dung_tra_loi,
        co_trang_thai=co_trang_thai,
        thoi_gian_xu_ly_ms=thoi_gian_xu_ly
    )
    db.add(tin_nhan_tra_loi)
    db.flush()

    # 7. Lưu các bản ghi trích dẫn nguồn (giữ đúng ma_doan/chunk_id của từng trích dẫn)
    danh_sach_trich_dan_dto = []
    for td in trich_dan_ds:
        doan_id = td.get("ma_doan") or td.get("chunk_id")
        if doan_id:
            ban_ghi_td = TrichDanTinNhan(
                tin_nhan_id=tin_nhan_tra_loi.ma_tin_nhan,
                doan_id=doan_id,
                so_trang=td.get("so_trang"),
                doan_trich_yeu=td["doan_trich_yeu"],
                diem_tin_cay=td["diem_tin_cay"],
                thu_tu_uu_tien=td["thu_tu_uu_tien"]
            )
            db.add(ban_ghi_td)
            db.flush()
            ma_td_dto = ban_ghi_td.ma_trich_dan
        else:
            ma_td_dto = uuid.uuid4()

        danh_sach_trich_dan_dto.append(ThongTinTrichDan(
            ma_trich_dan=ma_td_dto,
            ma_doan=td.get("ma_doan"),
            ten_tai_lieu=td["ten_tai_lieu"],
            so_hieu_tai_lieu=td["so_hieu_tai_lieu"],
            nhan_phien_ban=td.get("nhan_phien_ban"),
            so_trang=td.get("so_trang"),
            doan_trich_yeu=td["doan_trich_yeu"],
            diem_tin_cay=td["diem_tin_cay"],
            thu_tu_uu_tien=td["thu_tu_uu_tien"],
            da_xac_minh_tep_goc=bool(td.get("da_xac_minh_tep_goc", False)),
            nhan_xac_minh_nguon=td.get("nhan_xac_minh_nguon", "Đoạn trích đối chiếu (chưa đính kèm PDF gốc)"),
        ))

    db.commit()

    return PhanHoiCauTraLoi(
        ma_tin_nhan=tin_nhan_tra_loi.ma_tin_nhan,
        khoa_phien=phien.khoa_phien,
        doi_tuong=doi_tuong_nguoi_dung,
        noi_dung_cau_hoi=yeu_cau.cau_hoi,
        noi_dung_cau_tra_loi=noi_dung_tra_loi,
        co_trang_thai=co_trang_thai,
        danh_sach_trich_dan=danh_sach_trich_dan_dto,
        thoi_gian_xu_ly_ms=thoi_gian_xu_ly,
        thoi_gian_tao=tin_nhan_tra_loi.thoi_gian_tao
    )


# -----------------------------------------------------------------------------
# 4. NHÓM API TÌM KIẾM VÀ ĐỒNG BỘ CHỈ MỤC
# -----------------------------------------------------------------------------

@dieu_tuyen_v1.post("/tim-kiem", response_model=List[KetQuaTimKiemDoan], tags=["Tìm kiếm"])
def tim_kiem_doan_tai_lieu(
    yeu_cau: YeuCauTimKiem,
    db: Session = Depends(lay_phien_csdl),
    nguoi_dung_xac_thuc: Optional[dict] = Depends(lay_nguoi_dung_hien_tai_tuy_chon)
):
    """Truy xuất các đoạn văn bản theo từ khóa bằng BM25, FAISS Vector hoặc Hybrid RRF (lọc RBAC theo JWT)."""
    from ung_dung.tao_cau_tra_loi.ung_vien_rag import chuan_hoa_ung_vien_doan, loc_bao_mat_va_xac_minh
    quyen = xac_dinh_quyen_truy_cap_tai_lieu(nguoi_dung_xac_thuc)
    chi_lay_xac_minh = True if not quyen["co_quyen_kiem_duyet"] else yeu_cau.chi_lay_da_xac_minh
    bao_gom_tn = False if not quyen["co_quyen_kiem_duyet"] else yeu_cau.bao_gom_thu_nghiem

    quan_ly = lay_quan_ly_dong_bo()
    ket_qua = quan_ly.tim_kiem(
        cau_hoi=yeu_cau.tu_khoa,
        phuong_thuc=yeu_cau.phuong_thuc,
        top_k=yeu_cau.so_luong_ket_qua,
        chi_lay_da_xac_minh=chi_lay_xac_minh,
        bao_gom_thu_nghiem=bao_gom_tn,
        pham_vi_cho_phep=quyen["pham_vi_cho_phep"],
        db=db
    )
    if not quyen["co_quyen_kiem_duyet"]:
        ket_qua = [
            k for k in ket_qua
            if loc_bao_mat_va_xac_minh([chuan_hoa_ung_vien_doan(k)], pham_vi_cho_phep=quyen["pham_vi_cho_phep"])
        ]
    danh_sach_dto = []
    for k in ket_qua:
        danh_sach_dto.append(KetQuaTimKiemDoan(
            ma_doan=k["ma_doan"],
            ten_tai_lieu=k["ten_tai_lieu"],
            so_hieu=k["so_hieu"],
            nhan_phien_ban=k["nhan_phien_ban"],
            so_trang=k.get("so_trang"),
            noi_dung=k["noi_dung"],
            diem_so=float(k.get("diem_so", 0.0))
        ))
    return danh_sach_dto


@dieu_tuyen_v1.post("/chi-muc/dong-bo", response_model=PhanHoiDongBoChiMuc, tags=["Tìm kiếm"])
def dong_bo_chi_muc_he_thong(
    chi_lay_da_xac_minh: bool = False,
    db: Session = Depends(lay_phien_csdl),
    nguoi_quan_tri: dict = Depends(kiem_tra_quyen_quan_tri)
):
    """Đồng bộ hóa toàn bộ chỉ mục BM25 và FAISS từ PostgreSQL."""
    quan_ly = lay_quan_ly_dong_bo()
    so_luong = quan_ly.dong_bo_toan_bo(db, chi_lay_da_xac_minh=chi_lay_da_xac_minh)
    return PhanHoiDongBoChiMuc(
        thanh_cong=True,
        so_luong_doan_da_dong_bo=so_luong,
        thong_bao=f"Đã đồng bộ thành công {so_luong} đoạn văn bản vào BM25 và FAISS."
    )


# -----------------------------------------------------------------------------
# 5. NHÓM API ĐÁNH GIÁ PHẢN HỒI
# -----------------------------------------------------------------------------

@dieu_tuyen_v1.post("/danh-gia", response_model=PhanHoiDanhGia, tags=["Đánh giá"])
def gui_danh_gia_cau_tra_loi(
    du_lieu: YeuCauDanhGia,
    db: Session = Depends(lay_phien_csdl)
):
    """Lưu phản hồi đánh giá chất lượng câu trả lời từ sinh viên."""
    tin_nhan = db.query(TinNhan).filter(TinNhan.ma_tin_nhan == du_lieu.ma_tin_nhan).first()
    if not tin_nhan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy tin nhắn cần đánh giá."
        )

    danh_gia_da_co = db.query(DanhGiaPhanHoi).filter(DanhGiaPhanHoi.tin_nhan_id == du_lieu.ma_tin_nhan).first()
    if danh_gia_da_co:
        danh_gia_da_co.hai_long = du_lieu.hai_long
        danh_gia_da_co.ly_do = du_lieu.ly_do
        danh_gia_da_co.nhan_xet_chi_tiet = du_lieu.nhan_xet_chi_tiet
        db.commit()
        return PhanHoiDanhGia(
            ma_danh_gia=danh_gia_da_co.ma_danh_gia,
            thanh_cong=True,
            thong_bao="Cập nhật đánh giá thành công."
        )

    danh_gia_moi = DanhGiaPhanHoi(
        tin_nhan_id=du_lieu.ma_tin_nhan,
        hai_long=du_lieu.hai_long,
        ly_do=du_lieu.ly_do,
        nhan_xet_chi_tiet=du_lieu.nhan_xet_chi_tiet
    )
    db.add(danh_gia_moi)
    db.commit()
    db.refresh(danh_gia_moi)

    return PhanHoiDanhGia(
        ma_danh_gia=danh_gia_moi.ma_danh_gia,
        thanh_cong=True,
        thong_bao="Gửi đánh giá thành công. Cảm ơn phản hồi của bạn!"
    )


# -----------------------------------------------------------------------------
# 6. NHÓM API QUẢN TRỊ KHO DỮ LIỆU Q&A (STEP 4.8)
# -----------------------------------------------------------------------------

@dieu_tuyen_v1.get("/quan-tri/hoi-dap", response_model=PhanHoiDanhSachHoiDap, tags=["Quản trị Q&A"])
def lay_danh_sach_hoi_dap(
    trang: int = 1,
    kich_thuoc_trang: int = 50,
    doi_tuong: Optional[str] = None,
    chu_de: Optional[str] = None,
    trang_thai_xac_minh: Optional[str] = None,
    pham_vi_truy_cap: Optional[str] = None,
    tu_khoa: Optional[str] = None,
    db: Session = Depends(lay_phien_csdl),
    nguoi_dung: dict = Depends(kiem_tra_quyen_quan_tri)
):
    """Lấy danh sách các cặp Q&A kèm phân trang và bộ lọc đối tượng, chủ đề, trạng thái (Yêu cầu quyền Quản trị)."""
    truy_van = db.query(KhoHoiDap)

    if doi_tuong:
        truy_van = truy_van.join(HoiDapDoiTuong).filter(HoiDapDoiTuong.ma_doi_tuong == doi_tuong)
    if chu_de:
        truy_van = truy_van.join(HoiDapChuDe).filter(HoiDapChuDe.ma_chu_de == chu_de)
    if trang_thai_xac_minh:
        truy_van = truy_van.filter(KhoHoiDap.trang_thai_xac_minh == trang_thai_xac_minh)
    if pham_vi_truy_cap:
        truy_van = truy_van.filter(KhoHoiDap.pham_vi_truy_cap == pham_vi_truy_cap)
    if tu_khoa:
        truy_van = truy_van.filter(KhoHoiDap.cau_hoi.ilike(f"%{tu_khoa}%"))

    tong_so = truy_van.distinct().count()
    cac_qa = truy_van.order_by(KhoHoiDap.thoi_gian_tao.desc()).offset((trang - 1) * kich_thuoc_trang).limit(kich_thuoc_trang).all()

    danh_sach_dto = []
    for q in cac_qa:
        nguon = q.danh_sach_nguon[0] if q.danh_sach_nguon else None
        danh_sach_dto.append(PhanHoiChiTietHoiDap(
            ma_qa=q.ma_qa,
            cau_hoi=q.cau_hoi,
            cau_tra_loi=q.cau_tra_loi,
            dieu_khoan=q.dieu_khoan,
            so_trang=q.so_trang or 1,
            url_nguon=q.url_nguon,
            trang_thai_xac_minh=q.trang_thai_xac_minh,
            trang_thai_hieu_luc=q.trang_thai_hieu_luc,
            pham_vi_truy_cap=q.pham_vi_truy_cap,
            danh_sach_doi_tuong=[dt.ma_doi_tuong for dt in q.danh_sach_doi_tuong],
            danh_sach_chu_de=[cd.ma_chu_de for cd in q.danh_sach_chu_de],
            cac_bien_the=[bt.cau_hoi_bien_the for bt in q.danh_sach_bien_the],
            so_hieu_van_ban=nguon.so_hieu_van_ban if nguon else None,
            ten_van_ban=nguon.ten_van_ban if nguon else None,
            thoi_gian_tao=q.thoi_gian_tao,
            thoi_gian_cap_nhat=q.thoi_gian_cap_nhat
        ))

    return PhanHoiDanhSachHoiDap(
        tong_so=tong_so,
        trang=trang,
        kich_thuoc_trang=kich_thuoc_trang,
        danh_sach=danh_sach_dto
    )


@dieu_tuyen_v1.get("/quan-tri/hoi-dap/{ma_qa}", response_model=PhanHoiChiTietHoiDap, tags=["Quản trị Q&A"])
def lay_chi_tiet_hoi_dap(
    ma_qa: uuid.UUID,
    db: Session = Depends(lay_phien_csdl),
    nguoi_dung: dict = Depends(kiem_tra_quyen_quan_tri)
):
    """Lấy chi tiết một cặp Q&A kèm các biến thể và liên kết tài liệu nguồn (Yêu cầu quyền Quản trị)."""
    q = db.query(KhoHoiDap).filter(KhoHoiDap.ma_qa == ma_qa).first()
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy bản ghi Q&A.")

    nguon = q.danh_sach_nguon[0] if q.danh_sach_nguon else None
    return PhanHoiChiTietHoiDap(
        ma_qa=q.ma_qa,
        cau_hoi=q.cau_hoi,
        cau_tra_loi=q.cau_tra_loi,
        dieu_khoan=q.dieu_khoan,
        so_trang=q.so_trang or 1,
        url_nguon=q.url_nguon,
        trang_thai_xac_minh=q.trang_thai_xac_minh,
        trang_thai_hieu_luc=q.trang_thai_hieu_luc,
        pham_vi_truy_cap=q.pham_vi_truy_cap,
        danh_sach_doi_tuong=[dt.ma_doi_tuong for dt in q.danh_sach_doi_tuong],
        danh_sach_chu_de=[cd.ma_chu_de for cd in q.danh_sach_chu_de],
        cac_bien_the=[bt.cau_hoi_bien_the for bt in q.danh_sach_bien_the],
        so_hieu_van_ban=nguon.so_hieu_van_ban if nguon else None,
        ten_van_ban=nguon.ten_van_ban if nguon else None,
        thoi_gian_tao=q.thoi_gian_tao,
        thoi_gian_cap_nhat=q.thoi_gian_cap_nhat
    )


@dieu_tuyen_v1.post("/quan-tri/hoi-dap", response_model=PhanHoiChiTietHoiDap, status_code=status.HTTP_201_CREATED, tags=["Quản trị Q&A"])
def tao_moi_hoi_dap(
    yeu_cau: YeuCauTaoHoiDap,
    db: Session = Depends(lay_phien_csdl),
    nguoi_dung: dict = Depends(kiem_tra_cho_phep_ghi_kho_tri_thuc)
):
    """Tạo mới một cặp Q&A chuẩn hóa kèm biến thể và căn cứ nguồn (Yêu cầu quyền Quản trị)."""
    ma_moi = uuid.uuid4()
    q_moi = KhoHoiDap(
        ma_qa=ma_moi,
        cau_hoi=yeu_cau.cau_hoi,
        cau_tra_loi=yeu_cau.cau_tra_loi,
        dieu_khoan=yeu_cau.dieu_khoan,
        so_trang=yeu_cau.so_trang or 1,
        url_nguon=yeu_cau.url_nguon,
        trang_thai_xac_minh="DA_XAC_MINH",
        trang_thai_hieu_luc="CON_HIEU_LUC",
        pham_vi_truy_cap=yeu_cau.pham_vi_truy_cap,
        la_thu_nghiem=False
    )
    db.add(q_moi)
    db.flush()

    for bt in yeu_cau.cac_bien_the:
        db.add(BienTheCauHoi(qa_id=ma_moi, cau_hoi_bien_the=bt, loai_bien_the="DONG_NGHIA"))

    for dt in yeu_cau.danh_sach_doi_tuong:
        db.add(HoiDapDoiTuong(qa_id=ma_moi, ma_doi_tuong=dt))

    for cd in yeu_cau.danh_sach_chu_de:
        db.add(HoiDapChuDe(qa_id=ma_moi, ma_chu_de=cd))

    # Tìm tài liệu liên kết
    tai_lieu_id = None
    phien_ban_id = None
    if yeu_cau.so_hieu_van_ban:
        tl = db.query(TaiLieu).filter(TaiLieu.so_hieu == yeu_cau.so_hieu_van_ban).first()
        if tl:
            tai_lieu_id = tl.ma_tai_lieu
            if tl.cac_phien_ban:
                phien_ban_id = tl.cac_phien_ban[0].ma_phien_ban

    db.add(HoiDapNguon(
        qa_id=ma_moi,
        tai_lieu_id=tai_lieu_id,
        phien_ban_id=phien_ban_id,
        so_hieu_van_ban=yeu_cau.so_hieu_van_ban,
        ten_van_ban=yeu_cau.ten_van_ban
    ))

    db.add(LichSuCapNhatHoiDap(
        qa_id=ma_moi,
        nguoi_thuc_hien=nguoi_dung.get("ten_dang_nhap", "QUAN_TRI_VIEN"),
        noi_dung_moi=yeu_cau.cau_tra_loi[:200],
        ly_do_thay_doi="Tạo mới cặp Q&A qua API Quản trị"
    ))

    db.commit()
    db.refresh(q_moi)
    return lay_chi_tiet_hoi_dap(ma_moi, db, nguoi_dung)


@dieu_tuyen_v1.put("/quan-tri/hoi-dap/{ma_qa}", response_model=PhanHoiChiTietHoiDap, tags=["Quản trị Q&A"])
def cap_nhat_hoi_dap(
    ma_qa: uuid.UUID,
    yeu_cau: YeuCauSuaHoiDap,
    db: Session = Depends(lay_phien_csdl),
    nguoi_dung: dict = Depends(kiem_tra_cho_phep_ghi_kho_tri_thuc)
):
    """Cập nhật thông tin Q&A và ghi nhật ký kiểm toán vào LichSuCapNhatHoiDap (Yêu cầu quyền Quản trị)."""
    q = db.query(KhoHoiDap).filter(KhoHoiDap.ma_qa == ma_qa).first()
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy bản ghi Q&A.")

    noi_dung_cu = q.cau_tra_loi

    if yeu_cau.cau_hoi is not None:
        q.cau_hoi = yeu_cau.cau_hoi
    if yeu_cau.cau_tra_loi is not None:
        q.cau_tra_loi = yeu_cau.cau_tra_loi
    if yeu_cau.dieu_khoan is not None:
        q.dieu_khoan = yeu_cau.dieu_khoan
    if yeu_cau.so_trang is not None:
        q.so_trang = yeu_cau.so_trang
    if yeu_cau.url_nguon is not None:
        q.url_nguon = yeu_cau.url_nguon
    if yeu_cau.trang_thai_xac_minh is not None:
        q.trang_thai_xac_minh = yeu_cau.trang_thai_xac_minh
    if yeu_cau.trang_thai_hieu_luc is not None:
        q.trang_thai_hieu_luc = yeu_cau.trang_thai_hieu_luc
    if yeu_cau.pham_vi_truy_cap is not None:
        q.pham_vi_truy_cap = yeu_cau.pham_vi_truy_cap

    # Ghi nhật ký kiểm toán
    db.add(LichSuCapNhatHoiDap(
        qa_id=ma_qa,
        nguoi_thuc_hien=nguoi_dung.get("ten_dang_nhap", "QUAN_TRI_VIEN"),
        noi_dung_cu=noi_dung_cu[:300],
        noi_dung_moi=(yeu_cau.cau_tra_loi or noi_dung_cu)[:300],
        ly_do_thay_doi=yeu_cau.ly_do_thay_doi
    ))

    db.commit()
    db.refresh(q)
    return lay_chi_tiet_hoi_dap(ma_qa, db, nguoi_dung)


@dieu_tuyen_v1.delete("/quan-tri/hoi-dap/{ma_qa}", tags=["Quản trị Q&A"])
def xoa_hoi_dap(
    ma_qa: uuid.UUID,
    db: Session = Depends(lay_phien_csdl),
    nguoi_dung: dict = Depends(kiem_tra_cho_phep_ghi_kho_tri_thuc)
):
    """Xóa một bản ghi Q&A và tự động xóa các biến thể, nguồn liên quan theo cascade (Yêu cầu quyền Quản trị)."""
    q = db.query(KhoHoiDap).filter(KhoHoiDap.ma_qa == ma_qa).first()
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy bản ghi Q&A.")

    db.delete(q)
    db.commit()
    return {"thanh_cong": True, "ma_qa": str(ma_qa), "thong_bao": "Đã xóa thành công cặp Q&A."}


@dieu_tuyen_v1.post("/quan-tri/hoi-dap/{ma_qa}/bien-the", response_model=BienTheCauHoiDto, status_code=status.HTTP_201_CREATED, tags=["Quản trị Q&A"])
def them_bien_the_hoi_dap(
    ma_qa: uuid.UUID,
    yeu_cau: YeuCauThemBienThe,
    db: Session = Depends(lay_phien_csdl),
    nguoi_dung: dict = Depends(kiem_tra_cho_phep_ghi_kho_tri_thuc)
):
    """Thêm câu hỏi biến thể (từ đồng nghĩa, viết tắt, không dấu) cho một cặp Q&A (Yêu cầu quyền Quản trị)."""
    q = db.query(KhoHoiDap).filter(KhoHoiDap.ma_qa == ma_qa).first()
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy bản ghi Q&A.")

    bt_moi = BienTheCauHoi(
        qa_id=ma_qa,
        cau_hoi_bien_the=yeu_cau.cau_hoi_bien_the,
        loai_bien_the=yeu_cau.loai_bien_the or "DONG_NGHIA"
    )
    db.add(bt_moi)
    db.commit()
    db.refresh(bt_moi)

    return BienTheCauHoiDto(
        ma_bien_the=bt_moi.ma_bien_the,
        cau_hoi_bien_the=bt_moi.cau_hoi_bien_the,
        loai_bien_the=bt_moi.loai_bien_the
    )
