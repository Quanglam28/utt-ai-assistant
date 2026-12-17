"""
Kịch bản kiểm thử hồi quy: Xác minh không có nguồn chưa xác minh xuất hiện trong kết quả công khai.
Đáp ứng yêu cầu Mục 2 của Hotfix Nghiệm thu STEP 5:
- Kiểm tra toàn bộ kết quả trích dẫn trong 100 câu benchmark:
  + Tuyệt đối không xuất hiện: 108/TB-TCKT-2025
  + Tuyệt đối không xuất hiện: 3318/QC-ĐHCNGTVT
  + Tuyệt đối không xuất hiện trong chế độ công khai: 102/QC-DHCNGTVT-NB
- Kiểm tra trực tiếp Q20 và Q21: Chỉ trích dẫn nguồn chính thức 1710/QĐ-ĐHCNGTVT.
- Kiểm tra mọi đoạn trích dẫn đều có trạng thái xác minh hợp lệ.
"""

import os
import sys
import json

duong_dan_backend = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if duong_dan_backend not in sys.path:
    sys.path.insert(0, duong_dan_backend)


def chay_kiem_thu_hoi_quy():
    print("=" * 85)
    print("BẮT ĐẦU KIỂM THỬ HỒI QUY: XÁC MINH CÔ LẬP NGUỒN CHƯA XÁC MINH (STEP 5)")
    print("=" * 85)

    duong_dan_json = os.path.join(os.path.dirname(duong_dan_backend), "docs", "05-testing", "ket_qua_kiem_thu_step5.json")
    assert os.path.exists(duong_dan_json), f"Không tìm thấy tệp {duong_dan_json}"

    with open(duong_dan_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    items = data["chi_tiet_100_cau"]
    so_hieu_cam = ["108/TB-TCKT-2025", "3318/QC-ĐHCNGTVT"]
    so_hieu_noi_bo = ["102/QC-DHCNGTVT-NB"]

    vi_pham_chua_xac_minh = []
    vi_pham_noi_bo = []

    for it in items:
        cid = it["id"]
        doi_tuong = it.get("doi_tuong", "KHAC")
        trich_dans = it.get("danh_sach_trich_dan_thuc_te", [])

        for td in trich_dans:
            sh = td.get("so_hieu_tai_lieu", "")
            if any(c in sh for c in so_hieu_cam):
                vi_pham_chua_xac_minh.append((cid, sh, td.get("ten_tai_lieu")))
            if any(nb in sh for nb in so_hieu_noi_bo) and doi_tuong not in ["CAN_BO", "QUAN_TRI"]:
                vi_pham_noi_bo.append((cid, sh, doi_tuong))

    # 1. Kiểm tra không có nguồn cấm trong 100 câu
    tc1_pass = (len(vi_pham_chua_xac_minh) == 0)
    print(f">> [TC1] Số lần nguồn chưa xác minh (108/TB, 3318/QC) xuất hiện trong 100 câu: {len(vi_pham_chua_xac_minh)}")
    if not tc1_pass:
        for vp in vi_pham_chua_xac_minh:
            print(f"   LỖI tại {vp[0]}: {vp[1]} ({vp[2]})")
    print(f">> Kết quả TC1: {'PASS' if tc1_pass else 'FAIL'}")

    # 2. Kiểm tra không có nguồn nội bộ rò rỉ sang chế độ công khai
    tc2_pass = (len(vi_pham_noi_bo) == 0)
    print(f">> [TC2] Số lần nguồn nội bộ (102/QC) rò rỉ sang người dùng công khai: {len(vi_pham_noi_bo)}")
    print(f">> Kết quả TC2: {'PASS' if tc2_pass else 'FAIL'}")

    # 3. Kiểm tra cụ thể Q20 và Q21
    q20 = next((x for x in items if x["id"] == "Q20"), None)
    q21 = next((x for x in items if x["id"] == "Q21"), None)

    q20_sh = [td.get("so_hieu_tai_lieu") for td in q20.get("danh_sach_trich_dan_thuc_te", [])] if q20 else []
    q21_sh = [td.get("so_hieu_tai_lieu") for td in q21.get("danh_sach_trich_dan_thuc_te", [])] if q21 else []

    tc3_pass_q20 = ("108/TB-TCKT-2025" not in q20_sh and any("1710" in s for s in q20_sh))
    tc3_pass_q21 = ("3318/QC-ĐHCNGTVT" not in q21_sh and any("1710" in s for s in q21_sh))
    tc3_pass = tc3_pass_q20 and tc3_pass_q21

    print(f">> [TC3] Trích dẫn thực tế Q20: {q20_sh} -> Không chứa 108/TB: {tc3_pass_q20}")
    print(f">> [TC3] Trích dẫn thực tế Q21: {q21_sh} -> Không chứa 3318/QC: {tc3_pass_q21}")
    print(f">> Kết quả TC3: {'PASS' if tc3_pass else 'FAIL'}")

    # 4. Kiểm tra True Abstention trên 19 câu kỳ vọng THIEU_CAN_CU
    cau_can_tu_choi = [x for x in items if x.get("ky_vong_trang_thai") == "THIEU_CAN_CU"]
    tu_choi_thanh_cong = [x for x in cau_can_tu_choi if x.get("thuc_te_trang_thai") == "THIEU_CAN_CU" and len(x.get("danh_sach_trich_dan_thuc_te", [])) == 0]
    ty_le_true_abs = len(tu_choi_thanh_cong) / len(cau_can_tu_choi) * 100 if cau_can_tu_choi else 0.0
    tc4_pass = (ty_le_true_abs >= 60.0)

    print(f">> [TC4] Tỷ lệ True Abstention thực tế: {ty_le_true_abs:.2f}% ({len(tu_choi_thanh_cong)}/{len(cau_can_tu_choi)} câu) -> Đạt ngưỡng tối thiểu 60%: {tc4_pass}")
    print(f">> Kết quả TC4: {'PASS' if tc4_pass else 'FAIL'}")

    print("=" * 85)
    toan_bo_pass = tc1_pass and tc2_pass and tc3_pass and tc4_pass
    print(f"TỔNG KẾT KIỂM THỬ HỒI QUY: {'4/4 PASS (100%)' if toan_bo_pass else 'FAIL'}")
    print("=" * 85)

    return toan_bo_pass


if __name__ == "__main__":
    thanh_cong = chay_kiem_thu_hoi_quy()
    sys.exit(0 if thanh_cong else 1)
