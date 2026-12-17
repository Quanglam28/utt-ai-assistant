import sys, os, re
sys.path.insert(0, os.path.abspath("backend"))
from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet, tach_tu_khoa_tieng_viet
from kiem_thu.kiem_tra_20_oos_moi import DANH_SACH_20_OOS_MOI
from kiem_thu.danh_gia_mo_rong_100_cau import DANH_SACH_100_CAU

ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
toan_bo_tokens = set()
for d in ngu_lieu:
    toan_bo_tokens.update(tach_tu_khoa_tieng_viet(d.get("noi_dung", "")))

print(f"Tổng số token từ vựng chính thức UTT: {len(toan_bo_tokens)} tokens.")

print("\n--- KIỂM TRA TỪ KHÓA NGOẠI LAI (WHOLE WORD) TRÊN 20 CÂU OOS ---")
for tc in DANH_SACH_20_OOS_MOI:
    ch_tokens = set(tach_tu_khoa_tieng_viet(tc["cau_hoi"]))
    ngoai_lai = [t for t in ch_tokens if t not in toan_bo_tokens and len(t) > 2]
    print(f"[{tc['id']}] Ngoại lai ({len(ngoai_lai)}): {ngoai_lai}")

print("\n--- KIỂM TRA TRÊN 77 CÂU HỢP LỆ (DANH_SACH_100_CAU) ---")
ngoai_lai_hop_le = []
for tc in DANH_SACH_100_CAU:
    if tc.get("ky_vong") != "THIEU_CAN_CU" and not tc.get("loai_api"):
        ch_tokens = set(tach_tu_khoa_tieng_viet(tc["cau_hoi"]))
        nl = [t for t in ch_tokens if t not in toan_bo_tokens and len(t) > 2]
        if nl:
            ngoai_lai_hop_le.append((tc["id"], tc["cau_hoi"], nl))

print(f"Số câu hợp lệ có từ ngoại lai: {len(ngoai_lai_hop_le)} / 77 câu")
for item in ngoai_lai_hop_le[:10]:
    print(f"  [{item[0]}] {item[1][:40]}... -> {item[2]}")
