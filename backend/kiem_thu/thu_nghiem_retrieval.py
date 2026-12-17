import sys, os
sys.path.insert(0, os.path.abspath("backend"))
from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT

ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
bm25 = BoMayTimKiemBM25()
bm25.cap_nhat_du_lieu(ngu_lieu)
reranker = BoRerankerUTT()

test_queries = [
    ("Q05", "Điều kiện để sinh viên được công nhận tốt nghiệp đại học tại UTT gồm những tiêu chuẩn bắt buộc gì?"),
    ("Q08", "Thang điểm 4 quy đổi xếp loại bằng tốt nghiệp loại Giỏi yêu cầu điểm GPA tích lũy toàn khóa từ bao nhiêu?"),
    ("Q26", "Sinh viên Khóa 74 trúng tuyển năm 2023 áp dụng Quy chế đào tạo theo quyết định nào?"),
    ("Q33", "Quy định đào tạo từ xa trình độ đại học tại UTT được ban hành theo quyết định nào?"),
    ("Q60", "Chính sách học bổng khuyến khích học tập của Nhà trường được xét cấp theo những mức nào?"),
    ("Q61", "Sinh viên ngành Công nghệ kỹ thuật ô tô cần đạt tối thiểu bao nhiêu điểm TOEIC để đủ điều kiện xét tốt nghiệp?"),
]

for qid, q in test_queries:
    print(f"\n=== {qid}: {q} ===")
    cands = bm25.tim_kiem(q, top_k=5)
    reranked = reranker.rerank(q, cands, top_k=3)
    for i, r in enumerate(reranked, 1):
        print(f"  Top {i}: {r.get('so_hieu')} - {r.get('ma_doan')} - score: {r.get('diem_rerank')} - text: {r.get('noi_dung')[:100]}...")
