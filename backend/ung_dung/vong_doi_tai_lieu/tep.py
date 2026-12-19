"""Kho tệp D8. Không nhận đường dẫn lưu từ trình duyệt."""

import logging
import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import HTTPException
from ung_dung.chia_doan.bo_chia_doan import ChiaDoanTaiLieu
from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import (
    THU_MUC_DU_LIEU_MAC_DINH,
    _co_la_lien_ket_bieu_tuong,
    giai_ma_va_kiem_tra_duong_dan_tep_goc,
    tinh_sha256_va_kich_thuoc_tep,
)
from ung_dung.xu_ly_tai_lieu.trich_xuat import XuLyTepTaiLieu

ROOT = THU_MUC_DU_LIEU_MAC_DINH


def folder(*parts):
    path = Path(ROOT)
    for part in ("", "d8", *parts):
        path = path / part
        if path.is_symlink() or (path.exists() and _co_la_lien_ket_bieu_tuong(path)):
            raise HTTPException(422, "Không chấp nhận đường dẫn liên kết.")
        path.mkdir(exist_ok=True)
    return path


def location(sha, public=False):
    return (
        "du_lieu/d8/da_phat_hanh/" + sha + "/document.pdf"
        if public
        else "du_lieu/d8/cach_ly/" + sha + ".pdf"
    )


def verify(doc, public=True):
    name = location(doc["sha256"], public)
    path, _ = giai_ma_va_kiem_tra_duong_dan_tep_goc(name, ROOT)
    if (
        name != doc["duong_dan_luu"]
        or not path
        or tinh_sha256_va_kich_thuoc_tep(path) != (doc["sha256"], doc["kich_thuoc_bytes"])
    ):
        raise HTTPException(409, "PDF thiếu hoặc không khớp SHA-256 và kích thước.")
    return path


@contextmanager
def extract(upload, *, allow_scan=False):
    name = upload.filename or ""
    if (
        not name.lower().endswith(".pdf")
        or len(name) > 255
        or any(x in name for x in ("..", "/", "\\", ":", "\x00"))
    ):
        raise HTTPException(422, "Tên PDF không hợp lệ.")
    with NamedTemporaryFile(dir=folder("cach_ly"), delete=False) as out:
        path = Path(out.name)
    try:
        with path.open("wb") as out:
            while block := upload.file.read(65536):
                if out.tell() == 0 and not block.startswith(b"%PDF-"):
                    raise HTTPException(422, "Thiếu chữ ký PDF.")
                if out.tell() + len(block) > 32 * 1024 * 1024:
                    raise HTTPException(413, "PDF vượt giới hạn 32 MiB.")
                out.write(block)
        sha, size = tinh_sha256_va_kich_thuoc_tep(path)
        try:
            pages = XuLyTepTaiLieu.trich_xuat_pdf(str(path))
            chunks = ChiaDoanTaiLieu.chia_doan_theo_dieu_khoan(pages)
        except Exception as exc:
            raise HTTPException(422, "PDF hỏng hoặc không thể đọc.") from exc
        if not chunks and not (allow_scan and any(p["canh_bao_scan"] for p in pages)):
            raise HTTPException(422, "Không trích được văn bản. Hãy OCR hoặc kiểm tra PDF.")
        if any("\x00" in p["van_ban"] for p in pages):
            raise HTTPException(422, "Không trích được văn bản. Hãy OCR hoặc kiểm tra PDF.")
        yield path, sha, size, pages, chunks
    finally:
        path.unlink(missing_ok=True)


def quarantine(path, sha, size):
    target = folder("cach_ly") / (sha + ".pdf")
    try:
        os.link(path, target)
    except FileExistsError:
        # Có thể còn tệp cùng hash sau một giao dịch chưa commit.
        pass
    verify(dict(sha256=sha, kich_thuoc_bytes=size, duong_dan_luu=location(sha)), False)


def discard(path):
    try:
        path.unlink(missing_ok=True)
    except OSError:
        logging.getLogger(__name__).warning("Không dọn được tệp D8, cần kiểm tra ổ lưu trữ.")


@contextmanager
def promote(doc):
    src = verify(doc, False)
    sha = doc["sha256"]
    dst = folder("da_phat_hanh", sha) / "document.pdf"
    # Tạo bản độc lập bằng liên kết nguyên tử từ tệp tạm, không ghi đè.
    created = False
    if not dst.exists():
        with NamedTemporaryFile(dir=dst.parent, delete=False) as temp:
            tmp = Path(temp.name)
        try:
            with tmp.open("wb") as out, src.open("rb") as inp:
                while block := inp.read(65536):
                    out.write(block)
                out.flush()
                os.fsync(out.fileno())
            os.link(tmp, dst)
            created = True
        finally:
            tmp.unlink(missing_ok=True)
    try:
        verify(dict(doc, duong_dan_luu=location(sha, True)))
        yield
    except Exception:
        if created:
            discard(dst)
        raise
    else:
        discard(src)
