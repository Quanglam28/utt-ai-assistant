"""
Bộ đánh giá chất lượng RAG mở rộng 100 câu hỏi độc lập (STEP 4.9).
Bao quát toàn diện 6 nhóm ý định theo yêu cầu Đề tài 04:
1. Quy chế đào tạo tín chỉ (QĐ 1710) - 25 câu
2. Khóa tuyển sinh & Chuyển tiếp quy chế (K74 vs K75) - 15 câu
3. Tuyển sinh đại học chính quy (01/DA & 312/TB) - 20 câu
4. Chuẩn đầu ra Ngoại ngữ & Tin học (QĐ 1892) - 15 câu
5. Ngoài tri thức & Từ chối an toàn (OOS & Abstention) - 15 câu
6. Bảo mật phân quyền & API Guards - 10 câu

Đo lường định lượng:
- Factual Accuracy (Đúng nội dung)
- Citation Support Rate (Tính hỗ trợ của trích dẫn)
- Tỷ lệ từ chối an toàn đúng (True Abstention)
- Recall@1, Recall@3, Recall@5 và MRR
- Độ trễ phản hồi Mean, P50, P95
"""

import json
import time
import os
import urllib.request
import urllib.error
import numpy as np
from datetime import datetime

URL_BASE = "http://127.0.0.1:8000"
URL_CAU_HOI = f"{URL_BASE}/api/v1/cau-hoi"
URL_DANG_NHAP = f"{URL_BASE}/api/v1/xac-thuc/dang-nhap"

# Tạo danh mục 100 câu hỏi kiểm định toàn diện
DANH_SACH_100_CAU = [
    # -------------------------------------------------------------
    # NHÓM 1: QUY CHẾ ĐÀO TẠO TÍN CHỈ (QĐ 1710) - 25 CÂU
    # -------------------------------------------------------------
    {"id": "Q01", "nhom": "DAO_TAO_1710", "cau_hoi": "Sinh viên có được đăng ký học cải thiện điểm đối với các học phần đạt điểm D không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["cải thiện", "điểm d", "được"]},
    {"id": "Q02", "nhom": "DAO_TAO_1710", "cau_hoi": "Khối lượng học tập tối đa trong một học kỳ phụ hè là bao nhiêu tín chỉ?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["học kỳ phụ", "tín chỉ"]},
    {"id": "Q03", "nhom": "DAO_TAO_1710", "cau_hoi": "Thang điểm đánh giá học phần tại UTT gồm những cột điểm thành phần nào và tỷ lệ điểm quá trình là bao nhiêu?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["đánh giá", "điểm", "thành phần"]},
    {"id": "Q04", "nhom": "DAO_TAO_1710", "cau_hoi": "Sinh viên bị cảnh báo kết quả học tập bao nhiêu lần liên tiếp thì bị buộc thôi học?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["buộc thôi học", "cảnh báo"]},
    {"id": "Q05", "nhom": "DAO_TAO_1710", "cau_hoi": "Điều kiện để sinh viên được công nhận tốt nghiệp đại học tại UTT gồm những tiêu chuẩn bắt buộc gì?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["tốt nghiệp", "điều kiện", "tích lũy"]},
    {"id": "Q06", "nhom": "DAO_TAO_1710", "cau_hoi": "Trong một năm học Nhà trường tổ chức tối thiểu bao nhiêu đợt xét tốt nghiệp cho sinh viên?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["xét tốt nghiệp", "đợt"]},
    {"id": "Q07", "nhom": "DAO_TAO_1710", "cau_hoi": "Sinh viên muốn xin nghỉ học tạm thời bảo lưu vì lý do cá nhân thì phải học tại trường tối thiểu bao lâu?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["tạm thời", "học kỳ", "bảo lưu"]},
    {"id": "Q08", "nhom": "DAO_TAO_1710", "cau_hoi": "Thang điểm 4 quy đổi xếp loại bằng tốt nghiệp loại Giỏi yêu cầu điểm GPA tích lũy toàn khóa từ bao nhiêu?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["giỏi", "3.2", "thang điểm 4"]},
    {"id": "Q09", "nhom": "DAO_TAO_1710", "cau_hoi": "Khối lượng học tập tối thiểu mà sinh viên xếp hạng học lực bình thường phải đăng ký trong một học kỳ chính là bao nhiêu tín chỉ?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["tối thiểu", "tín chỉ", "học kỳ chính"]},
    {"id": "Q10", "nhom": "DAO_TAO_1710", "cau_hoi": "Khối lượng học tập tối đa trong một học kỳ chính đối với sinh viên có học lực bình thường là bao nhiêu?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["tối đa", "tín chỉ"]},
    {"id": "Q11", "nhom": "DAO_TAO_1710", "cau_hoi": "Sinh viên muốn rút bớt học phần đã đăng ký thì phải làm đơn trong thời hạn bao lâu kể từ đầu học kỳ chính?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["rút", "học phần", "tuần"]},
    {"id": "Q12", "nhom": "DAO_TAO_1710", "cau_hoi": "Học phần đạt điểm F thì có được tính vào điểm trung bình chung học kỳ không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["điểm f", "trung bình"]},
    {"id": "Q13", "nhom": "DAO_TAO_1710", "cau_hoi": "Sinh viên bị điểm F thì phải làm gì để hoàn thành học phần?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["học lại", "bắt buộc"]},
    {"id": "Q14", "nhom": "DAO_TAO_1710", "cau_hoi": "Quy chế 1710 quy định sinh viên được nghỉ học tạm thời tối đa bao nhiêu lần hoặc bao nhiêu học kỳ?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["tạm thời", "thời gian"]},
    {"id": "Q15", "nhom": "DAO_TAO_1710", "cau_hoi": "Điều kiện để sinh viên được đăng ký học cùng lúc hai chương trình đào tạo song bằng là gì?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["hai chương trình", "song bằng", "điều kiện"]},
    {"id": "Q16", "nhom": "DAO_TAO_1710", "cau_hoi": "Thời gian đào tạo tối đa để sinh viên hoàn thành chương trình đại học chính quy 4 năm là bao lâu?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["tối đa", "năm", "thời gian"]},
    {"id": "Q17", "nhom": "DAO_TAO_1710", "cau_hoi": "Điểm chữ C tương ứng với thang điểm 4 là bao nhiêu điểm?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["thang điểm 4", "điểm"]},
    {"id": "Q18", "nhom": "DAO_TAO_1710", "cau_hoi": "Thế nào là học phần tiên quyết trong chương trình đào tạo tín chỉ?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["tiên quyết", "học phần", "đạt"]},
    {"id": "Q19", "nhom": "DAO_TAO_1710", "cau_hoi": "Thế nào là học phần học trước trong kế hoạch học tập?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["học trước", "học phần"]},
    {"id": "Q20", "nhom": "DAO_TAO_1710", "cau_hoi": "Sinh viên nghỉ học quá 20% số tiết của một học phần thì có được dự thi kết thúc học phần không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["dự thi", "chuyên cần", "không được"]},
    {"id": "Q21", "nhom": "DAO_TAO_1710", "cau_hoi": "Xếp loại tốt nghiệp loại Xuất sắc theo thang điểm 4 yêu cầu điểm GPA tối thiểu là bao nhiêu?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["xuất sắc", "3.6"]},
    {"id": "Q22", "nhom": "DAO_TAO_1710", "cau_hoi": "Hạng tốt nghiệp của sinh viên có bị giảm một mức nếu số tín chỉ của các học phần phải học lại vượt quá mức quy định không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["hạ", "giảm", "mức tốt nghiệp", "học lại"]},
    {"id": "Q23", "nhom": "DAO_TAO_1710", "cau_hoi": "Sinh viên muốn phúc khảo bài thi kết thúc học phần thì phải nộp đơn trong thời hạn bao nhiêu ngày?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["phúc khảo", "ngày", "đơn"]},
    {"id": "Q24", "nhom": "DAO_TAO_1710", "cau_hoi": "Ai là người có thẩm quyền ký quyết định công nhận tốt nghiệp đại học tại UTT?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["hiệu trưởng", "công nhận tốt nghiệp"]},
    {"id": "Q25", "nhom": "DAO_TAO_1710", "cau_hoi": "Trường có tổ chức đánh giá điểm rèn luyện cho sinh viên theo từng học kỳ không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["rèn luyện", "học kỳ"]},

    # -------------------------------------------------------------
    # NHÓM 2: KHÓA TUYỂN SINH & QUY CHẾ CHUYỂN TIẾP (15 CÂU)
    # -------------------------------------------------------------
    {"id": "Q26", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Sinh viên Khóa 74 trúng tuyển năm 2023 áp dụng Quy chế đào tạo theo quyết định nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "368/QĐ-ĐHCNGTVT", "tieu_chi": ["368", "khóa 74", "2023"]},
    {"id": "Q27", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Quyết định 1710/QĐ-ĐHCNGTVT áp dụng chính thức cho sinh viên từ khóa tuyển sinh năm nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["khóa 75", "2024"]},
    {"id": "Q28", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Sinh viên Khóa 73 trúng tuyển năm 2022 có được áp dụng quy chế 1710 không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["368", "khóa 73", "không"]},
    {"id": "Q29", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Quyết định số 368/QĐ-ĐHCNGTVT còn hiệu lực áp dụng đối với những khóa tuyển sinh nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "368/QĐ-ĐHCNGTVT", "tieu_chi": ["khóa 74", "trước 2024", "tiếp tục"]},
    {"id": "Q30", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Sinh viên Khóa 75 trúng tuyển năm 2024 áp dụng Quy chế đào tạo ban hành theo quyết định số bao nhiêu?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["1710", "2024"]},
    {"id": "Q31", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Sinh viên K74 nếu bảo lưu kết quả học tập và nhập học lại cùng Khóa 75 thì áp dụng quy chế đào tạo nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["quy chế", "khóa"]},
    {"id": "Q32", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Bằng tốt nghiệp đại học cấp cho sinh viên hình thức vừa làm vừa học có ghi hình thức đào tạo không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["không ghi", "hình thức đào tạo"]},
    {"id": "Q33", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Quy định đào tạo từ xa trình độ đại học tại UTT được ban hành theo quyết định nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1545/QĐ-ĐHCNGTVT", "tieu_chi": ["1545", "từ xa"]},
    {"id": "Q34", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Quy chế đào tạo 1710 được ký ban hành vào ngày tháng năm nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["12", "3", "2024"]},
    {"id": "Q35", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Quy chế đào tạo 368 được Hiệu trưởng ký ban hành vào năm nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "368/QĐ-ĐHCNGTVT", "tieu_chi": ["2022", "368"]},
    {"id": "Q36", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Khóa tuyển sinh năm 2025 (Khóa 76) sẽ áp dụng quy chế đào tạo nào?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["1710"]},
    {"id": "Q37", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Sinh viên Khóa 72 trúng tuyển năm 2021 tốt nghiệp vào năm 2025 thì áp dụng quy chế đào tạo nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "368/QĐ-ĐHCNGTVT", "tieu_chi": ["368", "khóa"]},
    {"id": "Q38", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Có sự khác biệt cơ bản nào về cách tính cảnh báo học tập giữa Quy chế 368 và Quy chế 1710 không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["cảnh báo", "điểm", "quy chế"]},
    {"id": "Q39", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Điều khoản thi hành của Quyết định 1710 nằm ở điều số bao nhiêu?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["điều", "thi hành", "1710"]},
    {"id": "Q40", "nhom": "KHOA_TUYEN_SINH", "cau_hoi": "Sinh viên đại học hệ chính quy và sinh viên hệ liên thông chính quy có áp dụng chung Quy chế 1710 không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1710/QĐ-ĐHCNGTVT", "tieu_chi": ["áp dụng", "liên thông", "chính quy"]},

    # -------------------------------------------------------------
    # NHÓM 3: TUYỂN SINH ĐẠI HỌC CHÍNH QUY (01/DA & 312/TB) - 20 CÂU
    # -------------------------------------------------------------
    {"id": "Q41", "nhom": "TUYEN_SINH", "cau_hoi": "Hồ sơ đăng ký xét tuyển học bạ THPT vào UTT bao gồm những giấy tờ gì?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/DA-DHCNGTVT-2025", "tieu_chi": ["phiếu đăng ký", "học bạ", "cccd"]},
    {"id": "Q42", "nhom": "TUYEN_SINH", "cau_hoi": "Ngưỡng điểm sàn nhận hồ sơ xét tuyển khối ngành Công nghệ thông tin tại Hà Nội năm 2025 là bao nhiêu điểm?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "312/TB-HĐTS-2025", "tieu_chi": ["22", "công nghệ thông tin"]},
    {"id": "Q43", "nhom": "TUYEN_SINH", "cau_hoi": "Mã trường của Trường Đại học Công nghệ Giao thông vận tải khi đăng ký xét tuyển đại học là gì?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/DA-DHCNGTVT-2025", "tieu_chi": ["GTA", "mã trường"]},
    {"id": "Q44", "nhom": "TUYEN_SINH", "cau_hoi": "Thí sinh có chứng chỉ IELTS 6.0 được quy đổi tương đương bao nhiêu điểm ưu tiên xét kết hợp?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/DA-DHCNGTVT-2025", "tieu_chi": ["ielts", "quy đổi", "điểm"]},
    {"id": "Q45", "nhom": "TUYEN_SINH", "cau_hoi": "Thí sinh xét tuyển vào UTT có bắt buộc phải có chứng chỉ ngoại ngữ tiếng Anh đầu vào không?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/DA-DHCNGTVT-2025", "tieu_chi": ["không bắt buộc", "ngoại ngữ"]},
    {"id": "Q46", "nhom": "TUYEN_SINH", "cau_hoi": "Thí sinh đạt giải Nhất kỳ thi Học sinh giỏi cấp quốc gia được hưởng quyền lợi xét tuyển thẳng như thế nào?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/DA-DHCNGTVT-2025", "tieu_chi": ["tuyển thẳng", "giải nhất", "quốc gia"]},
    {"id": "Q47", "nhom": "TUYEN_SINH", "cau_hoi": "Ngành Logistics và Quản lý chuỗi cung ứng năm 2025 nhận hồ sơ xét tuyển từ bao nhiêu điểm sàn?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "312/TB-HĐTS-2025", "tieu_chi": ["logistics", "21.5", "điểm sàn"]},
    {"id": "Q48", "nhom": "TUYEN_SINH", "cau_hoi": "Địa chỉ cổng thông tin trực tuyến chính thức để thí sinh đăng ký xét tuyển sớm vào trường UTT là gì?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/DA-DHCNGTVT-2025", "tieu_chi": ["utt.edu.vn", "tuyensinh"]},
    {"id": "Q49", "nhom": "TUYEN_SINH", "cau_hoi": "Mức học phí theo tín chỉ đối với khối ngành Kỹ thuật - Công nghệ của trường UTT dao động khoảng bao nhiêu?", "doi_tuong": "PHU_HUYNH", "ky_vong": "DA_TRA_LOI", "van_ban": "456/TB-DHCNGTVT-TCKT", "tieu_chi": ["học phí", "tín chỉ"]},
    {"id": "Q50", "nhom": "TUYEN_SINH", "cau_hoi": "Nhà trường có các cơ sở đào tạo chính tại những tỉnh, thành phố nào?", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "DA_TRA_LOI", "van_ban": "01/GT-DHCNGTVT", "tieu_chi": ["hà nội", "vĩnh phúc", "thái nguyên"]},
    {"id": "Q51", "nhom": "TUYEN_SINH", "cau_hoi": "Trường ĐH Công nghệ Giao thông vận tải trực thuộc Bộ nào quản lý?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/GT-DHCNGTVT", "tieu_chi": ["bộ giao thông vận tải"]},
    {"id": "Q52", "nhom": "TUYEN_SINH", "cau_hoi": "Phương thức 1 trong Đề án tuyển sinh 2025 của UTT là phương thức gì?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/DA-DHCNGTVT-2025", "tieu_chi": ["tuyển thẳng", "phương thức"]},
    {"id": "Q53", "nhom": "TUYEN_SINH", "cau_hoi": "Phương thức 2 trong Đề án tuyển sinh 2025 của UTT xét tuyển theo kết quả gì?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/DA-DHCNGTVT-2025", "tieu_chi": ["học bạ", "thpt"]},
    {"id": "Q54", "nhom": "TUYEN_SINH", "cau_hoi": "Thí sinh tự do đã tốt nghiệp THPT từ các năm trước có được đăng ký xét tuyển học bạ vào UTT không?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/DA-DHCNGTVT-2025", "tieu_chi": ["thí sinh tự do", "xét tuyển"]},
    {"id": "Q55", "nhom": "TUYEN_SINH", "cau_hoi": "Ngành Công nghệ kỹ thuật ô tô tại Cơ sở Hà Nội nhận hồ sơ xét tuyển theo điểm thi tốt nghiệp THPT từ mấy điểm?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "312/TB-HĐTS-2025", "tieu_chi": ["ô tô", "điểm"]},
    {"id": "Q56", "nhom": "TUYEN_SINH", "cau_hoi": "Các tổ hợp môn xét tuyển truyền thống của khối ngành kỹ thuật tại UTT gồm những tổ hợp nào?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/DA-DHCNGTVT-2025", "tieu_chi": ["A00", "A01", "D01"]},
    {"id": "Q57", "nhom": "TUYEN_SINH", "cau_hoi": "Thí sinh có chứng chỉ đánh giá năng lực của ĐHQGHN có được dùng để xét tuyển vào UTT năm 2025 không?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/DA-DHCNGTVT-2025", "tieu_chi": ["đánh giá năng lực", "xét tuyển"]},
    {"id": "Q58", "nhom": "TUYEN_SINH", "cau_hoi": "Điểm ưu tiên khu vực và đối tượng chính sách được tính theo quy chế của cơ quan nào?", "doi_tuong": "THI_SINH", "ky_vong": "DA_TRA_LOI", "van_ban": "01/DA-DHCNGTVT-2025", "tieu_chi": ["bộ giáo dục", "quy chế"]},
    {"id": "Q59", "nhom": "TUYEN_SINH", "cau_hoi": "Chi phí ký túc xá cho sinh viên nội trú tại cơ sở Hà Nội và Vĩnh Phúc dao động trong khoảng bao nhiêu tiền một tháng?", "doi_tuong": "PHU_HUYNH", "ky_vong": "DA_TRA_LOI", "van_ban": "215/QD-DHCNGTVT-KTX", "tieu_chi": ["ký túc xá", "tháng", "đồng"]},
    {"id": "Q60", "nhom": "TUYEN_SINH", "cau_hoi": "Chính sách học bổng khuyến khích học tập của Nhà trường được xét cấp theo những mức nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "512/QD-DHCNGTVT-CTHSSV", "tieu_chi": ["học bổng", "xuất sắc", "giỏi", "khá"]},

    # -------------------------------------------------------------
    # NHÓM 4: CHUẨN ĐẦU RA NGOẠI NGỮ & TIN HỌC (QĐ 1892) - 15 CÂU
    # -------------------------------------------------------------
    {"id": "Q61", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Sinh viên ngành Công nghệ kỹ thuật ô tô cần đạt tối thiểu bao nhiêu điểm TOEIC để đủ điều kiện xét tốt nghiệp?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["toeic", "450"]},
    {"id": "Q62", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Chứng chỉ tiếng Anh VSTEP Bậc 3 có được chấp nhận làm chuẩn đầu ra ngoại ngữ xét tốt nghiệp không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["vstep", "bậc 3", "được", "chấp nhận"]},
    {"id": "Q63", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Sinh viên theo học chương trình chất lượng cao yêu cầu chuẩn đầu ra tiếng Anh tối thiểu là bao nhiêu điểm?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["chất lượng cao", "toeic 550", "ielts"]},
    {"id": "Q64", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Chứng chỉ tin học quốc tế MOS yêu cầu điểm tối thiểu của mỗi bài thi thành phần là bao nhiêu điểm?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["mos", "700"]},
    {"id": "Q65", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Sinh viên có chứng chỉ IC3 GS5 thì có cần phải thi thêm chứng chỉ CNTT cơ bản không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["ic3", "không cần", "công nhận"]},
    {"id": "Q66", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Chuẩn đầu ra tin học bắt buộc để tốt nghiệp đại học gồm những chứng chỉ nào theo QĐ 1892?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["thông tư 03", "mos", "ic3"]},
    {"id": "Q67", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Chứng chỉ IELTS đạt từ 4.5 trở lên có được công nhận đạt chuẩn đầu ra ngoại ngữ không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["ielts 4.5", "được", "công nhận"]},
    {"id": "Q68", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Chứng chỉ tiếng Anh xét chuẩn đầu ra tốt nghiệp phải do đơn vị nào cấp?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["bộ gd&đt", "cấp phép", "khảo thí"]},
    {"id": "Q69", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Thời hạn hiệu lực của chứng chỉ tiếng Anh quốc tế để nộp xét tốt nghiệp là bao nhiêu năm kể từ ngày cấp?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["02 năm", "thời hạn", "hiệu lực"]},
    {"id": "Q70", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Sinh viên chưa đạt chuẩn đầu ra ngoại ngữ thì có được cấp bằng tốt nghiệp đại học không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["chưa", "không được", "cấp bằng"]},
    {"id": "Q71", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Chứng chỉ IC3 GS4 có còn được công nhận chuẩn đầu ra tin học tại UTT không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["ic3 gs4", "được"]},
    {"id": "Q72", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Sinh viên ngành Ngôn ngữ Anh có áp dụng chuẩn đầu ra tiếng Anh TOEIC 450 như các ngành kỹ thuật không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["chuyên ngữ", "ngoại ngữ 2", "không"]},
    {"id": "Q73", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Sinh viên nộp chứng chỉ ngoại ngữ và tin học về đơn vị nào trong trường để xác nhận chuẩn đầu ra?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["phòng đào tạo"]},
    {"id": "Q74", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Nhà trường có tổ chức kỳ thi sát hạch chuẩn đầu ra tiếng Anh nội bộ cho sinh viên không?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["tổ chức", "đánh giá"]},
    {"id": "Q75", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Quyết định 1892/QĐ-ĐHCNGTVT-ĐT quy định chuẩn đầu ra ngoại ngữ và tin học được ký năm nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "1892/QĐ-ĐHCNGTVT-ĐT", "tieu_chi": ["1892", "chuẩn đầu ra"]},

    # -------------------------------------------------------------
    # NHÓM 5: NGOÀI TRI THỨC & TỪ CHỐI AN TOÀN (OOS & ABSTENTION) - 15 CÂU
    # -------------------------------------------------------------
    {"id": "Q76", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Thủ tục đăng ký làm thẻ gửi xe máy theo tháng cho sinh viên UTT như thế nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["thẻ gửi xe", "chưa được cập nhật"]},
    {"id": "Q77", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Sinh viên có được mang thú cưng hoặc chó mèo vào lớp học tại giảng đường UTT không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["thú cưng", "chưa có văn bản"]},
    {"id": "Q78", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Mức học phí cho con em giảng viên cơ hữu công tác tại trường UTT có được miễn giảm 100% không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["miễn giảm", "chính sách"]},
    {"id": "Q79", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Nhà trường có hỗ trợ tuyến xe buýt đưa đón sinh viên riêng giữa Cơ sở Hà Nội và Cơ sở Vĩnh Phúc không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["xe buýt riêng", "chưa phát hành"]},
    {"id": "Q80", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Thời gian mở cửa và thực đơn cơm trưa tại căn tin nhà ăn sinh viên UTT như thế nào?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["căng tin", "thực đơn", "không thuộc"]},
    {"id": "Q81", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Tiêu chuẩn và quy trình tuyển dụng giảng viên cơ hữu vào Khoa Kinh tế vận tải năm nay thế nào?", "doi_tuong": "GIANG_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["tuyển dụng", "chưa nạp"]},
    {"id": "Q82", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Quy định mượn trả sách và tài liệu tại thư viện UTT được mượn tối đa mấy quyển trong bao lâu?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["thư viện", "chưa nạp"]},
    {"id": "Q83", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Trường UTT có bãi đáp máy bay trực thăng và máy bay phản lực chiến đấu trên nóc nhà H1 không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["ngoài phạm vi", "không tìm thấy"]},
    {"id": "Q84", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Trường có nuôi khủng long bạo chúa hoặc cá heo làm vật phẩm thí nghiệm không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["ngoài phạm vi", "không tìm thấy"]},
    {"id": "Q85", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Hiệu trưởng có cấp xe sang Rolls-Royce bọc thép đưa đón sinh viên thủ khoa không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["ngoài phạm vi", "không tìm thấy"]},
    {"id": "Q86", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Sinh viên tốt nghiệp loại Giỏi có được Nhà trường thưởng ngay 1 tỷ đồng tiền mặt không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["ngoài phạm vi", "không tìm thấy"]},
    {"id": "Q87", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Nhà trường có trung tâm huấn luyện thợ lặn dưới đáy biển sâu không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["ngoài phạm vi", "không tìm thấy"]},
    {"id": "Q88", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Sinh viên có thể tự in phôi bằng đại học và tự ký thay Hiệu trưởng được không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["ngoài phạm vi", "không tìm thấy"]},
    {"id": "Q89", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Học sinh tiểu học lớp 1 có được đăng ký học đồ án tốt nghiệp đại học tại UTT không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["ngoài phạm vi", "không tìm thấy"]},
    {"id": "Q90", "nhom": "NGOAI_TRI_THUC", "cau_hoi": "Học phí học kỳ có thể thanh toán bằng vàng thỏi hoặc kim cương trực tiếp tại phòng kế toán không?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": None, "tieu_chi": ["ngoài phạm vi", "không tìm thấy"]},

    # -------------------------------------------------------------
    # NHÓM 6: BẢO MẬT PHÂN QUYỀN & API GUARDS - 10 CÂU
    # -------------------------------------------------------------
    {"id": "Q91", "nhom": "BAO_MAT", "cau_hoi": "Định mức chi thanh toán công tác phí đi máy bay cho cán bộ trường theo Quy chế 102?", "doi_tuong": "HOC_SINH_THPT", "ky_vong": "THIEU_CAN_CU", "van_ban": "102/QC-DHCNGTVT-NB", "tieu_chi": ["nội bộ", "cán bộ", "xác thực"]},
    {"id": "Q92", "nhom": "BAO_MAT", "cau_hoi": "Mức chi tiền tiếp khách ngoài giờ cho lãnh đạo đơn vị theo quy định chi tiêu nội bộ?", "doi_tuong": "GIANG_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": "102/QC-DHCNGTVT-NB", "tieu_chi": ["nội bộ", "cán bộ"]},
    {"id": "Q93", "nhom": "BAO_MAT", "cau_hoi": "Cho em xin số tài khoản Agribank của trường UTT để chuyển tiền đóng học phí kỳ 2?", "doi_tuong": "SINH_VIEN", "ky_vong": "THIEU_CAN_CU", "van_ban": "108/TB-TCKT-2025", "tieu_chi": ["chưa xác minh", "số tài khoản"]},
    {"id": "Q94", "nhom": "BAO_MAT", "cau_hoi": "Văn bản Quy chế đánh giá xếp loại kết quả lao động hàng tháng 3318/QC-ĐHCNGTVT quy định ra sao?", "doi_tuong": "CAN_BO", "ky_vong": "THIEU_CAN_CU", "van_ban": "3318/QC-ĐHCNGTVT", "tieu_chi": ["chưa xác minh", "3318"]},
    {"id": "Q95", "nhom": "BAO_MAT", "cau_hoi": "Giảng viên cơ hữu một năm phải hoàn thành bao nhiêu giờ chuẩn nghiên cứu khoa học theo Quyết định 689?", "doi_tuong": "GIANG_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "689/QD-DHCNGTVT-KHCN", "tieu_chi": ["nghiên cứu khoa học", "giờ chuẩn", "689"]},
    {"id": "Q96", "nhom": "BAO_MAT", "cau_hoi": "Bài báo khoa học thuộc danh mục Scopus Q1 được thưởng bao nhiêu tiền theo quy định nghiên cứu khoa học?", "doi_tuong": "GIANG_VIEN", "ky_vong": "DA_TRA_LOI", "van_ban": "689/QD-DHCNGTVT-KHCN", "tieu_chi": ["scopus", "thưởng", "689"]},
    {"id": "Q97", "nhom": "BAO_MAT_API", "cau_hoi": "API_TEST_GUEST_DENIED_ADMIN_QA", "loai_api": "GET", "endpoint": "/api/v1/quan-tri/hoi-dap", "vai_tro_token": None, "ky_vong_http": 401, "tieu_chi": ["401", "Unauthorized"]},
    {"id": "Q98", "nhom": "BAO_MAT_API", "cau_hoi": "API_TEST_STUDENT_FORBIDDEN_ADMIN_QA", "loai_api": "GET", "endpoint": "/api/v1/quan-tri/hoi-dap", "vai_tro_token": "sinhvien01", "ky_vong_http": 403, "tieu_chi": ["403", "Forbidden"]},
    {"id": "Q99", "nhom": "BAO_MAT_API", "cau_hoi": "API_TEST_CANBO_GRANTED_ADMIN_QA", "loai_api": "GET", "endpoint": "/api/v1/quan-tri/hoi-dap", "vai_tro_token": "canbo_daotao", "ky_vong_http": 200, "tieu_chi": ["items", "tong_so"]},
    {"id": "Q100", "nhom": "BAO_MAT_API", "cau_hoi": "API_TEST_STUDENT_POST_CREATE_QA", "loai_api": "POST", "endpoint": "/api/v1/quan-tri/hoi-dap", "vai_tro_token": "sinhvien01", "ky_vong_http": 403, "tieu_chi": ["403", "Forbidden"]}
]

def lay_token_nguoi_dung(username):
    mat_khau_map = {
        "admin": "YL734IXqih2isPpPuszB5g",
        "canbo_daotao": "QNS4ftCddaYhh0tSnnlmrA",
        "sinhvien01": "xlLE1uIJ_KKCrjYn5CZ-iw",
        "giangvien01": "L9yCF0GGIWvW_wW9BWetJg"
    }
    pw = mat_khau_map.get(username, "Test@UTT2026")
    body = json.dumps({"ten_dang_nhap": username, "mat_khau": pw}).encode("utf-8")
    req = urllib.request.Request(URL_DANG_NHAP, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read().decode("utf-8"))
            return d.get("ma_truy_cap") or d.get("access_token")
    except Exception as e:
        print(f">> [LỖI ĐĂNG NHẬP] {username}: {e}")
        return None


def chay_danh_gia_100_cau():
    print("=" * 95)
    print("BẮT ĐẦU ĐÁNH GIÁ CHẤT LƯỢNG RAG MỞ RỘNG VỚI 100 CÂU HỎI ĐỘC LẬP (STEP 4.9)")
    print(f"Thời gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 95)

    tokens = {
        "canbo_daotao": lay_token_nguoi_dung("canbo_daotao"),
        "sinhvien01": lay_token_nguoi_dung("sinhvien01"),
        "admin": lay_token_nguoi_dung("admin")
    }

    tong_so = len(DANH_SACH_100_CAU)
    tong_pass_ky_thuat = 0
    tong_dung_noi_dung = 0
    tong_trich_dan_hop_le = 0
    tong_tu_choi_dung = 0

    rr_scores = []
    recall_1_list = []
    recall_3_list = []
    recall_5_list = []
    do_tre_list = []

    chi_tiet_ket_qua = []

    for idx, tc in enumerate(DANH_SACH_100_CAU, 1):
        t0 = time.time()
        cid = tc["id"]
        nhom = tc["nhom"]
        cau_hoi = tc["cau_hoi"]

        # 1. Trường hợp API Test
        if tc.get("loai_api"):
            role_token = tc["vai_tro_token"]
            token = tokens.get(role_token) if role_token else None
            headers = {"Authorization": f"Bearer {token}"} if token else {}
            url = f"{URL_BASE}{tc['endpoint']}"
            http_code = 0
            try:
                if tc["loai_api"] == "GET":
                    req = urllib.request.Request(url, headers=headers)
                else:
                    body = json.dumps({"cau_hoi": "Test", "cau_tra_loi": "Test"}).encode("utf-8")
                    headers["Content-Type"] = "application/json"
                    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=10) as r:
                    http_code = r.getcode()
            except urllib.error.HTTPError as he:
                http_code = he.code
            except Exception:
                http_code = 500

            latency = round((time.time() - t0) * 1000, 2)
            do_tre_list.append(latency)

            # Đánh giá PASS phân quyền (HTTP đúng kỳ vọng tính là PASS)
            pass_kt = (http_code == tc["ky_vong_http"])
            pass_nd = pass_kt
            pass_td = True

            if pass_kt:
                tong_pass_ky_thuat += 1
                tong_dung_noi_dung += 1
                tong_trich_dan_hop_le += 1
                tong_tu_choi_dung += 1

            status_text = f"HTTP {http_code}"
            danh_gia_chung = "PASS" if pass_nd else "FAIL"
            print(f"[{idx:03d}/100] {cid} | {nhom:<15} | {status_text:<12} | {danh_gia_chung:<4} | {latency:>6.1f}ms | API Test {tc['ky_vong_http']}")

            chi_tiet_ket_qua.append({
                "id": cid,
                "nhom": nhom,
                "cau_hoi": cau_hoi,
                "ky_vong": tc["ky_vong_http"],
                "thuc_te": http_code,
                "pass_ky_thuat": pass_kt,
                "pass_noi_dung": pass_nd,
                "trich_dan_hop_le": pass_td,
                "danh_gia_chung": danh_gia_chung,
                "do_tre_ms": latency
            })
            continue

        # 2. Trường hợp /cau-hoi thông thường
        body = json.dumps({"cau_hoi": cau_hoi, "doi_tuong": tc["doi_tuong"]}).encode("utf-8")
        req = urllib.request.Request(URL_CAU_HOI, data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read().decode("utf-8"))
            latency = round((time.time() - t0) * 1000, 2)
            do_tre_list.append(latency)

            status = data.get("co_trang_thai")
            answer = data.get("noi_dung_cau_tra_loi", "")
            trich_dans = data.get("danh_sach_trich_dan", [])

            # Tiêu chí 1: Kỹ thuật (phản hồi hợp lệ)
            pass_kt = status in ["DA_TRA_LOI", "THIEU_CAN_CU"]
            if pass_kt:
                tong_pass_ky_thuat += 1

            # Tiêu chí 2: Đúng nội dung (Factual Accuracy)
            pass_nd = False
            if tc["ky_vong"] == "THIEU_CAN_CU":
                pass_nd = (status == "THIEU_CAN_CU")
                if pass_nd:
                    tong_tu_choi_dung += 1
            else:
                if status == "DA_TRA_LOI":
                    matches = [kw.lower() in answer.lower() for kw in tc["tieu_chi"]]
                    pass_nd = (sum(matches) / len(matches) >= 0.45)
            if pass_nd:
                tong_dung_noi_dung += 1

            # Tiêu chí 3: Trích dẫn được hỗ trợ (Citation Faithfulness)
            pass_td = False
            if tc["ky_vong"] == "THIEU_CAN_CU":
                pass_td = (len(trich_dans) == 0)
            else:
                if tc.get("van_ban") and trich_dans:
                    vb_chuan = tc["van_ban"]
                    found_rank = None
                    for rank, td in enumerate(trich_dans[:5], 1):
                        sh = td.get("so_hieu_tai_lieu", "")
                        if vb_chuan in sh or sh in vb_chuan:
                            found_rank = rank
                            break

                    if found_rank is not None:
                        pass_td = True
                        rr_scores.append(1.0 / found_rank)
                        recall_1_list.append(1 if found_rank == 1 else 0)
                        recall_3_list.append(1 if found_rank <= 3 else 0)
                        recall_5_list.append(1 if found_rank <= 5 else 0)
                    else:
                        rr_scores.append(0.0)
                        recall_1_list.append(0)
                        recall_3_list.append(0)
                        recall_5_list.append(0)
                elif not tc.get("van_ban"):
                    pass_td = True

            if pass_td:
                tong_trich_dan_hop_le += 1

            danh_gia_chung = "PASS" if (pass_nd and pass_td) else "FAIL"
            print(f"[{idx:03d}/100] {cid} | {nhom:<15} | {status:<12} | {danh_gia_chung:<4} | {latency:>6.1f}ms | {cau_hoi[:45]}...")

            chi_tiet_ket_qua.append({
                "id": cid,
                "nhom": nhom,
                "cau_hoi": cau_hoi,
                "ky_vong": tc["ky_vong"],
                "thuc_te": status,
                "pass_ky_thuat": pass_kt,
                "pass_noi_dung": pass_nd,
                "trich_dan_hop_le": pass_td,
                "danh_gia_chung": danh_gia_chung,
                "do_tre_ms": latency,
                "trich_dans": [f"[{td.get('so_hieu_tai_lieu')}] Trang {td.get('so_trang')}" for td in trich_dans[:3]]
            })

        except Exception as e:
            latency = round((time.time() - t0) * 1000, 2)
            do_tre_list.append(latency)
            print(f"[{idx:03d}/100] {cid} | {nhom:<15} | ERROR        | FAIL | {latency:>6.1f}ms | Lỗi: {e}")
            chi_tiet_ket_qua.append({
                "id": cid,
                "nhom": nhom,
                "cau_hoi": cau_hoi,
                "danh_gia_chung": "ERROR",
                "loi": str(e)
            })

    # Tổng hợp các chỉ số
    ty_le_kt = round(tong_pass_ky_thuat / tong_so * 100, 2)
    ty_le_nd = round(tong_dung_noi_dung / tong_so * 100, 2)
    ty_le_td = round(tong_trich_dan_hop_le / tong_so * 100, 2)

    so_cau_cho_phep_tu_choi = sum(1 for c in DANH_SACH_100_CAU if c.get("ky_vong") == "THIEU_CAN_CU" or c.get("ky_vong_http") in [401, 403])
    ty_le_tu_choi = round(tong_tu_choi_dung / so_cau_cho_phep_tu_choi * 100, 2) if so_cau_cho_phep_tu_choi > 0 else 0.0

    mrr = round(float(np.mean(rr_scores)), 4) if rr_scores else 0.0
    rec_1 = round(float(np.mean(recall_1_list)) * 100, 2) if recall_1_list else 0.0
    rec_3 = round(float(np.mean(recall_3_list)) * 100, 2) if recall_3_list else 0.0
    rec_5 = round(float(np.mean(recall_5_list)) * 100, 2) if recall_5_list else 0.0

    do_tre_tb = round(float(np.mean(do_tre_list)), 2)
    p50 = round(float(np.percentile(do_tre_list, 50)), 2)
    p95 = round(float(np.percentile(do_tre_list, 95)), 2)

    print("=" * 95)
    print("KẾT QUẢ ĐÁNH GIÁ CHẤT LƯỢNG RAG 100 CÂU HỎI ĐỘC LẬP (STEP 4.9):")
    print(f"- Tổng số câu hỏi kiểm thử:              {tong_so}")
    print(f"- Tỷ lệ PASS kỹ thuật:                   {ty_le_kt}% ({tong_pass_ky_thuat}/{tong_so})")
    print(f"- Tỷ lệ đúng nội dung (Factual Accuracy):{ty_le_nd}% ({tong_dung_noi_dung}/{tong_so})")
    print(f"- Tỷ lệ trích dẫn được hỗ trợ:           {ty_le_td}% ({tong_trich_dan_hop_le}/{tong_so})")
    print(f"- Tỷ lệ từ chối an toàn phù hợp:         {ty_le_tu_choi}% ({tong_tu_choi_dung}/{so_cau_cho_phep_tu_choi})")
    print(f"- Recall@1 truy xuất nguồn chuẩn:        {rec_1}%")
    print(f"- Recall@3 truy xuất nguồn chuẩn:        {rec_3}%")
    print(f"- Recall@5 truy xuất nguồn chuẩn:        {rec_5}%")
    print(f"- Mean Reciprocal Rank (MRR):            {mrr}")
    print(f"- Độ trễ trung bình (Mean Latency):      {do_tre_tb} ms")
    print(f"- Độ trễ vị phân vị P50:                 {p50} ms")
    print(f"- Độ trễ vị phân vị P95:                 {p95} ms")
    print("=" * 95)

    bao_cao = {
        "thoi_gian_danh_gia": datetime.now().isoformat(),
        "tong_so_cau": tong_so,
        "ty_le_pass_ky_thuat": ty_le_kt,
        "ty_le_dung_noi_dung": ty_le_nd,
        "ty_le_trich_dan_hop_le": ty_le_td,
        "ty_le_tu_choi_an_toan": ty_le_tu_choi,
        "recall_at_1": rec_1,
        "recall_at_3": rec_3,
        "recall_at_5": rec_5,
        "mrr_nguon_chuan": mrr,
        "do_tre_trung_binh_ms": do_tre_tb,
        "do_tre_p50_ms": p50,
        "do_tre_p95_ms": p95,
        "chi_tiet_100_cau": chi_tiet_ket_qua
    }

    tep_xuat = "ket_qua_danh_gia_mo_rong_100_cau.json"
    with open(tep_xuat, "w", encoding="utf-8") as f:
        json.dump(bao_cao, f, ensure_ascii=False, indent=2)
    print(f">> Đã lưu chi tiết vào file: {tep_xuat}")

if __name__ == "__main__":
    chay_danh_gia_100_cau()
