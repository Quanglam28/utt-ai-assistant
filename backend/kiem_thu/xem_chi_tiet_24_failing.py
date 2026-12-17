import sys, os
sys.path.insert(0, os.path.abspath("backend"))
from kiem_thu.danh_gia_mo_rong_100_cau import DANH_SACH_100_CAU

failing = ['Q05', 'Q08', 'Q15', 'Q18', 'Q26', 'Q27', 'Q28', 'Q29', 'Q32', 'Q33', 'Q36', 'Q37', 'Q44', 'Q45', 'Q46', 'Q60', 'Q61', 'Q63', 'Q64', 'Q65', 'Q66', 'Q69', 'Q70', 'Q73']

for c in DANH_SACH_100_CAU:
    if c['id'] in failing:
        print(f"[{c['id']}] {c['cau_hoi']}")
        print(f"   Kỳ vọng: {c.get('ky_vong')} | Văn bản: {c.get('van_ban')}")
        print(f"   Tiêu chí: {c.get('tieu_chi')}")
