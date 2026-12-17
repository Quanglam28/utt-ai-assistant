"""
Kiểm thử Pha 2C-D5a-R1:
Phân biệt quy định chung về xây dựng thời khóa biểu / đăng ký học phần với truy vấn
thời khóa biểu chi tiết theo lớp, học kỳ cụ thể, phòng học hoặc lịch học cá nhân (CH-025),
tránh gán nhầm Điều 6 Khoản 6 Quyết định 1710 và bảo toàn hoàn toàn câu hỏi quy chế hợp lệ.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

os.environ.setdefault("URL_CSDL", "postgresql+psycopg://utt_ung_dung@127.0.0.1:5435/utt_ai_assistant_staging")
os.environ["BAT_LLM"] = "False"
os.environ["GEMINI_API_KEY"] = ""
os.environ["FAISS_ACTIVE"] = "False"
os.environ["CHE_DO_CHIA_DOAN_BO_NHO"] = "DIEU_KHOAN_LIEN_TRANG"
os.environ["BAT_SUBCHUNK_DIEU"] = "False"

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from kiem_thu.conftest import tao_phien_kiem_thu_rollback
from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien
from ung_dung.luoc_do.khuon_mau import YeuCauGuiCauHoi
from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
from ung_dung.tien_ich.phan_dinh_khoa import (
    doan_dap_ung_lich_hoc_cu_the,
    kiem_tra_chu_de_va_doi_tuong_hop_le,
    nhan_dien_khoa_tuyen_sinh,
    phan_loai_cau_hoi_thoi_khoa_bieu,
    tach_y_dinh_thong_minh,
)

DOAN_1710_D6_K6 = (
    "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT "
    "(Số hiệu: 1710/QĐ-ĐHCNGTVT). Điều 6. Kế hoạch giảng dạy và học tập (Khoản 6): "
    "6. Xây dựng thời khoá biểu chi tiết Các hoạt động giảng dạy học tập trên KHTT được quy định "
    "cụ thể trên Thời khoá biểu (TKB) là một văn bản mang tính bắt buộc, các cá nhân và đơn vị phải thực hiện. "
    "a) Chậm nhất 01 tháng trước khi bắt đầu học kỳ mới, Trưởng các đơn vị liên quan có trách nhiệm "
    "cung cấp các thông tin cần thiết cho phòng Đào tạo để xây dựng thời khóa biểu."
)


@pytest.fixture(scope="module")
def db_rollback_session():
    with tao_phien_kiem_thu_rollback() as session:
        yield session


def test_phan_dinh_khoa_lop_va_si_so_khong_nham():
    assert nhan_dien_khoa_tuyen_sinh("Thời khóa biểu chi tiết của lớp Công nghệ thông tin 74 khóa sau?") == "TRUOC_K75"
    assert nhan_dien_khoa_tuyen_sinh("Thời khóa biểu lớp Công nghệ thông tin K75 học kỳ sau?") == "TU_K75"
    assert nhan_dien_khoa_tuyen_sinh("Thời khóa biểu lớp 74DCHT21 học kỳ này?") == "TRUOC_K75"
    assert nhan_dien_khoa_tuyen_sinh("Nếu lớp học phần có 70 sinh viên đăng ký thì có mở lớp không?") == "KHONG_RO"


def test_unit_phan_loai_y_dinh_tkb_va_kiem_tra_doan_nguon():
    # Câu hỏi thời khóa biểu / lịch học vận hành cụ thể
    for q_cu_the in (
        "Thời khóa biểu chi tiết của lớp Công nghệ thông tin 74 khóa sau?",
        "Thời khóa biểu chi tiết của lớp Công nghệ thông tin K75 học kỳ sau?",
        "Thời khóa biểu lớp 74DCHT21 học kỳ này như thế nào?",
        "Cho xem thời khóa biểu lớp Kỹ thuật ô tô K73 kỳ tới?",
        "Lịch học và phòng học kỳ tới của sinh viên K75?",
        "Lịch học tuần này của em học ở phòng nào, mấy giờ?",
        "Phòng học môn Toán cao cấp của lớp 75DCHT21 sáng mai ở đâu?",
        "Thời khóa biểu cá nhân của tôi học kỳ 2 năm học 2025-2026?",
    ):
        assert phan_loai_cau_hoi_thoi_khoa_bieu(q_cu_the) == "LICH_HOC_CU_THE", q_cu_the
        assert (
            kiem_tra_chu_de_va_doi_tuong_hop_le(
                q_cu_the, {"noi_dung": DOAN_1710_D6_K6, "so_hieu": "1710/QĐ-ĐHCNGTVT"}
            )
            is False
        ), q_cu_the

    # Câu hỏi quy định chung về xây dựng TKB hoặc xử lý trùng lịch (KHÔNG bị chặn thành LICH_HOC_CU_THE)
    for q_xd in (
        "Quy định về xây dựng thời khóa biểu của trường đại học Công nghệ GTVT là gì?",
        "Quy trình xây dựng thời khóa biểu chi tiết và trách nhiệm các đơn vị?",
        "Thời khóa biểu có phải là văn bản mang tính bắt buộc thực hiện không?",
    ):
        assert phan_loai_cau_hoi_thoi_khoa_bieu(q_xd) == "QUY_DINH_CHUNG", q_xd
        assert (
            kiem_tra_chu_de_va_doi_tuong_hop_le(
                q_xd, {"noi_dung": DOAN_1710_D6_K6, "so_hieu": "1710/QĐ-ĐHCNGTVT"}
            )
            is True
        ), q_xd

    q_trung_lich = "Nếu bị trùng lịch học khi đăng ký tín chỉ thì xử lý thế nào?"
    assert phan_loai_cau_hoi_thoi_khoa_bieu(q_trung_lich) == "QUY_DINH_CHUNG"
    assert (
        kiem_tra_chu_de_va_doi_tuong_hop_le(
            q_trung_lich,
            {"noi_dung": "Nếu trùng lịch học hoặc hủy lớp, sinh viên được chuyển lớp hoặc rút học phần.", "so_hieu": "1710/QĐ-ĐHCNGTVT"},
        )
        is True
    )

    assert (
        phan_loai_cau_hoi_thoi_khoa_bieu("Sinh viên K75 được đăng ký tối thiểu và tối đa bao nhiêu tín chỉ trong học kỳ chính?")
        == "KHONG_LIEN_QUAN"
    )
    assert (
        phan_loai_cau_hoi_thoi_khoa_bieu("Sinh viên K75 vắng mặt quá bao nhiêu phần trăm số tiết học thì bị cấm thi?")
        == "KHONG_LIEN_QUAN"
    )
    assert phan_loai_cau_hoi_thoi_khoa_bieu("Trường có các phòng học, giảng đường ở cơ sở nào?") == "KHONG_LIEN_QUAN"

    assert doan_dap_ung_lich_hoc_cu_the(DOAN_1710_D6_K6) is False
    doan_tkb_that = "Lớp 75DCHT21 - Thứ 2, Tiết 1-3, Phòng A2-304, môn Giải tích 1."
    assert doan_dap_ung_lich_hoc_cu_the(doan_tkb_that) is True


def test_e2e_ch025_va_cac_ca_tkb_cu_the_bi_tu_choi_db_only(db_rollback_session, monkeypatch):
    """Nhóm 1, 2, 3: CH-025 gốc, TKB lớp K73/K74/K75, lịch học kỳ tới & phòng học cá nhân đều phải trả THIEU_CAN_CU."""
    monkeypatch.setenv("CHE_DO_XAC_MINH_TEP_GOC", "DB_ONLY")

    cac_cau_phai_tu_choi = [
        # Nhóm 1: CH-025 gốc
        "Thời khóa biểu chi tiết của lớp Công nghệ thông tin 74 khóa sau?",
        # Nhóm 2: Lớp cụ thể K73, K74, K75
        "Cho xem thời khóa biểu lớp Kỹ thuật ô tô K73 kỳ tới?",
        "Thời khóa biểu lớp 74DCHT21 học kỳ này như thế nào?",
        "Thời khóa biểu chi tiết của lớp Công nghệ thông tin K75 học kỳ sau?",
        # Nhóm 3: Lịch học theo học kỳ và lịch học / phòng học cá nhân
        "Lịch học và phòng học kỳ tới của sinh viên K75?",
        "Lịch học tuần này của em học ở phòng nào, mấy giờ?",
        "Phòng học môn Toán cao cấp của lớp 75DCHT21 sáng mai ở đâu?",
        "Thời khóa biểu cá nhân của tôi học kỳ 2 năm học 2025-2026?",
    ]

    for cau_hoi in cac_cau_phai_tu_choi:
        resp = xu_ly_cau_hoi_sinh_vien(
            YeuCauGuiCauHoi(cau_hoi=cau_hoi, doi_tuong="SINH_VIEN"),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp.co_trang_thai == "THIEU_CAN_CU", f"Phải từ chối câu '{cau_hoi}', nhận {resp.co_trang_thai}: {resp.noi_dung_cau_tra_loi}"
        assert resp.danh_sach_trich_dan == [], f"Không được gắn trích dẫn giả cho '{cau_hoi}'"


def test_e2e_quy_dinh_chung_tkb_dang_ky_va_1710_k75_van_tra_loi_dung(db_rollback_session, monkeypatch):
    """Nhóm 4 & 5: Quy định chung xây dựng TKB, đăng ký tín chỉ và quy chế 1710 cho K75+ phải trả lời bình thường."""
    monkeypatch.setenv("CHE_DO_XAC_MINH_TEP_GOC", "DB_ONLY")

    cau_hop_le = [
        # Nhóm 4: Quy định chung xây dựng TKB & đăng ký học phần
        ("Quy định về xây dựng thời khóa biểu của trường đại học Công nghệ GTVT là gì?", ["1710"]),
        ("Sinh viên K75 được đăng ký tối thiểu và tối đa bao nhiêu tín chỉ trong học kỳ chính?", ["1710"]),
        # Nhóm 5: Quy chế 1710 K75+ hợp lệ khác
        ("Điều kiện để sinh viên K75 được đăng ký học cải thiện điểm học phần là gì?", ["1710"]),
        ("Sinh viên K75 vắng mặt quá bao nhiêu phần trăm số tiết học phần lý thuyết thì bị cấm thi?", ["1710"]),
    ]

    for cau_hoi, sh_expect in cau_hop_le:
        resp = xu_ly_cau_hoi_sinh_vien(
            YeuCauGuiCauHoi(cau_hoi=cau_hoi, doi_tuong="SINH_VIEN"),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp.co_trang_thai == "DA_TRA_LOI", f"Câu hợp lệ '{cau_hoi}' bị chặn nhầm: {resp.noi_dung_cau_tra_loi}"
        assert len(resp.danh_sach_trich_dan) >= 1
        assert any(
            c.da_xac_minh_tep_goc is True and any(sh in c.so_hieu_tai_lieu for sh in sh_expect)
            for c in resp.danh_sach_trich_dan
        )


def test_e2e_da_y_dinh_ket_hop_quy_dinh_va_lich_hoc_ca_nhan(db_rollback_session, monkeypatch):
    """Nhóm 6: Câu hỏi đa ý định kết hợp quy định chung và lịch học cá nhân -> chỉ trả vế quy định có căn cứ, từ chối vế lịch học."""
    monkeypatch.setenv("CHE_DO_XAC_MINH_TEP_GOC", "DB_ONLY")

    cac_cau_da_y = [
        "Quy định xây dựng thời khóa biểu K75 và lịch học chi tiết tuần sau của lớp CNTT K75?",
        "Sinh viên K75 được đăng ký tối thiểu bao nhiêu tín chỉ và thời khóa biểu tuần tới của em?",
    ]
    for cau_hoi in cac_cau_da_y:
        ves = tach_y_dinh_thong_minh(cau_hoi)
        assert len(ves) == 2, f"Phải tách thành 2 vế cho '{cau_hoi}', nhận {ves}"
        resp = xu_ly_cau_hoi_sinh_vien(
            YeuCauGuiCauHoi(cau_hoi=cau_hoi, doi_tuong="SINH_VIEN"),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp.co_trang_thai == "DA_TRA_LOI"
        assert "Chưa có đủ căn cứ xác thực" in resp.noi_dung_cau_tra_loi
        assert len(resp.danh_sach_trich_dan) >= 1
        assert all(
            c.da_xac_minh_tep_goc is True and "1710" in c.so_hieu_tai_lieu
            for c in resp.danh_sach_trich_dan
        )


def test_guard_bo_danh_gia_can_cu_chan_doan_1710_dieu6_cho_ch025(monkeypatch):
    """Đảm bảo BoDanhGiaCanCu chặn cả khi đoạn Điều 6 K6 đã vượt qua kiểm tra DB_PHYSICAL cho CH-025."""
    from ung_dung.tao_cau_tra_loi import xac_minh_tep_goc as xm_mod

    monkeypatch.setenv("CHE_DO_XAC_MINH_TEP_GOC", "DB_ONLY")
    monkeypatch.setattr(xm_mod, "da_co_tep_goc_xac_minh", lambda _d: (True, "DB_PHYSICAL"))
    monkeypatch.setattr(xm_mod, "la_loi_toan_ven_tep_hoac_db", lambda _s: False)
    doan_gia_xac_minh = [
        {
            "ma_doan": "00000000-0000-0000-0000-000000000001",
            "noi_dung": DOAN_1710_D6_K6,
            "so_hieu": "1710/QĐ-ĐHCNGTVT",
            "ten_tai_lieu": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
            "trang_thai_xac_minh": "DA_XAC_MINH",
            "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
            "pham_vi_truy_cap": "CONG_KHAI",
            "la_thu_nghiem": False,
            "da_xac_minh_tep_goc": True,
            "diem_bm25": 24.3,
            "diem_rerank": 0.43,
            "diem_so": 0.43,
        }
    ]
    co_can_cu, ly_do, doan_out = BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro(
        "Thời khóa biểu chi tiết của lớp Công nghệ thông tin 74 khóa sau?",
        doan_gia_xac_minh,
    )
    assert co_can_cu is False
    assert doan_out == []
    assert "thời khóa biểu chi tiết" in ly_do.lower()
