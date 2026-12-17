import sys, os
sys.path.insert(0, os.path.abspath("backend"))
from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT

ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
bm25 = BoMayTimKiemBM25()
bm25.cap_nhat_du_lieu(ngu_lieu)
reranker = BoRerankerUTT()

q = "Sinh viên ngành Công nghệ kỹ thuật ô tô cần đạt tối thiểu bao nhiêu điểm TOEIC để đủ điều kiện xét tốt nghiệp?"
cands = bm25.tim_kiem(q, top_k=10)
for c in cands:
    diem = reranker.tinh_diem_rerank(q, c)
    print(f"{c.get('so_hieu')} - {c.get('ma_doan')} => diem_rerank: {diem}")
