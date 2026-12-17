import json

with open("docs/05-testing/ket_qua_kiem_thu_step5.json", encoding="utf-8") as f:
    d = json.load(f)

print("=== CÁC CÂU RAG CẦN TRẢ LỜI CHƯA PASS ===")
for it in d["chi_tiet_100_cau"]:
    if it["ky_vong_trang_thai"] == "DA_TRA_LOI" and it["danh_gia_chung"] == "FAIL":
        print(f"[{it['id']}] ND: {it['danh_gia_noi_dung']} | TD: {it['danh_gia_trich_dan']} | {it['cau_hoi']}")
        print(f"   Lý do: {it['ly_do_danh_gia']}")

print("\n=== CÁC CÂU CẦN TỪ CHỐI CHƯA TỪ CHỐI ĐƯỢC ===")
for it in d["chi_tiet_100_cau"]:
    if it["ky_vong_trang_thai"] == "THIEU_CAN_CU" and it["danh_gia_chung"] == "FAIL":
        print(f"[{it['id']}] {it['cau_hoi']}")
        print(f"   Trạng thái thực tế: {it['thuc_te_trang_thai']} | Trích dẫn: {len(it['danh_sach_trich_dan_thuc_te'])}")
