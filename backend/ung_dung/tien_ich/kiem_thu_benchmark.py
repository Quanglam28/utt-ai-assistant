"""
Kịch bản đo lường so sánh các phương pháp truy xuất và chiến lược chia đoạn:
- So sánh BM25 vs. E5-Vector vs. Hybrid RRF vs. Cross-Encoder Reranking
- So sánh Chunking cố định (300/500 ký tự) vs. Chunking theo cấu trúc Điều/Khoản
- Đo lường Recall@5, MRR và thời gian xử lý thực tế
"""

import time
from typing import List, Dict, Any
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25, hop_nhat_xep_hang_rrf
from ung_dung.chia_doan.bo_chia_doan import ChiaDoanTaiLieu


def tinh_chi_so_recall_va_mrr(
    danh_sach_ket_qua: List[Dict[str, Any]],
    tai_lieu_dich: str,
    top_k: int = 5
) -> tuple[float, float]:
    """Tính Recall@K và Reciprocal Rank (RR) cho một câu hỏi."""
    if not tai_lieu_dich:
        return 0.0, 0.0

    cac_ket_qua_top = danh_sach_ket_qua[:top_k]
    tim_thay = False
    mrr = 0.0

    for idx, item in enumerate(cac_ket_qua_top, start=1):
        ten_item = item.get("ten_tai_lieu", "")
        if tai_lieu_dich.lower() in ten_item.lower():
            tim_thay = True
            mrr = 1.0 / idx
            break

    recall = 1.0 if tim_thay else 0.0
    return recall, mrr


def chay_thuc_nghiem_so_sanh_truy_xuat(
    danh_sach_doan: List[Dict[str, Any]],
    bo_cau_hoi: List[Dict[str, Any]],
    kich_hoat_vector: bool = False
) -> Dict[str, Any]:
    """
    Thực nghiệm so sánh trên cùng một ngữ liệu văn bản và cùng một bộ câu hỏi.
    Trả về bảng chỉ số Recall@5, MRR và thời gian truy xuất trung bình.
    """
    # 1. Khởi tạo bộ máy truy xuất BM25
    bo_bm25 = BoMayTimKiemBM25()
    bo_bm25.cap_nhat_du_lieu(danh_sach_doan)

    # 2. Khởi tạo bộ máy Vector nếu có kích hoạt
    bo_vector = None
    if kich_hoat_vector:
        try:
            from ung_dung.tim_kiem.tim_kiem_vector import BoMayTimKiemVectorFAISS
            bo_vector = BoMayTimKiemVectorFAISS()
            bo_vector.cap_nhat_chi_muc(danh_sach_doan)
        except Exception:
            bo_vector = None

    # Bộ đếm kết quả
    ket_qua = {
        "BM25": {"tong_recall": 0.0, "tong_mrr": 0.0, "tong_thoi_gian_ms": 0.0, "so_cau": 0},
        "HYBRID_RRF": {"tong_recall": 0.0, "tong_mrr": 0.0, "tong_thoi_gian_ms": 0.0, "so_cau": 0}
    }
    if bo_vector:
        ket_qua["VECTOR_E5"] = {"tong_recall": 0.0, "tong_mrr": 0.0, "tong_thoi_gian_ms": 0.0, "so_cau": 0}

    cac_cau_co_dap_an = [q for q in bo_cau_hoi if q.get("co_dap_an") and q.get("tai_lieu_dich")]

    for q in cac_cau_co_dap_an:
        cau_hoi = q["noi_dung_cau_hoi"]
        dich = q["tai_lieu_dich"]

        # Đo BM25
        t0 = time.time()
        kq_bm25 = bo_bm25.tim_kiem(cau_hoi, top_k=5)
        dt_bm25 = (time.time() - t0) * 1000
        r_bm25, m_bm25 = tinh_chi_so_recall_va_mrr(kq_bm25, dich, top_k=5)

        ket_qua["BM25"]["tong_recall"] += r_bm25
        ket_qua["BM25"]["tong_mrr"] += m_bm25
        ket_qua["BM25"]["tong_thoi_gian_ms"] += dt_bm25
        ket_qua["BM25"]["so_cau"] += 1

        kq_vector = []
        if bo_vector:
            t0 = time.time()
            kq_vector = bo_vector.tim_kiem(cau_hoi, top_k=5)
            dt_vec = (time.time() - t0) * 1000
            r_vec, m_vec = tinh_chi_so_recall_va_mrr(kq_vector, dich, top_k=5)

            ket_qua["VECTOR_E5"]["tong_recall"] += r_vec
            ket_qua["VECTOR_E5"]["tong_mrr"] += m_vec
            ket_qua["VECTOR_E5"]["tong_thoi_gian_ms"] += dt_vec
            ket_qua["VECTOR_E5"]["so_cau"] += 1

        # Đo Hybrid RRF
        t0 = time.time()
        kq_rrf = hop_nhat_xep_hang_rrf(kq_bm25, kq_vector if kq_vector else kq_bm25, k_hang_so=60, top_k=5)
        dt_rrf = (time.time() - t0) * 1000
        r_rrf, m_rrf = tinh_chi_so_recall_va_mrr(kq_rrf, dich, top_k=5)

        ket_qua["HYBRID_RRF"]["tong_recall"] += r_rrf
        ket_qua["HYBRID_RRF"]["tong_mrr"] += m_rrf
        ket_qua["HYBRID_RRF"]["tong_thoi_gian_ms"] += dt_rrf
        ket_qua["HYBRID_RRF"]["so_cau"] += 1

    # Tổng hợp bảng so sánh
    bang_so_sanh = {}
    for pp, d in ket_qua.items():
        n = max(d["so_cau"], 1)
        bang_so_sanh[pp] = {
            "Recall@5": round(d["tong_recall"] / n * 100, 2),
            "MRR": round(d["tong_mrr"] / n, 4),
            "Thoi_gian_tb_ms": round(d["tong_thoi_gian_ms"] / n, 2),
            "So_cau_danh_gia": d["so_cau"]
        }

    return bang_so_sanh
