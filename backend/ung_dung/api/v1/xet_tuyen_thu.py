"""API xét tuyển thử. Chỉ đăng ký khi BAT_XET_TUYEN_THU bật."""

import asyncio
from contextlib import asynccontextmanager, suppress
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    Form,
    HTTPException,
    Path,
    Query,
    Response,
    UploadFile,
)
from sqlalchemy.orm import Session

from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.tien_ich.bao_mat import kiem_tra_quyen_quan_tri
from ung_dung.xet_tuyen_thu import (
    kho_luu_tru as store,
    nghiep_vu as nv,
    ocr_bang_diem as ocr,
)

DB = Annotated[Session, Depends(lay_phien_csdl)]
Staff = Annotated[dict, Depends(kiem_tra_quyen_quan_tri)]
Key = Annotated[int, Path(gt=0, le=9223372036854775807)]
PUBLIC = "/tuyen-sinh/xet-tuyen-thu"
STAFF = "/can-bo/ho-so-tuyen-sinh"


def no_cache(response: Response):
    response.headers["Cache-Control"] = "private, no-store"


@asynccontextmanager
async def cleanup_lifespan(app):
    async def cleanup():
        while True:
            with suppress(OSError, HTTPException):
                await asyncio.to_thread(ocr.cleanup_expired)
            await asyncio.sleep(300)

    task = asyncio.create_task(cleanup())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task


router = APIRouter(
    prefix="/api/v1",
    tags=["Xét tuyển thử"],
    dependencies=[Depends(no_cache)],
    lifespan=cleanup_lifespan,
)


@router.get(PUBLIC + "/cau-hinh")
def config(db: DB):
    return nv.cau_hinh(nv.danh_muc(db))


@router.post(PUBLIC + "/ocr-bang-diem")
def scan(
    tep: UploadFile,
    phuong_thuc: Annotated[nv.PhuongThuc, Form()],
    to_hop_mon: Annotated[str | None, Form()] = None,
):
    if to_hop_mon and (
        to_hop_mon not in nv.TO_HOP or phuong_thuc not in ("THPT", "HOC_BA", "SPT")
    ):
        raise HTTPException(422, "Tổ hợp không phù hợp.")
    try:
        return ocr.upload(
            tep.file.read(ocr.LIMIT + 1), tep.filename, phuong_thuc, to_hop_mon
        )
    except OSError:
        raise HTTPException(503, "Chưa thể lưu ảnh tạm. Vui lòng thử lại.") from None


@router.post(PUBLIC + "/cham-thu")
def score(body: nv.ChamThu, db: DB):
    return nv.cham(body, nv.danh_muc(db))


@router.post("/tuyen-sinh/ho-so", status_code=201)
def submit(body: nv.HoSo, db: DB):
    return store.create(db, body, nv.cham(body, nv.danh_muc(db)))


@router.get("/tuyen-sinh/ho-so/tra-cuu")
def lookup(
    db: DB,
    ma_ho_so: str = Query(..., min_length=6, max_length=40),
    so_dien_thoai: str | None = Query(None, max_length=30),
):
    return store.lookup(db, ma_ho_so, so_dien_thoai)


@router.get(STAFF)
def listing(
    db: DB,
    user: Staff,
    trang: int = Query(1, ge=1, le=1000000),
    kich_thuoc: int = Query(20, ge=1, le=100),
    trang_thai: nv.TrangThai | None = None,
    phuong_thuc: nv.PhuongThuc | None = None,
    tu_khoa: str | None = Query(None, max_length=150),
):
    return store.listing(db, trang, kich_thuoc, trang_thai, phuong_thuc, tu_khoa)


@router.get(STAFF + "/{ho_so_id}")
def detail(ho_so_id: Key, db: DB, user: Staff):
    return store.detail(db, ho_so_id)


@router.patch(STAFF + "/{ho_so_id}")
def update(ho_so_id: Key, body: nv.CapNhat, db: DB, user: Staff):
    return store.update(db, ho_so_id, body, user["ten_dang_nhap"])


@router.get(STAFF + "/{ho_so_id}/minh-chung")
def evidence(ho_so_id: Key, db: DB, user: Staff):
    row = store.get(db, ho_so_id)
    mime = row["loai_tep_minh_chung"]
    return Response(
        ocr.read_image(row["ten_tep_minh_chung"], mime),
        media_type=mime,
        headers={
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff",
            "Content-Disposition": "inline",
        },
    )
