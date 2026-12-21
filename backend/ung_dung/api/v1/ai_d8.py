"""API tư vấn D8-AI dành cho cán bộ."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from ung_dung.vong_doi_tai_lieu import ai_adapter, ai_nghiep_vu as service, kho

from .vong_doi_tai_lieu import DB, Staff, actor, audit, freeze

router = APIRouter(
    prefix="/api/v1/d8/tai-lieu", tags=["D8 AI"], dependencies=[Depends(freeze)]
)


@router.get("/ai/trang-thai")
def status(user: Staff):
    return ai_adapter.status()


@router.post("/{key}/ai/phan-tich-qa")
def analyze(
    key: UUID, db: DB, user: Staff, request: Request, offset: int = Query(0, ge=0)
):
    try:
        kho.lock(db, shared=True)
        external = ai_adapter.settings()[0]["la_dich_vu_ngoai"]
        before = service.snapshot(db, key, external, offset)
        fingerprint, targets, items, total = before
        provider = ai_adapter.provider()
        kho.require(provider.la_dich_vu_ngoai == external, "Cấu hình AI đã thay đổi.")
        data = service.prepare(db, key, items) if items else []
        # Nhả khóa trước khi gọi HTTP. Đọc lại cả quyền và nguồn khi ghi.
        db.commit()
        results = service.analyze(provider, data) if items else []
    except ai_adapter.AiError as exc:
        raise HTTPException(exc.status, str(exc)) from None

    if items:
        kho.lock(db)
        freeze(request)
        kho.require(
            service.snapshot(db, key, external, offset) == before,
            "Tác động đã thay đổi. Vui lòng xem lại.",
        )
        service.save(db, key, fingerprint, targets, results, provider, actor(user))
        audit(
            db,
            key,
            user,
            "PHAN_TICH_QA_AI",
            f"{provider.ten_nha_cung_cap} / {provider.model_hien_tai} / {len(items)} QA",
        )
    labels = service.saved(db, kho.version(db, key), fingerprint)
    selected = set(targets)
    batch = [
        r
        for r in labels
        if (r["qa_id"] is None, r["qa_id"] or r["de_xuat_id"]) in selected
    ]
    db.commit()
    return dict(
        preview_hash=fingerprint,
        tac_dong_qa_ai=batch,
        tong_so_qa=total,
        thong_ke={
            label: sum(r["nhan_ai"] == label for r in batch) for label in service.LABELS
        },
    )
