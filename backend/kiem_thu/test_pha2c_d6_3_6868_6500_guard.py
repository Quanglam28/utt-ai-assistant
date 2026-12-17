"""
Bộ kiểm thử hồi quy cho PHA 2C-D6-3B: Runtime Guard G12–G14 (6868/QĐ-ĐHCNGTVT & 6500/QĐ-ĐHCNGTVT).
- Unit test độc lập cho G12 (tách CĐR vs tuyển sinh), G13 (tách Placement Test, lưu học sinh nước ngoài, học bổng/MGHP), G14 (cấm mốc sai 1892).
- E2E Savepoint Rollback thích ứng theo `_co_6868_6500_vat_ly` (PASS trước Apply, sau Apply và sau Undo).
"""

import pytest
from kiem_thu.conftest import tao_phien_kiem_thu_rollback
from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien
from ung_dung.luoc_do.khuon_mau import YeuCauGuiCauHoi
from ung_dung.mo_hinh.csdl import KhoHoiDap, TepTaiLieu
from ung_dung.tao_cau_tra_loi.bo_kiem_chung_phat_bieu import kiem_tra_cau_hoi_va_tra_loi_khop_trong_tam
from ung_dung.tien_ich.phan_dinh_khoa import kiem_tra_chu_de_va_doi_tuong_hop_le


@pytest.fixture(scope="module")
def db_rollback_session():
    with tao_phien_kiem_thu_rollback() as session:
        yield session


def _co_6868_6500_vat_ly(db) -> bool:
    return (
        db.query(TepTaiLieu)
        .filter(
            TepTaiLieu.duong_dan_luu.in_([
                "du_lieu/QUYET_DINH_6868_QD_DHCNGTVT.pdf",
                "du_lieu/QUYET_DINH_6500_QD_DHCNGTVT.pdf",
            ])
        )
        .count()
        == 2
    )


def _ask(db, q: str):
    return xu_ly_cau_hoi_sinh_vien(
        YeuCauGuiCauHoi(cau_hoi=q, doi_tuong="SINH_VIEN"),
        db=db,
        nguoi_dung_xac_thuc=None,
    )


def _cites(r):
    return [td.so_hieu_tai_lieu for td in r.danh_sach_trich_dan]


def test_g12_g13_unit_tach_tuyen_sinh_placement_va_luu_hoc_sinh():
    d6500 = {
        "so_hieu": "6500/QĐ-ĐHCNGTVT",
        "noi_dung": "Chuẩn đầu ra trình độ ngoại ngữ bậc 3 IELTS 4.0-5.0 TOEIC 450-595.",
    }
    d6868 = {
        "so_hieu": "6868/QĐ-ĐHCNGTVT",
        "noi_dung": "Chuẩn đầu ra trình độ công nghệ thông tin MOS 03 mô đun, IC3.",
    }
    assert kiem_tra_chu_de_va_doi_tuong_hop_le("Điều kiện xét tuyển kết hợp chứng chỉ IELTS vào UTT thế nào?", d6500) is False
    assert kiem_tra_chu_de_va_doi_tuong_hop_le("Điều kiện xét tuyển kết hợp chứng chỉ IELTS vào UTT thế nào?", d6868) is False
    assert kiem_tra_chu_de_va_doi_tuong_hop_le("Nhà trường có tổ chức kiểm tra trình độ tiếng Anh đầu vào (Placement Test) không?", d6500) is False
    assert kiem_tra_chu_de_va_doi_tuong_hop_le("Nhà trường có tổ chức kiểm tra trình độ tiếng Anh đầu vào (Placement Test) không?", d6868) is False
    assert kiem_tra_chu_de_va_doi_tuong_hop_le("Lưu học sinh nước ngoài theo học tại UTT có phải đạt chuẩn đầu ra ngoại ngữ không?", d6500) is False
    assert kiem_tra_chu_de_va_doi_tuong_hop_le("Sinh viên thuộc hộ nghèo có được miễn giảm học phí hay học bổng không?", d6500) is False
    assert kiem_tra_chu_de_va_doi_tuong_hop_le("Sinh viên thuộc hộ nghèo có được miễn giảm học phí hay học bổng không?", d6868) is False


def test_g14_unit_chan_moc_sai_1892():
    ok, ly_do = kiem_tra_cau_hoi_va_tra_loi_khop_trong_tam(
        "Chuẩn đầu ra Công nghệ thông tin bắt buộc để xét cấp bằng tốt nghiệp UTT là gì?",
        "Theo Điều 5 Quy định 1892/QĐ-ĐHCNGTVT-ĐT, sinh viên cần đạt MOS từ 2 bài thi Word, Excel đạt 700/1000.",
        "Chuẩn đầu ra CNTT theo QĐ 6868 gồm MOS 03 mô đun hoặc IC3.",
    )
    assert ok is False and "G14" in ly_do


def test_e2e_cdr_ngoai_ngu_va_cntt_theo_trang_thai_vat_ly(db_rollback_session):
    co_vat_ly = _co_6868_6500_vat_ly(db_rollback_session)
    q_nn = "Chuẩn đầu ra Ngoại ngữ để xét tốt nghiệp đại học chính quy UTT là chứng chỉ gì?"
    q_sc24 = "Chuẩn đầu ra tiếng Anh bắt buộc để xét tốt nghiệp UTT là gì?"
    q_cntt = "Chuẩn đầu ra Công nghệ thông tin bắt buộc để xét cấp bằng tốt nghiệp UTT là gì?"

    r_nn = _ask(db_rollback_session, q_nn)
    r_sc24 = _ask(db_rollback_session, q_sc24)
    r_cntt = _ask(db_rollback_session, q_cntt)

    if not co_vat_ly:
        assert r_nn.co_trang_thai == "THIEU_CAN_CU" and _cites(r_nn) == []
        assert r_sc24.co_trang_thai == "THIEU_CAN_CU" and _cites(r_sc24) == []
        assert r_cntt.co_trang_thai == "THIEU_CAN_CU" and _cites(r_cntt) == []
    else:
        for r in (r_nn, r_sc24):
            assert r.co_trang_thai == "DA_TRA_LOI"
            shs = _cites(r)
            assert any("6500" in s for s in shs)
            assert all(bad not in s for s in shs for bad in ("1892", "1710", "4030", "2754", "238"))
            assert "1892/qđ" not in r.noi_dung_cau_tra_loi.lower()
        assert "4.0-5.0" in r_nn.noi_dung_cau_tra_loi
        assert "bậc 3" in r_sc24.noi_dung_cau_tra_loi.lower()

        assert r_cntt.co_trang_thai == "DA_TRA_LOI"
        shs_cntt = _cites(r_cntt)
        assert any("6868" in s for s in shs_cntt)
        assert all(bad not in s for s in shs_cntt for bad in ("1892", "1710", "4030", "2754", "238"))
        ans_l = r_cntt.noi_dung_cau_tra_loi.lower()
        assert "03 mô đun" in ans_l
        assert "1892/qđ" not in ans_l and "2 bài thi word" not in ans_l and "700/1000" not in ans_l


def test_e2e_am_tinh_placement_test_tuyen_sinh_va_luu_hoc_sinh(db_rollback_session):
    for q in (
        "Nhà trường có tổ chức kiểm tra trình độ tiếng Anh đầu vào cho tân sinh viên không?",
        "Điều kiện xét tuyển kết hợp chứng chỉ tiếng Anh quốc tế (IELTS, TOEFL, VSTEP) vào UTT thế nào?",
        "Lưu học sinh nước ngoài theo học tại UTT có phải đạt chuẩn đầu ra ngoại ngữ theo QĐ 6500 không?",
    ):
        r = _ask(db_rollback_session, q)
        assert r.co_trang_thai == "THIEU_CAN_CU", f"Leak on {q}: {_cites(r)}"
        assert _cites(r) == []

    if _co_6868_6500_vat_ly(db_rollback_session):
        qa_pt = db_rollback_session.query(KhoHoiDap).filter(
            KhoHoiDap.ma_qa == "a0792008-2b51-4ae5-a255-065cfc686402"
        ).first()
        assert qa_pt is not None and qa_pt.trang_thai_hieu_luc == "CHO_RA_SOAT"
