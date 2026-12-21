"""Các route này chỉ được nạp khi bật cả D8 và OCR."""

from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Response
from ung_dung.luoc_do.khuon_mau import HieuDinhTrangOcr
from ung_dung.vong_doi_tai_lieu import ocr, tep, xu_ly_ocr as service
from ung_dung.vong_doi_tai_lieu.kho import require, version

from .vong_doi_tai_lieu import DB, Staff, actor, audit, cfg, freeze

router = APIRouter(prefix="/api/v1/d8/tai-lieu", tags=["OCR"], dependencies=[Depends(freeze)])


@router.get("/ocr/trang-thai")
def status(user: Staff):
    return ocr.capabilities()


@router.post("/{key}/ocr/chay", status_code=202)
def start(key: UUID, db: DB, user: Staff, background: BackgroundTasks):
    doc = service.draft(db, key, actor(user))
    task, pages = service.enqueue(db, doc, actor(user))
    audit(db, key, user, "CHAY_OCR", str(task))
    db.commit()
    background.add_task(service.work, key, task, pages)
    return dict(tac_vu_id=task, so_trang=pages)


@router.get("/{key}/ocr/tien-do")
def progress(key: UUID, db: DB, user: Staff):
    return service.progress(db, key)


@router.get("/{key}/ocr/trang/{so_trang}/anh")
def image(key: UUID, so_trang: int, db: DB, user: Staff):
    doc = version(db, key)
    require(1 <= so_trang <= doc["tong_so_trang"], "Không có trang này.", 404)
    path = tep.verify(doc, bool(doc["dot_id"]))
    try:
        png = ocr.render(path, so_trang, cfg.OCR_TIMEOUT_TRANG, preprocess=False)
    except TimeoutError as exc:
        raise HTTPException(504, "Quá thời gian dựng ảnh.") from exc
    except Exception as exc:
        raise HTTPException(422, "Không thể dựng ảnh trong giới hạn cho phép.") from exc
    return Response(
        content=png, media_type="image/png", headers={"Cache-Control": "private, no-store"}
    )


@router.patch("/{key}/ocr/trang/{so_trang}")
def correct(key: UUID, so_trang: int, body: HieuDinhTrangOcr, db: DB, user: Staff):
    doc = service.draft(db, key, actor(user))
    service.correct(db, doc, so_trang, body, actor(user))
    audit(
        db,
        key,
        user,
        "SOAT_OCR" if body.da_soat else "HIEU_DINH_OCR",
        f"Trang {so_trang} · {datetime.now(timezone.utc).isoformat()}",
    )
    result = service.progress(db, key)
    db.commit()
    return result
