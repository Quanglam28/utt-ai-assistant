"""Chỉ mục D8 bất biến theo từng tập phiên bản. Không cập nhật bộ từ vựng D6."""

import math
import re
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


def tokens(value):
    # Bỏ cụm giao tiếp trước khi bỏ dấu để không mất từ "thẻ" trong "nhận thẻ".
    s = bo_dau_tieng_viet(re.sub(r"\b(?:có thể|co the|như thế nào)\b", " ", value.lower()))
    s = re.sub(r"\b(?:k|khoa)\s*\d\d\b|\bhe\b|" + "|".join(HE.values()), " ", s)
    return [t for t in re.findall(r"[a-z0-9]+", s) if t not in STOP]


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
        self.df_counts = Counter()
        for doc in docs:
            scope = doc
            if doc["loai"] in (FIX, FULL) and doc["phien_ban_cu_id"]:
                scope = dict(self.scopes[doc["phien_ban_cu_id"]], doi_tuong=doc["doi_tuong"])
            self.scopes[doc["id"]] = scope
            tep.verify(doc)
            batch = rows(db, "SELECT * FROM d8.doan WHERE phien_ban_id=:v ORDER BY thu_tu", v=doc["id"])
            before = len(corpus)
            for c in batch:
                if scope["loai"] == PART and article(c["noi_dung"]) != article(scope["dieu_khoan"]):
                    continue
                words = tokens(c["noi_dung"])
                if words:
                    corpus.append(words)
                    self.df_counts.update(set(words))
                    self.chunks.append((doc, c, set(words)))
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
        scores = self.bm25.get_scores(sorted(query))
        hits, missing = [], False
        replaced = {d["cu"] for d in self.docs.values() if d["loai"] != PART}
        for (doc, chunk, words), score in zip(self.chunks, scores):
            if doc["id"] in replaced or doc["pham_vi_truy_cap"] not in allowed:
                continue
            clause = article(chunk["noi_dung"])
            if context.article and context.article != clause:
                continue
            common = query & words
            if len(common) < 2 or len(common) / len(query) < 0.72:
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
                hits.append((len(common) / len(query), float(score), doc, chunk))
        hits.sort(key=lambda x: x[:2], reverse=True)
        if not hits:
            return None, missing
        if len(hits) > 1 and hits[0][0] == hits[1][0] and abs(hits[0][1] - hits[1][1]) < 0.05:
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
