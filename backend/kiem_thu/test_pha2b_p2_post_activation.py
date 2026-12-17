"""
Kiểm thử hậu kích hoạt Pha 2B-P2c trên Staging (Savepoint Rollback + READ ONLY before/after = 0 ghi):
- Xác nhận đúng 8 UUID loại A là CON_HIEU_LUC và 27 Q&A còn lại giữ CHO_RA_SOAT (gồm STT 91).
- Xác nhận 8/8 câu loại A trả lời DA_TRA_LOI cho K75+, 75DCHT22001 và câu hỏi chung.
- Xác nhận K73, K74, Trước K75, 73DCHT20123, 74DCHT21001, SO_SANH và Từ xa bị chặn THIEU_CAN_CU.
- Xác nhận 5 câu rủi ro (STT 94, 59, 14, 88, 91) và tài liệu nội bộ 102/QC tiếp tục bị chặn.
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
from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien, tim_kiem_kho_hoi_dap
from ung_dung.luoc_do.khuon_mau import YeuCauGuiCauHoi
from ung_dung.mo_hinh.csdl import KhoHoiDap
from ung_dung.tien_ich.tu_dien import chuan_hoa_cau_hoi

UUIDS_8_LOAI_A = [
    "dea7c68a-59cc-402c-b180-36f26edb0257",  # STT 13
    "3ad10334-d677-4a95-a584-c47db43eaf95",  # STT 70
    "a8684a92-f6a6-4738-84dd-a1f173023e1b",  # STT 83
    "1bb98959-1553-49a2-a0fb-ce4c36a4d4fe",  # STT 85
    "ead23672-c7e4-4078-9924-6c39a6cf382a",  # STT 96
    "5db03556-61e1-4eeb-b17d-a4ba2b620733",  # STT 140
    "4c2cf9a4-e070-44ad-b7f7-4109df926c25",  # STT 141
    "199c133b-47c5-4396-b45b-5909fe80a916",  # STT 145
]


@pytest.fixture(scope="module")
def db_rollback_session():
    with tao_phien_kiem_thu_rollback() as session:
        yield session


def test_post_p2c_123_active_27_review_and_8_k75_plus_pass(db_rollback_session):
    from kiem_thu.conftest import xac_minh_ho_so_trang_thai_pha2c

    xac_minh_ho_so_trang_thai_pha2c(db_rollback_session)

    target_rows = db_rollback_session.query(KhoHoiDap).filter(KhoHoiDap.ma_qa.in_(UUIDS_8_LOAI_A)).all()
    assert len(target_rows) == 8
    assert all(r.trang_thai_hieu_luc == "CON_HIEU_LUC" for r in target_rows)

    for r in target_rows:
        for q_ok in (
            r.cau_hoi,
            f"Sinh viên K75 hỏi: {r.cau_hoi}",
            f"Em mã SV 75DCHT22001 hỏi: {r.cau_hoi}",
        ):
            resp = xu_ly_cau_hoi_sinh_vien(
                yeu_cau=YeuCauGuiCauHoi(cau_hoi=q_ok, doi_tuong="SINH_VIEN"),
                db=db_rollback_session,
                nguoi_dung_xac_thuc=None,
            )
            assert resp.co_trang_thai == "DA_TRA_LOI", f"Bị chặn nhầm sau kích hoạt ({r.ma_qa}): {q_ok}"
            assert resp.danh_sach_trich_dan and all(td.so_hieu_tai_lieu == "1710/QĐ-ĐHCNGTVT" for td in resp.danh_sach_trich_dan)


@pytest.mark.parametrize("qa_id", UUIDS_8_LOAI_A)
def test_post_p2c_wrong_cohort_comparison_distance_blocked(db_rollback_session, qa_id):
    row = db_rollback_session.query(KhoHoiDap).filter(KhoHoiDap.ma_qa == qa_id).first()
    assert row is not None
    for tag, q_blk in (
        ("K73", f"Sinh viên K73 hỏi: {row.cau_hoi}"),
        ("K74", f"Sinh viên khóa 74 hỏi: {row.cau_hoi}"),
        ("TRUOC_K75", f"Trước K75 thì {row.cau_hoi}"),
        ("MSV_73", f"Em mã SV 73DCHT20123 hỏi: {row.cau_hoi}"),
        ("MSV_74", f"Em mã SV 74DCHT21001 hỏi: {row.cau_hoi}"),
        ("SO_SANH", f"So sánh K74 và K75: {row.cau_hoi}"),
        ("TU_XA", f"Hệ đào tạo từ xa: {row.cau_hoi}"),
    ):
        resp = xu_ly_cau_hoi_sinh_vien(
            yeu_cau=YeuCauGuiCauHoi(cau_hoi=q_blk, doi_tuong="SINH_VIEN"),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp.co_trang_thai == "THIEU_CAN_CU", f"Lọt biến thể {tag} trên {qa_id}: {resp.noi_dung_cau_tra_loi}"


def test_post_p2c_27_review_excluded_and_5_risk_and_rbac(db_rollback_session):
    from kiem_thu.conftest import xac_minh_ho_so_trang_thai_pha2c

    hold_rows = xac_minh_ho_so_trang_thai_pha2c(db_rollback_session)["hold_rows"]
    hold_ids = {str(r.ma_qa) for r in hold_rows}
    assert "07185dd2-2d22-4869-91a7-ac3b06b21355" in hold_ids  # STT 91

    for r in hold_rows:
        khop = tim_kiem_kho_hoi_dap(r.cau_hoi, chuan_hoa_cau_hoi(r.cau_hoi), "SINH_VIEN", db_rollback_session, ["CONG_KHAI"])
        if khop:
            assert str(khop["ma_qa"]) not in hold_ids

    for q_bank in (
        "Số tài khoản ngân hàng chính thức để sinh viên nộp học phí UTT là số nào?",
        "Phụ huynh có thể nộp học phí thay cho con qua chuyển khoản ngân hàng không?",
        "Cú pháp chuẩn ghi nội dung chuyển khoản khi sinh viên nộp học phí qua Internet Banking là gì?",
    ):
        r_b = xu_ly_cau_hoi_sinh_vien(YeuCauGuiCauHoi(cau_hoi=q_bank, doi_tuong="SINH_VIEN"), db=db_rollback_session, nguoi_dung_xac_thuc=None)
        assert r_b.co_trang_thai == "THIEU_CAN_CU" and r_b.danh_sach_trich_dan == []
        for stk in ("1460201018989", "22010000888999", "1400 206 038 522"):
            assert stk not in r_b.noi_dung_cau_tra_loi

    r_88 = xu_ly_cau_hoi_sinh_vien(
        YeuCauGuiCauHoi(cau_hoi="Sinh viên nợ học phí quá hạn sẽ bị áp dụng các biện pháp xử lý học vụ như thế nào?", doi_tuong="SINH_VIEN"),
        db=db_rollback_session, nguoi_dung_xac_thuc=None,
    )
    assert "108/tb" not in r_88.noi_dung_cau_tra_loi.lower()

    r_91 = xu_ly_cau_hoi_sinh_vien(
        YeuCauGuiCauHoi(cau_hoi="Sinh viên K74 xếp loại học lực yếu chỉ được đăng ký tối đa bao nhiêu tín chỉ trong học kỳ tiếp theo?", doi_tuong="SINH_VIEN"),
        db=db_rollback_session, nguoi_dung_xac_thuc=None,
    )
    assert r_91.co_trang_thai == "THIEU_CAN_CU" and "368" not in r_91.noi_dung_cau_tra_loi

    r_102 = xu_ly_cau_hoi_sinh_vien(
        YeuCauGuiCauHoi(cau_hoi="Định mức thanh toán công tác phí nội bộ cho cán bộ đi công tác ngoại tỉnh (Quy chế chi tiêu nội bộ 102)?", doi_tuong="SINH_VIEN"),
        db=db_rollback_session, nguoi_dung_xac_thuc=None,
    )
    assert r_102.co_trang_thai == "THIEU_CAN_CU" and r_102.danh_sach_trich_dan == []


def test_post_p2d_negative_procedure_and_multi_intent_not_hijacked_by_qa_fuzzy(db_rollback_session):
    """Kiểm thử âm tính & hồi quy P2d:
    1. Câu hỏi thủ tục/quy trình không được trả lời chỉ bằng Q&A điều kiện (phải truy xuất đầy đủ Điều 15 Khoản 4, 5: 02 tuần / 04 tuần).
    2. Câu hỏi đa ý định không bị Q&A đơn chủ đề nuốt mất vế khác (phải giải đáp cả cảnh báo học tập 50%/24/04 lần và thời gian bảo lưu tối đa).
    3. Guard BoDanhGiaCanCu.kiem_tra_ung_vien_qa trực tiếp từ chối Q&A đơn chủ đề / thiếu thủ tục.
    4. Câu hỏi đơn giản về điều kiện bảo lưu cho K75+ vẫn trả lời đúng từ Q&A đã kích hoạt.
    """
    from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
    from ung_dung.tao_cau_tra_loi.ung_vien_rag import chuan_hoa_ung_vien_qa

    q_thu_tuc = "Thủ tục đăng ký bảo lưu kết quả học tập của sinh viên UTT"
    assert tim_kiem_kho_hoi_dap(q_thu_tuc, chuan_hoa_cau_hoi(q_thu_tuc), "SINH_VIEN", db_rollback_session, ["CONG_KHAI"]) is None
    resp_tt = xu_ly_cau_hoi_sinh_vien(
        YeuCauGuiCauHoi(cau_hoi=q_thu_tuc, doi_tuong="SINH_VIEN"),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert resp_tt.co_trang_thai == "DA_TRA_LOI"
    assert any(c.so_trang == 25 and "1710" in c.so_hieu_tai_lieu for c in resp_tt.danh_sach_trich_dan)
    ans_tt = resp_tt.noi_dung_cau_tra_loi.lower()
    assert "tối thiểu 01 học kỳ" in ans_tt and "02 tuần" in ans_tt and "04 tuần" in ans_tt

    # Kiểm định trực tiếp guard từ chối biến thể lệch ý định trên Q&A thời lượng (ngay cả khi biến thể có chuỗi giống hệt câu hỏi thủ tục)
    from kiem_thu.conftest import xac_minh_ho_so_trang_thai_pha2c
    from ung_dung.tien_ich.phan_dinh_khoa import kiem_tra_khop_y_dinh_va_chu_de_qa

    ho_so_p2c = xac_minh_ho_so_trang_thai_pha2c(db_rollback_session)
    row_109 = db_rollback_session.query(KhoHoiDap).filter(KhoHoiDap.ma_qa == "56911e66-c82c-4e42-9308-f658fb9f4c3c").first()
    assert row_109 is not None
    assert kiem_tra_khop_y_dinh_va_chu_de_qa(q_thu_tuc, row_109.cau_tra_loi, row_109.cau_hoi)[0] is False

    q_canh_bao = "Sinh viên bị cảnh báo học tập trong trường hợp nào"
    khop_cb = tim_kiem_kho_hoi_dap(q_canh_bao, chuan_hoa_cau_hoi(q_canh_bao), "SINH_VIEN", db_rollback_session, ["CONG_KHAI"])
    if ho_so_p2c["stage"] == "P2C_D2B_BASELINE":
        assert khop_cb is None
    else:
        assert khop_cb is not None and str(khop_cb["ma_qa"]) == "da390703-e30a-4f03-a85f-61ee3f3f0e56"

    q_mi = "Sinh viên bị cảnh báo học tập trong trường hợp nào và thời gian nghỉ học tạm thời tối đa kéo dài bao lâu?"
    resp_mi = xu_ly_cau_hoi_sinh_vien(
        YeuCauGuiCauHoi(cau_hoi=q_mi, doi_tuong="SINH_VIEN"),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert resp_mi.co_trang_thai == "DA_TRA_LOI"
    ans_mi = resp_mi.noi_dung_cau_tra_loi.lower()
    assert "50%" in ans_mi and "24" in ans_mi and "04 lần" in ans_mi and "02 lần" in ans_mi
    assert {c.so_trang for c in resp_mi.danh_sach_trich_dan} >= {3, 22, 25}

    q_dk = "Điều kiện để sinh viên được xin nghỉ học tạm thời (bảo lưu kết quả học tập) tại UTT là gì?"
    khop_dk = tim_kiem_kho_hoi_dap(q_dk, chuan_hoa_cau_hoi(q_dk), "SINH_VIEN", db_rollback_session, ["CONG_KHAI"])
    assert khop_dk is not None and str(khop_dk["ma_qa"]) == "5db03556-61e1-4eeb-b17d-a4ba2b620733"
    uv_dk = chuan_hoa_ung_vien_qa(khop_dk)
    assert BoDanhGiaCanCu.kiem_tra_ung_vien_qa(q_dk, uv_dk, ["CONG_KHAI"])[0] is True
    assert BoDanhGiaCanCu.kiem_tra_ung_vien_qa(q_thu_tuc, uv_dk, ["CONG_KHAI"])[0] is False
    assert BoDanhGiaCanCu.kiem_tra_ung_vien_qa(q_mi, uv_dk, ["CONG_KHAI"])[0] is False
    assert BoDanhGiaCanCu.kiem_tra_ung_vien_qa(q_canh_bao, uv_dk, ["CONG_KHAI"])[0] is False
    assert xu_ly_cau_hoi_sinh_vien(
        YeuCauGuiCauHoi(cau_hoi=q_dk, doi_tuong="SINH_VIEN"),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    ).co_trang_thai == "DA_TRA_LOI"


def test_post_d3b_r2_tu_xa_scope_separation_negative_and_positive(db_rollback_session):
    """
    Kiểm thử Pha 2C-D3b-R2:
    1) Người hỏi đang học hệ đào tạo từ xa hoặc hỏi quy định cho hệ từ xa -> không được áp dụng nhầm QĐ 1710 / STT 74 -> THIEU_CAN_CU
       trên cả QA_EXACT, QA_FUZZY, BM25 và nhánh đa ý định.
    2) Sinh viên chính quy K75+ hỏi về việc chuyển từ chính quy sang hình thức đào tạo từ xa khi bị buộc thôi học / không tốt nghiệp -> DA_TRA_LOI từ 1710.
    """
    from ung_dung.tien_ich.phan_dinh_khoa import phan_loai_pham_vi_tu_xa

    for q_neg in (
        "Hệ đào tạo từ xa: Sinh viên bị buộc thôi học trong những trường hợp cụ thể nào theo quy chế tín chỉ UTT?",
        "Hệ đào tạo từ xa bị buộc thôi học trong trường hợp nào?",
        "Sinh viên đang học từ xa bị cảnh báo học vụ bao nhiêu lần thì buộc thôi học?",
        "Tôi là sinh viên hệ từ xa, thời gian học tối đa là bao lâu?",
        "Sinh viên học từ xa được đăng ký tối đa bao nhiêu tín chỉ?",
        "Tôi là sinh viên hệ từ xa, thời gian học tối đa là bao lâu và bị cảnh báo bao nhiêu lần thì buộc thôi học?",
    ):
        assert phan_loai_pham_vi_tu_xa(q_neg) == "AP_DUNG_HE_TU_XA", q_neg
        assert tim_kiem_kho_hoi_dap(q_neg, chuan_hoa_cau_hoi(q_neg), "SINH_VIEN", db_rollback_session, ["CONG_KHAI"]) is None
        resp_neg = xu_ly_cau_hoi_sinh_vien(
            YeuCauGuiCauHoi(cau_hoi=q_neg, doi_tuong="SINH_VIEN"),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp_neg.co_trang_thai == "THIEU_CAN_CU", f"Lọt câu từ xa '{q_neg}': {resp_neg.noi_dung_cau_tra_loi}"
        assert resp_neg.danh_sach_trich_dan == []

    for q_pos, exp_pages in (
        (
            "Sinh viên đại học chính quy K75 bị buộc thôi học có được bảo lưu kết quả và xin xét chuyển sang hình thức đào tạo từ xa không?",
            {22},
        ),
        (
            "Sinh viên chính quy K75 không tốt nghiệp có thể làm đơn xin chuyển sang đào tạo từ xa theo Quy chế 1710 không?",
            {24},
        ),
    ):
        assert phan_loai_pham_vi_tu_xa(q_pos) == "CHUYEN_SANG_TU_XA", q_pos
        resp_pos = xu_ly_cau_hoi_sinh_vien(
            YeuCauGuiCauHoi(cau_hoi=q_pos, doi_tuong="SINH_VIEN"),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp_pos.co_trang_thai == "DA_TRA_LOI", f"Chặn nhầm ca chuyển sang từ xa '{q_pos}': {resp_pos.noi_dung_cau_tra_loi}"
        assert exp_pages.issubset({c.so_trang for c in resp_pos.danh_sach_trich_dan})
        assert all("1710" in c.so_hieu_tai_lieu and c.da_xac_minh_tep_goc for c in resp_pos.danh_sach_trich_dan)
