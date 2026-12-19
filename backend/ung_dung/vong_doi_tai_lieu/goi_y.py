"""Gợi ý bản đích để cán bộ kiểm tra. Chỉ mục chỉ tồn tại trong một yêu cầu."""

import re
from collections.abc import Callable
from unicodedata import normalize

from rank_bm25 import BM25Plus
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet

from . import kho

ACTIONS = {
    "thay the": ("thay thế", kho.FULL),
    "bai bo": ("bãi bỏ", kho.FULL),
    "het hieu luc": ("hết hiệu lực", kho.FULL),
    "sua doi": ("sửa đổi", kho.PART),
    "bo sung": ("bổ sung", kho.PART),
    "dinh chinh": ("đính chính", kho.FIX),
}
ACTION = re.compile(r"\b(?:" + "|".join(ACTIONS) + r")\b")
# So khớp nguyên mã, tránh nhận 1710 khi thực tế là 11710 hoặc 1710/...-A.
CODE = re.compile(r"(?<![\w/-])(?:[a-z0-9]+(?:[/-][a-z0-9]+)+|[a-z0-9]+)(?![\w/-])")
STOP = set(
    "ngay thang nam so can cu dieu quyet dinh ve viec thong bao va cua cho theo tai duoc nay qd dhcngtvt mau".split()
)


def fold(value):
    s = bo_dau_tieng_viet(normalize("NFC", value).lower())
    s = re.sub(r"[‐‑–—]", "-", s)
    return re.sub(r"\s+", " ", re.sub(r"\s*([/-])\s*", r"\1", s)).strip()


def references(pages, codes):
    """Số hiệu bản đang tải và căn cứ dẫn chiếu có ý nghĩa khác nhau."""
    hits = {}
    for page in pages:
        text = fold(page["van_ban"])
        for match in CODE.finditer(text):
            code = match[0]
            if code not in codes:
                continue
            left = re.split(r"[.;!?]", text[max(0, match.start() - 150) : match.start()])[-1]
            right = re.split(r"[.;!?]", text[match.end() : match.end() + 100])[0]
            header = (
                page["so_trang"] == 1
                and match.start() < 300
                and re.search(r"(?:^so\s*:?|\bso\s*:)\s*$", left)
            )
            before = list(ACTION.finditer(left))
            after = re.search(
                r"^\s*(?:ngay [\d/.-]+\s*)?(?:se |da )?"
                r"(?:(?:bi |duoc )|(?=het hieu luc))(het hieu luc|thay the|bai bo|sua doi|bo sung|dinh chinh)\b",
                right,
            )
            if header and not before and not after:
                hit = (100, kho.FIX, "Trùng số hiệu ở đầu PDF")
            elif before or after:
                key = before[-1][0] if before else after[1]
                label, kind = ACTIONS[key]
                hit = (98, kind, f"PDF nhắc số hiệu {codes[code]} kèm từ khóa “{label}”")
            elif "/" in code or "-" in code or re.search(r"\bso\s*$", left):
                hit = (85, kho.FULL, f"PDF nhắc {codes[code]}. Cần kiểm tra loại cập nhật")
            else:
                continue
            if code not in hits or hit[0] > hits[code][0]:
                hits[code] = (*hit, page["so_trang"])
    return hits


def keywords(text):
    body = re.sub(
        r"cong hoa xa hoi chu nghia viet nam|doc lap-tu do-hanh phuc|truong dai hoc cong nghe giao thong van tai",
        " ",
        fold(text),
    )
    return [w for w in re.findall("[a-z]{2,}", body) if w not in STOP]


def similarities(db, docs, intro):
    query = sorted(set(keywords(intro)))
    if len(query) < 2:
        return {}
    # Chỉ lấy đoạn đầu từng phiên bản, không đọc PDF cũ hay nạp lại chỉ mục chatbot.
    snippets = {}
    for source, table, order in (
        ("D6", "public.doan_tai_lieu", "thu_tu_doan"),
        ("D8", "d8.doan", "thu_tu"),
    ):
        ids = [d["id"] for d in docs if d["kho"] == source]
        if ids:
            for r in kho.rows(
                db,
                f"""SELECT DISTINCT ON (phien_ban_id) phien_ban_id,
                left(noi_dung, 1200) AS intro FROM {table}
                WHERE phien_ban_id=ANY(:ids) ORDER BY phien_ban_id,{order}""",
                ids=ids,
            ):
                snippets[r["phien_ban_id"]] = r["intro"]
        if ids and source == "D8" and lay_cau_hinh().BAT_OCR_PDF_SCAN:
            # Trang OCR có thể nằm sau phần mở đầu điện tử của PDF hỗn hợp.
            for r in kho.rows(
                db,
                """SELECT d.phien_ban_id, left(d.noi_dung, 1200) AS intro
                FROM d8.doan d JOIN d8.trang t USING(phien_ban_id,so_trang)
                WHERE d.phien_ban_id=ANY(:ids) AND t.trang_thai_ocr='DA_SOAT'
                ORDER BY d.phien_ban_id,d.thu_tu""",
                ids=ids,
            ):
                key = r["phien_ban_id"]
                if r["intro"] not in snippets[key]:
                    snippets[key] += " " + r["intro"]
    corpus = [keywords(d["tieu_de"]) * 2 + keywords(snippets.get(d["id"], "")) for d in docs]
    if not any(corpus):
        return {}
    # IDF dương ngay cả khi kho chỉ có một văn bản. Không cộng điểm cho từ vắng mặt.
    scores = BM25Plus(corpus, delta=0).get_scores(query)
    return {
        doc["id"]: float(score)
        for doc, words, score in zip(docs, corpus, scores)
        if score > 0 and len(set(query).intersection(words)) >= 2
    }


# Tầng 3 chỉ xếp lại ứng viên nội dung, không truyền các kết quả khớp số hiệu.
Rerank = Callable[[str, dict], dict]


def suggest(db, pages, docs, rerank: Rerank | None = None):
    docs = [d for d in docs if d.get("trang_thai_hieu_luc") == "DA_XAC_MINH_HIEU_LUC"]
    if not docs:
        return []
    codes = {fold(d["so_hieu"]): d["so_hieu"] for d in docs}
    matches = references(pages, codes)
    intro = " ".join(p["van_ban"][:1500] for p in pages[:2])[:1500]
    scores = similarities(db, docs, intro)
    cfg = lay_cau_hinh()
    if rerank and scores and cfg.BAT_D8_AI and cfg.BAT_QUAN_LY_VONG_DOI_TAI_LIEU:
        candidates = {
            d["id"]: scores[d["id"]]
            for d in docs
            if d["id"] in scores and fold(d["so_hieu"]) not in matches
        }
        if candidates and (updated := rerank(intro, candidates)):
            scores = updated
    best = max(scores.values(), default=0)
    result = []
    for d in docs:
        key = d["id"]
        ref = matches.get(fold(d["so_hieu"]))
        if ref:
            score, kind, reason, page = ref
            reason += f" · trang {page}"
        elif key in scores and best > 0:
            score = round(80 * scores[key] / best, 2)
            kind = kho.FULL
            reason = "Tiêu đề hoặc đoạn đầu có nội dung tương tự. Cần kiểm tra loại cập nhật."
        else:
            continue
        fields = (
            "id",
            "so_hieu",
            "tieu_de",
            "nhan_phien_ban",
            "don_vi_ban_hanh",
            "doi_tuong",
            "chu_de",
            "pham_vi_truy_cap",
        )
        result.append(
            dict(
                {k: d[k] for k in fields},
                nguon=d["kho"],
                trang_thai=d["trang_thai_hieu_luc"],
                diem_phu_hop=score,
                ly_do_goi_y=reason,
                tinh_huong_goi_y=kind,
                cach_khop="SO_HIEU" if ref else "BM25",
            )
        )
    return sorted(result, key=lambda r: (-r["diem_phu_hop"], r["so_hieu"], str(r["id"])))[:5]
