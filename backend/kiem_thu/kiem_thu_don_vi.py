"""
Bộ kiểm thử đơn vị cho các module nghiệp vụ Backend UTT AI Assistant.
Kiểm thử trích xuất, băm đoạn, chuẩn hóa từ viết tắt, BM25.
Lưu ý: test_api_* cần chạy trong Docker container. Chạy từ Windows chỉ kiểm thử các module thuần Python.
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from ung_dung.tien_ich.tu_dien import chuan_hoa_cau_hoi
from ung_dung.chia_doan.bo_chia_doan import ChiaDoanTaiLieu
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25, hop_nhat_xep_hang_rrf
from ung_dung.tao_cau_tra_loi.bo_sinh import tao_cau_tra_loi_rag


def test_chuan_hoa_tu_viet_tat():
    """Kiểm tra chuẩn hóa câu hỏi có từ viết tắt học vụ UTT."""
    cau_hoi = "Điều kiện dkhp cho sv năm nhất tại utt là gì?"
    ket_qua = chuan_hoa_cau_hoi(cau_hoi)
    assert "đăng ký học phần" in ket_qua
    assert "sinh viên" in ket_qua
    assert "UTT" in ket_qua


def test_chia_doan_tai_lieu():
    """Kiểm tra thuật toán chia đoạn bảo toàn số trang."""
    du_lieu_trang = [
        {"so_trang": 1, "van_ban": "Trang đầu tiên chứa thông tin tổng quan về quy chế đào tạo UTT."},
        {"so_trang": 2, "van_ban": "Trang thứ hai quy định về cách tính điểm GPA và thang điểm tín chỉ."}
    ]
    cac_doan = ChiaDoanTaiLieu.chia_doan_co_dinh(du_lieu_trang, kich_thuoc_doan=100, do_chong_lan=20)
    assert len(cac_doan) >= 2
    assert cac_doan[0]["so_trang"] == 1
    assert cac_doan[-1]["so_trang"] == 2


def test_tim_kiem_bm25_va_rrf():
    """Kiểm tra thuật toán tìm kiếm BM25 và hợp nhất RRF."""
    du_lieu_doan = [
        {"ma_doan": "1", "noi_dung": "Quy định đăng ký học phần tín chỉ trường Đại học Công nghệ GTVT", "so_trang": 5},
        {"ma_doan": "2", "noi_dung": "Mức thu học phí và thời hạn nộp học phí học kỳ chính", "so_trang": 12},
        {"ma_doan": "3", "noi_dung": "Tiêu chuẩn xét học bổng khuyến khích học tập sinh viên", "so_trang": 20}
    ]

    bo_tim_kiem = BoMayTimKiemBM25()
    bo_tim_kiem.cap_nhat_du_lieu(du_lieu_doan)

    ket_qua_bm25 = bo_tim_kiem.tim_kiem("học phí", top_k=2)
    assert len(ket_qua_bm25) > 0
    assert ket_qua_bm25[0]["ma_doan"] == "2"

    ket_qua_rrf = hop_nhat_xep_hang_rrf(ket_qua_bm25, ket_qua_bm25, k_hang_so=60, top_k=1)
    assert len(ket_qua_rrf) == 1
    assert ket_qua_rrf[0]["ma_doan"] == "2"


def test_tu_choi_an_toan_khi_thieu_can_cu():
    """Kiểm tra tính năng từ chối an toàn khi không tìm thấy tài liệu căn cứ."""
    cau_hoi = "Học phí tiến sĩ năm 2035 là bao nhiêu?"
    cau_tra_loi, trang_thai, trich_dan = tao_cau_tra_loi_rag(cau_hoi, [])
    assert trang_thai == "THIEU_CAN_CU"
    assert "căn cứ" in cau_tra_loi
    assert len(trich_dan) == 0
