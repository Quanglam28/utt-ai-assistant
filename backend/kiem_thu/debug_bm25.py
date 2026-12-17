import sys, os
sys.path.insert(0, os.path.abspath("backend"))
from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25

ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
bm25 = BoMayTimKiemBM25()
bm25.cap_nhat_du_lieu(ngu_lieu)

for q in [
    "Sinh viên Khóa 74 trúng tuyển năm 2023 áp dụng Quy chế đào tạo theo quyết định nào?",
    "Sinh viên ngành Công nghệ kỹ thuật ô tô cần đạt tối thiểu bao nhiêu điểm TOEIC để đủ điều kiện xét tốt nghiệp?"
]:
    print(f"\nQUERY: {q}")
    res = bm25.tim_kiem(q, top_k=10)
    for r in res:
        print(f"  {r.get('so_hieu')} - {r.get('ma_doan')} - diem_bm25: {r.get('diem_bm25')} - tong: {r.get('diem_tong_hop_bm25')}")
