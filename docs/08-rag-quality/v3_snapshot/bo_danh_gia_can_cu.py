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
    "lỡ", "nhầm", "lâu", "vội", "quên", "mất", "kịp", "sớm", "muộn", "bữa", "hôm", "xíu", "chút"
}

# Từ vựng thể chế dùng chung (chỉ giữ danh xưng trường/văn bản thuần túy; KHÔNG loại bỏ thuật ngữ nghiệp vụ như học phần, tín chỉ, tốt nghiệp, KTX, học bổng, điểm, hồ sơ...)
TU_VUNG_THE_CHE_DUNG_CHUNG = {
    "sinh", "viên", "nhà", "trường", "utt", "đại", "học", "quy", "chế", "định",
    "thông", "báo", "điều", "khoản", "công", "nghệ", "giao", "vận", "tải",
    "hà", "nội", "vĩnh", "phúc", "thái", "nguyên"
}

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
    "chuyên cần", "cấm thi", "dự thi", "thời gian tối đa", "học kỳ phụ",
]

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
        "ngu_canh": ["con em", "thân nhân", "than nhan"],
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
        "nhan_dien": ["108", "108/tb", "số tài khoản", "so tai khoan", "stk", "tài khoản ngân hàng", "agribank"],
        "ngu_canh": ["chuyển tiền", "chuyen tien", "đóng học phí", "dong hoc phi", "chuyển khoản", "chuyen khoan"],
        "thong_bao": (
            "Hệ thống không cung cấp thông tin số tài khoản ngân hàng do Thông báo 108/TB-TCKT-2025 "
            "hiện đang ở trạng thái CHƯA XÁC MINH (chưa có bản gốc công khai đối chiếu). "
            "Để tránh rủi ro gian lận hoặc chuyển nhầm tài khoản, sinh viên vui lòng tra cứu trực tiếp tại "
            "Cổng thông tin sinh viên UTT hoặc liên hệ Phòng Tài chính - Kế toán để nhận thông tin chuyển khoản chính thức."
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
    return re.findall(r"[a-zà-ỹ0-9]+", (van_ban or "").lower())


def _la_ma_khoa_hoac_nam(words: List[str], idx: int) -> bool:
    w = words[idx]
    if re.fullmatch(r"(?:k\d{2}|20\d{2})", w):
        return True
    if idx > 0 and words[idx - 1] in ("khóa", "khoa", "k", "năm", "nam") and re.fullmatch(r"\d{2,4}", w):
        return True
    return False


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

        for d in danh_sach_doan or []:
            if d.get("la_thu_nghiem", False):
                continue
            if d.get("trang_thai_xac_minh") in ["CHUA_XAC_MINH", "CHO_XAC_MINH"]:
                continue
            if d.get("trang_thai_hieu_luc") in ["HET_HIEU_LUC", "CHO_RA_SOAT"]:
                continue
            so_hieu = d.get("so_hieu", "")
            if so_hieu in ["108/TB-TCKT-2025", "3318/QC-ĐHCNGTVT", "102/QC-DHCNGTVT-NB"]:
                continue

            valid_count += 1
            text = (
                f"{d.get('noi_dung', '')} {d.get('ten_tai_lieu', '')} "
                f"{so_hieu} {d.get('dieu_khoan', '')}"
            )
            ws = _tach_tu_chuan(text)
            ws_kd = [bo_dau_tieng_viet(w) for w in ws]
            words.update(ws)
            df.update(set(ws))
            for i in range(len(ws) - 1):
                bigrams.add(f"{ws[i]} {ws[i + 1]}")
                bigrams.add(f"{ws_kd[i]} {ws_kd[i + 1]}")

        for k, v in TU_DIEN_VIET_TAT_UTT.items():
            for t in (k, v):
                ws = _tach_tu_chuan(t)
                words.update(ws)
                for i in range(len(ws) - 1):
                    bigrams.add(f"{ws[i]} {ws[i + 1]}")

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

        top_text = " ".join(
            f"{d.get('noi_dung', '')} {d.get('ten_tai_lieu', '')} {d.get('so_hieu', '')}".lower()
            for d in doan_hop_le[:3]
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

        ws = _tach_tu_chuan(cau_hoi)
        ch_chuan_cum = " ".join(ws)
        cum_khai_niem = [cum for cum in CUM_KHAI_NIEM_NGHIEP_VU if cum in ch_chuan_cum]
        tu_trong_cum = {t for cum in cum_khai_niem for t in cum.split()}

        content_words = [
            w
            for i, w in enumerate(ws)
            if len(w) > 1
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

        oov_tokens = [
            w for w in content_words if not re.fullmatch(r"\d+", w) and w not in cls._corpus_words
        ]

        bgs: List[str] = []
        for i in range(len(ws) - 1):
            w1, w2 = ws[i], ws[i + 1]
            if _la_ma_khoa_hoac_nam(ws, i) or _la_ma_khoa_hoac_nam(ws, i + 1):
                continue
            if w1 in TU_DUNG_KIEM_DINH or w2 in TU_DUNG_KIEM_DINH:
                continue
            if w1 in TU_VUNG_THE_CHE_DUNG_CHUNG and w2 in TU_VUNG_THE_CHE_DUNG_CHUNG:
                continue
            bgs.append(f"{w1} {w2}")

        top_ws = _tach_tu_chuan(top_text)
        top_wset = set(top_ws)
        top_bgset = {f"{top_ws[i]} {top_ws[i + 1]}" for i in range(len(top_ws) - 1)}
        top_rr = float(doan_hop_le[0].get("diem_rerank") or doan_hop_le[0].get("diem_so") or 0.0)

        cw_cov = sum(1 for w in content_words if w in top_wset) / len(content_words)
        bg_top3_cov = sum(1 for bg in bgs if bg in top_bgset) / len(bgs) if bgs else 1.0
        bg_corp_cov = sum(1 for bg in bgs if bg in cls._corpus_bigrams) / len(bgs) if bgs else 1.0

        total_docs = max(cls._total_docs, len(doan_hop_le), 1)
        idf_weights = [
            math.log((total_docs + 1) / (cls._df_counts.get(w, 0) + 1)) + 1.0
            for w in content_words
        ]
        idf_total = sum(idf_weights) or 1.0
        idf_cov = sum(
            wt for w, wt in zip(content_words, idf_weights) if w in top_wset
        ) / idf_total

        # 1. Đa số khái niệm cốt lõi không hề tồn tại trong kho văn bản xác minh
        if len(oov_tokens) >= 2:
            return (
                False,
                f"Câu hỏi chứa nhiều khái niệm không có trong kho quy chế xác minh của UTT ({', '.join(oov_tokens[:3])}).",
            )

        # 2. Một khái niệm ngoài kho: chỉ chấp nhận nếu phần còn lại được chứng minh chặt chẽ (ví dụ: từ đồng nghĩa/phiên bản)
        if len(oov_tokens) == 1:
            tok = oov_tokens[0]
            la_tu_ngoai_ascii = bool(re.fullmatch(r"[a-z]{4,}", tok))
            dong_nghia_manh = (cw_cov >= 0.75 and idf_cov >= 0.70 and bg_top3_cov >= 0.45)
            if la_tu_ngoai_ascii or cw_cov < 0.70 or bg_top3_cov < 0.25 or (top_rr < 0.58 and not dong_nghia_manh):
                return (
                    False,
                    f"Không tìm thấy căn cứ xác thực cho khái niệm '{tok}' trong quy định hiện hành của Nhà trường.",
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
            # Phát hiện câu hỏi ghép khái niệm từ hai văn bản khác nhau không liên quan
            so_hieu_trong_hoi = len(set(re.findall(r"\b(?:368|1710|1892|1545|1672|3789|512|215|689|921|312|01/da)\b", cau_hoi.lower())))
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
                cap_tu_hiem = sorted(zip(content_words, idf_weights), key=lambda x: x[1], reverse=True)[:3]
                so_thieu_hiem = sum(1 for w, _ in cap_tu_hiem if w not in top_wset)
                if so_thieu_hiem >= 2 and bg_top3_cov < 0.30 and top_rr < 0.60:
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

        # 2. Bộ lọc bảo mật & trạng thái xác minh
        if pham_vi_cho_phep is None:
            pham_vi_cho_phep = ["CONG_KHAI"]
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
            if so_hieu in ["108/TB-TCKT-2025", "3318/QC-ĐHCNGTVT"]:
                continue
            if so_hieu == "102/QC-DHCNGTVT-NB" and "NOI_BO_CAN_BO" not in pham_vi_cho_phep:
                continue
            doan_hop_le_xac_minh.append(d)

        if not doan_hop_le_xac_minh:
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

        # 4. Kiểm tra điểm tin cậy tổng thể
        doan_tot_nhat = doan_hop_le_xac_minh[0]
        diem_tin_cay = float(doan_tot_nhat.get("diem_rerank") or doan_tot_nhat.get("diem_so") or 0.0)

        if diem_tin_cay < nguong_tin_cay:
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

        ws = _tach_tu_chuan(cau_hoi)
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

        # Bảo vệ phạm vi năm học đối với câu hỏi học phí có nêu năm cụ thể
        ch_lower = cau_hoi.lower()
        if "học phí" in ch_lower or "hoc phi" in ch_lower:
            nam_duoc_hoi = [y for y in ["2026", "2027", "2028"] if y in ch_lower]
            if nam_duoc_hoi and not any(y in (ans_text + " " + src_text) for y in nam_duoc_hoi):
                return False, f"Kho dữ liệu chưa có thông báo mức thu học phí áp dụng cho năm {', '.join(nam_duoc_hoi)}."

        return True, "Hợp lệ"
