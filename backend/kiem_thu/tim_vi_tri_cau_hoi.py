# -*- coding: utf-8 -*-
import json

with open('docs/05-testing/ket_qua_kiem_thu_step5.json', encoding='utf-8') as f:
    d = json.load(f)

print("=== TẤT CẢ 100 CÂU HỎI TRONG KET_QUA_KIEM_THU_STEP5.JSON ===")
for it in d['chi_tiet_100_cau']:
    qid = it.get('id')
    ch = it.get('cau_hoi')
    nhom = it.get('nhom')
    vb = it.get('van_ban_ky_vong')
    kq = it.get('danh_gia_chung')
    nd_pass = it.get('danh_gia_noi_dung')
    tc_pass = it.get('danh_gia_trich_dan')
    print(f"[{qid}] [{nhom}] {ch} | VB: {vb} | ND: {nd_pass} | TC: {tc_pass} | CHUNG: {kq}")
