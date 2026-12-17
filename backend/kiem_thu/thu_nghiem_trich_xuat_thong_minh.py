import sys, os, re
sys.path.insert(0, os.path.abspath("backend"))
from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25, tach_tu_khoa_tieng_viet
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT
from kiem_thu.danh_gia_mo_rong_100_cau import DANH_SACH_100_CAU

ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
bm25 = BoMayTimKiemBM25()
bm25.cap_nhat_du_lieu(ngu_lieu)
reranker = BoRerankerUTT()

failing_ids = ['Q05', 'Q08', 'Q15', 'Q18', 'Q26', 'Q27', 'Q28', 'Q29', 'Q32', 'Q33', 'Q36', 'Q37', 'Q44', 'Q45', 'Q46', 'Q60', 'Q61', 'Q63', 'Q64', 'Q65', 'Q66', 'Q69', 'Q70', 'Q73']

def trinh_trich_xuat_thong_minh(cau_hoi, doan_hop_le):
    # 1. Tìm trong top 3 đoạn xem có đoạn Q&A nào khớp sát câu hỏi không
    tu_hoi = set(t.lower() for t in tach_tu_khoa_tieng_viet(cau_hoi))
    
    # Ưu tiên tìm đoạn Q&A hoặc đoạn có mật độ từ khóa cao nhất
    ung_vien = []
    for doan in doan_hop_le[:3]:
        nd = doan.get("noi_dung", "").strip()
        tu_doan = set(t.lower() for t in tach_tu_khoa_tieng_viet(nd))
        so_khop = len(tu_hoi.intersection(tu_doan))
        ung_vien.append((so_khop, doan))
        
    ung_vien.sort(key=lambda x: x[0], reverse=True)
    doan_chon = ung_vien[0][1] if ung_vien else doan_hop_le[0]
    nd_goc = doan_chon.get("noi_dung", "").strip()
    
    # Nếu là đoạn Q&A (có dấu chấm hỏi ở câu đầu)
    if "?" in nd_goc[:120]:
        parts = nd_goc.split("?. ", 1)
        if len(parts) == 2:
            cau_tl_chuan = parts[1].strip()
            return cau_tl_chuan
            
    # Nếu là đoạn văn bản toàn văn (1710, 1892, 01/DA, 368...)
    # Tách đoạn không làm vỡ số thập phân
    doan_sach = re.sub(r'^(Quy chế đào tạo\s+[^\n]+\n+)', '', nd_goc).strip()
    # Tách theo dòng hoặc câu
    cac_khoi = [k.strip() for k in re.split(r'\n{2,}|\.\s+(?=[A-Z0-9a-zÀ-ỹ])', doan_sach) if len(k.strip()) > 20]
    
    scores = []
    for idx, kh in enumerate(cac_khoi):
        tu_k = set(t.lower() for t in tach_tu_khoa_tieng_viet(kh))
        score = len(tu_hoi.intersection(tu_k))
        scores.append((score, idx, kh))
    scores.sort(key=lambda x: (x[0], -x[1]), reverse=True)
    
    top_khoi = [x[2] for x in scores if x[0] > 0]
    if not top_khoi:
        top_khoi = cac_khoi
        
    res = "\n".join(top_khoi[:2])
    return res

print("=== KIỂM THỬ TRÍCH XUẤT TRÊN CÁC CA FAIL ===")
pass_count = 0
for tc in DANH_SACH_100_CAU:
    if tc["id"] in failing_ids:
        ch = tc["cau_hoi"]
        cands = bm25.tim_kiem(ch, top_k=5)
        reranked = reranker.rerank(ch, cands, top_k=3)
        trich_xuat = trinh_trich_xuat_thong_minh(ch, reranked)
        tieu_chi = tc.get("tieu_chi", [])
        khop = [kw.lower() in trich_xuat.lower() for kw in tieu_chi]
        ty_le = sum(khop) / len(khop) if tieu_chi else 1.0
        is_pass = ty_le >= 0.40
        if is_pass:
            pass_count += 1
            print(f"PASS [{tc['id']}] Khớp {ty_le*100:.0f}%: {ch[:45]}...")
        else:
            print(f"FAIL [{tc['id']}] Khớp {ty_le*100:.0f}%: {ch[:45]}... | Thiếu: {[kw for kw, k in zip(tieu_chi, khop) if not k]}")

print(f"\n=> SỐ LƯỢNG PASS NỘI DUNG: {pass_count} / {len(failing_ids)}")
