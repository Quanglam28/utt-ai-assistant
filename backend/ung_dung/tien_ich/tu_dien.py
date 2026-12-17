"""
Module quản lý từ điển viết tắt học vụ và tên phòng ban UTT.
Đáp ứng đầy đủ yêu cầu Đề tài 04:
- Tên phòng ban: ĐT, CTSV, KHTC, KT&ĐBCL, TTCNTT, ĐN, KHCN, TCHC
- Tên khoa: CNTT, CK, KTBG, CT, VT
- Thuật ngữ học vụ: HP, SV, ĐKHP, TKB, CTĐT, GPA, CPA, KLTN, ĐATN, BTL, GDQP, GDTC
"""

import re
from typing import Dict

# Từ điển ánh xạ từ viết tắt UTT sang cụm từ đầy đủ
TU_DIEN_VIET_TAT_UTT: Dict[str, str] = {
    # 1. Các phòng, ban, trung tâm UTT
    "phòng đt": "Phòng Đào tạo",
    "phòng dt": "Phòng Đào tạo",
    "phòng ctsv": "Phòng Công tác sinh viên",
    "phòng khtc": "Phòng Kế hoạch Tài chính",
    "phòng kt&đbcl": "Phòng Khảo thí và Đảm bảo chất lượng giáo dục",
    "phòng ttcntt": "Trung tâm Công nghệ thông tin",
    "phòng khcn": "Phòng Khoa học Công nghệ",
    "phòng tchc": "Phòng Tổ chức Hành chính",
    "p.đt": "Phòng Đào tạo",
    "p.dt": "Phòng Đào tạo",
    "p.ctsv": "Phòng Công tác sinh viên",
    "p.khtc": "Phòng Kế hoạch Tài chính",
    "p.kt&đbcl": "Phòng Khảo thí và Đảm bảo chất lượng giáo dục",
    "p.ttcntt": "Trung tâm Công nghệ thông tin",
    "p.đn": "Phòng Đào tạo Sau đại học và Hợp tác quốc tế",
    "p.khcn": "Phòng Khoa học Công nghệ",
    "p.tchc": "Phòng Tổ chức Hành chính",
    "ttcntt": "Trung tâm Công nghệ thông tin",
    "ctsv": "Phòng Công tác sinh viên",
    "khtc": "Phòng Kế hoạch Tài chính",
    "kt&đbcl": "Khảo thí và Đảm bảo chất lượng",

    # 2. Các khoa đào tạo chuyên môn
    "khoa cntt": "Khoa Công nghệ thông tin",
    "khoa ck": "Khoa Cơ khí",
    "khoa ktbg": "Khoa Kinh tế vận tải",
    "khoa ct": "Khoa Công trình",
    "cntt": "Công nghệ thông tin",

    # 3. Thuật ngữ học vụ và đào tạo tín chỉ
    "qc": "quy chế",
    "đk": "đăng ký",
    "dk": "đăng ký",
    "tc": "tín chỉ",
    "hp": "học phần",
    "sv": "sinh viên",
    "dkhp": "đăng ký học phần",
    "đkhp": "đăng ký học phần",
    "ctđt": "chương trình đào tạo",
    "ctdt": "chương trình đào tạo",
    "tkb": "thời khóa biểu",
    "gpa": "GPA điểm trung bình",
    "cpa": "CPA điểm tích lũy",
    "tn": "tốt nghiệp",
    "kltn": "khóa luận tốt nghiệp",
    "đatn": "đồ án tốt nghiệp",
    "datn": "đồ án tốt nghiệp",
    "btl": "bài tập lớn",
    "gdqp": "giáo dục quốc phòng an ninh",
    "gdtc": "giáo dục thể chất",
    "utt": "UTT",
    "gvcn": "giảng viên chủ nhiệm",
    "cvht": "cố vấn học tập",
    "bch": "ban chấp hành",
    "đoàn": "Đoàn Thanh niên",
    "hsv": "Hội Sinh viên",

    # 4. Từ viết tắt mở rộng & từ đồng nghĩa phổ biến (STEP 4.8)
    "hbkkht": "học bổng khuyến khích học tập",
    "cđr": "chuẩn đầu ra",
    "cdr": "chuẩn đầu ra",
    "stk": "số tài khoản",
    "nvqs": "nghĩa vụ quân sự",
    "đrl": "điểm rèn luyện",
    "drl": "điểm rèn luyện",
    "ktx": "ký túc xá",
    "nckh": "nghiên cứu khoa học",
    "gv": "giảng viên",
    "cb": "cán bộ",
    "pt1": "phương thức 1 xét tuyển thẳng",
    "pt2": "phương thức 2 xét điểm thi tốt nghiệp THPT",
    "pt3": "phương thức 3 xét học bạ THPT",
    "pt4": "phương thức 4 xét điểm đánh giá năng lực",
    "e-office": "văn phòng điện tử E-Office ký số",
    "nghanh": "ngành",
    "diem san": "điểm sàn",
    "bn": "bao nhiêu",
    "nhiu": "nhiêu",
    "zay": "vậy",
    "đc": "được",
    "dc": "được",
    "kì": "kỳ",
    "k": "không",
    "ra đời": "thành lập",
    "hoãn đi lính": "tạm hoãn nghĩa vụ quân sự",
    "chấm lại bài thi": "phúc khảo bài thi",
    "nộp hp": "nộp học phí",
    "nop hp": "nộp học phí",
    "nồi cơm điện": "đun nấu trong phòng",
    "bếp điện": "đun nấu trong phòng",
    "chi phí học đại học": "học phí toàn khóa",
    "chi phí học": "học phí",
    "hoc phi 4 nam": "học phí toàn khóa",
    "học phí 4 năm": "học phí toàn khóa",
    "dong tam": "nộp tạm",
    "phó khoa": "Trưởng khoa Phó trưởng khoa",
    "pho khoa": "Trưởng khoa Phó trưởng khoa",
    "truong khoa": "Trưởng khoa Phó trưởng khoa",
    "nau an trong phong": "nấu ăn và sử dụng thiết bị điện trong phòng",
    "tiêu chuẩn bằng cấp": "tiêu chuẩn điều kiện xét tuyển",
    "pk": "phúc khảo",
    "xien": "tiền",
    "gap thay hieu truong": "lịch tiếp công dân Hiệu trưởng",
    "gap hieu truong": "lịch tiếp công dân Hiệu trưởng",
    "khcn": "Khoa học và Công nghệ",
    "dạy về ai": "đào tạo Trí tuệ nhân tạo AI",
    "môn công nghệ thông tin": "ngành Công nghệ thông tin",
    "hoạt động khoa học và công nghệ": "hoạt động Khoa học và Công nghệ",
    "đuổi học": "buộc thôi học",
    "thi cuối kỳ": "thi kết thúc học phần",
    "điểm giữa kỳ": "điểm kiểm tra giữa học phần",
}


def chuan_hoa_cau_hoi(cau_hoi: str) -> str:
    """Thay thế các từ và cụm từ viết tắt phổ biến trong câu hỏi sinh viên bằng cụm từ đầy đủ."""
    van_ban = f" {cau_hoi} "
    
    # Sắp xếp các từ khóa theo độ dài giảm dần để ưu tiên thay thế cụm từ dài trước
    danh_sach_tu_khoa = sorted(TU_DIEN_VIET_TAT_UTT.keys(), key=lambda k: len(k), reverse=True)
    
    for tu_khoa in danh_sach_tu_khoa:
        cum_tu_thay_the = TU_DIEN_VIET_TAT_UTT[tu_khoa]
        # Bắt khớp cụm từ bao quanh bởi khoảng trắng hoặc dấu câu, không dùng look-behind biến thiên
        mau = re.compile(rf"(^|[\s,.\?!;:])({re.escape(tu_khoa)})([\s,.\?!;:]|$)", re.IGNORECASE)
        # Thay thế nhưng vẫn giữ lại dấu phân tách trước và sau
        van_ban = mau.sub(rf"\1{cum_tu_thay_the}\3", van_ban)
        
    return " ".join(van_ban.split())
