"""Chỉ mục D8 bất biến theo từng tập phiên bản. Không cập nhật bộ từ vựng D6."""

import math
import re
import unicodedata
from collections import Counter
from threading import Lock

from rank_bm25 import BM25Okapi
from ung_dung.tien_ich.phan_dinh_khoa import nhan_dien_khoa_tuyen_sinh
from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet

from . import tep
from .kho import FIX, FULL, PART, active, article, released, require, rows, today

HE = {
    "CHINH_QUY": "chinh quy",
    "TU_XA": "tu xa",
    "VLVH": "vua lam vua hoc|vlvh",
    "LIEN_THONG": "lien thong",
}
STOP = set(
    "em cho hoi xin muon biet co la va o dau nhu nao duoc bao nhieu khi gi cua voi a nhe sinh vien theo quy dinh".split()
)
# Từ hư từ chỉ lọc khi có dấu (trước khi bỏ dấu) để không làm mất danh từ như 'lá', 'thẻ', 'ô', 'đèn', 'đề', 'mã'.
_NFC_FILLER = {
    "là", "và", "của", "cho", "hỏi", "xin", "muốn", "biết", "với", "về", "tại", "ở",
    "đến", "để", "thế", "nào", "gì", "đâu", "sao", "như", "được", "bị", "mà", "này",
    "đó", "khi", "những", "các", "nhé", "nha", "ạ", "ơi", "vậy", "nếu", "gồm",
}
_KD_FILLER = {"em", "ad", "oi", "nhieu", "nhung", "cac", "cua", "voi", "nhe", "nha", "vay", "gom", "neu"}


def tokens(value):
    # Bỏ cụm giao tiếp trước khi bỏ dấu để không mất từ "thẻ" trong "nhận thẻ".
    s = bo_dau_tieng_viet(re.sub(r"\b(?:có thể|co the|như thế nào)\b", " ", value.lower()))
    s = re.sub(r"\b(?:k|khoa)\s*\d\d\b|\bhe\b|" + "|".join(HE.values()), " ", s)
    return [t for t in re.findall(r"[a-z0-9]+", s) if t not in STOP]


def _ordered_core_tokens(value):
    """Tách chuỗi từ khóa giữ nguyên thứ tự và lọc hư từ an toàn theo dấu tiếng Việt."""
    s_clean = re.sub(
        r"\b(?:có thể|co the|như thế nào|nhu the nao|thế nào|the nao|là gì|la gi|bao nhiêu|bao nhieu|ở đâu|o dau|cho hỏi|cho hoi|xin hỏi|xin hoi|muốn biết|muon biet|về việc|ve viec)\b",
        " ",
        value.lower(),
    )
    s_clean = re.sub(r"^\s*(?:cách|cach|hướng dẫn|huong dan)\s+", " ", s_clean)
    nfc = unicodedata.normalize("NFC", s_clean)
    has_diacritics = bo_dau_tieng_viet(nfc) != nfc
    raw_words = re.findall(r"[a-zà-ỹ0-9]+", nfc)
    kept = []
    for w in raw_words:
        if has_diacritics and w in _NFC_FILLER:
            continue
        w_kd = bo_dau_tieng_viet(w)
        if w_kd in _KD_FILLER:
            continue
        kept.append(w_kd)
    s_kd = " ".join(kept)
    s_kd = re.sub(r"\b(?:k|khoa)\s*\d\d\b|\bhe\b|" + "|".join(HE.values()), " ", s_kd)
    return [t for t in re.findall(r"[a-z0-9]+", s_kd) if len(t) >= 2 or t.isdigit()]


def _kd_words(value):
    s = bo_dau_tieng_viet(value.lower())
    return re.findall(r"[a-z0-9]+", s)


class Context:
    def __init__(self, req):
        s = bo_dau_tieng_viet(req.cau_hoi.lower())
        years = {int(x) for x in re.findall(r"\b(?:k|khoa)\s*(\d\d)\b", s)}
        years.update(int(x) for x in re.findall(r"\bk?(\d\d)dc[a-z]+", s))
        if req.khoa:
            years.add(req.khoa)
        systems = {k for k, pattern in HE.items() if re.search(r"\b(?:" + pattern + r")\b", s)}
        if req.he_dao_tao:
            systems.add(req.he_dao_tao)
        self.unclear = (
            len(years) > 1 or len(systems) > 1 or nhan_dien_khoa_tuyen_sinh(req.cau_hoi) == "SO_SANH"
        )
        self.year = next(iter(years), None)
        self.system = next(iter(systems), None)
        self.target = req.doi_tuong or "KHAC"
        self.article = article(s)

    def applies(self, d):
        """False nếu ngoài phạm vi, None nếu thiếu thông tin cần phân định."""
        if d["loai"] == PART and self.article and self.article != article(d["dieu_khoan"]):
            return False
        if d["doi_tuong"] != "TAT_CA" and self.target not in ("KHAC", d["doi_tuong"]):
            return False
        if self.unclear:
            return None
        if self.year and not (d["khoa_tu"] or 1) <= self.year <= (d["khoa_den"] or 99):
            return False
        if self.system and d["he_dao_tao"] not in ("TAT_CA", self.system):
            return False
        if (
            (not self.year and (d["khoa_tu"] or d["khoa_den"]))
            or (not self.system and d["he_dao_tao"] != "TAT_CA")
            or (self.target == "KHAC" and d["doi_tuong"] != "TAT_CA")
        ):
            return None
        return True


class Index:
    def __init__(self, db, docs):
        self.docs = {d["id"]: d for d in docs}
        # Đính chính hoặc thay toàn bộ một văn bản có phạm vi hẹp
        # không được vô tình mở rộng phạm vi đến tất cả sinh viên.
        self.scopes = {}
        self.chunks, corpus = [], []
        self._meta = []
        self.df_counts = Counter()
        for doc in docs:
            scope = doc
            if doc["loai"] in (FIX, FULL) and doc["phien_ban_cu_id"]:
                scope = dict(self.scopes[doc["phien_ban_cu_id"]], doi_tuong=doc["doi_tuong"])
            self.scopes[doc["id"]] = scope
            tep.verify(doc)
            batch = rows(db, "SELECT * FROM d8.doan WHERE phien_ban_id=:v ORDER BY thu_tu", v=doc["id"])
            before = len(corpus)
            title_str = f"{doc.get('tieu_de') or ''} {doc.get('so_hieu') or ''}"
            title_tokens = set(tokens(title_str))
            title_kd = " ".join(_kd_words(title_str))
            all_sh_words = {
                c for c in _kd_words(doc.get("so_hieu") or "")
                if c not in {"qd", "tb", "dhcngtvt", "web", "2024", "2025", "2026", "2027"} and len(c) >= 3
            }
            num_codes = {c for c in all_sh_words if any(ch.isdigit() for ch in c)}
            campus_codes = {c for c in all_sh_words if c in {"gta", "gtp"}}
            for c in batch:
                if scope["loai"] == PART and article(c["noi_dung"]) != article(scope["dieu_khoan"]):
                    continue
                words = tokens(c["noi_dung"])
                if words:
                    corpus.append(words)
                    wset = set(words)
                    self.df_counts.update(wset)
                    self.chunks.append((doc, c, wset))
                    body_no_url = re.sub(r"https?://[^\s/]+/[^\s)]+", " ", c["noi_dung"])
                    body_kd_list = _kd_words(body_no_url)
                    body_kd = " ".join(body_kd_list)
                    if len(body_kd_list) <= 65:
                        windows = [(set(body_kd_list), body_kd)]
                    else:
                        windows = []
                        for start in range(0, len(body_kd_list), 28):
                            sub = body_kd_list[start:start + 60]
                            windows.append((set(sub), " ".join(sub)))
                            if start + 60 >= len(body_kd_list):
                                break
                    is_dec_preamble = (
                        "quyet dinh" in body_kd
                        and ("ban hanh" in body_kd or "hieu luc ke tu ngay" in body_kd)
                        and not re.search(r"\bdieu\s+(?:[4-9]|[1-9]\d+)\b", body_kd)
                    )
                    is_web_header = body_kd.startswith("webprint pdf")
                    is_blank_form = (
                        len(re.findall(r"\.{4,}", c["noi_dung"])) >= 2
                        and len(c["noi_dung"]) < 900
                        and ("ket luan" in body_kd or "ngay" in body_kd)
                    )
                    self._meta.append({
                        "title_tokens": title_tokens,
                        "title_kd": title_kd,
                        "num_codes": num_codes,
                        "campus_codes": campus_codes,
                        "body_kd": body_kd,
                        "windows": windows,
                        "char_len": len(c["noi_dung"]),
                        "is_dec_preamble": is_dec_preamble,
                        "is_web_header": is_web_header,
                        "is_blank_form": is_blank_form,
                    })
            require(len(corpus) > before, "Không có đoạn tìm kiếm phù hợp với điều khoản.", 422)
        self.total_docs = len(corpus)
        self.corpus_words = frozenset(self.df_counts)
        self.bm25 = BM25Okapi(corpus) if corpus else None
        if corpus:
            scores = self.bm25.get_scores(corpus[0][:4])
            require(len(scores) == len(corpus) and all(map(math.isfinite, scores)), "Chỉ mục D8 lỗi.")

    def find(self, question, context, allowed):
        query = set(tokens(question))
        if not self.bm25 or len(query) < 2:
            return None, False
        q_core_ordered = _ordered_core_tokens(question)
        q_core_set = (set(q_core_ordered) & query) or query
        q_seq = (
            q_core_ordered
            if len(q_core_ordered) >= 2
            else [t for t in _kd_words(question) if t in query]
        )
        q_bigrams = [f"{q_seq[i]} {q_seq[i + 1]}" for i in range(len(q_seq) - 1)]
        q_trigrams = [f"{q_seq[i]} {q_seq[i + 1]} {q_seq[i + 2]}" for i in range(len(q_seq) - 2)]
        q_kd_set = set(_kd_words(question))

        q_kd_str = " ".join(_kd_words(question))
        xep_phan_syn = ("xep loai" in q_kd_str) or ("phan loai" in q_kd_str)

        idf_w = {
            t: math.log((self.total_docs + 1.0) / (self.df_counts.get(t, 0) + 1.0)) + 1.0
            for t in q_core_set
        }
        idf_total = sum(idf_w.values()) or 1.0

        scores = self.bm25.get_scores(sorted(query))
        raw_cands, missing = [], False
        replaced = {d["cu"] for d in self.docs.values() if d["loai"] != PART}
        for (doc, chunk, words), meta, score in zip(self.chunks, self._meta, scores):
            if doc["id"] in replaced or doc["pham_vi_truy_cap"] not in allowed:
                continue
            clause = article(chunk["noi_dung"])
            if context.article and context.article != clause:
                continue
            common_body = query & words
            if len(common_body) < 2:
                continue
            comb_words = words | meta["title_tokens"]
            if xep_phan_syn and ("phan loai" in meta["body_kd"] or "xep loai" in meta["body_kd"]):
                comb_words = comb_words | ({"xep", "phan", "loai"} & query)
            cov_body = len(common_body) / len(query)
            cov_comb = len(query & comb_words) / len(query)
            idf_comb = sum(idf_w[t] for t in q_core_set if t in comb_words) / idf_total
            idf_body = sum(idf_w[t] for t in q_core_set if t in words) / idf_total

            if cov_comb < 0.65 and idf_comb < 0.62:
                continue
            if cov_body < 0.38 and idf_body < 0.38:
                continue

            body_bg = (sum(1 for bg in q_bigrams if bg in meta["body_kd"]) / len(q_bigrams)) if q_bigrams else 0.0
            title_bg = (sum(1 for bg in q_bigrams if bg in meta["title_kd"]) / len(q_bigrams)) if q_bigrams else 0.0
            if len(q_bigrams) >= 2 and body_bg == 0.0 and title_bg == 0.0:
                continue

            fits = context.applies(self.scopes[doc["id"]])
            for change in self.docs.values():
                if (
                    change["cu"] == doc["id"]
                    and change["loai"] == PART
                    and (not clause or article(change["dieu_khoan"]) == clause)
                    and context.applies(change) is not False
                ):
                    fits = None
            if fits is None:
                missing = True
            elif fits:
                raw_cands.append((
                    doc, chunk, words, meta, float(score), cov_comb, idf_comb, idf_body, body_bg, title_bg
                ))

        if not raw_cands:
            return None, missing

        max_bm25 = max((c[4] for c in raw_cands), default=0.0) or 1.0
        q_campus = q_kd_set & {"gta", "gtp"}
        hits = []
        for doc, chunk, words, meta, bm25_sc, cov_comb, idf_comb, idf_body, body_bg, title_bg in raw_cands:
            win_idf = max(
                sum(idf_w[t] for t in q_core_set if t in wset) / idf_total
                for wset, _ in meta["windows"]
            )
            win_bg = (
                max(sum(1 for bg in q_bigrams if bg in wtxt) / len(q_bigrams) for _, wtxt in meta["windows"])
                if q_bigrams else 0.0
            )
            if xep_phan_syn and ("phan loai" in meta["body_kd"] or "xep loai" in meta["body_kd"]):
                win_bg = max(win_bg, 0.25)
            q_spec = q_core_set - meta["title_tokens"]
            if q_spec:
                spec_total = sum(idf_w[t] for t in q_spec) or 1.0
                spec_idf = sum(idf_w[t] for t in q_spec if t in words) / spec_total
                spec_win = max(
                    sum(idf_w[t] for t in q_spec if t in wset) / spec_total
                    for wset, _ in meta["windows"]
                )
            else:
                spec_idf = idf_body
                spec_win = win_idf
            body_tri = (
                sum(1 for tg in q_trigrams if tg in meta["body_kd"]) / len(q_trigrams)
                if q_trigrams else 0.0
            )
            title_idf = sum(idf_w[t] for t in q_core_set if t in meta["title_tokens"]) / idf_total
            title_tri = (
                sum(1 for tg in q_trigrams if tg in meta["title_kd"]) / len(q_trigrams)
                if q_trigrams else 0.0
            )
            num_match = 1.0 if (meta["num_codes"] & q_kd_set) else 0.0
            campus_match = 1.0 if (len(q_campus) == 1 and (meta["campus_codes"] & q_campus)) else 0.0
            bm25_norm = max(0.0, bm25_sc) / max_bm25
            long_penalty = 0.15 if (meta["char_len"] > 2600 and win_bg < 0.15 and title_bg == 0.0) else 0.0
            preamble_penalty = 0.0
            if meta["is_dec_preamble"] and spec_idf < 0.45:
                preamble_penalty = 0.28
            elif meta["is_web_header"] and spec_win < 0.55:
                preamble_penalty = 0.10
            template_penalty = 0.30 if meta.get("is_blank_form") else 0.0

            rank_score = (
                0.22 * win_idf
                + 0.16 * idf_body
                + 0.22 * spec_win
                + 0.14 * spec_idf
                + 0.16 * win_bg
                + 0.10 * body_tri
                + 0.16 * title_idf
                + 0.28 * title_bg
                + 0.18 * title_tri
                + 0.14 * bm25_norm
                + 0.40 * num_match
                + 0.25 * campus_match
                - long_penalty
                - preamble_penalty
                - template_penalty
            )
            hits.append((round(cov_comb, 4), round(float(rank_score), 6), doc, chunk))

        hits.sort(key=lambda x: (x[1], x[0]), reverse=True)
        if (
            len(hits) > 1
            and hits[0][2]["id"] != hits[1][2]["id"]
            and hits[0][0] == hits[1][0]
            and abs(hits[0][1] - hits[1][1]) < 0.005
        ):
            return None, True
        return hits[0], False


_mutex = Lock()
_snapshot = (None, None)


def key(docs):
    return tuple((d["id"], d["dot_id"], d["sha256"]) for d in docs)


def swap(docs, index):
    global _snapshot
    with _mutex:
        _snapshot = (key(docs), index)


def current(db):
    # Mỗi tiến trình đối chiếu lại đợt đang dùng và ngày hiệu lực trước khi trả lời.
    docs = active(released(db), today())
    generation, index = _snapshot
    if generation != key(docs):
        index = Index(db, docs)
        swap(docs, index)
    return index
