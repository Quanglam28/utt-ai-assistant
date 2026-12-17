# -*- coding: utf-8 -*-
"""
Script chuẩn hóa UUID v4 ngẫu nhiên và cập nhật 20 câu Q&A sang Quy chế 1710/QĐ-ĐHCNGTVT.
Đảm bảo:
1. Sao lưu bảng kho_hoi_dap và các bảng liên quan.
2. Chuyển đổi toàn bộ 150 ma_qa sang UUID v4 ngẫu nhiên RFC 4122.
3. Cập nhật 20 câu hỏi đào tạo sang số hiệu 1710/QĐ-ĐHCNGTVT, điều khoản thật, số trang thật và trạng thái DA_XAC_MINH.
4. Đồng bộ 16 trường ra file JSON và CSV.
"""

import os
import json
import csv
import uuid
from datetime import datetime
from sqlalchemy import text
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.mo_hinh.csdl import (
    KhoHoiDap, BienTheCauHoi, HoiDapNguon, HoiDapDoiTuong, HoiDapChuDe,
    LichSuCapNhatHoiDap, TaiLieu, PhienBanTaiLieu
)

TEP_JSON_QA = "du_lieu/kho_hoi_dap.json"
TEP_CSV_QA = "du_lieu/kho_hoi_dap.csv"
TEP_JSON_TL = "du_lieu/danh_muc_tai_lieu.json"

# Cập nhật chi tiết 20 câu đào tạo đối chiếu với Quy chế 1710 (12/03/2024)
CAP_NHAT_20_CAU_1710 = {
    "Thí sinh trúng tuyển đại học có được bảo lưu kết quả để thực hiện nghĩa vụ quân sự không?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 15",
        "trang": 25,
        "cau_tra_loi": "Có. Căn cứ theo Điều 15 Quyết định 1710/QĐ-ĐHCNGTVT ngày 12/03/2024 và Quy chế tuyển sinh đại học hiện hành, người học/thí sinh được quyền xin nghỉ học tạm thời và bảo lưu kết quả khi được điều động vào lực lượng vũ trang. Thí sinh cần làm đơn và nộp kèm lệnh gọi nhập ngũ tới Phòng Đào tạo để được làm thủ tục bảo lưu.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Bằng tốt nghiệp đại học của UTT có phân biệt hình thức đào tạo không?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 14",
        "trang": 24,
        "cau_tra_loi": "Không. Căn cứ theo Điều 14 Quyết định 1710/QĐ-ĐHCNGTVT và Thông tư 27/2019/TT-BGDĐT của Bộ GD&ĐT, bằng tốt nghiệp đại học không ghi hình thức đào tạo (chính quy hay vừa làm vừa học). Thông tin về hình thức đào tạo được ghi rõ trên Phụ lục văn bằng cấp kèm theo bằng tốt nghiệp.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Sinh viên UTT được đăng ký tối thiểu và tối đa bao nhiêu tín chỉ trong một học kỳ chính?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 7",
        "trang": 8,
        "cau_tra_loi": "Căn cứ theo Điều 7 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa tuyển sinh năm 2024): Khối lượng học tập tối thiểu trong một học kỳ chính không ít hơn 2/3 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn (trừ học kỳ cuối khóa); Khối lượng tối đa không vượt quá 3/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn. (Lưu ý: Đối với sinh viên các khóa tuyển sinh trước năm 2024, quy định tối thiểu là 14 tín chỉ trong học kỳ chính).",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Sinh viên xếp loại học lực yếu chỉ được đăng ký tối đa bao nhiêu tín chỉ trong học kỳ tiếp theo?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 7, Điều 11",
        "trang": 8,
        "cau_tra_loi": "Căn cứ theo Điều 7 Khoản 2 và Điều 11 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên có học lực yếu hoặc bị cảnh báo học tập được cố vấn học tập hướng dẫn đăng ký khối lượng học tập phù hợp, không vượt quá khối lượng trung bình theo kế hoạch học tập chuẩn để tập trung cải thiện kết quả học tập. (Theo quy chế cũ trước 2024, sinh viên học lực yếu bị giới hạn tối đa 14 tín chỉ).",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Thời hạn sinh viên được phép rút bớt học phần đã đăng ký mà không bị tính điểm F là khi nào?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 7",
        "trang": 8,
        "cau_tra_loi": "Căn cứ theo Điều 7 Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên muốn rút bớt học phần phải làm đơn gửi Phòng Đào tạo trong phạm vi 02 tuần kể từ khi bắt đầu học kỳ chính hoặc 01 tuần kể từ khi bắt đầu học kỳ phụ. Khối lượng học tập sau khi rút bớt không được nhỏ hơn khối lượng tối thiểu quy định. Ngoài thời hạn này, kết quả đăng ký giữ nguyên và sinh viên tự ý bỏ học sẽ bị điểm F.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Thang điểm đánh giá học phần tại UTT được quy đổi giữa điểm 10, điểm chữ và thang điểm 4 như thế nào?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 9",
        "trang": 15,
        "cau_tra_loi": "Căn cứ theo Điều 9 Khoản 3 Điểm 3.4 Quyết định 1710/QĐ-ĐHCNGTVT, điểm học phần tính theo thang điểm 10 được quy đổi sang điểm chữ và thang điểm 4 như sau: A (8.5-10.0: 4.0), B+ (7.8-8.4: 3.5), B (7.0-7.7: 3.0), C+ (6.3-6.9: 2.5), C (5.5-6.2: 2.0), D+ (4.8-5.4: 1.5), D (4.0-4.7: 1.0), F (dưới 4.0: 0.0, không đạt, phải học lại).",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Điểm tổng hợp học phần tại UTT gồm những cột điểm thành phần nào và có tỷ lệ trọng số ra sao?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 9",
        "trang": 13,
        "cau_tra_loi": "Căn cứ theo Điều 9 Khoản 1 và Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, điểm học phần bao gồm: Điểm đánh giá bộ phận (điểm chuyên cần, bài tập, kiểm tra định kỳ) và Điểm thi kết thúc học phần. Tỷ lệ trọng số cụ thể của từng điểm thành phần được quy định trong Đề cương chi tiết học phần, trong đó điểm thi kết thúc học phần thường chiếm tỷ trọng từ 50% đến 60%. Điểm kiểm tra định kỳ ĐKT phải đạt từ 2.0 trở lên mới đủ điều kiện dự thi kết thúc học phần.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Học phần bị điểm F có bị tính vào điểm trung bình tích lũy không và xử lý thế nào?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 9, Điều 10",
        "trang": 15,
        "cau_tra_loi": "Căn cứ theo Điều 9 và Điều 10 Quyết định 1710/QĐ-ĐHCNGTVT, học phần bị điểm F (dưới 4.0 thang 10 tương đương 0.0 thang 4) được tính vào điểm trung bình học kỳ và tích lũy cho đến khi sinh viên học lại đạt điểm mới. Học phần bắt buộc bị điểm F bắt buộc phải đăng ký học lại; học phần tự chọn có thể học lại học phần đó hoặc chọn học phần tự chọn khác tương đương theo chương trình đào tạo.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Điều kiện để sinh viên được đăng ký học cải thiện điểm học phần tại UTT là gì?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 9",
        "trang": 19,
        "cau_tra_loi": "Căn cứ theo Điều 9 Khoản 5 Điểm b Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên đã có điểm học phần đạt (điểm D trở lên) được phép đăng ký học cải thiện điểm để nâng cao điểm trung bình chung tích lũy. Khi học cải thiện, kết quả cao nhất trong các lần học sẽ được chọn để tính điểm tích lũy chính thức. Việc học cải thiện phải bảo đảm không vượt quá thời gian học tập tối đa toàn khóa.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Sinh viên UTT bị cảnh báo kết quả học tập (cảnh báo học vụ) trong những trường hợp nào?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 11",
        "trang": 22,
        "cau_tra_loi": "Căn cứ theo Điều 11 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên bị cảnh báo kết quả học tập vào cuối mỗi học kỳ chính nếu rơi vào một trong các trường hợp: a) Tổng số tín chỉ không đạt trong học kỳ vượt quá 50% khối lượng đăng ký học; hoặc b) Tổng số tín chỉ nợ đọng từ đầu khóa học vượt quá 24 tín chỉ. Số lần cảnh báo học tập của mỗi sinh viên không vượt quá 04 lần đối với chương trình đào tạo từ 4 năm trở xuống và không vượt quá 02 lần liên tiếp.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Sinh viên bị buộc thôi học trong những trường hợp cụ thể nào theo quy chế tín chỉ UTT?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 11",
        "trang": 22,
        "cau_tra_loi": "Căn cứ theo Điều 11 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên bị buộc thôi học nếu thuộc một trong các trường hợp: a) Có số lần cảnh báo kết quả học tập vượt quá giới hạn (quá 04 lần hoặc quá 02 lần liên tiếp); b) Vượt quá thời gian tối đa được phép học tập theo quy định tại Khoản 5 Điều 2 (vượt quá 2 lần thời gian theo kế hoạch chuẩn toàn khóa); c) Bị kỷ luật ở mức buộc thôi học theo quy chế công tác sinh viên.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Điều kiện về điểm GPA tích lũy và các tiêu chí để được công nhận tốt nghiệp đại học UTT?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 14",
        "trang": 23,
        "cau_tra_loi": "Căn cứ theo Điều 14 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được công nhận tốt nghiệp khi có đủ các điều kiện: a) Tích lũy đủ học phần, số tín chỉ theo chương trình đào tạo; b) Điểm trung bình chung tích lũy toàn khóa đạt từ 2.00 trở lên (thang điểm 4); c) Đạt chuẩn đầu ra về ngoại ngữ và tin học theo quy định; d) Có chứng chỉ Giáo dục quốc phòng - an ninh và Giáo dục thể chất; e) Không đang trong thời gian bị truy cứu trách nhiệm hình sự hoặc kỷ luật đình chỉ học tập.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Điều kiện để sinh viên được xin nghỉ học tạm thời (bảo lưu kết quả học tập) tại UTT là gì?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 15",
        "trang": 25,
        "cau_tra_loi": "Căn cứ theo Điều 15 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được xin nghỉ học tạm thời và bảo lưu kết quả trong các trường hợp: a) Được điều động vào lực lượng vũ trang; b) Được điều động đại diện quốc gia tham dự các hoạt động quốc tế; c) Bị ốm, thai sản hoặc tai nạn có chỉ định nghỉ của cơ sở y tế; d) Nghỉ vì nhu cầu cá nhân (phải học ít nhất 01 học kỳ tại trường, đạt điểm GPA >= 2.00 và không thuộc diện bị buộc thôi học hoặc xem xét kỷ luật).",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Thời gian nghỉ học tạm thời (bảo lưu) của sinh viên được kéo dài tối đa bao lâu?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 15",
        "trang": 25,
        "cau_tra_loi": "Căn cứ theo Điều 15 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, thời gian nghỉ học tạm thời vì nhu cầu cá nhân phải được tính vào thời gian học tập chính thức tối đa quy định tại Khoản 5 Điều 2 (tổng thời gian học tập tối đa không vượt quá 2 lần thời gian theo kế hoạch chuẩn toàn khóa). Trường hợp nghỉ do thi hành nghĩa vụ quân sự không tính vào thời gian học chính thức tối đa.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Sinh viên muốn chuyển ngành học trong trường UTT cần thỏa mãn những điều kiện gì?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 16",
        "trang": 25,
        "cau_tra_loi": "Căn cứ theo Điều 16 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được xem xét chuyển sang học ngành khác khi đáp ứng các điều kiện: a) Không đang là sinh viên năm thứ nhất hoặc năm cuối khóa; b) Điểm trúng tuyển đầu vào của sinh viên không thấp hơn điểm chuẩn trúng tuyển của ngành chuyển đến trong cùng khóa tuyển sinh; c) Đạt điều kiện trúng tuyển của ngành chuyển đến; d) Được sự đồng ý của Trưởng khoa tiếp nhận và Hiệu trưởng phê duyệt.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Sinh viên muốn đăng ký học cùng lúc hai chương trình (song bằng) cần tiêu chuẩn học lực gì?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 18",
        "trang": 27,
        "cau_tra_loi": "Căn cứ theo Điều 18 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được đăng ký học thêm chương trình thứ hai khi đã hoàn thành năm học thứ nhất của chương trình thứ nhất và: a) Xếp loại học lực tính theo điểm trung bình tích lũy đạt từ Khá trở lên (GPA >= 2.50) và không thuộc diện cảnh báo kết quả học tập; hoặc b) Xếp loại học lực Trung bình (GPA >= 2.00) và thỏa mãn điều kiện trúng tuyển của chương trình thứ hai trong năm tuyển sinh.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Các đợt xét tốt nghiệp trong một năm học tại UTT diễn ra vào những tháng nào?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 14",
        "trang": 23,
        "cau_tra_loi": "Căn cứ theo Điều 14 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, theo kế hoạch đào tạo hàng năm, Nhà trường tổ chức xét tốt nghiệp tối thiểu 04 đợt trong năm học cho sinh viên (thường diễn ra vào các tháng 3, 6, 9 và 12). Lịch xét cụ thể từng đợt được Phòng Đào tạo công bố trước mỗi học kỳ trên cổng thông tin đào tạo.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Sinh viên cần nộp những giấy tờ gì để hoàn thiện hồ sơ xét tốt nghiệp ra trường?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 14",
        "trang": 23,
        "cau_tra_loi": "Căn cứ theo Điều 14 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên chuẩn bị hồ sơ xét tốt nghiệp gồm: Đơn đề nghị xét tốt nghiệp (nếu xét trước hạn hoặc đợt bổ sung), chứng chỉ chuẩn đầu ra Ngoại ngữ (TOEIC, IELTS...), chứng chỉ Chuẩn đầu ra Tin học (MOS, IC3, CNTT cơ bản), chứng chỉ GDQP-AN, chứng chỉ GDTC, giấy xác nhận hoàn thành học phí từ Phòng TCKT và kiểm tra thông tin cá nhân trên cổng đào tạo.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Sau khi tốt nghiệp bao lâu thì sinh viên UTT được nhận Bằng cử nhân/kỹ sư chính thức?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 14",
        "trang": 24,
        "cau_tra_loi": "Căn cứ theo Điều 14 Quyết định 1710/QĐ-ĐHCNGTVT và quy định của Bộ GD&ĐT, trong thời gian từ 1 đến 2 tuần sau khi có Quyết định công nhận tốt nghiệp, sinh viên được cấp Giấy chứng nhận tốt nghiệp tạm thời. Bằng tốt nghiệp chính thức được cấp phát tại Lễ bế giảng trao bằng tốt nghiệp hoặc nhận tại Phòng Đào tạo trong thời hạn 30 đến 75 ngày kể từ ngày ban hành Quyết định tốt nghiệp.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    },
    "Nhà trường có gửi thông báo kết quả học tập hoặc cảnh báo học vụ về cho gia đình không?": {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_vb": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "dieu": "Điều 11",
        "trang": 22,
        "cau_tra_loi": "Có. Căn cứ theo Điều 11 Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, sau mỗi học kỳ, Phòng Đào tạo phối hợp với các Khoa/Viện công bố kết quả học tập và thông báo danh sách sinh viên bị cảnh báo học tập hoặc buộc thôi học trên cổng thông tin đào tạo; đồng thời gửi thông báo cảnh báo học vụ bằng văn bản hoặc tin nhắn điện tử về cho gia đình sinh viên để cùng phối hợp đôn đốc, hỗ trợ sinh viên học tập.",
        "url": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
        "trang_thai_xm": "DA_XAC_MINH"
    }
}

def migrate_va_cap_nhat():
    db = next(lay_phien_csdl())
    print("=" * 80)
    print("1. SAO LƯU DỮ LIỆU BẢNG Q&A TRONG POSTGRESQL")
    
    # Tạo bản sao lưu schema & dữ liệu trong PostgreSQL
    db.execute(text("DROP TABLE IF EXISTS kho_hoi_dap_backup_step4_8 CASCADE;"))
    db.execute(text("CREATE TABLE kho_hoi_dap_backup_step4_8 AS SELECT * FROM kho_hoi_dap;"))
    db.execute(text("DROP TABLE IF EXISTS bien_the_cau_hoi_backup_step4_8 CASCADE;"))
    db.execute(text("CREATE TABLE bien_the_cau_hoi_backup_step4_8 AS SELECT * FROM bien_the_cau_hoi;"))
    db.execute(text("DROP TABLE IF EXISTS hoi_dap_nguon_backup_step4_8 CASCADE;"))
    db.execute(text("CREATE TABLE hoi_dap_nguon_backup_step4_8 AS SELECT * FROM hoi_dap_nguon;"))
    db.execute(text("DROP TABLE IF EXISTS hoi_dap_doi_tuong_backup_step4_8 CASCADE;"))
    db.execute(text("CREATE TABLE hoi_dap_doi_tuong_backup_step4_8 AS SELECT * FROM hoi_dap_doi_tuong;"))
    db.execute(text("DROP TABLE IF EXISTS hoi_dap_chu_de_backup_step4_8 CASCADE;"))
    db.execute(text("CREATE TABLE hoi_dap_chu_de_backup_step4_8 AS SELECT * FROM hoi_dap_chu_de;"))
    db.commit()
    print(">> Đã sao lưu 5 bảng sang *_backup_step4_8 thành công.")

    # 2. Đọc toàn bộ 150 Q&A hiện có
    print("\n2. ĐỌC TOÀN BỘ 150 Q&A VÀ CHUẨN BỊ UUID V4 MỚI")
    danh_sach_cu = db.query(KhoHoiDap).order_by(KhoHoiDap.cau_hoi).all()
    print(f"Tổng số Q&A đọc được: {len(danh_sach_cu)}")

    du_lieu_chuyen_doi = []
    
    for qa in danh_sach_cu:
        ma_qa_moi = uuid.uuid4() # Chuẩn UUID v4 ngẫu nhiên RFC 4122
        cau_hoi = qa.cau_hoi.strip()

        # Kiểm tra xem có thuộc 20 câu cập nhật 1710 không
        thong_tin_1710 = None
        for k, v in CAP_NHAT_20_CAU_1710.items():
            if k.lower() in cau_hoi.lower() or cau_hoi.lower() in k.lower():
                thong_tin_1710 = v
                break

        if thong_tin_1710:
            cau_tra_loi = thong_tin_1710["cau_tra_loi"]
            dieu_khoan = thong_tin_1710["dieu"]
            so_trang = thong_tin_1710["trang"]
            url_nguon = thong_tin_1710["url"]
            so_hieu_vb = thong_tin_1710["so_hieu"]
            ten_vb = thong_tin_1710["ten_vb"]
            trang_thai_xm = thong_tin_1710["trang_thai_xm"]
        else:
            cau_tra_loi = qa.cau_tra_loi
            dieu_khoan = qa.dieu_khoan
            so_trang = qa.so_trang
            url_nguon = qa.url_nguon
            nguon_goc = qa.danh_sach_nguon[0] if qa.danh_sach_nguon else None
            so_hieu_vb = nguon_goc.so_hieu_van_ban if nguon_goc else ""
            ten_vb = nguon_goc.ten_van_ban if nguon_goc else ""
            trang_thai_xm = qa.trang_thai_xac_minh

        # Lấy các biến thể, đối tượng, chủ đề
        bien_the = [bt.cau_hoi_bien_the for bt in qa.danh_sach_bien_the]
        doi_tuong = [dt.ma_doi_tuong for dt in qa.danh_sach_doi_tuong]
        chu_de = [cd.ma_chu_de for cd in qa.danh_sach_chu_de]

        du_lieu_chuyen_doi.append({
            "ma_qa_moi": ma_qa_moi,
            "cau_hoi": cau_hoi,
            "cau_tra_loi": cau_tra_loi,
            "dieu_khoan": dieu_khoan,
            "so_trang": so_trang,
            "url_nguon": url_nguon,
            "so_hieu_van_ban": so_hieu_vb,
            "ten_van_ban": ten_vb,
            "pham_vi_truy_cap": qa.pham_vi_truy_cap,
            "trang_thai_hieu_luc": qa.trang_thai_hieu_luc,
            "trang_thai_xac_minh": trang_thai_xm,
            "la_thu_nghiem": qa.la_thu_nghiem,
            "danh_sach_bien_the": bien_the,
            "danh_sach_doi_tuong": doi_tuong,
            "danh_sach_chu_de": chu_de
        })

    # 3. Xóa các bản ghi cũ và nạp lại với UUID v4 ngẫu nhiên
    print("\n3. NẠP LẠI VỚI UUID V4 NGẪU NHIÊN VÀ CẬP NHẬT 1710")
    # Xóa liên kết con trước
    db.query(LichSuCapNhatHoiDap).delete()
    db.query(BienTheCauHoi).delete()
    db.query(HoiDapNguon).delete()
    db.query(HoiDapDoiTuong).delete()
    db.query(HoiDapChuDe).delete()
    db.query(KhoHoiDap).delete()
    db.flush()

    danh_sach_xuat = []
    dem_da_xm = 0
    dem_chua_xm = 0
    dem_co_lap = 0

    for i, item in enumerate(du_lieu_chuyen_doi, 1):
        qa_moi = KhoHoiDap(
            ma_qa=item["ma_qa_moi"],
            cau_hoi=item["cau_hoi"],
            cau_tra_loi=item["cau_tra_loi"],
            dieu_khoan=item["dieu_khoan"],
            so_trang=item["so_trang"],
            url_nguon=item["url_nguon"],
            pham_vi_truy_cap=item["pham_vi_truy_cap"],
            trang_thai_hieu_luc=item["trang_thai_hieu_luc"],
            trang_thai_xac_minh=item["trang_thai_xac_minh"],
            la_thu_nghiem=item["la_thu_nghiem"]
        )
        db.add(qa_moi)
        db.flush()

        # Biến thể
        for bt in item["danh_sach_bien_the"]:
            db.add(BienTheCauHoi(ma_bien_the=uuid.uuid4(), qa_id=qa_moi.ma_qa, cau_hoi_bien_the=bt))

        # Nguồn
        db.add(HoiDapNguon(
            ma_lien_ket=uuid.uuid4(),
            qa_id=qa_moi.ma_qa,
            so_hieu_van_ban=item["so_hieu_van_ban"],
            ten_van_ban=item["ten_van_ban"]
        ))

        # Đối tượng
        for dt in item["danh_sach_doi_tuong"]:
            db.add(HoiDapDoiTuong(qa_id=qa_moi.ma_qa, ma_doi_tuong=dt))

        # Chủ đề
        for cd in item["danh_sach_chu_de"]:
            db.add(HoiDapChuDe(qa_id=qa_moi.ma_qa, ma_chu_de=cd))

        # Thống kê
        if item["la_thu_nghiem"]:
            dem_co_lap += 1
        elif item["trang_thai_xac_minh"] == "DA_XAC_MINH":
            dem_da_xm += 1
        else:
            dem_chua_xm += 1

        danh_sach_xuat.append({
            "stt": i,
            "ma_qa": str(item["ma_qa_moi"]),
            "cau_hoi": item["cau_hoi"],
            "cau_tra_loi": item["cau_tra_loi"],
            "dieu_khoan": item["dieu_khoan"],
            "so_trang": item["so_trang"],
            "so_hieu_van_ban": item["so_hieu_van_ban"],
            "ten_van_ban": item["ten_van_ban"],
            "url_nguon": item["url_nguon"],
            "cac_bien_the": item["danh_sach_bien_the"],
            "danh_sach_doi_tuong": item["danh_sach_doi_tuong"],
            "danh_sach_chu_de": item["danh_sach_chu_de"],
            "pham_vi_truy_cap": item["pham_vi_truy_cap"],
            "trang_thai_xac_minh": item["trang_thai_xac_minh"],
            "trang_thai_hieu_luc": item["trang_thai_hieu_luc"],
            "la_du_lieu_thu_nghiem": item["la_thu_nghiem"]
        })

    db.commit()
    print("SUCCESS: Đã commit 150 Q&A mới với UUID v4 ngẫu nhiên vào PostgreSQL.")
    print(f"Tổng số Q&A: {len(danh_sach_xuat)}")
    print(f"- Đã xác minh: {dem_da_xm}")
    print(f"- Chưa xác minh / Chờ rà soát: {dem_chua_xm}")
    print(f"- Bị cô lập thử nghiệm: {dem_co_lap}")

    # 4. Xuất ra file JSON và CSV
    du_lieu_json = {
        "tong_so_qa": len(danh_sach_xuat),
        "ngay_cap_nhat": datetime.now().isoformat(),
        "phien_ban_kho": "4.8.2-hotfix-uuid-v4",
        "so_qa_da_xac_minh": dem_da_xm,
        "so_qa_chua_xac_minh": dem_chua_xm,
        "so_qa_co_lap_thu_nghiem": dem_co_lap,
        "danh_sach_qa": danh_sach_xuat
    }
    with open(TEP_JSON_QA, "w", encoding="utf-8") as f:
        json.dump(du_lieu_json, f, ensure_ascii=False, indent=2)
    print(f">> Đã lưu JSON: {TEP_JSON_QA}")

    with open(TEP_CSV_QA, "w", encoding="utf-8-sig", newline="") as f:
        truong_csv = [
            "stt", "ma_qa", "cau_hoi", "cau_tra_loi", "dieu_khoan", "so_trang",
            "so_hieu_van_ban", "ten_van_ban", "url_nguon", "cac_bien_the",
            "doi_tuong", "chu_de", "pham_vi_truy_cap", "trang_thai_xac_minh",
            "trang_thai_hieu_luc", "la_du_lieu_thu_nghiem"
        ]
        writer = csv.DictWriter(f, fieldnames=truong_csv, quoting=csv.QUOTE_ALL)
        writer.writeheader()
        for row in danh_sach_xuat:
            writer.writerow({
                "stt": row["stt"],
                "ma_qa": row["ma_qa"],
                "cau_hoi": row["cau_hoi"],
                "cau_tra_loi": row["cau_tra_loi"],
                "dieu_khoan": row["dieu_khoan"],
                "so_trang": row["so_trang"],
                "so_hieu_van_ban": row["so_hieu_van_ban"],
                "ten_van_ban": row["ten_van_ban"],
                "url_nguon": row["url_nguon"],
                "cac_bien_the": " | ".join(row["cac_bien_the"]),
                "doi_tuong": ",".join(row["danh_sach_doi_tuong"]),
                "chu_de": ",".join(row["danh_sach_chu_de"]),
                "pham_vi_truy_cap": row["pham_vi_truy_cap"],
                "trang_thai_xac_minh": row["trang_thai_xac_minh"],
                "trang_thai_hieu_luc": row["trang_thai_hieu_luc"],
                "la_du_lieu_thu_nghiem": row["la_du_lieu_thu_nghiem"]
            })
    print(f">> Đã lưu CSV: {TEP_CSV_QA}")

    # Cập nhật danh mục tài liệu
    if os.path.exists(TEP_JSON_TL):
        with open(TEP_JSON_TL, "r", encoding="utf-8") as f:
            tl_json = json.load(f)
        danh_sach_tl = tl_json.get("danh_sach_tai_lieu", [])
        
        # Thêm 1710 nếu chưa có
        co_1710 = any(d.get("so_hieu") == "1710/QĐ-ĐHCNGTVT" for d in danh_sach_tl)
        if not co_1710:
            danh_sach_tl.append({
                "so_hieu": "1710/QĐ-ĐHCNGTVT",
                "tieu_de": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
                "co_quan_ban_hanh": "Trường Đại học Công nghệ Giao thông vận tải",
                "ngay_ban_hanh": "2024-03-12",
                "ngay_hieu_luc": "2024-03-12",
                "pham_vi_ap_dung": "Áp dụng cho các khóa đào tạo đại học chính quy của UTT từ năm 2024",
                "trang_thai_xac_minh": "DA_XAC_MINH",
                "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
                "la_du_lieu_thu_nghiem": False,
                "url_nguon": "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
                "file_goc": "du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf"
            })
        for doc in danh_sach_tl:
            if doc.get("so_hieu") == "368/QĐ-ĐHCNGTVT":
                doc["trang_thai_hieu_luc"] = "HET_HIEU_LUC"
                doc["ghi_chu_audit"] = "Đã được thay thế bởi Quyết định 1710/QĐ-ĐHCNGTVT ngày 12/03/2024"

        tl_json["danh_sach_tai_lieu"] = danh_sach_tl
        with open(TEP_JSON_TL, "w", encoding="utf-8") as f:
            json.dump(tl_json, f, ensure_ascii=False, indent=2)
        print(f">> Đã cập nhật: {TEP_JSON_TL}")

if __name__ == "__main__":
    migrate_va_cap_nhat()
