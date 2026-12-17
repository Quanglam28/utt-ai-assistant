# -*- coding: utf-8 -*-
import json

with open('docs/05-testing/ket_qua_kiem_thu_step5.json', encoding='utf-8') as f:
    d = json.load(f)

print('=== DANH SÁCH CÁC CÂU RAG CẦN TRẢ LỜI ĐANG BỊ FAIL NỘI DUNG (danh_gia_noi_dung == False) ===')
failing_rag = []
for it in d['chi_tiet_100_cau']:
    if it.get('ky_vong_trang_thai') == 'DA_TRA_LOI' and it.get('nhom') != 'BAO_MAT_API':
        if not it.get('danh_gia_noi_dung'):
            failing_rag.append(it)
            print(f"[{it['id']}] [{it['nhom']}] {it['cau_hoi']}")
            print(f"   Tiêu chí chấm: {it['tieu_chi_cham']}")
            ans = it['noi_dung_tra_loi_thuc_te'].replace('\n', ' ')
            print(f"   Nội dung trả lời: {ans[:250]}...")
            print(f"   Lý do: {it['ly_do_danh_gia']}")
            print('-'*60)

print(f'Tổng số câu RAG bị FAIL nội dung hiện tại: {len(failing_rag)} / 77 câu')
print(f'Số câu PASS nội dung: {77 - len(failing_rag)} / 77 câu ({ (77 - len(failing_rag)) / 77 * 100:.2f}%)')
