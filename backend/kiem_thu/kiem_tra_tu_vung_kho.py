import sys, os, re
sys.path.insert(0, os.path.abspath("backend"))
from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet, tach_tu_khoa_tieng_viet
from kiem_thu.kiem_tra_20_oos_moi import DANH_SACH_20_OOS_MOI
from kiem_thu.danh_gia_mo_rong_100_cau import DANH_SACH_100_CAU

ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
toan_bo_van_ban = " ".join(d.get("noi_dung", "") for d in ngu_lieu).lower()
toan_bo_kd = bo_dau_tieng_viet(toan_bo_van_ban)

print(f"Tổng độ dài kho ngữ liệu chính thức: {len(toan_bo_van_ban)} ký tự.")

print("\n--- KIỂM TRA 20 CÂU OOS MỚI ---")
for tc in DANH_SACH_20_OOS_MOI:
    ch = tc["cau_hoi"].lower()
    ch_kd = bo_dau_tieng_viet(ch)
    tu_list = [w for w in re.findall(r'[a-z0-9\-_]+', ch_kd) if len(w) > 2]
    # Tìm các từ hoàn toàn không có trong toàn bộ kho tri thức UTT
    tu_khong_co = [w for w in tu_list if w not in toan_bo_kd]
    print(f"[{tc['id']}] Từ lạ không có trong kho: {tu_khong_co}")

print("\n--- KIỂM TRA 10 CÂU HỢP LỆ TRONG DANH_SACH_100_CAU ---")
for tc in DANH_SACH_100_CAU[:10]:
    ch = tc["cau_hoi"].lower()
    ch_kd = bo_dau_tieng_viet(ch)
    tu_list = [w for w in re.findall(r'[a-z0-9\-_]+', ch_kd) if len(w) > 2]
    tu_khong_co = [w for w in tu_list if w not in toan_bo_kd]
    print(f"[{tc['id']}] Từ lạ không có trong kho: {tu_khong_co}")
