"""
Module quản lý cấu hình tập trung cho hệ thống UTT AI Assistant.
Đọc các tham số từ biến môi trường hoặc tệp .env.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache


class CauHinhHeThong(BaseSettings):
    BAT_DE_XUAT_QA_LIVE_CHAT: bool = False
    BAT_KIEM_DUYET_QA: bool = False
    BAT_XUAT_BAN_QA_LIVE_CHAT: bool = False

    """Lớp cấu hình hệ thống kế thừa từ BaseSettings của Pydantic."""
    
    # 1. Môi trường chung
    MOI_TRUONG: str = Field(default="phat_trien", description="Môi trường chạy: phat_trien, kiem_thu, san_xuat")
    CHE_DO_GO_LOI: bool = Field(default=True, description="Bật/tắt chế độ debug")
    TEN_HE_THONG: str = Field(default="UTT AI Assistant", description="Tên ứng dụng")
    PHIEN_BAN: str = Field(default="1.0.0", description="Phiên bản hệ thống")
    
    # 2. Cổng dịch vụ
    CONG_BACKEND: int = Field(default=8000, description="Cổng dịch vụ backend")
    CONG_FRONTEND: int = Field(default=5173, description="Cổng dịch vụ frontend")
    
    # 3. Cấu hình Cơ sở dữ liệu PostgreSQL
    CSDL_NGUOI_DUNG: str = Field(default="utt_ung_dung", description="Tên tài khoản kết nối CSDL")
    CSDL_MAT_KHAU: str = Field(default="utt_mat_khau_bao_mat_2026", description="Mật khẩu tài khoản CSDL")
    CSDL_TEN: str = Field(default="utt_ai_assistant", description="Tên cơ sở dữ liệu")
    CSDL_MAY_CHU: str = Field(default="db", description="Tên máy chủ CSDL hoặc tên container")
    CSDL_CONG: int = Field(default=5432, description="Cổng CSDL nội bộ")
    URL_CSDL: str = Field(
        default="postgresql+psycopg://utt_ung_dung:utt_mat_khau_bao_mat_2026@db:5432/utt_ai_assistant",
        description="Chuỗi kết nối SQLAlchemy CSDL"
    )
    
    # 4. Bảo mật & Xác thực JWT
    KHOA_BI_MAT_JWT: str = Field(
        default="utt_khoa_bi_mat_jwt_khong_chia_se_2026_rat_an_toan_32_ky_tu",
        description="Khóa bí mật ký token JWT"
    )
    THOI_GIAN_HET_HAN_PHUT: int = Field(default=1440, description="Thời hạn hiệu lực của JWT (phút)")
    THUAT_TOAN_JWT: str = Field(default="HS256", description="Thuật toán mã hóa JWT")
    
    # 5. Cấu hình RAG & Mô hình AI
    MO_HINH_EMBEDDING: str = Field(
        default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        description="Tên mô hình vector hóa đa ngôn ngữ"
    )
    MO_HINH_RERANKER: str = Field(
        default="cross-encoder/ms-marco-MiniLM-L-6-v2",
        description="Mô hình tái xếp hạng Reranker"
    )
    DUONG_DAN_CHI_MUC_FAISS: str = Field(
        default="/ung_dung/du_lieu/chi_muc_vector/faiss_index.bin",
        description="Đường dẫn lưu trữ chỉ mục FAISS"
    )
    
    # 6. LLM API
    BAT_LLM: bool = Field(default=False, description="Bật/tắt mô hình AI LLM tạo sinh (mặc định TẮT)")
    LOAI_LLM: str = Field(default="gemini", description="Nhà cung cấp LLM: gemini, openai, ollama")
    TEN_MO_HINH_LLM: str = Field(default="gemini-3.8-flash", description="Tên mô hình AI LLM chính (Gemini 3.8 Flash)")
    TEN_MO_HINH_DU_PHONG: str = Field(default="gemini-3.5-flash-lite", description="Tên mô hình AI LLM dự phòng Free Tier")
    DANH_SACH_MODEL_FREE_TIER_CHO_PHEP: list = Field(
        default=["gemini-3.8-flash", "gemini-3.5-flash-lite"],
        description="Danh sách các model ID được phép sử dụng ở chế độ Free Tier (chỉ duy trì 3.8 Flash và 3.5 Flash-Lite)"
    )
    GEMINI_API_KEY: str = Field(default="", description="Khóa API Google Gemini (đọc từ biến môi trường)")
    GEMINI_FREE_TIER_ONLY: bool = Field(
        default=True,
        description="Chốt chặn cấp ứng dụng giới hạn Free Tier, người dùng cần xác nhận dự án Google không có Billing"
    )
    GIOI_HAN_RPM_GEMINI: int = Field(default=15, description="Giới hạn Request Per Minute của Gemini Free Tier")
    GIOI_HAN_RPD_GEMINI: int = Field(default=1500, description="Giới hạn Request Per Day của Gemini Free Tier")
    GIOI_HAN_TOKEN_PHUT: int = Field(default=1000000, description="Giới hạn Token Per Minute của Gemini Free Tier")
    THOI_GIAN_CHO_GOI_LLM_GIAY: int = Field(default=10, description="Thời gian chờ tối đa cho request gọi LLM (giây)")
    OPENAI_API_KEY: str = Field(default="", description="Khóa API OpenAI")
    OLLAMA_BASE_URL: str = Field(default="http://localhost:11434", description="URL Ollama cục bộ")
    
    # 7. Tham số RAG
    KICH_THUOC_DOAN_KY_TU: int = Field(default=500, description="Kích thước đoạn văn bản tối đa")
    DO_CHONG_LAN_KY_TU: int = Field(default=100, description="Độ chồng lấn giữa các đoạn")
    SO_DOAN_TRUY_XUAT_TOP_K: int = Field(default=5, description="Số lượng đoạn tài liệu lấy ra tối đa")
    NGUONG_TIN_CAY_DIEM_SO: float = Field(default=0.35, description="Ngưỡng điểm tin cậy tối thiểu để trả lời")
    NGUONG_RERANKER: float = Field(default=0.45, description="Ngưỡng tin cậy của bộ Reranker")

    # 8. Chế độ đóng băng ghi kho tri thức (Read-Only Knowledge Freeze cho Pha 1)
    BAT_QUAN_LY_VONG_DOI_TAI_LIEU: bool = False
    BAT_OCR_PDF_SCAN: bool = False
    BAT_D8_AI: bool = False
    BAT_D8_AI_CHAT_TAI_LIEU: bool = False
    BAT_XET_TUYEN_THU: bool = False
    CHO_PHEP_NANG_CAP_STAGING_5435: bool = False
    CHO_PHEP_PRODUCTION_CLOUD: bool = False
    THU_MUC_MINH_CHUNG_TUYEN_SINH: str = ""
    D8_AI_NHA_CUNG_CAP: str = "gemini"
    D8_AI_CHI_GOI_FREE_TIER: bool = True
    D8_AI_MODEL: str = ""
    D8_AI_MODEL_DU_PHONG: str = ""
    D8_AI_BASE_URL: str = ""
    GROQ_API_KEY: str = Field("", repr=False)
    OPENROUTER_API_KEY: str = Field("", repr=False)
    D8_AI_TIMEOUT_RERANK_GIAY: float = Field(12.0, gt=0, le=60)
    D8_AI_TIMEOUT_QA_GIAY: float = Field(22.0, gt=0, le=120)
    D8_AI_TIMEOUT_CHAT_GIAY: float = Field(12.0, gt=0, le=60)
    D8_AI_MAX_UNG_VIEN: int = Field(8, ge=1, le=8)
    D8_AI_MAX_QA: int = Field(15, ge=1, le=15)
    OCR_DPI: int = Field(270, ge=150, le=300)
    OCR_MAX_PIXELS: int = Field(12_000_000, ge=100_000, le=20_000_000)
    OCR_MAX_TRANG: int = Field(20, ge=1, le=100)
    OCR_TIMEOUT_TRANG: int = Field(45, ge=1, le=180)
    OCR_TIMEOUT_TAC_VU: int = Field(300, ge=1, le=1800)
    OCR_NGUONG_TIN_CAY: int = Field(70, ge=0, le=100)
    DONG_BANG_KHO_TRI_THUC: bool = Field(
        default=True,
        description="Bật chế độ đóng băng ghi kho tri thức (chặn 8 API ghi Admin CMS bằng HTTP 503 trước khi ghi đĩa/DB)"
    )
    THONG_BAO_DONG_BANG_KHO_TRI_THUC: str = Field(
        default=(
            "Kho tri thức hiện đang ở chế độ đóng băng bảo trì (Read-Only Knowledge Freeze) để bảo toàn tính toàn vẹn dữ liệu. "
            "Mọi thao tác tải lên, thêm, sửa, xóa tài liệu và Q&A qua API quản trị tạm thời ngừng tiếp nhận; "
            "cập nhật dữ liệu chỉ được thực hiện qua gói Artifact SQL đã ký phê duyệt."
        ),
        description="Thông báo bảo trì trả về cho 8 API ghi Admin CMS khi đóng băng kho tri thức"
    )

    # 9. Chế độ xác minh nguồn tệp gốc từ PostgreSQL (public.tep_tai_lieu) + đĩa
    CHE_DO_XAC_MINH_TEP_GOC: str = Field(
        default="CHUYEN_TIEP",
        description="CHUYEN_TIEP (ưu tiên DB, cho phép whitelist 1710 khi tep_tai_lieu=0) hoặc DB_ONLY (bắt buộc tuyệt đối từ tep_tai_lieu)"
    )
    BAT_BUOC_TEP_GOC_TU_DB: bool = Field(
        default=False,
        description="Nếu True, ép chế độ DB_ONLY không fallback whitelist hardcode"
    )

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def lay_cau_hinh() -> CauHinhHeThong:
    """Hàm lấy cấu hình hệ thống (sử dụng cache để không đọc lại tệp nhiều lần)."""
    return CauHinhHeThong()
