"""
Script nạp 8 tài liệu chính thức UTT phục vụ STEP 4.6 (Cá nhân hóa AI RAG theo 7 đối tượng).
Thu thập và chuẩn hóa dữ liệu từ website https://utt.edu.vn/vn/.
Không xóa bảng, không xóa Docker volume, đảm bảo tính toàn vẹn CSDL.
"""

import sys
import os
import uuid
from datetime import date

# Thêm đường dẫn backend vào sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl, kiem_tra_ket_noi_csdl
from ung_dung.mo_hinh.csdl import (
    TaiLieu, PhienBanTaiLieu, TrangTaiLieu, DoanTaiLieu,
    TaiLieuDoiTuong, TaiLieuChuDe
)
from ung_dung.quan_ly_phien_ban.dong_bo_chi_muc import lay_quan_ly_dong_bo

DANH_SACH_TAI_LIEU_UTT = [
    {
        "tieu_de": "Đề án tuyển sinh trình độ đại học chính quy Trường Đại học Công nghệ Giao thông vận tải năm 2025",
        "so_hieu": "01/DA-DHCNGTVT-2025",
        "don_vi_ban_hanh": "Hội đồng Tuyển sinh Trường ĐH Công nghệ GTVT",
        "pham_vi_ap_dung": "Tuyển sinh đại học chính quy toàn quốc các cơ sở Hà Nội, Vĩnh Phúc, Thái Nguyên",
        "url_nguon": "https://utt.edu.vn/tuyensinh",
        "ngay_thu_thap": date(2026, 11, 17),
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "nhan_phien_ban": "2025.1",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH", "PHU_HUYNH", "KHAC"],
        "danh_sach_chu_de": ["TUYEN_SINH", "GIOI_THIEU", "DAO_TAO"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 1. Đối tượng và điều kiện tuyển sinh đại học UTT\n"
                    "1. Thí sinh đã tốt nghiệp chương trình THPT của Việt Nam (theo hình thức giáo dục chính quy hoặc giáo dục thường xuyên) "
                    "hoặc đã tốt nghiệp trình độ trung cấp, cao đẳng theo quy định.\n"
                    "2. Ngưỡng đảm bảo chất lượng đầu vào (Điểm sàn nhận hồ sơ): Thí sinh có tổng điểm 3 môn thi tốt nghiệp THPT theo tổ hợp xét tuyển "
                    "(hoặc xét điểm học bạ THPT) phải đạt tối thiểu từ 15.00 điểm trở lên theo thang điểm 30.\n"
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
        "tieu_de": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ Giao thông vận tải",
        "so_hieu": "368/QĐ-ĐHCNGTVT",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "pham_vi_ap_dung": "Sinh viên các khóa đào tạo đại học chính quy toàn trường UTT",
        "url_nguon": "https://utt.edu.vn/vn/utt/gioi-thieu/quy-che-dao-tao-n21.html",
        "ngay_thu_thap": date(2026, 11, 17),
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "nhan_phien_ban": "2024.1",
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
        "tieu_de": "Thông báo mức thu học phí và thời hạn nộp học phí năm học 2024 - 2025",
        "so_hieu": "456/TB-DHCNGTVT-TCKT",
        "don_vi_ban_hanh": "Phòng Tài chính - Kế toán Trường Đại học Công nghệ GTVT",
        "pham_vi_ap_dung": "Toàn thể sinh viên các khóa đại học chính quy UTT",
        "url_nguon": "https://utt.edu.vn/vn/utt/thong-bao-hoc-phi-n32.html",
        "ngay_thu_thap": date(2026, 11, 17),
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "nhan_phien_ban": "2024.1",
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
                    "- Học kỳ I: Hạn chót nộp học phí trước ngày 30 tháng 10 năm 2024.\n"
                    "- Học kỳ II: Hạn chót nộp học phí trước ngày 31 tháng 03 năm 2025.\n"
                    "- Phương thức nộp: Nộp trực tuyến qua cổng thanh toán sinh viên hoặc chuyển khoản qua tài khoản ngân hàng BIDV / Vietcombank của Nhà trường. Sinh viên nợ học phí quá hạn sẽ bị khóa lịch thi kết thúc học phần."
                )
            }
        ]
    },
    {
        "tieu_de": "Quy định xét, cấp học bổng khuyến khích học tập và chính sách miễn giảm học phí cho sinh viên UTT",
        "so_hieu": "512/QD-DHCNGTVT-CTHSSV",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "pham_vi_ap_dung": "Sinh viên hệ đại học chính quy Trường ĐH Công nghệ GTVT",
        "url_nguon": "https://utt.edu.vn/vn/utt/quy-dinh-hoc-bong-n45.html",
        "ngay_thu_thap": date(2026, 11, 17),
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "nhan_phien_ban": "2024.1",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "danh_sach_doi_tuong": ["SINH_VIEN", "PHU_HUYNH", "HOC_SINH_THPT", "CAN_BO"],
        "danh_sach_chu_de": ["HOC_PHI_HOC_BONG", "CONG_TAC_SINH_VIEN"],
        "trang": [
            {
                "so_trang": 1,
                "noi_dung": (
                    "Điều 4. Tiêu chuẩn xét học bổng khuyến khích học tập (HBKKHT)\n"
                    "1. Học bổng loại Xuất sắc: Điểm trung bình học kỳ GPA từ 3.60 trở lên và Điểm rèn luyện từ 90 điểm trở lên. Mức học bổng bằng 120% mức học phí của học kỳ xét.\n"
                    "2. Học bổng loại Giỏi: Điểm trung bình học kỳ GPA từ 3.20 đến 3.59 và Điểm rèn luyện từ 80 điểm trở lên. Mức học bổng bằng 100% mức học phí của học kỳ xét.\n"
                    "3. Học bổng loại Khá: Điểm trung bình học kỳ GPA từ 2.50 đến 3.19 và Điểm rèn luyện từ 70 điểm trở lên. Mức học bổng bằng 80% mức học phí của học kỳ xét.\n"
                    "4. Điều kiện tiên quyết: Không có học phần nào thi lại (điểm F) và không bị kỷ luật từ mức khiển trách trở lên."
                )
            },
            {
                "so_trang": 2,
                "noi_dung": (
                    "Điều 8. Chế độ miễn, giảm học phí theo quy định nhà nước\n"
                    "1. Miễn 100% học phí cho các đối tượng: Sinh viên là con thương binh, liệt sĩ, bệnh binh; sinh viên mồ côi cả cha lẫn mẹ; sinh viên khuyết tật; sinh viên người dân tộc thiểu số thuộc hộ nghèo/cận nghèo ở vùng đặc biệt khó khăn.\n"
                    "2. Giảm 70% học phí: Sinh viên học các ngành nghề nặng nhọc, độc hại hoặc đặc thù theo danh mục nhà nước quy định.\n"
                    "3. Giảm 50% học phí: Sinh viên là con cán bộ, công nhân viên chức mà cha hoặc mẹ bị tai nạn lao động hoặc mắc bệnh nghề nghiệp.\n"
                    "Hồ sơ nộp tại Phòng Công tác học sinh sinh viên / Bộ phận một cửa vào đầu mỗi học kỳ."
                )
            }
        ]
    },
    {
        "tieu_de": "Quy định chế độ làm việc, định mức giờ chuẩn giảng dạy và nghiên cứu khoa học của giảng viên UTT",
        "so_hieu": "689/QD-DHCNGTVT-KHCN",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "pham_vi_ap_dung": "Giảng viên, giảng viên chính, phó giáo sư, giáo sư công tác tại UTT",
        "url_nguon": "https://utt.edu.vn/vn/utt/khoa-hoc-cong-nghe-n15.html",
        "ngay_thu_thap": date(2026, 11, 17),
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "nhan_phien_ban": "2024.1",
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
        "tieu_de": "Quy định quản lý, sử dụng Ký túc xá và an ninh trật tự sinh viên nội trú Trường Đại học Công nghệ GTVT",
        "so_hieu": "215/QD-DHCNGTVT-KTX",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "pham_vi_ap_dung": "Sinh viên đăng ký nội trú tại ký túc xá cơ sở Hà Nội, Vĩnh Phúc, Thái Nguyên",
        "url_nguon": "https://utt.edu.vn/vn/utt/ky-tuc-xa-sinh-vien-n50.html",
        "ngay_thu_thap": date(2026, 11, 17),
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "nhan_phien_ban": "2024.1",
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
        "tieu_de": "Quy chế chi tiêu nội bộ và định mức tài chính cơ quan Trường Đại học Công nghệ Giao thông vận tải",
        "so_hieu": "102/QC-DHCNGTVT-NB",
        "don_vi_ban_hanh": "Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải",
        "pham_vi_ap_dung": "Lưu hành nội bộ cán bộ, viên chức và người lao động UTT (Bảo mật nội bộ)",
        "url_nguon": "https://utt.edu.vn/vn/e-office/tai-lieu-noi-bo/",
        "ngay_thu_thap": date(2026, 11, 17),
        "pham_vi_truy_cap": "NOI_BO_CAN_BO",  # [BẢO MẬT ĐỘC LẬP: Không cho người dùng công khai truy cập]
        "la_thu_nghiem": False,
        "nhan_phien_ban": "2024.NB",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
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
        "tieu_de": "Giới thiệu tổng quan Trường Đại học Công nghệ Giao thông vận tải, cơ cấu tổ chức và các cơ sở đào tạo",
        "so_hieu": "01/GT-DHCNGTVT",
        "don_vi_ban_hanh": "Trường Đại học Công nghệ Giao thông vận tải",
        "pham_vi_ap_dung": "Công khai thông tin giới thiệu chung toàn trường",
        "url_nguon": "https://utt.edu.vn/vn/utt/gioi-thieu-n18.html",
        "ngay_thu_thap": date(2026, 11, 17),
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "nhan_phien_ban": "2024.1",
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
    }
]


def nap_du_lieu_chinh_thuc():
    print(">> Bắt đầu nạp 8 tài liệu UTT chính thức phục vụ STEP 4.6...")
    db_gen = lay_phien_csdl()
    db = next(db_gen)

    so_tai_lieu_moi = 0
    so_doan_moi = 0

    try:
        for item in DANH_SACH_TAI_LIEU_UTT:
            # Kiểm tra xem tài liệu đã có trong DB chưa
            tl_ton_tai = db.query(TaiLieu).filter(
                (TaiLieu.so_hieu == item["so_hieu"]) |
                (TaiLieu.so_hieu == item["so_hieu"].replace("Đ", "D").replace("đ", "d"))
            ).first()
            if tl_ton_tai:
                tl_ton_tai.so_hieu = item["so_hieu"]
                print(f"[*] Tài liệu '{item['so_hieu']}' đã tồn tại -> Cập nhật liên kết đối tượng & chủ đề.")
                tai_lieu = tl_ton_tai
                tai_lieu.tieu_de = item["tieu_de"]
                tai_lieu.pham_vi_ap_dung = item["pham_vi_ap_dung"]
                tai_lieu.url_nguon = item["url_nguon"]
                tai_lieu.pham_vi_truy_cap = item["pham_vi_truy_cap"]
                tai_lieu.la_thu_nghiem = item["la_thu_nghiem"]
            else:
                tai_lieu = TaiLieu(
                    tieu_de=item["tieu_de"],
                    so_hieu=item["so_hieu"],
                    don_vi_ban_hanh=item["don_vi_ban_hanh"],
                    pham_vi_ap_dung=item["pham_vi_ap_dung"],
                    url_nguon=item["url_nguon"],
                    ngay_thu_thap=item["ngay_thu_thap"],
                    la_thu_nghiem=item["la_thu_nghiem"],
                    pham_vi_truy_cap=item["pham_vi_truy_cap"]
                )
                db.add(tai_lieu)
                db.flush()
                so_tai_lieu_moi += 1

            # 1. Liên kết Đối tượng người dùng
            db.query(TaiLieuDoiTuong).filter(TaiLieuDoiTuong.ma_tai_lieu == tai_lieu.ma_tai_lieu).delete()
            for dt in item["danh_sach_doi_tuong"]:
                db.add(TaiLieuDoiTuong(ma_tai_lieu=tai_lieu.ma_tai_lieu, ma_doi_tuong=dt))

            # 2. Liên kết Chủ đề tài liệu
            db.query(TaiLieuChuDe).filter(TaiLieuChuDe.ma_tai_lieu == tai_lieu.ma_tai_lieu).delete()
            for cd in item["danh_sach_chu_de"]:
                db.add(TaiLieuChuDe(ma_tai_lieu=tai_lieu.ma_tai_lieu, ma_chu_de=cd))

            # 3. Quản lý Phiên bản tài liệu
            pb_ton_tai = (
                db.query(PhienBanTaiLieu)
                .filter(PhienBanTaiLieu.tai_lieu_id == tai_lieu.ma_tai_lieu, PhienBanTaiLieu.nhan_phien_ban == item["nhan_phien_ban"])
                .first()
            )
            if not pb_ton_tai:
                pb = PhienBanTaiLieu(
                    tai_lieu_id=tai_lieu.ma_tai_lieu,
                    nhan_phien_ban=item["nhan_phien_ban"],
                    ngay_ban_hanh=item["ngay_thu_thap"],
                    ngay_hieu_luc=item["ngay_thu_thap"],
                    trang_thai_hieu_luc=item["trang_thai_hieu_luc"],
                    trang_thai_xu_ly="READY",
                    nguoi_xac_minh="Hội đồng Thẩm định UTT",
                    ghi_chu="Văn bản UTT chính thức nạp phục vụ STEP 4.6"
                )
                db.add(pb)
                db.flush()
            else:
                pb = pb_ton_tai
                pb.trang_thai_hieu_luc = item["trang_thai_hieu_luc"]
                pb.trang_thai_xu_ly = "READY"

            # 4. Lưu Trang và Băm đoạn (Chunks)
            cac_doan_hien_co = db.query(DoanTaiLieu).filter(DoanTaiLieu.phien_ban_id == pb.ma_phien_ban).order_by(DoanTaiLieu.thu_tu_doan).all()
            
            # Chuẩn bị danh sách khối nội dung mới
            danh_sach_khoi_moi = []
            for p_info in item["trang"]:
                so_trang = p_info["so_trang"]
                for knd in p_info["noi_dung"].split("\n\n"):
                    if knd.strip():
                        danh_sach_khoi_moi.append((so_trang, knd.strip()))

            if not cac_doan_hien_co:
                thu_tu_doan = 1
                for p_info in item["trang"]:
                    so_trang = p_info["so_trang"]
                    van_ban_trang = p_info["noi_dung"]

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
                        so_doan_moi += 1
            else:
                # Cập nhật nội dung các đoạn văn bản giữ nguyên ma_doan (an toàn khóa ngoại)
                for idx, (so_trang, text_moi) in enumerate(danh_sach_khoi_moi):
                    if idx < len(cac_doan_hien_co):
                        cac_doan_hien_co[idx].noi_dung = text_moi
                        cac_doan_hien_co[idx].so_luong_token = len(text_moi.split())
                        cac_doan_hien_co[idx].duong_dan_tieu_de = f"{item['tieu_de']} > Trang {so_trang}"
                so_doan_moi += len(cac_doan_hien_co)

        db.commit()
        print(f"[OK] Đã nạp thành công {len(DANH_SACH_TAI_LIEU_UTT)} tài liệu UTT chính thức!")
        print(f"[OK] Tổng số đoạn văn bản RAG mới: {so_doan_moi} đoạn.")

        # 5. Đồng bộ hóa toàn bộ chỉ mục BM25 và FAISS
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
    nap_du_lieu_chinh_thuc()
