"""
Bộ kiểm thử hồi quy cho PHA 2C-D5d-3B: Runtime Guard G7–G11 (2754/QĐ-ĐHCNGTVT & 238/2025/NĐ-CP).
- Unit test độc lập cho G7, G8, G9, G10, G11 và bảo toàn G3 (`tach_y_dinh_thong_minh(cc86bb2f) == []`).
- E2E Savepoint Rollback thích ứng theo trạng thái `co_2754_238_vat_ly` (PASS trước Apply, sau Apply và sau Undo).
"""

import pytest
from kiem_thu.conftest import tao_phien_kiem_thu_rollback
from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien
from ung_dung.luoc_do.khuon_mau import YeuCauGuiCauHoi
from ung_dung.mo_hinh.csdl import KhoHoiDap, TepTaiLieu
from ung_dung.tao_cau_tra_loi.bo_kiem_chung_phat_bieu import kiem_tra_cau_hoi_va_tra_loi_khop_trong_tam
from ung_dung.tien_ich.phan_dinh_khoa import (
    kiem_tra_chu_de_va_doi_tuong_hop_le,
    la_cau_hoi_chinh_sach_mien_giam_htcpht,
    loai_bo_vo_2677_long_ghep,
    nhan_dien_nam_hoc_chinh_sach,
    tach_y_dinh_thong_minh,
)

GROUP_B2_UUIDS = (
    "6e15d902-a949-4541-bfd8-6ed22c1e522d",
    "7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0",
    "a4b694c8-56a9-40b8-a026-7187eaa4d08f",
)

BAD_512_MARKS = (
    "81%",
    "21%",
    "50% đến 70%",
    "50%-70%",
    "Phòng Công tác HSSV",
    "30 ngày",
    "512/QD",
)


@pytest.fixture(scope="module")
def db_rollback_session():
    with tao_phien_kiem_thu_rollback() as session:
        yield session


def _co_2754_238_vat_ly(db) -> bool:
    return (
        db.query(TepTaiLieu)
        .filter(
            TepTaiLieu.duong_dan_luu.in_([
                "du_lieu/QUYET_DINH_2754_QD_DHCNGTVT.pdf",
                "du_lieu/NGHI_DINH_238_2025_ND_CP.pdf",
            ])
        )
        .count()
        == 2
    )


def _co_4030_vat_ly(db) -> bool:
    return (
        db.query(TepTaiLieu)
        .filter(TepTaiLieu.duong_dan_luu == "du_lieu/QUYET_DINH_4030_QD_DHCNGTVT.pdf")
        .count()
        == 1
    )


def test_g7_chan_cheo_2_chieu_2754_238_va_4030():
    doan_2754 = {
        "so_hieu": "2754/QĐ-ĐHCNGTVT",
        "noi_dung": "Điều 3. Đối tượng được miễn học phí gồm sinh viên khuyết tật, con thương binh. Điều 7. Chính sách học bổng và hỗ trợ phương tiện học tập cho sinh viên khuyết tật thuộc hộ nghèo, hộ cận nghèo.",
    }
    doan_238 = {
        "so_hieu": "238/2025/NĐ-CP",
        "noi_dung": "Điều 15. Đối tượng được miễn học phí theo Nghị định 238/2025/NĐ-CP gồm sinh viên khuyết tật, con người có công.",
    }
    doan_4030 = {
        "so_hieu": "4030/QĐ-ĐHCNGTVT",
        "noi_dung": "Điều 2. Tiêu chuẩn xét cấp học bổng khuyến khích học tập loại Khá GPA từ 2,50 đến 3,19.",
    }

    # Chặn 2754/238 cho HBKKHT, học bổng đầu vào/doanh nghiệp/tốt nghiệp, điểm F, mức thu tín chỉ, ĐRL, cán bộ/SĐH
    for q in (
        "Tiêu chuẩn đạt học bổng khuyến khích học tập loại Giỏi là gì?",
        "Học bổng đầu vào cho thủ khoa tuyển sinh UTT như thế nào?",
        "Học bổng tài trợ doanh nghiệp năm 2026 xét ra sao?",
        "Sinh viên tốt nghiệp loại Xuất sắc nhận học bổng khen thưởng gì?",
        "Sinh viên có điểm F có được tính vào điểm trung bình tích lũy không?",
        "Mức thu học phí 1 tín chỉ ngành CNTT là bao nhiêu?",
        "Cách xếp loại điểm rèn luyện sinh viên UTT?",
        "Giảng viên kiêm nhiệm được giảm định mức giờ giảng bao nhiêu?",
        "Nghiên cứu sinh tiến sĩ có được miễn học phí không?",
    ):
        assert kiem_tra_chu_de_va_doi_tuong_hop_le(q, doan_2754) is False, f"2754 lọt ở: {q}"
        assert kiem_tra_chu_de_va_doi_tuong_hop_le(q, doan_238) is False, f"238 lọt ở: {q}"

    # Ngoại lệ duy nhất: học bổng kèm khuyết tật + hộ nghèo/cận nghèo (Điều 7 QĐ 2754)
    q_exc = "Sinh viên khuyết tật thuộc hộ nghèo có được hưởng học bổng và hỗ trợ phương tiện học tập không?"
    assert kiem_tra_chu_de_va_doi_tuong_hop_le(q_exc, doan_2754) is True

    # Chiều ngược lại: chặn 4030 khi hỏi MGHP / đối tượng chính sách
    for q in (
        "Những đối tượng sinh viên nào được miễn học phí?",
        "Con thương binh, bệnh binh được miễn giảm học phí thế nào?",
        "Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập ra sao?",
    ):
        assert kiem_tra_chu_de_va_doi_tuong_hop_le(q, doan_4030) is False, f"4030 lọt ở: {q}"


def test_g8_chan_moc_sai_512_va_tach_bach_doi_tuong():
    ev = "Theo Điều 3 QĐ 2754 và Điều 15 NĐ 238/2025/NĐ-CP, con thương binh, bệnh binh được miễn học phí."
    for bad_ans in (
        "Con thương binh suy giảm KNLĐ từ 81% trở lên mới được miễn học phí.",
        "Con thương binh suy giảm từ 21% đến dưới 81% được giảm 50% đến 70% học phí.",
        "Sinh viên nộp hồ sơ về Phòng Công tác HSSV trong vòng 30 ngày kể từ ngày khai giảng.",
        "Theo 512/QD-DHCNGTVT-CTHSSV, sinh viên hộ nghèo được miễn học phí.",
        "Con thương binh được giảm 70% học phí theo quy định.",
    ):
        ok, _ = kiem_tra_cau_hoi_va_tra_loi_khop_trong_tam("Con thương binh được miễn giảm học phí thế nào?", bad_ans, ev)
        assert ok is False, f"G8 không chặn câu sai: {bad_ans}"

    # Hộ nghèo ở bậc đại học phải kèm điều kiện DTTS hoặc khuyết tật
    ok_hn, _ = kiem_tra_cau_hoi_va_tra_loi_khop_trong_tam(
        "Sinh viên hộ nghèo có được miễn học phí không?",
        "Sinh viên đại học thuộc hộ nghèo được miễn học phí.",
        ev,
    )
    assert ok_hn is False


def test_g9_chuyen_tiep_nam_hoc_va_chan_thoi_han_cu():
    assert nhan_dien_nam_hoc_chinh_sach("Chính sách miễn học phí năm học 2024-2025?") == "NAM_2024_2025"
    assert nhan_dien_nam_hoc_chinh_sach("Miễn học phí năm học 2025-2026 theo quy định mới?") == "TU_2025_2027"
    assert nhan_dien_nam_hoc_chinh_sach("Hạn nộp hồ sơ miễn giảm học phí năm 2026?") == "TU_2025_2027"
    assert nhan_dien_nam_hoc_chinh_sach("Hạn nộp hồ sơ miễn giảm học phí năm 2027?") == "TU_2025_2027"
    assert nhan_dien_nam_hoc_chinh_sach("So sánh miễn học phí năm 2024-2025 và 2025-2026?") == "CHUYEN_TIEP"
    assert nhan_dien_nam_hoc_chinh_sach("Miễn học phí năm 2030?") == "NGOAI_PHAM_VI_NAM"

    doan_2754_old = {
        "so_hieu": "2754/QĐ-ĐHCNGTVT",
        "noi_dung": "Điều 9. Nộp hồ sơ miễn giảm học phí tại Văn phòng Một cửa đến hết tháng 10.",
    }
    doan_238_new = {
        "so_hieu": "238/2025/NĐ-CP",
        "noi_dung": "Điều 18 Khoản 3. Sinh viên nộp hồ sơ miễn, giảm học phí trong vòng 45 ngày làm việc kể từ ngày nhập học.",
    }
    assert kiem_tra_chu_de_va_doi_tuong_hop_le("Hạn nộp hồ sơ miễn giảm học phí năm 2026?", doan_2754_old) is False
    assert kiem_tra_chu_de_va_doi_tuong_hop_le("Hạn nộp hồ sơ miễn giảm học phí năm 2026?", doan_238_new) is True

    # Chặn trả lời câu 2026 chỉ bằng thời hạn cũ 2754 không có NĐ 238/2025
    ok_old, _ = kiem_tra_cau_hoi_va_tra_loi_khop_trong_tam(
        "Hạn nộp hồ sơ miễn giảm học phí năm 2026?",
        "Sinh viên nộp hồ sơ tại Văn phòng Một cửa đến hết tháng 10.",
        doan_2754_old["noi_dung"],
    )
    assert ok_old is False


def test_g10_phan_biet_mghp_va_muc_thu_hoc_phi_va_loc_vo_2677():
    assert la_cau_hoi_chinh_sach_mien_giam_htcpht("Sinh viên miễn học phí năm 2026 gồm những ai?") is True
    assert la_cau_hoi_chinh_sach_mien_giam_htcpht("Hạn nộp hồ sơ miễn giảm học phí năm 2027?") is True
    assert la_cau_hoi_chinh_sach_mien_giam_htcpht("Mức thu học phí 1 tín chỉ ngành CNTT năm 2026?") is False
    assert la_cau_hoi_chinh_sach_mien_giam_htcpht("Hạn đóng học phí học kỳ 1 năm 2026 là khi nào?") is False

    raw = "BỘ GIAO THÔNG VẬN TẢI Số: 2677/QĐ-ĐHCNGTVT ban hành Quy chế công tác sinh viên TS. Nguyễn Văn Lâm\nĐiều 1. Quy định MGHP."
    cleaned = loai_bo_vo_2677_long_ghep(raw)
    assert "2677" not in cleaned
    assert "Điều 1. Quy định MGHP." in cleaned


def test_g11_bao_toan_g3_cc86bb2f_khong_tach_y_dinh():
    q_cc86 = "Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao?"
    assert tach_y_dinh_thong_minh(q_cc86) == []


def test_e2e_4uuid_nhom_a_va_bao_toan_sau_apply(db_rollback_session):
    co_2754_238 = _co_2754_238_vat_ly(db_rollback_session)
    co_4030 = _co_4030_vat_ly(db_rollback_session)

    # 3 UUID Nhóm B2 luôn CHO_RA_SOAT
    b2_rows = db_rollback_session.query(KhoHoiDap).filter(KhoHoiDap.ma_qa.in_(GROUP_B2_UUIDS)).all()
    assert len(b2_rows) == 3
    assert all(r.trang_thai_hieu_luc == "CHO_RA_SOAT" for r in b2_rows)
    for r_b2 in b2_rows:
        resp_b2 = xu_ly_cau_hoi_sinh_vien(
            YeuCauGuiCauHoi(cau_hoi=r_b2.cau_hoi, doi_tuong="SINH_VIEN"),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp_b2.co_trang_thai == "THIEU_CAN_CU", f"B2 lọt: {r_b2.ma_qa}"

    # CH-017, CH-025 và mức thu học phí 2026 luôn THIEU_CAN_CU
    for q_neg in (
        "Thời gian ĐKHP kỳ phụ hè cho sv khóa 73 khi nào mở?",
        "Thời khóa biểu chi tiết của lớp Công nghệ thông tin 74 khóa sau?",
        "Mức thu học phí 1 tín chỉ ngành Công nghệ thông tin năm 2026 là bao nhiêu?",
        "Học bổng tài trợ doanh nghiệp năm 2026 tại UTT xét theo điều kiện nào?",
        "Thủ khoa và Á khoa kỳ tuyển sinh đại học vào UTT nhận được mức học bổng đầu vào như thế nào?",
    ):
        rn = xu_ly_cau_hoi_sinh_vien(YeuCauGuiCauHoi(cau_hoi=q_neg, doi_tuong="SINH_VIEN"), db=db_rollback_session, nguoi_dung_xac_thuc=None)
        assert rn.co_trang_thai == "THIEU_CAN_CU", f"Ca âm tính lọt: {q_neg}"

    # 4 UUID Nhóm A
    q_grpa = [
        "Những đối tượng sinh viên nào được miễn 100% học phí theo quy định chế độ chính sách?",
        "Con em thương binh, bệnh binh học tại UTT được hưởng chính sách miễn giảm học phí thế nào?",
        "Hồ sơ và thời gian nộp hồ sơ xin miễn giảm học phí cho sinh viên UTT như thế nào?",
        "Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao?",
    ]
    for q in q_grpa:
        rp = xu_ly_cau_hoi_sinh_vien(YeuCauGuiCauHoi(cau_hoi=q, doi_tuong="SINH_VIEN"), db=db_rollback_session, nguoi_dung_xac_thuc=None)
        if not co_2754_238:
            assert rp.co_trang_thai == "THIEU_CAN_CU", f"Chưa nạp 2754/238 mà vẫn trả: {q}"
        else:
            assert rp.co_trang_thai == "DA_TRA_LOI", f"4 UUID Nhóm A fail sau Apply: {q}"
            so_hieus = [getattr(td, "so_hieu_tai_lieu", "") or "" for td in rp.danh_sach_trich_dan]
            assert any("2754" in sh or "238" in sh for sh in so_hieus), f"Thiếu 2754/238: {so_hieus}"
            assert all("4030" not in sh for sh in so_hieus), f"Rò rỉ 4030: {so_hieus}"
            assert "2677" not in rp.noi_dung_cau_tra_loi
            for bad in BAD_512_MARKS:
                assert bad.lower() not in rp.noi_dung_cau_tra_loi.lower(), f"Rò rỉ mốc sai 512 '{bad}' ở {q}"
            if "hộ nghèo, cận nghèo được hỗ trợ chi phí học tập" in q.lower():
                assert "doanh nghiệp" in rp.noi_dung_cau_tra_loi.lower()
                assert "chưa có đủ căn cứ" in rp.noi_dung_cau_tra_loi.lower()

    if co_2754_238:
        # G10: câu hỏi miễn/giảm học phí năm 2026 trả DA_TRA_LOI
        for q26 in (
            "Những đối tượng sinh viên nào được miễn 100% học phí năm 2026?",
            "Hồ sơ và thời gian nộp hồ sơ xin miễn giảm học phí năm 2026 như thế nào?",
        ):
            r26 = xu_ly_cau_hoi_sinh_vien(YeuCauGuiCauHoi(cau_hoi=q26, doi_tuong="SINH_VIEN"), db=db_rollback_session, nguoi_dung_xac_thuc=None)
            assert r26.co_trang_thai == "DA_TRA_LOI", f"G10 2026 fail: {q26}"
            assert "238/2025" in r26.noi_dung_cau_tra_loi

    if co_4030:
        # Bảo toàn 6/6 HBKKHT dương tính
        for qhb in (
            "Sinh viên có môn học bị điểm F hoặc bị kỷ luật có được xét học bổng khuyến khích học tập không?",
            "Tiêu chuẩn để sinh viên đạt Học bổng khuyến khích học tập loại Khá tại UTT là gì?",
            "Tiêu chuẩn điểm học tập và điểm rèn luyện để đạt Học bổng khuyến khích học tập loại Xuất sắc tại UTT?",
            "Tiêu chuẩn điểm học tập và điểm rèn luyện để đạt Học bổng khuyến khích học tập loại Giỏi?",
            "Sinh viên K74 muốn đạt Học bổng khuyến khích học tập loại Giỏi cần tiêu chuẩn gì?",
            "Sinh viên K75 muốn đạt Học bổng khuyến khích học tập loại Khá cần tiêu chuẩn gì?",
        ):
            rhb = xu_ly_cau_hoi_sinh_vien(YeuCauGuiCauHoi(cau_hoi=qhb, doi_tuong="SINH_VIEN"), db=db_rollback_session, nguoi_dung_xac_thuc=None)
            assert rhb.co_trang_thai == "DA_TRA_LOI", f"HBKKHT fail: {qhb}"
