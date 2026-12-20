"""
Lược đồ Pydantic kiểm tra tính hợp lệ dữ liệu đầu vào/ra (Data Transfer Objects).
100% tiếng Việt không dấu.
"""

from typing import List, Optional, Literal
from datetime import datetime, date
from uuid import UUID
from pydantic import BaseModel, Field


class HieuDinhTrangOcr(BaseModel):
    model_config = {"extra": "forbid"}
    van_ban_hieu_dinh: Optional[str] = Field(None, min_length=1, max_length=100_000)
    da_soat: Optional[bool] = None
    phien_ban: Optional[int] = Field(None, ge=1)


# -----------------------------------------------------------------------------
# 1. KIỂM TRA HỆ THỐNG
# -----------------------------------------------------------------------------

class PhanHoiKiemTraHeThong(BaseModel):
    """Phản hồi kiểm tra trạng thái hoạt động của hệ thống."""
    trang_thai: str = Field(..., description="Trạng thái dịch vụ: SAN_SANG, DANG_BAO_TRI")
    phien_ban: str = Field(..., description="Phiên bản API")
    moi_truong: str = Field(..., description="Môi trường chạy")
    thoi_gian: datetime = Field(..., description="Thời gian máy chủ")


class PhanHoiKiemTraCSDL(BaseModel):
    """Phản hồi kiểm tra tình trạng kết nối CSDL PostgreSQL."""
    ket_noi_csdl: bool = Field(..., description="Trạng thái kết nối CSDL")
    may_chu_csdl: str = Field(..., description="Địa chỉ máy chủ CSDL")
    ten_csdl: str = Field(..., description="Tên cơ sở dữ liệu")
    thong_bao: str = Field(..., description="Thông điệp chi tiết")


# -----------------------------------------------------------------------------
# 1.5. DANH MỤC ĐỐI TƯỢNG VÀ CHỦ ĐỀ (STEP 4.6)
# -----------------------------------------------------------------------------

class DoiTuongDto(BaseModel):
    """Thông tin nhóm đối tượng người dùng."""
    ma_doi_tuong: str
    ten_doi_tuong: str
    mo_ta: Optional[str] = None
    thu_tu_hien_thi: int = 0

    class Config:
        from_attributes = True


class ChuDeDto(BaseModel):
    """Thông tin nhóm chủ đề tài liệu."""
    ma_chu_de: str
    ten_chu_de: str
    mo_ta: Optional[str] = None
    thu_tu_hien_thi: int = 0

    class Config:
        from_attributes = True


class ThongKeDoiTuongDto(BaseModel):
    """Thống kê tài liệu theo nhóm đối tượng."""
    ma_doi_tuong: str
    ten_doi_tuong: str
    so_luong_tai_lieu: int = 0
    so_luong_da_xac_minh: int = 0
    canh_bao_thieu_du_lieu: bool = False


# -----------------------------------------------------------------------------
# 2. HỒ SƠ TÀI LIỆU
# -----------------------------------------------------------------------------

class YeuCauTaoTaiLieu(BaseModel):
    """Dữ liệu yêu cầu tạo mới hồ sơ văn bản."""
    tieu_de: str = Field(..., min_length=5, max_length=255, description="Tiêu đề văn bản")
    so_hieu: str = Field(..., min_length=2, max_length=100, description="Số hiệu văn bản")
    don_vi_ban_hanh: str = Field(..., min_length=2, max_length=100, description="Đơn vị ban hành")
    pham_vi_ap_dung: Optional[str] = Field(None, description="Phạm vi áp dụng")
    url_nguon: Optional[str] = Field(None, description="URL nguồn chính thức")
    ngay_thu_thap: Optional[date] = Field(None, description="Ngày thu thập tài liệu")
    la_thu_nghiem: bool = Field(default=False, description="Tài liệu thử nghiệm hay chính thức")
    pham_vi_truy_cap: str = Field(default="CONG_KHAI", description="CONG_KHAI, NOI_BO_CAN_BO, NOI_BO_GIANG_VIEN")
    danh_sach_doi_tuong: List[str] = Field(default=[], description="Danh sách mã đối tượng người dùng áp dụng")
    danh_sach_chu_de: List[str] = Field(default=[], description="Danh sách mã chủ đề áp dụng")
    nhan_phien_ban: str = Field(default="1.0", description="Nhãn phiên bản ban hành ban đầu")
    ngay_ban_hanh: date = Field(..., description="Ngày ban hành văn bản")
    ngay_hieu_luc: Optional[date] = Field(None, description="Ngày văn bản bắt đầu có hiệu lực")
    trang_thai_hieu_luc: str = Field(default="CHUA_XAC_MINH", description="Trạng thái hiệu lực nghiệp vụ")


class PhanHoiChiTietTaiLieu(BaseModel):
    """Thông tin chi tiết hồ sơ tài liệu trả về cho client."""
    ma_tai_lieu: UUID
    tieu_de: str
    so_hieu: str
    don_vi_ban_hanh: str
    pham_vi_ap_dung: Optional[str] = None
    url_nguon: Optional[str] = None
    ngay_thu_thap: Optional[date] = None
    la_thu_nghiem: bool = False
    pham_vi_truy_cap: str = "CONG_KHAI"
    danh_sach_doi_tuong: List[str] = []
    danh_sach_chu_de: List[str] = []
    da_xoa: bool
    thoi_gian_tao: datetime
    so_luong_phien_ban: int = 0
    nhan_phien_ban_moi_nhat: Optional[str] = None
    ma_phien_ban_moi_nhat: Optional[UUID] = None
    trang_thai_hieu_luc: Optional[str] = None
    trang_thai_xu_ly: Optional[str] = None
    nguoi_xac_minh: Optional[str] = None
    tong_so_trang: Optional[int] = None
    tong_so_doan: Optional[int] = None

    class Config:
        from_attributes = True


class YeuCauSuaTaiLieu(BaseModel):
    """Dữ liệu yêu cầu cập nhật siêu dữ liệu tài liệu."""
    tieu_de: Optional[str] = Field(None, min_length=5, max_length=255)
    so_hieu: Optional[str] = Field(None, min_length=2, max_length=100)
    don_vi_ban_hanh: Optional[str] = Field(None, min_length=2, max_length=100)
    pham_vi_ap_dung: Optional[str] = None
    url_nguon: Optional[str] = None
    ngay_thu_thap: Optional[date] = None
    la_thu_nghiem: Optional[bool] = None
    pham_vi_truy_cap: Optional[str] = None
    danh_sach_doi_tuong: Optional[List[str]] = None
    danh_sach_chu_de: Optional[List[str]] = None


class ThongTinTrangXemTruoc(BaseModel):
    """Thông tin trang văn bản xem trước."""
    ma_trang: UUID
    so_trang: int
    do_dai_ky_tu: int
    canh_bao_scan: bool
    van_ban_trich_yeu: str


class ThongTinDoanXemTruoc(BaseModel):
    """Thông tin đoạn văn bản đã băm xem trước."""
    ma_doan: UUID
    thu_tu_doan: int
    so_trang: Optional[int] = None
    duong_dan_tieu_de: Optional[str] = None
    noi_dung: str
    so_luong_token: int


class PhanHoiXemTruocTaiLieu(BaseModel):
    """Nội dung bóc tách chi tiết phục vụ xem trước và nghiệm thu dữ liệu."""
    ma_tai_lieu: UUID
    tieu_de: str
    so_hieu: str
    don_vi_ban_hanh: str
    url_nguon: Optional[str] = None
    ngay_thu_thap: Optional[date] = None
    la_thu_nghiem: bool
    nhan_phien_ban: str
    ma_phien_ban: Optional[UUID] = None
    trang_thai_hieu_luc: str
    nguoi_xac_minh: Optional[str] = None
    tong_so_trang: int
    tong_so_doan: int
    danh_sach_trang: List[ThongTinTrangXemTruoc] = []
    danh_sach_doan: List[ThongTinDoanXemTruoc] = []


class PhanHoiTaiLenTaiLieu(BaseModel):
    """Phản hồi sau khi tải lên và xử lý tệp văn bản."""
    thanh_cong: bool
    ma_tai_lieu: UUID
    ma_phien_ban: UUID
    tieu_de: str
    so_hieu: str
    ten_tep: str
    loai_tep: str
    tong_so_trang: int
    tong_so_doan: int
    trang_thai_hieu_luc: str
    trang_thai_xu_ly: str
    la_thu_nghiem: bool = False
    thong_bao: str


class PhanHoiDanhSachTaiLieu(BaseModel):
    """Danh sách tài liệu có phân trang."""
    tong_so: int
    trang_hien_tai: int
    so_luong_moi_trang: int
    danh_sach: List[PhanHoiChiTietTaiLieu]


# -----------------------------------------------------------------------------
# 3. TRÒ CHUYỆN, HỎI ĐÁP VÀ TRÍCH DẪN
# -----------------------------------------------------------------------------

class ThongTinTrichDan(BaseModel):
    """Thông tin căn cứ trích dẫn nguồn văn bản cho câu trả lời."""
    ma_trich_dan: UUID
    ma_doan: Optional[UUID] = None
    ten_tai_lieu: str
    so_hieu_tai_lieu: str
    nhan_phien_ban: Optional[str] = None
    so_trang: Optional[int] = None
    doan_trich_yeu: str
    diem_tin_cay: float
    thu_tu_uu_tien: int
    da_xac_minh_tep_goc: bool = Field(
        default=False,
        description="True chỉ khi có ma_doan thực tế thuộc văn bản gốc toàn văn đã đối chiếu xác thực"
    )
    nhan_xac_minh_nguon: str = Field(
        default="Đoạn trích đối chiếu (chưa đính kèm PDF gốc)",
        description="Nhãn minh bạch mức độ xác minh của nguồn trích dẫn"
    )


class YeuCauTaoPhienHoiThoai(BaseModel):
    """Yêu cầu khởi tạo một phiên hội thoại mới."""
    thong_tin_thiet_bi: Optional[str] = None
    doi_tuong: Optional[str] = Field(default="KHAC", description="Đối tượng người dùng (HOC_SINH_THPT, THI_SINH, SINH_VIEN, PHU_HUYNH, GIANG_VIEN, CAN_BO, KHAC)")


class PhanHoiPhienHoiThoai(BaseModel):
    """Thông tin phiên hội thoại trả về."""
    ma_phien: UUID
    khoa_phien: str
    doi_tuong: str = "KHAC"
    thoi_gian_tao: datetime
    thoi_gian_tuong_tac_cuoi: datetime

    class Config:
        from_attributes = True


class YeuCauGuiCauHoi(BaseModel):
    """Yêu cầu gửi câu hỏi tới trợ lý AI."""
    cau_hoi: str = Field(..., min_length=2, max_length=2000, description="Nội dung câu hỏi của người dùng")
    khoa_phien: Optional[str] = Field(None, description="Khóa phiên hội thoại (nếu có)")
    doi_tuong: Optional[str] = Field(default="KHAC", description="Đối tượng người dùng: HOC_SINH_THPT, THI_SINH, SINH_VIEN, PHU_HUYNH, GIANG_VIEN, CAN_BO, KHAC")
    chu_de_uu_tien: Optional[str] = Field(None, description="Chủ đề ưu tiên (nếu có)")
    bao_gom_thu_nghiem: bool = Field(default=False, description="Cho phép tìm kiếm trên cả tài liệu thử nghiệm giả lập")


class CauHoiD8(YeuCauGuiCauHoi):
    khoa: Optional[int] = Field(None, ge=1, le=99)
    he_dao_tao: Optional[Literal["CHINH_QUY", "TU_XA", "VLVH", "LIEN_THONG"]] = None


class PhanHoiCauTraLoi(BaseModel):
    """Kết quả phản hồi của trợ lý AI bao gồm câu trả lời và căn cứ trích dẫn."""
    ma_tin_nhan: UUID
    khoa_phien: str
    doi_tuong: Optional[str] = "KHAC"
    noi_dung_cau_hoi: str
    noi_dung_cau_tra_loi: str
    co_trang_thai: str = Field(..., description="DA_TRA_LOI, THIEU_CAN_CU, CO_MAU_THUAN, LOI_DICH_VU")
    danh_sach_trich_dan: List[ThongTinTrichDan] = []
    thoi_gian_xu_ly_ms: float
    thoi_gian_tao: datetime


# -----------------------------------------------------------------------------
# 4. TÌM KIẾM TRUY XUẤT
# -----------------------------------------------------------------------------

class XacNhanCanBo(BaseModel):
    ma_de_xuat: UUID
    ten_nguoi_duyet: str
    loai_kien_thuc: Literal["QUY_CHE", "HUONG_DAN_NGHIEP_VU"]
    thoi_diem_xuat_ban: datetime
    ngay_het_han: Optional[datetime] = None
    ma_phan_hoi: str


class PhanHoiCoNguon(PhanHoiCauTraLoi):
    # Chỉ đăng ký model này khi mở xuất bản để giữ hợp đồng D6 khi tắt.
    loai_nguon_tra_loi: Optional[Literal["QUY_CHE_PDF", "CAN_BO_XAC_NHAN"]] = None
    thong_tin_xac_nhan_can_bo: Optional[XacNhanCanBo] = None


class PhanHoiD8(PhanHoiCoNguon):
    nguon_sinh_tra_loi: Optional[
        Literal[
            "D8_AI_CHAT",
            "D8_TRICH_DOAN_GOC",
            "D6_AI_CHAT",
            "D7_AI_CHAT",
            "XEM_NGUON",
            "TRA_CUU_HO_SO",
            "TU_VAN_TUYEN_SINH",
            "LAM_RO_CAU_HOI",
        ]
    ] = None
    chat_nguon_gon: bool = False
    phien_ban_d8_id: Optional[UUID] = None
    sha256_d8: Optional[str] = None


class YeuCauTimKiem(BaseModel):
    """Yêu cầu tìm kiếm đoạn tài liệu theo từ khóa hoặc câu hỏi."""
    tu_khoa: str = Field(..., min_length=2, description="Từ khóa tìm kiếm")
    phuong_thuc: str = Field(default="HYBRID_RRF", description="BM25, E5_VECTOR, HYBRID_RRF")
    so_luong_ket_qua: int = Field(default=5, ge=1, le=20)
    chi_lay_da_xac_minh: bool = Field(default=False, description="Chỉ lấy tài liệu có trạng thái DA_XAC_MINH_HIEU_LUC")
    bao_gom_thu_nghiem: bool = Field(default=False, description="Bao gồm dữ liệu thử nghiệm giả lập")


class KetQuaTimKiemDoan(BaseModel):
    """Kết quả trả về của một đoạn tài liệu được tìm thấy."""
    ma_doan: UUID
    ten_tai_lieu: str
    so_hieu: str
    nhan_phien_ban: str
    so_trang: Optional[int] = None
    noi_dung: str
    diem_so: float


class PhanHoiDongBoChiMuc(BaseModel):
    """Kết quả đồng bộ chỉ mục BM25 và FAISS."""
    thanh_cong: bool
    so_luong_doan_da_dong_bo: int
    thong_bao: str


# -----------------------------------------------------------------------------
# 5. ĐÁNH GIÁ PHẢN HỒI
# -----------------------------------------------------------------------------

class YeuCauDanhGia(BaseModel):
    """Yêu cầu gửi đánh giá câu trả lời từ người dùng."""
    ma_tin_nhan: UUID
    hai_long: bool
    ly_do: Optional[str] = None
    nhan_xet_chi_tiet: Optional[str] = None


class PhanHoiDanhGia(BaseModel):
    """Phản hồi sau khi lưu đánh giá."""
    ma_danh_gia: UUID
    thanh_cong: bool
    thong_bao: str


# -----------------------------------------------------------------------------
# 6. KHO DỮ LIỆU CÂU HỎI & ĐÁP ÁN (Q&A) - STEP 4.8
# -----------------------------------------------------------------------------

class BienTheCauHoiDto(BaseModel):
    """DTO thông tin biến thể câu hỏi."""
    ma_bien_the: Optional[UUID] = None
    cau_hoi_bien_the: str
    loai_bien_the: Optional[str] = "DONG_NGHIA"


class YeuCauTaoHoiDap(BaseModel):
    """Yêu cầu tạo mới cặp Q&A chuẩn hóa."""
    cau_hoi: str = Field(..., min_length=5, description="Nội dung câu hỏi chuẩn")
    cau_tra_loi: str = Field(..., min_length=10, description="Nội dung câu trả lời chuẩn xác")
    dieu_khoan: Optional[str] = Field(None, description="Điều khoản căn cứ (ví dụ: Điều 6, Mục 1)")
    so_trang: Optional[int] = Field(1, ge=1, description="Số trang trong tài liệu gốc")
    url_nguon: Optional[str] = Field(None, description="Đường dẫn bài viết/tài liệu tham chiếu")
    so_hieu_van_ban: Optional[str] = Field(None, description="Số hiệu văn bản pháp quy nguồn")
    ten_van_ban: Optional[str] = Field(None, description="Tên văn bản nguồn")
    cac_bien_the: List[str] = Field(default=[], description="Danh sách các câu hỏi biến thể")
    danh_sach_doi_tuong: List[str] = Field(default=["SINH_VIEN"], description="Danh sách nhóm đối tượng")
    danh_sach_chu_de: List[str] = Field(default=["DAO_TAO"], description="Danh sách nhóm chủ đề")
    pham_vi_truy_cap: str = Field(default="CONG_KHAI", description="CONG_KHAI, NOI_BO_CAN_BO")


class YeuCauSuaHoiDap(BaseModel):
    """Yêu cầu cập nhật cặp Q&A."""
    cau_hoi: Optional[str] = None
    cau_tra_loi: Optional[str] = None
    dieu_khoan: Optional[str] = None
    so_trang: Optional[int] = None
    url_nguon: Optional[str] = None
    trang_thai_xac_minh: Optional[str] = None  # DA_XAC_MINH, CHO_RA_SOAT, CHUA_XAC_MINH
    trang_thai_hieu_luc: Optional[str] = None  # CON_HIEU_LUC, HET_HIEU_LUC, CHO_CAP_NHAT
    pham_vi_truy_cap: Optional[str] = None     # CONG_KHAI, NOI_BO_CAN_BO
    ly_do_thay_doi: str = Field(default="Cập nhật thông tin Q&A", description="Lý do chỉnh sửa để ghi nhật ký")


class YeuCauThemBienThe(BaseModel):
    """Yêu cầu thêm biến thể câu hỏi."""
    cau_hoi_bien_the: str = Field(..., min_length=3, description="Nội dung câu hỏi biến thể")
    loai_bien_the: Optional[str] = Field(default="DONG_NGHIA", description="DONG_NGHIA, KHONG_DAU, VIET_TAT, DOI_THUONG")


class PhanHoiChiTietHoiDap(BaseModel):
    """Thông tin chi tiết một cặp Q&A trả về cho client/quản trị viên."""
    ma_qa: UUID
    cau_hoi: str
    cau_tra_loi: str
    dieu_khoan: Optional[str] = None
    so_trang: Optional[int] = 1
    url_nguon: Optional[str] = None
    trang_thai_xac_minh: str = "DA_XAC_MINH"
    trang_thai_hieu_luc: str = "CON_HIEU_LUC"
    pham_vi_truy_cap: str = "CONG_KHAI"
    danh_sach_doi_tuong: List[str] = []
    danh_sach_chu_de: List[str] = []
    cac_bien_the: List[str] = []
    so_hieu_van_ban: Optional[str] = None
    ten_van_ban: Optional[str] = None
    thoi_gian_tao: datetime
    thoi_gian_cap_nhat: datetime


class PhanHoiDanhSachHoiDap(BaseModel):
    """Phản hồi danh sách cặp Q&A kèm phân trang."""
    tong_so: int
    trang: int = 1
    kich_thuoc_trang: int = 50
    danh_sach: List[PhanHoiChiTietHoiDap]


# -----------------------------------------------------------------------------
# DTO XÁC THỰC VÀ BẢO MẬT PHÂN QUYỀN (STEP 4.8 HOTFIX)
# -----------------------------------------------------------------------------

class YeuCauDangNhap(BaseModel):
    """Thông tin đăng nhập của người dùng."""
    ten_dang_nhap: str
    mat_khau: str


class PhanHoiDangNhap(BaseModel):
    """Phản hồi mã JWT token và vai trò sau khi đăng nhập thành công."""
    ma_truy_cap: str
    loai_token: str = "bearer"
    ten_dang_nhap: str
    ho_va_ten: str
    danh_sach_vai_tro: List[str]
    thoi_gian_het_han_phut: int


# -----------------------------------------------------------------------------
# DTO LIVE CHAT CÁN BỘ TƯ VẤN & QUẢN LÝ TICKETS
# -----------------------------------------------------------------------------

class TinNhanNguCanhDto(BaseModel):
    vai_tro: str
    noi_dung: str = Field(..., max_length=2000)


class YeuCauTaoPhienLiveChat(BaseModel):
    ten_nguoi_yeu_cau: Optional[str] = Field(None, max_length=100)
    doi_tuong: str = Field(default="KHAC", max_length=50)
    chu_de_ho_tro: Optional[str] = Field(None, max_length=255)
    phien_hoi_thoai_id: Optional[UUID] = None
    lich_su_ai: List[TinNhanNguCanhDto] = Field(default=[], max_length=10)


class YeuCauGuiTinNhanLiveChat(BaseModel):
    noi_dung: str = Field(..., min_length=1, max_length=2000)
    client_msg_id: Optional[str] = Field(None, max_length=64)


class TinNhanLiveChatDto(BaseModel):
    ma_tin_nhan: UUID
    phien_ho_tro_id: UUID
    client_msg_id: Optional[str] = None
    nguoi_gui_loai: str
    ten_nguoi_gui: str
    noi_dung: str
    thoi_gian_gui: datetime

    class Config:
        from_attributes = True


class PhienLiveChatDto(BaseModel):
    ma_phien_ho_tro: UUID
    ma_hien_thi: str
    ten_nguoi_yeu_cau: Optional[str] = None
    doi_tuong: str
    chu_de_ho_tro: Optional[str] = None
    trang_thai: str
    can_bo_phu_trach_id: Optional[UUID] = None
    ten_can_bo_phu_trach: Optional[str] = None
    nguoi_dong_phien: Optional[str] = None
    thoi_gian_tao: datetime
    thoi_gian_tiep_nhan: Optional[datetime] = None
    thoi_gian_ket_thuc: Optional[datetime] = None
    thoi_gian_cap_nhat: datetime


class TicketHoTroDto(BaseModel):
    ma_ticket: UUID
    ma_ticket_hien_thi: str
    phien_ho_tro_id: Optional[UUID] = None
    tieu_de: str
    mo_ta: Optional[str] = None
    trang_thai: str
    muc_do_uu_tien: str
    can_bo_phu_trach_id: Optional[UUID] = None
    ten_can_bo_phu_trach: Optional[str] = None
    ghi_chu_noi_bo: Optional[str] = None
    thoi_gian_tao: datetime
    thoi_gian_cap_nhat: datetime


class YeuCauCapNhatTicket(BaseModel):
    trang_thai: Optional[str] = Field(None, max_length=30)
    muc_do_uu_tien: Optional[str] = Field(None, max_length=20)
    can_bo_phu_trach_id: Optional[UUID] = None
    ghi_chu_noi_bo: Optional[str] = Field(None, max_length=2000)


class YeuCauHeartbeatCanBo(BaseModel):
    dang_truc_tuyen: bool = True


class PhanHoiTongQuanLiveChat(BaseModel):
    cho_tiep_nhan: int
    dang_tu_van: int
    da_ket_thuc: int
    ticket_chua_giai_quyet: int
    can_bo_online: int
