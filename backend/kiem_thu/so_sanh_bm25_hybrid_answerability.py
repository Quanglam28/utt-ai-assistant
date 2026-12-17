"""
Kiểm thử so sánh có kiểm soát (STEP 5 - Mục VI):
1. Baseline BM25-only (không Reranker, không Semantic Answerability).
2. Kiểm tra trạng thái FAISS & HF Cache (ghi nhận fallback rate thực tế).
3. Pipeline đầy đủ hiện hành (BM25 + Reranker + Answerability cải tiến).
Đo: Factual Accuracy, Citation Entailment, True/False Abstention, Recall@1/3, MRR, P50/P95 Latency, RAM & Load Time.
"""

import os
import sys
import time
import tracemalloc
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from kiem_thu.danh_gia_mo_rong_100_cau import DANH_SACH_100_CAU
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT
from ung_dung.tim_kiem.tim_kiem_vector import BoMayTimKiemVectorFAISS
from ung_dung.tao_cau_tra_loi.bo_sinh import BoSinhTemplateCoBan


def chay_so_sanh():
    tracemalloc.start()
    t0 = time.perf_counter()
    ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
    bm25 = BoMayTimKiemBM25()
    bm25.cap_nhat_du_lieu(ngu_lieu)
    reranker = BoRerankerUTT()
    sinh = BoSinhTemplateCoBan()

    vec = BoMayTimKiemVectorFAISS()
    vec.cap_nhat_chi_muc(ngu_lieu)
    load_ms = (time.perf_counter() - t0) * 1000
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print("=" * 96)
    print("KIỂM TRA TRẠNG THÁI MODEL EMBEDDING & FAISS")
    print("=" * 96)
    print(f"- Trạng thái cache HF: {vec.trang_thai_cache}")
    print(f"- Lý do fallback:      {vec.ly_do_fallback}")
    print(f"- FAISS index active:  {vec.chi_muc_faiss is not None} | Load time: {load_ms:.1f} ms | Peak Python RAM: {peak_bytes / (1024*1024):.2f} MB")

    rag_valid = [x for x in DANH_SACH_100_CAU if x.get("ky_vong", "DA_TRA_LOI") == "DA_TRA_LOI" and x["id"] not in {"Q97", "Q98", "Q99", "Q100"}]
    rag_oos = [x for x in DANH_SACH_100_CAU if x.get("ky_vong") == "THIEU_CAN_CU"]

    def danh_gia_che_do(ten_che_do: str, dung_reranker: bool, dung_answerability: bool):
        latencies = []
        r1, r3, mrr = [], [], []
        fact_ok, cit_ok, false_abs = 0, 0, 0
        for tc in rag_valid:
            q = tc["cau_hoi"]
            ts = time.perf_counter()
            cands = bm25.tim_kiem(q, top_k=10)
            doan = reranker.rerank(q, cands, top_k=5) if dung_reranker else cands[:5]
            if dung_answerability:
                tl, tt, td = sinh.sinh_cau_tra_loi(q, doan)
            else:
                # Baseline không có Answerability: trả lời thẳng từ đoạn đầu
                tt = "DA_TRA_LOI"
                td = [{"so_hieu_tai_lieu": d.get("so_hieu", "")} for d in doan[:3]]
                tl = " ".join(d.get("noi_dung", "")[:500] for d in doan[:2])
            latencies.append((time.perf_counter() - ts) * 1000)

            vb = tc.get("van_ban", "")
            rank_found = next((i for i, d in enumerate(td[:5], 1) if vb and (vb in d.get("so_hieu_tai_lieu", "") or d.get("so_hieu_tai_lieu", "") in vb)), None)
            r1.append(1 if rank_found == 1 else 0)
            r3.append(1 if (rank_found is not None and rank_found <= 3) else 0)
            mrr.append(1.0 / rank_found if rank_found else 0.0)

            if tt == "THIEU_CAN_CU":
                false_abs += 1
            else:
                tieu_chi = tc.get("tieu_chi", [])
                khop = sum(1 for k in tieu_chi if k.lower() in tl.lower()) / len(tieu_chi) if tieu_chi else 1.0
                if khop >= 0.40:
                    fact_ok += 1
                    if rank_found is not None:
                        cit_ok += 1

        true_abs = 0
        for tc in rag_oos:
            q = tc["cau_hoi"]
            cands = bm25.tim_kiem(q, top_k=10)
            doan = reranker.rerank(q, cands, top_k=5) if dung_reranker else cands[:5]
            if dung_answerability:
                _, tt, td = sinh.sinh_cau_tra_loi(q, doan)
                if tt == "THIEU_CAN_CU" and len(td) == 0:
                    true_abs += 1
            else:
                # Baseline BM25-only không có Answerability => luôn trả lời
                pass

        p50 = float(np.percentile(latencies, 50))
        p95 = float(np.percentile(latencies, 95))
        print(f"\n[{ten_che_do}]")
        print(f"  Factual Accuracy:   {fact_ok}/77 ({fact_ok/77*100:.2f}%)")
        print(f"  Citation Entailment:{cit_ok}/77 ({cit_ok/77*100:.2f}%)")
        print(f"  True Abstention:    {true_abs}/19 ({true_abs/19*100:.2f}%)")
        print(f"  False Abstention:   {false_abs}/77 ({false_abs/77*100:.2f}%)")
        print(f"  Recall@1 / @3 / MRR:{np.mean(r1)*100:.2f}% / {np.mean(r3)*100:.2f}% / {np.mean(mrr):.4f}")
        print(f"  Latency P50 / P95:  {p50:.2f} ms / {p95:.2f} ms")

    danh_gia_che_do("1. BASELINE BM25-ONLY (Không Reranker, Không Answerability)", False, False)
    danh_gia_che_do("2. BM25 + RERANKER (Không Semantic Answerability)", True, False)
    danh_gia_che_do("3. BM25 + RERANKER + ANSWERABILITY CẢI TIẾN (FAISS Fallback)", True, True)


if __name__ == "__main__":
    chay_so_sanh()
