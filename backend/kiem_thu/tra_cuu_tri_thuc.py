# -*- coding: utf-8 -*-
import json
import re

print("=== 1. TÌM TRONG KHO_HOI_DAP.JSON ===")
with open('du_lieu/kho_hoi_dap.json', encoding='utf-8') as f:
    kho_data = json.load(f)
    kho = kho_data.get('danh_sach_qa', [])

for item in kho:
    ch = item.get('cau_hoi', '')
    tl = item.get('cau_tra_loi', '')
    for kw in ['học kỳ phụ', 'hè', 'điểm f', 'học lại', '20%', 'chuyên cần', 'xuất sắc', '368']:
        if kw in ch.lower():
            print(f"[{item.get('ma_qa')}] {ch}")
            print(f"   Số hiệu: {item.get('so_hieu_tai_lieu')} | Điều: {item.get('dieu_khoan')} | Trang: {item.get('so_trang')}")
            print(f"   TL tóm tắt: {tl[:150]}...")
            break

print("\n=== 2. TÌM TRONG TOAN_VAN_1710.TXT ===")
with open('du_lieu/toan_van_1710.txt', encoding='utf-8') as f:
    tv = f.read()

keywords = ['học kỳ phụ', 'học kỳ hè', 'học lại', 'chuyên cần', '3,6', 'xuất sắc']
for kw in keywords:
    matches = [m.start() for m in re.finditer(re.escape(kw), tv, re.IGNORECASE)]
    print(f"\n--- Từ khóa '{kw}': tìm thấy {len(matches)} vị trí ---")
    for pos in matches[:3]:
        start = max(0, pos - 150)
        end = min(len(tv), pos + 300)
        snippet = tv[start:end].replace('\n', ' ')
        print(f"   ...{snippet}...")
