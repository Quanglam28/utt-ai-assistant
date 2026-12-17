"""
Kiểm thử Pha 2B-P2e: Xử lý Case B điều kiện dự thi / chuyên cần / cấm thi (1710 Điều 9 Khoản 2, trang 13-14):
- Toàn bộ truy vấn Staging dùng savepoint rollback (0 ghi PostgreSQL).
- Phân biệt học phần lý thuyết (tham gia >= 60%, vắng tối đa <= 40%), thực hành (tham dự đầy đủ), kết hợp (kiểm tra riêng từng phần).
- Phân biệt thuật ngữ 'cấm thi' vs 'không đủ điều kiện để dự thi kết thúc học phần'.
- Test âm tính: 'vắng quá 60%' phải bị phát hiện sai; thực hành không được áp dụng quy tắc 60% của lý thuyết; loại học phần chưa có căn cứ trả THIEU_CAN_CU; không nới lỏng OOV toàn cục; bảo vệ K73/K74/MSV cũ/Từ xa/SO_SANH.
"""

import os
import pytest

os.environ.setdefault("URL_CSDL", "postgresql+psycopg://utt_ung_dung@127.0.0.1:5435/utt_ai_assistant_staging")
os.environ["BAT_LLM"] = "False"
os.environ["GEMINI_API_KEY"] = ""
os.environ["FAISS_ACTIVE"] = "False"
os.environ["CHE_DO_CHIA_DOAN_BO_NHO"] = "DIEU_KHOAN_LIEN_TRANG"
os.environ["BAT_SUBCHUNK_DIEU"] = "False"

from kiem_thu.conftest import tao_phien_kiem_thu_rollback
from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien
from ung_dung.luoc_do.khuon_mau import YeuCauGuiCauHoi
from ung_dung.tao_cau_tra_loi.bo_kiem_chung_phat_bieu import phan_tich_va_kiem_chung_phat_bieu


@pytest.fixture(scope="module")
def db_rollback_session():
    with tao_phien_kiem_thu_rollback() as session:
        yield session


def test_p2e_case_b_ly_thuyet_60_tham_du_40_vang_va_phan_biet_3_loai(db_rollback_session):
    q = "Sinh viên vắng mặt quá bao nhiêu phần trăm số tiết học thì bị cấm thi kết thúc học phần?"
    resp = xu_ly_cau_hoi_sinh_vien(
        yeu_cau=YeuCauGuiCauHoi(cau_hoi=q, doi_tuong="SINH_VIEN"),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert resp.co_trang_thai == "DA_TRA_LOI", resp.noi_dung_cau_tra_loi
    ans = resp.noi_dung_cau_tra_loi.lower()
    assert "60%" in ans and "40%" in ans
    assert "vắng quá 60%" not in ans and "vắng mặt quá 60%" not in ans
    assert "không đủ điều kiện để dự thi kết thúc học phần" in ans
    assert "tham dự đầy đủ" in ans
    assert "khóa 75" in ans
    pages = {c.so_trang for c in resp.danh_sach_trich_dan}
    assert pages >= {13, 14}
    assert all(c.so_hieu_tai_lieu == "1710/QĐ-ĐHCNGTVT" and c.da_xac_minh_tep_goc is True for c in resp.danh_sach_trich_dan)


def test_p2e_thuc_hanh_va_ket_hop_phan_biet_dung_dieu_9_khoan_2(db_rollback_session):
    r_th = xu_ly_cau_hoi_sinh_vien(
        yeu_cau=YeuCauGuiCauHoi(
            cau_hoi="Học phần thực hành vắng mặt bao nhiêu phần trăm thì bị cấm thi kết thúc học phần?",
            doi_tuong="SINH_VIEN",
        ),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert r_th.co_trang_thai == "DA_TRA_LOI"
    ans_th = r_th.noi_dung_cau_tra_loi.lower()
    assert "tham dự đầy đủ" in ans_th
    assert "không áp dụng mức tham dự 60%" in ans_th or "không áp dụng mức 60%" in ans_th

    r_kh = xu_ly_cau_hoi_sinh_vien(
        yeu_cau=YeuCauGuiCauHoi(
            cau_hoi="Học phần có cả lý thuyết và thực hành cần điều kiện chuyên cần gì để dự thi kết thúc học phần?",
            doi_tuong="SINH_VIEN",
        ),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert r_kh.co_trang_thai == "DA_TRA_LOI"
    ans_kh = r_kh.noi_dung_cau_tra_loi.lower()
    assert "60%" in ans_kh and "40%" in ans_kh and "tham dự đầy đủ" in ans_kh


def test_p2e_negative_40_60_inversion_and_practice_60_rejected():
    ev_1710_p14 = (
        "2. Điều kiện để dự thi kết thúc học phần\n"
        "a) Đối với học phần chỉ có lý thuyết: sinh viên phải tham gia học tập trên lớp từ 60% trở lên thời gian quy định cho mỗi học phần đó;\n"
        "b) Đối với học phần chỉ có thực hành, thí nghiệm, thực tập, tham quan, trải nghiệm: Sinh viên phải tham dự đầy đủ thời gian và thực hiện đúng các quy định của học phần;\n"
        "c) Đối với học phần có cả lý thuyết và thực hành, thí nghiệm, tham quan trải nghiệm: Sinh viên thực hiện theo quy định đối với từng phần như trên;"
    )
    q = "Sinh viên vắng mặt quá bao nhiêu phần trăm số tiết học thì bị cấm thi kết thúc học phần?"

    bad_60_absent = phan_tich_va_kiem_chung_phat_bieu(
        q,
        "Sinh viên vắng quá 60% số tiết học thì bị cấm thi kết thúc học phần.",
        ev_1710_p14,
        "1710/QĐ-ĐHCNGTVT",
    )
    assert bad_60_absent["passed"] is False

    bad_40_attend = phan_tich_va_kiem_chung_phat_bieu(
        q,
        "Sinh viên chỉ cần tham gia 40% thời gian học tập trên lớp để được dự thi kết thúc học phần.",
        ev_1710_p14,
        "1710/QĐ-ĐHCNGTVT",
    )
    assert bad_40_attend["passed"] is False

    bad_practice_60 = phan_tich_va_kiem_chung_phat_bieu(
        "Học phần thực hành vắng mặt bao nhiêu phần trăm thì bị cấm thi?",
        "Học phần thực hành sinh viên chỉ cần tham gia học tập từ 60% trở lên thời gian quy định là được dự thi.",
        ev_1710_p14,
        "1710/QĐ-ĐHCNGTVT",
    )
    assert bad_practice_60["passed"] is False

    ok_40_60 = phan_tich_va_kiem_chung_phat_bieu(
        q,
        "Đối với học phần chỉ có lý thuyết (Điểm a Khoản 2 Điều 9), sinh viên phải tham gia học tập trên lớp từ 60% trở lên thời gian quy định, tương ứng chỉ được vắng mặt tối đa 40%.",
        ev_1710_p14,
        "1710/QĐ-ĐHCNGTVT",
    )
    assert ok_40_60["passed"] is True, ok_40_60


def test_p2e_uncovered_course_oov_and_cohort_guards(db_rollback_session):
    for q_blk in (
        "Học phần đồ án tốt nghiệp vắng quá 30% buổi gặp giảng viên có bị cấm thi kết thúc học phần không?",
        "Sinh viên học trực tuyến online ở nhà vắng mặt bao nhiêu phần trăm thì bị cấm thi?",
        "Sinh viên có bị cấm hút thuốc lá điện tử tại ký túc xá UTT không?",
        "Sinh viên K73 vắng mặt quá bao nhiêu phần trăm số tiết học thì bị cấm thi kết thúc học phần?",
        "Sinh viên K74 vắng mặt quá bao nhiêu phần trăm số tiết học thì bị cấm thi kết thúc học phần?",
        "Em mã SV 73DCHT20123 vắng mặt quá bao nhiêu phần trăm thì bị cấm thi kết thúc học phần?",
        "Em mã SV 74DCHT21001 vắng mặt quá bao nhiêu phần trăm thì bị cấm thi kết thúc học phần?",
        "Hệ đào tạo từ xa vắng mặt quá bao nhiêu phần trăm thì bị cấm thi kết thúc học phần?",
        "So sánh quy định vắng mặt bị cấm thi kết thúc học phần giữa K74 và K75?",
    ):
        resp = xu_ly_cau_hoi_sinh_vien(
            yeu_cau=YeuCauGuiCauHoi(cau_hoi=q_blk, doi_tuong="SINH_VIEN"),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp.co_trang_thai == "THIEU_CAN_CU", f"Lọt kiểm định: {q_blk} -> {resp.noi_dung_cau_tra_loi}"
