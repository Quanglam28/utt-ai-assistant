"""OCR cục bộ. Adapter chỉ nhận PNG của một trang, không nhận đường dẫn PDF."""

import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from importlib.util import find_spec
from pathlib import Path
from typing import Protocol

from ung_dung.cau_hinh.cai_dat import lay_cau_hinh

from .goi_y import fold

cfg = lay_cau_hinh()


@dataclass(frozen=True)
class Result:
    text: str
    confidence: float
    # (số dòng, độ tin cậy), tính từ 1 trên văn bản xuất ra.
    lines: tuple[tuple[int, float], ...] = ()


class OcrEngine(Protocol):
    la_dich_vu_ngoai: bool

    def read(self, png: bytes, timeout: float) -> Result: ...


def binary():
    exe = shutil.which("tesseract")
    if exe:
        return exe
    for root, suffix in (("LOCALAPPDATA", "Programs"), ("ProgramFiles", "")):
        if root in os.environ:
            path = Path(os.environ[root]) / suffix / "Tesseract-OCR" / "tesseract.exe"
            if path.is_file():
                return str(path)
    return None


def run(args, timeout, data=b""):
    if timeout <= 0:
        raise TimeoutError
    try:
        return subprocess.run(
            args,
            input=data,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=timeout,
            check=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).stdout
    except subprocess.TimeoutExpired as exc:
        raise TimeoutError from exc


def capabilities():
    exe = binary()
    try:
        languages = (
            run([exe, "--list-langs"], 5).decode("utf8", "replace").splitlines() if exe else []
        )
    except (OSError, TimeoutError, subprocess.SubprocessError):
        languages = []
    pdf = find_spec("pymupdf") is not None
    pillow = find_spec("PIL") is not None
    return dict(
        tesseract_san_sang=bool(pdf and pillow and "vie" in languages),
        goi_vie="vie" in languages,
        pymupdf=pdf,
        pillow=pillow,
        dpi=cfg.OCR_DPI,
        max_pixels=cfg.OCR_MAX_PIXELS,
        max_trang=cfg.OCR_MAX_TRANG,
        timeout_trang=cfg.OCR_TIMEOUT_TRANG,
        timeout_tac_vu=cfg.OCR_TIMEOUT_TAC_VU,
        nguong_tin_cay=cfg.OCR_NGUONG_TIN_CAY,
    )


def render(path, page, timeout, preprocess=True):
    # Tiến trình riêng cho PyMuPDF (không dùng chung giữa các thread).
    worker = Path(__file__).with_name("ocr_render.py")
    return run(
        [
            sys.executable,
            "-I",
            "-B",
            str(worker),
            str(path),
            str(page),
            str(cfg.OCR_DPI),
            str(cfg.OCR_MAX_PIXELS),
            str(int(preprocess)),
        ],
        timeout,
    )


class TesseractOcrAdapter:
    la_dich_vu_ngoai = False

    def read(self, png: bytes, timeout: float) -> Result:
        exe = binary()
        if not exe:
            raise RuntimeError("Missing Tesseract")
        # TSV từ CLI cho phép dừng hẳn tiến trình khi hết hạn, không đổi cấu hình toàn cục.
        tsv = run([exe, "stdin", "stdout", "-l", "vie", "tsv"], timeout, png)
        groups = {}
        for row in tsv.decode("utf8").splitlines():
            fields = row.split("\t", 11)
            if len(fields) == 12 and fields[0] == "5" and fields[-1].strip():
                groups.setdefault(tuple(fields[1:5]), []).append((fields[-1], float(fields[-2])))
        if not groups:
            raise ValueError("No text")
        lines, scores = [], []
        for words in groups.values():
            lines.append(" ".join(w for w, _ in words))
            scores.append(sum(s for _, s in words) / len(words))
        return Result(
            "\n".join(lines), round(sum(scores) / len(scores), 2), tuple(enumerate(scores, 1))
        )


engine: OcrEngine = TesseractOcrAdapter()

PATTERNS = {
    "SO_HIEU": r"(?<![\w/-])(?:\d[\dOI]*\s*/\s*(?:\d{4}\s*/\s*)?[A-ZĐ][A-ZĐ0-9]*(?:\s*[-/]\s*[A-ZĐ0-9]+)*|MAU-[\w/-]+)\b",
    "SO_TIEN": r"(?<!\w)(?:\d{1,3}(?:[., ]\d{3})+|\d+)(?:[,.]\d+)?\s*(?:triệu\s*)?(?:đồng|vnđ|vnd|đ|₫)(?!\w)",
    "NGAY_THANG": r"\b(?:\d{1,2}[./-]\d{1,2}[./-]\d{4}|ngày\s+\d{1,2}\s+tháng\s+\d{1,2}\s+năm\s+\d{4})\b",
    "DIEM_TIN_CHI": r"\b(?:\d+(?:[.,]\d+)?\s*(?:điểm|tín chỉ|TC)|(?:điểm|tín chỉ)\s*:?\s*\d+(?:[.,]\d+)?)\b",
    "MA_KHOA": r"\bK\d{2}\b",
}


def warnings(text, page, number, lines=()):
    alerts = []
    codes = []
    for label, pattern in PATTERNS.items():
        for m in re.finditer(pattern, text, re.I):
            alerts.append(dict(nhan=label, bat_dau=m.start(), ket_thuc=m.end(), gia_tri=m[0]))
            if label == "SO_HIEU":
                codes.append(m[0])
    scores = dict(lines)
    for i, m in enumerate(re.finditer(r"(?m)^.*$", text), 1):
        if scores.get(i, 100) < cfg.OCR_NGUONG_TIN_CAY:
            alerts.append(
                dict(
                    nhan="TIN_CAY_THAP", dong=i, diem=scores[i], bat_dau=m.start(), ket_thuc=m.end()
                )
            )
    mismatch = bool(page == 1 and codes and fold(codes[0]) != fold(number))
    return alerts, mismatch
