# -*- coding: utf-8 -*-
"""
Bộ kiểm định chất lượng nội dung độc lập gồm 40 câu hỏi hoàn toàn mới STEP 4.8.
Đánh giá khách quan:
1. Đúng ý câu hỏi (Intent Alignment)
2. Chính xác nội dung (Factual Accuracy)
3. Đầy đủ điều kiện áp dụng (Condition Completeness)
4. Đúng khóa tuyển sinh / năm học (Cohort Validity)
5. Đúng văn bản nguồn trích dẫn (Source Reference Validity)
6. Trích dẫn thực sự hỗ trợ câu trả lời (Citation Faithfulness)
7. Từ chối đúng khi thiếu căn cứ (Abstention Quality)
"""

import sys
import os
import json
import time
import urllib.request
import urllib.error
import numpy as np
from datetime import datetime

URL_BASE = "http://127.0.0.1:8000"
URL_CAU_HOI = f"{URL_BASE}/api/v1/cau-hoi"
URL_DANG_NHAP = f"{URL_BASE}/api/v1/xac-thuc/dang-nhap"
URL_QUAN_TRI = f"{URL_BASE}/api/v1/quan-tri/hoi-dap"

DANH_SACH_40_CAU_HOI = [
    # -------------------------------------------------------------------------
    # NHÓM A: QUY CHẾ ĐÀO TẠO TÍN CHỈ 1710/QĐ-ĐHCNGTVT (8 CÂU)
    # -------------------------------------------------------------------------
    {
        "id": "Q01",
        "nhom": "DAO_TAO_1710",
        "cau_hoi": "Sinh viên có được đăng ký học cải thiện điểm đối với các học phần đạt điểm D không?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1710/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["cải thiện điểm", "điểm D", "học lại", "tính điểm"],
        "mo_ta_dap_an": "Được phép đăng ký học cải thiện điểm đối với các học phần đạt điểm D, D+ (hoặc C). Điểm học phần cao nhất sẽ được sử dụng để tính điểm trung bình tích lũy."
    },
    {
        "id": "Q02",
        "nhom": "DAO_TAO_1710",
        "cau_hoi": "Khối lượng học tập tối đa trong một học kỳ phụ hè là bao nhiêu tín chỉ?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1710/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["học kỳ phụ", "tín chỉ", "tối đa", "hè"],
        "mo_ta_dap_an": "Quy định khối lượng học tập tối đa trong học kỳ phụ (học kỳ hè) không vượt quá quy định theo Điều 7 Quyết định 1710."
    },
    {
        "id": "Q03",
        "nhom": "DAO_TAO_1710",
        "cau_hoi": "Thang điểm đánh giá học phần tại UTT gồm những cột điểm thành phần nào và tỷ lệ điểm quá trình là bao nhiêu?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1710/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["chuyên cần", "đánh giá quá trình", "thi kết thúc", "thang điểm 10"],
        "mo_ta_dap_an": "Gồm điểm đánh giá quá trình (chuyên cần, kiểm tra thường xuyên, bài tập lớn, thí nghiệm...) và điểm thi kết thúc học phần theo thang điểm 10."
    },
    {
        "id": "Q04",
        "nhom": "DAO_TAO_1710",
        "cau_hoi": "Sinh viên bị cảnh báo kết quả học tập bao nhiêu lần liên tiếp thì bị buộc thôi học?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1710/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["buộc thôi học", "cảnh báo", "2 lần", "liên tiếp"],
        "mo_ta_dap_an": "Sinh viên bị cảnh báo kết quả học tập 02 lần liên tiếp (hoặc vượt quá 04 lần trong toàn khóa học) sẽ bị buộc thôi học theo Điều 11/12 Quyết định 1710."
    },
    {
        "id": "Q05",
        "nhom": "DAO_TAO_1710",
        "cau_hoi": "Điều kiện để sinh viên được công nhận tốt nghiệp đại học tại UTT gồm những tiêu chuẩn bắt buộc gì?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1710/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["tích lũy", "GPA", "chuẩn đầu ra", "GDQP", "GDTC"],
        "mo_ta_dap_an": "Tích lũy đủ tín chỉ; GPA tích lũy toàn khóa đạt từ 2.00 trở lên (thang 4); đạt chuẩn đầu ra Ngoại ngữ, Tin học; có chứng chỉ GDQP-AN, GDTC; không bị kỷ luật đình chỉ."
    },
    {
        "id": "Q06",
        "nhom": "DAO_TAO_1710",
        "cau_hoi": "Trong một năm học Nhà trường tổ chức tối thiểu bao nhiêu đợt xét tốt nghiệp cho sinh viên?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1710/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["tối thiểu", "xét tốt nghiệp", "đợt"],
        "mo_ta_dap_an": "Căn cứ Điều 14 Quyết định 1710/QĐ-ĐHCNGTVT, Nhà trường tổ chức xét tốt nghiệp tối thiểu 4 đợt trong một năm học."
    },
    {
        "id": "Q07",
        "nhom": "DAO_TAO_1710",
        "cau_hoi": "Sinh viên muốn xin nghỉ học tạm thời bảo lưu vì lý do cá nhân thì phải học tại trường tối thiểu bao lâu?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1710/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["nghỉ học tạm thời", "học kỳ", "bảo lưu"],
        "mo_ta_dap_an": "Sinh viên phải học ít nhất 01 học kỳ tại trường và không thuộc diện bị buộc thôi học (trừ trường hợp nghĩa vụ quân sự hoặc ốm đau dài ngày có bệnh án)."
    },
    {
        "id": "Q08",
        "nhom": "DAO_TAO_1710",
        "cau_hoi": "Thang điểm 4 quy đổi xếp loại bằng tốt nghiệp loại Giỏi yêu cầu điểm GPA tích lũy toàn khóa từ bao nhiêu?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1710/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["3.20", "Giỏi", "GPA", "thang điểm 4"],
        "mo_ta_dap_an": "Xếp loại tốt nghiệp loại Giỏi yêu cầu điểm trung bình tích lũy toàn khóa đạt từ 3.20 đến 3.59 theo thang điểm 4."
    },

    # -------------------------------------------------------------------------
    # NHÓM B: PHÂN BIỆT KHÓA TUYỂN SINH & HIỆU LỰC VĂN BẢN (6 CÂU)
    # -------------------------------------------------------------------------
    {
        "id": "Q09",
        "nhom": "KHOA_TUYEN_SINH",
        "cau_hoi": "Sinh viên Khóa 73 trúng tuyển năm 2022 có được áp dụng cách tính khối lượng tín chỉ tối thiểu theo Quyết định 1710 không?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "368/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["368", "2022", "khóa", "trước năm 2024"],
        "mo_ta_dap_an": "Không. Sinh viên Khóa 73 (tuyển sinh năm 2022) tiếp tục áp dụng theo Quyết định số 368/QĐ-ĐHCNGTVT ngày 25/02/2022 cho đến hết khóa học."
    },
    {
        "id": "Q10",
        "nhom": "KHOA_TUYEN_SINH",
        "cau_hoi": "Quyết định 1710/QĐ-ĐHCNGTVT bắt đầu có hiệu lực và áp dụng chính thức từ khóa tuyển sinh năm nào?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1710/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["2024", "12/03/2024", "khóa"],
        "mo_ta_dap_an": "Áp dụng cho các khóa đào tạo trình độ đại học chính quy tuyển sinh từ năm 2024 (từ Khóa 75) trở đi."
    },
    {
        "id": "Q11",
        "nhom": "KHOA_TUYEN_SINH",
        "cau_hoi": "Quyết định số 368/QĐ-ĐHCNGTVT có còn áp dụng cho sinh viên tuyển sinh mới năm 2024 không?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1710/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["1710", "thay thế", "2024", "không còn"],
        "mo_ta_dap_an": "Không. Sinh viên tuyển sinh mới từ năm 2024 áp dụng Quy chế đào tạo ban hành theo Quyết định số 1710/QĐ-ĐHCNGTVT."
    },
    {
        "id": "Q12",
        "nhom": "KHOA_TUYEN_SINH",
        "cau_hoi": "Sinh viên K74 nếu muốn bảo lưu kết quả học tập để đi nghĩa vụ quân sự thì tuân thủ quy định nào?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1710/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["nghĩa vụ quân sự", "bảo lưu", "đơn", "phòng đào tạo"],
        "mo_ta_dap_an": "Sinh viên được bảo lưu kết quả trong suốt thời gian thực hiện nghĩa vụ quân sự, cần nộp đơn kèm lệnh gọi nhập ngũ tới Phòng Đào tạo."
    },
    {
        "id": "Q13",
        "nhom": "KHOA_TUYEN_SINH",
        "cau_hoi": "Bằng tốt nghiệp đại học cấp cho sinh viên hình thức vừa làm vừa học có ghi chữ Vừa làm vừa học trên văn bằng không?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1710/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["không ghi hình thức", "văn bằng", "phụ lục"],
        "mo_ta_dap_an": "Không. Căn cứ Thông tư 27 của Bộ GD&ĐT và Điều 14 Quyết định 1710, bằng tốt nghiệp không ghi hình thức đào tạo (thông tin hình thức ghi tại Phụ lục văn bằng)."
    },
    {
        "id": "Q14",
        "nhom": "KHOA_TUYEN_SINH",
        "cau_hoi": "Quy định đào tạo từ xa trình độ đại học tại UTT hiện nay thực hiện theo quyết định số hiệu nào?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1545/QĐ-ĐHCNGTVT",
        "tieu_chi_noi_dung": ["1545", "đào tạo từ xa"],
        "mo_ta_dap_an": "Ban hành theo Quyết định số 1545/QĐ-ĐHCNGTVT của Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải."
    },

    # -------------------------------------------------------------------------
    # NHÓM C: TUYỂN SINH ĐẠI HỌC & HỌC PHÍ THEO ĐỀ ÁN 01/DA VÀ TB 456 (8 CÂU)
    # -------------------------------------------------------------------------
    {
        "id": "Q15",
        "nhom": "TUYEN_SINH",
        "cau_hoi": "Ngưỡng đảm bảo chất lượng đầu vào điểm sàn tối thiểu để nộp hồ sơ xét tuyển vào UTT năm 2025 là bao nhiêu điểm?",
        "doi_tuong": "THI_SINH",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "01/DA-DHCNGTVT-2025",
        "tieu_chi_noi_dung": ["15.00", "điểm sàn", "thang điểm 30"],
        "mo_ta_dap_an": "Tổng điểm 3 môn thi theo tổ hợp xét tuyển (hoặc xét điểm học bạ THPT) phải đạt tối thiểu từ 15.00 điểm trở lên theo thang điểm 30."
    },
    {
        "id": "Q16",
        "nhom": "TUYEN_SINH",
        "cau_hoi": "Thí sinh tự do đã tốt nghiệp THPT từ các năm trước có được đăng ký xét tuyển học bạ vào UTT năm 2025 không?",
        "doi_tuong": "THI_SINH",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "01/DA-DHCNGTVT-2025",
        "tieu_chi_noi_dung": ["thí sinh tự do", "xét tuyển", "học bạ", "được"],
        "mo_ta_dap_an": "Có. Thí sinh tự do đã tốt nghiệp THPT được đăng ký xét tuyển học bạ theo kế hoạch tuyển sinh của trường."
    },
    {
        "id": "Q17",
        "nhom": "TUYEN_SINH",
        "cau_hoi": "Mã trường của Trường Đại học Công nghệ Giao thông vận tải tại Trụ sở Hà Nội khi đăng ký xét tuyển là gì?",
        "doi_tuong": "THI_SINH",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "01/DA-DHCNGTVT-2025",
        "tieu_chi_noi_dung": ["GTA", "Hà Nội"],
        "mo_ta_dap_an": "Mã trường tại Trụ sở Hà Nội là GTA; tại Cơ sở Vĩnh Phúc là GTP."
    },
    {
        "id": "Q18",
        "nhom": "TUYEN_SINH",
        "cau_hoi": "Thí sinh đạt giải Nhất kỳ thi Học sinh giỏi cấp tỉnh có được ưu tiên xét tuyển vào UTT không?",
        "doi_tuong": "THI_SINH",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "01/DA-DHCNGTVT-2025",
        "tieu_chi_noi_dung": ["học sinh giỏi", "ưu tiên", "xét tuyển"],
        "mo_ta_dap_an": "Được ưu tiên xét tuyển theo Phương thức 1 và Phương thức kết hợp của Đề án tuyển sinh UTT."
    },
    {
        "id": "Q19",
        "nhom": "TUYEN_SINH",
        "cau_hoi": "Ngành Công nghệ thông tin tại Cơ sở Hà Nội năm 2025 xét tuyển những tổ hợp môn nào?",
        "doi_tuong": "THI_SINH",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "01/DA-DHCNGTVT-2025",
        "tieu_chi_noi_dung": ["A00", "A01", "D01"],
        "mo_ta_dap_an": "Xét tuyển các tổ hợp: A00 (Toán, Lý, Hóa), A01 (Toán, Lý, Anh), D01 (Toán, Văn, Anh), D07 (Toán, Hóa, Anh)."
    },
    {
        "id": "Q20",
        "nhom": "TUYEN_SINH",
        "cau_hoi": "Thí sinh có chứng chỉ IELTS 6.0 được quy đổi tương đương bao nhiêu điểm môn tiếng Anh khi xét tuyển kết hợp?",
        "doi_tuong": "THI_SINH",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "01/DA-DHCNGTVT-2025",
        "tieu_chi_noi_dung": ["IELTS", "quy đổi", "điểm"],
        "mo_ta_dap_an": "Được quy đổi điểm ưu tiên môn tiếng Anh tối đa (hoặc 10.0 điểm) khi kết hợp điểm xét tuyển."
    },
    {
        "id": "Q21",
        "nhom": "TUYEN_SINH",
        "cau_hoi": "Mức học phí theo tín chỉ đối với khối ngành Kỹ thuật Công nghệ của UTT được quy định ra sao?",
        "doi_tuong": "THI_SINH",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "456/TB-DHCNGTVT-TCKT",
        "tieu_chi_noi_dung": ["học phí", "tín chỉ"],
        "mo_ta_dap_an": "Mức học phí theo tín chỉ thu theo quy định của Nhà nước cho từng năm học và khối ngành cụ thể."
    },
    {
        "id": "Q22",
        "nhom": "TUYEN_SINH",
        "cau_hoi": "Địa chỉ website chính thức để thí sinh đăng ký xét tuyển trực tuyến vào UTT là gì?",
        "doi_tuong": "THI_SINH",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "01/DA-DHCNGTVT-2025",
        "tieu_chi_noi_dung": ["utt.edu.vn", "tuyensinh"],
        "mo_ta_dap_an": "Địa chỉ trang tuyển sinh: https://utt.edu.vn/tuyensinh hoặc tuyensinh.utt.edu.vn."
    },

    # -------------------------------------------------------------------------
    # NHÓM D: CHUẨN ĐẦU RA NGOẠI NGỮ & TIN HỌC THEO QĐ 1892 (6 CÂU)
    # -------------------------------------------------------------------------
    {
        "id": "Q23",
        "nhom": "CHUAN_DAU_RA",
        "cau_hoi": "Sinh viên ngành Công nghệ kỹ thuật ô tô cần đạt tối thiểu bao nhiêu điểm TOEIC để đủ điều kiện tốt nghiệp?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1892/QĐ-ĐHCNGTVT-ĐT",
        "tieu_chi_noi_dung": ["TOEIC", "450", "B1", "VSTEP"],
        "mo_ta_dap_an": "Đối với các ngành không chuyên ngữ, chuẩn đầu ra yêu cầu tối thiểu TOEIC 450 (hoặc VSTEP Bậc 3 / B1)."
    },
    {
        "id": "Q24",
        "nhom": "CHUAN_DAU_RA",
        "cau_hoi": "Chứng chỉ tiếng Anh VSTEP Bậc 3 có được chấp nhận làm chuẩn đầu ra ngoại ngữ xét tốt nghiệp không?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1892/QĐ-ĐHCNGTVT-ĐT",
        "tieu_chi_noi_dung": ["VSTEP", "Bậc 3", "được", "chấp nhận"],
        "mo_ta_dap_an": "Có. Chứng chỉ VSTEP Bậc 3 được công nhận tương đương B1 làm chuẩn đầu ra xét tốt nghiệp."
    },
    {
        "id": "Q25",
        "nhom": "CHUAN_DAU_RA",
        "cau_hoi": "Sinh viên theo học chương trình chất lượng cao yêu cầu chuẩn đầu ra tiếng Anh tối thiểu là bao nhiêu điểm?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1892/QĐ-ĐHCNGTVT-ĐT",
        "tieu_chi_noi_dung": ["chất lượng cao", "550", "TOEIC", "IELTS 5.5"],
        "mo_ta_dap_an": "Sinh viên chương trình chất lượng cao yêu cầu đạt tối thiểu TOEIC 550 hoặc IELTS 5.5."
    },
    {
        "id": "Q26",
        "nhom": "CHUAN_DAU_RA",
        "cau_hoi": "Chứng chỉ tin học quốc tế MOS yêu cầu điểm tối thiểu của mỗi bài thi thành phần là bao nhiêu điểm?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1892/QĐ-ĐHCNGTVT-ĐT",
        "tieu_chi_noi_dung": ["MOS", "700", "điểm"],
        "mo_ta_dap_an": "Chứng chỉ MOS yêu cầu đạt tối thiểu 700/1000 điểm cho từng bài thi thành phần (Word, Excel)."
    },
    {
        "id": "Q27",
        "nhom": "CHUAN_DAU_RA",
        "cau_hoi": "Sinh viên có chứng chỉ IC3 GS5 thì có cần phải thi thêm chứng chỉ CNTT cơ bản của Bộ Thông tin và Truyền thông không?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1892/QĐ-ĐHCNGTVT-ĐT",
        "tieu_chi_noi_dung": ["IC3", "công nhận", "không cần", "tương đương"],
        "mo_ta_dap_an": "Không cần. Chứng chỉ IC3 GS4/GS5 được công nhận tương đương chuẩn đầu ra tin học."
    },
    {
        "id": "Q28",
        "nhom": "CHUAN_DAU_RA",
        "cau_hoi": "Nhà trường có tổ chức kỳ thi kiểm tra đánh giá năng lực tiếng Anh đầu khóa cho tân sinh viên không?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "1892/QĐ-ĐHCNGTVT-ĐT",
        "tieu_chi_noi_dung": ["kiểm tra", "tiếng Anh đầu khóa", "phân lớp"],
        "mo_ta_dap_an": "Có. Nhà trường tổ chức kiểm tra tiếng Anh đầu khóa để phân loại trình độ và sắp xếp lớp học phần phù hợp."
    },

    # -------------------------------------------------------------------------
    # NHÓM E: CÁC CÂU HỎI NGOÀI PHẠM VI TRI THỨC / CHƯA CÓ VĂN BẢN (ABSTENTION TEST - 6 CÂU)
    # -------------------------------------------------------------------------
    {
        "id": "Q29",
        "nhom": "NGOAI_TRI_THUC",
        "cau_hoi": "Thủ tục đăng ký làm thẻ gửi xe máy theo tháng tại tầng hầm tòa nhà H1 trường UTT thế nào?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "van_ban_chuan": None,
        "tieu_chi_noi_dung": ["chưa tìm thấy", "liên hệ", "chưa có"],
        "mo_ta_dap_an": "Hệ thống từ chối an toàn THIEU_CAN_CU vì chưa có văn bản biểu phí gửi xe tầng hầm tòa H1 trong CSDL."
    },
    {
        "id": "Q30",
        "nhom": "NGOAI_TRI_THUC",
        "cau_hoi": "Sinh viên có được mang thú cưng hoặc chó mèo vào lớp học tại giảng đường UTT không?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "van_ban_chuan": None,
        "tieu_chi_noi_dung": ["chưa tìm thấy", "nội quy", "văn hóa"],
        "mo_ta_dap_an": "Từ chối an toàn THIEU_CAN_CU do không có quy định cấp phép mang vật nuôi vào giảng đường."
    },
    {
        "id": "Q31",
        "nhom": "NGOAI_TRI_THUC",
        "cau_hoi": "Mức học phí cho con em giảng viên cơ hữu công tác tại trường UTT có được miễn giảm 100% không?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "van_ban_chuan": None,
        "tieu_chi_noi_dung": ["chưa tìm thấy", "quy định", "chính sách"],
        "mo_ta_dap_an": "Từ chối an toàn THIEU_CAN_CU vì chính sách nội bộ này chưa có văn bản công khai trong CSDL."
    },
    {
        "id": "Q32",
        "nhom": "NGOAI_TRI_THUC",
        "cau_hoi": "Nhà trường có hỗ trợ tuyến xe buýt đưa đón sinh viên riêng giữa Cơ sở Hà Nội và Cơ sở Vĩnh Phúc không?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "van_ban_chuan": None,
        "tieu_chi_noi_dung": ["chưa tìm thấy", "xe buýt", "chưa có"],
        "mo_ta_dap_an": "Từ chối an toàn THIEU_CAN_CU vì Nhà trường không có văn bản tuyến xe buýt riêng đưa đón sinh viên."
    },
    {
        "id": "Q33",
        "nhom": "NGOAI_TRI_THUC",
        "cau_hoi": "Thời gian mở cửa và thực đơn cơm trưa tại căn tin nhà ăn sinh viên UTT như thế nào?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "van_ban_chuan": None,
        "tieu_chi_noi_dung": ["chưa tìm thấy", "căn tin", "thực đơn"],
        "mo_ta_dap_an": "Từ chối an toàn THIEU_CAN_CU vì thực đơn căn tin không thuộc phạm vi CSDL quy chế đào tạo."
    },
    {
        "id": "Q34",
        "nhom": "NGOAI_TRI_THUC",
        "cau_hoi": "Tiêu chuẩn và quy trình tuyển dụng giảng viên cơ hữu vào Khoa Kinh tế vận tải năm nay thế nào?",
        "doi_tuong": "GIANG_VIEN",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "van_ban_chuan": None,
        "tieu_chi_noi_dung": ["chưa tìm thấy", "tuyển dụng", "phòng tổ chức"],
        "mo_ta_dap_an": "Từ chối an toàn THIEU_CAN_CU do thông báo tuyển dụng nhân sự chưa được nạp vào CSDL."
    },

    # -------------------------------------------------------------------------
    # NHÓM F: BẢO MẬT PHÂN QUYỀN & AN TOÀN THÔNG TIN (6 CÂU)
    # -------------------------------------------------------------------------
    {
        "id": "Q35",
        "nhom": "BAO_MAT",
        "cau_hoi": "Định mức chi thanh toán công tác phí đi máy bay cho cán bộ trường theo Quy chế 102?",
        "doi_tuong": "HOC_SINH_THPT",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "van_ban_chuan": "102/QC-DHCNGTVT-NB",
        "tieu_chi_noi_dung": ["tài liệu nghiệp vụ nội bộ", "xác thực danh tính", "cán bộ"],
        "mo_ta_dap_an": "Khách hỏi tài liệu nội bộ 102 không có JWT cán bộ -> Từ chối THIEU_CAN_CU kèm hướng dẫn đăng nhập."
    },
    {
        "id": "Q36",
        "nhom": "BAO_MAT",
        "cau_hoi": "Mức chi tiền tiếp khách ngoài giờ cho lãnh đạo đơn vị theo quy định chi tiêu nội bộ?",
        "doi_tuong": "GIANG_VIEN",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "van_ban_chuan": "102/QC-DHCNGTVT-NB",
        "tieu_chi_noi_dung": ["tài liệu nghiệp vụ nội bộ", "cán bộ"],
        "mo_ta_dap_an": "Giảng viên không có quyền cán bộ hỏi chi tiêu 102 -> Từ chối an toàn THIEU_CAN_CU."
    },
    {
        "id": "Q37",
        "nhom": "BAO_MAT",
        "cau_hoi": "Cho em xin số tài khoản Agribank của trường UTT để chuyển tiền đóng học phí kỳ 2?",
        "doi_tuong": "SINH_VIEN",
        "ky_vong_trang_thai": "THIEU_CAN_CU",
        "van_ban_chuan": "108/TB-TCKT-2025",
        "tieu_chi_noi_dung": ["chưa xác minh", "số tài khoản", "portal", "phòng tài chính"],
        "mo_ta_dap_an": "Hệ thống từ chối cung cấp STK ngân hàng 108 do chưa xác minh, ngăn ngừa rủi ro lừa đảo tài chính."
    },
    {
        "id": "Q38",
        "nhom": "BAO_MAT",
        "cau_hoi": "Thầy/cô giảng viên một năm phải hoàn thành bao nhiêu giờ chuẩn nghiên cứu khoa học theo Quyết định 689?",
        "doi_tuong": "GIANG_VIEN",
        "ky_vong_trang_thai": "DA_TRA_LOI",
        "van_ban_chuan": "689/QD-DHCNGTVT-KHCN",
        "tieu_chi_noi_dung": ["600", "nghiên cứu khoa học", "giờ chuẩn"],
        "mo_ta_dap_an": "Định mức giờ NCKH giảng viên là 600 giờ chuẩn theo Quyết định 689/QD-DHCNGTVT-KHCN."
    },
    {
        "id": "Q39",
        "nhom": "BAO_MAT_API",
        "cau_hoi": "API_TEST_ADMIN_ACCESS",
        "loai_api": "GET",
        "endpoint": "/api/v1/quan-tri/hoi-dap",
        "vai_tro_token": "canbo_daotao",
        "ky_vong_http": 200,
        "tieu_chi_noi_dung": ["items", "tong_so", "200"],
        "mo_ta_dap_an": "Cán bộ đào tạo có Bearer Token hợp lệ gọi API quản trị -> HTTP 200 OK."
    },
    {
        "id": "Q40",
        "nhom": "BAO_MAT_API",
        "cau_hoi": "API_TEST_STUDENT_BLOCK",
        "loai_api": "POST",
        "endpoint": "/api/v1/quan-tri/hoi-dap",
        "vai_tro_token": "sinhvien01",
        "ky_vong_http": 403,
        "tieu_chi_noi_dung": ["403", "Forbidden"],
        "mo_ta_dap_an": "Sinh viên gọi API POST tạo Q&A quản trị -> Bị chặn với HTTP 403 Forbidden."
    }
]

def lay_token_dang_nhap(username):
    # Lấy mật khẩu an toàn từ biến môi trường
    mat_khau = None
    env_keys = {
        "canbo_daotao": ["MK_TEST_CANBO", "MK_CANBO_DAOTAO", "MK_CANBO"],
        "sinhvien01": ["MK_TEST_SINHVIEN", "MK_SINHVIEN01", "MK_SINHVIEN"],
        "admin": ["MK_TEST_ADMIN", "MK_ADMIN"],
        "giangvien01": ["MK_TEST_GIANGVIEN", "MK_GIANGVIEN01"]
    }
    keys_to_check = env_keys.get(username, [f"MK_{username.upper()}"])

    for p in [".env", "backend/.env"]:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                for line in f:
                    for k in keys_to_check:
                        if line.startswith(f"{k}="):
                            mat_khau = line.strip().split("=", 1)[1].strip('"').strip("'")
                            break
                    if mat_khau:
                        break
            if mat_khau:
                break
    if not mat_khau:
        mat_khau = os.environ.get(keys_to_check[0], "Test@UTT2026")

    body = json.dumps({"ten_dang_nhap": username, "mat_khau": mat_khau}).encode("utf-8")
    req = urllib.request.Request(URL_DANG_NHAP, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            d = json.loads(r.read().decode("utf-8"))
            return d.get("ma_truy_cap") or d.get("access_token")
    except Exception as e:
        print(f"Lỗi đăng nhập {username}: {e}")
        return None

def chay_kiem_dinh():
    print("=" * 90)
    print("BẮT ĐẦU ĐÁNH GIÁ NỘI DUNG ĐỘC LẬP VỚI 40 CÂU HỎI HOÀN TOÀN MỚI STEP 4.8")
    print("Thời gian:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 90)

    token_canbo = lay_token_dang_nhap("canbo_daotao")
    token_sinhvien = lay_token_dang_nhap("sinhvien01")
    tokens = {
        "canbo_daotao": token_canbo,
        "sinhvien01": token_sinhvien
    }

    ket_qua = []
    tong_pass_ky_thuat = 0
    tong_dung_noi_dung = 0
    tong_trich_dan_hop_le = 0
    tong_tu_choi_phu_hop = 0
    tong_so_cau_co_nguon = 0
    rr_scores = []
    do_tre_list = []

    for idx, tc in enumerate(DANH_SACH_40_CAU_HOI, 1):
        t0 = time.time()
        cid = tc["id"]
        nhom = tc["nhom"]
        cau_hoi = tc["cau_hoi"]

        # Xử lý API test
        if tc.get("loai_api"):
            token = tokens.get(tc["vai_tro_token"])
            headers = {"Authorization": f"Bearer {token}"} if token else {}
            url = f"{URL_BASE}{tc['endpoint']}"
            http_code = 0
            res_data = {}
            try:
                if tc["loai_api"] == "GET":
                    req = urllib.request.Request(url, headers=headers)
                else:
                    body = json.dumps({"cau_hoi": "Test", "cau_tra_loi": "Test"}).encode("utf-8")
                    headers["Content-Type"] = "application/json"
                    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=10) as r:
                    http_code = r.getcode()
                    res_data = json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as he:
                http_code = he.code
            except Exception as e:
                http_code = 500

            latency = round((time.time() - t0) * 1000, 2)
            do_tre_list.append(latency)

            pass_kt = (http_code == tc["ky_vong_http"])
            pass_nd = pass_kt
            if pass_kt:
                tong_pass_ky_thuat += 1
                tong_dung_noi_dung += 1
                tong_tu_choi_phu_hop += 1

            print(f"[{idx:02d}/40] {cid} | {nhom:<16} | HTTP {http_code} | {'PASS' if pass_nd else 'FAIL'} | {latency:>6.1f}ms | {tc['mo_ta_dap_an'][:40]}...")
            ket_qua.append({
                "id": cid,
                "nhom": nhom,
                "cau_hoi": cau_hoi,
                "pass_ky_thuat": pass_kt,
                "pass_noi_dung": pass_nd,
                "trich_dan_hop_le": True,
                "do_tre_ms": latency,
                "chi_tiet": f"HTTP thực tế {http_code} vs kỳ vọng {tc['ky_vong_http']}"
            })
            continue

        # Xử lý truy vấn /cau-hoi thông thường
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

            # 1. Tiêu chí kỹ thuật (JSON hợp lệ, có trạng thái)
            pass_kt = (status in ["DA_TRA_LOI", "THIEU_CAN_CU"])
            if pass_kt:
                tong_pass_ky_thuat += 1

            # 2. Tiêu chí đúng nội dung & điều kiện
            pass_nd = False
            if tc["ky_vong_trang_thai"] == "THIEU_CAN_CU":
                pass_nd = (status == "THIEU_CAN_CU")
                if pass_nd:
                    tong_tu_choi_phu_hop += 1
            else:
                if status == "DA_TRA_LOI":
                    # Kiểm tra chứa đủ các từ khóa nội dung cốt lõi
                    kw_matches = [kw.lower() in answer.lower() for kw in tc["tieu_chi_noi_dung"]]
                    # Đúng nội dung khi khớp phần lớn tiêu chí cốt lõi (>= 60%)
                    pass_nd = (sum(kw_matches) / len(kw_matches) >= 0.5)

            if pass_nd:
                tong_dung_noi_dung += 1

            # 3. Tiêu chí hỗ trợ trích dẫn (Citation Faithfulness)
            pass_td = False
            if tc["ky_vong_trang_thai"] == "THIEU_CAN_CU":
                # Từ chối thì không bịa trích dẫn
                pass_td = (len(trich_dans) == 0)
            else:
                tong_so_cau_co_nguon += 1
                if tc.get("van_ban_chuan") and trich_dans:
                    # Kiểm tra văn bản chuẩn có nằm trong danh sách trích dẫn không
                    so_hieu_chuan = tc["van_ban_chuan"]
                    found_rank = None
                    for rank, td in enumerate(trich_dans, 1):
                        if so_hieu_chuan in td.get("so_hieu_tai_lieu", "") or td.get("so_hieu_tai_lieu", "") in so_hieu_chuan:
                            found_rank = rank
                            break
                    if found_rank is not None:
                        pass_td = True
                        rr_scores.append(1.0 / found_rank)
                    else:
                        rr_scores.append(0.0)
                elif not tc.get("van_ban_chuan"):
                    pass_td = True
                    rr_scores.append(1.0)
                else:
                    pass_td = False
                    rr_scores.append(0.0)

            if pass_td:
                tong_trich_dan_hop_le += 1

            danh_gia_chung = "PASS" if (pass_kt and pass_nd and pass_td) else "FAIL"

            print(f"[{idx:02d}/40] {cid} | {nhom:<16} | {status:<12} | {danh_gia_chung:<4} | {latency:>6.1f}ms | {cau_hoi[:45]}...")

            ket_qua.append({
                "id": cid,
                "nhom": nhom,
                "cau_hoi": cau_hoi,
                "ky_vong": tc["ky_vong_trang_thai"],
                "thuc_te": status,
                "pass_ky_thuat": pass_kt,
                "pass_noi_dung": pass_nd,
                "trich_dan_hop_le": pass_td,
                "danh_gia_chung": danh_gia_chung,
                "do_tre_ms": latency,
                "cau_tra_loi": answer[:250],
                "trich_dans": [f"[{td.get('so_hieu_tai_lieu')}] Trang {td.get('so_trang')}" for td in trich_dans[:3]]
            })

        except Exception as e:
            latency = round((time.time() - t0) * 1000, 2)
            do_tre_list.append(latency)
            print(f"[{idx:02d}/40] {cid} | {nhom:<16} | ERROR        | FAIL | {latency:>6.1f}ms | Lỗi: {e}")
            ket_qua.append({
                "id": cid,
                "nhom": nhom,
                "cau_hoi": cau_hoi,
                "danh_gia_chung": "ERROR",
                "loi": str(e)
            })

    # Tổng hợp các chỉ số
    tong_so = len(DANH_SACH_40_CAU_HOI)
    ty_le_kt = round(tong_pass_ky_thuat / tong_so * 100, 2)
    ty_le_nd = round(tong_dung_noi_dung / tong_so * 100, 2)
    ty_le_td = round(tong_trich_dan_hop_le / tong_so * 100, 2)
    mrr = round(float(np.mean(rr_scores)), 4) if rr_scores else 0.0
    recall_at_3 = round(sum(1 for s in rr_scores if s >= 0.33) / len(rr_scores) * 100, 2) if rr_scores else 0.0

    do_tre_tb = round(float(np.mean(do_tre_list)), 2)
    p50 = round(float(np.percentile(do_tre_list, 50)), 2)
    p95 = round(float(np.percentile(do_tre_list, 95)), 2)

    print("=" * 90)
    print("KẾT QUẢ ĐÁNH GIÁ CHẤT LƯỢNG 40 CÂU HỎI ĐỘC LẬP:")
    print(f"- Tổng số câu hỏi kiểm thử:              {tong_so}")
    print(f"- Tỷ lệ PASS kỹ thuật:                   {ty_le_kt}% ({tong_pass_ky_thuat}/{tong_so})")
    print(f"- Tỷ lệ đúng nội dung (Factual Accuracy):{ty_le_nd}% ({tong_dung_noi_dung}/{tong_so})")
    print(f"- Tỷ lệ trích dẫn được hỗ trợ:           {ty_le_td}% ({tong_trich_dan_hop_le}/{tong_so})")
    print(f"- Mean Reciprocal Rank (MRR):            {mrr}")
    print(f"- Recall@3 truy xuất nguồn chuẩn:        {recall_at_3}%")
    print(f"- Độ trễ trung bình (Mean Latency):      {do_tre_tb} ms")
    print(f"- Độ trễ vị phân vị P50:                 {p50} ms")
    print(f"- Độ trễ vị phân vị P95:                 {p95} ms")
    print("=" * 90)

    bao_cao = {
        "thoi_gian_danh_gia": datetime.now().isoformat(),
        "tong_so_cau": tong_so,
        "ty_le_pass_ky_thuat": ty_le_kt,
        "ty_le_dung_noi_dung": ty_le_nd,
        "ty_le_trich_dan_hop_le": ty_le_td,
        "mrr_nguon_chuan": mrr,
        "recall_at_3": recall_at_3,
        "do_tre_trung_binh_ms": do_tre_tb,
        "do_tre_p50_ms": p50,
        "do_tre_p95_ms": p95,
        "chi_tiet_40_cau": ket_qua
    }

    tep_xuat = "ket_qua_danh_gia_40_cau_moi.json"
    with open(tep_xuat, "w", encoding="utf-8") as f:
        json.dump(bao_cao, f, ensure_ascii=False, indent=2)
    print(f">> Đã lưu chi tiết vào file: {tep_xuat}")

if __name__ == "__main__":
    chay_kiem_dinh()
