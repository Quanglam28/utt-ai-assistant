# -*- coding: utf-8 -*-
import json

with open('docs/05-testing/ket_qua_kiem_thu_step5.json', encoding='utf-8') as f:
    d = json.load(f)

print('=== TOÀN BỘ 24 CÂU RAG ĐANG FAIL NỘI DUNG ===')
for it in d['chi_tiet_100_cau']:
    if it.get('ky_vong_trang_thai') == 'DA_TRA_LOI' and it.get('nhom') != 'BAO_MAT_API':
        if not it.get('danh_gia_noi_dung'):
            print(f"{it['id']}: tieu_chi={it['tieu_chi_cham']} | vb_ky_vong={it['van_ban_ky_vong']}")
