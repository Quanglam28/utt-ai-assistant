"""
Tiện ích phân định khóa tuyển sinh, tách ý định thông minh và kiểm định chủ đề/đối tượng.
- 1710/QĐ-ĐHCNGTVT (12/03/2024, Điều 2): Áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau.
- 368/QĐ-ĐHCNGTVT: Áp dụng cho các khóa tuyển sinh trước khóa 75 (K74 trở về trước).
"""

import re
from typing import Dict, Any, List, Set, Tuple
from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet


def nhan_dien_khoa_tuyen_sinh(cau_hoi: str) -> str:
    """
    Nhận diện nhóm khóa tuyển sinh từ câu hỏi:
    - 'TRUOC_K75': K74 trở về trước (368/QĐ-ĐHCNGTVT)
    - 'TU_K75': K75 trở về sau (1710/QĐ-ĐHCNGTVT)
    - 'SO_SANH': Câu hỏi nhắc cả hai phạm vi / cả hai số hiệu
    - 'KHONG_RO': Không nêu khóa tuyển sinh hoặc số hiệu quy chế
    """
    ch_kd = bo_dau_tieng_viet((cau_hoi or "").lower())

    co_truoc_k75 = False
    co_tu_k75 = False

    ch_khoa_scan = re.sub(r"\btruoc\s+(?:k\s*|khoa\s+)75\b", " ", ch_kd)
    for m in re.finditer(r"(?:\bk\s*|khoa\s+)(\d{2})\b", ch_khoa_scan):
        so_khoa = int(m.group(1))
        if 60 <= so_khoa <= 74:
            co_truoc_k75 = True
        elif 75 <= so_khoa <= 90:
            co_tu_k75 = True

    if re.search(r"\btruoc\s+(?:k\s*|khoa\s+)75\b", ch_kd):
        co_truoc_k75 = True

    # Nhận diện mã sinh viên UTT gắn tiền tố khóa (vd: 73DCHT..., 74DCHT21001, K76DCOT1002)
    for m_msv in re.finditer(r"\b(?:k\s*)?(\d{2})dc[a-z]{2,8}\d*\b", ch_kd):
        so_khoa_msv = int(m_msv.group(1))
        if 60 <= so_khoa_msv <= 74:
            co_truoc_k75 = True
        elif 75 <= so_khoa_msv <= 90:
            co_tu_k75 = True

    # Nhận diện tên lớp gắn số khóa cuối tên lớp (vd: 'lớp Công nghệ thông tin 74', 'lớp CNTT 75')
    _tu_loai_tru_si_so = ("si so", "tong so", "gom", "co ", "duoi ", "tren ", "khoang ", "toi thieu", "toi da")
    for m_lop in re.finditer(
        r"\blop\s+([a-z\s]{2,55}?)\b(6[5-9]|7\d|8[0-5])\b(?!\s*(?:sinh\s+vien|sv|hoc\s+vien|tiet|ngay|thang|tuan|diem|phan\s+tram|nguoi|cho|tin\s+chi|%))",
        ch_khoa_scan,
    ):
        span_lop = m_lop.group(1)
        if not any(k in span_lop for k in _tu_loai_tru_si_so):
            so_khoa_lop = int(m_lop.group(2))
            if 65 <= so_khoa_lop <= 74:
                co_truoc_k75 = True
            elif 75 <= so_khoa_lop <= 85:
                co_tu_k75 = True

    if any(p in ch_kd for p in ["truoc khoa 75", "truoc k75", "khoa cu", "truoc nam 2024", "truoc 2024", "368"]):
        co_truoc_k75 = True
    if any(p in ch_kd for p in ["tu khoa 75", "tu k75", "khoa moi", "1710"]):
        co_tu_k75 = True

    if any(y in ch_kd for y in ["2020", "2021", "2022", "2023"]):
        co_truoc_k75 = True
    if any(y in ch_kd for y in ["2024", "2025", "2026"]) and not co_truoc_k75:
        co_tu_k75 = True

    if co_truoc_k75 and co_tu_k75:
        return "SO_SANH"
    if co_truoc_k75:
        return "TRUOC_K75"
    if co_tu_k75:
        return "TU_K75"
    return "KHONG_RO"


def doan_phu_hop_khoa(so_hieu: str, khoa_nhom: str) -> bool:
    """Kiểm tra một văn bản (theo số hiệu) có phù hợp với nhóm khóa đã nhận diện hay không."""
    sh = (so_hieu or "").upper()
    if khoa_nhom == "TRUOC_K75":
        if "1710" in sh:
            return False
    elif khoa_nhom == "TU_K75":
        if "368" in sh:
            return False
    return True


_RE_VO_2677_LONG_GHEP = re.compile(
    r"BỘ\s+GIAO\s+THÔNG\s+VẬN\s+TẢI[\s\S]{0,160}?Số:\s*2677/QĐ\s*-\s*ĐHCNGTVT[\s\S]{0,1700}?(?:Quy\s+chế\s+công\s+tác\s+sinh\s+viên[\s\S]{0,1300}?TS\.\s*Nguyễn\s+Văn\s+Lâm)",
    flags=re.IGNORECASE,
)


def loai_bo_vo_2677_long_ghep(van_ban: str) -> str:
    """Lọc bỏ khối tờ vỏ Quyết định 2677/QĐ-ĐHCNGTVT (Quy chế CTSV) bị lồng trong PDF 2754."""
    if not van_ban:
        return ""
    if "2677" not in van_ban:
        return van_ban
    return _RE_VO_2677_LONG_GHEP.sub("", van_ban).strip()


def nhan_dien_nam_hoc_chinh_sach(cau_hoi: str) -> str:
    """
    Nhận diện mốc năm học áp dụng chính sách miễn, giảm học phí & hỗ trợ chi phí học tập (G9):
    - 'NAM_2024_2025': Năm học 2024–2025 / trước 03/09/2025 (QĐ 2754 trên nền NĐ 81/2021 & 97/2023).
    - 'TU_2025_2027': Từ ngày 03/09/2025 (năm học 2025–2026, 2026–2027 — NĐ 238/2025/NĐ-CP thay thế 81/2021 & 97/2023).
    - 'CHUYEN_TIEP': Câu hỏi đề cập đồng thời cả hai giai đoạn để đối chiếu/so sánh.
    - 'NGOAI_PHAM_VI_NAM': Nêu năm ngoài phạm vi xác minh (ví dụ >= 2028 hoặc <= 2023 không kèm mốc hiện hành).
    - 'KHONG_RO': Không nêu năm học cụ thể.
    """
    ch_kd = bo_dau_tieng_viet((cau_hoi or "").lower())
    if not ch_kd:
        return "KHONG_RO"

    co_2024_2025 = False
    co_2025_2027 = False

    # Quét các cụm khoảng năm học trước để '2024-2025' không bị bắt nhầm thành năm đơn '2025'
    ch_scan = ch_kd
    if re.search(r"\b2024\s*[-–/]\s*2025\b", ch_scan):
        co_2024_2025 = True
        ch_scan = re.sub(r"\b2024\s*[-–/]\s*2025\b", " ", ch_scan)
    if re.search(r"\b2025\s*[-–/]\s*202[67]\b|\b2026\s*[-–/]\s*2027\b", ch_scan):
        co_2025_2027 = True
        ch_scan = re.sub(r"\b2025\s*[-–/]\s*202[67]\b|\b2026\s*[-–/]\s*2027\b", " ", ch_scan)

    if re.search(r"\btruoc\s+(?:ngay\s+)?0?3[/-]0?9[/-]2025\b|\btruoc\s+(?:ngay\s+)?0?3\s+thang\s+0?9\s+nam\s+2025\b", ch_scan):
        co_2024_2025 = True
        ch_scan = re.sub(r"\btruoc\s+(?:ngay\s+)?0?3[/-]0?9[/-]2025\b|\btruoc\s+(?:ngay\s+)?0?3\s+thang\s+0?9\s+nam\s+2025\b", " ", ch_scan)

    if re.search(r"\b(?:tu|sau|ke\s+tu)\s+(?:ngay\s+)?0?3[/-]0?9[/-]2025\b|\b0?3[/-]0?9[/-]2025\b|\b0?3\s+thang\s+0?9\s+nam\s+2025\b", ch_scan):
        co_2025_2027 = True
        ch_scan = re.sub(r"\b(?:tu|sau|ke\s+tu)\s+(?:ngay\s+)?0?3[/-]0?9[/-]2025\b|\b0?3[/-]0?9[/-]2025\b|\b0?3\s+thang\s+0?9\s+nam\s+2025\b", " ", ch_scan)

    if any(k in ch_kd for k in ["81/2021", "97/2023", "2754/qd", "qd 2754", "quyet dinh 2754"]):
        co_2024_2025 = True
    if any(k in ch_kd for k in ["238/2025", "nd 238", "nghi dinh 238"]):
        co_2025_2027 = True

    # Xóa các cụm số hiệu có chứa năm trước khi quét năm đơn lẻ (vd: 81/2021, 97/2023, 20/2021, 238/2025, 66/2013, 42/2013, 35/2014)
    ch_nam_don = re.sub(r"\b\d{1,4}/20\d{2}\b", " ", ch_scan)
    nam_don = [int(m.group(0)) for m in re.finditer(r"\b20\d{2}\b", ch_nam_don)]
    for y in nam_don:
        if y == 2024:
            co_2024_2025 = True
        elif y in (2025, 2026, 2027):
            co_2025_2027 = True
        elif y >= 2028 or y <= 2023:
            if not co_2024_2025 and not co_2025_2027:
                return "NGOAI_PHAM_VI_NAM"

    if co_2024_2025 and co_2025_2027:
        return "CHUYEN_TIEP"
    if co_2025_2027:
        return "TU_2025_2027"
    if co_2024_2025:
        return "NAM_2024_2025"
    return "KHONG_RO"


def la_cau_hoi_chinh_sach_mien_giam_htcpht(cau_hoi: str) -> bool:
    """
    Phân biệt câu hỏi về chính sách miễn, giảm học phí / hỗ trợ chi phí học tập (G10)
    với câu hỏi về mức thu học phí / đơn giá tín chỉ / hạn đóng học phí / tài khoản nộp học phí.
    """
    ch_kd = bo_dau_tieng_viet((cau_hoi or "").lower())
    if not ch_kd:
        return False

    # Nếu hỏi trực tiếp mức thu / đơn giá tín chỉ / hạn đóng học phí / số tài khoản -> KHÔNG phải chính sách MGHP
    if any(
        k in ch_kd
        for k in [
            "muc thu hoc phi", "muc hoc phi", "gia tin chi", "tien 1 tin chi",
            "1 tin chi bao nhieu", "mot tin chi bao nhieu", "hoc phi 1 tin chi",
            "hoc phi mot tin chi", "hoc phi theo tin chi", "bao nhieu tien 1 tin chi",
            "bao nhieu tien mot tin chi", "bieu muc thu", "han nop hoc phi",
            "thoi han nop hoc phi", "han dong hoc phi", "so tai khoan", "chuyen khoan",
        ]
    ):
        return False

    return bool(
        ("mien" in ch_kd and "hoc phi" in ch_kd)
        or "mien 100%" in ch_kd
        or "mien giam" in ch_kd
        or "mien, giam" in ch_kd
        or ("giam" in ch_kd and "hoc phi" in ch_kd)
        or any(
            k in ch_kd
            for k in [
                "ho tro chi phi hoc tap", "ho tro hoc phi", "ho tro tien hoc phi",
                "che do chinh sach", "chinh sach xa hoi", "dien chinh sach",
                "thuong binh", "benh binh", "liet si", "nguoi co cong",
                "ho ngheo", "can ngheo", "khuyet tat", "tan tat", "mo coi",
                "dan toc thieu so", "bao tro xa hoi", "tro cap xa hoi",
                "tai nan lao dong", "benh nghe nghiep",
            ]
        )
    )


def phan_loai_pham_vi_tu_xa(cau_hoi: str) -> str:
    """
    Phân biệt hai ngữ cảnh hoàn toàn khác nhau khi câu hỏi nhắc tới 'từ xa':
    - 'CHUYEN_SANG_TU_XA': Sinh viên chính quy hỏi về quyền/điều kiện chuyển từ chính quy sang hình thức đào tạo từ xa (1710 Điều 11 K3, Điều 14 K7, Điều 16 K3).
    - 'AP_DUNG_HE_TU_XA': Người hỏi đang học hệ đào tạo từ xa hoặc hỏi quy định áp dụng cho chính hệ đào tạo từ xa (1710/368 KHÔNG áp dụng).
    - 'KHONG_LIEN_QUAN': Câu hỏi không nhắc tới đào tạo từ xa.
    """
    ch_kd = bo_dau_tieng_viet((cau_hoi or "").lower())
    if "tu xa" not in ch_kd:
        return "KHONG_LIEN_QUAN"

    nguoi_hoc_dang_o_tx = bool(
        re.search(
            r"(?:^|[\(:])\s*he\s+(?:dao\s+tao\s+)?tu\s+xa\b"
            r"|\b(?:sinh\s+vien|sv|nguoi\s+hoc|hoc\s+vien|toi\s+la(?:\s+sinh\s+vien)?)\s+"
            r"(?:dang\s+theo\s+hoc\s+|dang\s+hoc\s+|theo\s+hoc\s+|hoc\s+)?"
            r"(?:he\s+(?:dao\s+tao\s+)?|chuong\s+trinh\s+(?:dao\s+tao\s+)?|lop\s+)?tu\s+xa\b"
            r"|\b(?:he\s+dao\s+tao|he|chuong\s+trinh\s+dao\s+tao)\s+tu\s+xa\s+"
            r"(?:bi|duoc|phai|co|can|quy\s+dinh|ap\s+dung|thoi\s+gian|tin\s+chi|canh\s+bao|tot\s+nghiep|buoc\s+thoi\s+hoc)",
            ch_kd,
        )
    )
    co_y_dinh_chuyen_sang_tx = bool(
        re.search(
            r"(?:chuyen(?:\s+tu[^.?\n]{0,45})?\s+(?:sang|qua|ve)|xet\s+chuyen(?:\s+sang|\s+qua)?|xin\s+(?:xet\s+)?chuyen(?:\s+sang|\s+qua)?|chuyen\s+hinh\s+thuc(?:\s+dao\s+tao)?(?:\s+sang|\s+qua)?)"
            r"[^.?\n]{0,80}\btu\s+xa\b",
            ch_kd,
        )
    )

    if co_y_dinh_chuyen_sang_tx and not nguoi_hoc_dang_o_tx:
        return "CHUYEN_SANG_TU_XA"
    return "AP_DUNG_HE_TU_XA"


def phan_loai_cau_hoi_thoi_khoa_bieu(cau_hoi: str) -> str:
    """
    Phân biệt 3 ngữ cảnh về thời khóa biểu / lịch học / phòng học:
    - 'LICH_HOC_CU_THE': Hỏi thời khóa biểu chi tiết theo lớp, học kỳ/tuần/ngày cụ thể, phòng học/giờ học/ca học của lớp/môn/cá nhân.
    - 'QUY_DINH_CHUNG': Hỏi quy định, quy trình, nguyên tắc xây dựng thời khóa biểu hoặc xử lý trùng lịch / hủy lớp.
    - 'KHONG_LIEN_QUAN': Câu hỏi không thuộc chủ đề thời khóa biểu / lịch học vận hành.
    """
    ch_kd = bo_dau_tieng_viet((cau_hoi or "").lower())
    if not ch_kd:
        return "KHONG_LIEN_QUAN"

    co_hoi_thoi_luong_tiet = any(
        k in ch_kd
        for k in ["bao nhieu tiet", "may tiet", "mot tin chi", "1 tin chi", "vang mat", "cam thi", "du thi"]
    )
    co_tu_tkb = any(k in ch_kd for k in ["thoi khoa bieu", "tkb", "lich hoc"])
    co_tin_hieu_cu_the = bool(
        re.search(
            r"\b(?:cua\s+lop|cua\s+toi|cua\s+em|cua\s+minh|cua\s+ban|ca\s+nhan|sinh\s+vien\s+k\s*\d{2})\b"
            r"|\b(?:k\s*)?\d{2}dc[a-z]{2,8}\d*\b"
            r"|\blop\s+(?!hoc\b|nao\b|ly\s+thuyet\b|thuc\s+hanh\b)(?:[a-z]+\s+){0,6}(?:k\s*\d{2}|6[5-9]|7\d|8[0-5])\b"
            r"|\b(?:khoa\s+sau|khoa\s+toi|ky\s+sau|ky\s+toi|ky\s+nay|hoc\s+ky\s+sau|hoc\s+ky\s+toi|hoc\s+ky\s+nay|"
            r"hoc\s+ky\s+[123]|ky\s+[123]|tuan\s+sau|tuan\s+toi|tuan\s+nay|ngay\s+mai|hom\s+nay|sang\s+mai|chieu\s+mai|"
            r"thu\s+may|may\s+gio|tiet\s+may|tiet\s+nao|ca\s+nao|phong\s+nao|giang\s+duong\s+nao|o\s+phong\s+nao|hoc\s+o\s+dau)\b",
            ch_kd,
        )
    )
    co_phong_lich = (
        not co_hoi_thoi_luong_tiet
        and any(k in ch_kd for k in ["phong hoc", "ca hoc", "gio hoc", "tiet may", "tiet nao", "lich thi"])
        and (co_tin_hieu_cu_the or any(k in ch_kd for k in ["thoi khoa bieu", "tkb", "lich hoc", "mon ", "hoc phan "]))
    )
    if not co_tu_tkb and not co_phong_lich:
        return "KHONG_LIEN_QUAN"

    co_quy_dinh_xd = any(
        k in ch_kd
        for k in [
            "xay dung thoi khoa bieu", "lap thoi khoa bieu", "quy trinh xay dung",
            "nguyen tac xay dung", "van ban mang tinh bat buoc", "trach nhiem cung cap",
            "cham nhat 01 thang", "trung lich", "huy lop", "khong du si so",
        ]
    )
    co_tra_cuu_tkb = any(
        k in ch_kd
        for k in [
            "thoi khoa bieu chi tiet", "xem thoi khoa bieu", "tra cuu thoi khoa bieu",
            "tra cuu lich hoc", "xem lich hoc", "xin thoi khoa bieu", "cho biet lich hoc",
        ]
    )

    if co_tin_hieu_cu_the or (co_tra_cuu_tkb and not co_quy_dinh_xd):
        return "LICH_HOC_CU_THE"
    if co_quy_dinh_xd or any(k in ch_kd for k in ["quy dinh", "nguyen tac", "quy trinh", "bat buoc", "ke hoach giang day"]):
        return "QUY_DINH_CHUNG"
    return "LICH_HOC_CU_THE"


def doan_dap_ung_lich_hoc_cu_the(doan_text: str) -> bool:
    """
    Kiểm tra đoạn nguồn/Q&A có thực sự chứa dữ liệu thời khóa biểu vận hành cụ thể
    (thứ/tiết/ca/phòng học gắn lớp học phần) thay vì chỉ là quy định chung về xây dựng TKB.
    """
    nd_kd = bo_dau_tieng_viet((doan_text or "").lower())
    if not nd_kd:
        return False
    co_chi_tiet_lich = (
        bool(re.search(r"\bthu\s+[2-7]\b", nd_kd))
        and bool(re.search(r"\btiet\s+\d+(?:\s*[-–]\s*\d+)?\b", nd_kd))
    ) or (
        bool(re.search(r"\bca\s+[1-5]\b", nd_kd))
        and bool(re.search(r"\bphong\s+(?:hoc\s+)?[a-z]?\d{2,4}[a-z]?\b", nd_kd))
    )
    chi_la_quy_dinh_xd = any(
        k in nd_kd
        for k in ["xay dung thoi khoa bieu", "cham nhat 01 thang", "mang tinh bat buoc"]
    )
    return co_chi_tiet_lich and not chi_la_quy_dinh_xd


def loc_doan_theo_khoa(danh_sach_doan: List[Dict[str, Any]], cau_hoi: str) -> List[Dict[str, Any]]:
    """Loại bỏ văn bản sai phạm vi khóa khi người dùng nêu rõ khóa (K74 vs K75)."""
    khoa_nhom = nhan_dien_khoa_tuyen_sinh(cau_hoi)
    if khoa_nhom in ("KHONG_RO", "SO_SANH"):
        return danh_sach_doan
    return [d for d in danh_sach_doan if doan_phu_hop_khoa(d.get("so_hieu", ""), khoa_nhom)]


_NHOM_CHU_DE = [
    ("MIEN_GIAM_HOC_PHI", ["mien giam hoc phi", "mien giam", "con thuong binh", "chinh sach xa hoi", "ho ngheo", "can ngheo", "ho tro chi phi hoc tap", "ho tro tien hoc phi", "thuong binh", "benh binh", "khuyet tat", "mo coi", "dan toc thieu so"]),
    ("HOC_BONG_KHAC", ["hoc bong dau vao", "thu khoa", "a khoa", "hoc bong doanh nghiep", "doanh nghiep", "tai tro", "hoc sinh gioi quoc gia", "hoc sinh gioi quoc te", "khkt quoc te", "khen thuong tot nghiep"]),
    ("HOC_BONG", ["hoc bong", "khuyen khich hoc tap", "hbkkht"]),
    ("THANH_TOAN_HOC_PHI", ["tai khoan", "chuyen khoan", "cu phap", "internet banking", "ngan hang", "dong hoc phi", "nop hoc phi"]),
    ("MUC_HOC_PHI", ["muc hoc phi", "muc thu hoc phi", "bao nhieu tien", "tien hoc phi", "hoc phi"]),
    ("RUT_HOC_PHAN", ["rut bot hoc phan", "rut hoc phan", "huy dang ky"]),
    ("DANG_KY_TIN_CHI", ["dang ky hoc phan", "dang ky mon", "dkhp", "tin chi", "hoc vuot"]),
    ("DIEM_F", ["diem f"]),
    ("THANG_DIEM_TRONG_SO", ["thang diem", "quy doi diem", "trong so", "tinh diem", "diem trung binh", "gpa", "cpa", "tbcht", "cai thien diem"]),
    ("CANH_BAO_THOI_HOC", ["canh bao hoc tap", "canh bao hoc vu", "buoc thoi hoc"]),
    ("TOT_NGHIEP", ["tot nghiep", "cap bang", "van bang"]),
    ("BAO_LUU", ["bao luu", "nghi hoc tam thoi", "tam dung hoc tap"]),
    ("CHUYEN_NGANH_SONG_BANG", ["chuyen nganh", "chuyen truong", "hai chuong trinh", "song bang"]),
    ("KTX", ["ky tuc xa", "ktx", "noi tru"]),
    ("TUYEN_SINH", ["tuyen sinh", "xet tuyen", "diem chuan", "hoc ba", "trung tuyen"]),
    ("CAN_BO_NOI_BO", ["vien chuc", "can bo", "thi dua", "cham cong", "cong tac phi", "xep loai lao dong"]),
]


def nhan_dien_chu_de_ve(doan_text: str) -> Set[str]:
    """Nhận diện tập chủ đề nghiệp vụ độc lập có mặt trong một vế câu hỏi."""
    txt = bo_dau_tieng_viet((doan_text or "").lower())
    ket_qua: Set[str] = set()
    for ten_cd, tu_khoa in _NHOM_CHU_DE:
        if any(k in txt for k in tu_khoa):
            # Tránh gán nhầm MUC_HOC_PHI nếu cụm đã là MIEN_GIAM_HOC_PHI
            if ten_cd == "MUC_HOC_PHI" and "mien giam hoc phi" in txt and "muc hoc phi" not in txt and "muc thu" not in txt:
                continue
            ket_qua.add(ten_cd)
    if "HOC_BONG" in ket_qua and "HOC_BONG_KHAC" in ket_qua:
        if not any(k in txt for k in ["khuyen khich hoc tap", "hbkkht", "loai kha", "loai gioi", "loai xuat sac"]):
            ket_qua.discard("HOC_BONG")
    loai_tkb = phan_loai_cau_hoi_thoi_khoa_bieu(doan_text)
    if loai_tkb == "QUY_DINH_CHUNG":
        ket_qua.add("QUY_DINH_TKB")
    elif loai_tkb == "LICH_HOC_CU_THE":
        ket_qua.add("LICH_HOC_CU_THE")
    return ket_qua


def tach_y_dinh_thong_minh(cau_hoi: str) -> List[str]:
    """
    Phân tách câu hỏi đa ý định theo nguyên tắc nguyên tử hóa chủ đề:
    - Trường hợp 1 (Cùng chủ đề, nhiều thuộc tính như 'tối thiểu và tối đa', 'có tính GPA và xử lý thế nào'):
      KHÔNG tách thành truy vấn mất chủ ngữ/đối tượng.
    - Trường hợp 2 (Nhiều chủ đề độc lập như 'mức học phí và học bổng', 'miễn giảm học phí và học bổng'):
      Tách thành các vế độc lập và bảo toàn ngữ cảnh chung (khóa, năm học).
    """
    raw_parts = [
        p.strip(" ?.,!;")
        for p in re.split(r"\s*(?:;|,(?=\s)|\bvà\b)\s*", cau_hoi, flags=re.IGNORECASE)
        if p and len(p.strip(" ?.,!;").split()) >= 2
    ]
    if len(raw_parts) < 2:
        return []

    # Nếu các vế chia sẻ cùng một mệnh đề mục đích ('X và Y để được Z', ví dụ GPA và tiêu chí để tốt nghiệp) -> giữ nguyên một truy vấn
    if re.search(r"\bvà\b.{2,60}\b(?:để|nhằm|vào\s+thời\s+điểm|khi\s+nào)\b", cau_hoi, flags=re.IGNORECASE):
        return []

    # Kiểm tra từng vế có mang chủ đề độc lập không
    chu_de_tung_ve = [nhan_dien_chu_de_ve(p) for p in raw_parts]
    ve_co_chu_de = [(p, cds) for p, cds in zip(raw_parts, chu_de_tung_ve) if cds]

    # Nếu có vế không mang chủ đề (vế treo thuộc tính như 'xử lý thế nào', 'tối đa bao nhiêu tín chỉ'...) -> KHÔNG tách
    if len(ve_co_chu_de) < 2 or len(ve_co_chu_de) != len(raw_parts):
        return []

    # Giữ nguyên cấu trúc câu đối tượng chung khi vế sau chỉ là cụm thuộc tính ngắn ('học bổng ra sao', 'khen thưởng thế nào')
    if any("MIEN_GIAM_HOC_PHI" in cds for cds in chu_de_tung_ve):
        for p, cds in zip(raw_parts, chu_de_tung_ve):
            p_kd = bo_dau_tieng_viet(p.lower())
            if "HOC_BONG" in cds and len(p_kd.split()) <= 4 and not any(
                m in p_kd for m in ["khuyen khich", "hbkkht", "loai kha", "loai gioi", "loai xuat sac", "dau vao", "thu khoa", "doanh nghiep", "tai tro"]
            ):
                return []

    # Nếu tất cả các vế đều cùng thuộc một nhóm chủ đề hoặc một vế là tập con chủ đề của vế kia (vd 'Thủ khoa và Á khoa ...') -> KHÔNG tách
    tat_ca_cd = set().union(*chu_de_tung_ve)
    if len(tat_ca_cd) <= 1:
        return []
    if len(chu_de_tung_ve) == 2 and (
        chu_de_tung_ve[0].issubset(chu_de_tung_ve[1])
        or chu_de_tung_ve[1].issubset(chu_de_tung_ve[0])
    ):
        return []

    # Bảo toàn ngữ cảnh chung (khóa, năm học) cho từng vế nếu vế đó chưa nêu
    khoa_chung = ""
    m_khoa = re.search(r"\b(?:khóa\s*\d{2}|k\s*\d{2})\b", cau_hoi, flags=re.IGNORECASE)
    if m_khoa:
        khoa_chung = m_khoa.group(0)
    nam_chung = ""
    m_nam = re.search(r"\b20\d{2}(?:\s*[-–]\s*20\d{2})?\b", cau_hoi)
    if m_nam:
        nam_chung = m_nam.group(0)

    ket_qua: List[str] = []
    for p in raw_parts[:3]:
        p_bo_sung = p
        if khoa_chung and not re.search(r"\b(?:khóa\s*\d{2}|k\s*\d{2})\b", p, flags=re.IGNORECASE):
            p_bo_sung = f"{p_bo_sung} {khoa_chung}"
        if nam_chung and not re.search(r"\b20\d{2}\b", p):
            p_bo_sung = f"{p_bo_sung} {nam_chung}"
        ket_qua.append(p_bo_sung)
    return ket_qua


def la_phan_mo_dau_hanh_chinh(van_ban_kd: str) -> bool:
    """Nhận diện đoạn chỉ chứa phần tiêu đề/thể thức ban hành quyết định, không chứa điều khoản nội dung."""
    if not van_ban_kd:
        return False
    co_dau_quyet_dinh = (
        ("quyet dinh" in van_ban_kd and "ve viec ban hanh" in van_ban_kd)
        or ("bo giao thong van tai" in van_ban_kd and "doc lap - tu do - hanh phuc" in van_ban_kd)
    )
    if not co_dau_quyet_dinh:
        return False
    co_noi_dung_quy_pham = bool(
        re.search(r"\bdieu\s+(?:[4-9]|[1-9]\d+)\b", van_ban_kd)
        or re.search(r"\bkhoan\s+\d+\s+dieu\b", van_ban_kd)
        or (len(van_ban_kd) > 1400 and bool(re.search(r"(?:^|\n)\s*[2-9]\.\s+[a-z]{3,}", van_ban_kd)))
    )
    return not co_noi_dung_quy_pham


def _loai_bo_dong_can_cu(nd_kd: str) -> str:
    """Chỉ loại bỏ các dòng tiền đề 'Căn cứ Luật/Thông tư/Nghị quyết...' đầu quyết định, giữ nguyên nội dung quy định."""
    return re.sub(
        r"(?:^|\n)\s*can\s+cu\s+(?:quy\s+che\s+to\s+chuc|thong\s+tu|luat|nghi\s+dinh|nghi\s+quyet|van\s+ban\s+hop\s+nhat|de\s+nghi\s+cua)\b[^;\n]*(?:;|$)",
        " ",
        nd_kd,
    )


def kiem_tra_chu_de_va_doi_tuong_hop_le(cau_hoi: str, doan: Dict[str, Any]) -> bool:
    """
    Kiểm định sự phù hợp thực chất giữa câu hỏi (chủ đề, đối tượng, cụm khái niệm, loại thông tin)
    và đoạn văn bản ứng viên để chặn mọi trường hợp trích dẫn lạc đề do trùng từ đơn.
    """
    ch_kd = bo_dau_tieng_viet((cau_hoi or "").lower())
    nd_kd = bo_dau_tieng_viet((doan.get("noi_dung_nguon_thuc_te") or doan.get("noi_dung") or "").lower())
    nd_body = _loai_bo_dong_can_cu(nd_kd)
    sh = (doan.get("so_hieu") or "").upper()

    # 0. Chặn đoạn chỉ là phần thể thức ban hành văn bản (không chứa quy định nghiệp vụ) và chặn vỏ QĐ 2677 lồng ghép (G10)
    if ("2677" in ch_kd or "quy che cong tac sinh vien" in ch_kd) and any(s in sh for s in ["2754", "238", "4030"]):
        return False
    if "2754" in sh and ("2677/qd" in nd_kd or "so: 2677" in nd_kd or "quy che cong tac sinh vien" in nd_kd):
        return False
    if la_phan_mo_dau_hanh_chinh(nd_kd) and not any(k in ch_kd for k in ["ngay ban hanh", "hieu luc tu ngay", "nguoi ky", "hieu truong ky"]):
        return False

    # G8: Chặn tuyệt đối đoạn/câu trả lời còn chứa phát biểu khẳng định mốc sai lịch sử của 512
    if any(
        bad_512 in nd_kd
        for bad_512 in (
            "512/qd-dhcngtvt",
            "quy dinh 512",
            "suy giam knld tu 81%",
            "21% den duoi 81%",
            "giam 50% den 70% hoc phi",
            "nop ve phong cong tac hssv trong vong 30 ngay",
        )
    ):
        return False

    # 1. Đối tượng Cán bộ / Giảng viên / Viên chức hoặc Sau đại học:
    la_hoi_can_bo_gv = any(k in ch_kd for k in [
        "vien chuc", "can bo", "giang vien", "gio chuan giang day", "dinh muc gio", "giam gio giang",
        "thi dua", "xep loai lao dong", "cham cong", "cong tac phi", "thu nhap tang them",
        "boi duong tieu chuan", "chuc danh nghe nghiep", "giao trinh", "thuong giang vien"
    ])
    la_hoi_quyen_loi_gv = any(k in ch_kd for k in [
        "thuong giang vien", "giam gio giang", "dinh muc gio", "gio chuan giang day",
        "truong bo mon", "truong khoa", "pho khoa"
    ]) and any(k in ch_kd for k in ["thuong", "giam", "gio giang", "dinh muc", "phu cap", "kiem nhiem"])
    la_hoi_sinh_vien = any(k in ch_kd for k in [
        "sinh vien", "hoc phan", "tin chi", "tot nghiep", "diem f", "diem chu",
        "hoc luc", "do an", "khoa luan", "tai nan lao dong", "benh nghe nghiep",
    ])
    if la_hoi_quyen_loi_gv or (la_hoi_can_bo_gv and not la_hoi_sinh_vien):
        if any(s in sh for s in ["1710", "368", "512", "1892", "6868", "6500", "782", "4030", "2754", "238"]):
            return False
    if any(k in ch_kd for k in ["tien si", "nghien cuu sinh", "thac si", "sau dai hoc"]) and not any(k in ch_kd for k in ["lien thong", "chuyen tiep"]):
        if any(s in sh for s in ["1710", "368", "512", "6868", "6500", "4030", "2754", "238"]):
            return False

    # 1b. Hỏi quy đổi giờ chuẩn / tiền khen thưởng bài báo khoa học ISI/Scopus (thuộc quy chế KHCN 689/3789, KHÔNG phải cộng điểm thưởng học phần/KLTN trong 1710)
    if ("bai bao khoa hoc" in ch_kd or "isi" in ch_kd) and any(k in ch_kd for k in ["quy doi", "khen thuong", "tien thuong"]):
        if not any(k in ch_kd for k in ["diem thuong", "cong diem", "khoa luan", "do an", "hoc phan", "kltn", "datn"]):
            if any(s in sh for s in ["1710", "4030", "2754", "238"]):
                return False

    # 2. Hỏi điểm F (không phải hỏi học bổng): không dùng văn bản học bổng/chính sách (512, 4030, 2754, 238), portal đăng ký (782) hay đoạn sai
    if "diem f" in ch_kd and "hoc bong" not in ch_kd:
        if any(s in sh for s in ["512", "782", "4030", "2754", "238", "6868", "6500"]):
            return False
        if "1710" in sh and not any(k in nd_body for k in ("diem f", "f: duoi 4,0", "loai khong dat", "hoc lai", "f 0,0", "quy doi ra diem so")):
            return False
        if "368" in sh and "loai f" not in nd_body and "diem f" not in nd_body:
            return False

    # 3. Hỏi đăng ký tín chỉ / học phần / ĐKHP / kỳ phụ hè: loại văn bản cơ cấu, tuyển sinh, HBKKHT 4030 và MGHP 2754/238
    co_hoi_dkhp_lich = any(
        k in ch_kd
        for k in ["dkhp", "dang ky hoc phan", "dang ky mon", "mo dang ky", "lich dang ky", "ky phu", "hoc ky phu", "hoc ky he", "ky he"]
    )
    la_hoi_chinh_sach_mghp = any(
        k in ch_kd
        for k in [
            "mien giam", "mien, giam", "mien hoc phi", "mien 100%", "giam hoc phi",
            "giam 70%", "giam 50%", "ho tro chi phi hoc tap", "ho tro hoc phi",
            "thuong binh", "benh binh", "liet si", "nguoi co cong", "ho ngheo",
            "can ngheo", "khuyet tat", "tan tat", "mo coi", "dan toc thieu so",
            "bao tro xa hoi", "tro cap xa hoi", "tai nan lao dong", "benh nghe nghiep",
        ]
    )
    if co_hoi_dkhp_lich:
        if "4030" in sh:
            return False
        if any(s in sh for s in ["2754", "238"]) and not la_hoi_chinh_sach_mghp:
            return False
    if any(k in ch_kd for k in ["tin chi", "hoc phan"]) and any(k in ch_kd for k in ["dang ky", "rut", "toi thieu", "toi da", "hoc vuot"]):
        if "4030" in sh and "hoc bong" not in ch_kd:
            return False
        if any(s in sh for s in ["2754", "238"]) and not la_hoi_chinh_sach_mghp:
            return False
        if not any(k in ch_kd for k in ["phong dao tao", "chuc nang", "nhiem vu", "co cau"]):
            if any(s in sh for s in ["1441", "1453", "1457", "1439", "12/QC"]):
                return False
        if not any(k in ch_kd for k in ["tuyen sinh", "xet tuyen", "nhap hoc"]):
            if any(s in sh for s in ["01/DA", "312/TB", "01/GT", "1672"]):
                return False
        if "portal" in ch_kd or "quy trinh dang ky" in ch_kd:
            if "1710" in sh and "portal" not in nd_body and "cong thong tin" not in nd_body:
                return False
        if not any(k in ch_kd for k in ["rut", "huy", "cong nhan", "chuyen doi", "trao doi", "hop tac", "lien thong", "thoi gian toi da hoan thanh", "bao luu", "do an", "khoa luan", "chuyen truong", "chuyen nganh", "cai thien"]):
            if "1710" in sh and "khoi luong toi thieu" not in nd_body and "khoi luong toi da" not in nd_body:
                if any(k in nd_body for k in ["chuyen doi tin chi", "do an hoac khoa luan", "chuyen truong", "hoc cai thien", "tu y bo hoc", "nghia vu dong hoc phi", "no dong tu dau khoa", "thoi gian toi da de sinh vien hoan thanh"]):
                    return False

    # 4. Hỏi bảo lưu / nghỉ học tạm thời (cho phép tham chiếu chéo khoản 5 Điều 2 Trang 3 khi hỏi thời gian tối đa)
    if any(k in ch_kd for k in ["bao luu", "nghi hoc tam thoi", "tam dung hoc tap"]):
        if "845" in sh:
            return False
        cho_phep_tham_chieu_dieu2_k5 = (
            "1710" in sh
            and any(k in ch_kd for k in ["bao lau", "toi da", "keo dai", "thoi han", "thoi gian"])
            and "thoi gian toi da de sinh vien hoan thanh" in nd_body
        )
        if not any(m in nd_body for m in ["bao luu", "nghi hoc tam thoi", "tam dung hoc tap"]) and not cho_phep_tham_chieu_dieu2_k5:
            return False
        if "canh bao" not in ch_kd and "canh bao hoc tap" in nd_body and "thu tuc bao luu" not in nd_body:
            return False
        if "khong tot nghiep" not in ch_kd and "sinh vien khong tot nghiep duoc cap giay chung nhan" in nd_body and "nghi hoc tam thoi" not in nd_body:
            return False
        if "trung tuyen" in ch_kd and "bao luu ket qua trung tuyen" not in nd_body:
            return False

    # 4b. Hỏi cảnh báo học tập / cảnh báo học vụ / buộc thôi học / bảo lưu / nghỉ học tạm thời học vụ chung:
    if any(k in ch_kd for k in ["canh bao hoc tap", "canh bao hoc vu", "canh bao ket qua hoc tap"]):
        if "canh bao" not in nd_body or any(s in sh for s in ["4030", "2754", "238"]):
            return False
    if any(k in ch_kd for k in ["buoc thoi hoc", "duoi hoc", "nghi hoc tam thoi", "bao luu", "tam dung hoc", "chuyen nganh", "chuyen truong", "chuyen co so", "thoi gian toi da", "hoan thanh chuong trinh", "hoan thanh khoa hoc"]) and not la_hoi_chinh_sach_mghp and "hoc bong" not in ch_kd:
        if any(s in sh for s in ["4030", "2754", "238", "6868", "6500"]):
            return False
    # 4c. Hỏi lịch sử thành lập / truyền thống / sứ mạng / tầm nhìn của trường: không lấy 2754/238 (tránh khớp 'nghệ thuật truyền thống') hay 4030
    if any(k in ch_kd for k in ["thanh lap", "lich su", "truyen thong", "tien than", "su mang", "tam nhin"]) and not la_hoi_chinh_sach_mghp:
        if any(s in sh for s in ["4030", "2754", "238", "6868", "6500"]):
            return False

    # 5. Hỏi học phí nói chung / miễn giảm / học bổng (G7, G8, G9)
    la_hoi_muc_thu_tin_chi = any(
        k in ch_kd
        for k in [
            "muc thu hoc phi", "muc hoc phi", "gia tin chi", "tien 1 tin chi",
            "1 tin chi bao nhieu", "mot tin chi bao nhieu", "hoc phi 1 tin chi",
            "hoc phi mot tin chi", "hoc phi theo tin chi", "bao nhieu tien 1 tin chi",
            "bao nhieu tien mot tin chi",
        ]
    )
    if "hoc phi" in ch_kd:
        if la_hoi_muc_thu_tin_chi or not any(
            k in ch_kd
            for k in [
                "mien giam", "mien", "giam", "hoc bong", "thuong binh", "benh binh",
                "liet si", "nguoi co cong", "ho ngheo", "can ngheo", "khuyet tat",
                "tan tat", "mo coi", "dan toc thieu so", "bao tro xa hoi",
                "tro cap xa hoi", "ho tro chi phi hoc tap", "chinh sach xa hoi",
                "tai nan lao dong", "benh nghe nghiep",
            ]
        ):
            if any(s in sh for s in ["512", "4030", "2754", "238", "01/GT", "3789", "689", "1457", "1441", "1672", "215", "542", "921"]):
                return False
            if not any(k in ch_kd for k in [
                "no dong", "no hoc phi", "khong dong", "chua dong", "chua nop", "khong nop",
                "cham dong", "cham nop", "tre han", "thang dau tien", "du thi", "thi cuoi ky",
                "thi ket thuc", "cam thi", "diem f", "loai khoi danh sach", "ky luat", "nghia vu",
                "qua han", "vi pham", "xu ly hoc vu", "nghi hoc", "thoi hoc", "tin chi",
                "hoc lai", "cai thien",
            ]) or any(k in ch_kd for k in ["bao nhieu tien", "muc thu", "2025-2026", "2026-2027"]):
                if any(s in sh for s in ["1710", "368"]):
                    return False
            if "hoc phi" not in nd_body:
                return False
        if not any(k in ch_kd for k in ["vien chuc", "giang vien", "nghien cuu sinh", "boi duong", "nguoi lao dong"]):
            if "2104" in sh:
                return False

    la_hoi_mghp_hoac_doi_tuong_cs = (
        ("mien" in ch_kd and "hoc phi" in ch_kd)
        or "mien 100%" in ch_kd
        or "mien giam" in ch_kd
        or ("giam" in ch_kd and "hoc phi" in ch_kd)
        or any(
            k in ch_kd
            for k in [
                "ho ngheo", "can ngheo", "thuong binh", "benh binh", "liet si",
                "nguoi co cong", "khuyet tat", "tan tat", "mo coi", "dan toc thieu so",
                "bao tro xa hoi", "tro cap xa hoi", "tai nan lao dong", "benh nghe nghiep",
                "ho tro chi phi hoc tap", "ho tro tien hoc phi", "chinh sach xa hoi",
            ]
        )
    )
    if la_hoi_mghp_hoac_doi_tuong_cs:
        if any(s in sh for s in ["1710", "368", "1672", "4030"]):
            return False
        # G8: Tách bạch đúng từng nhóm đối tượng chính sách trong đoạn nguồn
        if any(k in ch_kd for k in ["thuong binh", "benh binh", "liet si", "nguoi co cong", "chat doc hoa hoc"]):
            if not any(m in nd_body for m in ["thuong binh", "benh binh", "liet si", "liet sy", "nguoi co cong", "chat doc hoa hoc"]):
                return False
        if "rat it nguoi" in ch_kd and "rat it nguoi" not in nd_body:
            return False
        if any(k in ch_kd for k in ["khuyet tat", "tan tat"]):
            if not any(m in nd_body for m in ["khuyet tat", "tan tat"]):
                return False
            if any(k in ch_kd for k in ["ho ngheo", "can ngheo"]) and any(k in ch_kd for k in ["hoc bong", "phuong tien", "do dung"]):
                if not any(m in nd_body for m in ["ho ngheo", "can ngheo"]):
                    return False
        if any(k in ch_kd for k in ["ho ngheo", "can ngheo"]) and not any(m in nd_body for m in ["ho ngheo", "can ngheo"]):
            return False
        if any(k in ch_kd for k in ["mo coi", "bao tro xa hoi", "tro cap xa hoi", "20/2021"]):
            if not any(m in nd_body for m in ["mo coi", "bao tro xa hoi", "tro cap xa hoi", "20/2021"]):
                return False
        if any(k in ch_kd for k in ["tai nan lao dong", "benh nghe nghiep"]):
            if not any(m in nd_body for m in ["tai nan lao dong", "benh nghe nghiep"]):
                return False
        if "ho tro chi phi hoc tap" in ch_kd and "ho tro chi phi hoc tap" not in nd_body:
            return False

        # G8: Chặn dùng đoạn đơn lẻ của NĐ 238 chỉ quy định cho mầm non / phổ thông / trung cấp khi hỏi sinh viên đại học UTT
        if "238" in sh and any(k in ch_kd for k in ["sinh vien", "sv", "dai hoc", "utt"]) and not any(
            k in ch_kd for k in ["mam non", "mau giao", "pho thong", "trung cap", "cao dang"]
        ):
            if any(m in nd_body for m in ["tre em mam non", "hoc sinh pho thong", "trinh do trung cap"]) and not any(
                m in nd_body
                for m in [
                    "sinh vien", "giao duc dai hoc", "co so giao duc dai hoc",
                    "nguoi hoc thuoc doi tuong duoc mien, giam hoc phi",
                    "nguoi hoc thuoc dien mien, giam hoc phi",
                    "nghi dinh nay co hieu luc",
                ]
            ):
                return False

        # G9: Chuyển tiếp năm học chính sách (2024–2025 vs từ 03/09/2025 cho 2025–2027)
        nam_cs = nhan_dien_nam_hoc_chinh_sach(cau_hoi)
        if nam_cs == "NGOAI_PHAM_VI_NAM" and any(s in sh for s in ["2754", "238"]):
            return False
        if nam_cs == "TU_2025_2027":
            # Khi câu hỏi thuộc giai đoạn 2025–2027, chặn các đoạn đơn lẻ của 2754 (không kèm 238/2025)
            # mang thời hạn cũ (hết tháng 10 / tháng 2-3 / VP Một cửa / Mẫu 01) hoặc nền 81/2021 đơn lẻ;
            # chỉ cho phép đoạn 2754 đơn lẻ đối với HTCPHT DTTS (QĐ 66/2013 - Điều 6) hoặc SV khuyết tật nghèo (TTLT 42/2013 - Điều 7).
            if "2754" in sh and "238" not in sh and "238/2025" not in nd_kd:
                cho_phep_2754_tiep_tuc = (
                    (
                        "ho tro chi phi hoc tap" in ch_kd
                        and any(m in nd_body for m in ["doi tuong duoc ho tro chi phi hoc tap", "dieu 6.", "66/2013"])
                    )
                    or (
                        any(k in ch_kd for k in ["khuyet tat", "tan tat"])
                        and any(k in ch_kd for k in ["ho ngheo", "can ngheo"])
                        and any(m in nd_body for m in ["chinh sach hoc bong va ho tro phuong tien", "dieu 7.", "42/2013"])
                    )
                )
                if not cho_phep_2754_tiep_tuc:
                    return False
        elif nam_cs == "NAM_2024_2025":
            # Khi câu hỏi chỉ hỏi riêng năm học 2024–2025 (trước 03/09/2025), không dùng đoạn đơn lẻ của NĐ 238/2025
            if "238" in sh and "2754" not in sh and "2754" not in nd_kd:
                return False

    # G7: Chặn chéo 2 chiều giữa 4030 (HBKKHT) và 2754/238 (MGHP/HTCPHT)
    la_ngoai_le_hb_khuyet_tat_ngheo = (
        "hoc bong" in ch_kd
        and any(k in ch_kd for k in ["khuyet tat", "tan tat"])
        and any(k in ch_kd for k in ["ho ngheo", "can ngheo"])
    )
    la_cau_hon_hop_ho_ngheo_htcpht = (
        "hoc bong" in ch_kd
        and any(k in ch_kd for k in ["ho ngheo", "can ngheo"])
        and any(k in ch_kd for k in ["ho tro chi phi hoc tap", "ho tro hoc phi", "mien giam hoc phi", "mien hoc phi"])
        and "khuyet tat" in nd_body
    )
    la_tin_hieu_hbkkht_hoac_hb_khac = any(
        k in ch_kd
        for k in [
            "khuyen khich", "hbkkht", "loai kha", "loai gioi", "loai xuat sac",
            "gpa", "tbcht", "diem trung binh chung", "15 tin chi", "diem f", "ren luyen",
            "2.50", "2,50", "3.20", "3,20", "3.60", "3,60",
            "dau vao", "thu khoa", "a khoa", "hoc sinh gioi", "khkt",
            "doanh nghiep", "tai tro", "tot nghiep",
        ]
    )
    if "hoc bong" in ch_kd:
        if any(s in sh for s in ["2754", "238"]):
            if la_tin_hieu_hbkkht_hoac_hb_khac:
                return False
            if not (la_ngoai_le_hb_khuyet_tat_ngheo or la_cau_hon_hop_ho_ngheo_htcpht):
                return False

    if "hoc bong" in ch_kd and "tot nghiep" not in ch_kd:
        if any(s in sh for s in ["1710", "368", "1672", "689", "3789", "1439", "1457", "1441", "1453"]):
            return False
        if not any(m in nd_body for m in ["hoc bong", "hbkkht"]):
            return False
        nd_dec = re.sub(r"(\d),(\d)", r"\1.\2", nd_body)
        if any(k in ch_kd for k in ["loai kha", "loai gioi", "loai xuat sac", "gpa", "tbcht", "diem trung binh chung hoc tap", "2.50", "2,50", "3.20", "3,20", "3.60", "3,60"]):
            if any(s in sh for s in ["2754", "238"]) or not any(m in nd_dec for m in ["gpa", "tbcht", "diem trung binh chung hoc tap", "3.60", "3.20", "2.50"]):
                return False
            if "loai kha" in ch_kd and not ("loai kha" in nd_dec or "2.50" in nd_dec):
                return False
            if "loai gioi" in ch_kd and not ("loai gioi" in nd_dec or "3.20" in nd_dec):
                return False
            if "loai xuat sac" in ch_kd and not ("xuat sac" in nd_dec or "3.60" in nd_dec):
                return False
        if any(k in ch_kd for k in ["dau vao", "hoc sinh gioi quoc gia", "hoc sinh gioi quoc te", "khkt"]):
            if any(s in sh for s in ["4030", "2754", "238"]) or not any(m in nd_body for m in ["dau vao", "quoc gia", "quoc te", "hoc sinh gioi", "khkt"]):
                return False
        if any(k in ch_kd for k in ["doanh nghiep", "tai tro"]):
            if any(s in sh for s in ["4030", "2754", "238"]) or not any(m in nd_body for m in ["doanh nghiep", "tai tro"]):
                return False
    if any(k in ch_kd for k in ["thu khoa", "a khoa"]):
        if any(s in sh for s in ["1710", "368", "4030", "2754", "238"]) or not any(m in nd_body for m in ["thu khoa", "a khoa"]):
            return False
    if "hoc bong" in ch_kd and "tot nghiep" in ch_kd and any(s in sh for s in ["4030", "2754", "238"]):
        return False
    if ("mien giam" in ch_kd or "mien" in ch_kd) and "hoc phi" in ch_kd:
        if not ("hoc phi" in nd_body and any(m in nd_body for m in ["mien ", "mien,", "giam "])):
            return False
    if "thi sinh" in ch_kd and any(k in ch_kd for k in ["khuyet tat", "dan toc thieu so"]) and not any(k in ch_kd for k in ["ky tuc xa", "ktx", "noi tru"]):
        if "215" in sh:
            return False

    # 6. Hỏi tuyển sinh / nguyện vọng / xét tuyển / đánh giá năng lực / nhập học tân SV / giải HSG xét tuyển / ngành mới mở / chất lượng cao
    if any(k in ch_kd for k in [
        "nguyen vong", "xet tuyen", "diem san", "diem chuan", "to hop mon", "hoc ba", "tuyen thang",
        "hoc sinh gioi", "nganh moi mo", "nganh hoc moi mo", "trung tuyen", "hotline tuyen sinh", "hoi dong tuyen sinh",
        "ho so nhap hoc", "tan sinh vien", "thu tuc nhap hoc",
        "danh gia nang luc", "danh gia tu duy", "dhqghn", "dhqg", "do vao truong", "thi vao truong",
        "xet diem", "lay bao nhieu diem", "phuong thuc tuyen sinh",
    ]):
        if any(s in sh for s in ["1710", "368", "3789", "1672", "1441", "1453", "1457", "3827", "4030", "6500", "6868", "1892"]):
            return False
        if any(s in sh for s in ["2754", "238"]) and not any(
            k in ch_kd for k in ["mien giam", "mien, giam", "mien hoc phi", "giam hoc phi", "ho tro chi phi hoc tap"]
        ):
            return False
    if "chat luong cao" in ch_kd or "tang cuong tieng anh" in ch_kd:
        if any(s in sh for s in ["1710", "368"]) and "chat luong cao" not in nd_body:
            return False

    # 7. Neo khái niệm phức hợp & danh từ riêng đa âm tiết (tránh khớp đồng âm từng âm tiết rời rạc như 'cập nhật'+'văn bản' -> 'Nhật Bản' hay 'thai sản'+'nguyên tắc' -> 'Thái Nguyên')
    for neo in [
        "nguyen vong", "trung tuyen", "phuc khao",
        "thai nguyen", "vinh phuc", "phu tho", "nhat ban", "han quoc",
        "tri tue nhan tao", "open day", "tu van tuyen sinh", "ngay hoi trai nghiem"
    ]:
        if neo in ch_kd and neo not in nd_body:
            return False
    if re.search(r"\bhoan\s+thi\b", ch_kd):
        if not (re.search(r"\bhoan\s+thi\b", nd_body) or any(m in nd_body for m in ["don xin hoan", "thu tuc hoan", "khong toi du thi duoc", "duoc phep hoan thi"])):
            return False
        if ("thu tuc" in ch_kd or "om dau" in ch_kd or "bi om" in ch_kd) and not any(m in nd_body for m in ["don ", "thu tuc", "nam vien", "giay xac nhan", "truoc gio", "khong toi du thi duoc", "duoc phep hoan thi"]):
            return False
    if "uu tien" in ch_kd and "thi sinh" in ch_kd and "uu tien" not in nd_body:
        return False

    # 7b. Hội đồng trường / cơ cấu bộ máy lãnh đạo: bắt buộc xuất hiện trong nội dung quy phạm, không dùng 1672/1710/4030/2754/238
    if "hoi dong truong" in ch_kd:
        if "hoi dong truong" not in nd_body or any(s in sh for s in ["1672", "1710", "368", "4030", "2754", "238"]):
            return False
    if any(k in ch_kd for k in ["co cau to chuc", "bo may", "ban giam hieu", "chuc nang", "nhiem vu chinh", "e-office", "ky so"]):
        if any(s in sh for s in ["1710", "368", "1672", "4030", "2754", "238"]):
            return False
        if "hoi dong truong" not in ch_kd:
            if not any(m in nd_body for m in ["ban giam hieu", "hieu truong", "cac phong", "cac khoa", "don vi truc thuoc", "cac don vi"]):
                return False
        elif not any(m in nd_body for m in ["co cau to chuc", "bo may", "hoi dong truong"]):
            return False
    if "ra soat" in ch_kd and "chuong trinh dao tao" in ch_kd and "ra soat" not in nd_body:
        return False

    # 7c. Điểm rèn luyện (921 / Thông tư 16) — QĐ 1710, QĐ 368, QĐ 4030 (HBKKHT) và 2754/238 (MGHP) không quy định khung đánh giá điểm rèn luyện
    if "ren luyen" in ch_kd:
        if "hoc bong" not in ch_kd and any(s in sh for s in ["1710", "368", "4030", "2754", "238"]):
            return False
        if "ren luyen" not in nd_body:
            return False
        if any(k in ch_kd for k in ["tot nghiep", "xet tot nghiep", "hang tot nghiep"]):
            if "tot nghiep" not in nd_body or any(s in sh for s in ["512", "4030", "2754", "238"]):
                return False
        if any(k in ch_kd for k in ["khung diem", "thang diem 100", "xep loai ket qua ren luyen"]):
            if "100" not in nd_body and "xuat sac" not in nd_body:
                return False

    # 7d. Địa chỉ / trụ sở / cơ sở đào tạo / thông tin liên hệ / đối tác / cổng phản ánh
    la_hoi_chuyen_hoc_vu = any(
        x in ch_kd for x in ["chuyen co so", "chuyen nganh", "chuyen truong", "chuyen noi hoc"]
    )
    la_hoi_dia_chi_ro = any(k in ch_kd for k in ["dia chi", "tru so chinh", "so 54", "o dau"])
    if la_hoi_dia_chi_ro or ("co so dao tao" in ch_kd and not la_hoi_chuyen_hoc_vu):
        co_dia_chi_vat_ly = any(
            m in nd_body
            for m in ["trieu khuc", "lam son", "tan thinh", "thanh xuan", "so 54", "pho ", "duong ", "phuong ", "quan ", "vinh yen", "co so dao tao"]
        )
        if not co_dia_chi_vat_ly or any(s in sh for s in ["1710", "368", "1672", "01/DA", "312/TB", "4030", "2754", "238"]):
            return False
        if "tru so chinh" in ch_kd and not any(m in nd_body for m in ["tru so chinh", "trieu khuc", "so 54"]):
            return False
    if any(k in ch_kd for k in ["lien he", "hotline", "dien thoai", "phan anh kien nghi", "cong thong tin dien tu"]):
        if any(k in ch_kd for k in ["dien thoai", "hotline"]) and not re.search(r"\b0\d{2,3}[\.\s-]?\d{3}", nd_body) and not any(m in nd_body for m in ["dien thoai", "hotline"]):
            return False
        if not any(m in nd_body for m in ["dien thoai", "hotline", "email", "@", "http", "website", "lien he", "phan anh"]):
            return False
        if "hanh chinh" in ch_kd and "tuyen sinh" not in ch_kd and "01/DA" in sh:
            return False
        if "phan anh" in ch_kd and not any(m in nd_body for m in ["phan anh", "kien nghi"]):
            return False
    if any(k in ch_kd for k in ["doi tac doanh nghiep", "hop tac doanh nghiep", "lien ket dao tao va tuyen dung", "hop tac dao tao va tuyen dung", "lien ket tuyen dung"]):
        if any(s in sh for s in ["1710", "368", "1672"]) or not any(m in nd_body for m in ["doi tac", "tap doan", "tong cong ty", "ky ket hop tac", "vla"]):
            return False
    if any(k in ch_kd for k in ["trao doi sinh vien", "lien ket quoc te"]):
        if not any(m in nd_body for m in ["trao doi sinh vien", "lien ket quoc te", "hop tac quoc te"]):
            return False

    # 7e. Tiềm năng nghề nghiệp / cơ hội việc làm: văn bản thành lập khoa & quy chế 1710 không chứng minh cơ hội việc làm/tỷ lệ/thu nhập
    if any(k in ch_kd for k in ["tiem nang nghe nghiep", "co hoi viec lam", "ty le co viec lam", "co viec lam", "muc luong", "thu nhap", "ra truong lam"]):
        if any(s in sh for s in ["1710", "368", "1672"]):
            return False
        nd_no_center = nd_body.replace("du hoc viec lam", "")
        if not any(m in nd_no_center for m in ["viec lam", "nghe nghiep", "vi tri cong tac", "thu nhap", "muc luong", "%", "ra truong"]):
            return False

    # 7f. Chuẩn đầu ra Ngoại ngữ (6500) / CNTT (6868), G12-G13 tách phạm vi tuyển sinh, Placement Test, lưu học sinh nước ngoài & các miền khác
    la_hoi_cdr_chung = any(k in ch_kd for k in ["chuan dau ra", "toeic", "ielts", "vstep", "mos", "ic3", "tieng anh dau vao", "placement test", "6868", "6500"])
    if ("6868" in sh or "6500" in sh) and not la_hoi_cdr_chung and not any(k in ch_kd for k in ["ngoai ngu", "cong nghe thong tin", "tin hoc"]):
        return False
    if ("6868" in sh or "6500" in sh) and any(k in ch_kd for k in ["hoc bong", "mien giam", "ho tro chi phi", "2754", "238", "4030"]):
        return False
    if la_hoi_cdr_chung:
        # G12: Chặn 6500/6868/1892 cho câu hỏi tuyển sinh đầu vào / quy đổi IELTS xét tuyển đại học
        if any(k in ch_kd for k in ["xet tuyen", "tuyen sinh", "cong diem", "tuyen thang", "dau vao dai hoc"]) and any(s in sh for s in ["1892", "6500", "6868"]):
            return False
        # G13: Placement Test / kiểm tra tiếng Anh đầu vào không có căn cứ trong 6500/6868
        if any(k in ch_kd for k in ["tieng anh dau vao", "placement test", "xep lop tieng anh", "khao sat nang luc tieng anh"]) and any(s in sh for s in ["6500", "6868"]):
            return False
        # G13: Điều 1 Khoản 3 QĐ 6500 không áp dụng đối với lưu học sinh nước ngoài
        if any(k in ch_kd for k in ["luu hoc sinh", "sinh vien nuoc ngoai", "nguoi nuoc ngoai"]) and any(s in sh for s in ["6500", "1892"]):
            return False
        if "tieng anh dau vao" in ch_kd and not (any(m in nd_body for m in ["tieng anh", "ngoai ngu"]) and any(m in nd_body for m in ["dau vao", "kiem tra", "phan loai"])):
            return False
        if any(s in sh for s in ["1710", "368", "01/DA", "01/GT", "1439", "1545", "1441", "1453", "1457", "4030", "2754", "238"]) and not any(m in nd_body for m in ["toeic", "ielts", "vstep", "ic3", "mos", "b1", "tieng anh dau vao", "trinh do tieng anh", "thong tu 03"]):
            return False
        if "chuan dau ra" in ch_kd and any(k in ch_kd for k in ["chung chi", "bat buoc", "ngoai ngu", "cong nghe thong tin", "tin hoc"]) and "ra soat" not in ch_kd and "chu ky" not in ch_kd:
            if not any(m in nd_body for m in ["toeic", "ielts", "vstep", "ic3", "mos", "thong tu 03", "bac 3", "bac 4", "bac 5"]):
                return False
    if any(k in ch_kd for k in ["co so vat chat", "phong hoc", "giang duong", "khuon vien"]) and "sua chua" not in ch_kd:
        if "1710" in sh or not any(m in nd_body for m in ["khuon vien", "so huu khuon vien", "phong thi nghiem chuyen sau"]):
            return False
    if any(k in ch_kd for k in ["khach ngoai", "khach den", "noi quy cong truong"]):
        if not any(m in nd_body for m in ["khach den", "noi quy ra", "cong chinh", "giay to tuy than"]):
            return False
    if any(k in ch_kd for k in ["trang phuc", "nep song van minh", "dong phuc"]):
        if not any(m in nd_body for m in ["trang phuc", "nep song", "dong phuc"]):
            return False
    if any(k in ch_kd for k in ["the sinh vien", "mat the"]):
        if "the sinh vien" not in nd_body:
            return False
    if any(k in ch_kd for k in ["ky thuat o to", "nganh o to"]) and "o to" not in nd_body:
        return False
    if any(k in ch_kd for k in ["thanh lap tu nam nao", "lich su hinh thanh", "truyen thong ra sao"]):
        if not any(m in nd_body for m in ["lich su", "truyen thong", "tien than", "1945", "630/qd"]):
            return False
    if ("nckh" in ch_kd or "nghien cuu khoa hoc" in ch_kd) and any(k in ch_kd for k in ["tu nam thu may", "nam thu may", "nam may"]):
        if "nam thu" not in nd_body:
            return False
    if any(k in ch_kd for k in ["cau lac bo", "ngoai khoa"]) and not any(m in nd_body for m in ["cau lac bo", "clb", "ngoai khoa"]):
        return False
    if "le phi" in ch_kd and "le phi" not in nd_body:
        return False
    if "mat khau" in ch_kd and not any(m in nd_body for m in ["quen mat khau", "khoi phuc mat khau", "cap lai mat khau"]):
        return False
    if any(k in ch_kd for k in ["tai khoan email", "email truong", "@utt.edu.vn", "cap tai khoan"]):
        nd_raw_low = (doan.get("noi_dung_nguon_thuc_te") or doan.get("noi_dung") or "").lower()
        if any(k in ch_kd for k in ["email", "@utt"]) and not any(m in nd_raw_low for m in ["email", "@utt", "thư điện tử"]):
            return False
        if any(k in ch_kd for k in ["thoi diem", "khi nao", "bao gio", "vao luc"]) and not any(m in nd_body for m in ["sau khi", "nhap hoc", "tan sinh vien", "thoi diem", "truoc khi", "tuan "]):
            return False
        if not any(m in nd_raw_low for m in ["tài khoản", "@utt", "cấp email", "khôi phục mật khẩu", "mật khẩu"]):
            return False
    # 7g. Bảo vệ chủ đề tốt nghiệp / văn bằng / tuyển sinh / học sinh giỏi / tổ hợp / gia đình / tín chỉ / trọng số / thang điểm
    la_hoi_tot_nghiep_dh = any(k in ch_kd for k in ["xet tot nghiep", "cong nhan tot nghiep", "bang tot nghiep", "dot xet tot nghiep", "nhan bang", "ho so xet tot nghiep", "dieu kien tot nghiep", "tot nghiep dai hoc"])
    if la_hoi_tot_nghiep_dh and not any(k in ch_kd for k in ["thpt", "tuyen sinh", "xet tuyen", "nhap hoc"]):
        if "01/DA" in sh.upper() or "tuyen sinh dai hoc" in nd_body or "tot nghiep chuong trinh thpt" in nd_body:
            return False
    if any(k in ch_kd for k in ["van bang 2", "van bang hai", "song bang", "hai chuong trinh"]):
        if not any(m in nd_body for m in ["chuong trinh thu hai", "them mot bang tot nghiep", "hai chuong trinh"]):
            return False
    elif not any(k in ch_kd for k in ["chuong trinh thu hai", "nganh thu hai", "bang thu hai"]):
        if "hoc cung luc hai chuong trinh" in nd_body:
            return False
        if "chuong trinh thu hai" in nd_body and not any(m in nd_body for m in ["xet va cong nhan tot nghiep", "dieu 25. dieu kien cong nhan tot nghiep"]):
            return False
    if any(k in ch_kd for k in ["phan biet", "ghi hinh thuc", "co ghi"]) and any(k in ch_kd for k in ["hinh thuc dao tao", "van bang", "tren bang", "bang tot nghiep"]):
        if "che do bao cao" in nd_body or "hinh thuc dao tao" not in nd_body or not any(m in nd_body for m in ["khong ghi hinh thuc", "tren van bang", "ghi tren bang"]):
            return False
    if any(k in ch_kd for k in ["nhan bang", "cap bang"]) and any(k in ch_kd for k in ["bao lau", "thoi han", "thoi gian", "khi nao", "may thang", "bao nhieu thang", "sau khi tot nghiep", "sau khi ra truong"]):
        nd_body_diploma = re.sub(r"\b(?:cac\s+)?khoa\s+tuyen\s+sinh\b", " ", nd_body)
        if "tuyen sinh" in nd_body_diploma or "xet tuyen" in nd_body_diploma or "so goc cap phat" in nd_body or not any(m in nd_body for m in ["cap bang", "nhan bang", "trao bang", "van bang"]) or not re.search(r"\b(?:ngay|tuan|thang)\b", nd_body):
            return False
    if "dot xet tot nghiep" in ch_kd or ("xet tot nghiep" in ch_kd and any(k in ch_kd for k in ["thang nao", "bao nhieu dot", "khi nao"])):
        if not (("dot " in nd_body or "nhieu dot" in nd_body) and "tot nghiep" in nd_body):
            return False
    if "tot nghiep" in ch_kd and ("tot nghiep" not in nd_body or ("nckh" not in ch_kd and "xep loai de tai nckh" in nd_body)):
        return False
    if "ho so" in ch_kd and "tot nghiep" in ch_kd and not any(m in nd_body for m in ["ho so", "don de nghi", "don gui"]):
        return False
    if "hoc sinh gioi" in ch_kd and "hoc sinh gioi" not in nd_body:
        return False
    if ("to hop mon" in ch_kd or "to hop xet tuyen" in ch_kd) and any(k in ch_kd for k in ["gom nhung", "to hop nao", "la gi", "pho bien"]):
        if not re.search(r"\b[abcd]\d{2}\b", nd_body):
            return False
    if "phong thi nghiem" in ch_kd and not any(m in nd_body for m in ["phong thi nghiem", "thuc hanh", "lab"]):
        return False
    if any(k in ch_kd for k in ["gia dinh", "phu huynh"]) and any(k in ch_kd for k in ["gui thong bao", "bao ve", "ve cho gia dinh"]):
        if not any(m in nd_body for m in ["gia dinh", "phu huynh", "nguoi than"]):
            return False
    if "tin chi" in ch_kd and any(k in ch_kd for k in ["toi da", "toi thieu", "bao nhieu tin chi", "khoi luong hoc tap"]):
        cho_phep_xep_loai_hoc_luc_1710 = ("1710" in sh and ("hoc luc" in ch_kd or "yeu" in ch_kd) and "xep loai hoc luc" in nd_body)
        if not cho_phep_xep_loai_hoc_luc_1710 and ("tin chi" not in nd_body or not any(m in nd_body for m in ["toi da", "toi thieu", "khoi luong", "dang ky"])):
            return False
    if any(k in ch_kd for k in ["trong so", "cot diem thanh phan", "ty le trong so"]):
        if not any(m in nd_body for m in ["trong so", "chuyen can", "diem thanh phan", "0,2", "0,3", "0,5", "10%", "30%", "60%"]):
            return False
    if "quy doi" in ch_kd and any(k in ch_kd for k in ["diem chu", "thang diem 4", "diem 10"]):
        if any(s in sh for s in ["4030", "2754", "238"]):
            return False
        if not any(m in nd_body for m in ["quy doi", "4,0", "4.0", "8,5", "8.5", "thang diem 4"]):
            return False
    if any(k in ch_kd for k in ["gpa", "tich luy", "tot nghiep"]) and not any(k in ch_kd for k in ["diem f", "hoc lai", "rot mon", "khong dat"]):
        if "diem f" in nd_body and "tinh vao diem trung binh" in nd_body and not any(m in nd_body for m in ["xet tot nghiep", "cong nhan tot nghiep", "2.00", "2,00"]):
            return False
    if any(k in ch_kd for k in ["khen thuong", "chinh sach thuong", "tien thuong", "phan thuong", "duoc thuong", "thuong gi"]):
        if "tot nghiep" in ch_kd and any(s in sh for s in ["1710", "368", "4030", "2754", "238"]):
            return False
        if any(s in sh for s in ["2754", "238"]):
            return False
        if not any(m in nd_body for m in ["khen thuong", "tien thuong", "phan thuong", "giay khen", "bang khen", "muc thuong", "hoc bong"]):
            return False
    if ("hoac bi ky luat" in ch_kd or "bi ky luat" in ch_kd) and "hoc bong" in ch_kd:
        if "ky luat" not in nd_body:
            return False
    if "khao sat" in ch_kd and ("khao sat" not in nd_body or ("bat buoc" in ch_kd and "bat buoc" not in nd_body)):
        return False
    che_do_tu_xa = phan_loai_pham_vi_tu_xa(cau_hoi)
    if che_do_tu_xa == "AP_DUNG_HE_TU_XA":
        if "tu xa" not in nd_body:
            return False
        # Quyết định 1710 (chính quy K75+) và 368 (chính quy K74 trở về trước) KHÔNG điều chỉnh hệ đào tạo từ xa;
        # cụm 'đào tạo từ xa' trong 1710 chỉ là hình thức chuyển đến cho sinh viên chính quy.
        if any(s in sh for s in ["1710", "368"]):
            return False
        tieu_de_kd = bo_dau_tieng_viet((doan.get("ten_tai_lieu") or doan.get("tieu_de") or "").lower())
        la_vb_tu_xa = any(m in tieu_de_kd for m in ["dao tao tu xa", "tu xa trinh do dai hoc"])
        if not la_vb_tu_xa and any(m in nd_body for m in ["dai hoc chinh quy", "he chinh quy", "chuyen sang hinh thuc", "chuyen qua chuong trinh"]):
            return False
    elif che_do_tu_xa == "CHUYEN_SANG_TU_XA":
        if "tu xa" not in nd_body:
            return False
        co_ngu_canh_chuyen = (
            any(m in nd_body for m in ["chuyen sang", "chuyen qua", "xet chuyen"])
            or bool(re.search(r"chuyen\s+tu[^.\n]{0,45}\bsang\b[^.\n]{0,45}\btu\s+xa\b", nd_body))
        )
        if not co_ngu_canh_chuyen:
            return False
    if any(k in ch_kd for k in ["mot cua", "giay chung nhan sinh vien", "giay xac nhan sinh vien", "tam hoan nvqs", "hoan nghia vu", "dich vu cong", "thu tuc hanh chinh"]):
        if "phuc khao" not in ch_kd and ("1672" in sh or "1710" in sh):
            return False
        if any(s in sh for s in ["4030", "2754", "238"]) and not la_hoi_chinh_sach_mghp:
            return False
        if not any(m in nd_body for m in ["mot cua", "giay chung nhan", "tam hoan", "dich vu hanh chinh", "dich vu cong", "thu tuc hanh chinh"]):
            return False
    if any(k in ch_kd for k in ["mang dien thoai", "tai lieu vao phong thi"]) and not any(m in nd_body for m in ["phong thi", "cam thi", "dinh chi thi", "ky luat thi"]):
        return False
    if "bang diem" in ch_kd and "giang vien" in ch_kd:
        if not (any(m in nd_body for m in ["bang diem", "nhap diem"]) and any(m in nd_body for m in ["thoi han", "ngay", "nop "]) and "giang vien" in nd_body):
            return False
    if any(k in ch_kd for k in ["nghi phep nam", "nghi om", "di cong tac"]) and not any(m in nd_body for m in ["nghi phep", "nghi om", "cong tac phi"]):
        return False
    if any(k in ch_kd for k in ["trung lich", "huy lop", "khong du si so"]):
        if not any(m in nd_body for m in ["trung lich", "huy lop", "si so", "mo lop"]):
            return False
        if any(k in ch_kd for k in ["xu ly", "lam the nao", "cach nao"]):
            if not any(m in nd_body for m in ["chuyen lop", "dang ky bo sung", "rut hoc phan", "dang ky lai", "hoan hoc phi", "trung lich"]):
                return False
    if "nghi hoc co phep" in ch_kd and "co phep" not in nd_body:
        return False
    if ("bien soan" in ch_kd and "giao trinh" in ch_kd) and not ("bien soan" in nd_body and "giao trinh" in nd_body):
        return False
    if "khoa kinh te van tai" in ch_kd and "kinh te van tai" not in nd_body:
        return False
    if ("khoa cong nghe thong tin" in ch_kd or "khoa cntt" in ch_kd) and not any(m in nd_body for m in ["khoa cong nghe thong tin", "khoa cntt"]):
        return False
    if ("do an tot nghiep" in ch_kd or "khoa luan tot nghiep" in ch_kd) and "giang vien" in ch_kd:
        if "giang vien" not in nd_body or not any(m in nd_body for m in ["do an", "khoa luan"]):
            return False
    if ("nckh" in ch_kd or "nghien cuu khoa hoc" in ch_kd) and not any(m in nd_body for m in ["nckh", "nghien cuu khoa hoc"]):
        return False
    if "gio chuan" in ch_kd and not any(m in nd_body for m in ["gio chuan", "dinh muc"]):
        return False

    # 8. Hỏi điểm sàn/điểm chuẩn
    if any(k in ch_kd for k in ["diem san", "diem chuan"]):
        if "diem chuan" in ch_kd and not any(m in nd_body for m in ["diem chuan", "diem trung tuyen"]):
            return False
        if not any(m in nd_body for m in ["diem san", "nguong dam bao", "diem chuan", "diem trung tuyen"]):
            return False
        for co_so_kw in ["thai nguyen", "vinh phuc"]:
            if co_so_kw in ch_kd and co_so_kw not in nd_body:
                return False
        for nhom_nganh_kw in ["cong nghe thong tin", "o to", "logistics", "xay dung", "co khi", "dien tu", "kinh te", "ke toan"]:
            if nhom_nganh_kw in ch_kd and nhom_nganh_kw not in nd_body:
                return False
        la_hoi_nganh_cu_the = any(m in ch_kd for m in ["nganh ", "cntt", "cong nghe thong tin", "o to", "logistics", "xay dung", "luat", "ke toan", "tai chinh", "quan tri"])
        if la_hoi_nganh_cu_the and not any(k in ch_kd for k in ["khoi nganh", "toan truong", "cac nganh chung"]):
            if any(g in nd_body for g in ["khoi nganh", "muc chung", "15.00", "15,00", "tat ca cac nganh", "nguong dam bao chat luong dau vao"]):
                return False

    # 9. Hỏi xác nhận nhập học trực tuyến
    if "xac nhan nhap hoc" in ch_kd:
        if any(s in sh for s in ["1710", "368"]) or "xac nhan nhap hoc" not in nd_body:
            return False

    # 10. Hỏi điều kiện dự thi / chuyên cần / cấm thi theo loại học phần (Điều 9 Khoản 2)
    la_hoi_chuyen_can_thi = (
        any(k in ch_kd for k in ["vang mat", "vang qua", "nghi hoc qua", "chuyen can", "tham gia hoc tap", "so tiet", "cam thi", "dieu kien du thi", "duoc du thi"])
        and any(k in ch_kd for k in ["du thi", "cam thi", "thi ket thuc", "thi cuoi ky"])
        and "hoc phi" not in ch_kd
        and "hoan thi" not in ch_kd
        and not any(k in ch_kd for k in ["mang dien thoai", "tai lieu vao phong thi", "thi ho"])
    )
    if la_hoi_chuyen_can_thi:
        if any(s in sh for s in ["4030", "2754", "238", "6868", "6500"]):
            return False
        for loai_chua_co_dinh_muc in ["quoc phong", "the chat", "e-learning", "e learning", "truc tuyen", "online"]:
            if loai_chua_co_dinh_muc in ch_kd and loai_chua_co_dinh_muc not in nd_body:
                return False
        if any(k in ch_kd for k in ["do an", "khoa luan"]) and not any(m in nd_body for m in ["do an", "khoa luan"]):
            return False
        if any(k in ch_kd for k in ["do an", "khoa luan"]) and "60%" in nd_body and not re.search(r"(?:do an|khoa luan)[^.\n]{0,80}(?:vang|tham du|du thi)", nd_body):
            return False

    # 11. Hỏi thời khóa biểu chi tiết / lịch học / phòng học theo lớp, học kỳ hoặc cá nhân
    if phan_loai_cau_hoi_thoi_khoa_bieu(cau_hoi) == "LICH_HOC_CU_THE":
        if not doan_dap_ung_lich_hoc_cu_the(nd_body):
            return False

    return True


_DAU_HIEU_TRA_LOI_THU_TUC = (
    "thu tuc", "quy trinh", "lam don", "viet don", "nop don", "don xin", "don de nghi",
    "kem ho so", "giay gioi thieu", "giay xac nhan", "xuat trinh", "khai bao",
    "gui hieu truong", "thong qua phong", "thong qua khoa", "mot cua", "cong thong tin",
    "cong dich vu", "dang ky truc tuyen", "portal", "cac buoc", "buoc 1", "buoc 2", "lap bien ban",
    "ky nhay", "ky duyet", "luan chuyen", "kiem tra phuong tien", "nop tai", "truoc ky hoc",
    "tuan truoc", "truoc khi bat dau", "ban giao", "tiep nhan", "hoan tat", "thanh toan qua",
    "huong dan", "trinh tu",
)


def kiem_tra_khop_y_dinh_va_chu_de_qa(
    cau_hoi: str,
    cau_tra_loi: str,
    cau_hoi_qa: str = "",
) -> Tuple[bool, str]:
    """
    Kiểm định Q&A có thực sự trả lời đúng loại ý định và phạm vi chủ đề của câu hỏi hay không:
    1. Câu hỏi đa ý định (>= 2 vế chủ đề độc lập) không được trả lời bằng Q&A đơn chủ đề.
    2. Bảo đảm các chủ đề đặc thù (cảnh báo học tập, bảo lưu...) khớp nội dung câu trả lời.
    3. Phân biệt hỏi thủ tục / quy trình / cách nộp đơn với Q&A chỉ nêu điều kiện.
    4. Phân biệt hỏi thời gian tối đa / kéo dài bao lâu với Q&A chỉ nêu điều kiện.
    """
    ch_kd = bo_dau_tieng_viet((cau_hoi or "").lower())
    ans_kd = bo_dau_tieng_viet((cau_tra_loi or "").lower())
    if not ch_kd or not ans_kd:
        return False, "Thiếu nội dung câu hỏi hoặc câu trả lời Q&A."

    ans_clean_neg = re.sub(r"khong\s+thuoc\s+(?:cac\s+)?truong\s+hop[^.;]*", " ", ans_kd)

    ves = tach_y_dinh_thong_minh(cau_hoi)
    if len(ves) >= 2:
        ans_topics = nhan_dien_chu_de_ve(ans_clean_neg)
        for v in ves:
            v_cds = nhan_dien_chu_de_ve(v)
            if v_cds and not (v_cds & ans_topics):
                return False, "Câu hỏi có nhiều ý độc lập nhưng Q&A đơn chủ đề không bao phủ đủ các ý."

    if any(k in ch_kd for k in ["canh bao hoc tap", "canh bao hoc vu", "canh bao ket qua hoc tap"]):
        if "canh bao" not in ans_kd:
            return False, "Câu hỏi về cảnh báo học tập nhưng nội dung Q&A không đề cập quy định cảnh báo."

    if any(k in ch_kd for k in ["buoc thoi hoc", "duoi hoc"]):
        if not any(m in ans_kd for m in ["buoc thoi hoc", "thoi hoc", "dinh chi", "xoa ten"]):
            return False, "Câu hỏi về buộc thôi học nhưng nội dung Q&A không đề cập quy định buộc thôi học."

    if any(k in ch_kd for k in ["bao luu", "nghi hoc tam thoi", "tam dung hoc tap"]):
        if not any(m in ans_kd for m in ["bao luu", "nghi hoc tam thoi", "tam dung"]):
            return False, "Câu hỏi về bảo lưu/nghỉ học tạm thời nhưng nội dung Q&A không đề cập chủ đề này."

    la_hoi_diem_hoac_tg = any(k in ch_kd for k in [
        "bao nhieu diem", "may diem", "diem san", "diem chuan", "bao lau",
        "may ngay", "bao nhieu gio", "thoi gian giai quyet", "thoi gian tra ket qua",
    ])
    la_hoi_thu_tuc = (not la_hoi_diem_hoac_tg) and any(k in ch_kd for k in [
        "thu tuc", "quy trinh", "cac buoc", "buoc nao", "lam don", "nop don",
        "viet don", "cach dang ky", "dang ky nhu the nao", "dang ky ra sao",
    ])
    if la_hoi_thu_tuc:
        qa_kd = bo_dau_tieng_viet((cau_hoi_qa or "").lower())
        if qa_kd:
            qa_hoi_thoi_luong_dinh_luong = any(k in qa_kd for k in [
                "bao lau", "keo dai", "toi da bao", "may nam", "may thang", "may tuan",
                "may ngay", "bao nhieu diem", "may diem", "bao nhieu tin chi", "may tin chi",
            ])
            qa_la_thu_tuc = any(k in qa_kd for k in [
                "thu tuc", "quy trinh", "cac buoc", "cach dang ky", "lam don", "nop don", "viet don", "ho so",
            ])
            if qa_hoi_thoi_luong_dinh_luong and not qa_la_thu_tuc:
                return False, "Câu hỏi yêu cầu thủ tục/quy trình nhưng câu hỏi gốc của Q&A hỏi thời lượng/định lượng, không dùng biến thể lệch ý định."
        # Loại bỏ các câu lưu ý phân biệt phụ để tránh khớp nhầm Q&A thời lượng/điều kiện thành Q&A thủ tục đầy đủ
        ans_chinh_thu_tuc = re.sub(r"luu y phan biet[^.]*(?:\.|$)", " ", ans_kd)
        if not any(m in ans_chinh_thu_tuc for m in _DAU_HIEU_TRA_LOI_THU_TUC):
            return False, "Câu hỏi yêu cầu thủ tục/quy trình nhưng Q&A chỉ nêu điều kiện/lưu ý phụ, chưa bao phủ trình tự thực hiện."

    if any(k in ch_kd for k in ["toi da keo dai", "keo dai bao lau", "thoi gian toi da", "toi da bao lau"]):
        if not any(m in ans_kd for m in ["toi da", "khong qua", "khong vuot qua", "tinh vao thoi gian"]):
            return False, "Câu hỏi yêu cầu thời gian tối đa nhưng Q&A không nêu giới hạn thời gian."

    if phan_loai_pham_vi_tu_xa(cau_hoi) == "AP_DUNG_HE_TU_XA":
        if any(s in ans_kd for s in ["1710", "368", "dai hoc chinh quy", "he chinh quy", "chuyen sang hinh thuc", "chuyen qua chuong trinh"]):
            return False, "Câu hỏi thuộc hệ đào tạo từ xa nhưng nội dung Q&A áp dụng cho hệ đại học chính quy."

    return True, "Hợp lệ"
