"""Tác vụ nền OCR và hiệu đính. Không giữ khóa DB khi render/nhận dạng."""

import json
from time import monotonic

from sqlalchemy import text
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.chia_doan.bo_chia_doan import ChiaDoanTaiLieu
from ung_dung.co_so_du_lieu.ket_noi import PhienLamViecCSDL

from . import ocr, tep
from .kho import lock, require, rows, version

cfg = lay_cau_hinh()
TIMEOUT = "Quá thời gian OCR."
ERROR = "Không đọc được trang. Kiểm tra PDF, Tesseract và gói vie."


def draft(db, key, actor):
    lock(db)
    doc = version(db, key)
    require(doc["trang_thai"] in ("BAN_NHAP", "YEU_CAU_CHINH_SUA"), "Chỉ sửa bản nháp.")
    require(doc["nguoi_tao_id"] == actor, "Không phải người tạo bản nháp.", 403)
    return doc


def current_job(db, key):
    return rows(
        db,
        """SELECT *, trang_thai='DANG_OCR' AND han_chot<=clock_timestamp() AS qua_han
        FROM d8.tac_vu_ocr WHERE phien_ban_id=:v ORDER BY stt DESC LIMIT 1""",
        v=key,
    ).first()


def finish_failed(db, key, task, error):
    rows(
        db,
        """UPDATE d8.trang SET trang_thai_ocr='LOI_OCR',loi_ocr=:err
        WHERE phien_ban_id=:v AND trang_thai_ocr='DANG_OCR'""",
        v=key,
        err=error,
    )
    rows(
        db,
        """UPDATE d8.tac_vu_ocr SET trang_thai='LOI_OCR',ket_thuc=clock_timestamp(),
        so_trang_loi=tong_so_trang-so_trang_xong,loi=:err WHERE id=:id""",
        id=task,
        err=error,
    )


def ensure_idle(db, key):
    job = current_job(db, key)
    if job and job["trang_thai"] == "DANG_OCR":
        require(job["qua_han"], "Phiên bản đang chạy OCR.")
        # Thu hồi tác vụ bị ngắt (ví dụ khi tiến trình ứng dụng khởi động lại).
        finish_failed(db, key, job["id"], TIMEOUT)


def local_only(doc):
    require(
        not ocr.engine.la_dich_vu_ngoai or doc["pham_vi_truy_cap"] == "CONG_KHAI",
        "Không gửi tài liệu nội bộ ra ngoài.",
        403,
    )


def enqueue(db, doc, actor):
    key = doc["id"]
    local_only(doc)
    ensure_idle(db, key)
    tep.verify(doc, False)
    pages = [
        r["so_trang"]
        for r in rows(
            db,
            """
        SELECT so_trang FROM d8.trang WHERE phien_ban_id=:v AND canh_bao_scan
        AND trang_thai_ocr IN ('CHO_OCR','LOI_OCR') ORDER BY trang_thai_ocr,so_trang
        LIMIT :n""",
            v=key,
            n=cfg.OCR_MAX_TRANG,
        )
    ]
    require(pages, "Không có trang chờ OCR.")
    job = rows(
        db,
        """INSERT INTO d8.tac_vu_ocr(phien_ban_id,nguoi_chay_id,tong_so_trang,han_chot)
        VALUES(:v,:u,:n,clock_timestamp()+:seconds * interval '1 second') RETURNING id""",
        v=key,
        u=actor,
        n=len(pages),
        seconds=cfg.OCR_TIMEOUT_TAC_VU,
    ).one()
    rows(
        db,
        """UPDATE d8.trang SET trang_thai_ocr='DANG_OCR',loi_ocr=NULL
        WHERE phien_ban_id=:v AND so_trang=ANY(:pages)""",
        v=key,
        pages=pages,
    )
    return job["id"], pages


def active(db, key, task):
    lock(db)
    job = current_job(db, key)
    if not job or job["id"] != task or job["trang_thai"] != "DANG_OCR":
        return False
    if job["qua_han"] or cfg.DONG_BANG_KHO_TRI_THUC:
        finish_failed(db, key, task, TIMEOUT if job["qua_han"] else "Kho đang đóng băng.")
        db.commit()
        return False
    return True


def recognize(doc, path, page, seconds):
    local_only(doc)
    end = monotonic() + min(cfg.OCR_TIMEOUT_TRANG, seconds)
    image = ocr.render(path, page, end - monotonic())
    remaining = end - monotonic()
    if remaining <= 0:
        raise TimeoutError
    result = ocr.engine.read(image, remaining)
    if monotonic() > end:
        raise TimeoutError
    if not result.text.strip() or len(result.text) > 100_000 or "\x00" in result.text:
        raise ValueError("Invalid text")
    alerts, mismatch = ocr.warnings(result.text, page, doc["so_hieu"], result.lines)
    return dict(
        raw=result.text, score=result.confidence, alerts=json.dumps(alerts), mismatch=mismatch
    )


def work(key, task, pages):
    try:
        with PhienLamViecCSDL() as db:
            if not active(db, key, task):
                return
            doc = version(db, key)
            remaining = rows(
                db,
                """SELECT extract(epoch FROM han_chot-clock_timestamp()) AS seconds
                FROM d8.tac_vu_ocr WHERE id=:id""",
                id=task,
            ).one()["seconds"]
            end = monotonic() + float(remaining)
            db.commit()
        path = tep.verify(doc, False)
        for page in pages:
            if cfg.DONG_BANG_KHO_TRI_THUC or monotonic() >= end:
                raise TimeoutError
            error = None
            try:
                data = recognize(doc, path, page, end - monotonic())
            except TimeoutError:
                error = TIMEOUT
            except Exception:
                error = ERROR
            with PhienLamViecCSDL() as db:
                if not active(db, key, task):
                    return
                if error:
                    rows(
                        db,
                        """UPDATE d8.trang SET trang_thai_ocr='LOI_OCR',loi_ocr=:err
                        WHERE phien_ban_id=:v AND so_trang=:p""",
                        v=key,
                        p=page,
                        err=error,
                    )
                else:
                    rows(
                        db,
                        """UPDATE d8.trang SET nguon_trich_xuat='OCR',trang_thai_ocr='CAN_SOAT',
                        van_ban_ocr_tho=:raw,diem_tin_cay_ocr=:score,canh_bao_thuc_the=CAST(:alerts AS jsonb),
                        lech_so_hieu=:mismatch WHERE phien_ban_id=:v AND so_trang=:p""",
                        v=key,
                        p=page,
                        **data,
                    )
                rows(
                    db,
                    """UPDATE d8.tac_vu_ocr SET so_trang_xong=so_trang_xong+:ok,
                    so_trang_loi=so_trang_loi+:bad,loi=coalesce(:err,loi),
                    ket_thuc=CASE WHEN :last THEN clock_timestamp() END,
                    trang_thai=CASE WHEN NOT :last THEN 'DANG_OCR'
                      WHEN so_trang_loi+:bad>0 THEN 'LOI_OCR' ELSE 'HOAN_TAT' END
                    WHERE id=:id""",
                    id=task,
                    ok=int(not error),
                    bad=int(bool(error)),
                    err=error,
                    last=page == pages[-1],
                )
                db.commit()
    except Exception as exc:
        with PhienLamViecCSDL() as db:
            if active(db, key, task):
                finish_failed(db, key, task, TIMEOUT if isinstance(exc, TimeoutError) else ERROR)
                db.commit()


def progress(db, key):
    doc = version(db, key)
    pages = rows(
        db,
        """SELECT so_trang,canh_bao_scan,nguon_trich_xuat,trang_thai_ocr,diem_tin_cay_ocr,
        van_ban_ocr_tho,van_ban_hieu_dinh,canh_bao_thuc_the,lech_so_hieu,loi_ocr,
        nguoi_soat_ocr_id,thoi_gian_soat_ocr FROM d8.trang
        WHERE phien_ban_id=:v ORDER BY so_trang""",
        v=key,
    ).all()
    return dict(
        phien_ban=doc["phien_ban"],
        tac_vu=current_job(db, key),
        trang=pages,
        lech_so_hieu=any(p["lech_so_hieu"] for p in pages),
    )


def pending(db, key):
    return [
        r["so_trang"]
        for r in rows(
            db,
            """SELECT so_trang FROM d8.trang
        WHERE phien_ban_id=:v AND canh_bao_scan AND trang_thai_ocr<>'DA_SOAT'
        ORDER BY so_trang""",
            v=key,
        )
    ]


def correct(db, doc, page, body, actor):
    key = doc["id"]
    ensure_idle(db, key)
    require(body.phien_ban in (None, doc["phien_ban"]), "Bản nháp đã thay đổi.")
    require(body.van_ban_hieu_dinh is not None or body.da_soat is not None, "Thiếu nội dung.", 422)
    tep.verify(doc, False)
    old = rows(
        db, "SELECT * FROM d8.trang WHERE phien_ban_id=:v AND so_trang=:p", v=key, p=page
    ).first()
    require(old, "Không có trang này.", 404)
    require(old["trang_thai_ocr"] in ("CAN_SOAT", "DA_SOAT"), "Trang chưa có kết quả OCR.")
    value = body.van_ban_hieu_dinh or old["van_ban_hieu_dinh"] or old["van_ban_ocr_tho"]
    require(value.strip() and "\x00" not in value, "Văn bản hiệu đính không hợp lệ.", 422)
    low = [(a["dong"], a["diem"]) for a in old["canh_bao_thuc_the"] if a["nhan"] == "TIN_CAY_THAP"]
    alerts, mismatch = ocr.warnings(value, page, doc["so_hieu"], low)
    rows(
        db,
        """UPDATE d8.trang SET van_ban_hieu_dinh=:value,trang_thai_ocr=:state,
        canh_bao_thuc_the=CAST(:alerts AS jsonb),lech_so_hieu=:mismatch,nguoi_soat_ocr_id=:actor,
        thoi_gian_soat_ocr=CASE WHEN :checked THEN clock_timestamp() END
        WHERE phien_ban_id=:v AND so_trang=:p""",
        value=value,
        v=key,
        p=page,
        state="DA_SOAT" if body.da_soat else "CAN_SOAT",
        actor=actor if body.da_soat else None,
        checked=bool(body.da_soat),
        alerts=json.dumps(alerts),
        mismatch=mismatch,
    )
    pages = rows(
        db,
        """SELECT so_trang,coalesce(van_ban_hieu_dinh,van_ban_tho) AS van_ban
        FROM d8.trang WHERE phien_ban_id=:v ORDER BY so_trang""",
        v=key,
    ).all()
    chunks = ChiaDoanTaiLieu.chia_doan_theo_dieu_khoan(pages)
    require(chunks, "Không có nội dung để chia đoạn.", 422)
    rows(db, "SELECT d8.chia_lai_ocr(:v,:n,:done)", v=key, n=len(chunks), done=not pending(db, key))
    db.execute(
        text("""INSERT INTO d8.doan(phien_ban_id,so_trang,thu_tu,noi_dung,dieu_khoan)
        VALUES(:v,:so_trang,:thu_tu_doan,:noi_dung,:duong_dan_tieu_de)"""),
        [dict(c, v=key) for c in chunks],
    )
    rows(db, "UPDATE d8.phien_ban SET phien_ban=phien_ban+1 WHERE id=:v", v=key)
