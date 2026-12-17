import sys, os, re
sys.path.insert(0, os.path.abspath("backend"))
from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25, bo_dau_tieng_viet, tach_tu_khoa_tieng_viet
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT
from kiem_thu.kiem_tra_20_oos_moi import DANH_SACH_20_OOS_MOI
from kiem_thu.danh_gia_mo_rong_100_cau import DANH_SACH_100_CAU

ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
bm25 = BoMayTimKiemBM25()
bm25.cap_nhat_du_lieu(ngu_lieu)
reranker = BoRerankerUTT()

# Tập từ vựng thể chế dùng chung (institutional stop words)
TU_DUNG_HOC_VU = {
    "sinh", "vien", "sinh_vien", "nha", "truong", "nha_truong", "utt", "dai", "hoc", "dai_hoc",
    "co", "the", "duoc", "khong", "la", "gi", "la_gi", "nhu", "the_nao", "nhu_the_nao",
    "bao", "nhieu", "bao_nhieu", "quy", "che", "dinh", "quy_che", "quy_dinh", "thong", "bao",
    "dieu", "khoan", "nam", "hoc_ky", "dao", "tao", "dao_tao", "cho", "em", "hoi", "muon",
    "biet", "thuc", "hien", "yeu", "cau", "kien", "dieu_kien", "can", "cu", "can_cu",
    "theo", "tai", "trong", "cac", "nhung", "voi", "mot", "hai", "ba", "bon", "nam"
}

def kiem_tra_grounding(cau_hoi, top_doan):
    noi_dung_hop_nhat = " ".join(d.get("noi_dung", "") for d in top_doan).lower()
    nd_kd = bo_dau_tieng_viet(noi_dung_hop_nhat)
    
    # Tách token câu hỏi
    tokens_q = tach_tu_khoa_tieng_viet(cau_hoi)
    # Lọc bỏ từ dừng học vụ
    tokens_focus = [t for t in tokens_q if t not in TU_DUNG_HOC_VU and len(t) > 2]
    
    if not tokens_focus:
        return True, 1.0, []
        
    # Đếm số token focus xuất hiện trong đoạn
    tokens_co_trong_doan = []
    tokens_khong_co = []
    for t in tokens_focus:
        # Kiểm tra cả có dấu và không dấu
        t_kd = bo_dau_tieng_viet(t)
        if t in noi_dung_hop_nhat or t_kd in nd_kd:
            tokens_co_trong_doan.append(t)
        else:
            tokens_khong_co.append(t)
            
    ty_le_grounding = len(tokens_co_trong_doan) / len(tokens_focus)
    return ty_le_grounding >= 0.50, ty_le_grounding, tokens_khong_co

print("\n--- KIỂM TRA GROUNDING TRÊN 20 CÂU OOS MỚI ---")
tu_choi_count = 0
for tc in DANH_SACH_20_OOS_MOI:
    cands = bm25.tim_kiem(tc["cau_hoi"], top_k=5)
    reranked = reranker.rerank(tc["cau_hoi"], cands, top_k=3)
    co_ground, ty_le, khong_co = kiem_tra_grounding(tc["cau_hoi"], reranked)
    if not co_ground:
        tu_choi_count += 1
        print(f"PASS (Từ chối đúng): [{tc['id']}] Tỷ lệ: {ty_le*100:.1f}% | Thiếu: {khong_co[:4]}")
    else:
        print(f"FAIL (Bị lọt): [{tc['id']}] Tỷ lệ: {ty_le*100:.1f}% | {tc['cau_hoi'][:40]}")

print(f"\n=> TỔNG SỐ OOS ĐƯỢC TỪ CHỐI ĐÚNG: {tu_choi_count} / {len(DANH_SACH_20_OOS_MOI)} ({tu_choi_count/len(DANH_SACH_20_OOS_MOI)*100:.1f}%)")

print("\n--- KIỂM TRA TRÊN 77 CÂU HỢP LỆ (DANH_SACH_100_CAU) ---")
sai_nham_count = 0
for tc in DANH_SACH_100_CAU:
    if tc.get("ky_vong") != "THIEU_CAN_CU" and not tc.get("loai_api"):
        cands = bm25.tim_kiem(tc["cau_hoi"], top_k=5)
        reranked = reranker.rerank(tc["cau_hoi"], cands, top_k=3)
        co_ground, ty_le, khong_co = kiem_tra_grounding(tc["cau_hoi"], reranked)
        if not co_ground:
            sai_nham_count += 1
            print(f"Từ chối nhầm (False Abstention): [{tc['id']}] Tỷ lệ: {ty_le*100:.1f}% | {tc['cau_hoi'][:40]} | Thiếu: {khong_co[:3]}")

print(f"\n=> SỐ CÂU HỢP LỆ BỊ TỪ CHỐI NHẦM: {sai_nham_count} / 77 câu ({sai_nham_count/77*100:.1f}%)")
