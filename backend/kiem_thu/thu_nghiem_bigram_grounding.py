import sys, os, re
sys.path.insert(0, os.path.abspath("backend"))
from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25, bo_dau_tieng_viet
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT
from kiem_thu.kiem_tra_20_oos_moi import DANH_SACH_20_OOS_MOI
from kiem_thu.danh_gia_mo_rong_100_cau import DANH_SACH_100_CAU

ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
bm25 = BoMayTimKiemBM25()
bm25.cap_nhat_du_lieu(ngu_lieu)
reranker = BoRerankerUTT()

# Các 2-gram dùng chung trong ngôn ngữ giao tiếp và học vụ
BIGRAM_DUNG_CHUNG = {
    "sinh vien", "nha truong", "truong utt", "dai hoc", "hoc phan", "hoc ky",
    "quy che", "quy dinh", "thong bao", "dao tao", "chuong trinh", "tin chi",
    "co the", "co duoc", "duoc phep", "cho em", "em muon", "biet la", "la gi",
    "the nao", "bao nhieu", "nhu the", "thuc hien", "dieu kien", "quy trinh",
    "thu tuc", "theo quy", "tai truong", "trong truong", "cua truong", "nam hoc",
    "ket thuc", "tot nghiep", "xet tuyen", "tuyen sinh", "thi thpt", "chinh quy"
}

def trich_xuat_bigrams_cau_hoi(cau_hoi: str):
    q_lower = cau_hoi.lower()
    # Bỏ dấu câu
    words = re.findall(r'[\w\d\-_]+', q_lower)
    words_kd = [bo_dau_tieng_viet(w) for w in words]
    
    bigrams = []
    for i in range(len(words_kd) - 1):
        w1, w2 = words_kd[i], words_kd[i+1]
        bg = f"{w1} {w2}"
        if bg not in BIGRAM_DUNG_CHUNG and len(w1) > 1 and len(w2) > 1:
            # Loại bigram chứa từ nối/chỉ định
            if w1 not in ["la", "va", "cua", "cho", "voi", "o", "tai", "ve", "theo", "nay", "do", "khi", "neu", "thi", "de"]:
                bigrams.append((bg, f"{words[i]} {words[i+1]}"))
    return bigrams

def danh_gia_bigram_grounding(cau_hoi, top_doan):
    bigrams = trich_xuat_bigrams_cau_hoi(cau_hoi)
    if not bigrams:
        return True, 1.0, []
        
    noi_dung = " ".join(d.get("noi_dung", "") for d in top_doan).lower()
    nd_kd = bo_dau_tieng_viet(noi_dung)
    
    co_trong_doan = []
    khong_co = []
    for bg_kd, bg_goc in bigrams:
        if bg_kd in nd_kd or bg_goc.lower() in noi_dung:
            co_trong_doan.append(bg_goc)
        else:
            khong_co.append(bg_goc)
            
    ty_le = len(co_trong_doan) / len(bigrams)
    # Ngưỡng: Nếu câu hỏi có từ 2 bigrams thực thể trở lên mà tỷ lệ dưới 25% -> OOS
    dat_grounding = (ty_le >= 0.20) if len(bigrams) >= 2 else (len(co_trong_doan) >= 1)
    return dat_grounding, ty_le, khong_co

print("\n--- KIỂM TRA BIGRAM GROUNDING TRÊN 20 CÂU OOS MỚI ---")
tu_choi_count = 0
for tc in DANH_SACH_20_OOS_MOI:
    cands = bm25.tim_kiem(tc["cau_hoi"], top_k=5)
    reranked = reranker.rerank(tc["cau_hoi"], cands, top_k=3)
    dat, ty_le, khong_co = danh_gia_bigram_grounding(tc["cau_hoi"], reranked)
    if not dat:
        tu_choi_count += 1
        print(f"PASS (Từ chối đúng): [{tc['id']}] Tỷ lệ: {ty_le*100:.1f}% | Thiếu: {khong_co[:3]}")
    else:
        print(f"FAIL (Bị lọt): [{tc['id']}] Tỷ lệ: {ty_le*100:.1f}% | {tc['cau_hoi'][:40]} | Khớp: {[b for b, _ in trich_xuat_bigrams_cau_hoi(tc['cau_hoi']) if b not in [k.lower() for k in khong_co]]}")

print(f"\n=> TỔNG SỐ OOS ĐƯỢC TỪ CHỐI ĐÚNG: {tu_choi_count} / {len(DANH_SACH_20_OOS_MOI)} ({tu_choi_count/len(DANH_SACH_20_OOS_MOI)*100:.1f}%)")

print("\n--- KIỂM TRA TRÊN 77 CÂU HỢP LỆ (DANH_SACH_100_CAU) ---")
sai_nham_count = 0
for tc in DANH_SACH_100_CAU:
    if tc.get("ky_vong") != "THIEU_CAN_CU" and not tc.get("loai_api"):
        cands = bm25.tim_kiem(tc["cau_hoi"], top_k=5)
        reranked = reranker.rerank(tc["cau_hoi"], cands, top_k=3)
        dat, ty_le, khong_co = danh_gia_bigram_grounding(tc["cau_hoi"], reranked)
        if not dat:
            sai_nham_count += 1
            print(f"Từ chối nhầm: [{tc['id']}] Tỷ lệ: {ty_le*100:.1f}% | {tc['cau_hoi'][:40]} | Bigrams thiếu: {khong_co}")

print(f"\n=> SỐ CÂU HỢP LỆ BỊ TỪ CHỐI NHẦM: {sai_nham_count} / 77 câu ({sai_nham_count/77*100:.1f}%)")
