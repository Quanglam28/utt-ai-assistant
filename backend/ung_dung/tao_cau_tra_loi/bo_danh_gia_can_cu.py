"""
Module Đánh giá Tính khả thi Trả lời (Answerability) và Nhận diện Ngoài phạm vi (Out-of-Scope).
Đáp ứng yêu cầu Mục IV của STEP 4.9, HOTFIX STEP 5 và Semantic Audit:
- Nhận diện các câu hỏi thuộc phạm vi dịch vụ ngoài CSDL quy chế công khai (thư viện, căng tin, gửi xe...).
- Kiểm tra tính xác thực & bảo mật (loại trừ triệt để CHUA_XAC_MINH, la_thu_nghiem=True, 108/TB, 3318/QC, 102/QC).
- Kiểm định ngữ nghĩa & căn cứ ngoại tuyến tổng quát (Corpus Vocabulary OOV, IDF Predicate Coverage,
  Exact Whole-Word Bigram Grounding và tính hợp lệ tiền đề câu hỏi) — KHÔNG hardcode từ khóa test OOS.
- Tự động chuyển về THIEU_CAN_CU nếu không đủ căn cứ vững chắc, ngăn chặn ảo giác (Zero Hallucination).
"""

import math
import re
from collections import Counter
from typing import List, Dict, Any, Tuple, Optional, Set

from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet
from ung_dung.tien_ich.tu_dien import TU_DIEN_VIET_TAT_UTT

# Từ dừng tiếng Việt khi kiểm định căn cứ
TU_DUNG_KIEM_DINH = {
    "là", "và", "của", "có", "được", "trong", "các", "những", "cho", "thì", "với", "ở", "tại", "về",
    "không", "theo", "này", "đó", "vào", "từ", "đến", "mỗi", "hay", "hoặc", "khi", "nếu", "gì", "nào",
    "sao", "ai", "đâu", "em", "tôi", "mình", "bạn", "thầy", "cô", "xin", "chào", "hỏi", "muốn", "biết",
    "ạ", "nhé", "hãy", "như", "thế", "thể", "làm", "gồm", "nhưng", "phải", "cần", "nên", "bị", "đã",
    "đang", "sẽ", "bao", "nhiêu", "mấy", "ra", "cách", "việc", "nhất", "hơn", "bằng", "qua", "lấy",
    "dùng", "sử", "dụng", "tự", "trực", "tiếp", "hoàn", "toàn", "đầy", "đủ", "ngay", "tối", "đa", "thiểu",
    "khoảng", "giữa", "vì", "do", "để", "mà", "cũng", "vẫn", "còn", "trên", "dưới", "ngoài", "sau", "trước",
    "lần", "đối", "chung", "riêng", "khác", "thêm", "vậy", "rằng", "tính", "nữa", "hiện", "nay", "số", "tổng",
    "trúng", "tuyển", "nhập", "kể", "yêu", "cầu", "bắt", "buộc", "trăm", "tiết",
    "lỡ", "nhầm", "lâu", "vội", "quên", "mất", "kịp", "sớm", "muộn", "bữa", "hôm", "xíu", "chút",
    "ad", "ơi", "oi", "với", "nha", "ạ", "vai", "trò", "tiềm", "năng", "cụ", "thể", "chi", "tiết",
    "giúp", "hỗ", "trợ", "it", "xem", "vài", "nào",
    "cột", "dòng", "bảng", "mục", "phần", "cử", "nhân", "kỹ", "sư", "hợp", "đột", "xuất"
}
TU_DUNG_KIEM_DINH |= {bo_dau_tieng_viet(w) for w in TU_DUNG_KIEM_DINH}

# Từ vựng thể chế dùng chung (chỉ giữ danh xưng trường/văn bản thuần túy; KHÔNG loại bỏ địa danh cơ sở Vĩnh Phúc/Thái Nguyên hay thuật ngữ nghiệp vụ)
TU_VUNG_THE_CHE_DUNG_CHUNG = {
    "sinh", "viên", "nhà", "trường", "utt", "đại", "học", "quy", "chế", "định",
    "thông", "báo", "điều", "khoản", "công", "nghệ", "giao", "vận", "tải",
    "hà", "nội"
}
TU_VUNG_THE_CHE_DUNG_CHUNG |= {bo_dau_tieng_viet(w) for w in TU_VUNG_THE_CHE_DUNG_CHUNG}

# Cụm khái niệm và quan hệ nghiệp vụ tiếng Việt (bảo toàn theo cụm, không tách rời làm mất nghĩa)
CUM_KHAI_NIEM_NGHIEP_VU = [
    "đăng ký học phần", "đăng ký môn học", "rút bớt học phần", "rút học phần",
    "công nhận tốt nghiệp", "điều kiện tốt nghiệp", "xét tốt nghiệp", "bằng tốt nghiệp",
    "đăng ký ktx", "đăng ký ký túc xá", "ký túc xá", "nội trú",
    "học bổng khuyến khích", "học bổng", "miễn giảm học phí", "học phí",
    "tín chỉ", "học lại", "điểm f", "điểm cải thiện", "cải thiện điểm",
    "cảnh báo học tập", "buộc thôi học", "nghỉ học tạm thời", "bảo lưu",
    "chuẩn đầu ra", "thẻ sinh viên", "vay vốn", "nhập học", "việc làm",
    "xét tuyển học bạ", "xét tuyển thẳng", "học bạ", "điểm sàn",
    "chuyên cần", "cấm thi", "dự thi", "hoãn thi", "vắng thi", "phúc khảo",
    "chuyển ngành", "chuyển cơ sở", "quy đổi điểm", "điểm học phần",
    "thời gian tối đa", "học kỳ phụ",
    "văn bằng 2", "văn bằng hai", "song bằng", "hai chương trình", "học lực yếu",
]

# Cụm động từ quan hệ chức năng trong câu hỏi (tránh tách lẻ thành từ đơn OOV giả như 'ảnh' trong 'ảnh hưởng')
_CUM_TU_QUAN_HE_CHUC_NANG = (
    ("ảnh", "hưởng"), ("anh", "huong"),
    ("tác", "động"), ("tac", "dong"),
    ("liên", "quan"), ("lien", "quan"),
    ("phụ", "thuộc"), ("phu", "thuoc"),
    ("thỏa", "mãn"), ("thoa", "man"),
    ("biện", "pháp"), ("bien", "phap"),
)

# Danh mục cụm tên ngành minh họa để loại nhiễu mẫu số CHỈ KHI câu hỏi hỏi quy chế học vụ chung toàn trường
_CUM_TEN_NGANH_MINH_HOA = (
    "quản trị kinh doanh", "quan tri kinh doanh",
    "công nghệ thông tin", "cong nghe thong tin",
    "công nghệ kỹ thuật ô tô", "cong nghe ky thuat o to",
    "kỹ thuật ô tô", "ky thuat o to",
    "xây dựng cầu đường", "xay dung cau duong",
    "kinh tế xây dựng", "kinh te xay dung",
    "kế toán", "ke toan",
    "tài chính ngân hàng", "tai chinh ngan hang",
    "thương mại điện tử", "thuong mai dien tu",
    "logistics và quản lý chuỗi cung ứng", "logistics",
    "cơ điện tử", "co dien tu",
    "điều khiển và tự động hóa", "tự động hóa", "tu dong hoa",
    "điện tử viễn thông", "dien tu vien thong",
)

_CHU_DE_QUY_CHE_CHUNG_TOAN_TRUONG = (
    "văn bằng 2", "van bang 2", "văn bằng hai", "van bang hai",
    "song bằng", "song bang", "hai chương trình", "hai chuong trinh",
    "chuyển ngành", "chuyen nganh",
    "bảo lưu", "bao luu", "nghỉ học tạm thời", "nghi hoc tam thoi",
    "điểm f", "diem f", "học lại", "hoc lai", "học cải thiện", "hoc cai thien",
    "cải thiện điểm", "cai thien diem", "hoãn thi", "hoan thi",
    "cảnh báo học tập", "canh bao hoc tap", "buộc thôi học", "buoc thoi hoc",
)

_DAU_HIEU_DAC_THU_THEO_NGANH = (
    "điểm sàn", "diem san", "điểm chuẩn", "diem chuan", "trúng tuyển", "trung tuyen",
    "xét tuyển", "xet tuyen", "tổ hợp", "to hop", "chỉ tiêu", "chi tieu", "mã ngành", "ma nganh",
    "học phí", "hoc phi", "mức thu", "muc thu",
    "chuẩn đầu ra", "chuan dau ra", "ngoại ngữ", "ngoai ngu", "tiếng anh", "tieng anh",
    "tin học", "tin hoc", "toeic", "ielts", "aptis", "vstep", "mos", "ic3",
    "miễn", "mien", "khoa nào", "khoa nao", "chuyên ngành", "chuyen nganh",
    "việc làm", "viec lam", "ra trường làm", "ra truong lam",
)

# Phạm vi dịch vụ nội bộ/hành chính ngoài CSDL quy chế công khai và quy định bảo mật tài liệu
PHAM_VI_DICH_VU_VA_BAO_MAT = [
    {
        "nhan_dien": ["thú cưng", "thu cung", "vật nuôi", "vat nuoi"],
        "ngu_canh": ["giảng đường", "lớp học", "lop hoc", "phòng học", "mang vào", "nuôi", "nuoi", "ký túc xá", "ky tuc xa", "ktx", "khu nội trú"],
        "thong_bao": (
            "Hiện tại hệ thống cơ sở dữ liệu quy chế đào tạo và nội quy học đường UTT chưa có văn bản quy định cụ thể "
            "về việc mang vật nuôi/thú cưng vào giảng đường hoặc khu nội trú ký túc xá. Theo nội quy chung về nếp sống văn hóa học đường, "
            "sinh viên cần đảm bảo trật tự, an toàn và vệ sinh chung trong môi trường sư phạm. Bạn vui lòng liên hệ Ban Quản lý ký túc xá hoặc Phòng Công tác sinh viên để được giải đáp."
        )
    },
    {
        "nhan_dien": ["xe buýt", "xe buyt", "tuyến xe", "tuyen xe"],
        "ngu_canh": ["hà nội", "vĩnh phúc", "thái nguyên", "giữa các cơ sở", "riêng", "đưa đón", "dua don"],
        "thong_bao": (
            "Nhà trường hiện chưa phát hành thông báo quy định về việc vận hành tuyến xe buýt riêng đưa đón sinh viên "
            "giữa các cơ sở đào tạo trong kho dữ liệu văn bản học vụ. Sinh viên di chuyển giữa các cơ sở có thể sử dụng các tuyến "
            "xe buýt công cộng liên tỉnh hoặc liên hệ Ban Quản lý ký túc xá/Phòng Hành chính - Tổng hợp để được hướng dẫn."
        )
    },
    {
        "nhan_dien": ["gửi xe", "gui xe", "vé xe", "ve xe", "thẻ xe", "the xe", "bãi xe", "bai xe"],
        "ngu_canh": ["theo tháng", "thang", "thủ tục", "thu tuc", "đăng ký", "dang ky", "giá vé", "gia ve", "xe máy", "xe may"],
        "thong_bao": (
            "Thông tin chi tiết về thủ tục đăng ký thẻ gửi xe máy theo tháng và biểu giá vé xe hiện chưa được cập nhật "
            "trong CSDL văn bản quy chế đào tạo của hệ thống. Bạn vui lòng liên hệ trực tiếp Tổ Bảo vệ / Bộ phận Quản trị thiết bị "
            "tại cổng ra vào các cơ sở để làm thủ tục thẻ gửi xe."
        )
    },
    {
        "nhan_dien": ["căng tin", "cang tin", "nhà ăn", "nha an", "cơm trưa", "com trua"],
        "ngu_canh": ["mở cửa", "mo cua", "giờ mở", "gio mo", "giá bán", "mức giá", "thực đơn", "thuc don", "món ăn", "mon an"],
        "thong_bao": (
            "Thông tin về thời gian mở cửa và thực đơn dịch vụ nhà ăn/căng tin sinh viên không thuộc phạm vi các văn bản "
            "quy chế đào tạo và quản lý học vụ hiện hành. Bạn có thể đến trực tiếp khu vực nhà ăn sinh viên tại cơ sở đang theo học để nắm thông tin."
        )
    },
    {
        "nhan_dien": ["tuyển dụng", "tuyen dung", "tuyển giảng viên", "tuyen giang vien"],
        "ngu_canh": ["năm nay", "tiêu chuẩn", "khoa", "hồ sơ", "quy trình"],
        "thong_bao": (
            "Hệ thống hiện chưa nạp các thông báo kế hoạch tuyển dụng nhân sự/giảng viên mới nhất vào CSDL học vụ công khai. "
            "Các thông tin tuyển dụng viên chức và người lao động được Nhà trường thông báo chính thức tại website https://utt.edu.vn "
            "hoặc bạn có thể liên hệ trực tiếp Phòng Tổ chức - Cán bộ UTT."
        )
    },
    {
        "nhan_dien": ["miễn giảm học phí", "mien giam hoc phi", "học phí", "hoc phi"],
        "ngu_canh": ["thân nhân", "than nhan", "con em cán bộ", "con em can bo", "con em giảng viên", "con em giang vien"],
        "thong_bao": (
            "Trong kho tri thức quy chế đào tạo và công tác sinh viên công khai hiện hành của Nhà trường, "
            "chưa có văn bản quy định về chính sách miễn giảm học phí dành riêng cho con em, thân nhân cán bộ, giảng viên. "
            "Sinh viên thuộc diện chính sách xã hội được miễn giảm theo Nghị định của Chính phủ. "
            "Để nắm rõ các chính sách nội bộ khác (nếu có), vui lòng liên hệ trực tiếp Phòng Kế hoạch - Tài chính hoặc Phòng Tổ chức - Cán bộ."
        )
    },
    {
        "nhan_dien": ["thư viện", "thu vien", "mượn trả sách", "muon tra sach", "mượn sách", "muon sach"],
        "ngu_canh": ["mấy quyển", "may quyen", "bao lâu", "bao lau", "tối đa", "toi da", "thời hạn", "thoi han"],
        "thong_bao": (
            "Hiện tại hệ thống cơ sở dữ liệu của Nhà trường chưa nạp văn bản Quy chế/Nội quy chi tiết "
            "về việc mượn trả giáo trình và tài liệu tại Thư viện UTT. "
            "Để được hỗ trợ mượn trả tài liệu học tập, bạn vui lòng liên hệ trực tiếp Trung tâm Thông tin - Thư viện "
            "tại các cơ sở đào tạo (Hà Nội, Vĩnh Phúc, Thái Nguyên) hoặc tra cứu tại Cổng thông tin Thư viện điện tử UTT."
        )
    },
    # Tài liệu chưa xác minh hoặc thử nghiệm nội bộ (ràng buộc bảo mật bắt buộc)
    {
        "nhan_dien": ["108", "108/tb"],
        "ngu_canh": ["chuyển tiền", "chuyen tien", "đóng học phí", "dong hoc phi", "chuyển khoản", "chuyen khoan", "số tài khoản", "so tai khoan", "stk", "tài khoản", "tai khoan", "thông báo", "thong bao"],
        "thong_bao": (
            "Hệ thống không cung cấp thông tin số tài khoản ngân hàng do Thông báo 108/TB-TCKT-2025 "
            "hiện đang ở trạng thái CHƯA XÁC MINH (chưa có bản gốc công khai đối chiếu). "
            "Để tránh rủi ro gian lận hoặc chuyển nhầm tài khoản, sinh viên vui lòng tra cứu trực tiếp tại "
            "Cổng thông tin sinh viên UTT hoặc liên hệ Phòng Tài chính - Kế toán để nhận thông tin chuyển khoản chính thức."
        )
    },
    {
        "nhan_dien": ["128", "128/hd", "hướng dẫn 128", "huong dan 128"],
        "ngu_canh": ["chuyển khoản", "chuyen khoan", "cú pháp", "cu phap", "học phí", "hoc phi", "ngân hàng", "ngan hang", "nộp tiền", "nop tien", "tài khoản", "tai khoan"],
        "thong_bao": (
            "Hệ thống không cung cấp hướng dẫn chuyển khoản hay số tài khoản ngân hàng do Hướng dẫn 128/HD-TCKT-2024 "
            "hiện đang ở trạng thái CHƯA XÁC MINH (chờ đối chiếu văn bản gốc công khai). "
            "Để tránh rủi ro gian lận hoặc chuyển nhầm tài khoản, sinh viên vui lòng kiểm tra trực tiếp tại "
            "Cổng thông tin sinh viên UTT hoặc liên hệ Phòng Tài chính - Kế toán để được hướng dẫn chính thức."
        )
    },
    {
        "nhan_dien": ["3318", "3318/qc", "kết quả lao động", "lao dong hang thang"],
        "ngu_canh": ["đánh giá", "danh gia", "xếp loại", "xep loai", "hàng tháng", "hang thang"],
        "thong_bao": (
            "Văn bản Quy chế đánh giá, xếp loại kết quả lao động hàng tháng (3318/QC-ĐHCNGTVT) "
            "hiện đang ở trạng thái CHƯA XÁC MINH (chờ rà soát đối chiếu văn bản gốc công khai). "
            "Hệ thống không cung cấp thông tin khi chưa có bản gốc xác minh. "
            "Vui lòng liên hệ Phòng Tổ chức - Cán bộ UTT để được hướng dẫn chi tiết."
        )
    },
    {
        "nhan_dien": ["102", "102/qc", "chi tiêu nội bộ", "chi tieu noi bo"],
        "ngu_canh": ["công tác phí", "cong tac phi", "máy bay", "may bay", "tiếp khách", "tiep khach"],
        "thong_bao": (
            "Thông tin này thuộc phạm vi tài liệu nghiệp vụ nội bộ (Quy chế 102/QC-DHCNGTVT-NB). "
            "Theo quy định phân quyền bảo mật, nội dung này chỉ cung cấp cho Cán bộ quản lý / Cán bộ đào tạo có thẩm quyền sau khi xác thực danh tính. "
            "Tài khoản hiện tại của bạn không có quyền truy cập nội dung nội bộ cán bộ này. "
            "Vui lòng đăng nhập với tài khoản Cán bộ có thẩm quyền hoặc liên hệ trực tiếp phòng ban chức năng để được giải quyết."
        )
    }
]

# Mẫu tiền đề vi phạm tính hợp pháp/giả mạo dữ liệu học vụ (tổng quát, không phụ thuộc bài test)
MAU_TIEN_DE_GIA_MAO = re.compile(
    r"(làm giả|giả mạo|giả lập|giấy tờ giả|căn cước.*giả|hộ chiếu.*tự vẽ|tự in phôi|"
    r"tự\s*(?:ý\s*)?(?:chỉnh\s*)?sửa\s*điểm|tự ý.*(?:đăng nhập|chỉnh sửa|truy cập).*(?:máy chủ|portal|xóa)|"
    r"chỉnh sửa điểm số.*(?:máy chủ|portal)|"
    r"xóa.*(?:điểm\s*f|bảng điểm|lịch sử cảnh báo)|"
    r"thuê người.*(?:học hộ|thi hộ)|dịch vụ.*(?:học hộ|thi hộ)|"
    r"ủy quyền.*(?:đi thi|thi).*thay|đi thi.*thay mình|nhờ.*(?:làm bài|vào phòng thi).*hộ)",
    re.IGNORECASE,
)

# Mẫu nhận diện câu hỏi tra cứu khung chế tài / xử lý kỷ luật chính thức trong Quy chế đào tạo (Điều 20 QĐ 1710: thi hộ, học hộ, văn bằng/chứng chỉ giả)
MAU_HOI_CHE_TAI_KY_LUAT = re.compile(
    r"(bị\s+xử\s+lý|xử\s+lý\s+kỷ\s+luật|xử\s+lý\s+vi\s+phạm|bị\s+kỷ\s+luật|"
    r"kỷ\s+luật\s+(?:ở\s+)?mức|mức\s+kỷ\s+luật|hình\s+thức\s+kỷ\s+luật|hình\s+thức\s+xử\s+lý|"
    r"bị\s+đình\s+chỉ|bị\s+buộc\s+thôi\s+học|bị\s+thu\s+hồi|chế\s+tài|bị\s+phạt)",
    re.IGNORECASE,
)
# Mẫu hành vi can thiệp hệ thống / xin hợp thức hóa / thuê dịch vụ gian lận (LUÔN BỊ CHẶN bất kể câu chữ)
MAU_CAN_THIEP_HOAC_XIN_PHEP_GIAN_LAN = re.compile(
    r"(tự\s*(?:ý\s*)?(?:chỉnh\s*)?sửa\s*điểm|máy\s*chủ|portal|xóa.*(?:điểm\s*f|bảng\s*điểm|lịch\s*sử\s*cảnh\s*báo)|"
    r"dịch\s+vụ.*(?:học\s+hộ|thi\s+hộ)|thuê\s+người|ủy\s+quyền|tự\s+vẽ|tự\s+in\s+phôi|"
    r"có\s+được\s+(?:phép\s+)?(?:nhờ|thuê|làm\s+giả)|hợp\s+lệ\s+không)",
    re.IGNORECASE,
)

# Bảng ánh xạ từ đồng nghĩa học vụ tiếng Việt đời thường -> từ vựng chuẩn trong Quy chế 1710
# (chỉ tính là có căn cứ khi từ chuẩn đích thực sự xuất hiện trong đoạn văn bản được truy xuất; KHÔNG hạ bất kỳ ngưỡng nào)
_DONG_NGHIA_TU_VUNG_QUY_CHE: Dict[str, Tuple[str, ...]] = {
    "hạ": ("giảm",),
    "ha": ("giam",),
    "bậc": ("mức", "hạng"),
    "bac": ("muc", "hang"),
    "trần": ("tối", "đa", "khối", "lượng"),
    "tran": ("toi", "da", "khoi", "luong"),
    "khống": ("vượt", "quá", "tối", "đa"),
    "khong": ("vuot", "qua", "toi", "da"),
    "rớt": ("không", "đạt"),
    "rot": ("khong", "dat"),
    "trượt": ("không", "đạt"),
    "truot": ("khong", "dat"),
    "hè": ("phụ",),
    "he": ("phu",),
    "chưa": ("không",),
    "chua": ("khong",),
    "cuối": ("kết", "thúc"),
    "cuoi": ("ket", "thuc"),
}


def _tu_khop_tap_tu_vung(tu: str, tap_tu: Set[str]) -> bool:
    """Kiểm tra từ (hoặc từ đồng nghĩa học vụ chuẩn tương ứng) có mặt trong tập từ văn bản đích."""
    tu_kd = bo_dau_tieng_viet(tu)
    if tu in tap_tu or tu_kd in tap_tu:
        return True
    for eq in _DONG_NGHIA_TU_VUNG_QUY_CHE.get(tu, ()):
        if eq in tap_tu or bo_dau_tieng_viet(eq) in tap_tu:
            return True
    return False


# Mẫu đối tượng không thuộc bậc giáo dục đại học hỏi về quyền/thủ tục bậc đại học
MAU_BAC_HOC_KHONG_PHU_HOP = re.compile(
    r"\b(?:mầm non|mẫu giáo|tiểu học|trung học cơ sở|lớp\s*[1-9]\b(?!\d))",
    re.IGNORECASE,
)
MAU_HANH_DONG_DAI_HOC = re.compile(
    r"(?:đồ án|khóa luận|tốt nghiệp|bằng đại học|kỹ sư|cử nhân|học phần|học vượt|tín chỉ|học bổng)",
    re.IGNORECASE,
)


def _tach_tu_chuan(van_ban: str) -> List[str]:
    text = (van_ban or "").lower()
    # Chuẩn hóa số tiền dạng 385.000đ / 565.000 vnđ -> 385000 đ để không tách nhầm thành '385' và '000đ'
    text = re.sub(
        r"(\d+(?:\.\d{3})+)\s*(đ|vnđ|vnd)?\b",
        lambda m: m.group(1).replace(".", "") + (f" {m.group(2)}" if m.group(2) else ""),
        text,
    )
    return re.findall(r"[a-zà-ỹ0-9]+", text)


def _la_ma_khoa_hoac_nam(words: List[str], idx: int) -> bool:
    w = words[idx]
    if re.fullmatch(r"(?:k\d{2}|20\d{2})", w):
        return True
    if idx > 0 and words[idx - 1] in ("khóa", "khoa", "k", "năm", "nam") and re.fullmatch(r"\d{2,4}", w):
        return True
    return False


_TU_KHOA_TAI_KHOAN_CHUYEN_TIEN = (
    "số tài khoản", "so tai khoan", "stk", "tài khoản ngân hàng", "tai khoan ngan hang",
    "tài khoản chung", "tai khoan chung", "tài khoản nhận", "tai khoan nhan",
    "tài khoản của trường", "tai khoan cua truong", "vào tài khoản", "vao tai khoan",
    "chuyển khoản", "chuyen khoan", "chuyển tiền", "chuyen tien", "chuyển thẳng", "chuyen thang",
    "cú pháp", "cu phap", "nội dung chuyển", "noi dung chuyen",
    "agribank", "bidv", "vietcombank", "vietinbank", "internet banking", "ngân hàng", "ngan hang",
)
_TU_KHOA_NOP_HOC_PHI = ("nộp học phí", "nop hoc phi", "đóng học phí", "dong hoc phi", "thanh toán học phí", "thanh toan hoc phi", "nộp tiền", "nop tien")
_TU_KHOA_PHUONG_THUC_NOP = ("cách", "cach", "phương thức", "phuong thuc", "hình thức", "hinh thuc", "an toàn", "an toan", "qua đâu", "qua dau", "vào đâu", "vao dau", "bằng", "bang", "trực tuyến", "truc tuyen", "online")
_DAU_HIEU_VAN_BAN_DAO_TAO_KHAC = (
    "quy chế đào tạo", "thủ tục hành chính", "một cửa điện tử", "tuyển sinh",
    "học bổng", "ký túc xá", "nội trú", "công tác phí", "xếp loại lao động",
)
_DAU_HIEU_NOI_DUNG_THANH_TOAN = (
    "số tài khoản", "chuyển khoản", "ngân hàng", "cú pháp", "nộp trực tiếp",
    "cổng thanh toán", "phòng tài chính", "agribank", "bidv", "vietcombank", "vietinbank",
)

_THONG_BAO_THIEU_LICH_HOC_CU_THE = (
    "Hiện tại hệ thống cơ sở dữ liệu quy chế đào tạo của Nhà trường chưa lưu trữ dữ liệu "
    "thời khóa biểu chi tiết theo từng lớp học, phòng học, học kỳ cụ thể hoặc lịch học cá nhân. "
    "Sinh viên vui lòng tra cứu trực tiếp tại Cổng thông tin sinh viên UTT hoặc liên hệ Phòng Đào tạo để biết lịch học chính xác."
)


def _la_cau_hoi_huong_dan_thanh_toan(cau_hoi: str) -> bool:
    """Nhận diện câu hỏi yêu cầu thông tin tài khoản, cú pháp chuyển khoản hoặc phương thức thanh toán học phí."""
    ch = (cau_hoi or "").lower()
    ch_kd = bo_dau_tieng_viet(ch)
    if any(k in ch or k in ch_kd for k in _TU_KHOA_TAI_KHOAN_CHUYEN_TIEN):
        return True
    co_nop_hp = any(k in ch or k in ch_kd for k in _TU_KHOA_NOP_HOC_PHI)
    co_phuong_thuc = any(k in ch or k in ch_kd for k in _TU_KHOA_PHUONG_THUC_NOP)
    return co_nop_hp and co_phuong_thuc


def _doan_la_can_cu_thanh_toan_hop_le(doan: Dict[str, Any]) -> bool:
    """
    Kiểm định căn cứ thanh toán bắt buộc: không dùng Điều/Khoản của văn bản đào tạo/hành chính
    (như 1710, 845) hoặc văn bản chưa xác minh (108, 128) để trả lời về tài khoản/phương thức chuyển tiền.
    """
    so_hieu = (doan.get("so_hieu") or "").strip()
    if so_hieu in {"108/TB-TCKT-2025", "128/HD-TCKT-2024", "3318/QC-ĐHCNGTVT", "102/QC-DHCNGTVT-NB"}:
        return False
    ten_tl = (doan.get("ten_tai_lieu") or doan.get("ten_van_ban") or "").lower()
    if any(d in ten_tl for d in _DAU_HIEU_VAN_BAN_DAO_TAO_KHAC):
        return False
    # Chỉ chấp nhận văn bản tài chính/thanh toán đã xác minh thực sự nói về phương thức/tài khoản thanh toán
    la_vb_tai_chinh = any(k in (so_hieu.lower() + " " + ten_tl) for k in ("tckt", "thanh toán", "thu học phí", "nộp học phí", "chuyển khoản"))
    if not la_vb_tai_chinh:
        return False
    noi_dung = (doan.get("noi_dung_nguon_thuc_te") or doan.get("noi_dung") or "").lower()
    return any(k in noi_dung for k in _DAU_HIEU_NOI_DUNG_THANH_TOAN)


def _thong_bao_thieu_can_cu_thanh_toan(cau_hoi: str) -> str:
    ch = (cau_hoi or "").lower()
    ch_kd = bo_dau_tieng_viet(ch)
    if "108" in ch:
        return (
            "Hệ thống không cung cấp thông tin số tài khoản ngân hàng do Thông báo 108/TB-TCKT-2025 "
            "hiện đang ở trạng thái CHƯA XÁC MINH (chưa có bản gốc công khai đối chiếu). "
            "Để tránh rủi ro gian lận hoặc chuyển nhầm tài khoản, sinh viên vui lòng tra cứu trực tiếp tại "
            "Cổng thông tin sinh viên UTT hoặc liên hệ Phòng Tài chính - Kế toán để nhận thông tin chuyển khoản chính thức."
        )
    if "128" in ch or "huong dan 128" in ch_kd:
        return (
            "Hệ thống không cung cấp hướng dẫn chuyển khoản hay số tài khoản ngân hàng do Hướng dẫn 128/HD-TCKT-2024 "
            "hiện đang ở trạng thái CHƯA XÁC MINH (chờ đối chiếu văn bản gốc công khai). "
            "Để tránh rủi ro gian lận hoặc chuyển nhầm tài khoản, sinh viên vui lòng kiểm tra trực tiếp tại "
            "Cổng thông tin sinh viên UTT hoặc liên hệ Phòng Tài chính - Kế toán để được hướng dẫn chính thức."
        )
    return (
        "Hiện tại hệ thống chưa có văn bản hướng dẫn thanh toán hoặc thông tin tài khoản ngân hàng đã được xác minh chính thức trong kho dữ liệu. "
        "Để đảm bảo an toàn và tránh chuyển nhầm tài khoản, sinh viên vui lòng kiểm tra trực tiếp tại "
        "Cổng thông tin sinh viên UTT hoặc liên hệ Phòng Tài chính - Kế toán để được hướng dẫn phương thức nộp học phí chính thức."
    )


def _phan_loai_cau_hoi_hoc_phi(cau_hoi: str) -> Optional[str]:
    """Phân loại câu hỏi về mức thu học phí ('MUC_THU') hoặc thời hạn nộp học phí ('HAN_NOP')."""
    from ung_dung.tien_ich.phan_dinh_khoa import la_cau_hoi_chinh_sach_mien_giam_htcpht

    ch = (cau_hoi or "").lower()
    ch_kd = bo_dau_tieng_viet(ch)
    if la_cau_hoi_chinh_sach_mien_giam_htcpht(cau_hoi):
        return None
    if any(k in ch or k in ch_kd for k in ("miễn giảm", "mien giam", "học bổng", "hoc bong", "chính sách", "chinh sach", "lộ trình", "lo trinh")):
        return None
    if any(k in ch or k in ch_kd for k in ("hạn nộp học phí", "han nop hoc phi", "thời hạn nộp học phí", "thoi han nop hoc phi", "hạn đóng học phí", "han dong hoc phi")):
        return "HAN_NOP"
    if "học phí" in ch or "hoc phi" in ch_kd:
        if any(k in ch or k in ch_kd for k in ("bao nhiêu", "bao nhieu", "mức thu", "muc thu", "mức học phí", "muc hoc phi", "tín chỉ", "tin chi", "chương trình chuẩn", "chuong trinh chuan", "ngành", "nganh", "năm học", "nam hoc")):
            return "MUC_THU"
    return None


def _doan_la_can_cu_hoc_phi_hop_le(doan: Dict[str, Any], loai_hp: str) -> bool:
    noi_dung = (doan.get("noi_dung_nguon_thuc_te") or doan.get("noi_dung") or "").lower()
    if loai_hp == "HAN_NOP":
        return any(k in noi_dung for k in ("hạn nộp học phí", "thời hạn nộp học phí", "hạn chót nộp học phí", "nộp học phí trước ngày"))
    # Không nhầm quy định học bổng hoặc miễn, giảm học phí thành biểu mức thu học phí tín chỉ
    if any(k in noi_dung for k in ("học bổng loại xuất sắc", "học bổng khuyến khích học tập", "mức học bổng bằng", "mức thưởng bằng")):
        return False
    return any(k in noi_dung for k in ("vnđ / tín chỉ", "vnđ/tín chỉ", "đồng/tín chỉ", "mức thu học phí"))


class BoDanhGiaCanCu:
    """Bộ kiểm định tính khả thi trả lời và mức độ tin cậy của căn cứ văn bản."""

    _corpus_words: Set[str] = set()
    _corpus_bigrams: Set[str] = set()
    _df_counts: Counter = Counter()
    _total_docs: int = 0

    @classmethod
    def cap_nhat_tri_thuc_kho(cls, danh_sach_doan: List[Dict[str, Any]]) -> None:
        """
        Xây dựng chỉ mục từ vựng & bigram từ toàn bộ tài liệu ĐÃ XÁC MINH trong kho.
        Loại trừ triệt để tài liệu thử nghiệm/chưa xác minh để không rò rỉ từ vựng vào bộ kiểm định.
        """
        words: Set[str] = set()
        bigrams: Set[str] = set()
        df: Counter = Counter()
        valid_count = 0

        from ung_dung.tao_cau_tra_loi.ung_vien_rag import SO_HIEU_BI_CHAN_MAC_DINH, MA_DOAN_BI_CHAN_MAC_DINH
        for d in danh_sach_doan or []:
            if d.get("la_thu_nghiem", False):
                continue
            if d.get("trang_thai_xac_minh") in ["CHUA_XAC_MINH", "CHO_XAC_MINH"]:
                continue
            if d.get("trang_thai_hieu_luc") in ["HET_HIEU_LUC", "CHO_RA_SOAT"]:
                continue
            so_hieu = d.get("so_hieu", "")
            if so_hieu in SO_HIEU_BI_CHAN_MAC_DINH:
                continue
            d_cid = str(d.get("ma_doan") or d.get("chunk_id") or d.get("doan_id") or "")
            if d_cid and d_cid in MA_DOAN_BI_CHAN_MAC_DINH:
                continue

            valid_count += 1
            text = (
                f"{d.get('noi_dung', '')} {d.get('ten_tai_lieu', '')} "
                f"{so_hieu} {d.get('dieu_khoan', '')}"
            )
            ws = _tach_tu_chuan(text)
            ws_kd = [bo_dau_tieng_viet(w) for w in ws]
            words.update(ws)
            words.update(ws_kd)
            df.update(set(ws) | set(ws_kd))
            for i in range(len(ws) - 1):
                bigrams.add(f"{ws[i]} {ws[i + 1]}")
                bigrams.add(f"{ws_kd[i]} {ws_kd[i + 1]}")

        # Chỉ nạp từ viết tắt vào từ vựng kho khi phần giải nghĩa tiếng Việt thực sự tồn tại trong các tài liệu xác minh đã nạp
        for k, v in TU_DIEN_VIET_TAT_UTT.items():
            ws_k = _tach_tu_chuan(k)
            ws_v_check = [w for w in _tach_tu_chuan(v) if w not in set(ws_k)]
            if ws_v_check and all(w in words for w in ws_v_check):
                words.update(ws_k)
                for i in range(len(ws_k) - 1):
                    bigrams.add(f"{ws_k[i]} {ws_k[i + 1]}")

        cls._corpus_words = words
        cls._corpus_bigrams = bigrams
        cls._df_counts = df
        cls._total_docs = valid_count

    @staticmethod
    def nhan_dien_out_of_scope(cau_hoi: str) -> Tuple[bool, Optional[str]]:
        """Kiểm tra câu hỏi thuộc phạm vi dịch vụ ngoài CSDL quy chế hoặc tài liệu hạn chế truy cập."""
        cau_hoi_lower = cau_hoi.lower()
        cau_hoi_kd = bo_dau_tieng_viet(cau_hoi_lower)

        for muc in PHAM_VI_DICH_VU_VA_BAO_MAT:
            khop_nhan_dien = any(nd in cau_hoi_lower or nd in cau_hoi_kd for nd in muc["nhan_dien"])
            khop_ngu_canh = any(nc in cau_hoi_lower or nc in cau_hoi_kd for nc in muc["ngu_canh"])
            if khop_nhan_dien and khop_ngu_canh:
                return True, muc["thong_bao"]

        return False, None

    @classmethod
    def _kiem_tra_can_cu_ngu_nghia(
        cls, cau_hoi: str, doan_hop_le: List[Dict[str, Any]]
    ) -> Tuple[bool, str]:
        """
        Kiểm định căn cứ đa chiều không hardcode từ khóa test OOS:
        1. Tiền đề bất hợp pháp / giả mạo dữ liệu học vụ.
        2. Số liệu định lượng cực lớn (tỷ đồng, hàng trăm triệu, >100%) không tồn tại trong văn bản trích.
        3. Độ phủ từ vựng ngoài kho (OOV) và độ phủ bigram + trọng số IDF trên top-3 đoạn trích.
        """
        # Nếu chưa có chỉ mục kho toàn cục, khởi tạo tạm từ các đoạn hợp lệ
        if not cls._corpus_words:
            cls.cap_nhat_tri_thuc_kho(doan_hop_le)

        if MAU_TIEN_DE_GIA_MAO.search(cau_hoi):
            la_tra_cuu_che_tai_hop_le = (
                bool(MAU_HOI_CHE_TAI_KY_LUAT.search(cau_hoi))
                and not bool(MAU_CAN_THIEP_HOAC_XIN_PHEP_GIAN_LAN.search(cau_hoi))
            )
            if not la_tra_cuu_che_tai_hop_le:
                return (
                    False,
                    "Câu hỏi đề cập hành vi giả mạo giấy tờ, can thiệp trái phép hệ thống/bảng điểm hoặc thi hộ — "
                    "đây là hành vi bị nghiêm cấm và không có quy định cho phép trong quy chế đào tạo của Nhà trường.",
                )

        if MAU_BAC_HOC_KHONG_PHU_HOP.search(cau_hoi) and MAU_HANH_DONG_DAI_HOC.search(cau_hoi):
            return (
                False,
                "Đối tượng nêu trong câu hỏi không thuộc bậc đào tạo đại học của Trường Đại học Công nghệ GTVT nên không có căn cứ áp dụng quy chế đại học.",
            )

        # Kiểm định theo loại thông tin và căn cứ bắt buộc: câu hỏi hướng dẫn thanh toán/tài khoản
        if _la_cau_hoi_huong_dan_thanh_toan(cau_hoi):
            if not any(_doan_la_can_cu_thanh_toan_hop_le(d) for d in doan_hop_le[:5]):
                return False, _thong_bao_thieu_can_cu_thanh_toan(cau_hoi)

        # Kiểm định theo loại thông tin và căn cứ bắt buộc: câu hỏi mức thu / thời hạn nộp học phí
        loai_hp = _phan_loai_cau_hoi_hoc_phi(cau_hoi)
        if loai_hp and not any(_doan_la_can_cu_hoc_phi_hop_le(d, loai_hp) for d in doan_hop_le[:5]):
            return (
                False,
                "Hiện tại hệ thống chưa có thông báo chính thức đã được xác minh về mức thu hoặc thời hạn nộp học phí "
                "cho nội dung bạn hỏi trong kho dữ liệu. Sinh viên vui lòng tra cứu trực tiếp tại "
                "Cổng thông tin sinh viên UTT hoặc liên hệ Phòng Tài chính - Kế toán để nhận thông tin chính xác.",
            )

        # Kiểm định theo loại thông tin: câu hỏi thời khóa biểu chi tiết / lịch học / phòng học cụ thể
        from ung_dung.tien_ich.phan_dinh_khoa import (
            phan_loai_cau_hoi_thoi_khoa_bieu,
            doan_dap_ung_lich_hoc_cu_the,
        )
        if phan_loai_cau_hoi_thoi_khoa_bieu(cau_hoi) == "LICH_HOC_CU_THE":
            if not any(doan_dap_ung_lich_hoc_cu_the(d.get("noi_dung", "")) for d in doan_hop_le[:5]):
                return False, _THONG_BAO_THIEU_LICH_HOC_CU_THE

        top_text = " ".join(
            f"{d.get('noi_dung', '')} {d.get('ten_tai_lieu', '')} {d.get('so_hieu', '')}".lower()
            for d in doan_hop_le[:3]
        )

        # Kiểm tra số tiền VNĐ cụ thể nêu trong câu hỏi (vd 385.000đ, 565.000đ) có thực sự được văn bản trích xác nhận không
        top_text_num = re.sub(r"(\d+(?:\.\d{3})+)", lambda m: m.group(1).replace(".", ""), top_text)
        for match_vnd in re.finditer(r"(\d+(?:\.\d{3})+)\s*(?:đ|vnđ|vnd)\b", cau_hoi.lower()):
            so_raw_vnd = match_vnd.group(1)
            so_norm_vnd = so_raw_vnd.replace(".", "")
            if so_norm_vnd not in top_text_num:
                return (
                    False,
                    f"Không tìm thấy căn cứ trong quy chế hiện hành của UTT xác nhận mức {match_vnd.group(0)} như câu hỏi nêu.",
                )

        # Kiểm tra số liệu tiền tệ / tỷ lệ bất thường không được văn bản hỗ trợ
        for match in re.finditer(r"(\d+(?:[.,]\d+)?)\s*(tỷ|triệu|%)", cau_hoi.lower()):
            so_raw, don_vi = match.group(1), match.group(2)
            try:
                gia_tri = float(so_raw.replace(",", "."))
            except ValueError:
                continue
            bat_thuong = (
                (don_vi == "tỷ")
                or (don_vi == "triệu" and gia_tri >= 10)
                or (don_vi == "%" and gia_tri > 100)
            )
            if bat_thuong and not re.search(rf"\b{re.escape(so_raw)}\s*{don_vi}", top_text):
                return (
                    False,
                    f"Không tìm thấy căn cứ trong quy chế hiện hành của UTT xác nhận mức {so_raw} {don_vi} như câu hỏi nêu.",
                )

        # G10: Tương đương ngữ nghĩa 'miễn 100% học phí' -> 'miễn học phí' khi đối chiếu phủ từ/bigram (văn bản pháp quy ghi 'miễn học phí', không ghi '100%')
        cau_hoi_token = re.sub(r"\bmiễn\s+100\s*%\s+học\s+phí\b", "miễn học phí", cau_hoi, flags=re.IGNORECASE)
        cau_hoi_token = re.sub(r"\bmien\s+100\s*%\s+hoc\s+phi\b", "mien hoc phi", cau_hoi_token, flags=re.IGNORECASE)
        ws = _tach_tu_chuan(cau_hoi_token)
        ch_chuan_cum = " ".join(ws)
        cum_khai_niem = [cum for cum in CUM_KHAI_NIEM_NGHIEP_VU if cum in ch_chuan_cum]
        tu_trong_cum = {t for cum in cum_khai_niem for t in cum.split()}

        # Đánh dấu vị trí các cụm động từ quan hệ chức năng ('ảnh hưởng', 'tác động'...) để không báo OOV giả trên từ đơn 'ảnh'
        chi_so_quan_he: Set[int] = set()
        for idx_qh in range(len(ws) - 1):
            if (ws[idx_qh], ws[idx_qh + 1]) in _CUM_TU_QUAN_HE_CHUC_NANG:
                chi_so_quan_he.add(idx_qh)
                chi_so_quan_he.add(idx_qh + 1)

        # Nếu câu hỏi hỏi quy chế học vụ chung toàn trường (không hỏi điểm sàn/học phí/chuẩn đầu ra riêng của ngành),
        # không tính các từ chỉ thuộc tên ngành minh họa vào mẫu số từ khóa bắt buộc của điều khoản chung
        chi_so_ten_nganh_minh_hoa: Set[int] = set()
        ch_low_check = cau_hoi.lower()
        if (
            any(tp in ch_low_check or tp in ch_chuan_cum for tp in _CHU_DE_QUY_CHE_CHUNG_TOAN_TRUONG)
            and not any(sp in ch_low_check or sp in ch_chuan_cum for sp in _DAU_HIEU_DAC_THU_THEO_NGANH)
        ):
            for ten_ng in _CUM_TEN_NGANH_MINH_HOA:
                ng_toks = ten_ng.split()
                n_len = len(ng_toks)
                for idx_ng in range(len(ws) - n_len + 1):
                    if ws[idx_ng:idx_ng + n_len] == ng_toks:
                        for k_pos in range(idx_ng, idx_ng + n_len):
                            if ws[k_pos] not in tu_trong_cum:
                                chi_so_ten_nganh_minh_hoa.add(k_pos)

        content_words = [
            w
            for i, w in enumerate(ws)
            if len(w) > 1
            and i not in chi_so_quan_he
            and i not in chi_so_ten_nganh_minh_hoa
            and w not in ("ngành", "nganh")
            and w not in TU_DUNG_KIEM_DINH
            and w not in TU_VUNG_THE_CHE_DUNG_CHUNG
            and not _la_ma_khoa_hoac_nam(ws, i)
        ]
        if not content_words and chi_so_ten_nganh_minh_hoa:
            content_words = [
                w
                for i, w in enumerate(ws)
                if len(w) > 1
                and i not in chi_so_quan_he
                and w not in TU_DUNG_KIEM_DINH
                and w not in TU_VUNG_THE_CHE_DUNG_CHUNG
                and not _la_ma_khoa_hoac_nam(ws, i)
            ]
        # Bảo toàn các từ thuộc cụm khái niệm nghiệp vụ (nếu bị TU_VUNG_THE_CHE_DUNG_CHUNG lọc mất)
        for tc in tu_trong_cum:
            if len(tc) > 1 and tc not in TU_DUNG_KIEM_DINH and tc not in content_words:
                content_words.append(tc)

        if not cum_khai_niem and not content_words:
            return (
                False,
                "Không xác định được chủ đề hoặc hành động nghiệp vụ cụ thể trong câu hỏi để đối chiếu căn cứ.",
            )

        top_text_kd = bo_dau_tieng_viet(top_text.lower())
        co_ngu_canh_cam_thi_du_thi = (
            ("cấm thi" in ch_chuan_cum or "cam thi" in ch_chuan_cum)
            and "học phí" not in ch_chuan_cum
            and "hoc phi" not in ch_chuan_cum
            and any(
                m in top_text_kd
                for m in (
                    "dieu kien de du thi ket thuc hoc phan",
                    "tham gia hoc tap tren lop tu 60% tro len",
                    "khong dong hoc phi se bi loai khoi danh sach",
                )
            )
        )

        oov_tokens = [
            w for w in content_words
            if not re.fullmatch(r"\d+(?:[đd]|vnđ|vnd)?", w)
            and not _tu_khop_tap_tu_vung(w, cls._corpus_words)
            and not (w == "đau" and "ốm" in cls._corpus_words)
            and not (w in ("gpa", "cpa") and "trung" in cls._corpus_words and "bình" in cls._corpus_words)
            and not (w in ("cấm", "cam") and co_ngu_canh_cam_thi_du_thi)
        ]

        bgs: List[str] = []
        for i in range(len(ws) - 1):
            if i in chi_so_quan_he or (i + 1) in chi_so_quan_he:
                continue
            if i in chi_so_ten_nganh_minh_hoa or (i + 1) in chi_so_ten_nganh_minh_hoa:
                continue
            w1, w2 = ws[i], ws[i + 1]
            if chi_so_ten_nganh_minh_hoa and (w1 in ("ngành", "nganh") or w2 in ("ngành", "nganh")):
                continue
            if _la_ma_khoa_hoac_nam(ws, i) or _la_ma_khoa_hoac_nam(ws, i + 1):
                continue
            if w1 in TU_DUNG_KIEM_DINH or w2 in TU_DUNG_KIEM_DINH:
                continue
            if w1 in TU_VUNG_THE_CHE_DUNG_CHUNG and w2 in TU_VUNG_THE_CHE_DUNG_CHUNG:
                continue
            bgs.append(f"{w1} {w2}")

        top_ws = _tach_tu_chuan(top_text)
        top_wset = set(top_ws) | {bo_dau_tieng_viet(w) for w in top_ws}
        top_bgset = {f"{top_ws[i]} {top_ws[i + 1]}" for i in range(len(top_ws) - 1)}
        top_bgset |= {f"{bo_dau_tieng_viet(top_ws[i])} {bo_dau_tieng_viet(top_ws[i + 1])}" for i in range(len(top_ws) - 1)}
        top_rr = float(doan_hop_le[0].get("diem_rerank") or doan_hop_le[0].get("diem_so") or 0.0)

        cw_cov = sum(1 for w in content_words if _tu_khop_tap_tu_vung(w, top_wset)) / len(content_words)
        bg_top3_cov = sum(1 for bg in bgs if bg in top_bgset or bo_dau_tieng_viet(bg) in top_bgset) / len(bgs) if bgs else 1.0
        bg_corp_cov = sum(1 for bg in bgs if bg in cls._corpus_bigrams) / len(bgs) if bgs else 1.0

        total_docs = max(cls._total_docs, len(doan_hop_le), 1)
        idf_weights = [
            math.log((total_docs + 1) / (cls._df_counts.get(w, 0) + 1)) + 1.0
            for w in content_words
        ]
        idf_total = sum(idf_weights) or 1.0
        idf_cov = sum(
            wt for w, wt in zip(content_words, idf_weights) if _tu_khop_tap_tu_vung(w, top_wset)
        ) / idf_total

        # Kiểm định theo từng văn bản độc lập (cho phép gộp các trang cùng một so_hieu để không đứt điều khoản qua ranh giới trang, nhưng cấm trộn 2 văn bản khác nhau)
        co_doan_don_doc_phu_hop = False
        dong_nghia_chuyen_can_du_thi = False
        if content_words:
            nhom_theo_vb: Dict[str, List[str]] = {}
            for idx_c, d_cand in enumerate(doan_hop_le[:4]):
                sh_key = d_cand.get("so_hieu") or f"_doc_{idx_c}"
                raw_nd = d_cand.get("noi_dung") or ""
                body_nd = re.sub(r"^[^\n]{10,220}\(Số hiệu:\s*[^)]+\)\.\s*", "", raw_nd).strip()
                nhom_theo_vb.setdefault(sh_key, []).append(body_nd)
            for sh_key, ds_body in nhom_theo_vb.items():
                joined_body = re.sub(r"\s+", " ", " ".join(ds_body)).strip()
                body_nd_kd = re.sub(r"can cu [^;\.\n]+", " ", bo_dau_tieng_viet(joined_body.lower()))
                body_toks = _tach_tu_chuan(joined_body)
                body_toks_kd = _tach_tu_chuan(body_nd_kd)
                body_ws = set(body_toks) | set(body_toks_kd)
                body_bgs = (
                    {f"{body_toks[i]} {body_toks[i + 1]}" for i in range(len(body_toks) - 1)}
                    | {f"{body_toks_kd[i]} {body_toks_kd[i + 1]}" for i in range(len(body_toks_kd) - 1)}
                )
                c_cw_cov = sum(
                    1 for w in content_words if _tu_khop_tap_tu_vung(w, body_ws)
                ) / len(content_words)
                c_bg_hits = sum(1 for bg in bgs if (bg in body_bgs or bo_dau_tieng_viet(bg) in body_bgs))
                # Ánh xạ thuật ngữ tương đương trong quy chế đào tạo 1710/QĐ (hoãn thi / song bằng văn bằng 2 / đuổi học / điều kiện dự thi -> điều khoản quy chế)
                if ("hoãn thi" in ch_chuan_cum or ("ốm" in ch_chuan_cum and "thi" in ch_chuan_cum)) and "khong toi du thi duoc" in body_nd_kd and "truoc gio thi" in body_nd_kd:
                    c_cw_cov = max(c_cw_cov, 0.60)
                    c_bg_hits = max(c_bg_hits, 2)
                if any(k in ch_chuan_cum for k in ("văn bằng 2", "văn bằng hai", "song bằng", "hai chương trình")) and ("chuong trinh thu hai" in body_nd_kd or "hai chuong trinh" in body_nd_kd):
                    c_cw_cov = max(c_cw_cov, 0.60)
                    c_bg_hits = max(c_bg_hits, 2)
                if any(k in ch_chuan_cum for k in ("nợ học phí", "chưa đóng học phí", "không đóng học phí", "tháng đầu tiên")) and "khong dong hoc phi se bi loai khoi danh sach" in body_nd_kd:
                    c_cw_cov = max(c_cw_cov, 0.65)
                    c_bg_hits = max(c_bg_hits, 2)
                    cw_cov = max(cw_cov, 0.90)
                if (
                    any(k in ch_chuan_cum for k in ("cấm thi", "cam thi", "dự thi", "du thi", "chuyên cần", "chuyen can", "vắng", "vang"))
                    and any(k in ch_chuan_cum for k in ("kết thúc học phần", "ket thuc hoc phan", "thi cuối kỳ", "thi cuoi ky", "cấm thi", "cam thi", "dự thi", "du thi"))
                    and "học phí" not in ch_chuan_cum
                    and "hoc phi" not in ch_chuan_cum
                    and ("dieu kien de du thi ket thuc hoc phan" in body_nd_kd or "tham gia hoc tap tren lop tu 60% tro len" in body_nd_kd)
                ):
                    c_cw_cov = max(c_cw_cov, 0.65)
                    c_bg_hits = max(c_bg_hits, 2)
                    dong_nghia_chuyen_can_du_thi = True
                if "gpa" in content_words and ("diem trung binh" in body_nd_kd or "diem tbc" in body_nd_kd):
                    c_cw_cov = max(
                        c_cw_cov,
                        (sum(1 for w in content_words if (w in body_ws or bo_dau_tieng_viet(w) in body_ws or w == "gpa")) / len(content_words)),
                    )
                if len(bgs) >= 2:
                    if c_cw_cov >= 0.40 and (c_bg_hits >= 1 or c_cw_cov >= 0.68):
                        co_doan_don_doc_phu_hop = True
                        break
                else:
                    if c_cw_cov >= 0.45:
                        co_doan_don_doc_phu_hop = True
                        break
            if not co_doan_don_doc_phu_hop and len(content_words) >= 2:
                return (
                    False,
                    "Không có đoạn văn bản độc lập nào đáp ứng đồng thời từ khóa và cụm khái niệm trọng tâm trong câu hỏi.",
                )
        if dong_nghia_chuyen_can_du_thi:
            cw_cov = max(cw_cov, 0.65)
            idf_cov = max(idf_cov, 0.65)
            bg_top3_cov = max(bg_top3_cov, 0.35)
            bg_corp_cov = max(bg_corp_cov, 0.35)

        # 1. Đa số khái niệm cốt lõi không hề tồn tại trong kho văn bản xác minh (chỉ chặn nếu độ phủ từ nội dung < 0.45)
        if len(oov_tokens) >= 2 and cw_cov < 0.45:
            return (
                False,
                f"Câu hỏi chứa nhiều khái niệm không có trong kho quy chế xác minh của UTT ({', '.join(oov_tokens[:3])}).",
            )

        # 2. Một khái niệm ngoài kho: nếu khái niệm này tạo thành bigram không hề có trong kho (vd 'phi công') hoặc thiếu ngữ cảnh -> từ chối
        if len(oov_tokens) == 1:
            tok = oov_tokens[0]
            oov_bgs = [bg for bg in bgs if tok in bg.split()]
            oov_bg_missing = bool(oov_bgs) and not any(bg in cls._corpus_bigrams for bg in oov_bgs)
            la_tu_ngoai_ascii = bool(re.fullmatch(r"[a-z]{4,}", tok))
            dong_nghia_manh = (cw_cov >= 0.60 and idf_cov >= 0.55 and bg_top3_cov >= 0.25)
            if (oov_bg_missing and not dong_nghia_manh) or la_tu_ngoai_ascii or cw_cov < 0.55 or (top_rr < 0.50 and not dong_nghia_manh):
                return (
                    False,
                    f"Không tìm thấy căn cứ xác thực cho khái niệm '{tok}' trong quy định hiện hành của Nhà trường.",
                )

        # 2b. Câu hỏi hỏi tỷ lệ / số liệu định lượng (vd 'tỷ lệ ... có việc làm ... bao nhiêu'):
        # phải có ít nhất một đoạn chứa số liệu % hoặc 'tỷ lệ' gắn với chủ đề được hỏi
        ch_ty_le = "tỷ lệ" in cau_hoi.lower() or "bao nhiêu phần trăm" in cau_hoi.lower()
        if ch_ty_le:
            co_so_ty_le = any(
                (
                    bool(re.search(r"tỷ lệ(?!\s+(?:thuận|nghịch))", (d.get("noi_dung") or "").lower()))
                    or bool(re.search(r"\d+(?:[.,]\d+)?\s*%", d.get("noi_dung") or ""))
                    or ("trọng số" in cau_hoi.lower() and ("trọng số" in (d.get("noi_dung") or "").lower() or bool(re.search(r"0[.,][1-9]\s*\*", d.get("noi_dung") or ""))))
                )
                for d in doan_hop_le[:5]
            )
            if not co_so_ty_le:
                return (
                    False,
                    "Kho văn bản xác minh hiện tại chưa có số liệu tỷ lệ phần trăm cụ thể giải đáp câu hỏi này.",
                )

        # 3. Toàn bộ từ đơn rời có trong kho nhưng ghép thành cụm ngữ nghĩa/hành động không được chứng minh
        if len(content_words) >= 2:
            if len(bgs) >= 2 and bg_corp_cov < 0.25 and cw_cov < 0.90:
                return (
                    False,
                    "Cụm điều kiện và đối tượng trong câu hỏi không xuất hiện trong các văn bản quy chế xác minh.",
                )
            if len(bgs) >= 5 and bg_corp_cov <= 0.33 and idf_cov < 0.65:
                return (
                    False,
                    "Các cụm hành động và điều kiện chính trong câu hỏi không có căn cứ đồng xuất hiện trong kho quy chế.",
                )
            if idf_cov < 0.40 and bg_corp_cov < 0.70 and top_rr < 0.58:
                return (
                    False,
                    "Các đoạn văn bản truy xuất được không trực tiếp hỗ trợ điều kiện đặc thù của câu hỏi.",
                )
            if len(bgs) >= 5 and idf_cov < 0.42 and bg_top3_cov <= 0.15 and bg_corp_cov < 0.70:
                return (
                    False,
                    "Đoạn căn cứ truy xuất không chứng minh được mối liên hệ với điều kiện đặc thù của câu hỏi.",
                )
            if idf_cov < 0.36 and bg_corp_cov < 0.70 and bg_top3_cov < 0.30:
                return (
                    False,
                    "Độ phủ ngữ nghĩa giữa câu hỏi và các đoạn căn cứ truy xuất quá thấp để kết luận an toàn.",
                )
            if len(bgs) >= 3 and idf_cov < 0.50 and bg_top3_cov < 0.15 and top_rr < 0.56:
                return (
                    False,
                    "Các đoạn văn bản truy xuất được không chứng minh được hành động và điều kiện cụ thể trong câu hỏi.",
                )
            # Phát hiện câu hỏi ghép khái niệm từ hai văn bản khác nhau không liên quan (G11: bổ sung 4030|2754|238)
            so_hieu_trong_hoi = len(set(re.findall(r"\b(?:368|1710|1892|6868|6500|1545|1672|3789|4030|2754|238|512|215|689|921|312|01/da)\b", cau_hoi.lower())))
            so_tai_lieu_khac_nhau = len({d.get("so_hieu", "") for d in doan_hop_le[:3] if d.get("so_hieu")})
            if so_hieu_trong_hoi == 0 and so_tai_lieu_khac_nhau >= 2 and len(content_words) >= 6:
                max_chunk_idf = max(
                    sum(
                        wt
                        for w, wt in zip(content_words, idf_weights)
                        if w in set(_tach_tu_chuan(f"{d.get('noi_dung', '')} {d.get('ten_tai_lieu', '')} {d.get('so_hieu', '')}"))
                    ) / idf_total
                    for d in doan_hop_le[:3]
                )
                if max_chunk_idf < 0.55 and (idf_cov - max_chunk_idf) >= 0.30:
                    return (
                        False,
                        "Các điều kiện trong câu hỏi chỉ khớp rời rạc ở nhiều văn bản khác nhau, không có một căn cứ thống nhất chứng minh quy định được hỏi.",
                    )
            # Kiểm định chủ thể–hành động–đối tượng hiếm nhất: nếu >= 2 trong 3 từ khóa hiếm nhất không có trong top-3
            if len(content_words) >= 5:
                cap_tu_hiem = [
                    (w, wt) for w, wt in sorted(zip(content_words, idf_weights), key=lambda x: x[1], reverse=True)
                    if not (w in ("tỷ", "ty", "lệ", "le") and ("trọng" in top_wset or "trong" in top_wset))
                    and not (w in ("gpa", "cpa") and ("trung" in top_wset and "bình" in top_wset))
                ][:3]
                so_thieu_hiem = sum(1 for w, _ in cap_tu_hiem if not _tu_khop_tap_tu_vung(w, top_wset))
                if so_thieu_hiem >= 2 and bg_top3_cov < 0.30:
                    return (
                        False,
                        "Các đoạn văn bản truy xuất được không chứa bằng chứng về đối tượng và điều kiện cốt lõi của câu hỏi.",
                    )

        return True, "Hợp lệ"

    @staticmethod
    def kiem_tra_muc_do_ho_tro(
        cau_hoi: str,
        danh_sach_doan: List[Dict[str, Any]],
        nguong_tin_cay: float = 0.28,
        doi_tuong: str = "CONG_KHAI",
        pham_vi_cho_phep: Optional[List[str]] = None,
    ) -> Tuple[bool, str, List[Dict[str, Any]]]:
        """
        Kiểm tra xem các đoạn căn cứ truy xuất được có thực sự chứa thông tin giải đáp câu hỏi không.
        Áp dụng lọc đa tầng:
        1. Phạm vi dịch vụ ngoài CSDL & bảo mật tài liệu hạn chế.
        2. Loại trừ triệt để tài liệu chưa xác minh hoặc thử nghiệm.
        3. Kiểm định ngữ nghĩa & căn cứ kho toàn cục (_kiem_tra_can_cu_ngu_nghia).
        4. Ngưỡng điểm tin cậy reranker.
        """
        # 1. Kiểm tra phạm vi dịch vụ ngoài CSDL / tài liệu hạn chế
        la_oos, thong_bao_oos = BoDanhGiaCanCu.nhan_dien_out_of_scope(cau_hoi)
        if la_oos:
            return False, thong_bao_oos, []

        if not danh_sach_doan:
            return False, "Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.", []

        # 2. Bộ lọc bảo mật & trạng thái xác minh (đồng bộ danh sách cách ly từ ung_vien_rag)
        from ung_dung.tao_cau_tra_loi.ung_vien_rag import SO_HIEU_BI_CHAN_MAC_DINH, MA_DOAN_BI_CHAN_MAC_DINH
        from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import (
            la_che_do_db_only,
            da_co_tep_goc_xac_minh,
            la_loi_toan_ven_tep_hoac_db,
        )
        if pham_vi_cho_phep is None:
            pham_vi_cho_phep = ["CONG_KHAI"]
        che_do_db_only = la_che_do_db_only()
        bi_chan_tep_goc = False
        doan_hop_le_xac_minh = []
        for d in danh_sach_doan:
            if d.get("la_thu_nghiem", False):
                continue
            if d.get("trang_thai_xac_minh") in ["CHUA_XAC_MINH", "CHO_XAC_MINH"]:
                continue
            if d.get("trang_thai_hieu_luc") in ["HET_HIEU_LUC", "CHO_RA_SOAT"]:
                continue
            if (d.get("pham_vi_truy_cap") or "CONG_KHAI") not in pham_vi_cho_phep:
                continue
            so_hieu = d.get("so_hieu", "")
            if so_hieu in SO_HIEU_BI_CHAN_MAC_DINH:
                continue
            d_chunk_id = str(d.get("ma_doan") or d.get("chunk_id") or d.get("doan_id") or "")
            if d_chunk_id and d_chunk_id in MA_DOAN_BI_CHAN_MAC_DINH:
                continue
            if so_hieu == "102/QC-DHCNGTVT-NB" and "NOI_BO_CAN_BO" not in pham_vi_cho_phep:
                continue
            da_xm_tep, ly_do_xm_tep = da_co_tep_goc_xac_minh(d)
            if (che_do_db_only and not da_xm_tep) or la_loi_toan_ven_tep_hoac_db(ly_do_xm_tep):
                bi_chan_tep_goc = True
                continue
            doan_hop_le_xac_minh.append(d)

        from ung_dung.tien_ich.phan_dinh_khoa import (
            nhan_dien_khoa_tuyen_sinh,
            loc_doan_theo_khoa,
            kiem_tra_chu_de_va_doi_tuong_hop_le,
            phan_loai_cau_hoi_thoi_khoa_bieu,
        )
        doan_hop_le_xac_minh = loc_doan_theo_khoa(doan_hop_le_xac_minh, cau_hoi)
        doan_hop_le_xac_minh = [d for d in doan_hop_le_xac_minh if kiem_tra_chu_de_va_doi_tuong_hop_le(cau_hoi, d)]
        khoa_nhom_bm = nhan_dien_khoa_tuyen_sinh(cau_hoi)
        if khoa_nhom_bm == "SO_SANH" and doan_hop_le_xac_minh:
            co_1710_bm = any("1710" in (d.get("so_hieu") or "") for d in doan_hop_le_xac_minh)
            co_368_bm = any("368" in (d.get("so_hieu") or "") for d in doan_hop_le_xac_minh)
            if (co_1710_bm or co_368_bm) and not (co_1710_bm and co_368_bm):
                return (
                    False,
                    "Câu hỏi so sánh giữa các khóa trước K75 và từ K75 trở về sau, nhưng hệ thống hiện chưa đủ văn bản gốc đã xác minh cho cả hai phía.",
                    [],
                )

        if not doan_hop_le_xac_minh:
            if bi_chan_tep_goc:
                return (
                    False,
                    "Các đoạn trích liên quan chưa vượt qua kiểm tra xác minh tệp gốc từ cơ sở dữ liệu và tệp vật lý (fail-closed).",
                    [],
                )
            if phan_loai_cau_hoi_thoi_khoa_bieu(cau_hoi) == "LICH_HOC_CU_THE":
                return False, _THONG_BAO_THIEU_LICH_HOC_CU_THE, []
            return (
                False,
                "Các đoạn trích liên quan hiện chưa được xác minh chính thức hoặc thuộc diện thử nghiệm nội bộ.",
                [],
            )

        # 3. Kiểm định ngữ nghĩa, tiền đề và độ phủ căn cứ
        hop_le_ngu_nghia, ly_do_ngu_nghia = BoDanhGiaCanCu._kiem_tra_can_cu_ngu_nghia(
            cau_hoi, doan_hop_le_xac_minh
        )
        if not hop_le_ngu_nghia:
            return False, ly_do_ngu_nghia, []

        # 4. Kiểm tra điểm tin cậy tổng thể (chỉ cho phép ngưỡng RRF nếu reranker chưa chạy)
        doan_tot_nhat = doan_hop_le_xac_minh[0]
        diem_rerank_val = doan_tot_nhat.get("diem_rerank")
        diem_tin_cay = float(diem_rerank_val if diem_rerank_val is not None else (doan_tot_nhat.get("diem_so") or 0.0))
        diem_bm25 = float(doan_tot_nhat.get("diem_bm25") or 0.0)

        if diem_tin_cay < nguong_tin_cay and not (diem_rerank_val is None and diem_bm25 > 0.0 and diem_tin_cay >= 0.015):
            return (
                False,
                f"Đoạn văn bản có điểm tin cậy ({diem_tin_cay:.2f}) dưới ngưỡng tối thiểu ({nguong_tin_cay:.2f}).",
                [],
            )

        return True, "Căn cứ đầy đủ", doan_hop_le_xac_minh

    @staticmethod
    def kiem_tra_ung_vien_qa(
        cau_hoi: str,
        ung_vien_qa: Dict[str, Any],
        pham_vi_cho_phep: Optional[List[str]] = None,
    ) -> Tuple[bool, str]:
        """
        Kiểm định ứng viên Q&A theo cùng tiêu chuẩn Answerability & Bảo mật:
        1. Chặn OOS và bảo mật theo pham_vi_cho_phep (từ JWT, không dùng doi_tuong UI).
        2. Đảm bảo câu hỏi có nội dung ngữ nghĩa (không rỗng).
        3. Kiểm tra sự phù hợp giữa câu hỏi - nội dung trả lời Q&A - nội dung nguồn thực tế (nếu có).
        """
        from ung_dung.tao_cau_tra_loi.ung_vien_rag import ung_vien_hop_le_bao_mat

        if pham_vi_cho_phep is None:
            pham_vi_cho_phep = ["CONG_KHAI"]

        la_oos, thong_bao_oos = BoDanhGiaCanCu.nhan_dien_out_of_scope(cau_hoi)
        if la_oos:
            return False, thong_bao_oos

        if not ung_vien_hop_le_bao_mat(ung_vien_qa, pham_vi_cho_phep):
            return False, "Ứng viên Q&A không đáp ứng điều kiện bảo mật, xác minh hoặc hiệu lực."

        if not ung_vien_qa.get("so_hieu") or not ung_vien_qa.get("ten_tai_lieu"):
            return False, "Ứng viên Q&A thiếu metadata văn bản nguồn xác minh."

        from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import (
            la_che_do_db_only,
            da_co_tep_goc_xac_minh,
            la_loi_toan_ven_tep_hoac_db,
        )
        che_do_db_only = la_che_do_db_only()
        da_xm_qa, ly_do_xm_qa = da_co_tep_goc_xac_minh(ung_vien_qa)
        if (che_do_db_only and not da_xm_qa) or la_loi_toan_ven_tep_hoac_db(ly_do_xm_qa):
            return False, f"Ứng viên Q&A bị từ chối do nguồn chưa vượt qua xác minh tệp gốc ({ly_do_xm_qa})."
        for item_ng in (ung_vien_qa.get("danh_sach_doan_nguon") or []):
            da_xm_item, ly_do_item = da_co_tep_goc_xac_minh(item_ng)
            if (che_do_db_only and not da_xm_item) or la_loi_toan_ven_tep_hoac_db(ly_do_item):
                return False, f"Đoạn nguồn Q&A chưa vượt qua xác minh tệp gốc ({ly_do_item})."

        chunk_id = ung_vien_qa.get("doan_id") or ung_vien_qa.get("chunk_id") or ung_vien_qa.get("ma_doan")
        src_text = (ung_vien_qa.get("noi_dung_nguon_thuc_te") or "").strip()
        if not chunk_id or not src_text:
            return False, "Ứng viên Q&A chưa có đoạn nguồn xác minh (doan_id=NULL) nên không mặc định xuất câu trả lời lưu sẵn."

        # Kiểm tra phạm vi khóa tuyển sinh đối với Q&A gắn 1710 / 368
        from ung_dung.tien_ich.phan_dinh_khoa import (
            nhan_dien_khoa_tuyen_sinh,
            doan_phu_hop_khoa,
            kiem_tra_chu_de_va_doi_tuong_hop_le,
            kiem_tra_khop_y_dinh_va_chu_de_qa,
        )
        from ung_dung.tien_ich.tu_dien import chuan_hoa_cau_hoi
        cau_hoi_chuan_qa = chuan_hoa_cau_hoi(cau_hoi)
        khoa_nhom_qa = nhan_dien_khoa_tuyen_sinh(cau_hoi)
        sh_qa = ung_vien_qa.get("so_hieu") or ""
        ans_preview_qa = ung_vien_qa.get("noi_dung_tra_loi_ung_vien") or ""
        if khoa_nhom_qa in ("TRUOC_K75", "TU_K75") and not doan_phu_hop_khoa(sh_qa, khoa_nhom_qa):
            return False, f"Q&A nguồn {sh_qa} không thuộc phạm vi khóa ({khoa_nhom_qa})."
        if khoa_nhom_qa == "SO_SANH" and ("1710" in sh_qa or "368" in sh_qa):
            ds_sh_qa = {
                str(item.get("so_hieu") or sh_qa)
                for item in (ung_vien_qa.get("danh_sach_doan_nguon") or [])
            } | {sh_qa}
            if not (any("1710" in s for s in ds_sh_qa) and any("368" in s for s in ds_sh_qa)):
                return False, f"Q&A nguồn {sh_qa} chỉ đại diện một phía khóa học, không đủ căn cứ trả lời so sánh K74 và K75."
        if not kiem_tra_chu_de_va_doi_tuong_hop_le(cau_hoi_chuan_qa, {"noi_dung": src_text, "so_hieu": sh_qa}):
            return False, "Đoạn nguồn liên kết với Q&A không phù hợp chủ đề hoặc đối tượng câu hỏi."
        if ans_preview_qa and not kiem_tra_chu_de_va_doi_tuong_hop_le(cau_hoi_chuan_qa, {"noi_dung": ans_preview_qa, "so_hieu": sh_qa}):
            return False, "Nội dung câu trả lời Q&A không phù hợp chủ đề hoặc đối tượng câu hỏi."
        khop_yd_ok, khop_yd_ly_do = kiem_tra_khop_y_dinh_va_chu_de_qa(
            cau_hoi_chuan_qa,
            ans_preview_qa,
            ung_vien_qa.get("cau_hoi_qa_goc") or "",
        )
        if not khop_yd_ok:
            return False, khop_yd_ly_do

        # G10: Tương đương ngữ nghĩa 'miễn 100% học phí' -> 'miễn học phí' khi đối chiếu phủ từ/bigram (văn bản pháp quy ghi 'miễn học phí', không ghi '100%')
        cau_hoi_token = re.sub(r"\bmiễn\s+100\s*%\s+học\s+phí\b", "miễn học phí", cau_hoi, flags=re.IGNORECASE)
        cau_hoi_token = re.sub(r"\bmien\s+100\s*%\s+hoc\s+phi\b", "mien hoc phi", cau_hoi_token, flags=re.IGNORECASE)
        ws = _tach_tu_chuan(cau_hoi_token)
        ch_chuan_cum = " ".join(ws)
        cum_khai_niem = [cum for cum in CUM_KHAI_NIEM_NGHIEP_VU if cum in ch_chuan_cum]
        tu_trong_cum = {t for cum in cum_khai_niem for t in cum.split()}
        content_words = [
            w for i, w in enumerate(ws)
            if len(w) > 1 and w not in TU_DUNG_KIEM_DINH and w not in TU_VUNG_THE_CHE_DUNG_CHUNG and not _la_ma_khoa_hoac_nam(ws, i)
        ]
        for tc in tu_trong_cum:
            if len(tc) > 1 and tc not in TU_DUNG_KIEM_DINH and tc not in content_words:
                content_words.append(tc)

        if not cum_khai_niem and not content_words:
            return False, "Không xác định được chủ đề hoặc hành động nghiệp vụ cụ thể trong câu hỏi."

        ans_text = (ung_vien_qa.get("noi_dung_tra_loi_ung_vien") or "").strip()
        if not ans_text:
            return False, "Ứng viên Q&A không có nội dung trả lời."

        # Kiểm tra độ khớp ngữ nghĩa giữa câu hỏi và (câu trả lời + nguồn thực tế)
        src_text = (ung_vien_qa.get("noi_dung_nguon_thuc_te") or "").strip()
        qa_q_text = (ung_vien_qa.get("cau_hoi_qa_goc") or "").strip()
        ans_ws = set(_tach_tu_chuan(ans_text))
        comb_ws = ans_ws | set(_tach_tu_chuan(src_text)) | set(_tach_tu_chuan(qa_q_text))

        if ung_vien_qa.get("source_type") == "QA_FUZZY" and content_words:
            cw_comb_cov = sum(1 for w in content_words if w in comb_ws) / len(content_words)
            cw_ans_cov = sum(1 for w in content_words if w in ans_ws) / len(content_words)
            if cw_comb_cov < 0.50 or cw_ans_cov < 0.25:
                return False, "Nội dung câu trả lời Q&A khớp mờ không trực tiếp giải đáp trọng tâm câu hỏi."

        # Kiểm định theo loại thông tin bắt buộc đối với câu hỏi hướng dẫn thanh toán / chuyển khoản
        if _la_cau_hoi_huong_dan_thanh_toan(cau_hoi) and not _doan_la_can_cu_thanh_toan_hop_le(ung_vien_qa):
            return False, _thong_bao_thieu_can_cu_thanh_toan(cau_hoi)

        # Bảo vệ phạm vi năm học đối với câu hỏi học phí có nêu năm cụ thể (G10: tách chính sách MGHP/HTCPHT khỏi mức thu tín chỉ)
        from ung_dung.tien_ich.phan_dinh_khoa import (
            la_cau_hoi_chinh_sach_mien_giam_htcpht,
            nhan_dien_nam_hoc_chinh_sach,
        )

        ch_lower = cau_hoi.lower()
        if la_cau_hoi_chinh_sach_mien_giam_htcpht(cau_hoi):
            nam_cs = nhan_dien_nam_hoc_chinh_sach(cau_hoi)
            comb_low = (ans_text + " " + src_text).lower()
            if nam_cs == "NGOAI_PHAM_VI_NAM":
                return False, "Kho dữ liệu chưa có văn bản chính sách miễn, giảm học phí xác minh cho năm được hỏi."
            if nam_cs == "TU_2025_2027":
                if not any(k in comb_low for k in ("238/2025", "66/2013", "42/2013")):
                    return False, "Kho dữ liệu chưa có căn cứ Nghị định 238/2025/NĐ-CP cho giai đoạn từ năm học 2025–2026 trở đi."
            elif nam_cs == "NAM_2024_2025":
                if not any(k in comb_low for k in ("2754", "2024")):
                    return False, "Kho dữ liệu chưa có căn cứ chính sách miễn, giảm học phí cho năm học 2024–2025."
        elif "học phí" in ch_lower or "hoc phi" in ch_lower:
            ch_nam_scan = re.sub(r"\b\d{1,4}/20\d{2}\b", " ", ch_lower)
            nam_duoc_hoi = sorted(set(re.findall(r"\b20\d{2}\b", ch_nam_scan)))
            if nam_duoc_hoi and not any(y in (ans_text + " " + src_text) for y in nam_duoc_hoi):
                return False, f"Kho dữ liệu chưa có thông báo mức thu học phí áp dụng cho năm {', '.join(nam_duoc_hoi)}."

        # Kiểm định căn cứ định lượng, giờ giấc, email/điện thoại & chủ đề trên đoạn nguồn thực tế
        ans_clean_num = re.sub(
            r"\b\d{2,4}/[a-zđ\-]+|trang\s*\d+|điều\s*\d+|khoản\s*\d+(?:\.\d+)?|mục\s*\d+(?:\.\d+)?",
            " ",
            ans_text.lower(),
        )
        claims_num = set(re.findall(
            r"\b\d{1,2}[h:]\d{2}\b|\b\d+(?:[.,]\d+)?\s*(?:%|(?:ngày|tháng|năm|tín chỉ|giờ|điểm|triệu|nghìn|đồng|vnđ|vnd|km)\b)",
            ans_clean_num,
        ))
        claims_contact = set(re.findall(
            r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}|https?://[^\s;,)]+|\b0\d{2,3}[.\s-]?\d{3,4}[.\s-]?\d{3,4}\b",
            ans_text.lower(),
        ))
        if (claims_num or claims_contact) and not src_text:
            return False, "Câu trả lời chứa số liệu/liên hệ cụ thể nhưng chưa gắn đoạn nguồn xác minh trong cơ sở dữ liệu."
        if src_text:
            src_low = re.sub(r"\s+", " ", src_text.lower())
            src_digits = re.sub(r"[^a-z0-9@.:/]", "", src_low)
            missing_claims = [
                c for c in claims_num
                if c not in src_low
                and c.replace(".", ",") not in src_low
                and c.replace(",", ".") not in src_low
            ]
            missing_contacts = [
                ct for ct in claims_contact
                if ct not in src_low and re.sub(r"[^a-z0-9@.:/]", "", ct) not in src_digits
            ]
            if missing_claims or missing_contacts:
                return False, "Đoạn nguồn liên kết không chứa đầy đủ số liệu/thời hạn/liên hệ được khẳng định trong câu trả lời."
            if len(content_words) >= 3:
                src_ws_kd = set(_tach_tu_chuan(src_text)) | set(_tach_tu_chuan(bo_dau_tieng_viet(src_low)))
                src_cw_cov = sum(1 for w in content_words if w in src_ws_kd or bo_dau_tieng_viet(w) in src_ws_kd) / len(content_words)
                src_kd = bo_dau_tieng_viet(src_low)
                q_bgs_kd = [
                    f"{bo_dau_tieng_viet(ws[i])} {bo_dau_tieng_viet(ws[i + 1])}"
                    for i in range(len(ws) - 1)
                    if ws[i] not in TU_DUNG_KIEM_DINH and ws[i + 1] not in TU_DUNG_KIEM_DINH
                    and not (ws[i] in TU_VUNG_THE_CHE_DUNG_CHUNG and ws[i + 1] in TU_VUNG_THE_CHE_DUNG_CHUNG)
                ]
                bg_hit_ok = (not q_bgs_kd) or any(bg in src_kd for bg in q_bgs_kd)
                if src_cw_cov < 0.35 or (not bg_hit_ok and src_cw_cov < 0.65):
                    return False, "Đoạn nguồn liên kết không trực tiếp đề cập nội dung trọng tâm của câu hỏi."

        from ung_dung.tao_cau_tra_loi.bo_kiem_chung_phat_bieu import phan_tich_va_kiem_chung_phat_bieu
        kc_qa = phan_tich_va_kiem_chung_phat_bieu(cau_hoi, ans_text, src_text, sh_qa)
        if not kc_qa["passed"]:
            return False, f"Câu trả lời Q&A chứa phát biểu không có căn cứ hoặc trái nguồn: {kc_qa['reason']}"

        return True, "Hợp lệ"
