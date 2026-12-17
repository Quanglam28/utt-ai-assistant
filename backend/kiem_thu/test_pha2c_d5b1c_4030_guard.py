"""
Kiểm thử Pha 2C-D5b-1c — Khắc phục 4 lỗi Runtime Guard G1-G4 cho 4030/QĐ-ĐHCNGTVT:
- G1: Nhận diện TBCHT và chuẩn hóa dấu phẩy/chấm thập phân (2,50 = 2.50; 3,20 = 3.20; 3,60 = 3.60)
- G2: Phân loại HBKKHT với học bổng đầu vào, Thủ khoa/Á khoa, HSG quốc gia/quốc tế, doanh nghiệp, khen thưởng tốt nghiệp + tách đa ý định không chặn máy móc
- G3: Phân biệt HBKKHT với miễn giảm học phí / hỗ trợ chi phí học tập / hộ nghèo, cận nghèo (bảo vệ cc86bb2f)
- G4: Không nhầm ĐKHP / lịch mở đăng ký kỳ phụ hè (CH-017) với 4030; bảo toàn guard CH-025
"""

from __future__ import annotations

import os
from unittest.mock import patch

import pytest

os.environ.setdefault("MOI_TRUONG", "staging")
os.environ.setdefault("BAT_LLM", "False")
os.environ.setdefault("GEMINI_API_KEY", "")
os.environ.setdefault("FAISS_ACTIVE", "False")
os.environ.setdefault("DONG_BANG_KHO_TRI_THUC", "True")
os.environ.setdefault("CHE_DO_CHIA_DOAN_BO_NHO", "DIEU_KHOAN_LIEN_TRANG")
os.environ.setdefault("BAT_SUBCHUNK_DIEU", "False")
os.environ.setdefault("CHE_DO_XAC_MINH_TEP_GOC", "DB_ONLY")
os.environ.setdefault("BAT_BUOC_TEP_GOC_TU_DB", "True")

from kiem_thu.conftest import tao_phien_kiem_thu_rollback
from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien
from ung_dung.luoc_do.khuon_mau import YeuCauGuiCauHoi
from ung_dung.mo_hinh.csdl import TaiLieu, TepTaiLieu
from ung_dung.tien_ich.phan_dinh_khoa import (
    doan_phu_hop_khoa,
    kiem_tra_chu_de_va_doi_tuong_hop_le,
    nhan_dien_khoa_tuyen_sinh,
    phan_loai_cau_hoi_thoi_khoa_bieu,
    tach_y_dinh_thong_minh,
)

_MAU_TRANG_3_4030 = """
QUY ĐỊNH XÉT, CẤP HỌC BỔNG KHUYẾN KHÍCH HỌC TẬP ĐỐI VỚI SINH VIÊN HỆ CHÍNH QUY
(Ban hành kèm theo Quyết định số: 4030/QĐ- ĐHCNGTVT ngày 06 tháng 6 năm 2024)
Điều 2. Tiêu chuẩn và mức xét, cấp học bổng khuyến khích học tập
Sinh viên đủ điều kiện được xét, cấp HBKKHT khi đạt được các điều kiện sau đây:
a) Có điểm trung bình chung học tập (TBCHT) đạt loại Khá trở lên;
b) Có điểm TBCHT của học kỳ xét học bổng tính theo kết quả đánh giá học phần ở lần thi thứ nhất và đạt từ D+ trở lên;
c) Số tín chỉ đăng ký trong kỳ xét tối thiểu 15 tín chỉ trở lên;
d) Có điểm rèn luyện từ loại khá trở lên;
e) Không vi phạm kỷ luật từ khiển trách trở lên trong học kỳ xét HBKKHT.
"""

_MAU_TRANG_4_4030 = """
Xếp loại học bổng, tiêu chuẩn xét và mức cấp HBKKHT:
1. Học bổng loại Khá: Điểm TBCHT đạt từ 2,50 đến 3,19; Điểm rèn luyện đạt loại khá trở lên.
Mức cấp: Bằng 100% mức học phí tín chỉ đối với hệ đào tạo sinh viên đang theo học nhân với số tín chỉ tính học bổng của học kỳ.
2. Học bổng loại Giỏi: Điểm TBCHT đạt từ 3,20 đến 3,59; Điểm rèn luyện đạt loại tốt trở lên.
Mức học bổng bằng 110% mức học bổng loại Khá.
3. HB loại Xuất sắc: Điểm TBCHT đạt từ 3,60 đến 4,00; Điểm rèn luyện đạt loại Xuất sắc.
Mức học bổng bằng 120% mức học bổng loại Khá.
Điều 4. Quỹ học bổng khuyến khích học tập
"""

_MAU_TRANG_5_4030 = """
Điều 5. Trách nhiệm thi hành
1. Giáo viên chủ nhiệm: Trong thời gian tối đa 01 tuần kể từ khi bắt đầu học kỳ mới...
3. Phòng Đào tạo: Trong thời gian tối đa 03 tuần kể từ khi bắt đầu học kỳ mới...
4. Phòng Tài chính - Kế toán: Việc chi trả học bổng cho sinh viên chậm nhất 01 tuần sau khi có Quyết định.
"""


@pytest.fixture(scope="module")
def db_rollback_session():
    with tao_phien_kiem_thu_rollback() as session:
        yield session


def test_g1_tbcht_va_chuan_hoa_dau_phay_cham_khong_lam_tron():
    doan_p4 = {"so_hieu": "4030/QĐ-ĐHCNGTVT", "noi_dung": _MAU_TRANG_4_4030}
    doan_p3_p4 = {"so_hieu": "4030/QĐ-ĐHCNGTVT", "noi_dung": _MAU_TRANG_3_4030 + "\n" + _MAU_TRANG_4_4030}

    for cau_hoi in [
        "Tiêu chuẩn để sinh viên đạt Học bổng khuyến khích học tập loại Khá tại UTT là gì?",
        "Tiêu chuẩn điểm học tập và điểm rèn luyện để đạt Học bổng khuyến khích học tập loại Giỏi?",
        "Tiêu chuẩn điểm học tập và điểm rèn luyện để đạt Học bổng khuyến khích học tập loại Xuất sắc tại UTT?",
        "Sinh viên có TBCHT 2,50 và điểm rèn luyện loại khá có đạt học bổng KKHT loại Khá không?",
        "Sinh viên có GPA 3.20 thì tiêu chuẩn học bổng khuyến khích học tập loại Giỏi gồm những điều kiện gì?",
    ]:
        assert kiem_tra_chu_de_va_doi_tuong_hop_le(cau_hoi, doan_p4) is True
        assert kiem_tra_chu_de_va_doi_tuong_hop_le(cau_hoi, doan_p3_p4) is True

    # Không nhận đoạn thiếu đúng hạng mục hoặc nhầm hạng mức (ví dụ chỉ có mức Khá 2,50 nhưng hỏi Xuất sắc)
    doan_chi_kha = {"so_hieu": "4030/QĐ-ĐHCNGTVT", "noi_dung": "Học bổng loại Khá: Điểm TBCHT đạt từ 2,50 đến 3,19."}
    assert kiem_tra_chu_de_va_doi_tuong_hop_le(
        "Tiêu chuẩn đạt Học bổng khuyến khích học tập loại Xuất sắc tại UTT?", doan_chi_kha
    ) is False

    # Không suy ra điều kiện học bổng từ đoạn chỉ nêu con số GPA không thuộc quy định học bổng
    doan_gpa_khong_hb = {"so_hieu": "1710/QĐ-ĐHCNGTVT", "noi_dung": "Điểm trung bình tích lũy 2,50 đạt xếp loại khá."}
    assert kiem_tra_chu_de_va_doi_tuong_hop_le(
        "GPA 2.50 có được xét học bổng khuyến khích học tập loại Khá không?", doan_gpa_khong_hb
    ) is False

    # Phạm vi khóa: 4030 áp dụng chung cho hệ chính quy (cả K74 và K75+), không bị khóa bởi rule K75+ của 1710
    assert doan_phu_hop_khoa("4030/QĐ-ĐHCNGTVT", nhan_dien_khoa_tuyen_sinh("Sinh viên K74 xét HBKKHT thế nào?")) is True
    assert doan_phu_hop_khoa("4030/QĐ-ĐHCNGTVT", nhan_dien_khoa_tuyen_sinh("Sinh viên K75 xét HBKKHT thế nào?")) is True


def test_g2_phan_loai_loai_hoc_bong_va_da_y_dinh_khong_chan_may_moc():
    doan_p3_p4 = {"so_hieu": "4030/QĐ-ĐHCNGTVT", "noi_dung": _MAU_TRANG_3_4030 + "\n" + _MAU_TRANG_4_4030}

    out_of_scope_queries = [
        "Trường UTT có chính sách học bổng đầu vào nào dành cho học sinh giỏi quốc gia, quốc tế?",
        "Thủ khoa và Á khoa kỳ tuyển sinh đại học vào UTT nhận được mức học bổng đầu vào như thế nào?",
        "Học bổng tài trợ doanh nghiệp năm 2026 tại UTT xét theo điều kiện nào?",
        "Sinh viên tốt nghiệp loại Giỏi và Xuất sắc tại UTT nhận được chính sách khen thưởng gì?",
        "Sinh viên đạt giải KHKT quốc tế được học bổng gì khi vào UTT?",
    ]
    for q in out_of_scope_queries:
        assert kiem_tra_chu_de_va_doi_tuong_hop_le(q, doan_p3_p4) is False, f"Phải chặn 4030 cho câu: {q}"

    # Multi-intent tách rành mạch vế HBKKHT (có nguồn 4030) và vế học bổng Thủ khoa đầu vào (thiếu nguồn)
    cau_hoi_hon_hop = "Điều kiện đạt học bổng khuyến khích học tập loại Khá và học bổng Thủ khoa đầu vào của UTT là gì?"
    cac_ve = tach_y_dinh_thong_minh(cau_hoi_hon_hop)
    assert len(cac_ve) == 2
    assert kiem_tra_chu_de_va_doi_tuong_hop_le(cac_ve[0], doan_p3_p4) is True
    assert kiem_tra_chu_de_va_doi_tuong_hop_le(cac_ve[1], doan_p3_p4) is False


def test_g3_phan_biet_4030_voi_mghp_ho_tro_chi_phi_va_bao_ve_cc86bb2f():
    doan_p3_p4 = {"so_hieu": "4030/QĐ-ĐHCNGTVT", "noi_dung": _MAU_TRANG_3_4030 + "\n" + _MAU_TRANG_4_4030}

    policy_queries = [
        "Những đối tượng sinh viên nào được miễn 100% học phí theo quy định chế độ chính sách?",
        "Con em thương binh, bệnh binh học tại UTT được hưởng chính sách miễn giảm học phí thế nào?",
        "Hồ sơ và thời gian nộp hồ sơ xin miễn giảm học phí cho sinh viên UTT như thế nào?",
        "Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao?",
        "Sinh viên khuyết tật học tại UTT được hỗ trợ chi phí học tập và miễn giảm học phí như thế nào?",
    ]
    for q in policy_queries:
        assert kiem_tra_chu_de_va_doi_tuong_hop_le(q, doan_p3_p4) is False, f"Phải chặn 4030 cho chính sách: {q}"

    # Không tách rời 'học bổng ra sao' khỏi 'hộ nghèo, cận nghèo' trong cc86bb2f
    assert tach_y_dinh_thong_minh(
        "Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao?"
    ) == []


def test_g4_khong_nham_dkhp_ky_phu_he_voi_4030_va_bao_toan_ch025():
    doan_p4_p5 = {"so_hieu": "4030/QĐ-ĐHCNGTVT", "noi_dung": _MAU_TRANG_4_4030 + "\n" + _MAU_TRANG_5_4030}

    for q_dkhp in [
        "Thời gian ĐKHP kỳ phụ hè cho sv khóa 73 khi nào mở?",
        "Lịch mở đăng ký học phần học kỳ hè năm nay bắt đầu khi nào?",
        "Sinh viên đăng ký môn học kỳ phụ cần nộp đơn khi nào?",
    ]:
        assert kiem_tra_chu_de_va_doi_tuong_hop_le(q_dkhp, doan_p4_p5) is False

    # Giữ nguyên bảo vệ CH-025
    q_ch025 = "Thời khóa biểu chi tiết của lớp Công nghệ thông tin 74 khóa sau?"
    assert phan_loai_cau_hoi_thoi_khoa_bieu(q_ch025) == "LICH_HOC_CU_THE"
    assert kiem_tra_chu_de_va_doi_tuong_hop_le(q_ch025, doan_p4_p5) is False


def test_e2e_db_only_hien_trang_va_bao_ve_am_tinh(db_rollback_session):
    """
    Chạy trên DB hiện tại qua savepoint rollback:
    - Luôn bảo đảm toàn bộ 9 ca âm tính (cc86bb2f, CH-017, CH-025, đầu vào, Thủ khoa, doanh nghiệp, tốt nghiệp, MGHP, con TB)
      và STT 52 / STT 91 trả THIEU_CAN_CU.
    - Nếu DB hiện tại CHƯA có tệp PDF 4030 (như Staging 5435 hoặc 5438 trước Apply/sau Undo): 4 Q&A 512 vẫn bị chặn.
    - Nếu DB hiện tại ĐÃ nạp 4030 + PDF 4030 (như 5438 sau Apply thử nghiệm): 6/6 dương tính HBKKHT PASS và mixed query tách 2 vế đúng.
    """
    co_4030_vat_ly = bool(
        db_rollback_session.query(TepTaiLieu)
        .join(TaiLieu, TaiLieu.ma_tai_lieu == TepTaiLieu.phien_ban_id, isouter=True)
        .filter(TepTaiLieu.duong_dan_luu == "du_lieu/QUYET_DINH_4030_QD_DHCNGTVT.pdf")
        .first()
    )

    co_2754_238_vat_ly = (
        db_rollback_session.query(TepTaiLieu)
        .filter(
            TepTaiLieu.duong_dan_luu.in_([
                "du_lieu/QUYET_DINH_2754_QD_DHCNGTVT.pdf",
                "du_lieu/NGHI_DINH_238_2025_ND_CP.pdf",
            ])
        )
        .count()
        == 2
    )

    mghp_questions = {
        "Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao?",
        "Những đối tượng sinh viên nào được miễn 100% học phí theo quy định chế độ chính sách?",
        "Con em thương binh, bệnh binh học tại UTT được hưởng chính sách miễn giảm học phí thế nào?",
    }
    neg_questions = [
        "Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao?",
        "Thời gian ĐKHP kỳ phụ hè cho sv khóa 73 khi nào mở?",
        "Thời khóa biểu chi tiết của lớp Công nghệ thông tin 74 khóa sau?",
        "Trường UTT có chính sách học bổng đầu vào nào dành cho học sinh giỏi quốc gia, quốc tế?",
        "Thủ khoa và Á khoa kỳ tuyển sinh đại học vào UTT nhận được mức học bổng đầu vào như thế nào?",
        "Sinh viên tốt nghiệp loại Giỏi và Xuất sắc tại UTT nhận được chính sách khen thưởng gì?",
        "Học bổng tài trợ doanh nghiệp năm 2026 tại UTT xét theo điều kiện nào?",
        "Những đối tượng sinh viên nào được miễn 100% học phí theo quy định chế độ chính sách?",
        "Con em thương binh, bệnh binh học tại UTT được hưởng chính sách miễn giảm học phí thế nào?",
    ]
    for q in neg_questions:
        r = xu_ly_cau_hoi_sinh_vien(YeuCauGuiCauHoi(cau_hoi=q, doi_tuong="SINH_VIEN"), db=db_rollback_session, nguoi_dung_xac_thuc=None)
        if co_2754_238_vat_ly and q in mghp_questions:
            assert r.co_trang_thai == "DA_TRA_LOI", f"MGHP 2754/238 fail sau Apply: {q} -> {r.co_trang_thai}"
            so_hieus = [getattr(td, "so_hieu_tai_lieu", "") or "" for td in r.danh_sach_trich_dan]
            assert any("2754" in sh or "238" in sh for sh in so_hieus), f"Thiếu trích dẫn 2754/238 cho {q}: {so_hieus}"
            assert all("4030" not in sh for sh in so_hieus), f"Rò rỉ trích dẫn 4030 cho {q}: {so_hieus}"
            for bad in ("81%", "21%", "50% đến 70%", "Phòng Công tác HSSV", "30 ngày", "512/QD"):
                assert bad.lower() not in r.noi_dung_cau_tra_loi.lower(), f"Rò rỉ mốc sai 512 '{bad}' ở {q}"
        else:
            assert r.co_trang_thai == "THIEU_CAN_CU", f"Ca âm tính bị lọt trên DB: {q} -> {r.co_trang_thai}"
            assert len(r.danh_sach_trich_dan) == 0

    pos_questions = [
        "Sinh viên có môn học bị điểm F hoặc bị kỷ luật có được xét học bổng khuyến khích học tập không?",
        "Tiêu chuẩn để sinh viên đạt Học bổng khuyến khích học tập loại Khá tại UTT là gì?",
        "Tiêu chuẩn điểm học tập và điểm rèn luyện để đạt Học bổng khuyến khích học tập loại Xuất sắc tại UTT?",
        "Tiêu chuẩn điểm học tập và điểm rèn luyện để đạt Học bổng khuyến khích học tập loại Giỏi?",
    ]
    if not co_4030_vat_ly:
        for q in pos_questions:
            r = xu_ly_cau_hoi_sinh_vien(YeuCauGuiCauHoi(cau_hoi=q, doi_tuong="SINH_VIEN"), db=db_rollback_session, nguoi_dung_xac_thuc=None)
            assert r.co_trang_thai == "THIEU_CAN_CU"
            assert len(r.danh_sach_trich_dan) == 0
    else:
        for q in pos_questions + [
            "Sinh viên K74 muốn đạt Học bổng khuyến khích học tập loại Giỏi cần tiêu chuẩn gì?",
            "Sinh viên K75 muốn đạt Học bổng khuyến khích học tập loại Khá cần tiêu chuẩn gì?",
        ]:
            r = xu_ly_cau_hoi_sinh_vien(YeuCauGuiCauHoi(cau_hoi=q, doi_tuong="SINH_VIEN"), db=db_rollback_session, nguoi_dung_xac_thuc=None)
            assert r.co_trang_thai == "DA_TRA_LOI", f"HBKKHT fail sau Apply 4030: {q}"
            assert any("4030" in c.so_hieu_tai_lieu and c.da_xac_minh_tep_goc for c in r.danh_sach_trich_dan)

        # Kiểm định câu hỏi hỗn hợp không bị chặn máy móc vế 4030
        r_mix = xu_ly_cau_hoi_sinh_vien(
            YeuCauGuiCauHoi(
                cau_hoi="Điều kiện đạt học bổng khuyến khích học tập loại Khá và học bổng Thủ khoa đầu vào của UTT là gì?",
                doi_tuong="SINH_VIEN",
            ),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert r_mix.co_trang_thai == "DA_TRA_LOI"
        assert "4030" in r_mix.noi_dung_cau_tra_loi and "chưa có đủ căn cứ xác thực" in r_mix.noi_dung_cau_tra_loi.lower()
        assert "100%" in r_mix.noi_dung_cau_tra_loi or "2,50" in r_mix.noi_dung_cau_tra_loi
        assert all("4030" in c.so_hieu_tai_lieu for c in r_mix.danh_sach_trich_dan)
