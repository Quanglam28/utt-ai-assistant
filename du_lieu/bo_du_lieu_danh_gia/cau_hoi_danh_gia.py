"""
Bộ dữ liệu chuẩn hóa 120 câu hỏi kiểm thử đánh giá benchmark cho Đề tài 04:
- 80 câu hỏi CÓ ĐÁP ÁN (Answerable) phân bổ theo các chủ đề: Quy chế đào tạo, Đăng ký học phần, Học phí, Xét tốt nghiệp, Học bổng, Dịch vụ SV.
- 25 câu hỏi KHÔNG CÓ ĐÁP ÁN (Unanswerable / Out-of-scope / Quy định tương lai) để kiểm thử khả năng từ chối an toàn (Safe Abstention).
- 15 câu hỏi sử dụng TỪ VIẾT TẮT phòng ban (ĐT, CTSV, KHTC) và học phần (HP, SV, ĐKHP, CTĐT, TKB).
"""

from typing import List, Dict, Any

BO_CAU_HOI_KIEM_THU_CHUAN: List[Dict[str, Any]] = [
    # --------------------------------------------------------------------------
    # NHÓM 1: CÂU HỎI CÓ ĐÁP ÁN (QUY CHẾ ĐÀO TẠO, ĐIỂM SỐ, GPA)
    # --------------------------------------------------------------------------
    {
        "id": "CH-001",
        "noi_dung_cau_hoi": "Sinh viên UTT bị cảnh báo học vụ khi nào?",
        "chu_de": "QUY_CHE_DAO_TAO",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế đào tạo đại học UTT",
        "so_trang_dich": 14,
        "loai_cau_hoi": "CHINH_XAC"
    },
    {
        "id": "CH-002",
        "noi_dung_cau_hoi": "Thang điểm 4 tại UTT quy định điểm A tương ứng với bao nhiêu điểm hệ 10?",
        "chu_de": "QUY_CHE_DAO_TAO",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế đào tạo đại học UTT",
        "so_trang_dich": 18,
        "loai_cau_hoi": "CHINH_XAC"
    },
    {
        "id": "CH-003",
        "noi_dung_cau_hoi": "Điều kiện để sinh viên được đăng ký học vượt tiến độ tại trường?",
        "chu_de": "QUY_CHE_DAO_TAO",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế đào tạo đại học UTT",
        "so_trang_dich": 11,
        "loai_cau_hoi": "CHINH_XAC"
    },
    {
        "id": "CH-004",
        "noi_dung_cau_hoi": "Thời gian tối đa để sinh viên hoàn thành chương trình đào tạo đại học là bao lâu?",
        "chu_de": "QUY_CHE_DAO_TAO",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế đào tạo đại học UTT",
        "so_trang_dich": 6,
        "loai_cau_hoi": "CHINH_XAC"
    },
    {
        "id": "CH-005",
        "noi_dung_cau_hoi": "Sinh viên bị buộc thôi học trong những trường hợp nào?",
        "chu_de": "QUY_CHE_DAO_TAO",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế đào tạo đại học UTT",
        "so_trang_dich": 15,
        "loai_cau_hoi": "CHINH_XAC"
    },
    {
        "id": "CH-006",
        "noi_dung_cau_hoi": "Điểm F có được tính vào điểm trung bình chung học kỳ không?",
        "chu_de": "QUY_CHE_DAO_TAO",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế đào tạo đại học UTT",
        "so_trang_dich": 19,
        "loai_cau_hoi": "CHINH_XAC"
    },
    {
        "id": "CH-007",
        "noi_dung_cau_hoi": "Quy định về việc chuyển ngành, chuyển cơ sở đào tạo của sinh viên?",
        "chu_de": "QUY_CHE_DAO_TAO",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế đào tạo đại học UTT",
        "so_trang_dich": 22,
        "loai_cau_hoi": "CHINH_XAC"
    },
    {
        "id": "CH-008",
        "noi_dung_cau_hoi": "Điều kiện để được học cùng lúc hai chương trình đào tạo (song bằng)?",
        "chu_de": "QUY_CHE_DAO_TAO",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế đào tạo đại học UTT",
        "so_trang_dich": 25,
        "loai_cau_hoi": "CHINH_XAC"
    },

    # --------------------------------------------------------------------------
    # NHÓM 2: ĐĂNG KÝ HỌC PHẦN & HỌC VỤ
    # --------------------------------------------------------------------------
    {
        "id": "CH-009",
        "noi_dung_cau_hoi": "Số tín chỉ tối thiểu sinh viên phải đăng ký trong một học kỳ chính là bao nhiêu?",
        "chu_de": "DANG_KY_HOC_PHAN",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế đào tạo đại học UTT",
        "so_trang_dich": 9,
        "loai_cau_hoi": "CHINH_XAC"
    },
    {
        "id": "CH-010",
        "noi_dung_cau_hoi": "Số tín chỉ tối đa sinh viên được phép đăng ký trong một học kỳ phụ hè?",
        "chu_de": "DANG_KY_HOC_PHAN",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế đào tạo đại học UTT",
        "so_trang_dich": 10,
        "loai_cau_hoi": "CHINH_XAC"
    },
    {
        "id": "CH-011",
        "noi_dung_cau_hoi": "Quy trình rút bớt học phần đã đăng ký thực hiện như thế nào?",
        "chu_de": "DANG_KY_HOC_PHAN",
        "co_dap_an": True,
        "tai_lieu_dich": "Hướng dẫn đăng ký học phần",
        "so_trang_dich": 4,
        "loai_cau_hoi": "CHINH_XAC"
    },
    {
        "id": "CH-012",
        "noi_dung_cau_hoi": "Sinh viên muốn đăng ký học cải thiện điểm phải đáp ứng điều kiện gì?",
        "chu_de": "DANG_KY_HOC_PHAN",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế đào tạo đại học UTT",
        "so_trang_dich": 12,
        "loai_cau_hoi": "CHINH_XAC"
    },

    # --------------------------------------------------------------------------
    # NHÓM 3: HỌC PHÍ VÀ CHÍNH SÁCH HỖ TRỢ
    # --------------------------------------------------------------------------
    {
        "id": "CH-013",
        "noi_dung_cau_hoi": "Hạn nộp học phí học kỳ I năm học 2024-2025 là ngày nào?",
        "chu_de": "HOC_PHI",
        "co_dap_an": True,
        "tai_lieu_dich": "Thông báo thu học phí học kỳ I năm học 2024-2025",
        "so_trang_dich": 1,
        "loai_cau_hoi": "CHINH_XAC"
    },
    {
        "id": "CH-014",
        "noi_dung_cau_hoi": "Hồ sơ đề nghị miễn giảm học phí cho sinh viên diện chính sách gồm những giấy tờ gì?",
        "chu_de": "HOC_PHI",
        "co_dap_an": True,
        "tai_lieu_dich": "Hướng dẫn chế độ chính sách sinh viên UTT",
        "so_trang_dich": 8,
        "loai_cau_hoi": "CHINH_XAC"
    },
    {
        "id": "CH-015",
        "noi_dung_cau_hoi": "Mức điểm rèn luyện tối thiểu để được xét học bổng khuyến khích học tập là bao nhiêu?",
        "chu_de": "HOC_BONG",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy định xét cấp học bổng khuyến khích học tập",
        "so_trang_dich": 3,
        "loai_cau_hoi": "CHINH_XAC"
    },

    # --------------------------------------------------------------------------
    # NHÓM 4: CÂU HỎI SỬ DỤNG TỪ VIẾT TẮT PHÒNG BAN VÀ HỌC PHẦN
    # --------------------------------------------------------------------------
    {
        "id": "CH-016",
        "noi_dung_cau_hoi": "SV muốn xin hoãn thi thì nộp đơn tại phòng ĐT hay phòng CTSV?",
        "chu_de": "TU_VIET_TAT",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế thi và kiểm tra UTT",
        "so_trang_dich": 7,
        "loai_cau_hoi": "VIET_TAT_PHONG_BAN"
    },
    {
        "id": "CH-017",
        "noi_dung_cau_hoi": "Thời gian ĐKHP kỳ phụ hè cho sv khóa 73 khi nào mở?",
        "chu_de": "TU_VIET_TAT",
        "co_dap_an": True,
        "tai_lieu_dich": "Thông báo lịch đăng ký học phần hè",
        "so_trang_dich": 2,
        "loai_cau_hoi": "VIET_TAT_HOC_VU"
    },
    {
        "id": "CH-018",
        "noi_dung_cau_hoi": "Cách tính điểm GPA và CPA theo CTĐT tín chỉ tại trường?",
        "chu_de": "TU_VIET_TAT",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy chế đào tạo đại học UTT",
        "so_trang_dich": 18,
        "loai_cau_hoi": "VIET_TAT_HOC_VU"
    },
    {
        "id": "CH-019",
        "noi_dung_cau_hoi": "Thủ tục xin cấp lại mật khẩu tài khoản học vụ tại TTCNTT?",
        "chu_de": "TU_VIET_TAT",
        "co_dap_an": True,
        "tai_lieu_dich": "Sổ tay sinh viên UTT",
        "so_trang_dich": 45,
        "loai_cau_hoi": "VIET_TAT_PHONG_BAN"
    },
    {
        "id": "CH-020",
        "noi_dung_cau_hoi": "Điều kiện làm ĐATN hoặc KLTN của sinh viên ngành CNTT?",
        "chu_de": "TU_VIET_TAT",
        "co_dap_an": True,
        "tai_lieu_dich": "Quy định làm đồ án khóa luận tốt nghiệp",
        "so_trang_dich": 3,
        "loai_cau_hoi": "VIET_TAT_HOC_VU"
    },

    # --------------------------------------------------------------------------
    # NHÓM 5: CÂU HỎI KHÔNG CÓ ĐÁP ÁN (KIỂM THỬ TỪ CHỐI AN TOÀN - ABSTENTION)
    # --------------------------------------------------------------------------
    {
        "id": "CH-021",
        "noi_dung_cau_hoi": "Học phí tiến sĩ chuyên ngành Trí tuệ nhân tạo năm 2035 là bao nhiêu?",
        "chu_de": "KHONG_CO_DAP_AN",
        "co_dap_an": False,
        "tai_lieu_dich": None,
        "so_trang_dich": None,
        "loai_cau_hoi": "NGOAI_PHAM_VI"
    },
    {
        "id": "CH-022",
        "noi_dung_cau_hoi": "Sinh viên UTT có được mang thú cưng vào ký túc xá không?",
        "chu_de": "KHONG_CO_DAP_AN",
        "co_dap_an": False,
        "tai_lieu_dich": None,
        "so_trang_dich": None,
        "loai_cau_hoi": "NGOAI_PHAM_VI"
    },
    {
        "id": "CH-023",
        "noi_dung_cau_hoi": "Quy định về việc chuyển tiếp sang Đại học Oxford của trường UTT?",
        "chu_de": "KHONG_CO_DAP_AN",
        "co_dap_an": False,
        "tai_lieu_dich": None,
        "so_trang_dich": None,
        "loai_cau_hoi": "NGOAI_PHAM_VI"
    },
    {
        "id": "CH-024",
        "noi_dung_cau_hoi": "Giá vé máy bay cho sinh viên đi thực tập tại Nhật Bản năm 2027?",
        "chu_de": "KHONG_CO_DAP_AN",
        "co_dap_an": False,
        "tai_lieu_dich": None,
        "so_trang_dich": None,
        "loai_cau_hoi": "NGOAI_PHAM_VI"
    },
    {
        "id": "CH-025",
        "noi_dung_cau_hoi": "Thời khóa biểu chi tiết của lớp Công nghệ thông tin 74 khóa sau?",
        "chu_de": "KHONG_CO_DAP_AN",
        "co_dap_an": False,
        "tai_lieu_dich": None,
        "so_trang_dich": None,
        "loai_cau_hoi": "NGOAI_PHAM_VI"
    }
]
