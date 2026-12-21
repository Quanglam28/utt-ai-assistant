"""
Tệp khởi động chính của ứng dụng Backend FastAPI - UTT AI Assistant.
Tích hợp CORS, Exception Handlers, API v1 và Lifespan.
"""

import os
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_DATASETS_OFFLINE"] = "1"

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DBAPIError

from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.co_so_du_lieu.ket_noi import (
    dong_co_csdl,
    CoSoOrm,
    PhienLamViecCSDL,
    kiem_tra_rang_buoc_staging,
    STAGING_SYSTEM_IDENTIFIER,
)
from ung_dung.quan_ly_phien_ban.dong_bo_chi_muc import lay_quan_ly_dong_bo
from ung_dung.api.v1.dieu_tuyen import dieu_tuyen_v1
from ung_dung.api.v1.live_chat import live_chat_router
from ung_dung.live_chat.trung_tam_ws import trung_tam_ws
from sqlalchemy import text
from sqlalchemy.engine import make_url

cai_dat = lay_cau_hinh()


@asynccontextmanager
async def vong_doi_ung_dung(app: FastAPI):
    """Quản lý vòng đời khởi động và dừng ứng dụng."""
    la_staging = kiem_tra_rang_buoc_staging()
    if la_staging:
        with PhienLamViecCSDL() as db_guard:
            row = db_guard.execute(
                text(
                    "SELECT current_database(), current_user, inet_server_addr()::text, "
                    "inet_server_port(), (SELECT system_identifier FROM pg_control_system())::text"
                )
            ).fetchone()
            if (
                not row
                or row[0] != "utt_ai_assistant_staging"
                or row[1] != "utt_app_runtime"
                or row[3] != 5435
                or row[4] != STAGING_SYSTEM_IDENTIFIER
            ):
                raise RuntimeError(
                    f"ABORT_STAGING_GUARD: Kết nối PostgreSQL thực tế không khớp Staging 5435/utt_app_runtime: {row}"
                )
    # Khởi tạo bảng CSDL nếu chưa có
    try:
        CoSoOrm.metadata.create_all(bind=dong_co_csdl)
        print(">> [KHỞI ĐỘNG] Đã kiểm tra và đồng bộ cấu trúc bảng CSDL PostgreSQL.")
        # Tự động nạp chỉ mục từ CSDL
        with PhienLamViecCSDL() as db:
            so_luong = lay_quan_ly_dong_bo().dong_bo_toan_bo(db)
            print(f">> [KHỞI ĐỘNG] Đã đồng bộ {so_luong} đoạn văn bản vào BM25 & FAISS.")
    except Exception as e:
        print(f">> [CẢNH BÁO] Không thể kết nối CSDL hoặc đồng bộ chỉ mục khi khởi động: {e}")
    await trung_tam_ws.khoi_dong_pg_listener(cai_dat.URL_CSDL)
    yield
    await trung_tam_ws.dung_pg_listener()
    print(">> [TẮT DỊCH VỤ] Đang dừng Backend FastAPI UTT AI Assistant...")


ung_dung = FastAPI(
    title=cai_dat.TEN_HE_THONG,
    version=cai_dat.PHIEN_BAN,
    description="Hệ thống Trợ lý AI hỏi đáp quy định và dịch vụ sinh viên - Trường Đại học Công nghệ GTVT (UTT)",
    lifespan=vong_doi_ung_dung
)

# Cấu hình CORS an toàn
ung_dung.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _la_loi_quyen_ghi_csdl_42501(exc: Exception) -> bool:
    """Nhận diện tất định lỗi từ chối đặc quyền PostgreSQL (SQLSTATE 42501 / InsufficientPrivilege)."""
    cur = exc
    da_duyet = set()
    while cur is not None and id(cur) not in da_duyet:
        da_duyet.add(id(cur))
        for attr in ("sqlstate", "pgcode"):
            if getattr(cur, attr, None) == "42501":
                return True
        if cur.__class__.__name__ == "InsufficientPrivilege":
            return True
        cur = getattr(cur, "orig", None) or getattr(cur, "__cause__", None)
    return False


@ung_dung.exception_handler(DBAPIError)
async def xu_ly_loi_dbapi(request: Request, exc: DBAPIError):
    """Chặn lỗi SQLSTATE 42501 không để biến thành HTTP 500 hoặc lộ câu lệnh SQL nội bộ."""
    if _la_loi_quyen_ghi_csdl_42501(exc):
        thong_bao = getattr(
            cai_dat,
            "THONG_BAO_DONG_BANG_KHO_TRI_THUC",
            "Kho tri thức hiện đang ở chế độ đóng băng bảo trì (Read-Only Knowledge Freeze).",
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "ma_loi": "KHO_TRI_THUC_DANG_DONG_BANG",
                "che_do_bao_tri": True,
                "thong_bao": thong_bao,
                "detail": {
                    "ma_loi": "KHO_TRI_THUC_DANG_DONG_BANG",
                    "che_do_bao_tri": True,
                    "thong_bao": thong_bao,
                },
            },
        )
    return await xu_ly_loi_he_thong(request, exc)


@ung_dung.exception_handler(Exception)
async def xu_ly_loi_he_thong(request: Request, exc: Exception):
    """Bắt và chuẩn hóa toàn bộ lỗi hệ thống chưa được định nghĩa."""
    if _la_loi_quyen_ghi_csdl_42501(exc):
        thong_bao = getattr(
            cai_dat,
            "THONG_BAO_DONG_BANG_KHO_TRI_THUC",
            "Kho tri thức hiện đang ở chế độ đóng băng bảo trì (Read-Only Knowledge Freeze).",
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "ma_loi": "KHO_TRI_THUC_DANG_DONG_BANG",
                "che_do_bao_tri": True,
                "thong_bao": thong_bao,
                "detail": {
                    "ma_loi": "KHO_TRI_THUC_DANG_DONG_BANG",
                    "che_do_bao_tri": True,
                    "thong_bao": thong_bao,
                },
            },
        )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "ma_loi": "LOI_MAY_CHU_NOI_BO",
            "thong_bao": "Đã xảy ra lỗi nội bộ trong quá trình xử lý yêu cầu.",
            "chi_tiet": str(exc) if cai_dat.CHE_DO_GO_LOI else None
        }
    )


# Đăng ký các router API
ung_dung.include_router(dieu_tuyen_v1)
ung_dung.include_router(live_chat_router)

if cai_dat.BAT_XET_TUYEN_THU:
    from ung_dung.api.v1 import xet_tuyen_thu
    ung_dung.include_router(xet_tuyen_thu.router)

def _cho_phep_staging_5435(target) -> bool:
    return bool(
        cai_dat.CHO_PHEP_NANG_CAP_STAGING_5435
        and target.host in ("127.0.0.1", "localhost")
        and not target.query
        and target.username == "utt_app_runtime"
        and target.port == 5435
        and target.database == "utt_ai_assistant_staging"
    )


def _cho_phep_production_cloud(url_csdl) -> bool:
    target = make_url(url_csdl) if isinstance(url_csdl, str) else url_csdl
    host = (target.host or "").strip().lower().strip("[]")
    sslmode = target.query.get("sslmode") if target.query else None
    if isinstance(sslmode, (list, tuple)):
        sslmode = sslmode[0] if sslmode else None
    return bool(
        cai_dat.CHO_PHEP_PRODUCTION_CLOUD
        and (cai_dat.MOI_TRUONG or "").strip().lower() == "san_xuat"
        and host
        and host not in ("127.0.0.1", "localhost", "::1")
        and (sslmode or "").strip().lower() == "require"
        and bool(target.database)
        and bool(target.username)
    )


if (cai_dat.BAT_DE_XUAT_QA_LIVE_CHAT or cai_dat.BAT_KIEM_DUYET_QA
        or cai_dat.BAT_XUAT_BAN_QA_LIVE_CHAT):
    from ung_dung.api.v1 import de_xuat_qa
    from ung_dung.luoc_do.khuon_mau import PhanHoiCoNguon
    import re

    target = make_url(cai_dat.URL_CSDL)
    if (
        not _cho_phep_staging_5435(target)
        and not _cho_phep_production_cloud(target)
        and (
            not re.fullmatch(r"utt_d7_(test|dev)(_[a-z0-9_]+)?", target.database or "")
            or target.port in (None, 5432, 5433, 5435, 5438)
        )
    ):
        raise RuntimeError("D7 chỉ chạy trên CSDL dev/test riêng.")

    ung_dung.include_router(de_xuat_qa.router)
    if cai_dat.BAT_XUAT_BAN_QA_LIVE_CHAT and not cai_dat.BAT_QUAN_LY_VONG_DOI_TAI_LIEU:
        # Chỉ thay bản sao của route trên ứng dụng này, giữ nguyên router D6.
        original, = [route for route in ung_dung.routes
                     if getattr(route, "endpoint", None) is de_xuat_qa.xu_ly_cau_hoi_sinh_vien]
        ung_dung.router.routes.remove(original)
        ung_dung.add_api_route(original.path, de_xuat_qa.question, methods=["POST"],
                               tags=original.tags, response_model=PhanHoiCoNguon)


if cai_dat.BAT_QUAN_LY_VONG_DOI_TAI_LIEU:
    import re
    from ung_dung.api.v1 import vong_doi_tai_lieu
    from ung_dung.vong_doi_tai_lieu.dieu_phoi import question, xu_ly_cau_hoi_sinh_vien
    from ung_dung.luoc_do.khuon_mau import PhanHoiD8

    target = make_url(cai_dat.URL_CSDL)
    if (
        not _cho_phep_staging_5435(target)
        and not _cho_phep_production_cloud(target)
        and (
            target.host != "127.0.0.1" or target.query or target.username != "utt_app_runtime"
            or not re.fullmatch(r"utt_d[78]_(test|dev)(_[a-z0-9_]+)?", target.database or "")
            or target.port in (None, 5432, 5433, 5435, 5438, 55464)
        )
    ):
        raise RuntimeError("D8 chỉ chạy trên cụm DEV/test riêng.")
    if cai_dat.BAT_D8_AI:
        from ung_dung.api.v1 import ai_d8
        ung_dung.include_router(ai_d8.router)
        if cai_dat.BAT_D8_AI_CHAT_TAI_LIEU:
            from ung_dung.api.v1 import nguon_cong_khai
            ung_dung.include_router(nguon_cong_khai.router)
    if cai_dat.BAT_OCR_PDF_SCAN:
        from ung_dung.api.v1 import ocr_d8
        ung_dung.include_router(ocr_d8.router)
    ung_dung.include_router(vong_doi_tai_lieu.router)
    original, = [r for r in ung_dung.routes if getattr(r, "endpoint", None) is xu_ly_cau_hoi_sinh_vien]
    ung_dung.router.routes.remove(original)
    ung_dung.add_api_route(original.path, question, methods=["POST"], tags=original.tags,
                           response_model=PhanHoiD8)


@ung_dung.get("/")
def trang_chu():
    """Trang chủ chào mừng API."""
    return {
        "he_thong": cai_dat.TEN_HE_THONG,
        "phien_ban": cai_dat.PHIEN_BAN,
        "tai_lieu_api": "/docs",
        **({"d8": True, "dong_bang": cai_dat.DONG_BANG_KHO_TRI_THUC}
           if cai_dat.BAT_QUAN_LY_VONG_DOI_TAI_LIEU else {}),
        "trang_thai": "Hoạt động bình thường"
    }
