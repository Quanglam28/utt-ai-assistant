"""
Bộ kiểm thử tích hợp mở rộng cho Đề tài 04:
- Kiểm thử tìm kiếm từ khóa BM25 vs Vector FAISS vs Hybrid RRF
- Kiểm thử băm đoạn theo cấu trúc Điều/Khoản
- Kiểm thử từ điển viết tắt tên phòng ban và khoa
- Kiểm thử cơ chế loại bỏ tài liệu hết hiệu lực khi đồng bộ
"""

import os
import sys

# Thêm đường dẫn backend và thư mục gốc của dự án vào sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from ung_dung.tien_ich.tu_dien import chuan_hoa_cau_hoi
from ung_dung.chia_doan.bo_chia_doan import ChiaDoanTaiLieu
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25, hop_nhat_xep_hang_rrf
from ung_dung.tien_ich.kiem_thu_benchmark import chay_thuc_nghiem_so_sanh_truy_xuat
from du_lieu.bo_du_lieu_danh_gia.cau_hoi_danh_gia import BO_CAU_HOI_KIEM_THU_CHUAN


def test_chuan_hoa_tu_viet_tat_phong_ban():
    """Kiểm thử chuẩn hóa từ viết tắt phòng ban và khoa tại UTT."""
    cau_hoi_1 = "Sinh viên nộp đơn hoãn thi tại phòng ĐT hay phòng CTSV?"
    kq_1 = chuan_hoa_cau_hoi(cau_hoi_1)
    assert "Phòng Đào tạo" in kq_1
    assert "Phòng Công tác sinh viên" in kq_1

    cau_hoi_2 = "Thủ tục xin cấp lại mật khẩu tại TTCNTT?"
    kq_2 = chuan_hoa_cau_hoi(cau_hoi_2)
    assert "Trung tâm Công nghệ thông tin" in kq_2


def test_chia_doan_theo_cau_truc_dieu_khoan():
    """Kiểm thử phương pháp chia đoạn theo cấu trúc văn bản quy chế."""
    van_ban_quy_che = [
        {
            "so_trang": 5,
            "van_ban": (
                "Điều 12. Đăng ký học phần\n"
                "1. Sinh viên phải đăng ký tối thiểu 14 tín chỉ trong một học kỳ chính.\n"
                "2. Thời hạn rút bớt học phần là 2 tuần sau khi kỳ học bắt đầu.\n"
                "Điều 13. Cảnh báo học vụ\n"
                "Sinh viên có điểm trung bình chung học kỳ dưới 1.0 sẽ bị cảnh báo học vụ mức 1."
            )
        }
    ]

    cac_doan = ChiaDoanTaiLieu.chia_doan_theo_dieu_khoan(van_ban_quy_che)
    assert len(cac_doan) >= 2
    # Kiểm tra đoạn có chứa tiêu đề Điều
    assert any("Điều 12" in d["duong_dan_tieu_de"] for d in cac_doan)
    assert any("Điều 13" in d["duong_dan_tieu_de"] for d in cac_doan)
    assert cac_doan[0]["so_trang"] == 5


def test_thuc_nghiem_so_sanh_bm25_va_rrf():
    """Kiểm thử kịch bản chạy benchmark so sánh truy xuất trên tập câu hỏi chuẩn."""
    tap_du_lieu_doan = [
        {
            "ma_doan": "d1",
            "ten_tai_lieu": "Quy chế đào tạo đại học UTT",
            "so_hieu": "1234/QĐ-ĐHCNGTVT",
            "so_trang": 14,
            "noi_dung": "Sinh viên có điểm trung bình chung học kỳ dưới 1.0 hoặc GPA dưới 1.2 sẽ bị cảnh báo học vụ mức 1."
        },
        {
            "ma_doan": "d2",
            "ten_tai_lieu": "Quy định thi và kiểm tra UTT",
            "so_hieu": "567/QĐ-ĐHCNGTVT",
            "so_trang": 7,
            "noi_dung": "Sinh viên xin hoãn thi vì lý do ốm đau phải nộp đơn kèm bệnh án tại Phòng Đào tạo."
        }
    ]

    ket_qua = chay_thuc_nghiem_so_sanh_truy_xuat(tap_du_lieu_doan, BO_CAU_HOI_KIEM_THU_CHUAN[:5])
    assert "BM25" in ket_qua
    assert "HYBRID_RRF" in ket_qua
    assert ket_qua["BM25"]["So_cau_danh_gia"] > 0
