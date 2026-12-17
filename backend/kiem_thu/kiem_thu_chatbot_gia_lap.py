"""
Kịch bản kiểm thử Chatbot hỏi đáp RAG trên bộ dữ liệu giả lập (STEP 4 - NHIỆM VỤ 3)
Kiểm tra 6 nhóm câu hỏi:
1. Câu hỏi có đáp án
2. Câu hỏi không có đáp án (Từ chối thiếu căn cứ)
3. Câu hỏi có từ viết tắt (SV, TC, CPA, ĐK, QC...)
4. Câu hỏi liên quan nhiều điều khoản (Tín chỉ tích lũy + Chuẩn ngoại ngữ)
5. Câu hỏi về phiên bản cũ (Đã HET_HIEU_LUC)
6. Câu hỏi có tài liệu mâu thuẫn (Hạn nộp học phí tuần 5 vs tuần 3)
"""

import os
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"


def kiem_thu_chatbot():
    print("\n" + "=" * 70)
    print("BAT DAU KIEM THU CHATBOT VOI 6 NHOM CAU HOI TREN DU LIEU GIA LAP")
    print("=" * 70)

    # Khởi tạo phiên
    res_phien = requests.post(f"{BASE_URL}/phien-hoi-thoai", json={"thong_tin_thiet_bi": "Kiem thu Chatbot Step 4"})
    assert res_phien.status_code == 201
    khoa_phien = res_phien.json()["khoa_phien"]

    bo_cau_hoi = [
        {
            "nhom": "1. Cau hoi co dap an",
            "cau_hoi": "Theo quy chế đào tạo 2024, sinh viên có CPA từ 3.0 trở lên được đăng ký tối đa bao nhiêu tín chỉ?",
            "ky_vong_trang_thai": "DA_TRA_LOI",
            "tu_khoa_ky_vong": ["28 tin chi", "CPA"],
            "kiem_tra_trich_dan": True
        },
        {
            "nhom": "2. Cau hoi khong co dap an",
            "cau_hoi": "Trường có mở lớp dạy bay dù lượn và lướt sóng cho sinh viên không?",
            "ky_vong_trang_thai": "THIEU_CAN_CU",
            "tu_khoa_ky_vong": ["chưa tìm thấy căn cứ"],
            "kiem_tra_trich_dan": False
        },
        {
            "nhom": "3. Cau hoi co tu viet tat (ĐK, TC, SV, CPA, QC)",
            "cau_hoi": "SV có CPA từ 3.0 thì được ĐK tối đa bao nhiêu TC theo QC 2024?",
            "ky_vong_trang_thai": "DA_TRA_LOI",
            "tu_khoa_ky_vong": ["28 tin chi"],
            "kiem_tra_trich_dan": True
        },
        {
            "nhom": "4. Cau hoi lien quan nhieu dieu khoan",
            "cau_hoi": "Chuẩn đầu ra tốt nghiệp mới yêu cầu tích lũy bao nhiêu tín chỉ và trình độ ngoại ngữ gì?",
            "ky_vong_trang_thai": "DA_TRA_LOI",
            "tu_khoa_ky_vong": ["132 tin chi", "B2", "IELTS"],
            "kiem_tra_trich_dan": True
        },
        {
            "nhom": "5. Cau hoi ve phien ban cu da het hieu luc",
            "cau_hoi": "Quy chế đào tạo 2023 cũ có còn hiệu lực không và văn bản nào thay thế?",
            "ky_vong_trang_thai": "DA_TRA_LOI",
            "tu_khoa_ky_vong": ["thay the", "101/QD-DHCNGLAC-2023", "2024"],
            "kiem_tra_trich_dan": True
        },
        {
            "nhom": "6. Cau hoi co tai lieu mau thuan (Han nop hoc phi)",
            "cau_hoi": "Hạn chót sinh viên phải hoàn thành đóng học phí học kỳ I là trước tuần thứ mấy?",
            "ky_vong_trang_thai": "DA_TRA_LOI",
            "tu_khoa_ky_vong": ["tuan thu 5", "15 thang 10"],
            "kiem_tra_trich_dan": True
        }
    ]

    ket_qua_danh_gia = []

    for item in bo_cau_hoi:
        print(f"\n--- NHÓM: {item['nhom']} ---")
        print(f"Câu hỏi: {item['cau_hoi']}")

        res = requests.post(
            f"{BASE_URL}/cau-hoi",
            json={
                "khoa_phien": khoa_phien,
                "cau_hoi": item["cau_hoi"],
                "bao_gom_thu_nghiem": True
            }
        )
        assert res.status_code == 200, f"Loi goi API: {res.text}"
        data = res.json()

        trang_thai = data["co_trang_thai"]
        cau_tl = data["noi_dung_cau_tra_loi"]
        ds_td = data["danh_sach_trich_dan"]

        print(f"Trạng thái thực tế: {trang_thai}")
        print(f"Số lượng trích dẫn: {len(ds_td)}")
        if ds_td:
            td = ds_td[0]
            print(f"Nguồn trích dẫn: {td['ten_tai_lieu']} | Trang: {td['so_trang']} | Phiên bản: {td['nhan_phien_ban']}")

        # Đánh giá
        khop_trang_thai = (trang_thai == item["ky_vong_trang_thai"])
        khop_noi_dung = any(tk.lower() in cau_tl.lower() for tk in item["tu_khoa_ky_vong"])

        trich_dan_hop_le = True
        if item["kiem_tra_trich_dan"]:
            trich_dan_hop_le = len(ds_td) > 0 and ds_td[0]["so_trang"] is not None

        dat_yeu_cau = khop_trang_thai and khop_noi_dung and trich_dan_hop_le
        ket_qua_danh_gia.append({
            "nhom": item["nhom"],
            "cau_hoi": item["cau_hoi"],
            "trang_thai": trang_thai,
            "so_trich_dan": len(ds_td),
            "trich_dan_trang": ds_td[0]["so_trang"] if ds_td else None,
            "ten_tai_lieu": ds_td[0]["ten_tai_lieu"] if ds_td else None,
            "ket_luan": "ĐẠT" if dat_yeu_cau else "KHÔNG ĐẠT"
        })

        print(f"Kết luận: {'ĐẠT' if dat_yeu_cau else 'KHÔNG ĐẠT'}")

    print("\n" + "=" * 70)
    print("BẢNG TỔNG HỢP KIỂM THỬ CHATBOT TRÊN DỮ LIỆU GIẢ LẬP:")
    print(f"{'Nhóm câu hỏi':<35} | {'Trạng thái':<15} | {'Trích dẫn':<10} | {'Kết quả'}")
    print("-" * 70)
    for r in ket_qua_danh_gia:
        td_str = f"Trang {r['trich_dan_trang']}" if r['trich_dan_trang'] else "Không"
        print(f"{r['nhom']:<35} | {r['trang_thai']:<15} | {td_str:<10} | {r['ket_luan']}")
    print("=" * 70)

    so_dat = sum(1 for r in ket_qua_danh_gia if r["ket_luan"] == "ĐẠT")
    print(f"TỔNG KẾT: {so_dat}/{len(ket_qua_danh_gia)} nhóm câu hỏi ĐẠT YÊU CẦU.")
    return ket_qua_danh_gia


if __name__ == "__main__":
    kiem_thu_chatbot()
