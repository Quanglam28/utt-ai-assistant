"""
Bộ kiểm thử hồi quy cho PHA 2C-D6-2B-2 (D6-2B2-Full):
- Vá template CH-004 (bỏ ví dụ 4 năm/8 năm), CH-006 (bỏ chữ 'điểm' sau 4,0/0,0 + bổ sung Điều 10 Khoản 2-3).
- Vá lọc địa chỉ vật lý CH-007 (không chặn nhầm 'chuyển cơ sở đào tạo').
- Bịt rò rỉ phạm vi CH-004-K74 (chặn 4030/2754/238 trên câu hỏi thời gian tối đa hoàn thành chương trình/khóa học).
- Tất cả E2E chạy qua Savepoint Rollback (`0` dòng ghi xuống DB).
"""

import pytest
from kiem_thu.conftest import tao_phien_kiem_thu_rollback
from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien
from ung_dung.luoc_do.khuon_mau import YeuCauGuiCauHoi
from ung_dung.tien_ich.phan_dinh_khoa import loc_doan_theo_khoa


@pytest.fixture(scope="module")
def db_rollback_session():
    with tao_phien_kiem_thu_rollback() as session:
        yield session


def _ask(db, q: str):
    return xu_ly_cau_hoi_sinh_vien(
        YeuCauGuiCauHoi(cau_hoi=q, doi_tuong="SINH_VIEN"),
        db=db,
        nguoi_dung_xac_thuc=None,
    )


def _cites(r):
    return [td.so_hieu_tai_lieu for td in r.danh_sach_trich_dan]


def test_ch004_va_k75_tra_loi_dung_khong_bia_4_8_nam(db_rollback_session):
    for q in (
        "Thời gian tối đa để sinh viên hoàn thành chương trình đào tạo đại học là bao lâu?",
        "Sinh viên K75 có thời gian tối đa để hoàn thành chương trình đào tạo đại học là bao lâu?",
    ):
        r = _ask(db_rollback_session, q)
        assert r.co_trang_thai == "DA_TRA_LOI", f"Fail {q}: {r.noi_dung_cau_tra_loi[:120]}"
        shs = _cites(r)
        assert any("1710" in s for s in shs), shs
        assert all(bad not in s for s in shs for bad in ("4030", "2754", "238")), shs
        ans_l = r.noi_dung_cau_tra_loi.lower()
        assert "02 lần" in ans_l
        assert "4 năm" not in ans_l and "8 năm" not in ans_l


def test_ch006_va_k75_tra_loi_dung_tinh_vao_dtb_hoc_ky(db_rollback_session):
    for q in (
        "Điểm F có được tính vào điểm trung bình chung học kỳ không?",
        "Sinh viên K75 điểm F có được tính vào điểm trung bình chung học kỳ không?",
    ):
        r = _ask(db_rollback_session, q)
        assert r.co_trang_thai == "DA_TRA_LOI", f"Fail {q}: {r.noi_dung_cau_tra_loi[:120]}"
        shs = _cites(r)
        assert any("1710" in s for s in shs), shs
        assert all(bad not in s for s in shs for bad in ("4030", "2754", "238")), shs
        ans_l = r.noi_dung_cau_tra_loi.lower()
        assert "học kỳ" in ans_l and "có được tính" in ans_l


def test_ch007_va_k75_chuyen_nganh_chuyen_co_so(db_rollback_session):
    for q in (
        "Quy định về việc chuyển ngành, chuyển cơ sở đào tạo của sinh viên?",
        "Quy định về việc chuyển ngành, chuyển cơ sở đào tạo của sinh viên K75?",
    ):
        r = _ask(db_rollback_session, q)
        assert r.co_trang_thai == "DA_TRA_LOI", f"Fail {q}: {r.noi_dung_cau_tra_loi[:120]}"
        shs = _cites(r)
        assert any("1710" in s for s in shs), shs
        assert all(bad not in s for s in shs for bad in ("4030", "2754", "238")), shs
        assert "điều 16" in r.noi_dung_cau_tra_loi.lower()


def test_am_tinh_k74_chan_ca_1710_va_4030(db_rollback_session):
    for q in (
        "Sinh viên K74 có thời gian tối đa để hoàn thành chương trình đào tạo đại học là bao lâu?",
        "Sinh viên K74 điểm F có được tính vào điểm trung bình chung học kỳ không?",
        "Quy định về việc chuyển ngành, chuyển cơ sở đào tạo của sinh viên K74?",
    ):
        r = _ask(db_rollback_session, q)
        assert r.co_trang_thai == "THIEU_CAN_CU", f"Leak K74 on {q}: {_cites(r)}"
        assert _cites(r) == []


def test_am_tinh_dia_chi_vat_ly_van_chan_1710(db_rollback_session):
    for q in (
        "Địa chỉ các cơ sở đào tạo của UTT ở đâu?",
        "Trụ sở chính của trường UTT ở đâu?",
    ):
        r = _ask(db_rollback_session, q)
        assert r.co_trang_thai == "THIEU_CAN_CU", f"Leak address on {q}: {_cites(r)}"
        assert all("1710" not in s for s in _cites(r))


def test_ca_bien_mghp_thoi_gian_toi_da_khong_bi_chan_2754_238():
    q = "Thời gian tối đa được hưởng miễn giảm học phí cho sinh viên là bao lâu?"
    doan_2754 = {
        "so_hieu": "2754/QĐ-ĐHCNGTVT",
        "noi_dung": "Sinh viên được hưởng chế độ miễn, giảm học phí trong thời gian đào tạo chuẩn của khóa học.",
    }
    doan_238 = {
        "so_hieu": "238/2025/NĐ-CP",
        "noi_dung": "Chính sách miễn, giảm học phí và hỗ trợ chi phí học tập áp dụng theo thời gian tối đa quy định.",
    }
    assert len(loc_doan_theo_khoa([doan_2754, doan_238], q)) == 2
