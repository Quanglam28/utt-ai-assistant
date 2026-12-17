# -*- coding: utf-8 -*-
import json
import re

print("=== 1. TÌM 368 TRONG nap_du_lieu_chinh_thuc_step4_7.py ===")
with open('backend/nap_du_lieu_chinh_thuc_step4_7.py', encoding='utf-8') as f:
    code = f.read()

idx = code.find('368/QĐ-ĐHCNGTVT')
if idx != -1:
    print(code[max(0, idx-100):min(len(code), idx+1500)])

print("\n=== 2. TÌM 368 TRONG kho_hoi_dap.json ===")
with open('du_lieu/kho_hoi_dap.json', encoding='utf-8') as f:
    d = json.load(f)
    for q in d.get('danh_sach_qa', []):
        sh = q.get('so_hieu_van_ban', '') or q.get('so_hieu_tai_lieu', '')
        ch = q.get('cau_hoi', '')
        if '368' in sh or '368' in ch:
            print(f"[{q.get('ma_qa')}] {ch}")
            print(f"   Số hiệu: {sh} | Điều: {q.get('dieu_khoan')}")
            print(f"   Trả lời: {q.get('cau_tra_loi')[:200]}...")
