import json

with open('docs/05-testing/ket_qua_kiem_thu_step5.json', encoding='utf-8') as f:
    d = json.load(f)

items = {x['id']: x for x in d['chi_tiet_100_cau']}

for qid in ['Q02', 'Q13', 'Q20', 'Q21', 'Q38', 'Q78']:
    it = items.get(qid, {})
    print('='*70)
    print(f"ID: {qid} | Câu hỏi: {it.get('cau_hoi')}")
    print(f"Kỳ vọng: {it.get('ky_vong_trang_thai')} | Thực tế: {it.get('thuc_te_trang_thai')} | PASS: {it.get('danh_gia_chung')}")
    print(f"Tiêu chí chấm: {it.get('tieu_chi_cham')}")
    trich_dan = [c.get('so_hieu_tai_lieu') + f" (Trang {c.get('so_trang')})" for c in it.get('danh_sach_trich_dan_thuc_te', [])]
    print(f"Trích dẫn: {trich_dan}")
    ans = it.get('noi_dung_tra_loi_thuc_te', '')
    print(f"Độ dài câu trả lời: {len(ans)} ký tự")
    print("Nội dung câu trả lời (500 ký tự đầu):")
    print(ans[:500])
    print("...")
    print("Lý do đánh giá:", it.get('ly_do_danh_gia'))
