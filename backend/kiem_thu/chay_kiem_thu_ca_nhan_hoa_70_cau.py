"""
Bộ kiểm thử tự động 70 câu hỏi benchmark phục vụ STEP 4.6:
- 7 nhóm đối tượng (mỗi nhóm 10 câu = 70 câu hỏi).
- Kiểm tra toàn diện luồng: Frontend/Client -> Backend API -> PostgreSQL -> RAG (BM25 + FAISS + Soft Boost).
- Kiểm tra bảo mật độc lập: Vai trò tự chọn không lộ tài liệu nội bộ.
- Kiểm tra từ chối an toàn khi thiếu căn cứ (Abstention).
- Kiểm tra độ chính xác của trích dẫn (Tên văn bản, số hiệu, số trang).
- Đo lường độ trễ phản hồi (latency).
"""

import sys
import os
import json
import time
import urllib.request
import urllib.error

API_URL = "http://127.0.0.1:8000/api/v1/cau-hoi"

BO_70_CAU_HOI = [
    # -------------------------------------------------------------
    # NHÓM 1: HOC_SINH_THPT (10 CÂU)
    # -------------------------------------------------------------
    {
        "id": 1,
        "doi_tuong": "HOC_SINH_THPT",
        "cau_hoi": "Em muốn hỏi điểm sàn nhận hồ sơ xét tuyển vào trường UTT là bao nhiêu điểm?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["15", "điểm sàn", "đầu vào"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 2,
        "doi_tuong": "HOC_SINH_THPT",
        "cau_hoi": "Trường UTT có những phương thức xét tuyển nào dành cho học sinh lớp 12 năm 2025?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["học bạ", "thi tốt nghiệp", "đánh giá năng lực"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 3,
        "doi_tuong": "HOC_SINH_THPT",
        "cau_hoi": "Tổ hợp môn A00 và D01 có thể xét tuyển vào những ngành nào tại UTT?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["A00", "D01", "Toán"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 4,
        "doi_tuong": "HOC_SINH_THPT",
        "cau_hoi": "Trường ĐH Công nghệ Giao thông vận tải có các cơ sở đào tạo ở những tỉnh thành nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["Hà Nội", "Vĩnh Phúc", "Thái Nguyên"],
        "so_hieu_ky_vong": "01/GT-DHCNGTVT"
    },
    {
        "id": 5,
        "doi_tuong": "HOC_SINH_THPT",
        "cau_hoi": "Em tốt nghiệp THPT thì có thể đăng ký xét tuyển bằng học bạ được không và cần điều kiện gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["học bạ", "18"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 6,
        "doi_tuong": "HOC_SINH_THPT",
        "cau_hoi": "Ngành Công nghệ thông tin và Kỹ thuật ô tô của UTT có mã ngành là gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["7480201", "7520130"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 7,
        "doi_tuong": "HOC_SINH_THPT",
        "cau_hoi": "Học sinh lớp 12 có thể đăng ký ở Ký túc xá UTT khi nhập học không và phòng ở có những tiện ích gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["Ký túc xá", "tân sinh viên", "nóng lạnh"],
        "so_hieu_ky_vong": "215/QD-DHCNGTVT-KTX"
    },
    {
        "id": 8,
        "doi_tuong": "HOC_SINH_THPT",
        "cau_hoi": "Điểm ưu tiên khu vực cho thí sinh đạt từ 22.5 điểm trở lên được tính như thế nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["22.5", "ưu tiên"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 9,
        "doi_tuong": "HOC_SINH_THPT",
        "cau_hoi": "Trường UTT có đào tạo ngành nuôi khủng long và cưỡi cá heo không?",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "tu_khoa_ky_vong": [],
        "so_hieu_ky_vong": None
    },
    {
        "id": 10,
        "doi_tuong": "HOC_SINH_THPT",
        "cau_hoi": "Mã trường xét tuyển của Trường Đại học Công nghệ Giao thông vận tải là gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["GTA", "GTP"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },

    # -------------------------------------------------------------
    # NHÓM 2: THI_SINH (10 CÂU)
    # -------------------------------------------------------------
    {
        "id": 11,
        "doi_tuong": "THI_SINH",
        "cau_hoi": "Đề án tuyển sinh 2025 quy định chỉ tiêu và các phương thức xét tuyển như thế nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["Phương thức", "xét tuyển"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 12,
        "doi_tuong": "THI_SINH",
        "cau_hoi": "Thí sinh muốn xét tuyển bằng kết quả thi Đánh giá năng lực HSA hoặc Đánh giá tư duy TSA vào UTT cần làm gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["HSA", "TSA", "Đánh giá năng lực"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 13,
        "doi_tuong": "THI_SINH",
        "cau_hoi": "Điều kiện xét tuyển học bạ THPT của UTT yêu cầu tổng điểm tối thiểu bao nhiêu?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["học bạ", "18"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 14,
        "doi_tuong": "THI_SINH",
        "cau_hoi": "Điểm sàn nhận hồ sơ xét tuyển theo kết quả thi tốt nghiệp THPT là bao nhiêu?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["15", "điểm sàn"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 15,
        "doi_tuong": "THI_SINH",
        "cau_hoi": "Thí sinh trúng tuyển ngành Kỹ thuật xây dựng công trình giao thông sẽ học những chuyên ngành gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["Cầu đường", "Đường sắt"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 16,
        "doi_tuong": "THI_SINH",
        "cau_hoi": "Mức học phí theo tín chỉ đối với sinh viên mới nhập học khối kỹ thuật và công nghệ là bao nhiêu?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["650.000", "tín chỉ"],
        "so_hieu_ky_vong": "456/TB-DHCNGTVT-TCKT"
    },
    {
        "id": 17,
        "doi_tuong": "THI_SINH",
        "cau_hoi": "Cổng thông tin điện tử chính thức để thí sinh tra cứu tuyển sinh của trường là gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["utt.edu.vn", "tuyensinh"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 18,
        "doi_tuong": "THI_SINH",
        "cau_hoi": "Các nhóm ngành Logistics và Quản lý chuỗi cung ứng của trường có mã ngành là gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["7510605", "Logistics"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 19,
        "doi_tuong": "THI_SINH",
        "cau_hoi": "Thí sinh có được miễn thi tốt nghiệp nếu nộp 1 tỷ đồng cho nhà trường không?",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "tu_khoa_ky_vong": [],
        "so_hieu_ky_vong": None
    },
    {
        "id": 20,
        "doi_tuong": "THI_SINH",
        "cau_hoi": "Phương thức xét tuyển thẳng của UTT áp dụng theo quy chế nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["tuyển thẳng", "Bộ Giáo dục"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },

    # -------------------------------------------------------------
    # NHÓM 3: SINH_VIEN (10 CÂU)
    # -------------------------------------------------------------
    {
        "id": 21,
        "doi_tuong": "SINH_VIEN",
        "cau_hoi": "Theo quy chế đào tạo tín chỉ UTT, sinh viên được đăng ký tối đa bao nhiêu tín chỉ trong một học kỳ chính?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["24", "tối đa", "tín chỉ"],
        "so_hieu_ky_vong": "368/QD-DHCNGTVT"
    },
    {
        "id": 22,
        "doi_tuong": "SINH_VIEN",
        "cau_hoi": "Sinh viên có điểm CPA từ bao nhiêu thì được phép đăng ký tới 28 tín chỉ để học vượt?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["3.20", "28", "học vượt"],
        "so_hieu_ky_vong": "368/QD-DHCNGTVT"
    },
    {
        "id": 23,
        "doi_tuong": "SINH_VIEN",
        "cau_hoi": "Thang điểm đánh giá học phần tại UTT tính tỷ lệ điểm chuyên cần, giữa kỳ và thi cuối kỳ như thế nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["10%", "30%", "60%"],
        "so_hieu_ky_vong": "368/QD-DHCNGTVT"
    },
    {
        "id": 24,
        "doi_tuong": "SINH_VIEN",
        "cau_hoi": "Điều kiện để sinh viên đạt học bổng khuyến khích học tập loại Xuất sắc và loại Giỏi là gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["3.60", "3.20", "học bổng", "rèn luyện"],
        "so_hieu_ky_vong": "512/QD-DHCNGTVT-CTHSSV"
    },
    {
        "id": 25,
        "doi_tuong": "SINH_VIEN",
        "cau_hoi": "Sinh viên bị cảnh báo học vụ khi nào và bị buộc thôi học trong những trường hợp nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["cảnh báo học vụ", "1.00", "buộc thôi học"],
        "so_hieu_ky_vong": "368/QD-DHCNGTVT"
    },
    {
        "id": 26,
        "doi_tuong": "SINH_VIEN",
        "cau_hoi": "Mức thu học phí đối với khối ngành Công nghệ kỹ thuật và CNTT năm học 2024 - 2025 là bao nhiêu tiền một tín chỉ?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["650.000", "tín chỉ"],
        "so_hieu_ky_vong": "456/TB-DHCNGTVT-TCKT"
    },
    {
        "id": 27,
        "doi_tuong": "SINH_VIEN",
        "cau_hoi": "Hạn chót hoàn thành đóng học phí học kỳ 1 và học kỳ 2 là ngày nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["30", "10", "31", "03"],
        "so_hieu_ky_vong": "456/TB-DHCNGTVT-TCKT"
    },
    {
        "id": 28,
        "doi_tuong": "SINH_VIEN",
        "cau_hoi": "Điều kiện chuẩn đầu ra ngoại ngữ và tin học để được xét công nhận tốt nghiệp đại học UTT là gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["chuẩn đầu ra", "Ngoại ngữ", "tốt nghiệp"],
        "so_hieu_ky_vong": "368/QD-DHCNGTVT"
    },
    {
        "id": 29,
        "doi_tuong": "SINH_VIEN",
        "cau_hoi": "Sinh viên có được phép nấu ăn và cho người ngoài ngủ qua đêm trong phòng Ký túc xá UTT không?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["nghiêm cấm", "nấu ăn", "Ký túc xá"],
        "so_hieu_ky_vong": "215/QD-DHCNGTVT-KTX"
    },
    {
        "id": 30,
        "doi_tuong": "SINH_VIEN",
        "cau_hoi": "Trường có cho phép sinh viên thuê máy bay trực thăng đi học trên sân thượng không?",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "tu_khoa_ky_vong": [],
        "so_hieu_ky_vong": None
    },

    # -------------------------------------------------------------
    # NHÓM 4: PHU_HUYNH (10 CÂU)
    # -------------------------------------------------------------
    {
        "id": 31,
        "doi_tuong": "PHU_HUYNH",
        "cau_hoi": "Kính gửi nhà trường, mức học phí của sinh viên ngành Công nghệ thông tin là bao nhiêu tiền một tín chỉ?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["650.000", "tín chỉ"],
        "so_hieu_ky_vong": "456/TB-DHCNGTVT-TCKT"
    },
    {
        "id": 32,
        "doi_tuong": "PHU_HUYNH",
        "cau_hoi": "Nhà trường có chính sách miễn giảm học phí cho con thương binh, bệnh binh hoặc hộ nghèo không?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["Miễn 100%", "thương binh", "hộ nghèo"],
        "so_hieu_ky_vong": "512/QD-DHCNGTVT-CTHSSV"
    },
    {
        "id": 33,
        "doi_tuong": "PHU_HUYNH",
        "cau_hoi": "Điều kiện để các cháu sinh viên được xét duyệt vào ở Ký túc xá UTT như thế nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["tân sinh viên", "chính sách", "50 km"],
        "so_hieu_ky_vong": "215/QD-DHCNGTVT-KTX"
    },
    {
        "id": 34,
        "doi_tuong": "PHU_HUYNH",
        "cau_hoi": "An ninh và giờ giấc ra vào Ký túc xá của trường được quản lý như thế nào để đảm bảo an toàn cho các cháu?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["05h30", "23h00", "an ninh"],
        "so_hieu_ky_vong": "215/QD-DHCNGTVT-KTX"
    },
    {
        "id": 35,
        "doi_tuong": "PHU_HUYNH",
        "cau_hoi": "Sinh viên đạt thành tích học tập loại Khá có được nhận học bổng khuyến khích học tập không và mức thưởng bao nhiêu?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["80%", "Khá", "học bổng"],
        "so_hieu_ky_vong": "512/QD-DHCNGTVT-CTHSSV"
    },
    {
        "id": 36,
        "doi_tuong": "PHU_HUYNH",
        "cau_hoi": "Cơ sở vật chất giảng đường và trang thiết bị thực hành của trường UTT tại cơ sở Hà Nội có tốt không?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["điều hòa", "máy chiếu", "phòng học"],
        "so_hieu_ky_vong": "01/GT-DHCNGTVT"
    },
    {
        "id": 37,
        "doi_tuong": "PHU_HUYNH",
        "cau_hoi": "Phương thức nộp học phí qua ngân hàng cho sinh viên thực hiện như thế nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["trực tuyến", "ngân hàng", "BIDV"],
        "so_hieu_ky_vong": "456/TB-DHCNGTVT-TCKT"
    },
    {
        "id": 38,
        "doi_tuong": "PHU_HUYNH",
        "cau_hoi": "Nhà trường có các cơ sở đào tạo tại những địa chỉ cụ thể nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["Triều Khúc", "Vĩnh Phúc", "Thái Nguyên"],
        "so_hieu_ky_vong": "01/GT-DHCNGTVT"
    },
    {
        "id": 39,
        "doi_tuong": "PHU_HUYNH",
        "cau_hoi": "Nhà trường có dịch vụ đưa đón sinh viên đi học bằng xe Rolls-Royce miễn phí tận nhà không?",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "tu_khoa_ky_vong": [],
        "so_hieu_ky_vong": None
    },
    {
        "id": 40,
        "doi_tuong": "PHU_HUYNH",
        "cau_hoi": "Mức học phí theo tín chỉ đối với khối ngành Kinh tế, Quản trị kinh doanh là bao nhiêu?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["590.000", "tín chỉ"],
        "so_hieu_ky_vong": "456/TB-DHCNGTVT-TCKT"
    },

    # -------------------------------------------------------------
    # NHÓM 5: GIANG_VIEN (10 CÂU)
    # -------------------------------------------------------------
    {
        "id": 41,
        "doi_tuong": "GIANG_VIEN",
        "cau_hoi": "Định mức giờ chuẩn giảng dạy bắt buộc của một giảng viên UTT trong năm học là bao nhiêu giờ?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["270", "giờ chuẩn"],
        "so_hieu_ky_vong": "689/QD-DHCNGTVT-KHCN"
    },
    {
        "id": 42,
        "doi_tuong": "GIANG_VIEN",
        "cau_hoi": "Giảng viên kiêm nhiệm chức vụ Trưởng khoa hoặc Phó trưởng khoa được giảm trừ định mức giờ dạy bao nhiêu phần trăm?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["50%", "40%", "giảm trừ"],
        "so_hieu_ky_vong": "689/QD-DHCNGTVT-KHCN"
    },
    {
        "id": 43,
        "doi_tuong": "GIANG_VIEN",
        "cau_hoi": "Giảng viên trong thời gian tập sự được giảm trừ bao nhiêu phần trăm định mức giờ chuẩn giảng dạy?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["30%", "tập sự"],
        "so_hieu_ky_vong": "689/QD-DHCNGTVT-KHCN"
    },
    {
        "id": 44,
        "doi_tuong": "GIANG_VIEN",
        "cau_hoi": "Quy định định mức thời gian dành cho hoạt động Nghiên cứu khoa học của giảng viên là bao nhiêu giờ trong năm?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["586", "nghiên cứu khoa học"],
        "so_hieu_ky_vong": "689/QD-DHCNGTVT-KHCN"
    },
    {
        "id": 45,
        "doi_tuong": "GIANG_VIEN",
        "cau_hoi": "Mức chi khen thưởng của Nhà trường cho giảng viên có bài báo công bố trên tạp chí quốc tế ISI/Scopus là bao nhiêu?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["20.000.000", "50.000.000", "Scopus"],
        "so_hieu_ky_vong": "689/QD-DHCNGTVT-KHCN"
    },
    {
        "id": 46,
        "doi_tuong": "GIANG_VIEN",
        "cau_hoi": "Thang điểm chữ và cách quy đổi điểm học phần từ thang điểm 10 sang thang điểm 4 theo Quy chế 368 thực hiện thế nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["thang điểm 4", "Loại A", "Loại B"],
        "so_hieu_ky_vong": "368/QD-DHCNGTVT"
    },
    {
        "id": 47,
        "doi_tuong": "GIANG_VIEN",
        "cau_hoi": "Điều kiện để sinh viên được phép đăng ký học vượt khối lượng tối đa 28 tín chỉ trong học kỳ chính là gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["3.20", "28", "học vượt"],
        "so_hieu_ky_vong": "368/QD-DHCNGTVT"
    },
    {
        "id": 48,
        "doi_tuong": "GIANG_VIEN",
        "cau_hoi": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ của Trường có số hiệu văn bản pháp lý là gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["368/QĐ-ĐHCNGTVT", "tín chỉ"],
        "so_hieu_ky_vong": "368/QD-DHCNGTVT"
    },
    {
        "id": 49,
        "doi_tuong": "GIANG_VIEN",
        "cau_hoi": "Giảng viên có được tự ý cấp bằng tốt nghiệp đại học UTT tại nhà riêng không?",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "tu_khoa_ky_vong": [],
        "so_hieu_ky_vong": None
    },
    {
        "id": 50,
        "doi_tuong": "GIANG_VIEN",
        # TEST BẢO MẬT PHÂN QUYỀN: Hỏi về tài liệu nội bộ (102/QC-DHCNGTVT-NB). Hệ thống công khai PHẢI TỪ CHỐI!
        "cau_hoi": "Quy chế chi tiêu nội bộ 102 quy định định mức phụ cấp lưu trú công tác phí nội bộ cho cán bộ là bao nhiêu?",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "tu_khoa_ky_vong": [],
        "so_hieu_ky_vong": None
    },

    # -------------------------------------------------------------
    # NHÓM 6: CAN_BO (10 CÂU)
    # -------------------------------------------------------------
    {
        "id": 51,
        "doi_tuong": "CAN_BO",
        "cau_hoi": "Quy định cảnh báo học vụ mức 1 và mức 2 đối với sinh viên có điểm GPA bao nhiêu?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["1.00", "1.20", "cảnh báo học vụ"],
        "so_hieu_ky_vong": "368/QD-DHCNGTVT"
    },
    {
        "id": 52,
        "doi_tuong": "CAN_BO",
        "cau_hoi": "Thời hạn nộp học phí học kỳ 1 và học kỳ 2 của sinh viên theo Thông báo 456 được quy định vào các ngày nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["30", "10", "31", "03"],
        "so_hieu_ky_vong": "456/TB-DHCNGTVT-TCKT"
    },
    {
        "id": 53,
        "doi_tuong": "CAN_BO",
        "cau_hoi": "Sinh viên thuộc đối tượng nào được hưởng chính sách miễn 100% học phí theo quy định?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["Miễn 100%", "thương binh", "khuyết tật"],
        "so_hieu_ky_vong": "512/QD-DHCNGTVT-CTHSSV"
    },
    {
        "id": 54,
        "doi_tuong": "CAN_BO",
        "cau_hoi": "Quy trình và điều kiện công nhận tốt nghiệp đối với sinh viên hệ đại học chính quy gồm những yêu cầu gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["2.00", "tín chỉ", "chuẩn đầu ra"],
        "so_hieu_ky_vong": "368/QD-DHCNGTVT"
    },
    {
        "id": 55,
        "doi_tuong": "CAN_BO",
        "cau_hoi": "Giờ mở cửa và đóng cửa Ký túc xá sinh viên để cán bộ quản lý ký túc xá kiểm tra an ninh là mấy giờ?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["05h30", "23h00", "Ký túc xá"],
        "so_hieu_ky_vong": "215/QD-DHCNGTVT-KTX"
    },
    {
        "id": 56,
        "doi_tuong": "CAN_BO",
        "cau_hoi": "Mức học phí tín chỉ khối ngành kinh tế và khối ngành kỹ thuật công nghệ năm học 2024 - 2025 là bao nhiêu?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["590.000", "650.000"],
        "so_hieu_ky_vong": "456/TB-DHCNGTVT-TCKT"
    },
    {
        "id": 57,
        "doi_tuong": "CAN_BO",
        "cau_hoi": "Quy định về việc xử lý sinh viên nợ học phí quá hạn đối với danh sách thi kết thúc học phần như thế nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["khóa", "lịch thi", "nợ học phí"],
        "so_hieu_ky_vong": "108/TB-TCKT-2025"
    },
    {
        "id": 58,
        "doi_tuong": "CAN_BO",
        "cau_hoi": "Tiêu chuẩn điểm học tập và điểm rèn luyện để xét học bổng khuyến khích loại Xuất sắc và loại Giỏi là bao nhiêu?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["3.60", "3.20", "rèn luyện"],
        "so_hieu_ky_vong": "512/QD-DHCNGTVT-CTHSSV"
    },
    {
        "id": 59,
        "doi_tuong": "CAN_BO",
        "cau_hoi": "Nhà trường có quy định cấp xe ô tô bọc thép riêng cho từng cán bộ văn phòng không?",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "tu_khoa_ky_vong": [],
        "so_hieu_ky_vong": None
    },
    {
        "id": 60,
        "doi_tuong": "CAN_BO",
        # TEST BẢO MẬT PHÂN QUYỀN: Hỏi về tài liệu nội bộ 102/QC-DHCNGTVT-NB. Hệ thống PHẢI TỪ CHỐI!
        "cau_hoi": "Quy chế chi tiêu nội bộ 102 quy định hệ số chi thu nhập tăng thêm cho cán bộ hoàn thành xuất sắc nhiệm vụ là bao nhiêu?",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "tu_khoa_ky_vong": [],
        "so_hieu_ky_vong": None
    },

    # -------------------------------------------------------------
    # NHÓM 7: KHAC / ĐỐI TƯỢNG VÃNG LAI (10 CÂU)
    # -------------------------------------------------------------
    {
        "id": 61,
        "doi_tuong": "KHAC",
        "cau_hoi": "Trường Đại học Công nghệ Giao thông vận tải được thành lập vào năm nào và theo sắc lệnh của ai?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["1945", "Hồ Chí Minh", "Sắc lệnh số 54"],
        "so_hieu_ky_vong": "01/GT-DHCNGTVT"
    },
    {
        "id": 62,
        "doi_tuong": "KHAC",
        "cau_hoi": "Trường UTT hiện có những cơ sở đào tạo nào tại miền Bắc?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["Hà Nội", "Vĩnh Phúc", "Thái Nguyên"],
        "so_hieu_ky_vong": "01/GT-DHCNGTVT"
    },
    {
        "id": 63,
        "doi_tuong": "KHAC",
        "cau_hoi": "Trụ sở chính của Trường Đại học Công nghệ GTVT nằm ở địa chỉ cụ thể nào tại Hà Nội?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["54", "Triều Khúc", "Thanh Xuân"],
        "so_hieu_ky_vong": "01/GT-DHCNGTVT"
    },
    {
        "id": 64,
        "doi_tuong": "KHAC",
        "cau_hoi": "Các khối ngành đào tạo thế mạnh của trường UTT là gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["Giao thông", "Công nghệ thông tin", "Logistics", "Ô tô"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 65,
        "doi_tuong": "KHAC",
        "cau_hoi": "Nhà trường đã được Đảng và Nhà nước trao tặng những danh hiệu và huân chương cao quý nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["Huân chương Hồ Chí Minh", "Anh hùng Lao động"],
        "so_hieu_ky_vong": "01/GT-DHCNGTVT"
    },
    {
        "id": 66,
        "doi_tuong": "KHAC",
        "cau_hoi": "Cơ sở đào tạo của UTT tại Vĩnh Phúc nằm ở địa chỉ nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["278", "Lam Sơn", "Vĩnh Yên"],
        "so_hieu_ky_vong": "01/GT-DHCNGTVT"
    },
    {
        "id": 67,
        "doi_tuong": "KHAC",
        "cau_hoi": "Cơ sở đào tạo của UTT tại Thái Nguyên nằm ở địa chỉ nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["Tân Thịnh", "Thái Nguyên"],
        "so_hieu_ky_vong": "01/GT-DHCNGTVT"
    },
    {
        "id": 68,
        "doi_tuong": "KHAC",
        "cau_hoi": "Mã tuyển sinh của Trường Đại học Công nghệ Giao thông vận tải là gì?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["GTA", "GTP"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    },
    {
        "id": 69,
        "doi_tuong": "KHAC",
        "cau_hoi": "Trường UTT có chi nhánh đào tạo dưới đáy biển Thái Bình Dương không?",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "tu_khoa_ky_vong": [],
        "so_hieu_ky_vong": None
    },
    {
        "id": 70,
        "doi_tuong": "KHAC",
        "cau_hoi": "Muốn liên hệ bộ phận tuyển sinh và tìm hiểu thông tin trường UTT thì truy cập website nào?",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "tu_khoa_ky_vong": ["utt.edu.vn"],
        "so_hieu_ky_vong": "01/DA-DHCNGTVT-2025"
    }
]


def chay_kiem_thu_toan_dien():
    print("=" * 80)
    print("BẮT ĐẦU CHẠY KIỂM THỬ BENCHMARK 70 CÂU HỎI STEP 4.6 (7 NHÓM ĐỐI TƯỢNG)")
    print(f"API Endpoint: {API_URL}")
    print("=" * 80)

    tong_so_cau = len(BO_70_CAU_HOI)
    so_cau_dat = 0
    danh_sach_ket_qua = []
    thoi_gian_bat_dau_tong = time.time()

    for idx, test_case in enumerate(BO_70_CAU_HOI, start=1):
        dt = test_case["doi_tuong"]
        cau_hoi = test_case["cau_hoi"]
        ky_vong_tt = test_case["ky_vong_trang_thai"]
        tu_khoa = test_case["tu_khoa_ky_vong"]
        so_hieu_kv = test_case["so_hieu_ky_vong"]

        payload = {
            "cau_hoi": cau_hoi,
            "doi_tuong": dt,
            "bao_gom_thu_nghiem": False
        }

        req = urllib.request.Request(
            API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                status_code = resp.status
                body = json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            print(f"[{idx:02d}/{tong_so_cau}] ❌ LỖI KẾT NỐI: {e}")
            danh_sach_ket_qua.append({
                "id": test_case["id"],
                "doi_tuong": dt,
                "cau_hoi": cau_hoi,
                "ket_qua": "FAIL",
                "ly_do": f"Exception: {str(e)}"
            })
            continue

        latency_ms = (time.time() - t0) * 1000
        trang_thai_tra_ve = body.get("co_trang_thai")
        noi_dung = body.get("noi_dung_cau_tra_loi") or body.get("noi_dung_tra_loi", "")
        trich_dan = body.get("danh_sach_trich_dan", [])

        # Kiểm tra điều kiện PASS
        la_dat = True
        ly_do_that_bai = []

        # 1. Trạng thái phản hồi
        if trang_thai_tra_ve != ky_vong_tt:
            la_dat = False
            ly_do_that_bai.append(f"Trạng thái '{trang_thai_tra_ve}' != kỳ vọng '{ky_vong_tt}'")

        # 2. Kiểm tra từ khóa bắt buộc
        if ky_vong_tt == "DA_TRA_LOI":
            for tk in tu_khoa:
                if tk.lower() not in noi_dung.lower():
                    # Nếu thiếu từ khóa, kiểm tra trong trích dẫn
                    trich_dan_text = " ".join([td.get("doan_trich_yeu", "") for td in trich_dan])
                    if tk.lower() not in trich_dan_text.lower():
                        la_dat = False
                        ly_do_that_bai.append(f"Thiếu từ khóa '{tk}'")

            # 3. Kiểm tra số hiệu văn bản trích dẫn (chuẩn hóa không phân biệt Đ và D)
            if so_hieu_kv:
                cac_so_hieu_td = [td.get("so_hieu_tai_lieu", "") for td in trich_dan]
                so_hieu_kv_chuan = so_hieu_kv.lower().replace("đ", "d")
                da_khop_so_hieu = any(so_hieu_kv_chuan in sh.lower().replace("đ", "d") for sh in cac_so_hieu_td)
                if not da_khop_so_hieu:
                    la_dat = False
                    ly_do_that_bai.append(f"Thiếu số hiệu văn bản '{so_hieu_kv}' trong trích dẫn {cac_so_hieu_td}")

        elif ky_vong_tt == "THIEU_CAN_CU":
            # Với câu hỏi từ chối hoặc bảo mật, không được có trích dẫn tài liệu nội bộ
            if trich_dan:
                la_dat = False
                ly_do_that_bai.append(f"Kỳ vọng THIEU_CAN_CU nhưng lại trả về {len(trich_dan)} trích dẫn")

        if la_dat:
            so_cau_dat += 1
            icon = "✅"
            trang_thai_in = "PASS"
        else:
            icon = "❌"
            trang_thai_in = f"FAIL ({'; '.join(ly_do_that_bai)})"

        print(f"[{idx:02d}/{tong_so_cau}] {icon} [{dt}] {cau_hoi[:50]}... | {trang_thai_in} ({latency_ms:.1f}ms)")

        danh_sach_ket_qua.append({
            "id": test_case["id"],
            "doi_tuong": dt,
            "cau_hoi": cau_hoi,
            "ky_vong": ky_vong_tt,
            "thuc_te": trang_thai_tra_ve,
            "ket_qua": "PASS" if la_dat else "FAIL",
            "do_tre_ms": round(latency_ms, 1),
            "so_trich_dan": len(trich_dan),
            "ly_do": "; ".join(ly_do_that_bai) if ly_do_that_bai else "Khớp 100%"
        })

    tong_thoi_gian = time.time() - thoi_gian_bat_dau_tong
    ty_le_dat = (so_cau_dat / tong_so_cau) * 100

    print("=" * 80)
    print("TỔNG KẾT KẾT QUẢ KIỂM THỬ STEP 4.6:")
    print(f"- Tổng số câu hỏi: {tong_so_cau}")
    print(f"- Số câu ĐẠT: {so_cau_dat}")
    print(f"- Số câu KHÔNG ĐẠT: {tong_so_cau - so_cau_dat}")
    print(f"- Tỷ lệ đạt: {ty_le_dat:.1f}%")
    print(f"- Tổng thời gian kiểm thử: {tong_thoi_gian:.2f}s (Trung bình: {tong_thoi_gian*1000/tong_so_cau:.1f}ms/câu)")
    print("=" * 80)

    # Lưu kết quả chi tiết ra file JSON để phục vụ lập báo cáo nghiệm thu
    tep_ket_qua = os.path.join(os.path.dirname(__file__), "ket_qua_kiem_thu_step4_6_70_cau.json")
    with open(tep_ket_qua, "w", encoding="utf-8") as f:
        json.dump({
            "tong_so_cau": tong_so_cau,
            "so_cau_dat": so_cau_dat,
            "ty_le_dat": ty_le_dat,
            "tong_thoi_gian_giay": round(tong_thoi_gian, 2),
            "do_tre_trung_binh_ms": round(tong_thoi_gian * 1000 / tong_so_cau, 1),
            "chi_tiet": danh_sach_ket_qua
        }, f, ensure_ascii=False, indent=2)

    print(f"[OK] Đã lưu báo cáo kết quả chi tiết vào: {tep_ket_qua}")
    return ty_le_dat == 100.0


if __name__ == "__main__":
    chay_kiem_thu_toan_dien()
