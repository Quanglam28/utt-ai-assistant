"""Chỉ cung cấp bản công khai đang có hiệu lực, không nhận đường dẫn tệp từ client."""

from hashlib import sha256
from html import escape
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse, Response
from sqlalchemy.orm import Session
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.vong_doi_tai_lieu import ai_nghiep_vu, kho, nguon_chat

HEADERS = {
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}


def check_enabled():
    if not ai_nghiep_vu.chat_enabled():
        raise HTTPException(404)


router = APIRouter(prefix=nguon_chat.ROOT, dependencies=[Depends(check_enabled)])


def page(title, source, pages):
    body = "".join(
        f'<section id="page-{number}"><h2>Trang {number}</h2><p>{escape(content)}</p></section>'
        for number, content in pages
        if content and content.strip()
    )
    if not body:
        raise HTTPException(404)
    return HTMLResponse(
        f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)}</title>
    <style>body{{margin:0;background:#f5f7fb;color:#183354;font:17px/1.7 system-ui;overflow-wrap:anywhere}}
    main{{max-width:48rem;margin:auto;padding:clamp(16px,5vw,54px);background:white;min-height:100vh}}
    h1{{line-height:1.3;font-size:1.6rem}}h2,small{{font-weight:650;color:#96501c;font-size:.88rem}}
    section{{border-top:1px solid #dee6ed;margin-top:2rem;padding-top:1rem}}p{{white-space:pre-wrap}}
    section:target h2{{text-decoration:underline}}</style></head>
    <body><main><small>UTT · KHO TÀI LIỆU</small><h1>{escape(title)}</h1>
    <div>{escape(source)}</div>{body}</main></body></html>""",
        headers={
            **HEADERS,
            "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'",
        },
    )


@router.get("/tai-lieu/{tai_lieu_id}/phien-ban/{phien_ban_id}")
def read_d8(
    tai_lieu_id: UUID, phien_ban_id: UUID, db: Session = Depends(lay_phien_csdl)
):
    kho.lock(db, shared=True)
    doc = nguon_chat.active_d8(db, phien_ban_id)
    if not doc or doc["tai_lieu_id"] != tai_lieu_id:
        raise HTTPException(404)
    try:
        path = nguon_chat.pdf_path(doc)
        if path:
            data = path.read_bytes()
            if sha256(data).hexdigest() != doc["sha256"]:
                raise HTTPException(404)
            return Response(
                data,
                media_type="application/pdf",
                headers={
                    **HEADERS,
                    "Content-Disposition": 'inline; filename="utt.pdf"',
                },
            )
    except (OSError, HTTPException):
        raise HTTPException(404) from None
    pages = nguon_chat.rows(
        db,
        "SELECT so_trang,van_ban_tho FROM d8.trang WHERE phien_ban_id=:v ORDER BY so_trang",
        v=phien_ban_id,
    )
    return page(
        doc["tieu_de"],
        f"{doc['so_hieu']} · Phiên bản {doc['nhan_phien_ban']}",
        (r.values() for r in pages),
    )


@router.get("/can-cu/{loai}/{ma_id}")
def read_legacy(loai: str, ma_id: UUID, db: Session = Depends(lay_phien_csdl)):
    kho.lock(db, shared=True)
    if loai == "d6":
        doc = nguon_chat.document(db, ma_id)
        if not doc or not doc["ok"]:
            raise HTTPException(404)
        try:
            pdf_info = nguon_chat.d6_pdf_path(db, ma_id)
            if pdf_info:
                path, expected_sha = pdf_info
                data = path.read_bytes()
                if sha256(data).hexdigest() == expected_sha:
                    return Response(
                        data,
                        media_type="application/pdf",
                        headers={
                            **HEADERS,
                            "Content-Disposition": 'inline; filename="utt.pdf"',
                        },
                    )
        except OSError:
            pass
        pages = nguon_chat.rows(
            db,
            """WITH pages AS (
          SELECT so_trang, nullif(trim(van_ban_tho),'') AS body FROM public.trang_tai_lieu WHERE phien_ban_id=:v
        ), chunks AS (
          SELECT coalesce(so_trang,1) AS so_trang,string_agg(noi_dung,E'\\n\\n' ORDER BY thu_tu_doan) AS body
          FROM public.doan_tai_lieu WHERE phien_ban_id=:v GROUP BY 1
        ) SELECT so_trang, coalesce(pages.body,chunks.body) FROM pages FULL JOIN chunks USING(so_trang) ORDER BY so_trang""",
            v=ma_id,
        )
        return page(
            doc["tieu_de"],
            f"{doc['so_hieu']} · Phiên bản {doc['nhan_phien_ban']}",
            (r.values() for r in pages),
        )
    item = nguon_chat.public_qa(db, loai, ma_id)
    if not item:
        raise HTTPException(404)
    return page(
        item["title"],
        "Hỏi đáp đã xác minh" if loai == "qa" else "Hỏi đáp đã được cán bộ duyệt",
        [(1, item["body"])],
    )
