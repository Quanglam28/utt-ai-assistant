"""Chỉ xử lý ảnh trong máy. Tesseract nhận dữ liệu qua stdin, không nhận tên tệp của khách."""

import io
import json
import os
import re
import stat
import subprocess
import tempfile
import time
import unicodedata
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException
from PIL import Image, ImageOps, UnidentifiedImageError
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh

from .nghiep_vu import THANG

LIMIT = 5 * 1024 * 1024
TTL = 3600
REPO = Path(__file__).resolve().parents[3]
MIME = {"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp"}
FORMATS = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}
SUBJECTS = {
    "TOAN": r"toan(?: hoc)?",
    "LY": r"(?:vat )?ly",
    "HOA": r"hoa(?: hoc)?",
    "VAN": r"(?:ngu )?van",
    "ANH": r"(?:tieng )?anh(?: van)?",
    "SINH": r"sinh(?: hoc)?",
    "SU": r"(?:lich )?su",
    "DIA": r"dia(?: ly)?",
    "TIN": r"tin(?: hoc)?",
    "CNCN": r"cong nghe cong nghiep",
    "GDKTPL": r"(?:gdkt\s*&?\s*pl|(?:gd|giao duc) kinh te (?:va |& )?phap luat)",
    "HSA": "hsa",
    "TSA": "tsa",
}
PAIR = re.compile(
    r"\b(?:"
    + "|".join(f"(?P<{key}>{pattern})" for key, pattern in SUBJECTS.items())
    + r")\b(?:\s*(?:tong diem|diem|tong))?[\s:|=]+(?P<value>\d{1,3}(?:[.,]\d{1,2})?)(?![\d.,/\w])"
)


def extract(raw):
    result = {}
    uncertain = set()
    for line in raw.splitlines():
        value = unicodedata.normalize("NFD", line.casefold().replace("đ", "d"))
        value = " ".join(
            "".join(c for c in value if not unicodedata.combining(c)).split()
        )
        for m in PAIR.finditer(value):
            subject = next(k for k in SUBJECTS if m[k])
            score = float(m["value"].replace(",", "."))
            if score > THANG.get(subject, 10):
                continue
            if subject in result and result[subject] != score:
                uncertain.add(subject)
            result[subject] = score
    return {k: v for k, v in result.items() if k not in uncertain}


def decode(data, filename):
    if len(data) > LIMIT:
        raise HTTPException(413, "Ảnh vượt quá 5 MB.")
    suffix = Path(filename or "").suffix.lower().lstrip(".")
    try:
        with Image.open(io.BytesIO(data), formats=list(FORMATS)) as image:
            ext = FORMATS[image.format]
            if ("jpg" if suffix == "jpeg" else suffix) != ext or getattr(
                image, "is_animated", False
            ):
                raise ValueError
            if image.width * image.height > lay_cau_hinh().OCR_MAX_PIXELS:
                raise HTTPException(413, "Độ phân giải ảnh quá lớn.")
            image.verify()
        with Image.open(io.BytesIO(data)) as image:
            photo = ImageOps.exif_transpose(image).convert("RGB")
            photo.info.clear()
            saved = io.BytesIO()
            photo.save(saved, format=image.format, quality=92)
            if saved.tell() > LIMIT:
                raise HTTPException(413, "Ảnh sau khi chuẩn hóa vượt quá 5 MB.")
            gray = ImageOps.autocontrast(ImageOps.grayscale(photo))
            if (
                gray.width < 1100
                and gray.width * gray.height * 4 <= lay_cau_hinh().OCR_MAX_PIXELS
            ):
                gray = gray.resize(
                    (gray.width * 2, gray.height * 2), Image.Resampling.LANCZOS
                )
            png = io.BytesIO()
            gray.save(png, format="PNG")
            return ext, saved.getvalue(), png.getvalue()
    except (
        UnidentifiedImageError,
        Image.DecompressionBombError,
        ValueError,
        OSError,
        SyntaxError,
        OverflowError,
        RuntimeError,
    ):
        raise HTTPException(
            400, "Cần ảnh PNG, JPEG hoặc WEBP hợp lệ và đúng đuôi tệp."
        ) from None


def recognize(png):
    from ung_dung.vong_doi_tai_lieu import ocr

    try:
        exe = ocr.binary()
        if exe:
            raw = ocr.run(
                [exe, "stdin", "stdout", "-l", "vie", "--psm", "6"],
                lay_cau_hinh().OCR_TIMEOUT_TRANG,
                png,
            )
            return raw.decode("utf-8", "replace")
    except (OSError, TimeoutError, subprocess.SubprocessError):
        pass
    return ""


def unsafe(path):
    try:
        s = path.lstat()
    except FileNotFoundError:
        return False
    return (
        stat.S_ISLNK(s.st_mode)
        or bool(getattr(s, "st_reparse_tag", 0))
        or (stat.S_ISREG(s.st_mode) and s.st_nlink != 1)
    )


def root():
    folder = lay_cau_hinh().THU_MUC_MINH_CHUNG_TUYEN_SINH
    if not folder:
        folder = (
            Path(os.environ.get("LOCALAPPDATA") or tempfile.gettempdir())
            / "UTT-D8-55465"
            / "ho_so_tuyen_sinh"
        )
    path = Path(folder)
    if (
        not path.is_absolute()
        or str(path).startswith(("\\\\", "//"))
        or any(unsafe(p) for p in (*reversed(path.parents), path))
        or path.resolve().is_relative_to(REPO)
    ):
        raise HTTPException(
            503, "Thư mục minh chứng phải nằm ngoài dự án, trên ổ cục bộ."
        )
    path = path.resolve()
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    return path


def temp_dir(base):
    tmp = base / "tam"
    if unsafe(tmp):
        raise HTTPException(503, "Không thể sử dụng thư mục tạm.")
    tmp.mkdir(exist_ok=True, mode=0o700)
    return tmp


def cleanup_expired():
    tmp = temp_dir(root())
    for file in tmp.iterdir():
        if not re.fullmatch(
            r"[0-9a-f]{32}\.(?:png|jpg|webp|json)", file.name
        ) or unsafe(file):
            continue
        try:
            if file.is_file() and file.stat().st_mtime < time.time() - TTL:
                file.unlink(missing_ok=True)
        except OSError:
            continue


def upload(data, filename, method, combo):
    ext, photo, png = decode(data, filename)
    raw = recognize(png)
    scores = extract(raw)
    token = uuid4().hex
    tmp = temp_dir(root())
    picture = tmp / f"{token}.{ext}"
    meta = tmp / f"{token}.json"
    summary = dict(diem_trich_xuat=scores, phuong_thuc=method, to_hop_mon=combo)
    f = picture.open("xb")
    try:
        with f:
            f.write(photo)
        with meta.open("x", encoding="utf8") as f:
            json.dump(summary, f)
    except OSError:
        picture.unlink(missing_ok=True)
        raise
    warning = "Hãy kiểm tra và chỉnh lại điểm trước khi xác nhận."
    if not scores:
        warning = (
            "Không đọc được điểm từ ảnh. Bạn có thể nhập điểm bằng tay. " + warning
        )
    return dict(
        diem_trich_xuat=scores,
        van_ban_tho_rut_gon=raw.strip()[:500],
        canh_bao=warning,
        ma_tep_tam=token,
        het_han_sau_giay=TTL,
    )


@contextmanager
def claim(token):
    """Đổi tên nguyên tử để mỗi ảnh chỉ được đính kèm một lần. Hoàn tác nếu DB không lưu được."""
    if not token:
        yield None, None, None
        return
    base = root()
    tmp = temp_dir(base)
    expired = HTTPException(
        422, "Ảnh không hợp lệ, đã được dùng hoặc hết hạn. Vui lòng tải lại."
    )
    if not re.fullmatch(r"[a-f0-9]{32}", token):
        raise expired
    meta = tmp / f"{token}.json"
    if unsafe(meta) or not meta.is_file():
        raise expired
    try:
        summary = json.loads(meta.read_text("utf8"))
        picture = next(p for ext in MIME if (p := tmp / f"{token}.{ext}").is_file())
        if unsafe(picture):
            raise expired
        if picture.stat().st_mtime < time.time() - TTL:
            cleanup_expired()
            raise expired
        dst = base / (uuid4().hex + picture.suffix)
        picture.rename(dst)
    except (FileNotFoundError, StopIteration, ValueError):
        raise expired from None
    try:
        yield dst.name, MIME[dst.suffix[1:]], summary
    except Exception:
        dst.rename(picture)
        raise
    else:
        try:
            meta.unlink(missing_ok=True)
        except OSError:
            pass  # Dọn lại sau TTL.


def read_image(name, mime):
    match = re.fullmatch(r"[0-9a-f]{32}\.(jpg|png|webp)", name or "")
    if not match or MIME[match[1]] != mime:
        raise HTTPException(404, "Không tìm thấy ảnh minh chứng.")
    base = root()
    path = base / name
    if unsafe(path) or path.resolve().parent != base or not path.is_file():
        raise HTTPException(404, "Không tìm thấy ảnh minh chứng.")
    with path.open("rb") as f:
        data = f.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise HTTPException(404)
    return data
