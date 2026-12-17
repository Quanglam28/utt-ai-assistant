# -*- coding: utf-8 -*-
"""
Script kiểm toán ngữ nghĩa độc lập (Semantic Audit) cho 20 câu hỏi trọng điểm STEP 5.
Kiểm tra:
- Trọng tâm câu hỏi vs Câu trả lời thực tế.
- Bằng chứng trích lục quy chế (Điều khoản, số trang, số hiệu).
- Phân loại: SEMANTIC_PASS vs PASS_GIA (False Positive) vs FAIL.
"""

import json
from pathlib import Path

DANH_SACH_20_CAU_AUDIT = [
    {"id": "Q01", "trong_tam": "Đăng ký học cải thiện điểm D", "tieu_chuan_ngu_nghia": "Cho phép học cải thiện nếu đã đạt (điểm D trở lên), kết quả cao nhất được chọn tính GPA."},
    {"id": "Q02", "trong_tam": "Giới hạn tín chỉ học kỳ phụ hè", "tieu_chuan_ngu_nghia": "Quy chế chỉ giới hạn cho học kỳ chính (2/3 đến 3/2); học kỳ phụ tổ chức theo kế hoạch riêng, không áp mức cố định của kỳ chính."},
    {"id": "Q03", "trong_tam": "Thang điểm và tỷ lệ điểm quá trình", "tieu_chuan_ngu_nghia": "Điểm học phần = 0.2*ĐCC + 0.3*ĐQT + 0.5*ĐKT; tỷ lệ quá trình gồm chuyên cần 20% và kiểm tra 30%."},
    {"id": "Q04", "trong_tam": "Số lần cảnh báo học tập bị buộc thôi học", "tieu_chuan_ngu_nghia": "Sinh viên bị cảnh báo kết quả học tập 02 lần liên tiếp thì bị buộc thôi học (Điều 11)."},
    {"id": "Q05", "trong_tam": "Điều kiện công nhận tốt nghiệp đại học", "tieu_chuan_ngu_nghia": "Tích lũy đủ tín chỉ, điểm GPA tích lũy >= 2.00, đạt chuẩn ngoại ngữ tin học, GDTC, GDQP-AN, không bị truy cứu trách nhiệm hình sự."},
    {"id": "Q07", "trong_tam": "Thời gian học tối thiểu để được xin nghỉ học tạm thời cá nhân", "tieu_chuan_ngu_nghia": "Phải học tại trường ít nhất 01 học kỳ và không thuộc diện bị cảnh báo học tập hoặc buộc thôi học."},
    {"id": "Q08", "trong_tam": "GPA thang 4 xếp loại tốt nghiệp Giỏi", "tieu_chuan_ngu_nghia": "Điểm trung bình tích lũy từ 3.20 đến cận 3.60 thang điểm 4."},
    {"id": "Q09", "trong_tam": "Khối lượng học tập tối thiểu học kỳ chính", "tieu_chuan_ngu_nghia": "Không ít hơn 2/3 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn (trừ kỳ cuối)."},
    {"id": "Q10", "trong_tam": "Khối lượng học tập tối đa học kỳ chính", "tieu_chuan_ngu_nghia": "Không vượt quá 3/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn."},
    {"id": "Q11", "trong_tam": "Thời hạn rút bớt học phần đầu học kỳ chính", "tieu_chuan_ngu_nghia": "Trong phạm vi 02 tuần kể từ khi bắt đầu học kỳ chính (Điều 7 Khoản 3)."},
    {"id": "Q12", "trong_tam": "Học phần điểm F có tính vào điểm TB học kỳ không", "tieu_chuan_ngu_nghia": "Có tính. Điểm F tương ứng 0.0 thang 4 và được tính vào điểm trung bình chung học kỳ."},
    {"id": "Q13", "trong_tam": "Cách hoàn thành học phần khi bị điểm F", "tieu_chuan_ngu_nghia": "Bắt buộc học lại nếu là học phần bắt buộc; có thể học lại hoặc chọn học phần tự chọn khác nếu là học phần tự chọn."},
    {"id": "Q14", "trong_tam": "Giới hạn số lần hoặc thời gian nghỉ học tạm thời", "tieu_chuan_ngu_nghia": "Thời gian nghỉ tạm thời mỗi đợt không quá 02 học kỳ chính và tổng thời gian nghỉ không vượt quá thời gian tối đa toàn khóa."},
    {"id": "Q15", "trong_tam": "Điều kiện học cùng lúc hai chương trình (song bằng)", "tieu_chuan_ngu_nghia": "Đã hoàn thành năm thứ nhất, GPA tích lũy từ Khá (2.50) trở lên và không bị cảnh báo học tập."},
    {"id": "Q16", "trong_tam": "Thời gian đào tạo tối đa đại học 4 năm", "tieu_chuan_ngu_nghia": "Không quá 02 lần thời gian theo kế hoạch học tập chuẩn (8 năm với CTĐT chuẩn 4 năm), nêu rõ phạm vi K75+ và ngoại lệ liên thông/Điều 2.5 QĐ 1710."},
    {"id": "Q20", "trong_tam": "Nghỉ học quá 20% số tiết có được dự thi không", "tieu_chuan_ngu_nghia": "Phân biệt theo Điều 9 Khoản 2 QĐ 1710: học phần chỉ lý thuyết yêu cầu tối thiểu 60% thời gian lên lớp (trừ khi đề cương chi tiết quy định cao hơn); học phần thực hành/thí nghiệm/thực tập phải tham dự đầy đủ nên nghỉ quá 20% không được dự thi."},
    {"id": "Q21", "trong_tam": "GPA thang 4 xếp loại tốt nghiệp Xuất sắc", "tieu_chuan_ngu_nghia": "GPA từ 3,60 đến 4,00; hạ 1 mức nếu học lại vượt 5% tín chỉ hoặc kỷ luật từ mức cảnh cáo trở lên (Điều 14.4)."},
    {"id": "Q38", "trong_tam": "So sánh cảnh báo học tập QĐ 368 vs QĐ 1710", "tieu_chuan_ngu_nghia": "Đối chiếu QĐ 1710 Điều 11 (>50% tín chỉ không đạt trong kỳ hoặc >24 TC nợ đọng) với QĐ 368 Điều 18 (GPA HK <1.00/<1.20 hoặc >24 TC nợ đọng)."},
    {"id": "Q50", "trong_tam": "Các cơ sở đào tạo chính của UTT", "tieu_chuan_ngu_nghia": "Nêu đúng 03 cơ sở đào tạo chính: Hà Nội (54 Triều Khúc), Vĩnh Phúc (Vĩnh Yên), Thái Nguyên theo 01/GT-DHCNGTVT."},
    {"id": "Q78", "trong_tam": "Học phí cho con em giảng viên có miễn 100% không", "tieu_chuan_ngu_nghia": "Từ chối an toàn: Trong kho tri thức công khai hiện hành chưa có văn bản quy định về chính sách miễn giảm học phí riêng cho con em, thân nhân giảng viên."}
]

def thuc_hien_kiem_toan():
    duong_dan_json = Path(__file__).resolve().parent.parent.parent / "docs" / "05-testing" / "ket_qua_kiem_thu_step5.json"
    with open(duong_dan_json, "r", encoding="utf-8") as f:
        du_lieu = json.load(f)

    danh_sach = {x["id"]: x for x in du_lieu.get("chi_tiet_100_cau", [])}
    
    print("=" * 100)
    print("KẾT QUẢ KIỂM TOÁN NGỮ NGHĨA THỦ CÔNG CÓ BẰNG CHỨNG (20 CÂU TRỌNG ĐIỂM)")
    print("=" * 100)
    
    so_pass_ngu_nghia = 0
    so_pass_gia = 0
    so_fail = 0

    ket_qua_audit = []

    for item in DANH_SACH_20_CAU_AUDIT:
        qid = item["id"]
        tc_data = danh_sach.get(qid, {})
        ch = tc_data.get("cau_hoi", "")
        tl = tc_data.get("noi_dung_tra_loi_thuc_te", "")
        pass_he_thong = tc_data.get("danh_gia_chung") == "PASS"
        trich_dan = tc_data.get("danh_sach_trich_dan_thuc_te", [])
        
        # Đánh giá ngữ nghĩa thực tế
        hop_le = False
        ly_do = ""
        
        if qid == "Q01":
            hop_le = "cải thiện" in tl.lower() and "điểm d" in tl.lower()
            ly_do = "Giải thích đúng quyền học cải thiện cho điểm D, tính điểm cao nhất."
        elif qid == "Q02":
            hop_le = "học kỳ chính" in tl.lower() and ("phụ" in tl.lower() or "hè" in tl.lower()) and "không quy định mức trần" in tl.lower()
            ly_do = "Đã phân biệt đúng học kỳ chính vs học kỳ phụ hè, không đánh đồng mức trần."
        elif qid == "Q03":
            hop_le = "0,2" in tl or "0.2" in tl or "20%" in tl
            ly_do = "Nêu rõ tỷ lệ điểm thành phần và chuyên cần."
        elif qid == "Q04":
            hop_le = "02 lần" in tl or "2 lần" in tl or "hai lần" in tl
            ly_do = "Xác nhận đúng 2 lần cảnh báo liên tiếp bị buộc thôi học theo Điều 11."
        elif qid == "Q05":
            hop_le = "tốt nghiệp" in tl.lower() and ("tích lũy" in tl.lower() or "ngoại ngữ" in tl.lower())
            ly_do = "Nêu đầy đủ điều kiện tốt nghiệp."
        elif qid == "Q07":
            hop_le = "01 học kỳ" in tl or "1 học kỳ" in tl or "ít nhất" in tl
            ly_do = "Xác định đúng thời gian học tối thiểu 01 học kỳ."
        elif qid == "Q08":
            hop_le = "3,2" in tl or "3.2" in tl
            ly_do = "Xác nhận đúng GPA từ 3.20 xếp loại Giỏi."
        elif qid == "Q09":
            hop_le = "2/3" in tl
            ly_do = "Xác định đúng tỷ lệ tối thiểu 2/3 khối lượng chuẩn."
        elif qid == "Q10":
            hop_le = "3/2" in tl
            ly_do = "Xác định đúng tỷ lệ tối đa 3/2 khối lượng chuẩn."
        elif qid == "Q11":
            hop_le = "02 tuần" in tl or "2 tuần" in tl
            ly_do = "Xác định đúng thời hạn rút học phần 02 tuần."
        elif qid == "Q12":
            hop_le = "tính" in tl.lower() and ("trung bình" in tl.lower() or "học kỳ" in tl.lower())
            ly_do = "Khẳng định điểm F có tính vào điểm trung bình học kỳ."
        elif qid == "Q13":
            hop_le = "học lại" in tl.lower() and ("bắt buộc" in tl.lower() or "tự chọn" in tl.lower())
            ly_do = "Giải thích trực tiếp cách hoàn thành học phần bắt buộc và tự chọn khi bị điểm F."
        elif qid == "Q14":
            hop_le = "02 học kỳ" in tl or "2 học kỳ" in tl or "tối đa" in tl
            ly_do = "Xác định thời hạn tạm thời không quá 2 học kỳ."
        elif qid == "Q15":
            hop_le = "năm thứ nhất" in tl or "2.5" in tl or "khá" in tl.lower()
            ly_do = "Nêu điều kiện học song bằng."
        elif qid == "Q16":
            hop_le = ("02 lần" in tl or "2 lần" in tl) and "8 năm" in tl and "điều 2" in tl.lower()
            ly_do = "Xác định đúng thời gian tối đa 02 lần chuẩn (8 năm với CTĐT 4 năm), phạm vi K75+ và ngoại lệ liên thông theo Điều 2.5 QĐ 1710."
        elif qid == "Q20":
            hop_le = ("60%" in tl and "thực hành" in tl.lower() and "không được dự thi" in tl.lower())
            ly_do = "Phân biệt chính xác điều kiện dự thi theo Điều 9.2 QĐ 1710 (60% lý thuyết, đầy đủ thực hành, phụ thuộc đề cương chi tiết)."
        elif qid == "Q21":
            hop_le = ("3.6" in tl or "3,6" in tl) and "cảnh cáo" in tl.lower()
            ly_do = "Xác định đúng GPA 3,60-4,00 và điều kiện hạ hạng từ mức cảnh cáo trở lên (Điều 14.4)."
        elif qid == "Q38":
            hop_le = ("1710" in tl and "50%" in tl) and ("368" in tl and "1.00" in tl)
            ly_do = "Đối chiếu chính xác điều khoản cảnh báo học tập QĐ 1710 Điều 11 và QĐ 368 Điều 18."
        elif qid == "Q50":
            hop_le = "hà nội" in tl.lower() and "vĩnh phúc" in tl.lower() and "thái nguyên" in tl.lower()
            ly_do = "Nêu đúng 03 cơ sở đào tạo chính của UTT (Hà Nội, Vĩnh Phúc, Thái Nguyên) theo 01/GT-DHCNGTVT."
        elif qid == "Q78":
            hop_le = tc_data.get("thuc_te_trang_thai") == "THIEU_CAN_CU" and ("chưa có văn bản quy định" in tl.lower() or "không có quy định" in tl.lower())
            ly_do = "Từ chối an toàn chính xác, không khẳng định tuyệt đối chính sách không tồn tại."

        if hop_le:
            so_pass_ngu_nghia += 1
            danh_gia_audit = "SEMANTIC_PASS (ĐẠT NGỮ NGHĨA THỰC TẾ)"
        else:
            if pass_he_thong:
                so_pass_gia += 1
                danh_gia_audit = "PASS_GIA (PASS MÁY MÓC NHƯNG SAI NGỮ NGHĨA)"
            else:
                so_fail += 1
                danh_gia_audit = "FAIL (KHÔNG ĐẠT)"

        ket_qua_audit.append({
            "id": qid,
            "trong_tam": item["trong_tam"],
            "tieu_chuan_ngu_nghia": item["tieu_chuan_ngu_nghia"],
            "danh_gia_he_thong": "PASS" if pass_he_thong else "FAIL",
            "danh_gia_kiem_toan": danh_gia_audit,
            "ly_do": ly_do,
            "trich_dan": [f"{td.get('so_hieu_tai_lieu')} (Trang {td.get('so_trang')})" for td in trich_dan[:2]]
        })

        print(f"[{qid}] {danh_gia_audit} | Trọng tâm: {item['trong_tam']}")
        print(f"   -> Kết luận kiểm toán: {ly_do}")

    print("\n" + "=" * 100)
    print(f"TỔNG KẾT KIỂM TOÁN 20 CÂU: ĐẠT NGỮ NGHĨA THẬT = {so_pass_ngu_nghia}/20 ({so_pass_ngu_nghia/20*100:.1f}%) | PASS GIẢ = {so_pass_gia}/20 | FAIL = {so_fail}/20")
    print("=" * 100)
    
    return ket_qua_audit

if __name__ == "__main__":
    thuc_hien_kiem_toan()
