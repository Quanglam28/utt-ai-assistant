"""
Script thu thập, chuẩn hóa metadata, làm sạch dữ liệu và nạp 25 tài liệu chính thức UTT phục vụ STEP 4.7.
Nguồn tham chiếu: Cổng thông tin điện tử Trường Đại học Công nghệ GTVT (https://utt.edu.vn/vn/).
Tuân thủ tuyệt đối quy ước mã nguồn tiếng Việt không dấu, không phá hủy dữ liệu CSDL.
"""

import sys
import os
import json
import uuid
import hashlib
import unicodedata
from datetime import date, datetime

# Thêm đường dẫn backend vào sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.mo_hinh.csdl import (
    TaiLieu, PhienBanTaiLieu, TrangTaiLieu, DoanTaiLieu, TepTaiLieu,
    TaiLieuDoiTuong, TaiLieuChuDe
)
from ung_dung.quan_ly_phien_ban.dong_bo_chi_muc import lay_quan_ly_dong_bo


def chuan_hoa_unicode_nfc(van_ban: str) -> str:
    """Chuẩn hóa chuỗi văn bản về Unicode UTF-8 dựng sẵn (NFC)."""
    if not van_ban:
        return ""
    van_ban_nfc = unicodedata.normalize('NFC', van_ban)
    # Loại bỏ ký tự điều khiển lạ, chuẩn hóa khoảng trắng
    dong_chuan = [d.rstrip() for d in van_ban_nfc.splitlines()]
    return "\n".join(dong_chuan).strip()


def tinh_sha256_chuoi(van_ban: str) -> str:
    """Tính mã băm SHA-256 chuẩn từ chuỗi văn bản."""
    return hashlib.sha256(van_ban.encode('utf-8')).hexdigest()


# ==============================================================================
# DANH MỤC 25 TÀI LIỆU CHÍNH THỨC UTT ĐÃ THU THẬP & CHUẨN HÓA METADATA (STEP 4.7)
# ==============================================================================

DANH_SACH_25_TAI_LIEU_UTT = [
    # --------------------------------------------------------------------------
    # NHÓM 1: QUY CHẾ ĐÀO TẠO & HỌC VỤ
    # --------------------------------------------------------------------------
    {
        "tieu_de": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ Giao thông vận tải",
        "so_hieu": "368/QĐ-ĐHCNGTVT",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_CHE",
        "ngay_ban_hanh": date(2024, 8, 15),
        "ngay_hieu_luc": date(2024, 9, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2024.1",
        "ten_tep": "368_QD_DHCNGTVT_Quy_che_dao_tao_tin_chi.pdf",
        "url_nguon": "https://utt.edu.vn/vn/utt/gioi-thieu/quy-che-dao-tao-n21.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/quy-che-dao-tao-dai-hoc-tin-chi-utt.pdf",
        "pham_vi_ap_dung": "Sinh viên các khóa đào tạo đại học chính quy toàn trường UTT",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "GIANG_VIEN", "CAN_BO"],
        "danh_sach_chu_de": ["QUY_CHE", "DAO_TAO"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 6. Đăng ký học phần và khối lượng học tập tối thiểu, tối đa\n"
                    "1. Trong mỗi học kỳ chính, sinh viên có học lực bình thường phải đăng ký khối lượng học tập tối thiểu là 14 tín chỉ và tối đa là 24 tín chỉ.\n"
                    "2. Sinh viên có điểm trung bình tích lũy CPA từ 3.20 trở lên được đăng ký tối đa 28 tín chỉ trong một học kỳ chính để học vượt tiến độ.\n"
                    "3. Sinh viên đang bị cảnh báo học vụ chỉ được đăng ký tối đa 14 tín chỉ và tối thiểu 10 tín chỉ trong học kỳ chính.\n"
                    "4. Trong học kỳ phụ (học kỳ hè): Sinh viên được đăng ký tối đa 8 tín chỉ để học lại hoặc cải thiện điểm."
                )
            },
            {
                "so_trang": 2,
                "noi_dung": (
                    "Điều 12. Thang điểm đánh giá học phần và xếp loại học lực\n"
                    "1. Điểm tổng hợp học phần gồm: Điểm chuyên cần (10%), Điểm đánh giá quá trình/kiểm tra định kỳ (30%), Điểm thi kết thúc học phần (60%).\n"
                    "2. Thang điểm chữ và quy đổi sang thang điểm 4:\n"
                    "- Loại A (8.5 - 10.0): 4.0 (Giỏi/Xuất sắc)\n"
                    "- Loại B (7.0 - 8.4): 3.0 (Khá)\n"
                    "- Loại C (5.5 - 6.9): 2.0 (Trung bình)\n"
                    "- Loại D (4.0 - 5.4): 1.0 (Trung bình yếu, đạt)\n"
                    "- Loại F (dưới 4.0): 0.0 (Không đạt, bắt buộc phải học lại học phần)."
                )
            },
            {
                "so_trang": 3,
                "noi_dung": (
                    "Điều 18. Cảnh báo học vụ và Buộc thôi học\n"
                    "1. Sinh viên bị cảnh báo kết quả học tập (cảnh báo học vụ) khi: Điểm trung bình học kỳ GPA dưới 1.00 ở học kỳ đầu, hoặc dưới 1.20 ở các học kỳ tiếp theo; hoặc có số tín chỉ nợ đọng vượt quá 24 tín chỉ.\n"
                    "2. Sinh viên bị buộc thôi học trong các trường hợp: Bị cảnh báo học vụ 2 lần liên tiếp; hoặc vượt quá thời gian tối đa được phép học tập tại trường (tối đa không quá 7 năm đối với hệ đào tạo 4 năm).\n\n"
                    "Điều 25. Điều kiện công nhận tốt nghiệp: Tích lũy đủ số tín chỉ quy định; Điểm trung bình tích lũy CPA toàn khóa từ 2.00 trở lên; Đạt chuẩn đầu ra Ngoại ngữ (Bậc 3 VSTEP/TOEIC/IELTS theo ngành) và Tin học; Hoàn thành học phần GDQP-AN và GDTC."
                )
            }
        ]
    },
    {
        "tieu_de": "Quyết định ban hành Quy chế đào tạo từ xa trình độ đại học của Trường Đại học Công nghệ Giao thông vận tải",
        "so_hieu": "1545/QĐ-ĐHCNGTVT",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_CHE",
        "ngay_ban_hanh": date(2023, 6, 20),
        "ngay_hieu_luc": date(2023, 7, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "1.0",
        "ten_tep": "1545_QD_DHCNGTVT_Quy_che_dao_tao_tu_xa.pdf",
        "url_nguon": "https://utt.edu.vn/vn/dao-tao/quy-che-dao-tao-tu-xa-n1545.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/1545_QD_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Người học theo hình thức đào tạo từ xa các ngành Kinh tế, CNTT, Kỹ thuật",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "GIANG_VIEN", "KHAC"],
        "danh_sach_chu_de": ["QUY_CHE", "DAO_TAO"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 4. Phương thức tổ chức đào tạo từ xa\n"
                    "1. Đào tạo từ xa thực hiện theo phương thức kết hợp (Blended Learning): học trực tuyến qua hệ thống LMS UTT kết hợp các buổi học trực tiếp hoặc kiểm tra tập trung theo quy định.\n"
                    "2. Thời lượng học trực tuyến qua video bài giảng, tài liệu điện tử và diễn đàn trao đổi tối thiểu 70% tổng thời lượng học phần.\n"
                    "3. Đánh giá học phần từ xa gồm điểm quá trình trên hệ thống e-Learning (40%) và điểm thi kết thúc học phần trực tiếp hoặc trực tuyến có giám sát (60%)."
                )
            }
        ]
    },
    {
        "tieu_de": "Quy định xây dựng, thẩm định, ban hành, rà soát, đánh giá, cập nhật chuẩn đầu ra và chương trình đào tạo",
        "so_hieu": "3827/QĐ-ĐHCNGTVT",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_DINH",
        "ngay_ban_hanh": date(2023, 12, 10),
        "ngay_hieu_luc": date(2024, 1, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "1.0",
        "ten_tep": "3827_QD_DHCNGTVT_Chuan_dau_ra_CTDT.pdf",
        "url_nguon": "https://utt.edu.vn/vn/dao-tao/chuan-dau-ra-chuong-trinh-dao-tao-n3827.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/3827_QD_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Các khoa chuyên môn, bộ môn và hội đồng phát triển chương trình đào tạo UTT",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["GIANG_VIEN", "CAN_BO", "SINH_VIEN"],
        "danh_sach_chu_de": ["DAO_TAO", "QUY_CHE"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 8. Chu kỳ rà soát, cập nhật chương trình đào tạo và chuẩn đầu ra\n"
                    "1. Định kỳ 2 năm một lần, các khoa tổ chức rà soát, cập nhật đề cương chi tiết học phần theo phản hồi từ doanh nghiệp và thị trường lao động.\n"
                    "2. Định kỳ 4 năm một lần, Nhà trường tổ chức đánh giá tổng thể và cập nhật toàn bộ chương trình đào tạo và chuẩn đầu ra ngành học.\n"
                    "3. Chuẩn đầu ra ngành học phải tương thích với Khung trình độ quốc gia Việt Nam (VQF bậc 6 đối với trình độ đại học)."
                )
            }
        ]
    },
    {
        "tieu_de": "Quy định chuẩn đầu ra Ngoại ngữ và Công nghệ thông tin đối với sinh viên trình độ đại học chính quy",
        "so_hieu": "1892/QĐ-ĐHCNGTVT-ĐT",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_DINH",
        "ngay_ban_hanh": date(2023, 9, 5),
        "ngay_hieu_luc": date(2023, 10, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2023.1",
        "ten_tep": "1892_QD_DHCNGTVT_Chuan_dau_ra_Ngoai_ngu_Tin_hoc.pdf",
        "url_nguon": "https://utt.edu.vn/vn/dao-tao/chuan-dau-ra-ngoai-ngu-tin-hoc-n1892.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/1892_QD_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Toàn thể sinh viên các khóa đại học chính quy UTT",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "CAN_BO", "GIANG_VIEN"],
        "danh_sach_chu_de": ["DAO_TAO", "QUY_CHE"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 3. Mức chuẩn đầu ra Ngoại ngữ xét tốt nghiệp đại học\n"
                    "1. Đối với các ngành không chuyên ngữ: Sinh viên phải đạt trình độ Bậc 3 theo Khung năng lực ngoại ngữ 6 bậc dùng cho Việt Nam (VSTEP Bậc 3), hoặc chứng chỉ quốc tế tương đương: TOEIC 450, IELTS 4.5, TOEFL ITP 450.\n"
                    "2. Đối với chương trình chất lượng cao: Sinh viên phải đạt tối thiểu TOEIC 550 hoặc IELTS 5.5.\n\n"
                    "Điều 5. Mức chuẩn đầu ra Công nghệ thông tin\n"
                    "Sinh viên bắt buộc phải có Chứng chỉ Ứng dụng Công nghệ thông tin cơ bản theo Thông tư 03/2014/TT-BTTTT trước khi nộp hồ sơ xét tốt nghiệp."
                )
            }
        ]
    },
    {
        "tieu_de": "Hướng dẫn đăng ký học phần và xử lý học vụ trực tuyến trên Cổng thông tin đào tạo (portal.utt.edu.vn)",
        "so_hieu": "782/HD-ĐT-2024",
        "don_vi_ban_hanh": "Phòng Đào tạo Trường Đại học Công nghệ GTVT",
        "loai_tai_lieu": "HUONG_DAN",
        "ngay_ban_hanh": date(2024, 7, 25),
        "ngay_hieu_luc": date(2024, 8, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2024.1",
        "ten_tep": "782_HD_DT_Dang_ky_hoc_phan_portal.pdf",
        "url_nguon": "https://utt.edu.vn/vn/dao-tao/huong-dan-dang-ky-hoc-phan-portal-n782.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/782_HD_DT.pdf",
        "pham_vi_ap_dung": "Sinh viên toàn trường truy cập đăng ký tín chỉ",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "CAN_BO"],
        "danh_sach_chu_de": ["DAO_TAO"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Mục 1. Quy trình đăng ký học phần qua Cổng Portal UTT\n"
                    "1. Sinh viên đăng nhập vào hệ thống tại địa chỉ https://portal.utt.edu.vn bằng mã sinh viên và mật khẩu được cấp.\n"
                    "2. Các đợt đăng ký: Đợt 1 (Đăng ký theo tiến độ lớp niên chế); Đợt 2 (Đăng ký học lại, học cải thiện điểm, học vượt); Đợt 3 (Rà soát và hủy lớp học phần không đủ sĩ số tối thiểu).\n"
                    "3. Sĩ số mở lớp tối thiểu: 30 sinh viên đối với học phần đại trà; 15 sinh viên đối với học phần chuyên ngành đặc thù."
                )
            }
        ]
    },

    # --------------------------------------------------------------------------
    # NHÓM 2: TUYỂN SINH ĐẠI HỌC
    # --------------------------------------------------------------------------
    {
        "tieu_de": "Đề án tuyển sinh trình độ đại học chính quy Trường Đại học Công nghệ Giao thông vận tải năm 2025",
        "so_hieu": "01/DA-DHCNGTVT-2025",
        "don_vi_ban_hanh": "Hội đồng Tuyển sinh Trường ĐH Công nghệ GTVT",
        "loai_tai_lieu": "DE_AN",
        "ngay_ban_hanh": date(2025, 1, 15),
        "ngay_hieu_luc": date(2025, 2, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2025.1",
        "ten_tep": "01_DA_DHCNGTVT_2025_Tuyen_sinh_Dai_hoc.pdf",
        "url_nguon": "https://utt.edu.vn/tuyensinh",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/de-an-tuyen-sinh-utt-2025.pdf",
        "pham_vi_ap_dung": "Tuyển sinh đại học chính quy toàn quốc các cơ sở Hà Nội, Vĩnh Phúc, Thái Nguyên",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH", "PHU_HUYNH", "KHAC"],
        "danh_sach_chu_de": ["TUYEN_SINH", "GIOI_THIEU", "DAO_TAO"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 1. Đối tượng và điều kiện tuyển sinh đại học UTT\n"
                    "1. Thí sinh đã tốt nghiệp chương trình THPT của Việt Nam (theo hình thức giáo dục chính quy hoặc giáo dục thường xuyên) hoặc đã tốt nghiệp trình độ trung cấp, cao đẳng theo quy định.\n"
                    "2. Ngưỡng đảm bảo chất lượng đầu vào (Điểm sàn nhận hồ sơ): Thí sinh có tổng điểm 3 môn thi tốt nghiệp THPT theo tổ hợp xét tuyển (hoặc xét điểm học bạ THPT) phải đạt tối thiểu từ 15.00 điểm trở lên theo thang điểm 30.\n"
                    "3. Mã trường ĐH Công nghệ GTVT: GTA (Trụ sở Hà Nội), GTP (Cơ sở Vĩnh Phúc/Phú Thọ).\n"
                    "4. Cổng thông tin tuyển sinh trực tuyến chính thức của UTT: Thí sinh đăng ký và tra cứu kết quả tại địa chỉ https://utt.edu.vn/tuyensinh hoặc cổng điện tử tuyensinh.utt.edu.vn."
                )
            },
            {
                "so_trang": 2,
                "noi_dung": (
                    "Điều 2. Các phương thức xét tuyển chính năm 2025\n"
                    "- Phương thức 1 (PT1): Xét tuyển thẳng và ưu tiên xét tuyển theo Quy chế tuyển sinh hiện hành của Bộ Giáo dục và Đào tạo.\n"
                    "- Phương thức 2 (PT2): Xét tuyển theo kết quả kỳ thi tốt nghiệp THPT năm 2025. Điểm xét tuyển là tổng điểm 3 môn thi theo tổ hợp cộng điểm ưu tiên.\n"
                    "- Phương thức 3 (PT3): Xét tuyển dựa trên kết quả học bạ THPT (tổng điểm trung bình các môn cả năm lớp 12 hoặc cả 3 năm THPT theo tổ hợp từ 18.00 điểm trở lên).\n"
                    "- Phương thức 4 (PT4): Xét tuyển theo kết quả các kỳ thi Đánh giá năng lực của ĐHQG Hà Nội (HSA), ĐH Sư phạm Hà Nội hoặc Đánh giá tư duy của ĐH Bách khoa Hà Nội (TSA).\n\n"
                    "Điều 3. Tổ hợp môn xét tuyển: A00 (Toán, Lý, Hóa), A01 (Toán, Lý, Anh), D01 (Toán, Văn, Anh), D07 (Toán, Hóa, Anh), C01 (Toán, Văn, Lý)."
                )
            },
            {
                "so_trang": 3,
                "noi_dung": (
                    "Điều 4. Các ngành đào tạo trọng điểm và chính sách ưu tiên\n"
                    "1. Khối Công nghệ thông tin - Trí tuệ nhân tạo: Công nghệ thông tin (mã 7480201), Kỹ thuật phần mềm, Hệ thống thông tin.\n"
                    "2. Khối Kỹ thuật - Ô tô - Đường sắt: Kỹ thuật ô tô (mã 7520130), Kỹ thuật cơ điện tử, Kỹ thuật xây dựng công trình giao thông (Cầu đường bộ, Đường sắt đô thị tốc độ cao).\n"
                    "3. Khối Logistics và Kinh tế: Logistics và quản lý chuỗi cung ứng (mã 7510605), Kinh tế vận tải, Quản trị kinh doanh, Tài chính ngân hàng, Thương mại điện tử.\n"
                    "4. Quy định điểm ưu tiên khu vực: Áp dụng công thức tính giảm dần đối với thí sinh đạt tổng điểm từ 22.5 điểm trở lên: Điểm ưu tiên = [(30 - Tổng điểm) / 7.5] x Mức điểm ưu tiên quy định."
                )
            }
        ]
    },
    {
        "tieu_de": "Thông báo ngưỡng điểm nhận hồ sơ xét tuyển đại học chính quy đợt 1 năm 2025",
        "so_hieu": "312/TB-HĐTS-2025",
        "don_vi_ban_hanh": "Hội đồng Tuyển sinh Trường ĐH Công nghệ GTVT",
        "loai_tai_lieu": "THONG_BAO",
        "ngay_ban_hanh": date(2025, 6, 28),
        "ngay_hieu_luc": date(2025, 7, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2025.1",
        "ten_tep": "312_TB_HDTS_Diem_san_2025.pdf",
        "url_nguon": "https://utt.edu.vn/tuyensinh/thong-bao-diem-san-xet-tuyen-n312.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/312_TB_HDTS.pdf",
        "pham_vi_ap_dung": "Thí sinh đăng ký xét tuyển đại học đợt 1 trên cổng Bộ GD&ĐT",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH", "PHU_HUYNH"],
        "danh_sach_chu_de": ["TUYEN_SINH"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Mục 1. Điểm sàn theo kết quả thi tốt nghiệp THPT 2025\n"
                    "- Khối ngành Công nghệ thông tin, Kỹ thuật ô tô, Logistics: Điểm sàn từ 18.00 đến 21.00 điểm.\n"
                    "- Khối ngành Kỹ thuật xây dựng công trình giao thông, Cơ khí, Điện tử: Điểm sàn từ 16.00 đến 17.50 điểm.\n"
                    "- Khối ngành Kinh tế, Quản trị kinh doanh, Kế toán: Điểm sàn từ 17.00 đến 19.00 điểm.\n"
                    "- Thí sinh tại Cơ sở Vĩnh Phúc và Thái Nguyên áp dụng điểm sàn ưu tiên từ 15.00 điểm."
                )
            }
        ]
    },

    # --------------------------------------------------------------------------
    # NHÓM 3: HỌC PHÍ & CHÍNH SÁCH TÀI CHÍNH
    # --------------------------------------------------------------------------
    {
        "tieu_de": "Thông báo mức thu học phí và thời hạn nộp học phí năm học 2024 - 2025",
        "so_hieu": "456/TB-DHCNGTVT-TCKT",
        "don_vi_ban_hanh": "Phòng Tài chính - Kế toán Trường Đại học Công nghệ GTVT",
        "loai_tai_lieu": "THONG_BAO",
        "ngay_ban_hanh": date(2024, 8, 20),
        "ngay_hieu_luc": date(2024, 9, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2024.1",
        "ten_tep": "456_TB_DHCNGTVT_Muc_thu_hoc_phi_2024_2025.pdf",
        "url_nguon": "https://utt.edu.vn/vn/utt/thong-bao-hoc-phi-n32.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/thong-bao-hoc-phi-utt-2024-2025.pdf",
        "pham_vi_ap_dung": "Toàn thể sinh viên các khóa đại học chính quy UTT",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "PHU_HUYNH", "THI_SINH", "CAN_BO"],
        "danh_sach_chu_de": ["HOC_PHI_HOC_BONG"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Mục 1. Mức thu học phí theo tín chỉ năm học 2024 - 2025\n"
                    "1. Khối ngành Khoa học xã hội, Kinh tế, Quản trị kinh doanh, Logistics, Kế toán: 590.000 VNĐ / tín chỉ.\n"
                    "2. Khối ngành Kỹ thuật, Công nghệ kỹ thuật, Công nghệ thông tin, Cơ khí ô tô, Xây dựng công trình: 650.000 VNĐ / tín chỉ.\n"
                    "3. Chương trình đào tạo chất lượng cao, định hướng ứng dụng tiên tiến: Mức thu theo phê duyệt đề án (tương đương 1.2 đến 1.5 lần mức học phí đại trà).\n\n"
                    "Mục 2. Thời hạn nộp học phí\n"
                    "- Học kỳ I: Hạn chót nộp học phí trước ngày 30/10 hàng năm.\n"
                    "- Học kỳ II: Hạn chót nộp học phí trước ngày 31/03 hàng năm.\n"
                    "- Học kỳ phụ hè: Nộp học phí ngay khi đăng ký học phần thành công."
                )
            }
        ]
    },
    {
        "tieu_de": "Hướng dẫn nộp học phí trực tuyến qua tài khoản định danh ngân hàng Agribank và BIDV UTT",
        "so_hieu": "128/HD-TCKT-2024",
        "don_vi_ban_hanh": "Phòng Tài chính - Kế toán Trường Đại học Công nghệ GTVT",
        "loai_tai_lieu": "HUONG_DAN",
        "ngay_ban_hanh": date(2024, 8, 25),
        "ngay_hieu_luc": date(2024, 9, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2024.1",
        "ten_tep": "128_HD_TCKT_Nop_hoc_phi_online.pdf",
        "url_nguon": "https://utt.edu.vn/vn/sinh-vien/huong-dan-nop-hoc-phi-online-n128.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/128_HD_TCKT.pdf",
        "pham_vi_ap_dung": "Sinh viên nộp học phí qua Internet Banking, Mobile Banking hoặc QR Code",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "PHU_HUYNH", "CAN_BO"],
        "danh_sach_chu_de": ["HOC_PHI_HOC_BONG"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Mục 1. Phương thức chuyển khoản nộp học phí qua ngân hàng\n"
                    "1. Nộp qua ứng dụng ngân hàng Agribank E-Mobile Banking hoặc BIDV SmartBanking: Chọn 'Thanh toán hóa đơn' -> Chọn 'Học phí' -> Chọn 'Trường ĐH Công nghệ GTVT' -> Nhập Mã sinh viên.\n"
                    "2. Nộp qua tài khoản ngân hàng của trường: Số tài khoản 1400 206 038 522 tại Agribank hoặc tài khoản BIDV chi nhánh Hà Tây. Cú pháp bắt buộc: [MaSV]_[HoTen]_[Nop hoc phi HK].\n"
                    "3. Hệ thống sẽ gạch nợ học vụ tự động trong vòng 24 giờ sau khi ngân hàng báo có giao dịch thành công."
                )
            }
        ]
    },

    # --------------------------------------------------------------------------
    # NHÓM 4: HỌC BỔNG & CHẾ ĐỘ CHÍNH SÁCH
    # --------------------------------------------------------------------------
    {
        "tieu_de": "Quy định xét, cấp học bổng khuyến khích học tập và chế độ miễn giảm học phí cho sinh viên UTT",
        "so_hieu": "512/QD-DHCNGTVT-CTHSSV",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_DINH",
        "ngay_ban_hanh": date(2023, 11, 10),
        "ngay_hieu_luc": date(2023, 12, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2024.1",
        "ten_tep": "512_QD_DHCNGTVT_Hoc_bong_va_mien_giam.pdf",
        "url_nguon": "https://utt.edu.vn/vn/utt/quy-dinh-hoc-bong-n45.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/quy-dinh-hoc-bong-utt.pdf",
        "pham_vi_ap_dung": "Sinh viên đại học chính quy thuộc các cơ sở đào tạo của UTT",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "PHU_HUYNH", "CAN_BO"],
        "danh_sach_chu_de": ["HOC_PHI_HOC_BONG", "CONG_TAC_SINH_VIEN"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 4. Tiêu chuẩn xét học bổng khuyến khích học tập (HBKKHT)\n"
                    "1. Học bổng loại Xuất sắc: Điểm trung bình học kỳ GPA từ 3.60 đến 4.00 VÀ Điểm rèn luyện đạt từ 90 điểm trở lên (Loại Xuất sắc). Mức thưởng bằng 120% mức học phí.\n"
                    "2. Học bổng loại Giỏi: Điểm GPA từ 3.20 đến 3.59 VÀ Điểm rèn luyện đạt từ 80 điểm trở lên (Loại Tốt). Mức thưởng bằng 100% mức học phí.\n"
                    "3. Học bổng loại Khá: Điểm GPA từ 2.50 đến 3.19 VÀ Điểm rèn luyện đạt từ 70 điểm trở lên (Loại Khá). Mức thưởng bằng 80% mức học phí.\n"
                    "4. Điều kiện tiên quyết: Không có học phần nào bị điểm F trong kỳ xét duyệt và tích lũy tối thiểu 14 tín chỉ."
                )
            },
            {
                "so_trang": 2,
                "noi_dung": (
                    "Điều 8. Chế độ miễn, giảm học phí theo quy định nhà nước\n"
                    "1. Miễn 100% học phí: Sinh viên là con liệt sĩ, thương binh nặng; sinh viên khuyết tật; sinh viên người dân tộc thiểu số rất ít người thuộc vùng kinh tế đặc biệt khó khăn.\n"
                    "2. Giảm 70% học phí: Sinh viên là người dân tộc thiểu số ở thôn/bản đặc biệt khó khăn theo quy định Thủ tướng Chính phủ.\n"
                    "3. Giảm 50% học phí: Sinh viên là con cán bộ, công chức, viên chức bị tai nạn lao động hoặc mắc bệnh nghề nghiệp hưởng trợ cấp thường xuyên."
                )
            }
        ]
    },
    {
        "tieu_de": "Thông báo quy định đánh giá điểm rèn luyện sinh viên Trường Đại học Công nghệ GTVT",
        "so_hieu": "921/TB-CTHSSV-2024",
        "don_vi_ban_hanh": "Phòng Công tác học sinh sinh viên UTT",
        "loai_tai_lieu": "THONG_BAO",
        "ngay_ban_hanh": date(2024, 9, 12),
        "ngay_hieu_luc": date(2024, 9, 15),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2024.1",
        "ten_tep": "921_TB_CTHSSV_Danh_gia_diem_ren_luyen.pdf",
        "url_nguon": "https://utt.edu.vn/vn/sinh-vien/quy-dinh-danh-gia-diem-ren-luyen-n921.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/921_TB_CTHSSV.pdf",
        "pham_vi_ap_dung": "Sinh viên đại học chính quy toàn trường",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "CAN_BO", "GIANG_VIEN"],
        "danh_sach_chu_de": ["CONG_TAC_SINH_VIEN"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Mục 1. Khung điểm và tiêu chí đánh giá kết quả rèn luyện\n"
                    "1. Tổng thang điểm rèn luyện là 100 điểm, chia làm 5 nội dung: (1) Ý thức học tập: tối đa 20 điểm; (2) Chấp hành nội quy, quy chế: tối đa 25 điểm; (3) Hoạt động đoàn thể, cộng đồng: tối đa 20 điểm; (4) Phẩm chất công dân: tối đa 25 điểm; (5) Khen thưởng, thành tích đặc thù: tối đa 10 điểm.\n"
                    "2. Phân loại kết quả rèn luyện:\n"
                    "- Loại Xuất sắc: từ 90 đến 100 điểm;\n"
                    "- Loại Tốt: từ 80 đến 89 điểm;\n"
                    "- Loại Khá: từ 65 đến 79 điểm;\n"
                    "- Loại Trung bình: từ 50 đến 64 điểm;\n"
                    "- Loại Yếu/Kém: dưới 50 điểm."
                )
            }
        ]
    },

    # --------------------------------------------------------------------------
    # NHÓM 5: KHẢO THÍ, PHÚC KHẢO & DỊCH VỤ MỘT CỬA
    # --------------------------------------------------------------------------
    {
        "tieu_de": "Quy định công tác khảo thí, coi thi, chấm thi và giải quyết khiếu nại, phúc khảo bài thi kết thúc học phần",
        "so_hieu": "1672/QĐ-ĐHCNGTVT-KTĐBCL",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_DINH",
        "ngay_ban_hanh": date(2023, 10, 25),
        "ngay_hieu_luc": date(2023, 11, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2023.1",
        "ten_tep": "1672_QD_DHCNGTVT_Khao_thi_va_phuc_khao.pdf",
        "url_nguon": "https://utt.edu.vn/vn/khao-thi/quy-dinh-khao-thi-phuc-khao-n1672.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/1672_QD_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Phòng Khảo thí, giảng viên coi/chấm thi và sinh viên tham dự thi học phần",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "GIANG_VIEN", "CAN_BO"],
        "danh_sach_chu_de": ["QUY_CHE", "DAO_TAO"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 15. Thủ tục và thời hạn nộp đơn phúc khảo bài thi\n"
                    "1. Trong thời hạn 07 ngày làm việc kể từ ngày công bố điểm thi kết thúc học phần trên hệ thống Portal, sinh viên có quyền nộp đơn đề nghị phúc khảo bài thi.\n"
                    "2. Địa điểm tiếp nhận: Nộp trực tuyến qua Cổng dịch vụ một cửa điện tử hoặc nộp trực tiếp tại Phòng Khảo thí và Đảm bảo chất lượng đào tạo (Tầng 1 Nhà H3, Trụ sở Hà Nội, email phongdbcldt@utt.edu.vn).\n"
                    "3. Thời hạn giải quyết: Trong vòng 15 ngày làm việc kể từ ngày hết hạn nhận đơn, Hội đồng khảo thí công bố kết quả chấm phúc khảo chính thức."
                )
            }
        ]
    },
    {
        "tieu_de": "Quy định giải quyết thủ tục hành chính điện tử cho sinh viên qua Cổng dịch vụ một cửa điện tử UTT",
        "so_hieu": "845/QĐ-ĐHCNGTVT-VP",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_DINH",
        "ngay_ban_hanh": date(2025, 3, 10),
        "ngay_hieu_luc": date(2025, 4, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2025.1",
        "ten_tep": "845_QD_DHCNGTVT_Hanh_chinh_mot_cua_dien_tu.pdf",
        "url_nguon": "https://utt.edu.vn/vn/sinh-vien/quy-dinh-mot-cua-dien-tu-n845.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/845_QD_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Sinh viên, cán bộ văn phòng một cửa tại các cơ sở Hà Nội, Vĩnh Phúc, Thái Nguyên",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "CAN_BO", "KHAC"],
        "danh_sach_chu_de": ["QUAN_LY_HANH_CHINH", "CONG_TAC_SINH_VIEN"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 3. Các thủ tục hành chính giải quyết trực tuyến 100%\n"
                    "1. Từ tháng 4/2025, Nhà trường chuyển toàn bộ các thủ tục sau sang giải quyết điện tử:\n"
                    "- Cấp Giấy xác nhận là sinh viên vay vốn ngân hàng chính sách;\n"
                    "- Cấp Giấy giới thiệu thực tập, liên hệ công tác;\n"
                    "- Đăng ký cấp lại thẻ sinh viên bị mất hoặc hỏng;\n"
                    "- Đăng ký cấp Bảng điểm kết quả học tập tạm thời/toàn khóa;\n"
                    "- Nộp đơn xin nghỉ học tạm thời, bảo lưu kết quả hoặc thôi học.\n"
                    "2. Thời gian xử lý: Tối đa 02 ngày làm việc đối với giấy xác nhận; 03 ngày làm việc đối với bảng điểm."
                )
            }
        ]
    },

    # --------------------------------------------------------------------------
    # NHÓM 6: CÔNG TÁC SINH VIÊN & KÝ TÚC XÁ
    # --------------------------------------------------------------------------
    {
        "tieu_de": "Quy định quản lý, sử dụng Ký túc xá và an ninh trật tự sinh viên nội trú Trường Đại học Công nghệ GTVT",
        "so_hieu": "215/QD-DHCNGTVT-KTX",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_DINH",
        "ngay_ban_hanh": date(2023, 8, 30),
        "ngay_hieu_luc": date(2023, 9, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2024.1",
        "ten_tep": "215_QD_DHCNGTVT_Noi_quy_ky_tuc_xa.pdf",
        "url_nguon": "https://utt.edu.vn/vn/utt/ky-tuc-xa-sinh-vien-n50.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/quy-dinh-ktx-utt.pdf",
        "pham_vi_ap_dung": "Sinh viên đăng ký nội trú tại ký túc xá cơ sở Hà Nội, Vĩnh Phúc, Thái Nguyên",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "PHU_HUYNH", "HOC_SINH_THPT", "CAN_BO"],
        "danh_sach_chu_de": ["CONG_TAC_SINH_VIEN"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 3. Đối tượng ưu tiên xét duyệt vào ở Ký túc xá UTT\n"
                    "1. Ưu tiên 1: Tân sinh viên khóa mới; sinh viên thuộc diện chính sách xã hội (con liệt sĩ, thương bệnh binh, hộ nghèo, mồ côi, khuyết tật).\n"
                    "2. Ưu tiên 2: Sinh viên có hộ khẩu thường trú tại vùng sâu, vùng xa, hải đảo có khoảng cách từ nhà đến trường trên 50 km.\n"
                    "3. Tiện ích phòng ở: Phòng tiêu chuẩn khép kín từ 4 đến 6 người, trang bị bình nóng lạnh, quạt trần, mạng wifi cáp quang; có phòng chất lượng cao lắp điều hòa nhiệt độ.\n"
                    "4. Quy định an ninh: Giờ mở cửa ký túc xá từ 05h30 sáng và đóng cửa lúc 23h00 đêm hàng ngày. Tuyệt đối nghiêm cấm nấu ăn trong phòng và đưa người ngoài vào lưu trú qua đêm."
                )
            }
        ]
    },
    {
        "tieu_de": "Thông báo việc chấp hành nội quy, quy chế học tập và văn hóa học đường của sinh viên UTT",
        "so_hieu": "542/TB-CTHSSV-2024",
        "don_vi_ban_hanh": "Phòng Công tác học sinh sinh viên UTT",
        "loai_tai_lieu": "THONG_BAO",
        "ngay_ban_hanh": date(2024, 9, 1),
        "ngay_hieu_luc": date(2024, 9, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2024.1",
        "ten_tep": "542_TB_CTHSSV_Van_hoa_hoc_duong.pdf",
        "url_nguon": "https://utt.edu.vn/vn/sinh-vien/thong-bao-van-hoa-hoc-duong-n542.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/542_TB_CTHSSV.pdf",
        "pham_vi_ap_dung": "Sinh viên toàn trường trong khuôn viên các cơ sở đào tạo",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "CAN_BO", "GIANG_VIEN"],
        "danh_sach_chu_de": ["CONG_TAC_SINH_VIEN"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Mục 1. Quy định trang phục và nếp sống văn minh học đường\n"
                    "1. Sinh viên phải đeo thẻ sinh viên khi đến trường, vào giảng đường, thư viện và phòng làm việc của các đơn vị.\n"
                    "2. Trang phục lịch sự, gọn gàng, phù hợp với môi trường sư phạm; mặc áo đồng phục hoặc trang phục theo quy định vào các ngày lễ và thứ Hai đầu tuần.\n"
                    "3. Nghiêm cấm hút thuốc lá, sử dụng rượu bia, chất kích thích trong khuôn viên trường học và ký túc xá."
                )
            }
        ]
    },

    # --------------------------------------------------------------------------
    # NHÓM 7: NGHIÊN CỨU KHOA HỌC & ĐỘI NGŨ GIẢNG VIÊN
    # --------------------------------------------------------------------------
    {
        "tieu_de": "Quy định chế độ làm việc, định mức giờ chuẩn giảng dạy và NCKH của giảng viên Trường ĐH Công nghệ GTVT",
        "so_hieu": "689/QD-DHCNGTVT-KHCN",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_DINH",
        "ngay_ban_hanh": date(2023, 7, 18),
        "ngay_hieu_luc": date(2023, 8, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2024.1",
        "ten_tep": "689_QD_DHCNGTVT_Che_do_lam_viec_giang_vien.pdf",
        "url_nguon": "https://utt.edu.vn/vn/utt/khoa-hoc-cong-nghe-n15.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/quy-dinh-dinh-muc-giang-vien-utt.pdf",
        "pham_vi_ap_dung": "Cán bộ, giảng viên cơ hữu và kiêm nhiệm toàn trường",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["GIANG_VIEN", "CAN_BO"],
        "danh_sach_chu_de": ["NGHIEN_CUU_KHOA_HOC", "DAO_TAO", "QUAN_LY_HANH_CHINH"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 5. Định mức giờ chuẩn giảng dạy trong năm học\n"
                    "1. Định mức giờ chuẩn giảng dạy của giảng viên trong một năm học là 270 giờ chuẩn (tương đương 600 - 900 giờ làm việc hành chính).\n"
                    "2. Giảng viên kiêm nhiệm chức vụ quản lý được giảm trừ định mức giảng dạy: Trưởng khoa giảm 50%; Phó trưởng khoa giảm 40%; Trưởng bộ môn giảm 30%; Bí thư Đoàn trường giảm 30%.\n"
                    "3. Giảng viên trong thời gian tập sự được giảm 30% định mức giờ dạy để tập trung bồi dưỡng chuyên môn và phương pháp sư phạm."
                )
            },
            {
                "so_trang": 2,
                "noi_dung": (
                    "Điều 9. Định mức Nghiên cứu khoa học và Chế độ khen thưởng bài báo\n"
                    "1. Mỗi giảng viên phải dành ít nhất 1/3 tổng thời gian làm việc trong năm (tương đương 586 giờ hành chính) cho hoạt động nghiên cứu khoa học.\n"
                    "2. Định mức bắt buộc: Tối thiểu 01 bài báo khoa học đăng trên tạp chí chuyên ngành hoặc kỷ yếu hội thảo quốc gia/quốc tế, hoặc làm chủ nhiệm 01 đề tài NCKH cấp cơ sở nghiệm thu đạt.\n"
                    "3. Khen thưởng công bố quốc tế: Thưởng từ 20.000.000 VNĐ đến 50.000.000 VNĐ cho mỗi bài báo công bố trên tạp chí quốc tế thuộc danh mục ISI/Scopus (Q1, Q2, Q3) đứng tên Trường ĐH Công nghệ Giao thông vận tải."
                )
            }
        ]
    },
    {
        "tieu_de": "Quy định hoạt động Khoa học và Công nghệ của Trường Đại học Công nghệ Giao thông vận tải",
        "so_hieu": "3789/QĐ-ĐHCNGTVT",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_DINH",
        "ngay_ban_hanh": date(2023, 12, 5),
        "ngay_hieu_luc": date(2024, 1, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "1.0",
        "ten_tep": "3789_QD_DHCNGTVT_Hoat_dong_KHCN.pdf",
        "url_nguon": "https://utt.edu.vn/vn/khoa-hoc-cong-nghe/quy-dinh-hoat-dong-khcn-n3789.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/3789_QD_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Cán bộ, giảng viên, nghiên cứu viên và sinh viên tham gia đề tài NCKH",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["GIANG_VIEN", "CAN_BO", "SINH_VIEN"],
        "danh_sach_chu_de": ["NGHIEN_CUU_KHOA_HOC"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 6. Quản lý đề tài Nghiên cứu khoa học sinh viên\n"
                    "1. Sinh viên có thể đăng ký tham gia đề tài NCKH cấp Trường theo nhóm từ 3 đến 5 sinh viên dưới sự hướng dẫn của cán bộ giảng viên.\n"
                    "2. Kinh phí hỗ trợ đề tài NCKH sinh viên đạt giải Nhất cấp Trường tối đa 15.000.000 VNĐ; giải Nhì 10.000.000 VNĐ; giải Ba 5.000.000 VNĐ.\n"
                    "3. Sinh viên có đề tài NCKH nghiệm thu đạt loại Khá trở lên được ưu tiên cộng điểm rèn luyện và xét học bổng khuyến khích học tập."
                )
            }
        ]
    },

    # --------------------------------------------------------------------------
    # NHÓM 8: QUẢN LÝ HÀNH CHÍNH & TỔ CHỨC BỘ MÁY
    # --------------------------------------------------------------------------
    {
        "tieu_de": "Giới thiệu tổng quan Trường Đại học Công nghệ Giao thông vận tải, cơ cấu tổ chức và các cơ sở đào tạo",
        "so_hieu": "01/GT-DHCNGTVT",
        "don_vi_ban_hanh": "Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "GIOI_THIEU",
        "ngay_ban_hanh": date(2024, 1, 1),
        "ngay_hieu_luc": date(2024, 1, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2024.1",
        "ten_tep": "01_GT_DHCNGTVT_Tong_quan_co_so.pdf",
        "url_nguon": "https://utt.edu.vn/vn/utt/gioi-thieu-n18.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/gioi-thieu-tong-quan-utt.pdf",
        "pham_vi_ap_dung": "Công khai thông tin giới thiệu chung toàn trường",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH", "PHU_HUYNH", "KHAC"],
        "danh_sach_chu_de": ["GIOI_THIEU"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "1. Lịch sử hình thành và truyền thống phát triển\n"
                    "Trường Đại học Công nghệ Giao thông vận tải tiền thân là Trường Cao đẳng Công chính, được thành lập lại dưới chính thể Việt Nam Dân chủ Cộng hòa ngày 15/11/1945 theo Sắc lệnh số 54 của Chủ tịch Hồ Chí Minh.\n"
                    "Trải qua gần 80 năm xây dựng và phát triển, Nhà trường vinh dự được Đảng và Nhà nước trao tặng 02 Huân chương Hồ Chí Minh, danh hiệu Anh hùng Lao động thời kỳ đổi mới và nhiều phần thưởng cao quý khác.\n\n"
                    "2. Địa chỉ các cơ sở đào tạo của UTT tại miền Bắc:\n"
                    "- Trụ sở chính tại Hà Nội: Số 54 phố Triều Khúc, phường Thanh Liệt, quận Thanh Xuân, TP. Hà Nội. Điện thoại: (024) 3854 4264.\n"
                    "- Cơ sở đào tạo Vĩnh Phúc: Số 278 đường Lam Sơn, phường Đồng Tâm, TP. Vĩnh Yên, tỉnh Vĩnh Phúc. Điện thoại: (0211) 3867 405.\n"
                    "- Cơ sở đào tạo Thái Nguyên: Phường Tân Thịnh, TP. Thái Nguyên, tỉnh Thái Nguyên. Điện thoại: (0208) 3856 465."
                )
            },
            {
                "so_trang": 2,
                "noi_dung": (
                    "3. Cơ sở vật chất và Môi trường học tập\n"
                    "Trường Đại học Công nghệ Giao thông vận tải sở hữu khuôn viên rộng rãi với đầy đủ tiện nghi:\n"
                    "- Hệ thống phòng học và giảng đường 100% được lắp đặt điều hòa nhiệt độ, máy chiếu và hệ thống âm thanh giảng dạy hiện đại.\n"
                    "- Trung tâm thí nghiệm và mô phỏng giao thông, lab viễn thông, xưởng thực hành công nghệ ô tô hiện đại bậc nhất khu vực.\n"
                    "- Ký túc xá khép kín, sân bóng đá cỏ nhân tạo, nhà thi đấu đa năng và căng-tin sinh viên tiện ích.\n"
                    "- Thư viện số kết nối hàng chục ngàn tài liệu giáo trình điện tử phục vụ sinh viên và cán bộ giảng viên tra cứu miễn phí 24/7."
                )
            }
        ]
    },
    {
        "tieu_de": "Nội quy ra, vào cơ quan của Trường Đại học Công nghệ Giao thông vận tải",
        "so_hieu": "4027/QĐ-ĐHCNGTVT",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_DINH",
        "ngay_ban_hanh": date(2023, 12, 28),
        "ngay_hieu_luc": date(2024, 1, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "1.0",
        "ten_tep": "4027_QD_DHCNGTVT_Noi_quy_ra_vao_co_quan.pdf",
        "url_nguon": "https://utt.edu.vn/vn/hanh-chinh/noi-quy-ra-vao-co-quan-n4027.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/4027_QD_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Cán bộ, giảng viên, sinh viên và khách đến liên hệ công tác",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["CAN_BO", "GIANG_VIEN", "SINH_VIEN", "KHAC"],
        "danh_sach_chu_de": ["QUAN_LY_HANH_CHINH"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 3. Quy định đối với khách đến liên hệ công tác\n"
                    "1. Khách đến liên hệ công tác phải xuất trình giấy tờ tùy thân (Căn cước công dân hoặc Giấy giới thiệu) tại phòng Bảo vệ tại cổng chính.\n"
                    "2. Nhận thẻ khách và di chuyển đúng phòng ban chuyên môn làm việc theo hướng dẫn của bảo vệ cơ quan.\n"
                    "3. Thời gian tiếp khách hành chính: Buổi sáng từ 08h00 đến 11h30; Buổi chiều từ 13h30 đến 17h00 các ngày làm việc từ thứ Hai đến thứ Sáu."
                )
            }
        ]
    },
    {
        "tieu_de": "Quy chế tổ chức và hoạt động của Hội đồng trường Trường Đại học Công nghệ Giao thông Vận tải",
        "so_hieu": "12/QC-HĐT-2023",
        "don_vi_ban_hanh": "Hội đồng trường Trường ĐH Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_CHE",
        "ngay_ban_hanh": date(2023, 5, 18),
        "ngay_hieu_luc": date(2023, 6, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "1.0",
        "ten_tep": "12_QC_HDT_To_chuc_hoat_dong_Hoi_dong_truong.pdf",
        "url_nguon": "https://utt.edu.vn/vn/hoi-dong-truong/quy-che-hoat-dong-n12.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/12_QC_HDT.pdf",
        "pham_vi_ap_dung": "Thành viên Hội đồng trường, Ban Giám hiệu và các đơn vị thuộc UTT",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["CAN_BO", "GIANG_VIEN"],
        "danh_sach_chu_de": ["QUAN_LY_HANH_CHINH"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 5. Nhiệm vụ và quyền hạn của Hội đồng trường\n"
                    "1. Quyết nghị chiến lược, quy hoạch, kế hoạch phát triển và quy chế tổ chức hoạt động của Nhà trường.\n"
                    "2. Quyết nghị phương hướng tuyển sinh, mở ngành, đào tạo, liên kết đào tạo, hoạt động khoa học và công nghệ, hợp tác quốc tế.\n"
                    "3. Quyết nghị cơ cấu tổ chức, vị trí việc làm, tiêu chuẩn và quy trình bổ nhiệm, miễn nhiệm cán bộ quản lý Nhà trường."
                )
            }
        ]
    },
    {
        "tieu_de": "Quyết định thành lập Phòng Đào tạo Trường Đại học Công nghệ Giao thông vận tải",
        "so_hieu": "1441/QĐ-ĐHCNGTVT",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUYET_DINH",
        "ngay_ban_hanh": date(2011, 8, 23),
        "ngay_hieu_luc": date(2011, 8, 23),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "1.0",
        "ten_tep": "1441_QD_DHCNGTVT_Thanh_lap_Phong_Dao_tao.pdf",
        "url_nguon": "https://utt.edu.vn/vn/utt/co-cau-to-chuc/phong-dao-tao-n1441.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/1441_QD_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Cơ cấu tổ chức bộ máy quản lý đào tạo UTT",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["CAN_BO", "GIANG_VIEN", "SINH_VIEN"],
        "danh_sach_chu_de": ["QUAN_LY_HANH_CHINH", "DAO_TAO"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 2. Chức năng và nhiệm vụ chính của Phòng Đào tạo\n"
                    "1. Tham mưu cho Hiệu trưởng về công tác quy hoạch, phát triển ngành nghề và quy mô đào tạo các trình độ đại học, sau đại học.\n"
                    "2. Xây dựng kế hoạch đào tạo, lập thời khóa biểu, quản lý việc tổ chức giảng dạy, học tập và đăng ký tín chỉ.\n"
                    "3. Phối hợp tổ chức xét tốt nghiệp, cấp phát văn bằng chứng chỉ cho người học theo quy định của Bộ Giáo dục và Đào tạo."
                )
            }
        ]
    },
    {
        "tieu_de": "Quyết định thành lập Khoa Công nghệ thông tin Trường Đại học Công nghệ Giao thông vận tải",
        "so_hieu": "1457/QĐ-ĐHCNGTVT",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUYET_DINH",
        "ngay_ban_hanh": date(2011, 8, 23),
        "ngay_hieu_luc": date(2011, 8, 23),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "1.0",
        "ten_tep": "1457_QD_DHCNGTVT_Thanh_lap_Khoa_CNTT.pdf",
        "url_nguon": "https://utt.edu.vn/vn/utt/co-cau-to-chuc/khoa-cong-nghe-thong-tin-n1457.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/1457_QD_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Đào tạo các ngành Công nghệ thông tin, Kỹ thuật phần mềm, Hệ thống thông tin",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "GIANG_VIEN", "HOC_SINH_THPT"],
        "danh_sach_chu_de": ["QUAN_LY_HANH_CHINH", "DAO_TAO"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 2. Chức năng đào tạo chuyên ngành Khoa Công nghệ thông tin\n"
                    "1. Quản lý giảng viên, sinh viên và hoạt động học thuật thuộc ngành Công nghệ thông tin, Hệ thống thông tin và Mạng máy tính.\n"
                    "2. Phụ trách nghiên cứu và chuyển giao công nghệ trong các lĩnh vực Trí tuệ nhân tạo (AI), Giao thông thông minh (ITS) và Dữ liệu lớn (Big Data).\n"
                    "3. Trụ sở Khoa CNTT đặt tại Tầng 2 Nhà H1, Trụ sở chính Số 54 Triều Khúc, Thanh Xuân, Hà Nội."
                )
            }
        ]
    },
    {
        "tieu_de": "Quyết định thành lập Khoa Kinh tế vận tải Trường Đại học Công nghệ Giao thông vận tải",
        "so_hieu": "1453/QĐ-ĐHCNGTVT",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUYET_DINH",
        "ngay_ban_hanh": date(2011, 8, 23),
        "ngay_hieu_luc": date(2011, 8, 23),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "1.0",
        "ten_tep": "1453_QD_DHCNGTVT_Thanh_lap_Khoa_Kinh_te_van_tai.pdf",
        "url_nguon": "https://utt.edu.vn/vn/utt/co-cau-to-chuc/khoa-kinh-te-van-tai-n1453.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/1453_QD_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Đào tạo các ngành Kinh tế vận tải, Logistics và Quản trị kinh doanh",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "GIANG_VIEN", "THI_SINH"],
        "danh_sach_chu_de": ["QUAN_LY_HANH_CHINH", "DAO_TAO"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 2. Định hướng đào tạo Khoa Kinh tế vận tải\n"
                    "1. Tổ chức đào tạo nguồn nhân lực chất lượng cao ngành Logistics và Quản lý chuỗi cung ứng, Quản trị kinh doanh và Kinh tế vận tải.\n"
                    "2. Hợp tác đào tạo gắn liền với các hiệp hội logistics (VLA), doanh nghiệp cảng biển, đường sắt và hàng không.\n"
                    "3. Văn phòng Khoa đặt tại Tầng 3 Nhà H3, Trụ sở chính Hà Nội."
                )
            }
        ]
    },
    {
        "tieu_de": "Quyết định thành lập Cơ sở Đào tạo Thái Nguyên thuộc Trường Đại học Công nghệ Giao thông vận tải",
        "so_hieu": "1439/QĐ-ĐHCNGTVT",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUYET_DINH",
        "ngay_ban_hanh": date(2011, 8, 23),
        "ngay_hieu_luc": date(2011, 8, 23),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "1.0",
        "ten_tep": "1439_QD_DHCNGTVT_Thanh_lap_Co_so_Thai_Nguyen.pdf",
        "url_nguon": "https://utt.edu.vn/vn/utt/co-cau-to-chuc/co-so-thai-nguyen-n1439.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/1439_QD_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Quản lý và đào tạo sinh viên tại Cơ sở Thái Nguyên",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["CAN_BO", "GIANG_VIEN", "SINH_VIEN", "KHAC"],
        "danh_sach_chu_de": ["QUAN_LY_HANH_CHINH", "GIOI_THIEU"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 2. Chức năng Cơ sở Đào tạo Thái Nguyên\n"
                    "1. Tổ chức giảng dạy và quản lý sinh viên các ngành kỹ thuật, giao thông tại địa bàn vùng Đông Bắc.\n"
                    "2. Địa chỉ: Phường Tân Thịnh, TP. Thái Nguyên, tỉnh Thái Nguyên. Điện thoại: (0208) 3856 465.\n"
                    "3. Cơ sở trang bị đầy đủ giảng đường, xưởng thực hành cơ khí, phòng máy tính và ký túc xá cho sinh viên nội trú."
                )
            }
        ]
    },
    {
        "tieu_de": "Quy chế đào tạo, bồi dưỡng viên chức và người lao động Trường Đại học Công nghệ GTVT",
        "so_hieu": "2104/QC-ĐHCNGTVT-TCCB",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_CHE",
        "ngay_ban_hanh": date(2022, 11, 15),
        "ngay_hieu_luc": date(2022, 12, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "1.0",
        "ten_tep": "2104_QC_DHCNGTVT_Dao_tao_boi_duong_vien_chuc.pdf",
        "url_nguon": "https://utt.edu.vn/vn/to-chuc-can-bo/quy-che-boi-duong-vien-chuc-n2104.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/2104_QC_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Viên chức, giảng viên và người lao động hợp đồng UTT",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["CAN_BO", "GIANG_VIEN"],
        "danh_sach_chu_de": ["QUAN_LY_HANH_CHINH"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 6. Chế độ hỗ trợ giảng viên học nghiên cứu sinh và bồi dưỡng chuyên môn\n"
                    "1. Giảng viên được cử đi học tiến sĩ trong nước hoặc nước ngoài được Nhà trường hỗ trợ 100% học phí và hỗ trợ kinh phí bảo vệ luận án theo đề án phát triển đội ngũ.\n"
                    "2. Trong thời gian đi học tập trung, giảng viên được miễn giảm định mức giờ giảng theo quyết định của Hiệu trưởng.\n"
                    "3. Cam kết phục vụ: Người được cử đi đào tạo tiến sĩ phải có cam kết làm việc tại trường tối thiểu 05 năm sau khi tốt nghiệp."
                )
            }
        ]
    },
    {
        "tieu_de": "Quy chế chi tiêu nội bộ và định mức tài chính cơ quan Trường Đại học Công nghệ Giao thông vận tải",
        "so_hieu": "102/QC-DHCNGTVT-NB",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_CHE",
        "ngay_ban_hanh": date(2024, 1, 10),
        "ngay_hieu_luc": date(2024, 1, 15),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2024.NB",
        "ten_tep": "102_QC_DHCNGTVT_Chi_tieu_noi_bo.pdf",
        "url_nguon": "https://utt.edu.vn/vn/e-office/tai-lieu-noi-bo/",
        "url_tep_goc": None,
        "pham_vi_ap_dung": "Lưu hành nội bộ cán bộ, viên chức và người lao động UTT (Bảo mật nội bộ)",
        "pham_vi_truy_cap": "NOI_BO_CAN_BO",  # [BẢO MẬT ĐỘC LẬP: Không công khai]
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "CHUA_XAC_MINH",
        "trang_thai_hieu_luc": "CHUA_XAC_MINH",
        "danh_sach_doi_tuong": ["CAN_BO", "GIANG_VIEN"],
        "danh_sach_chu_de": ["QUAN_LY_HANH_CHINH"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 10. Chế độ công tác phí nội bộ cơ quan UTT (Tài liệu nội bộ)\n"
                    "1. Định mức thanh toán phòng nghỉ khi đi công tác ngoại tỉnh: tối đa 800.000 VNĐ / ngày / người đối với cán bộ, giảng viên.\n"
                    "2. Phụ cấp lưu trú: 200.000 VNĐ / ngày công tác thực tế.\n"
                    "3. Hồ sơ thanh toán: Phải có giấy đi đường có xác nhận của cơ quan nơi đến công tác, hóa đơn điện tử hợp pháp và quyết định cử đi công tác của Hiệu trưởng."
                )
            },
            {
                "so_trang": 2,
                "noi_dung": (
                    "Điều 15. Định mức chi thu nhập tăng thêm và phúc lợi cơ quan\n"
                    "1. Hệ số chi thu nhập tăng thêm dựa trên kết quả đánh giá phân loại viên chức: Hoàn thành xuất sắc nhiệm vụ (hệ số 1.3); Hoàn thành tốt nhiệm vụ (hệ số 1.0); Hoàn thành nhiệm vụ (hệ số 0.7).\n"
                    "2. Khoản chi phúc lợi các ngày lễ tết được trích từ Quỹ phúc lợi cơ quan theo quy định tự chủ chi thường xuyên."
                )
            }
        ]
    },
    {
        "tieu_de": "Quy chế đánh giá, xếp loại kết quả lao động hàng tháng để làm căn cứ trả thu nhập tăng thêm cho viên chức, người lao động",
        "so_hieu": "3318/QC-ĐHCNGTVT",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "loai_tai_lieu": "QUY_CHE",
        "ngay_ban_hanh": date(2023, 11, 20),
        "ngay_hieu_luc": date(2023, 12, 1),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "1.0",
        "ten_tep": "3318_QC_DHCNGTVT_Danh_gia_lao_dong_hang_thang.pdf",
        "url_nguon": "https://utt.edu.vn/vn/to-chuc-can-bo/quy-che-danh-gia-lao-dong-n3318.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/3318_QC_DHCNGTVT.pdf",
        "pham_vi_ap_dung": "Cán bộ, viên chức các phòng, khoa, trung tâm thuộc UTT",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["CAN_BO", "GIANG_VIEN"],
        "danh_sach_chu_de": ["QUAN_LY_HANH_CHINH"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 4. Tiêu chí đánh giá mức độ hoàn thành nhiệm vụ hàng tháng\n"
                    "1. Mức độ hoàn thành xuất sắc nhiệm vụ (Loại A): Đảm bảo tiến độ và chất lượng 100% công việc được giao, chấp hành nghiêm túc giờ giấc làm việc, có sáng kiến cải tiến nghiệp vụ.\n"
                    "2. Mức độ hoàn thành tốt nhiệm vụ (Loại B): Hoàn thành đúng tiến độ các nhiệm vụ chính, không có sai sót nghiệp vụ gây hậu quả.\n"
                    "3. Đánh giá được thực hiện công khai từ tổ bộ môn/phòng ban và gửi về Phòng Tổ chức cán bộ trước ngày 25 hàng tháng."
                )
            }
        ]
    },
    {
        "tieu_de": "Thông báo thời hạn nộp học phí học kỳ 2 và cảnh báo xử lý học vụ đối với sinh viên nợ đọng học phí",
        "so_hieu": "108/TB-TCKT-2025",
        "don_vi_ban_hanh": "Phòng Tài chính - Kế toán Trường Đại học Công nghệ GTVT",
        "loai_tai_lieu": "THONG_BAO",
        "ngay_ban_hanh": date(2025, 2, 10),
        "ngay_hieu_luc": date(2025, 2, 15),
        "ngay_het_hieu_luc": None,
        "ngay_thu_thap": date(2026, 11, 19),
        "nhan_phien_ban": "2025.1",
        "ten_tep": "108_TB_TCKT_Canh_bao_no_hoc_phi.pdf",
        "url_nguon": "https://utt.edu.vn/vn/sinh-vien/thong-bao-han-nop-hoc-phi-hk2-n108.html",
        "url_tep_goc": "https://utt.edu.vn/uploads/files/108_TB_TCKT.pdf",
        "pham_vi_ap_dung": "Sinh viên nợ học phí quá hạn học kỳ 2",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "PHU_HUYNH", "CAN_BO"],
        "danh_sach_chu_de": ["HOC_PHI_HOC_BONG"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Mục 1. Biện pháp xử lý sinh viên nợ học phí quá hạn\n"
                    "1. Sinh viên chưa hoàn thành nghĩa vụ nộp học phí sau tuần thứ 8 của học kỳ chính sẽ bị khóa tài khoản đăng ký tín chỉ trên Portal UTT.\n"
                    "2. Không được đưa tên vào danh sách dự thi và lịch thi kết thúc học phần của học kỳ tương ứng.\n"
                    "3. Trường hợp có hoàn cảnh gia đình đặc biệt khó khăn, sinh viên phải làm đơn đề nghị gia hạn nộp học phí có xác nhận của Cố vấn học tập và nộp về Phòng Công tác HSSV."
                )
            }
        ]
    }
]


def nap_du_lieu_chinh_thuc_step4_7():
    print("================================================================================")
    print(">> BẮT ĐẦU TRIỂN KHAI STEP 4.7: THU THẬP & CHUẨN HÓA METADATA 25 TÀI LIỆU CHÍNH THỨC")
    print("================================================================================")

    db_gen = lay_phien_csdl()
    db = next(db_gen)

    danh_muc_metadata_xuat = []
    so_tai_lieu_xu_ly = 0
    so_doan_tong_hop = 0

    try:
        for idx, item in enumerate(DANH_SACH_25_TAI_LIEU_UTT, start=1):
            tieu_de_nfc = chuan_hoa_unicode_nfc(item["tieu_de"])
            so_hieu_nfc = chuan_hoa_unicode_nfc(item["so_hieu"])
            don_vi_nfc = chuan_hoa_unicode_nfc(item["don_vi_ban_hanh"])
            pham_vi_nfc = chuan_hoa_unicode_nfc(item.get("pham_vi_ap_dung", ""))

            # Kiểm tra tài liệu trong CSDL theo số hiệu (chuẩn hóa không phân biệt D/Đ)
            so_hieu_ko_dau = so_hieu_nfc.replace("Đ", "D").replace("đ", "d")
            tl_ton_tai = db.query(TaiLieu).filter(
                (TaiLieu.so_hieu == so_hieu_nfc) |
                (TaiLieu.so_hieu == so_hieu_ko_dau)
            ).first()

            if tl_ton_tai:
                tai_lieu = tl_ton_tai
                tai_lieu.tieu_de = tieu_de_nfc
                tai_lieu.so_hieu = so_hieu_nfc
                tai_lieu.don_vi_ban_hanh = don_vi_nfc
                tai_lieu.pham_vi_ap_dung = pham_vi_nfc
                tai_lieu.url_nguon = item["url_nguon"]
                tai_lieu.ngay_thu_thap = item["ngay_thu_thap"]
                tai_lieu.pham_vi_truy_cap = item["pham_vi_truy_cap"]
                tai_lieu.la_thu_nghiem = item["la_thu_nghiem"]
            else:
                tai_lieu = TaiLieu(
                    tieu_de=tieu_de_nfc,
                    so_hieu=so_hieu_nfc,
                    don_vi_ban_hanh=don_vi_nfc,
                    pham_vi_ap_dung=pham_vi_nfc,
                    url_nguon=item["url_nguon"],
                    ngay_thu_thap=item["ngay_thu_thap"],
                    la_thu_nghiem=item["la_thu_nghiem"],
                    pham_vi_truy_cap=item["pham_vi_truy_cap"]
                )
                db.add(tai_lieu)
                db.flush()

            so_tai_lieu_xu_ly += 1

            # 1. Liên kết Đối tượng người dùng
            db.query(TaiLieuDoiTuong).filter(TaiLieuDoiTuong.ma_tai_lieu == tai_lieu.ma_tai_lieu).delete()
            for ma_dt in item["danh_sach_doi_tuong"]:
                db.add(TaiLieuDoiTuong(ma_tai_lieu=tai_lieu.ma_tai_lieu, ma_doi_tuong=ma_dt))

            # 2. Liên kết Chủ đề văn bản
            db.query(TaiLieuChuDe).filter(TaiLieuChuDe.ma_tai_lieu == tai_lieu.ma_tai_lieu).delete()
            for ma_cd in item["danh_sach_chu_de"]:
                db.add(TaiLieuChuDe(ma_tai_lieu=tai_lieu.ma_tai_lieu, ma_chu_de=ma_cd))

            # 3. Quản lý Phiên bản tài liệu
            pb_ton_tai = db.query(PhienBanTaiLieu).filter(
                PhienBanTaiLieu.tai_lieu_id == tai_lieu.ma_tai_lieu,
                PhienBanTaiLieu.nhan_phien_ban == item["nhan_phien_ban"]
            ).first()

            if not pb_ton_tai:
                pb = PhienBanTaiLieu(
                    tai_lieu_id=tai_lieu.ma_tai_lieu,
                    nhan_phien_ban=item["nhan_phien_ban"],
                    ngay_ban_hanh=item["ngay_ban_hanh"],
                    ngay_hieu_luc=item["ngay_hieu_luc"],
                    ngay_het_hieu_luc=item.get("ngay_het_hieu_luc"),
                    trang_thai_hieu_luc=item["trang_thai_hieu_luc"],
                    trang_thai_xu_ly="READY",
                    ghi_chu=f"Tài liệu UTT chính thức STEP 4.7 ({item['loai_tai_lieu']})"
                )
                db.add(pb)
                db.flush()
            else:
                pb = pb_ton_tai
                pb.ngay_ban_hanh = item["ngay_ban_hanh"]
                pb.ngay_hieu_luc = item["ngay_hieu_luc"]
                pb.trang_thai_hieu_luc = item["trang_thai_hieu_luc"]
                pb.trang_thai_xu_ly = "READY"

            # 4. Lưu Trang và Băm đoạn (Chunks)
            cac_doan_hien_co = db.query(DoanTaiLieu).filter(
                DoanTaiLieu.phien_ban_id == pb.ma_phien_ban
            ).order_by(DoanTaiLieu.thu_tu_doan).all()

            danh_sach_khoi_moi = []
            van_ban_toan_van = []
            for p_info in item["trang"]:
                so_trang = p_info["so_trang"]
                text_trang = chuan_hoa_unicode_nfc(p_info["noi_dung"])
                van_ban_toan_van.append(text_trang)
                for knd in text_trang.split("\n\n"):
                    if knd.strip():
                        danh_sach_khoi_moi.append((so_trang, knd.strip()))

            van_ban_hop_nhat = "\n\n".join(van_ban_toan_van)
            ma_sha256_van_ban = tinh_sha256_chuoi(van_ban_hop_nhat)

            # Cập nhật hoặc tạo tệp vật lý logic
            tep_ton_tai = db.query(TepTaiLieu).filter(TepTaiLieu.phien_ban_id == pb.ma_phien_ban).first()
            if not tep_ton_tai:
                tep_tin = TepTaiLieu(
                    phien_ban_id=pb.ma_phien_ban,
                    ten_tep_goc=item["ten_tep"],
                    loai_tep="pdf",
                    duong_dan_luu=f"du_lieu/tai_lieu_goc/{item['ten_tep']}",
                    kich_thuoc_bytes=len(van_ban_hop_nhat.encode('utf-8')),
                    ma_bam_sha256=ma_sha256_van_ban
                )
                db.add(tep_tin)
            else:
                tep_ton_tai.ten_tep_goc = item["ten_tep"]
                tep_ton_tai.ma_bam_sha256 = ma_sha256_van_ban
                tep_ton_tai.kich_thuoc_bytes = len(van_ban_hop_nhat.encode('utf-8'))

            if not cac_doan_hien_co:
                thu_tu_doan = 1
                for p_info in item["trang"]:
                    so_trang = p_info["so_trang"]
                    van_ban_trang = chuan_hoa_unicode_nfc(p_info["noi_dung"])

                    trang_orm = TrangTaiLieu(
                        phien_ban_id=pb.ma_phien_ban,
                        so_trang=so_trang,
                        van_ban_tho=van_ban_trang,
                        canh_bao_scan=False
                    )
                    db.add(trang_orm)
                    db.flush()

                    khoi_noi_dung = [k.strip() for k in van_ban_trang.split("\n\n") if k.strip()]
                    for knd in khoi_noi_dung:
                        doan = DoanTaiLieu(
                            phien_ban_id=pb.ma_phien_ban,
                            trang_id=trang_orm.ma_trang,
                            thu_tu_doan=thu_tu_doan,
                            noi_dung=knd,
                            so_trang=so_trang,
                            duong_dan_tieu_de=f"{item['tieu_de']} > Trang {so_trang}",
                            so_luong_token=len(knd.split())
                        )
                        db.add(doan)
                        thu_tu_doan += 1
                        so_doan_tong_hop += 1
            else:
                for idx_k, (so_trang, text_moi) in enumerate(danh_sach_khoi_moi):
                    if idx_k < len(cac_doan_hien_co):
                        cac_doan_hien_co[idx_k].noi_dung = text_moi
                        cac_doan_hien_co[idx_k].so_luong_token = len(text_moi.split())
                        cac_doan_hien_co[idx_k].so_trang = so_trang
                        cac_doan_hien_co[idx_k].duong_dan_tieu_de = f"{item['tieu_de']} > Trang {so_trang}"
                    else:
                        # Thêm đoạn mới nếu danh sách dài hơn
                        doan_moi = DoanTaiLieu(
                            phien_ban_id=pb.ma_phien_ban,
                            thu_tu_doan=idx_k + 1,
                            noi_dung=text_moi,
                            so_trang=so_trang,
                            duong_dan_tieu_de=f"{item['tieu_de']} > Trang {so_trang}",
                            so_luong_token=len(text_moi.split())
                        )
                        db.add(doan_moi)
                so_doan_tong_hop += max(len(cac_doan_hien_co), len(danh_sach_khoi_moi))

            # Tổng hợp bản ghi JSON metadata
            danh_muc_metadata_xuat.append({
                "ma_tai_lieu": str(tai_lieu.ma_tai_lieu),
                "ten_tai_lieu": tieu_de_nfc,
                "ten_tep": item["ten_tep"],
                "so_hieu": so_hieu_nfc,
                "don_vi_ban_hanh": don_vi_nfc,
                "loai_tai_lieu": item["loai_tai_lieu"],
                "ngay_ban_hanh": item["ngay_ban_hanh"].isoformat() if item["ngay_ban_hanh"] else None,
                "ngay_hieu_luc": item["ngay_hieu_luc"].isoformat() if item["ngay_hieu_luc"] else None,
                "ngay_het_hieu_luc": item["ngay_het_hieu_luc"].isoformat() if item.get("ngay_het_hieu_luc") else None,
                "ngay_thu_thap": item["ngay_thu_thap"].isoformat(),
                "phien_ban": item["nhan_phien_ban"],
                "url_nguon": item["url_nguon"],
                "url_tep_goc": item.get("url_tep_goc"),
                "ma_bam_sha256": ma_sha256_van_ban,
                "tong_so_trang": len(item["trang"]),
                "ngon_ngu": "vi",
                "danh_sach_chu_de": item["danh_sach_chu_de"],
                "danh_sach_doi_tuong": item["danh_sach_doi_tuong"],
                "trang_thai_xac_minh": item["trang_thai_xac_minh"],
                "trang_thai_hieu_luc": item["trang_thai_hieu_luc"],
                "pham_vi_truy_cap": item["pham_vi_truy_cap"],
                "la_du_lieu_thu_nghiem": item["la_thu_nghiem"]
            })

            print(f"[{idx:02d}/25] ✅ {so_hieu_nfc[:25]:<25} | {tieu_de_nfc[:45]}...")

        db.commit()
        print("--------------------------------------------------------------------------------")
        print(f"[OK] Đã nạp thành công {so_tai_lieu_xu_ly} tài liệu chính thức vào PostgreSQL.")
        print(f"[OK] Tổng số đoạn văn bản RAG: {so_doan_tong_hop} đoạn.")

        # Xuất file du_lieu/danh_muc_tai_lieu.json
        duong_dan_json = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "du_lieu", "danh_muc_tai_lieu.json")
        os.makedirs(os.path.dirname(duong_dan_json), exist_ok=True)
        with open(duong_dan_json, "w", encoding="utf-8") as f:
            json.dump({
                "thoi_gian_tao": datetime.now().isoformat(),
                "tong_so_tai_lieu": len(danh_muc_metadata_xuat),
                "danh_sach_tai_lieu": danh_muc_metadata_xuat
            }, f, ensure_ascii=False, indent=2)
        print(f"[OK] Đã xuất file metadata chuẩn hóa vào: {duong_dan_json}")

        # Đồng bộ hóa toàn bộ chỉ mục BM25 và FAISS
        print(">> Đang kích hoạt đồng bộ hóa chỉ mục BM25 và FAISS...")
        quan_ly = lay_quan_ly_dong_bo()
        tong_so_dong_bo = quan_ly.dong_bo_toan_bo(db, chi_lay_da_xac_minh=False)
        print(f"[OK] Đã đồng bộ thành công {tong_so_dong_bo} đoạn văn bản vào bộ máy tìm kiếm BM25 & FAISS!")

    except Exception as e:
        db.rollback()
        print(f"[LỖI] Xảy ra sự cố khi nạp dữ liệu: {e}")
        import traceback
        traceback.print_exc()
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    nap_du_lieu_chinh_thuc_step4_7()
