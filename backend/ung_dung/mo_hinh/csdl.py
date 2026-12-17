"""
Định nghĩa 16 bảng CSDL quan hệ chuẩn 3NF tiếng Việt không dấu cho hệ thống UTT AI Assistant.
Tuân thủ tuyệt đối STEP 2 ERD và tài liệu 13-vietnamese-coding-convention.md.
"""

import uuid
from datetime import datetime, date
from sqlalchemy import (
    Column, String, Text, Boolean, Integer, Float, BigInteger, Date,
    DateTime, ForeignKey, UniqueConstraint, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ung_dung.co_so_du_lieu.ket_noi import CoSoOrm


# ==============================================================================
# NHÓM 1: NGƯỜI DÙNG VÀ PHÂN QUYỀN
# ==============================================================================

class NguoiDung(CoSoOrm):
    """Bảng người dùng và cán bộ quản trị hệ thống."""
    __tablename__ = "nguoi_dung"

    ma_nguoi_dung = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ten_dang_nhap = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    mat_khau_ma_hoa = Column(String(255), nullable=False)
    ho_va_ten = Column(String(100), nullable=False)
    dang_hoat_dong = Column(Boolean, default=True, nullable=False)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Quan hệ
    vai_tro = relationship("VaiTroNguoiDung", back_populates="nguoi_dung", cascade="all, delete-orphan")
    danh_sach_tai_lieu = relationship("TaiLieu", back_populates="nguoi_tao")
    danh_sach_nhat_ky = relationship("NhatKyHeThong", back_populates="nguoi_thuc_hien")


class VaiTro(CoSoOrm):
    """Bảng danh mục các vai trò trong hệ thống (QUAN_TRI_VIEN, CAN_BO_DAO_TAO, SINH_VIEN)."""
    __tablename__ = "vai_tro"

    ma_vai_tro = Column(Integer, primary_key=True, autoincrement=True)
    ten_vai_tro = Column(String(50), unique=True, nullable=False)
    mo_ta = Column(String(255), nullable=True)

    nguoi_dung_vai_tro = relationship("VaiTroNguoiDung", back_populates="vai_tro")


class VaiTroNguoiDung(CoSoOrm):
    """Bảng liên kết giữa người dùng và vai trò."""
    __tablename__ = "vai_tro_nguoi_dung"

    ma_nguoi_dung = Column(UUID(as_uuid=True), ForeignKey("nguoi_dung.ma_nguoi_dung", ondelete="CASCADE"), primary_key=True)
    ma_vai_tro = Column(Integer, ForeignKey("vai_tro.ma_vai_tro", ondelete="CASCADE"), primary_key=True)

    nguoi_dung = relationship("NguoiDung", back_populates="vai_tro")
    vai_tro = relationship("VaiTro", back_populates="nguoi_dung_vai_tro")


# ==============================================================================
# NHÓM 2: HỒ SƠ TÀI LIỆU VÀ PHIÊN BẢN VĂN BẢN
# ==============================================================================

class TaiLieu(CoSoOrm):
    """Bảng hồ sơ tài liệu logic."""
    __tablename__ = "tai_lieu"

    ma_tai_lieu = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tieu_de = Column(String(255), nullable=False, index=True)
    so_hieu = Column(String(100), unique=True, nullable=False, index=True)
    don_vi_ban_hanh = Column(String(100), nullable=False)
    pham_vi_ap_dung = Column(Text, nullable=True)
    url_nguon = Column(String(500), nullable=True)
    ngay_thu_thap = Column(Date, nullable=True)
    la_thu_nghiem = Column(Boolean, default=False, nullable=False, index=True)
    pham_vi_truy_cap = Column(String(50), default="CONG_KHAI", nullable=False)  # CONG_KHAI, NOI_BO_CAN_BO, NOI_BO_GIANG_VIEN
    da_xoa = Column(Boolean, default=False, nullable=False)
    nguoi_tao_id = Column(UUID(as_uuid=True), ForeignKey("nguoi_dung.ma_nguoi_dung"), nullable=True)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    nguoi_tao = relationship("NguoiDung", back_populates="danh_sach_tai_lieu")
    cac_phien_ban = relationship("PhienBanTaiLieu", back_populates="tai_lieu", cascade="all, delete-orphan")
    danh_sach_doi_tuong = relationship("TaiLieuDoiTuong", back_populates="tai_lieu", cascade="all, delete-orphan")
    danh_sach_chu_de = relationship("TaiLieuChuDe", back_populates="tai_lieu", cascade="all, delete-orphan")


class PhienBanTaiLieu(CoSoOrm):
    """Bảng lưu trữ từng phiên bản ban hành của văn bản quy chế."""
    __tablename__ = "phien_ban_tai_lieu"

    ma_phien_ban = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tai_lieu_id = Column(UUID(as_uuid=True), ForeignKey("tai_lieu.ma_tai_lieu", ondelete="RESTRICT"), nullable=False)
    nhan_phien_ban = Column(String(30), nullable=False)
    ngay_ban_hanh = Column(Date, nullable=False)
    ngay_hieu_luc = Column(Date, nullable=True)
    ngay_het_hieu_luc = Column(Date, nullable=True)
    trang_thai_hieu_luc = Column(String(30), nullable=False, default="CHUA_XAC_MINH")
    # Giá trị hợp lệ: CHUA_XAC_MINH, DA_XAC_MINH_HIEU_LUC, HET_HIEU_LUC, CO_MAU_THUAN, CHUA_RO_HIEU_LUC
    trang_thai_xu_ly = Column(String(30), nullable=False, default="DRAFT")
    # Giá trị hợp lệ: DRAFT, PROCESSING, READY, FAILED
    nguoi_xac_minh = Column(String(100), nullable=True)
    phien_ban_thay_the_id = Column(UUID(as_uuid=True), ForeignKey("phien_ban_tai_lieu.ma_phien_ban"), nullable=True)
    ghi_chu = Column(Text, nullable=True)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint("tai_lieu_id", "nhan_phien_ban", name="uq_tai_lieu_phien_ban"),
    )

    tai_lieu = relationship("TaiLieu", back_populates="cac_phien_ban")
    tep_tin = relationship("TepTaiLieu", back_populates="phien_ban", uselist=False, cascade="all, delete-orphan")
    cac_tac_vu = relationship("TacVuXuLy", back_populates="phien_ban", cascade="all, delete-orphan")
    cac_trang = relationship("TrangTaiLieu", back_populates="phien_ban", cascade="all, delete-orphan")
    cac_doan = relationship("DoanTaiLieu", back_populates="phien_ban", cascade="all, delete-orphan")
    danh_sach_sieu_du_lieu = relationship("SieuDuLieuTaiLieu", back_populates="phien_ban", cascade="all, delete-orphan")


class TepTaiLieu(CoSoOrm):
    """Bảng lưu trữ thông tin tệp vật lý (PDF, DOCX) tải lên."""
    __tablename__ = "tep_tai_lieu"

    ma_tep = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phien_ban_id = Column(UUID(as_uuid=True), ForeignKey("phien_ban_tai_lieu.ma_phien_ban", ondelete="CASCADE"), nullable=False, unique=True)
    ten_tep_goc = Column(String(255), nullable=False)
    loai_tep = Column(String(10), nullable=False)  # pdf, docx
    duong_dan_luu = Column(String(500), nullable=False)
    kich_thuoc_bytes = Column(BigInteger, nullable=False)
    ma_bam_sha256 = Column(String(64), unique=True, nullable=False, index=True)
    thoi_gian_tai_len = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    phien_ban = relationship("PhienBanTaiLieu", back_populates="tep_tin")


class TacVuXuLy(CoSoOrm):
    """Bảng theo dõi tiến trình nạp liệu, băm đoạn, trích xuất text."""
    __tablename__ = "tac_vu_xu_ly"

    ma_tac_vu = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phien_ban_id = Column(UUID(as_uuid=True), ForeignKey("phien_ban_tai_lieu.ma_phien_ban", ondelete="CASCADE"), nullable=False)
    trang_thai = Column(String(30), nullable=False, default="DANG_XU_LY")  # DANG_XU_LY, THANH_CONG, THAT_BAI
    tong_so_trang = Column(Integer, default=0)
    tong_so_doan = Column(Integer, default=0)
    thong_bao_loi = Column(Text, nullable=True)
    thoi_gian_bat_dau = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    thoi_gian_hoan_thanh = Column(DateTime(timezone=True), nullable=True)

    phien_ban = relationship("PhienBanTaiLieu", back_populates="cac_tac_vu")


class TrangTaiLieu(CoSoOrm):
    """Bảng lưu trữ văn bản thô theo số trang PDF vật lý."""
    __tablename__ = "trang_tai_lieu"

    ma_trang = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phien_ban_id = Column(UUID(as_uuid=True), ForeignKey("phien_ban_tai_lieu.ma_phien_ban", ondelete="CASCADE"), nullable=False)
    so_trang = Column(Integer, nullable=False)
    van_ban_tho = Column(Text, nullable=False)
    canh_bao_scan = Column(Boolean, default=False)

    phien_ban = relationship("PhienBanTaiLieu", back_populates="cac_trang")
    cac_doan = relationship("DoanTaiLieu", back_populates="trang_goc")


class DoanTaiLieu(CoSoOrm):
    """Bảng lưu trữ các phân đoạn văn bản RAG đã băm."""
    __tablename__ = "doan_tai_lieu"

    ma_doan = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phien_ban_id = Column(UUID(as_uuid=True), ForeignKey("phien_ban_tai_lieu.ma_phien_ban", ondelete="CASCADE"), nullable=False)
    trang_id = Column(UUID(as_uuid=True), ForeignKey("trang_tai_lieu.ma_trang", ondelete="SET NULL"), nullable=True)
    thu_tu_doan = Column(Integer, nullable=False)
    noi_dung = Column(Text, nullable=False)
    so_trang = Column(Integer, nullable=True)
    duong_dan_tieu_de = Column(Text, nullable=True)
    so_luong_token = Column(Integer, nullable=False, default=0)
    faiss_id = Column(BigInteger, unique=True, nullable=True)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    phien_ban = relationship("PhienBanTaiLieu", back_populates="cac_doan")
    trang_goc = relationship("TrangTaiLieu", back_populates="cac_doan")
    danh_sach_trich_dan = relationship("TrichDanTinNhan", back_populates="doan_goc")


class SieuDuLieuTaiLieu(CoSoOrm):
    """Bảng lưu siêu dữ liệu tùy biến (cặp khóa - giá trị)."""
    __tablename__ = "sieu_du_lieu_tai_lieu"

    ma_sieu_du_lieu = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phien_ban_id = Column(UUID(as_uuid=True), ForeignKey("phien_ban_tai_lieu.ma_phien_ban", ondelete="CASCADE"), nullable=False)
    khoa_sieu_du_lieu = Column(String(100), nullable=False)
    gia_tri_sieu_du_lieu = Column(Text, nullable=False)

    phien_ban = relationship("PhienBanTaiLieu", back_populates="danh_sach_sieu_du_lieu")


class TuDienThuatNgu(CoSoOrm):
    """Bảng quản lý từ viết tắt và thuật ngữ học vụ UTT (HP, SV, ĐKHP, TKB)."""
    __tablename__ = "tu_dien_thuat_ngu"

    ma_thuat_ngu = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tu_viet_tat = Column(String(50), unique=True, nullable=False, index=True)
    cum_tu_day_du = Column(String(255), nullable=False)
    giai_thich = Column(Text, nullable=True)


# ==============================================================================
# NHÓM 2.5: CÁ NHÂN HÓA ĐỐI TƯỢNG VÀ CHỦ ĐỀ TÀI LIỆU (STEP 4.6)
# ==============================================================================

class DoiTuongNguoiDung(CoSoOrm):
    """Bảng danh mục 7 nhóm đối tượng người dùng chuẩn UTT."""
    __tablename__ = "doi_tuong_nguoi_dung"

    ma_doi_tuong = Column(String(50), primary_key=True)
    ten_doi_tuong = Column(String(100), nullable=False)
    mo_ta = Column(Text, nullable=True)
    thu_tu_hien_thi = Column(Integer, default=0, nullable=False)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    danh_sach_tai_lieu = relationship("TaiLieuDoiTuong", back_populates="doi_tuong", cascade="all, delete-orphan")


class ChuDeTaiLieu(CoSoOrm):
    """Bảng danh mục các nhóm chủ đề tài liệu chuẩn hóa."""
    __tablename__ = "chu_de_tai_lieu"

    ma_chu_de = Column(String(50), primary_key=True)
    ten_chu_de = Column(String(100), nullable=False)
    mo_ta = Column(Text, nullable=True)
    thu_tu_hien_thi = Column(Integer, default=0, nullable=False)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    danh_sach_tai_lieu = relationship("TaiLieuChuDe", back_populates="chu_de", cascade="all, delete-orphan")


class TaiLieuDoiTuong(CoSoOrm):
    """Bảng liên kết nhiều-nhiều giữa tài liệu và đối tượng người dùng."""
    __tablename__ = "tai_lieu_doi_tuong"

    ma_tai_lieu = Column(UUID(as_uuid=True), ForeignKey("tai_lieu.ma_tai_lieu", ondelete="CASCADE"), primary_key=True)
    ma_doi_tuong = Column(String(50), ForeignKey("doi_tuong_nguoi_dung.ma_doi_tuong", ondelete="CASCADE"), primary_key=True)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    tai_lieu = relationship("TaiLieu", back_populates="danh_sach_doi_tuong")
    doi_tuong = relationship("DoiTuongNguoiDung", back_populates="danh_sach_tai_lieu")


class TaiLieuChuDe(CoSoOrm):
    """Bảng liên kết nhiều-nhiều giữa tài liệu và chủ đề."""
    __tablename__ = "tai_lieu_chu_de"

    ma_tai_lieu = Column(UUID(as_uuid=True), ForeignKey("tai_lieu.ma_tai_lieu", ondelete="CASCADE"), primary_key=True)
    ma_chu_de = Column(String(50), ForeignKey("chu_de_tai_lieu.ma_chu_de", ondelete="CASCADE"), primary_key=True)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    tai_lieu = relationship("TaiLieu", back_populates="danh_sach_chu_de")
    chu_de = relationship("ChuDeTaiLieu", back_populates="danh_sach_tai_lieu")


# ==============================================================================
# NHÓM 3: HỘI THOẠI, TIN NHẮN VÀ TRÍCH DẪN NGUỒN
# ==============================================================================

class PhienHoiThoai(CoSoOrm):
    """Bảng lưu trữ phiên trò chuyện của người dùng/sinh viên."""
    __tablename__ = "phien_hoi_thoai"

    ma_phien = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    khoa_phien = Column(String(100), unique=True, nullable=False, index=True)
    nguoi_dung_id = Column(UUID(as_uuid=True), ForeignKey("nguoi_dung.ma_nguoi_dung", ondelete="SET NULL"), nullable=True)
    doi_tuong = Column(String(50), default="KHAC", nullable=False)
    dia_chi_ip = Column(String(45), nullable=True)
    thong_tin_thiet_bi = Column(String(255), nullable=True)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    thoi_gian_tuong_tac_cuoi = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    cac_tin_nhan = relationship("TinNhan", back_populates="phien_hoi_thoai", cascade="all, delete-orphan")


class TinNhan(CoSoOrm):
    """Bảng lưu trữ nội dung từng lượt hỏi đáp trong phiên."""
    __tablename__ = "tin_nhan"

    ma_tin_nhan = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phien_id = Column(UUID(as_uuid=True), ForeignKey("phien_hoi_thoai.ma_phien", ondelete="CASCADE"), nullable=False)
    vai_tro = Column(String(20), nullable=False)  # nguoi_dung, tro_ly
    doi_tuong_nguoi_dung = Column(String(50), nullable=True)
    noi_dung = Column(Text, nullable=False)
    y_dinh_truy_van = Column(String(50), nullable=True)
    co_trang_thai = Column(String(30), default="BINH_THUONG")  # DA_TRA_LOI, THIEU_CAN_CU, CO_MAU_THUAN, LOI_DICH_VU
    thoi_gian_xu_ly_ms = Column(Float, nullable=True)
    tong_so_token = Column(Integer, nullable=True)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    phien_hoi_thoai = relationship("PhienHoiThoai", back_populates="cac_tin_nhan")
    danh_sach_trich_dan = relationship("TrichDanTinNhan", back_populates="tin_nhan", cascade="all, delete-orphan")
    danh_gia = relationship("DanhGiaPhanHoi", back_populates="tin_nhan", uselist=False, cascade="all, delete-orphan")


class TrichDanTinNhan(CoSoOrm):
    """Bảng lưu trữ các căn cứ trích dẫn nguồn văn bản cho từng câu trả lời."""
    __tablename__ = "trich_dan_tin_nhan"

    ma_trich_dan = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tin_nhan_id = Column(UUID(as_uuid=True), ForeignKey("tin_nhan.ma_tin_nhan", ondelete="CASCADE"), nullable=False)
    doan_id = Column(UUID(as_uuid=True), ForeignKey("doan_tai_lieu.ma_doan", ondelete="RESTRICT"), nullable=False)
    so_trang = Column(Integer, nullable=True)
    doan_trich_yeu = Column(Text, nullable=False)
    diem_tin_cay = Column(Float, nullable=False)
    thu_tu_uu_tien = Column(Integer, nullable=False, default=1)

    tin_nhan = relationship("TinNhan", back_populates="danh_sach_trich_dan")
    doan_goc = relationship("DoanTaiLieu", back_populates="danh_sach_trich_dan")


# ==============================================================================
# NHÓM 4: ĐÁNH GIÁ, BENCHMARK VÀ NHẬT KÝ HỆ THỐNG
# ==============================================================================

class DanhGiaPhanHoi(CoSoOrm):
    """Bảng phản hồi của người dùng cho câu trả lời của trợ lý."""
    __tablename__ = "danh_gia_phan_hoi"

    ma_danh_gia = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tin_nhan_id = Column(UUID(as_uuid=True), ForeignKey("tin_nhan.ma_tin_nhan", ondelete="CASCADE"), nullable=False, unique=True)
    hai_long = Column(Boolean, nullable=False)  # True: Like/Hài lòng, False: Dislike/Không hài lòng
    ly_do = Column(String(50), nullable=True)  # SAI_THONG_TIN, THIEU_CAN_CU, KHONG_RO_RANG
    nhan_xet_chi_tiet = Column(Text, nullable=True)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    tin_nhan = relationship("TinNhan", back_populates="danh_gia")


class CauHoiKiemThu(CoSoOrm):
    """Bộ dữ liệu 100-150 câu hỏi benchmark chuẩn hóa cho Đề tài 04."""
    __tablename__ = "cau_hoi_kiem_thu"

    ma_cau_hoi = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    noi_dung_cau_hoi = Column(Text, nullable=False)
    cau_tra_loi_chuan = Column(Text, nullable=True)
    tai_lieu_dich_id = Column(UUID(as_uuid=True), ForeignKey("tai_lieu.ma_tai_lieu"), nullable=True)
    so_trang_dich = Column(Integer, nullable=True)
    chu_de = Column(String(50), nullable=False)  # QUY_CHE, DANG_KY_HOC, HOC_PHI, XET_TOT_NGHIEP
    co_dap_an = Column(Boolean, default=True, nullable=False)


class KetQuaKiemThu(CoSoOrm):
    """Kết quả đo lường thực nghiệm các chiến lược Chunking & Retrieval."""
    __tablename__ = "ket_qua_kiem_thu"

    ma_ket_qua = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cau_hoi_id = Column(UUID(as_uuid=True), ForeignKey("cau_hoi_kiem_thu.ma_cau_hoi", ondelete="CASCADE"), nullable=False)
    chien_luoc_chunking = Column(String(50), nullable=False)  # CO_DINH_300, CO_DINH_500, THEO_DIEU_KHOAN
    phuong_phap_truy_xuat = Column(String(50), nullable=False)  # BM25, E5_VECTOR, HYBRID_RRF, HYBRID_RERANK
    do_chinh_xac_recall_5 = Column(Float, nullable=False)
    chi_so_mrr = Column(Float, nullable=False)
    thoi_gian_phan_hoi_ms = Column(Float, nullable=False)
    thoi_gian_chay = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class NhatKyHeThong(CoSoOrm):
    """Bảng ghi nhật ký kiểm toán và bảo mật hệ thống."""
    __tablename__ = "nhat_ky_he_thong"

    ma_nhat_ky = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nguoi_thuc_hien_id = Column(UUID(as_uuid=True), ForeignKey("nguoi_dung.ma_nguoi_dung", ondelete="SET NULL"), nullable=True)
    hanh_dong = Column(String(100), nullable=False)
    thuc_the_tac_dong = Column(String(50), nullable=True)
    ma_thuc_the = Column(String(100), nullable=True)
    chi_tiet = Column(Text, nullable=True)
    dia_chi_ip = Column(String(45), nullable=True)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    nguoi_thuc_hien = relationship("NguoiDung", back_populates="danh_sach_nhat_ky")


class CauHinhHeThongCSDL(CoSoOrm):
    """Bảng lưu trữ tham số cấu hình động trong cơ sở dữ liệu."""
    __tablename__ = "cau_hinh_he_thong"

    khoa_cau_hinh = Column(String(100), primary_key=True)
    gia_tri_cau_hinh = Column(Text, nullable=False)
    mo_ta = Column(String(255), nullable=True)
    thoi_gian_cap_nhat = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


# ==============================================================================
# NHÓM 5: KHO DỮ LIỆU CÂU HỎI VÀ ĐÁP ÁN (Q&A) - STEP 4.8
# ==============================================================================

class KhoHoiDap(CoSoOrm):
    """Bảng lưu trữ kho tri thức các cặp câu hỏi - đáp án chính thức UTT."""
    __tablename__ = "kho_hoi_dap"

    ma_qa = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cau_hoi = Column(Text, nullable=False, index=True)
    cau_tra_loi = Column(Text, nullable=False)
    dieu_khoan = Column(String(100), nullable=True)
    so_trang = Column(Integer, nullable=True)
    url_nguon = Column(String(500), nullable=True)
    trang_thai_xac_minh = Column(String(30), nullable=False, default="DA_XAC_MINH")
    # Giá trị: DA_XAC_MINH, CHO_RA_SOAT, CHUA_XAC_MINH
    trang_thai_hieu_luc = Column(String(30), nullable=False, default="CON_HIEU_LUC")
    # Giá trị: CON_HIEU_LUC, HET_HIEU_LUC, CHO_CAP_NHAT
    pham_vi_truy_cap = Column(String(50), nullable=False, default="CONG_KHAI")
    # Giá trị: CONG_KHAI, NOI_BO_CAN_BO, NOI_BO_GIANG_VIEN
    la_thu_nghiem = Column(Boolean, default=False, nullable=False)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    thoi_gian_cap_nhat = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Quan hệ
    danh_sach_bien_the = relationship("BienTheCauHoi", back_populates="hoi_dap", cascade="all, delete-orphan")
    danh_sach_nguon = relationship("HoiDapNguon", back_populates="hoi_dap", cascade="all, delete-orphan")
    danh_sach_doi_tuong = relationship("HoiDapDoiTuong", back_populates="hoi_dap", cascade="all, delete-orphan")
    danh_sach_chu_de = relationship("HoiDapChuDe", back_populates="hoi_dap", cascade="all, delete-orphan")
    lich_su_cap_nhat = relationship("LichSuCapNhatHoiDap", back_populates="hoi_dap", cascade="all, delete-orphan")


class BienTheCauHoi(CoSoOrm):
    """Bảng lưu trữ các biến thể câu hỏi (từ đồng nghĩa, viết tắt, không dấu, ngôn ngữ đời thường)."""
    __tablename__ = "bien_the_cau_hoi"

    ma_bien_the = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    qa_id = Column(UUID(as_uuid=True), ForeignKey("kho_hoi_dap.ma_qa", ondelete="CASCADE"), nullable=False)
    cau_hoi_bien_the = Column(Text, nullable=False, index=True)
    loai_bien_the = Column(String(50), nullable=True)  # DONG_NGHIA, KHONG_DAU, VIET_TAT, DOI_THUONG
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now())

    hoi_dap = relationship("KhoHoiDap", back_populates="danh_sach_bien_the")


class HoiDapNguon(CoSoOrm):
    """Bảng liên kết cặp Q&A với tài liệu quy chế, phiên bản và đoạn trích dẫn nguồn."""
    __tablename__ = "hoi_dap_nguon"

    ma_lien_ket = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    qa_id = Column(UUID(as_uuid=True), ForeignKey("kho_hoi_dap.ma_qa", ondelete="CASCADE"), nullable=False)
    tai_lieu_id = Column(UUID(as_uuid=True), ForeignKey("tai_lieu.ma_tai_lieu", ondelete="SET NULL"), nullable=True)
    phien_ban_id = Column(UUID(as_uuid=True), ForeignKey("phien_ban_tai_lieu.ma_phien_ban", ondelete="SET NULL"), nullable=True)
    doan_id = Column(UUID(as_uuid=True), ForeignKey("doan_tai_lieu.ma_doan", ondelete="SET NULL"), nullable=True)
    so_hieu_van_ban = Column(String(100), nullable=True)
    ten_van_ban = Column(String(255), nullable=True)

    hoi_dap = relationship("KhoHoiDap", back_populates="danh_sach_nguon")
    tai_lieu = relationship("TaiLieu")
    phien_ban = relationship("PhienBanTaiLieu")
    doan = relationship("DoanTaiLieu")


class HoiDapDoiTuong(CoSoOrm):
    """Bảng liên kết N-N giữa cặp Q&A và đối tượng người dùng (7 nhóm)."""
    __tablename__ = "hoi_dap_doi_tuong"

    qa_id = Column(UUID(as_uuid=True), ForeignKey("kho_hoi_dap.ma_qa", ondelete="CASCADE"), primary_key=True)
    ma_doi_tuong = Column(String(50), primary_key=True)  # HOC_SINH_THPT, THI_SINH, SINH_VIEN, PHU_HUYNH, GIANG_VIEN, CAN_BO, KHAC

    hoi_dap = relationship("KhoHoiDap", back_populates="danh_sach_doi_tuong")


class HoiDapChuDe(CoSoOrm):
    """Bảng liên kết N-N giữa cặp Q&A và chủ đề nghiệp vụ."""
    __tablename__ = "hoi_dap_chu_de"

    qa_id = Column(UUID(as_uuid=True), ForeignKey("kho_hoi_dap.ma_qa", ondelete="CASCADE"), primary_key=True)
    ma_chu_de = Column(String(50), primary_key=True)  # TUYEN_SINH, DAO_TAO, QUY_CHE, HOC_PHI_HOC_BONG...

    hoi_dap = relationship("KhoHoiDap", back_populates="danh_sach_chu_de")


class LichSuCapNhatHoiDap(CoSoOrm):
    """Bảng ghi nhật ký kiểm toán và lịch sử thay đổi của từng cặp Q&A."""
    __tablename__ = "lich_su_cap_nhat_hoi_dap"

    ma_lich_su = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    qa_id = Column(UUID(as_uuid=True), ForeignKey("kho_hoi_dap.ma_qa", ondelete="CASCADE"), nullable=False)
    nguoi_thuc_hien = Column(String(100), default="HE_THONG")
    noi_dung_cu = Column(Text, nullable=True)
    noi_dung_moi = Column(Text, nullable=True)
    ly_do_thay_doi = Column(String(255), nullable=False)
    thoi_gian = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    hoi_dap = relationship("KhoHoiDap", back_populates="lich_su_cap_nhat")


# ==============================================================================
# NHÓM 6: LIVE CHAT CÁN BỘ TƯ VẤN & TICKET HỖ TRỢ (CỘNG THÊM AN TOÀN)
# ==============================================================================

class PhienHoTroTrucTiep(CoSoOrm):
    """Phiên hỗ trợ trực tiếp (Live Chat) giữa người dùng và cán bộ tư vấn UTT."""
    __tablename__ = "phien_ho_tro_truc_tiep"

    ma_phien_ho_tro = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phien_hoi_thoai_id = Column(UUID(as_uuid=True), ForeignKey("phien_hoi_thoai.ma_phien", ondelete="SET NULL"), nullable=True)
    ma_khach_truy_cap_hash = Column(String(64), nullable=False)
    ma_hien_thi = Column(String(30), nullable=False)
    ten_nguoi_yeu_cau = Column(String(100), nullable=True)
    doi_tuong = Column(String(50), default="KHAC", nullable=False)
    chu_de_ho_tro = Column(String(255), nullable=True)
    trang_thai = Column(String(30), default="CHO_TIEP_NHAN", nullable=False, index=True)
    # Trạng thái chuẩn: CHO_TIEP_NHAN, DANG_TU_VAN, DA_KET_THUC, DA_HUY
    can_bo_phu_trach_id = Column(UUID(as_uuid=True), ForeignKey("nguoi_dung.ma_nguoi_dung", ondelete="SET NULL"), nullable=True, index=True)
    nguoi_dong_phien = Column(String(30), nullable=True)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    thoi_gian_tiep_nhan = Column(DateTime(timezone=True), nullable=True)
    thoi_gian_ket_thuc = Column(DateTime(timezone=True), nullable=True)
    thoi_gian_cap_nhat = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    can_bo_phu_trach = relationship("NguoiDung")
    tin_nhan_ho_tro = relationship("TinNhanHoTro", back_populates="phien_ho_tro", cascade="all, delete-orphan")
    tickets = relationship("TicketHoTro", back_populates="phien_ho_tro")


class TinNhanHoTro(CoSoOrm):
    """Tin nhắn trong phiên Live Chat (hỗ trợ chống nhân đôi qua client_msg_id)."""
    __tablename__ = "tin_nhan_ho_tro"

    ma_tin_nhan = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phien_ho_tro_id = Column(UUID(as_uuid=True), ForeignKey("phien_ho_tro_truc_tiep.ma_phien_ho_tro", ondelete="CASCADE"), nullable=False, index=True)
    client_msg_id = Column(String(64), nullable=True)
    nguoi_gui_loai = Column(String(20), nullable=False)  # NGUOI_DUNG, CAN_BO, TRO_LY_AI, HE_THONG
    nguoi_gui_id = Column(UUID(as_uuid=True), ForeignKey("nguoi_dung.ma_nguoi_dung", ondelete="SET NULL"), nullable=True)
    ten_nguoi_gui = Column(String(100), nullable=False)
    noi_dung = Column(Text, nullable=False)
    thoi_gian_gui = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)

    __table_args__ = (
        UniqueConstraint("phien_ho_tro_id", "client_msg_id", name="uq_livechat_client_msg"),
    )

    phien_ho_tro = relationship("PhienHoTroTrucTiep", back_populates="tin_nhan_ho_tro")


class TicketHoTro(CoSoOrm):
    """Ticket yêu cầu hỗ trợ gắn liền với phiên Live Chat hoặc yêu cầu ngoại tuyến."""
    __tablename__ = "ticket_ho_tro"

    ma_ticket = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ma_ticket_hien_thi = Column(String(30), unique=True, nullable=False)
    phien_ho_tro_id = Column(UUID(as_uuid=True), ForeignKey("phien_ho_tro_truc_tiep.ma_phien_ho_tro", ondelete="SET NULL"), nullable=True)
    tieu_de = Column(String(255), nullable=False)
    mo_ta = Column(Text, nullable=True)
    trang_thai = Column(String(30), default="MOI", nullable=False, index=True)  # MOI, DANG_XU_LY, DA_GIAI_QUYET, DA_DONG
    muc_do_uu_tien = Column(String(20), default="TRUNG_BINH", nullable=False)  # THAP, TRUNG_BINH, CAO
    can_bo_phu_trach_id = Column(UUID(as_uuid=True), ForeignKey("nguoi_dung.ma_nguoi_dung", ondelete="SET NULL"), nullable=True)
    ghi_chu_noi_bo = Column(Text, nullable=True)
    thoi_gian_tao = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    thoi_gian_cap_nhat = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    phien_ho_tro = relationship("PhienHoTroTrucTiep", back_populates="tickets")
    can_bo_phu_trach = relationship("NguoiDung")


class TrangThaiCanBo(CoSoOrm):
    """Trạng thái trực tuyến thực tế của cán bộ tư vấn trong PostgreSQL."""
    __tablename__ = "trang_thai_can_bo"

    can_bo_id = Column(UUID(as_uuid=True), ForeignKey("nguoi_dung.ma_nguoi_dung", ondelete="CASCADE"), primary_key=True)
    dang_truc_tuyen = Column(Boolean, default=False, nullable=False)
    lan_cuoi_hoat_dong = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
