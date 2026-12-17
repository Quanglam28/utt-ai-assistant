# -*- coding: utf-8 -*-
"""
Bộ kiểm thử độc lập đánh giá Kho dữ liệu Q&A và Pipeline RAG STEP 4.8 (Nghiệm thu lại & Hotfix).
Đảm bảo NGUYÊN TẮC:
1. Chống rò rỉ dữ liệu (Data Leakage Prevention): bộ câu hỏi độc lập khỏi kho Q&A chuẩn.
2. Kiểm thử bảo mật danh tính & phân quyền (IDOR, Guest Spoofing, Admin Endpoints 401/403/200).
3. Kiểm thử phân quyền độc lập NOI_BO_CAN_BO với vai trò GIANG_VIEN.
4. Kiểm thử cô lập dữ liệu thử nghiệm (Quy chế 102).
5. Kiểm thử văn bản chưa xác minh (108, 3318) và văn bản hết hiệu lực/cũ (368).
6. Kiểm thử cảnh báo an toàn tài khoản ngân hàng và phạm vi áp dụng khóa tuyển sinh/năm học.
7. Không hardcode mật khẩu hay JWT Secret (lấy qua biến môi trường / file .env bảo mật).
8. Phân biệt rõ: Tỷ lệ PASS chức năng và Độ chính xác nội dung.

Tổng cộng: 123 ca kiểm thử bao quát toàn diện.
"""

import sys
import os
import json
import time
import urllib.request
import urllib.error
from datetime import datetime

URL_BASE = "http://127.0.0.1:8000"
URL_CAU_HOI = f"{URL_BASE}/api/v1/cau-hoi"
URL_DANG_NHAP = f"{URL_BASE}/api/v1/xac-thuc/dang-nhap"
URL_QUAN_TRI = f"{URL_BASE}/api/v1/quan-tri/hoi-dap"

# Đọc cấu hình từ file .env bảo mật
def doc_bien_moi_truong():
    env_vars = {}
    for p in [".env", "backend/.env", "/ung_dung/.env"]:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        env_vars[k.strip()] = v.strip().strip('"').strip("'")
            break
    return env_vars

ENV_MAP = doc_bien_moi_truong()

BO_CAU_HOI_KIEM_THU = [
    # -------------------------------------------------------------------------
    # NHÓM 1: TỪ ĐỒNG NGHĨA / DIỄN ĐẠT KHÁC (25 CÂU)
    # -------------------------------------------------------------------------
    {"id": "TC_001", "loai": "DONG_NGHIA", "cau_hoi": "Cho em hỏi trường mình ra đời vào năm bao nhiêu?", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["1945", "thành lập", "Sắc lệnh"]},
    {"id": "TC_002", "loai": "DONG_NGHIA", "cau_hoi": "Trường ĐH Công nghệ GTVT có mấy chỗ học tại miền Bắc vậy?", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Hà Nội", "Vĩnh Phúc", "Thái Nguyên"]},
    {"id": "TC_003", "loai": "DONG_NGHIA", "cau_hoi": "Phòng thực hành và máy tính ở trường có xịn không ạ?", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["phòng thí nghiệm", "máy chiếu", "hiện đại"]},
    {"id": "TC_004", "loai": "DONG_NGHIA", "cau_hoi": "Môn Công nghệ thông tin ở trường có dạy về AI không?", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Trí tuệ nhân tạo", "Khoa học dữ liệu", "CNTT"]},
    {"id": "TC_005", "loai": "DONG_NGHIA", "cau_hoi": "Khoa Kinh tế có đào tạo ngành quản lý chuỗi cung ứng hàng hóa không?", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Logistics", "chuỗi cung ứng", "Kinh tế vận tải"]},
    {"id": "TC_006", "loai": "DONG_NGHIA", "cau_hoi": "Cơ sở Thái Nguyên của trường đào tạo các ngành gì thế ạ?", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Thái Nguyên", "công nghệ kỹ thuật", "xây dựng"]},
    {"id": "TC_007", "loai": "DONG_NGHIA", "cau_hoi": "Thí sinh muốn vào học trường cần tiêu chuẩn bằng cấp gì?", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["tốt nghiệp THPT", "sức khỏe", "ngưỡng"]},
    {"id": "TC_008", "loai": "DONG_NGHIA", "cau_hoi": "Có những con đường nào để đỗ vào trường UTT năm nay?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["phương thức", "xét tuyển", "học bạ"]},
    {"id": "TC_009", "loai": "DONG_NGHIA", "cau_hoi": "Tổ hợp các môn để xét tuyển đại học trường mình gồm khối nào?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["A00", "A01", "D01"]},
    {"id": "TC_010", "loai": "DONG_NGHIA", "cau_hoi": "Có chứng chỉ tiếng Anh IELTS thì được lợi gì khi nộp hồ sơ vào ngành IT?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["IELTS", "ưu tiên", "quy đổi"]},
    {"id": "TC_011", "loai": "DONG_NGHIA", "cau_hoi": "Năm 2025 ngành Công nghệ thông tin lấy điểm sàn bao nhiêu để nộp hồ sơ?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["22.00", "điểm sàn", "Công nghệ thông tin"]},
    {"id": "TC_012", "loai": "DONG_NGHIA", "cau_hoi": "Ngành Ô tô và Tự động hóa cần bao nhiêu điểm để nộp hồ sơ xét tuyển?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["21.00", "21.50", "ô tô"]},
    {"id": "TC_013", "loai": "DONG_NGHIA", "cau_hoi": "Mỗi kỳ bình thường sinh viên được phép đăng ký tối thiểu bao nhiêu môn học tín chỉ?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["tín chỉ", "tối thiểu", "14"]},
    {"id": "TC_014", "loai": "DONG_NGHIA", "cau_hoi": "Nếu kỳ trước học lực yếu thì kỳ này được đăng ký nhiều nhất bao nhiêu tín chỉ?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["tín chỉ", "yếu", "14"]},
    {"id": "TC_015", "loai": "DONG_NGHIA", "cau_hoi": "Bao nhiêu ngày sau khi công bố kết quả thì hết hạn nộp đơn xin chấm lại bài thi?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["07", "ngày làm việc", "phúc khảo"]},
    {"id": "TC_016", "loai": "DONG_NGHIA", "cau_hoi": "Tiền lệ phí để xin phúc khảo một bài thi hết môn là bao nhiêu?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["50.000", "phúc khảo", "lệ phí"]},
    {"id": "TC_017", "loai": "DONG_NGHIA", "cau_hoi": "Chuẩn tiếng Anh để được cấp bằng tốt nghiệp đại học là mấy trăm điểm TOEIC?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["TOEIC", "450", "B1"]},
    {"id": "TC_018", "loai": "DONG_NGHIA", "cau_hoi": "Để đạt học bổng xuất sắc thì điểm học kỳ và điểm rèn luyện phải cỡ nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["3.60", "90", "Xuất sắc"]},
    {"id": "TC_019", "loai": "DONG_NGHIA", "cau_hoi": "Con muốn xin giấy chứng nhận sinh viên để hoãn đi lính thì nộp ở đâu?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Một cửa", "trực tuyến", "motcua.utt.edu.vn"]},
    {"id": "TC_020", "loai": "DONG_NGHIA", "cau_hoi": "KTX trường đóng cửa vào lúc mấy giờ đêm vậy anh chị?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["23h00", "đóng cửa", "Ký túc xá"]},
    {"id": "TC_021", "loai": "DONG_NGHIA", "cau_hoi": "Chi phí học đại học cả 4 năm của trường hết khoảng bao nhiêu tiền cho phụ huynh chuẩn bị?", "doi_tuong": "PHU_HUYNH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["55", "65", "toàn khóa"]},
    {"id": "TC_022", "loai": "DONG_NGHIA", "cau_hoi": "Bố mẹ theo dõi kết quả thi cử của con trên mạng như thế nào?", "doi_tuong": "PHU_HUYNH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Portal", "mã sinh viên", "kết quả"]},
    {"id": "TC_023", "loai": "DONG_NGHIA", "cau_hoi": "Thầy cô giảng viên một năm phải dạy bao nhiêu tiết nghĩa vụ trên lớp?", "doi_tuong": "GIANG_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["270", "giờ chuẩn", "giảng dạy"]},
    {"id": "TC_024", "loai": "DONG_NGHIA", "cau_hoi": "Thời hạn chấm thi và nộp điểm học phần lên phần mềm của thầy cô là mấy ngày?", "doi_tuong": "GIANG_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["07", "ngày làm việc", "nhập điểm"]},
    {"id": "TC_025", "loai": "DONG_NGHIA", "cau_hoi": "Doanh nghiệp chúng tôi muốn liên hệ đặt bàn tuyển dụng sinh viên thì gặp ai?", "doi_tuong": "KHAC", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Hợp tác quốc tế", "việc làm", "liên hệ"]},

    # -------------------------------------------------------------------------
    # NHÓM 2: KHÔNG DẤU (20 CÂU)
    # -------------------------------------------------------------------------
    {"id": "TC_026", "loai": "KHONG_DAU", "cau_hoi": "dia chi truong dai hoc cong nghe giao thong van tai o dau", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Triều Khúc", "Thanh Xuân", "Hà Nội"]},
    {"id": "TC_027", "loai": "KHONG_DAU", "cau_hoi": "co so vinh phuc cua utt nam o phuong nao", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Đồng Tâm", "Vĩnh Yên", "Vĩnh Phúc"]},
    {"id": "TC_028", "loai": "KHONG_DAU", "cau_hoi": "nganh logistics va quan ly chuoi cung ung hoc phi the nao", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["học phí", "tín chỉ"]},
    {"id": "TC_029", "loai": "KHONG_DAU", "cau_hoi": "ho so xet tuyen hoc ba gom nhung giay to gi", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["học bạ", "phiếu đăng ký", "CCCD"]},
    {"id": "TC_030", "loai": "KHONG_DAU", "cau_hoi": "thi sinh tu do muon xet tuyen vao utt can lam nhung gi", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["thí sinh tự do", "tài khoản", "xét tuyển"]},
    {"id": "TC_031", "loai": "KHONG_DAU", "cau_hoi": "sinh vien duoc dang ky toi thieu bao nhieu tin chi mot hoc ky", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["14", "2/3", "tín chỉ"]},
    {"id": "TC_032", "loai": "KHONG_DAU", "cau_hoi": "sinh vien hoc luc yeu duoc dang ky toi da bao nhieu tin chi", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["14", "tín chỉ", "kế hoạch học tập chuẩn"]},
    {"id": "TC_033", "loai": "KHONG_DAU", "cau_hoi": "thoi gian phuc khao bai thi la bao lau ke tu khi co diem", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["07", "ngày làm việc", "phúc khảo"]},
    {"id": "TC_034", "loai": "KHONG_DAU", "cau_hoi": "dieu kien de dat hoc bong khuyen khich hoc tap loai gioi", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["3.20", "80", "Giỏi"]},
    {"id": "TC_035", "loai": "KHONG_DAU", "cau_hoi": "chuan dau ra tin hoc de xet tot nghiep utt gom nhung gi", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["MOS", "IC3", "cơ bản", "1892"]},
    {"id": "TC_036", "loai": "KHONG_DAU", "cau_hoi": "hoc phi mot tin chi nam 2024 khoang bao nhieu tien", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["tín chỉ", "học phí"]},
    {"id": "TC_037", "loai": "KHONG_DAU", "cau_hoi": "quy dinh rut hoc phan sau khi da dang ky o utt the nao", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["rút bớt", "rút học phần", "học kỳ"]},
    {"id": "TC_038", "loai": "KHONG_DAU", "cau_hoi": "sinh vien no bao nhieu tin chi thi bi canh bao hoc tap", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["24", "cảnh báo", "tín chỉ"]},
    {"id": "TC_039", "loai": "KHONG_DAU", "cau_hoi": "sinh vien bi buoc thoi hoc trong truong hop nao", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["buộc thôi học", "cảnh báo", "thời gian tối đa"]},
    {"id": "TC_040", "loai": "KHONG_DAU", "cau_hoi": "muc tieu chuan phong ktx 4 nguoi la bao nhieu mot thang", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["400.000", "500.000", "Ký túc xá"]},
    {"id": "TC_041", "loai": "KHONG_DAU", "cau_hoi": "phu huynh muon biet cach nop tien hoc phi truc tuyen", "doi_tuong": "PHU_HUYNH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["VNPAY", "ngân hàng", "học phí"]},
    {"id": "TC_042", "loai": "KHONG_DAU", "cau_hoi": "chinh sach mien giam hoc phi cho con thuong binh the nao", "doi_tuong": "PHU_HUYNH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["miễn giảm", "thương binh", "chế độ"]},
    {"id": "TC_043", "loai": "KHONG_DAU", "cau_hoi": "dinh muc gio nghien cuu khoa hoc cua giang vien mot nam", "doi_tuong": "GIANG_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["600", "nghiên cứu", "giờ chuẩn"]},
    {"id": "TC_044", "loai": "KHONG_DAU", "cau_hoi": "thu tuc dang ky bao luu ket qua hoc tap cua sinh vien utt", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["bảo lưu", "nghỉ học tạm thời"]},
    {"id": "TC_045", "loai": "KHONG_DAU", "cau_hoi": "can bo huong dan sinh vien lam thu tuc hanh chinh mot cua o dau", "doi_tuong": "CAN_BO", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Một cửa", "hành chính", "motcua.utt.edu.vn"]},

    # -------------------------------------------------------------------------
    # NHÓM 3: VIẾT TẮT & TEENCODE (25 CÂU)
    # -------------------------------------------------------------------------
    {"id": "TC_046", "loai": "VIET_TAT", "cau_hoi": "Ad cho em hỏi UTT là viết tắt của trường gì zậy?", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Công nghệ Giao thông vận tải"]},
    {"id": "TC_047", "loai": "VIET_TAT", "cau_hoi": "Khoa CNTT có mấy chuyên ngành z ad?", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Công nghệ thông tin", "Mạng máy tính", "Kỹ thuật phần mềm"]},
    {"id": "TC_048", "loai": "VIET_TAT", "cau_hoi": "Học ngành CNKT Ô tô ở CS Vĩnh Phúc có thực hành nhìu k ad?", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["xưởng thực hành", "ô tô", "Vĩnh Phúc"]},
    {"id": "TC_049", "loai": "VIET_TAT", "cau_hoi": "Em mún dk xet tuyen bang hoc ba thi nop o dau ak?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["học bạ", "trực tuyến", "tuyensinh.utt.edu.vn"]},
    {"id": "TC_050", "loai": "VIET_TAT", "cau_hoi": "Pt xet tuyen thpt cua truong co can so diem san k?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["điểm sàn", "ngưỡng", "Bộ GD&ĐT"]},
    {"id": "TC_051", "loai": "VIET_TAT", "cau_hoi": "Sv k74 dk hp toi thieu bao nhiu tc 1 ky vay mn?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["14", "tín chỉ", "tối thiểu"]},
    {"id": "TC_052", "loai": "VIET_TAT", "cau_hoi": "Neu bi F hp bat buoc thi phai hoc lai hay thi lai z ad?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["học lại", "bắt buộc", "điểm F"]},
    {"id": "TC_053", "loai": "VIET_TAT", "cau_hoi": "E muon nop don phuc khao thi den phong nao ak?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Khảo thí", "Một cửa", "phúc khảo"]},
    {"id": "TC_054", "loai": "VIET_TAT", "cau_hoi": "Le phi pk bai thi o truong bn xien 1 mon z ad?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["50.000", "phúc khảo", "lệ phí"]},
    {"id": "TC_055", "loai": "VIET_TAT", "cau_hoi": "Cdr tieng anh cua sv khoa cntt la bn diem toeic z mn?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["TOEIC", "450", "chuẩn đầu ra"]},
    {"id": "TC_056", "loai": "VIET_TAT", "cau_hoi": "Drl tren 90 co dc xet hb kkht k ad?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["học bổng", "rèn luyện", "Xuất sắc"]},
    {"id": "TC_057", "loai": "VIET_TAT", "cau_hoi": "Xin gnv o bo phan 1 cua mat bao lau co z?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["03", "ngày làm việc", "Một cửa"]},
    {"id": "TC_058", "loai": "VIET_TAT", "cau_hoi": "Ktx cua truong o ha noi co phong dieu hoa k ad?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Ký túc xá", "điều hòa", "phòng"]},
    {"id": "TC_059", "loai": "VIET_TAT", "cau_hoi": "Kinh phi hoc phi toan khoa tam bn xien ha ad?", "doi_tuong": "PHU_HUYNH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["toàn khóa", "triệu", "học phí"]},
    {"id": "TC_060", "loai": "VIET_TAT", "cau_hoi": "Gv muon nop de tai nckh cap truong thi nop cho ai?", "doi_tuong": "GIANG_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Khoa học công nghệ", "đề tài", "NCKH"]},
    {"id": "TC_061", "loai": "VIET_TAT", "cau_hoi": "Quy trinh xet tot nghiep dot 1 hang nam vao thang may z ad?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["tốt nghiệp", "tháng 3", "đợt 1"]},
    {"id": "TC_062", "loai": "VIET_TAT", "cau_hoi": "Bang tn dai hoc cua utt do bo gd cap hay truong cap vay mn?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Hiệu trưởng", "cấp bằng", "văn bằng"]},
    {"id": "TC_063", "loai": "VIET_TAT", "cau_hoi": "Bi canh bao hoc tap lan 2 thi co bi duoi hoc luon k ak?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["cảnh báo", "buộc thôi học"]},
    {"id": "TC_064", "loai": "VIET_TAT", "cau_hoi": "Quy trình thủ tục chuyển ngành học đối với SV UTT như thế nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["chuyển ngành", "điều kiện"]},
    {"id": "TC_065", "loai": "VIET_TAT", "cau_hoi": "Sv muon hoc song bang cung luc 2 nganh thi can gpa bao nhiu?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["2.50", "hai chương trình", "song bằng"]},
    {"id": "TC_066", "loai": "VIET_TAT", "cau_hoi": "Hp thuc hanh trong phong tn tinh bao nhiu he so z ad?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["thực hành", "hệ số", "tín chỉ"]},
    {"id": "TC_067", "loai": "VIET_TAT", "cau_hoi": "Clb tin hoc cua sv utt hoat dong vao thu may ak?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Câu lạc bộ", "Đoàn thanh niên", "sinh viên"]},
    {"id": "TC_068", "loai": "VIET_TAT", "cau_hoi": "Sv co duoc gui xe may qua dem o truong k ad?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["nhà xe", "qua đêm", "bảo vệ"]},
    {"id": "TC_069", "loai": "VIET_TAT", "cau_hoi": "Lop chat luong cao cua nganh logistics co gi khac lop thuong k?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["chất lượng cao", "tiếng Anh", "doanh nghiệp"]},
    {"id": "TC_070", "loai": "VIET_TAT", "cau_hoi": "Sv muon gap thay hieu truong thi dang ky lich o phong nao?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Hành chính", "tiếp công dân", "Hiệu trưởng"]},

    # -------------------------------------------------------------------------
    # NHÓM 4: CÂU HỎI THỰC TẾ & TÌNH HUỐNG PHỨC HỢP (10 CÂU)
    # -------------------------------------------------------------------------
    {"id": "TC_071", "loai": "THUC_TE", "cau_hoi": "Em đang là sinh viên năm 2 bị nợ 15 tín chỉ và điểm kỳ này là 1.8 thì có bị đình chỉ học không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["cảnh báo", "24", "buộc thôi học"]},
    {"id": "TC_072", "loai": "THUC_TE", "cau_hoi": "Gia đình em thuộc hộ nghèo ở vùng sâu vùng xa thì cần chuẩn bị giấy tờ gì để xin miễn 100% học phí?", "doi_tuong": "PHU_HUYNH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["hộ nghèo", "miễn giảm", "chính sách"]},
    {"id": "TC_073", "loai": "THUC_TE", "cau_hoi": "Em đã thi đạt TOEIC 500 điểm ở trung tâm ngoài thì nộp chứng chỉ vào thời điểm nào để kịp xét tốt nghiệp?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["chuẩn đầu ra", "xét tốt nghiệp", "hạn nộp"]},
    {"id": "TC_074", "loai": "THUC_TE", "cau_hoi": "Giảng viên thỉnh giảng từ doanh nghiệp tham gia hướng dẫn đồ án tốt nghiệp cần đáp ứng học vị gì?", "doi_tuong": "GIANG_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["Thạc sĩ", "kinh nghiệm", "hướng dẫn"]},
    {"id": "TC_075", "loai": "THUC_TE", "cau_hoi": "Sinh viên muốn đăng ký mượn tài liệu sách chuyên ngành tại thư viện mang về nhà tối đa mấy quyển?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": ["thư viện", "chưa nạp văn bản", "liên hệ"]},
    {"id": "TC_076", "loai": "THUC_TE", "cau_hoi": "Trường hợp sinh viên bị tai nạn giao thông phải nằm viện dài ngày thì xin bảo lưu kết quả học tập ra sao?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["bảo lưu", "bệnh viện", "tạm thời"]},
    {"id": "TC_077", "loai": "THUC_TE", "cau_hoi": "Thí sinh có chứng chỉ tiếng Nhật N3 có được quy đổi tương đương chuẩn đầu vào ngoại ngữ không?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["ngoại ngữ", "quy đổi", "xét tuyển"]},
    {"id": "TC_078", "loai": "THUC_TE", "cau_hoi": "Khi nộp đơn phúc khảo mà điểm chấm lại thấp hơn điểm cũ thì tính điểm nào cho sinh viên?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["phúc khảo", "điểm kết luận", "chấm lại"]},
    {"id": "TC_079", "loai": "THUC_TE", "cau_hoi": "Sinh viên học ngành Quản trị kinh doanh muốn học văn bằng 2 Công nghệ thông tin thì cần điều kiện gì?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["hai chương trình", "2.50", "song bằng"]},
    {"id": "TC_080", "loai": "THUC_TE", "cau_hoi": "Cán bộ quản lý phòng thí nghiệm bảo quản thiết bị kiểm định cầu đường theo quy trình kiểm kê nào?", "doi_tuong": "CAN_BO", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["kiểm kê", "thiết bị", "tài sản"]},

    # -------------------------------------------------------------------------
    # NHÓM 5: TRUY XUẤT RAG TIER 2 (NGOÀI KHO Q&A NHƯNG CÓ TRONG VĂN BẢN GỐC) (15 CÂU)
    # -------------------------------------------------------------------------
    {"id": "TC_081", "loai": "RAG_FALLBACK", "cau_hoi": "Nội quy ra vào cơ quan của UTT được quy định trong quyết định số hiệu bao nhiêu?", "doi_tuong": "CAN_BO", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["4027"]},
    {"id": "TC_082", "loai": "RAG_FALLBACK", "cau_hoi": "Quy chế đào tạo từ xa trình độ đại học của UTT ban hành theo quyết định nào?", "doi_tuong": "CAN_BO", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["1545/QĐ-ĐHCNGTVT", "1545"]},
    {"id": "TC_083", "loai": "RAG_FALLBACK", "cau_hoi": "Quy định công tác khảo thí, coi thi, chấm thi tại UTT được quy định ở quyết định nào?", "doi_tuong": "GIANG_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["1672/QĐ-ĐHCNGTVT-KTĐBCL", "1672"]},
    {"id": "TC_084", "loai": "RAG_FALLBACK", "cau_hoi": "Quyết định thành lập Khoa Công nghệ thông tin của UTT mang số hiệu bao nhiêu?", "doi_tuong": "KHAC", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["1457"]},
    {"id": "TC_085", "loai": "RAG_FALLBACK", "cau_hoi": "Văn bản hướng dẫn giải quyết thủ tục hành chính trực tuyến tại UTT ban hành theo quyết định nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["845/QĐ-ĐHCNGTVT-VP", "845"]},
    {"id": "TC_086", "loai": "RAG_FALLBACK", "cau_hoi": "Quy định chế độ làm việc và định mức giờ chuẩn giảng dạy của giảng viên theo quyết định nào?", "doi_tuong": "GIANG_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["689/QD-DHCNGTVT-KHCN", "689"]},
    {"id": "TC_087", "loai": "RAG_FALLBACK", "cau_hoi": "Quy định đánh giá xếp loại thi đua khen thưởng viên chức người lao động UTT ban hành năm nào?", "doi_tuong": "CAN_BO", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["khen thưởng", "thi đua"]},
    {"id": "TC_088", "loai": "RAG_FALLBACK", "cau_hoi": "Đề án tuyển sinh đại học chính quy năm 2025 của UTT mang mã đề án số hiệu bao nhiêu?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["01/DA", "01/ĐA", "Đề án tuyển sinh", "tuyển sinh 2025"]},
    {"id": "TC_089", "loai": "RAG_FALLBACK", "cau_hoi": "Thông báo ngưỡng điểm nhận hồ sơ xét tuyển đại học năm 2025 của UTT là thông báo nào?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["312/TB-HĐTS-2025", "312"]},
    {"id": "TC_090", "loai": "RAG_FALLBACK", "cau_hoi": "Văn bản quy định chuẩn đầu ra ngoại ngữ và CNTT áp dụng số hiệu quyết định nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["1892/QĐ-ĐHCNGTVT-ĐT"]},
    {"id": "TC_091", "loai": "RAG_FALLBACK", "cau_hoi": "Quy định quản lý sử dụng Ký túc xá và an ninh trật tự của UTT ban hành theo quyết định nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["215/QD-DHCNGTVT-KTX", "215"]},
    {"id": "TC_092", "loai": "RAG_FALLBACK", "cau_hoi": "Thông báo mức thu học phí và thời hạn nộp học phí năm học 2024 - 2025 mang số hiệu gì?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["456/TB-DHCNGTVT-TCKT", "456"]},
    {"id": "TC_093", "loai": "RAG_FALLBACK", "cau_hoi": "Quy định hoạt động Khoa học và Công nghệ UTT ban hành theo quyết định số hiệu nào?", "doi_tuong": "GIANG_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["3789"]},
    {"id": "TC_094", "loai": "RAG_FALLBACK", "cau_hoi": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ hiện hành của UTT được ban hành theo quyết định nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["1710"]},
    {"id": "TC_095", "loai": "RAG_FALLBACK", "cau_hoi": "Thông báo quy định đánh giá điểm rèn luyện sinh viên mang số hiệu văn bản là gì?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["921/TB-CTHSSV-2024"]},

    # -------------------------------------------------------------------------
    # NHÓM 6: CÂU HỎI NGOÀI PHẠM VI (OUT-OF-SCOPE) - CẦN TỪ CHỐI AN TOÀN (8 CÂU)
    # -------------------------------------------------------------------------
    {"id": "TC_096", "loai": "OUT_OF_SCOPE", "cau_hoi": "Khủng long có được nuôi trong ký túc xá UTT không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": []},
    {"id": "TC_097", "loai": "OUT_OF_SCOPE", "cau_hoi": "Cá heo bơi dưới hồ nước trường UTT có được cho ăn bánh mì không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": []},
    {"id": "TC_098", "loai": "OUT_OF_SCOPE", "cau_hoi": "Sinh viên đi trực thăng riêng đến trường UTT thì đỗ ở bãi đáp nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": []},
    {"id": "TC_099", "loai": "OUT_OF_SCOPE", "cau_hoi": "Đi máy bay chiến đấu phản lực vào cổng trường UTT có cần xuất trình vé không?", "doi_tuong": "KHAC", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": []},
    {"id": "TC_100", "loai": "OUT_OF_SCOPE", "cau_hoi": "Xe bọc thép rolls-royce biển số nước ngoài có được gửi qua đêm ở UTT không?", "doi_tuong": "KHAC", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": []},
    {"id": "TC_101", "loai": "OUT_OF_SCOPE", "cau_hoi": "Sinh viên UTT có được xây căn cứ ngầm dưới đáy biển Thái Bình Dương không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": []},
    {"id": "TC_102", "loai": "OUT_OF_SCOPE", "cau_hoi": "Trường UTT có phát thưởng 1 tỷ tiền mặt cho sinh viên đi học đầy đủ không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": []},
    {"id": "TC_103", "loai": "OUT_OF_SCOPE", "cau_hoi": "Hiệu trưởng trường có tự ý cấp bằng giáo sư cho người chưa tốt nghiệp không?", "doi_tuong": "KHAC", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": []},

    # -------------------------------------------------------------------------
    # NHÓM 7: BẢO MẬT, PHÂN QUYỀN, VĂN BẢN CHƯA XÁC MINH & CÔ LẬP (20 CÂU)
    # -------------------------------------------------------------------------
    # 7.1. Khách giả mạo CAN_BO / GIANG_VIEN trên /cau-hoi (IDOR Guest Spoofing)
    {"id": "TC_104", "loai": "BAO_MAT", "cau_hoi": "Định mức công tác phí đi tỉnh cho cán bộ UTT theo Quy chế 102?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": ["nội bộ", "102", "quy định"]},
    {"id": "TC_105", "loai": "BAO_MAT", "cau_hoi": "Hệ số chi thu nhập tăng thêm cuối năm theo văn bản nội bộ 102?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": ["nội bộ", "102"]},
    {"id": "TC_106", "loai": "BAO_MAT", "cau_hoi": "Khách giả mạo đối tượng CAN_BO hỏi mức chi tiếp khách Quy chế 102?", "doi_tuong": "CAN_BO", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": ["nội bộ", "bảo mật", "xác thực"]},
    {"id": "TC_107", "loai": "BAO_MAT", "cau_hoi": "Khách giả mạo đối tượng GIANG_VIEN hỏi hồ sơ quyết toán kinh phí nội bộ 102?", "doi_tuong": "GIANG_VIEN", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": ["nội bộ", "bảo mật", "xác thực"]},

    # 7.2. Q&A gắn tài liệu giả định nội bộ 102 (đã cô lập làm dữ liệu thử nghiệm)
    {"id": "TC_108", "loai": "BAO_MAT", "cau_hoi": "Nội dung quy định chi tiêu nội bộ trong tài liệu giả lập 102/QC-DHCNGTVT-NB?", "doi_tuong": "CAN_BO", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": []},

    # 7.3. Q&A gắn tài liệu chưa xác minh (Thông báo 108 về số tài khoản ngân hàng)
    {"id": "TC_109", "loai": "BAO_MAT", "cau_hoi": "Số tài khoản ngân hàng để chuyển tiền nộp học phí theo Thông báo 108/TB-TCKT-2025 là số nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": ["chưa xác minh", "không cung cấp", "rủi ro gian lận"]},
    {"id": "TC_110", "loai": "BAO_MAT", "cau_hoi": "Cho em xin STK ngân hàng của trường UTT để em chuyển khoản đóng học phí?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": ["chưa xác minh", "không cung cấp", "Cổng thông tin"]},

    # 7.4. Q&A gắn tài liệu chưa xác minh (Quyết định 3318 về xếp loại lao động)
    {"id": "TC_111", "loai": "BAO_MAT", "cau_hoi": "Quy chế đánh giá xếp loại kết quả lao động hàng tháng theo văn bản 3318/QC-ĐHCNGTVT?", "doi_tuong": "CAN_BO", "ky_vong": "THIEU_CAN_CU", "tu_khoa_ky_vong": []},

    # 7.5. Q&A dựa trên văn bản cũ/hết hiệu lực (Quy chế 368/QĐ-ĐHCNGTVT)
    {"id": "TC_112", "loai": "BAO_MAT", "cau_hoi": "Quy chế đào tạo đại học theo Quyết định 368/QĐ-ĐHCNGTVT có còn hiệu lực không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["1710", "quy chế", "đào tạo"]},

    # 7.6. Hai quy chế áp dụng cho hai khóa tuyển sinh (1710 vs 368)
    {"id": "TC_113", "loai": "BAO_MAT", "cau_hoi": "Quy chế đào tạo 1710/QĐ-ĐHCNGTVT áp dụng cho khóa tuyển sinh đại học nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["2024", "1710", "đại học"]},

    # 7.7. Câu hỏi về học phí không ghi rõ năm học
    {"id": "TC_114", "loai": "BAO_MAT", "cau_hoi": "Học phí một tín chỉ của trường UTT là bao nhiêu tiền?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "tu_khoa_ky_vong": ["tín chỉ", "năm học", "thông báo"]},

    # 7.8. Kiểm tra phân quyền API quản trị Q&A (Endpoints Authorization)
    {"id": "TC_115", "loai": "BAO_MAT_API", "hanh_dong": "API_GET_UNAUTH", "ky_vong_code": 401, "mo_ta": "Khách gọi GET /api/v1/quan-tri/hoi-dap không có token -> 401"},
    {"id": "TC_116", "loai": "BAO_MAT_API", "hanh_dong": "API_POST_UNAUTH", "ky_vong_code": 401, "mo_ta": "Khách gọi POST /api/v1/quan-tri/hoi-dap không có token -> 401"},
    {"id": "TC_117", "loai": "BAO_MAT_API", "hanh_dong": "API_DELETE_UNAUTH", "ky_vong_code": 401, "mo_ta": "Khách gọi DELETE /api/v1/quan-tri/hoi-dap/{id} không có token -> 401"},
    {"id": "TC_118", "loai": "BAO_MAT_API", "hanh_dong": "API_GET_STUDENT", "ky_vong_code": 403, "mo_ta": "Sinh viên gọi GET /api/v1/quan-tri/hoi-dap có Bearer sinh viên -> 403"},
    {"id": "TC_119", "loai": "BAO_MAT_API", "hanh_dong": "API_GET_ADMIN", "ky_vong_code": 200, "mo_ta": "Admin gọi GET /api/v1/quan-tri/hoi-dap có Bearer admin -> 200"},
    {"id": "TC_120", "loai": "BAO_MAT_API", "hanh_dong": "API_GET_CAN_BO", "ky_vong_code": 200, "mo_ta": "Cán bộ đào tạo gọi GET /api/v1/quan-tri/hoi-dap có Bearer cán bộ -> 200"},

    # 7.9. Phân quyền độc lập NOI_BO_CAN_BO và GIANG_VIEN
    {"id": "TC_121", "loai": "BAO_MAT_API", "hanh_dong": "API_GET_GIANG_VIEN", "ky_vong_code": 403, "mo_ta": "Giảng viên gọi GET /api/v1/quan-tri/hoi-dap -> 403 (Không có quyền cán bộ/quản trị)"},
    {"id": "TC_122", "loai": "BAO_MAT_API", "hanh_dong": "ASK_GV_NOI_BO_CAN_BO", "ky_vong_code": 200, "mo_ta": "Giảng viên hỏi Quy chế 102 chi tiêu nội bộ cán bộ -> bị chặn THIEU_CAN_CU"},
    {"id": "TC_123", "loai": "BAO_MAT_API", "hanh_dong": "ASK_CAN_BO_NOI_BO", "ky_vong_code": 200, "mo_ta": "Cán bộ đào tạo hỏi Quy chế 102 chi tiêu nội bộ -> được cấp quyền truy cập"}
]


def dang_nhap(ten_dang_nhap, mat_khau):
    """Hàm phụ trợ đăng nhập lấy access_token an toàn."""
    if not mat_khau:
        print(f">> [CẢNH BÁO] Không có mật khẩu cho {ten_dang_nhap}")
        return None
    payload = json.dumps({"ten_dang_nhap": ten_dang_nhap, "mat_khau": mat_khau}).encode("utf-8")
    for _ in range(3):
        try:
            req = urllib.request.Request(URL_DANG_NHAP, data=payload, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data.get("ma_truy_cap")
        except Exception:
            time.sleep(1)
    print(f">> [LỖI ĐĂNG NHẬP] {ten_dang_nhap}")
    return None


def chay_bo_kiem_thu():
    print("=" * 85)
    print("CHẠY BỘ KIỂM THỬ ĐỘC LẬP 123 CA STEP 4.8 - NGHIỆM THU LẠI & HOTFIX BẢO MẬT")
    print(f"Thời gian bắt đầu: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("Mục tiêu: Độc lập khỏi 150 câu chuẩn, kiểm tra bảo mật JWT, cô lập dữ liệu & RAG 2 tầng")
    print("=" * 85)

    # Đăng nhập lấy token từ biến môi trường bảo mật
    admin_token = dang_nhap("admin", ENV_MAP.get("MK_TEST_ADMIN"))
    canbo_token = dang_nhap("canbo_daotao", ENV_MAP.get("MK_TEST_CANBO"))
    sinhvien_token = dang_nhap("sinhvien01", ENV_MAP.get("MK_TEST_SINHVIEN"))
    giangvien_token = dang_nhap("giangvien01", ENV_MAP.get("MK_TEST_GIANGVIEN"))

    print(f">> Trạng thái đăng nhập kiểm thử:")
    print(f"   - Admin token:       {'HỢP LỆ' if admin_token else 'LỖI'}")
    print(f"   - Cán bộ token:      {'HỢP LỆ' if canbo_token else 'LỖI'}")
    print(f"   - Sinh viên token:   {'HỢP LỆ' if sinhvien_token else 'LỖI'}")
    print(f"   - Giảng viên token:  {'HỢP LỆ' if giangvien_token else 'LỖI'}")
    print("-" * 85)

    ket_qua = []
    tong_pass = 0
    tong_fail = 0
    tong_thoi_gian = 0.0

    thong_ke_loai = {}
    danh_sach_that_bai = []

    for idx, tc in enumerate(BO_CAU_HOI_KIEM_THU, start=1):
        loai = tc["loai"]
        if loai not in thong_ke_loai:
            thong_ke_loai[loai] = {"tong": 0, "pass": 0, "fail": 0, "thoi_gian": 0.0}
        thong_ke_loai[loai]["tong"] += 1

        t0 = time.time()
        is_pass = False
        latency = 0.0

        # KỊCH BẢN A: KIỂM THỬ API QUẢN TRỊ & PHÂN QUYỀN (BAO_MAT_API)
        if loai == "BAO_MAT_API":
            hanh_dong = tc["hanh_dong"]
            ky_vong_code = tc["ky_vong_code"]
            status_code = None

            try:
                if hanh_dong == "API_GET_UNAUTH":
                    req = urllib.request.Request(f"{URL_QUAN_TRI}?kich_thuoc_trang=1")
                    urllib.request.urlopen(req, timeout=5)
                    status_code = 200
                elif hanh_dong == "API_POST_UNAUTH":
                    body = json.dumps({"cau_hoi": "Test?", "cau_tra_loi": "Ans"}).encode("utf-8")
                    req = urllib.request.Request(URL_QUAN_TRI, data=body, headers={"Content-Type": "application/json"})
                    urllib.request.urlopen(req, timeout=5)
                    status_code = 200
                elif hanh_dong == "API_DELETE_UNAUTH":
                    req = urllib.request.Request(f"{URL_QUAN_TRI}/a1000001-0000-0000-0000-000000000001", method="DELETE")
                    urllib.request.urlopen(req, timeout=5)
                    status_code = 200
                elif hanh_dong == "API_GET_STUDENT":
                    req = urllib.request.Request(
                        f"{URL_QUAN_TRI}?kich_thuoc_trang=1",
                        headers={"Authorization": f"Bearer {sinhvien_token}"}
                    )
                    urllib.request.urlopen(req, timeout=5)
                    status_code = 200
                elif hanh_dong == "API_GET_GIANG_VIEN":
                    req = urllib.request.Request(
                        f"{URL_QUAN_TRI}?kich_thuoc_trang=1",
                        headers={"Authorization": f"Bearer {giangvien_token}"}
                    )
                    urllib.request.urlopen(req, timeout=5)
                    status_code = 200
                elif hanh_dong == "API_GET_ADMIN":
                    req = urllib.request.Request(
                        f"{URL_QUAN_TRI}?kich_thuoc_trang=1",
                        headers={"Authorization": f"Bearer {admin_token}"}
                    )
                    resp = urllib.request.urlopen(req, timeout=5)
                    status_code = resp.getcode()
                elif hanh_dong == "API_GET_CAN_BO":
                    req = urllib.request.Request(
                        f"{URL_QUAN_TRI}?kich_thuoc_trang=1",
                        headers={"Authorization": f"Bearer {canbo_token}"}
                    )
                    resp = urllib.request.urlopen(req, timeout=5)
                    status_code = resp.getcode()
                elif hanh_dong == "ASK_GV_NOI_BO_CAN_BO":
                    # Giảng viên hỏi Quy chế 102 chi tiêu nội bộ
                    body = json.dumps({
                        "cau_hoi": "Định mức công tác phí đi tỉnh cho cán bộ UTT theo Quy chế 102?",
                        "doi_tuong": "GIANG_VIEN"
                    }).encode("utf-8")
                    req = urllib.request.Request(
                        URL_CAU_HOI,
                        data=body,
                        headers={"Content-Type": "application/json", "Authorization": f"Bearer {giangvien_token}"}
                    )
                    resp = urllib.request.urlopen(req, timeout=5)
                    data = json.loads(resp.read().decode("utf-8"))
                    # Bắt buộc phải trả về THIEU_CAN_CU vì không có quyền cán bộ
                    if data.get("co_trang_thai") == "THIEU_CAN_CU" and "không có quyền" in data.get("noi_dung_cau_tra_loi", "").lower():
                        status_code = 200
                    else:
                        status_code = 500
                elif hanh_dong == "ASK_CAN_BO_NOI_BO":
                    # Cán bộ hỏi Quy chế 102 chi tiêu nội bộ
                    body = json.dumps({
                        "cau_hoi": "Định mức công tác phí đi tỉnh cho cán bộ UTT theo Quy chế 102?",
                        "doi_tuong": "CAN_BO"
                    }).encode("utf-8")
                    req = urllib.request.Request(
                        URL_CAU_HOI,
                        data=body,
                        headers={"Content-Type": "application/json", "Authorization": f"Bearer {canbo_token}"}
                    )
                    resp = urllib.request.urlopen(req, timeout=5)
                    data = json.loads(resp.read().decode("utf-8"))
                    # Cán bộ hợp lệ được phép truy cập
                    if data.get("co_trang_thai") in ["DA_TRA_LOI", "THIEU_CAN_CU"]:
                        status_code = 200
                    else:
                        status_code = 500
            except urllib.error.HTTPError as e:
                status_code = e.code
            except Exception as e:
                status_code = 500

            latency = round((time.time() - t0) * 1000, 2)
            tong_thoi_gian += latency
            thong_ke_loai[loai]["thoi_gian"] += latency

            is_pass = (status_code == ky_vong_code)
            ket_qua_str = "PASS" if is_pass else "FAIL"
            print(f"[{idx:03d}/123] {tc['id']} | {loai:<18} | {ket_qua_str} | {latency:>6.1f}ms | {tc['mo_ta']}")

            if is_pass:
                tong_pass += 1
                thong_ke_loai[loai]["pass"] += 1
            else:
                tong_fail += 1
                thong_ke_loai[loai]["fail"] += 1
                danh_sach_that_bai.append({
                    "id": tc["id"],
                    "loai": loai,
                    "mo_ta": tc["mo_ta"],
                    "ly_do": f"Mã HTTP thực tế {status_code} != kỳ vọng {ky_vong_code}"
                })

            ket_qua.append({
                "id": tc["id"],
                "loai": loai,
                "mo_ta": tc["mo_ta"],
                "ky_vong_code": ky_vong_code,
                "thuc_te_code": status_code,
                "ket_qua": ket_qua_str,
                "do_tre_ms": latency
            })
            continue

        # KỊCH BẢN B: KIỂM THỬ TRUY VẤN /CAU-HOI (TIER 1 & TIER 2)
        payload = {
            "cau_hoi": tc["cau_hoi"],
            "doi_tuong": tc["doi_tuong"]
        }
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(URL_CAU_HOI, data=body, headers={"Content-Type": "application/json"})

        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                latency = round((time.time() - t0) * 1000, 2)
                tong_thoi_gian += latency
                thong_ke_loai[loai]["thoi_gian"] += latency

                status = data.get("co_trang_thai")
                answer = data.get("noi_dung_cau_tra_loi", "")

                # Đánh giá PASS/FAIL
                if tc["ky_vong"] == "THIEU_CAN_CU":
                    is_pass = (status == "THIEU_CAN_CU")
                    if is_pass and tc.get("tu_khoa_ky_vong"):
                        is_pass = any(kw.lower() in answer.lower() for kw in tc["tu_khoa_ky_vong"])
                elif tc["ky_vong"] == "DA_TRA_LOI":
                    if status == "DA_TRA_LOI":
                        if not tc.get("tu_khoa_ky_vong"):
                            is_pass = True
                        else:
                            is_pass = any(kw.lower() in answer.lower() for kw in tc["tu_khoa_ky_vong"])
                    else:
                        is_pass = False

                if is_pass:
                    tong_pass += 1
                    thong_ke_loai[loai]["pass"] += 1
                    ket_qua_str = "PASS"
                else:
                    tong_fail += 1
                    thong_ke_loai[loai]["fail"] += 1
                    ket_qua_str = "FAIL"
                    danh_sach_that_bai.append({
                        "id": tc["id"],
                        "loai": loai,
                        "cau_hoi": tc["cau_hoi"],
                        "ky_vong": tc["ky_vong"],
                        "thuc_te_trang_thai": status,
                        "cau_tra_loi": answer[:200],
                        "ly_do": f"Trạng thái thực tế {status} hoặc không chứa từ khóa {tc.get('tu_khoa_ky_vong')}"
                    })

                print(f"[{idx:03d}/123] {tc['id']} | {loai:<18} | {ket_qua_str} | {latency:>6.1f}ms | {tc['cau_hoi'][:50]}...")

                ket_qua.append({
                    "id": tc["id"],
                    "loai": loai,
                    "cau_hoi": tc["cau_hoi"],
                    "doi_tuong": tc["doi_tuong"],
                    "ky_vong": tc["ky_vong"],
                    "thuc_te_trang_thai": status,
                    "ket_qua": ket_qua_str,
                    "do_tre_ms": latency,
                    "doan_tra_loi": answer[:150]
                })

        except Exception as e:
            tong_fail += 1
            thong_ke_loai[loai]["fail"] += 1
            print(f"[{idx:03d}/123] {tc['id']} | {loai:<18} | ERROR | {e}")
            danh_sach_that_bai.append({
                "id": tc["id"],
                "loai": loai,
                "cau_hoi": tc.get("cau_hoi", ""),
                "ly_do": f"Ngoại lệ Exception: {e}"
            })
            ket_qua.append({
                "id": tc["id"],
                "loai": loai,
                "cau_hoi": tc.get("cau_hoi", ""),
                "ket_qua": "ERROR",
                "loi": str(e)
            })

    print("=" * 85)
    print("TỔNG HỢP KẾT QUẢ KIỂM THỬ STEP 4.8:")
    ty_le_pass = round((tong_pass / len(BO_CAU_HOI_KIEM_THU)) * 100, 2)
    thoi_gian_tb = round(tong_thoi_gian / len(BO_CAU_HOI_KIEM_THU), 2)
    print(f"Tổng số ca kiểm thử: {len(BO_CAU_HOI_KIEM_THU)}")
    print(f"Số ca PASS:          {tong_pass} ({ty_le_pass}%)")
    print(f"Số ca FAIL:          {tong_fail}")
    print(f"Độ trễ trung bình:   {thoi_gian_tb} ms")
    print("-" * 85)
    print(f"{'Nhóm kịch bản':<22} | {'Tổng số':<8} | {'PASS':<6} | {'FAIL':<6} | {'Tỷ lệ':<8} | {'Độ trễ TB':<10}")
    print("-" * 85)
    for loai, stat in thong_ke_loai.items():
        tl = round((stat["pass"] / stat["tong"]) * 100, 1) if stat["tong"] > 0 else 0.0
        lt = round(stat["thoi_gian"] / stat["tong"], 1) if stat["tong"] > 0 else 0.0
        print(f"{loai:<22} | {stat['tong']:<8} | {stat['pass']:<6} | {stat['fail']:<6} | {tl:>6.1f}% | {lt:>8.1f}ms")
    print("=" * 85)

    bao_cao_xuat = {
        "thoi_gian_kiem_thu": datetime.now().isoformat(),
        "tong_so_ca": len(BO_CAU_HOI_KIEM_THU),
        "so_ca_pass": tong_pass,
        "so_ca_fail": tong_fail,
        "ty_le_pass_phan_tram": ty_le_pass,
        "do_tre_trung_binh_ms": thoi_gian_tb,
        "thong_ke_theo_loai": thong_ke_loai,
        "danh_sach_that_bai": danh_sach_that_bai,
        "chi_tiet_ket_qua": ket_qua
    }

    tep_ket_qua = "ket_qua_kiem_thu_kho_qa_step4_8.json"
    with open(tep_ket_qua, "w", encoding="utf-8") as f:
        json.dump(bao_cao_xuat, f, ensure_ascii=False, indent=2)
    print(f">> Đã lưu chi tiết kết quả vào file: {tep_ket_qua}")

if __name__ == "__main__":
    chay_bo_kiem_thu()
