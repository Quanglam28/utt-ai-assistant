# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, 'backend')
from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT

ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
bm25 = BoMayTimKiemBM25()
bm25.cap_nhat_du_lieu(ngu_lieu)
reranker = BoRerankerUTT()

test_ids = ['Q05', 'Q08', 'Q15', 'Q18', 'Q26', 'Q27', 'Q61', 'Q64']
from kiem_thu.danh_gia_mo_rong_100_cau import DANH_SACH_100_CAU
tc_map = {x['id']: x for x in DANH_SACH_100_CAU}

for qid in test_ids:
    tc = tc_map[qid]
    ch = tc['cau_hoi']
    uv = bm25.tim_kiem(ch, top_k=5)
    rr = reranker.rerank(ch, uv, top_k=3, doi_tuong=tc.get('doi_tuong', 'SINH_VIEN'))
    print('='*70)
    print(f"[{qid}] {ch}")
    print(f"Kỳ vọng: {tc.get('van_ban')} | Tiêu chí: {tc.get('tieu_chi')}")
    for i, d in enumerate(rr):
        print(f"   Rank {i+1}: {d.get('ma_doan')} | {d.get('so_hieu')} (Trang {d.get('so_trang')})")
        print(f"      Trích yếu: {d.get('noi_dung')[:160]}...")
