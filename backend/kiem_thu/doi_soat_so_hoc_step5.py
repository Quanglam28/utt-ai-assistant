# -*- coding: utf-8 -*-
"""
Script đối soát số học độc lập cho kết quả kiểm thử STEP 5.
Đọc trực tiếp docs/05-testing/ket_qua_kiem_thu_step5.json và kiểm tra tính nhất quán số học.
"""

import json
from pathlib import Path

def doi_soat():
    duong_dan_json = Path(__file__).resolve().parent.parent.parent / "docs" / "05-testing" / "ket_qua_kiem_thu_step5.json"
    if not duong_dan_json.exists():
        print(f"[LỖI] Không tìm thấy file: {duong_dan_json}")
        return False

    with open(duong_dan_json, "r", encoding="utf-8") as f:
        du_lieu = json.load(f)

    danh_sach = du_lieu.get("chi_tiet_100_cau", [])
    tong_so = len(danh_sach)
    print(f"Tổng số bản ghi kiểm thử: {tong_so}")

    nhom_stats = {}
    tong_dung_nd = 0
    tong_dung_tc = 0
    tong_tu_choi_dung = 0
    tong_tu_choi_ky_vong = 0
    tong_tu_choi_nham = 0
    tong_pass_chung = 0
    
    rag_cau_hoi = 0
    rag_dung_nd = 0
    rag_dung_tc = 0

    api_cau_hoi = 0
    api_pass = 0

    for item in danh_sach:
        nhom = item.get("nhom", "KHAC")
        if nhom not in nhom_stats:
            nhom_stats[nhom] = {
                "tong": 0, "dung_nd": 0, "dung_tc": 0, "tu_choi_dung": 0, "tu_choi_ky_vong": 0, "pass": 0
            }
        
        nhom_stats[nhom]["tong"] += 1
        
        dung_nd = (item.get("danh_gia_noi_dung") is True)
        dung_tc = (item.get("danh_gia_trich_dan") is True)
        tu_choi_pass = (item.get("danh_gia_tu_choi") is True)
        ky_vong_tu_choi = (item.get("ky_vong_trang_thai") == "THIEU_CAN_CU")
        pass_item = (item.get("danh_gia_chung") == "PASS")

        if pass_item:
            tong_pass_chung += 1
            nhom_stats[nhom]["pass"] += 1

        if dung_nd:
            tong_dung_nd += 1
            nhom_stats[nhom]["dung_nd"] += 1

        if dung_tc:
            tong_dung_tc += 1
            nhom_stats[nhom]["dung_tc"] += 1

        if ky_vong_tu_choi:
            tong_tu_choi_ky_vong += 1
            nhom_stats[nhom]["tu_choi_ky_vong"] += 1
            if tu_choi_pass:
                tong_tu_choi_dung += 1
                nhom_stats[nhom]["tu_choi_dung"] += 1
        else:
            if item.get("thuc_te_trang_thai") == "THIEU_CAN_CU":
                tong_tu_choi_nham += 1

        if nhom == "BAO_MAT_API":
            api_cau_hoi += 1
            if pass_item:
                api_pass += 1
        else:
            if not ky_vong_tu_choi:
                rag_cau_hoi += 1
                if dung_nd:
                    rag_dung_nd += 1
                if dung_tc:
                    rag_dung_tc += 1

    print("\n--- BẢNG PHÂN RÃ THEO NHÓM Ý ĐỊNH (TÍNH TỪ 100 BẢN GHI) ---")
    print(f"{'Nhóm ý định':<20} | {'Tổng':<5} | {'Đúng ND':<8} | {'Trích dẫn':<10} | {'Từ chối':<8} | {'PASS':<5}")
    print("-" * 65)
    for nhom, st in sorted(nhom_stats.items()):
        print(f"{nhom:<20} | {st['tong']:<5} | {st['dung_nd']:<8} | {st['dung_tc']:<10} | {st['tu_choi_dung']:<8} | {st['pass']:<5}")
    print("-" * 65)
    print(f"{'TỔNG CỘNG':<20} | {tong_so:<5} | {tong_dung_nd:<8} | {tong_dung_tc:<10} | {tong_tu_choi_dung:<8} | {tong_pass_chung:<5}")

    print("\n--- 4 PHÉP ĐO ĐỘC LẬP THEO QUY CHUẨN ---")
    print(f"1. Factual Accuracy (trên {rag_cau_hoi} câu RAG cần trả lời): {rag_dung_nd}/{rag_cau_hoi} = {rag_dung_nd/rag_cau_hoi*100:.2f}%")
    print(f"2. Citation Faithfulness (trên {rag_cau_hoi} câu RAG cần trả lời): {rag_dung_tc}/{rag_cau_hoi} = {rag_dung_tc/rag_cau_hoi*100:.2f}%")
    print(f"3. True Abstention (trên {tong_tu_choi_ky_vong} câu kỳ vọng thiếu căn cứ): {tong_tu_choi_dung}/{tong_tu_choi_ky_vong} = {tong_tu_choi_dung/tong_tu_choi_ky_vong*100:.2f}%")
    print(f"   False Abstention (từ chối nhầm): {tong_tu_choi_nham} ca")
    print(f"4. API Security & RBAC (trên {api_cau_hoi} ca kiểm thử API): {api_pass}/{api_cau_hoi} = {api_pass/api_cau_hoi*100:.2f}%")
    print(f"\nTổng tỷ lệ PASS chung: {tong_pass_chung}/{tong_so} = {tong_pass_chung/tong_so*100:.2f}%")

    # Đối soát với metadata phep_do_tach_bach
    phep_do = du_lieu.get("phep_do_tach_bach", {})
    khop = True
    if phep_do.get("so_cau_rag_can_tra_loi") != rag_cau_hoi:
        print(f"[LỆCH] so_cau_rag_can_tra_loi ({phep_do.get('so_cau_rag_can_tra_loi')}) != {rag_cau_hoi}")
        khop = False
    if phep_do.get("dung_noi_dung_factual_count") != rag_dung_nd:
        print(f"[LỆCH] dung_noi_dung_factual_count ({phep_do.get('dung_noi_dung_factual_count')}) != {rag_dung_nd}")
        khop = False
    if phep_do.get("trich_dan_chinh_xac_count") != rag_dung_tc:
        print(f"[LỆCH] trich_dan_chinh_xac_count ({phep_do.get('trich_dan_chinh_xac_count')}) != {rag_dung_tc}")
        khop = False
    if phep_do.get("tu_choi_dung_true_abstention_count") != tong_tu_choi_dung:
        print(f"[LỆCH] tu_choi_dung_true_abstention_count ({phep_do.get('tu_choi_dung_true_abstention_count')}) != {tong_tu_choi_dung}")
        khop = False
    if phep_do.get("tong_pass_chung") != tong_pass_chung:
        print(f"[LỆCH] tong_pass_chung ({phep_do.get('tong_pass_chung')}) != {tong_pass_chung}")
        khop = False

    # Đối soát phân rã 6 nhóm
    phan_ra = du_lieu.get("phan_ra_6_nhom", {})
    for nhom, st in nhom_stats.items():
        pr_nhom = phan_ra.get(nhom, {})
        if pr_nhom.get("tong") != st["tong"] or pr_nhom.get("pass_chung") != st["pass"]:
            print(f"[LỆCH] Phân rã nhóm {nhom}: JSON ({pr_nhom}) != Thống kê ({st})")
            khop = False

    if khop:
        print("\n>> KẾT LUẬN: ĐỐI SOÁT SỐ HỌC 100% NHẤT QUÁN GIỮA TỪNG BẢN GHI VÀ METADATA TỔNG HỢP!")
        return True
    else:
        print("\n>> KẾT LUẬN: CÓ SAI LỆCH SỐ HỌC CẦN SỬA!")
        return False

if __name__ == "__main__":
    doi_soat()
