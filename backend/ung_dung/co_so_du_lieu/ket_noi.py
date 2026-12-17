"""
Khởi tạo và quản lý kết nối cơ sở dữ liệu PostgreSQL qua SQLAlchemy ORM.
"""

import os
from typing import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh

cai_dat = lay_cau_hinh()

STAGING_SYSTEM_IDENTIFIER = "7714358299993459420"


def kiem_tra_rang_buoc_staging() -> bool:
    """
    Khi chạy ở chế độ Staging (MOI_TRUONG=staging hoặc BAT_BUOC_MUC_TIEU_STAGING=True),
    bắt buộc xác minh URL_CSDL truyền từ biến môi trường tiến trình trỏ chính xác
    tới 127.0.0.1:5435/utt_ai_assistant_staging dưới vai trò utt_app_runtime (có mật khẩu),
    tuyệt đối không cho phép rơi về cấu hình Docker (.env -> db:5432).
    """
    moi_truong = os.environ.get("MOI_TRUONG", getattr(cai_dat, "MOI_TRUONG", "")).strip().lower()
    bat_buoc = os.environ.get("BAT_BUOC_MUC_TIEU_STAGING", "").strip().lower() in ("1", "true", "yes", "on")
    if moi_truong != "staging" and not bat_buoc:
        return False

    env_url = os.environ.get("URL_CSDL", "").strip()
    if not env_url:
        raise RuntimeError(
            "ABORT_STAGING_GUARD: Thiếu biến môi trường URL_CSDL trong tiến trình; "
            "từ chối khởi động để không rơi về tệp .env (Docker db:5432)."
        )

    parsed = make_url(env_url)
    if (
        parsed.host != "127.0.0.1"
        or parsed.port != 5435
        or parsed.database != "utt_ai_assistant_staging"
        or parsed.username != "utt_app_runtime"
        or not parsed.password
    ):
        raise RuntimeError(
            "ABORT_STAGING_GUARD: URL_CSDL sai phạm vi Staging bắt buộc "
            f"(yêu cầu utt_app_runtime@127.0.0.1:5435/utt_ai_assistant_staging có mật khẩu, "
            f"nhận được {parsed.username}@{parsed.host}:{parsed.port}/{parsed.database})."
        )
    return True


kiem_tra_rang_buoc_staging()

# Khởi tạo Engine SQLAlchemy
dong_co_csdl = create_engine(
    cai_dat.URL_CSDL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    echo=False
)

# Khởi tạo Session factory
PhienLamViecCSDL = sessionmaker(autocommit=False, autoflush=False, bind=dong_co_csdl)

# Lớp cơ sở ORM
CoSoOrm = declarative_base()


def lay_phien_csdl() -> Generator[Session, None, None]:
    """Dependency cung cấp phiên làm việc CSDL cho FastAPI route."""
    phien = PhienLamViecCSDL()
    try:
        yield phien
    finally:
        phien.close()


def kiem_tra_ket_noi_csdl() -> bool:
    """Hàm kiểm tra nhanh tình trạng kết nối tới cơ sở dữ liệu."""
    try:
        with dong_co_csdl.connect() as ket_noi:
            ket_noi.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
