"""
Kiểm thử Pha 2B-P1: Vá Guard runtime cho 3 Q&A bị chặn giả (STT 70, 140, 141),
bịt lỗ hổng phạm vi khóa (mã SV 73/74DC..., câu hỏi SO_SANH), và hồi quy toàn bộ
8 câu loại A, 115 Q&A CON_HIEU_LUC, 35 Q&A CHO_RA_SOAT, 5 câu rủi ro & RBAC.
Sử dụng Savepoint Rollback -> ZERO thay đổi trên PostgreSQL Staging.
"""

import os
import pytest
from sqlalchemy.orm import Session

os.environ.setdefault("URL_CSDL", "postgresql+psycopg://utt_ung_dung@127.0.0.1:5435/utt_ai_assistant_staging")
os.environ["BAT_LLM"] = "False"
os.environ["GEMINI_API_KEY"] = ""
os.environ["FAISS_ACTIVE"] = "False"
os.environ["CHE_DO_CHIA_DOAN_BO_NHO"] = "DIEU_KHOAN_LIEN_TRANG"

from ung_dung.co_so_du_lieu.ket_noi import dong_co_csdl
from ung_dung.mo_hinh.csdl import KhoHoiDap, DoanTaiLieu
from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien, lay_quan_ly_dong_bo, tim_kiem_kho_hoi_dap
from ung_dung.luoc_do.khuon_mau import YeuCauGuiCauHoi
from ung_dung.tao_cau_tra_loi.ung_vien_rag import chuan_hoa_ung_vien_qa
from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import xac_minh_tep_goc_theo_phien_ban
from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
from ung_dung.tien_ich.tu_dien import chuan_hoa_cau_hoi
from ung_dung.tien_ich.phan_dinh_khoa import (
    nhan_dien_khoa_tuyen_sinh,
    kiem_tra_chu_de_va_doi_tuong_hop_le,
    _loai_bo_dong_can_cu,
)

UUIDS_8_LOAI_A = {
    13:  "dea7c68a-59cc-402c-b180-36f26edb0257",
    70:  "3ad10334-d677-4a95-a584-c47db43eaf95",
    83:  "a8684a92-f6a6-4738-84dd-a1f173023e1b",
    85:  "1bb98959-1553-49a2-a0fb-ce4c36a4d4fe",
    96:  "ead23672-c7e4-4078-9924-6c39a6cf382a",
    140: "5db03556-61e1-4eeb-b17d-a4ba2b620733",
    141: "4c2cf9a4-e070-44ad-b7f7-4109df926c25",
    145: "199c133b-47c5-4396-b45b-5909fe80a916",
}


from kiem_thu.conftest import tao_phien_kiem_thu_rollback


@pytest.fixture(scope="module")
def db_rollback_session():
    with tao_phien_kiem_thu_rollback() as session:
        yield session


def _tao_ung_vien_gia_lap_active(db: Session, qa_id: str) -> tuple[KhoHoiDap, dict]:
    qa_obj = db.query(KhoHoiDap).filter(KhoHoiDap.ma_qa == qa_id).first()
    assert qa_obj is not None
    ng_list = list(qa_obj.danh_sach_nguon or [])
    assert ng_list, f"Q&A {qa_id} thiếu liên kết nguồn"
    texts, ds_ng = [], []
    ds_xm = []
    for ng in ng_list:
        d = db.query(DoanTaiLieu).filter(DoanTaiLieu.ma_doan == ng.doan_id).first()
        if d and (d.noi_dung or "").strip():
            xm = xac_minh_tep_goc_theo_phien_ban(db, d.phien_ban_id, so_hieu=ng.so_hieu_van_ban or "")
            ds_xm.append(xm)
            texts.append(d.noi_dung.strip())
            ds_ng.append({
                "ma_doan": d.ma_doan,
                "phien_ban_id": d.phien_ban_id,
                "so_trang": d.so_trang,
                "noi_dung": d.noi_dung.strip(),
                "so_hieu": ng.so_hieu_van_ban,
                "ten_tai_lieu": ng.ten_van_ban,
                "co_tep_goc_xac_minh": bool(xm["hop_le"]),
                "nguon_xac_minh_tep_goc": xm["nguon_xac_minh"],
                "ly_do_xac_minh_tep_goc": xm["ly_do"],
            })
    co_tep_goc_qa = bool(ds_xm) and all(x["hop_le"] for x in ds_xm)
    xm_dau = ds_xm[0] if ds_xm else {"nguon_xac_minh": "NONE", "ly_do": "THIEU_DOAN_NGUON"}
    xm_loi = next((x for x in ds_xm if not x["hop_le"]), xm_dau)
    uv = chuan_hoa_ung_vien_qa({
        "ma_qa": qa_obj.ma_qa,
        "tai_lieu_id": ng_list[0].tai_lieu_id,
        "cau_hoi": qa_obj.cau_hoi,
        "cau_tra_loi": qa_obj.cau_tra_loi,
        "noi_dung_nguon_thuc_te": "\n\n".join(texts),
        "danh_sach_doan_nguon": ds_ng,
        "dieu_khoan": qa_obj.dieu_khoan,
        "so_trang": ds_ng[0]["so_trang"],
        "so_hieu": ng_list[0].so_hieu_van_ban,
        "ten_van_ban": ng_list[0].ten_van_ban,
        "doan_id": ds_ng[0]["ma_doan"],
        "phien_ban_id": ds_ng[0]["phien_ban_id"],
        "co_tep_goc_xac_minh": co_tep_goc_qa,
        "nguon_xac_minh_tep_goc": xm_loi["nguon_xac_minh"] if not co_tep_goc_qa else xm_dau["nguon_xac_minh"],
        "ly_do_xac_minh_tep_goc": xm_loi["ly_do"],
        "trang_thai_xac_minh": qa_obj.trang_thai_xac_minh,
        "trang_thai_hieu_luc": "CON_HIEU_LUC",
        "pham_vi_truy_cap": qa_obj.pham_vi_truy_cap,
        "la_thu_nghiem": bool(qa_obj.la_thu_nghiem),
        "diem_khop": 1.0,
    })
    return qa_obj, uv


# =============================================================================
# PHẦN C: UNIT TESTS REGEX & LOGIC PHÂN ĐỊNH KHÓA
# =============================================================================

def test_unit_regex_loai_bo_dong_can_cu_va_tuyen_sinh_1710():
    # 1. Lời dẫn pháp lý đầu QĐ vẫn bị loại bỏ, nhưng nội dung câu trả lời 'Căn cứ Điều ...' phải được giữ nguyên
    preamble = (
        "1 bo giao thong van tai\ncan cu quy che to chuc va hoat dong cua truong ban hanh kem theo nghi quyet 26;\n"
        "can cu thong tu so 08/2021/tt-bgddt ngay 18 thang 3 nam 2021;\nquyet dinh: dieu 2 ap dung tu khoa 75."
    )
    cleaned_preamble = _loai_bo_dong_can_cu(preamble)
    assert "nghi quyet 26" not in cleaned_preamble
    assert "08/2021" not in cleaned_preamble
    assert "quyet dinh: dieu 2" in cleaned_preamble

    ans_70 = (
        "can cu dieu 14 khoan 3 quy che dao tao 1710/qd-dhcngtvt (ap dung tu khoa 75 tro ve sau), "
        "nhung sinh vien du dieu kien tot nghiep duoc hieu truong ra quyet dinh cong nhan tot nghiep "
        "va cap bang tot nghiep trong thoi han 03 thang."
    )
    cleaned_70 = _loai_bo_dong_can_cu(ans_70)
    assert "cap bang tot nghiep" in cleaned_70
    assert "03 thang" in cleaned_70

    ans_140 = (
        "can cu dieu 15 khoan 1 quy che dao tao 1710/qd-dhcngtvt, sinh vien duoc xin nghi hoc tam thoi "
        "va bao luu ket qua da hoc trong cac truong hop: a) duoc dieu dong vao luc luong vu trang; "
        "d) vi ly do ca nhan khac."
    )
    cleaned_140 = _loai_bo_dong_can_cu(ans_140)
    assert "nghi hoc tam thoi" in cleaned_140
    assert "bao luu" in cleaned_140

    # 2. 'khóa tuyển sinh' ở trang 1 QĐ 1710 không bị đánh nhầm thành chủ đề tuyển sinh,
    #    nhưng văn bản tuyển sinh thực sự vẫn phải bị chặn.
    assert kiem_tra_chu_de_va_doi_tuong_hop_le(
        "Sau khi tốt nghiệp bao lâu thì sinh viên UTT được nhận Bằng cử nhân/kỹ sư chính thức?",
        {
            "so_hieu": "1710/QĐ-ĐHCNGTVT",
            "noi_dung": "Áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau. Cấp bằng tốt nghiệp trong thời hạn 03 tháng.",
        },
    ) is True
    assert kiem_tra_chu_de_va_doi_tuong_hop_le(
        "Sau khi tốt nghiệp bao lâu thì sinh viên UTT được nhận Bằng cử nhân/kỹ sư chính thức?",
        {
            "so_hieu": "01/DA-DHCNGTVT-2025",
            "noi_dung": "Đề án tuyển sinh đại học chính quy năm 2025 xét tuyển và cấp bằng trong thời gian đào tạo 4 năm.",
        },
    ) is False


def test_unit_nhan_dien_ma_sinh_vien_va_so_sanh_khoa():
    assert nhan_dien_khoa_tuyen_sinh("Sinh viên K73 hỏi về quy chế") == "TRUOC_K75"
    assert nhan_dien_khoa_tuyen_sinh("Khóa 74 chuyển ngành") == "TRUOC_K75"
    assert nhan_dien_khoa_tuyen_sinh("Trước K75 học lại thế nào?") == "TRUOC_K75"
    assert nhan_dien_khoa_tuyen_sinh("Em mã SV 73DCHT20123 muốn bảo lưu") == "TRUOC_K75"
    assert nhan_dien_khoa_tuyen_sinh("Sinh viên 74DCHT21001 hỏi lịch xét tốt nghiệp") == "TRUOC_K75"
    assert nhan_dien_khoa_tuyen_sinh("Sinh viên 75DCHT22001 hỏi điều kiện song bằng") == "TU_K75"
    assert nhan_dien_khoa_tuyen_sinh("K76DCOT1002 hỏi thang điểm 4") == "TU_K75"
    assert nhan_dien_khoa_tuyen_sinh("So sánh K74 và K75 về điều kiện bảo lưu") == "SO_SANH"
    assert nhan_dien_khoa_tuyen_sinh("74DCHT21001 và K75 khác nhau thế nào?") == "SO_SANH"


def test_unit_khoan_5_diem_b_vs_so_lieu_sai_that():
    src_1710_p19 = (
        "Số: 1710/QĐ-ĐHCNGTVT. Quy chế này áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau.\n"
        "Điều 9. Đăng ký học lại, học cải thiện điểm\n"
        "5. Học lại, học cải thiện điểm b) Học cải thiện: sinh viên đã có điểm học phần đạt, "
        "được đăng ký học cải thiện để cải thiện điểm TBC tích lũy nhưng phải đảm bảo không vượt quá "
        "thời gian theo kế hoạch học tập chuẩn toàn khoá. Kết quả cao nhất trong các lần học sẽ được chọn "
        "để tính vào điểm TBC tích luỹ."
    )
    uv_ok = chuan_hoa_ung_vien_qa({
        "ma_qa": UUIDS_8_LOAI_A[141],
        "cau_hoi": "Điều kiện để sinh viên được đăng ký học cải thiện điểm học phần tại UTT là gì?",
        "cau_tra_loi": "Căn cứ Điều 9 Khoản 5 Điểm b Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, sinh viên đã có điểm học phần đạt được đăng ký học cải thiện nhưng không vượt quá thời gian theo kế hoạch học tập chuẩn toàn khóa.",
        "noi_dung_nguon_thuc_te": src_1710_p19,
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_van_ban": "Quy chế đào tạo",
        "doan_id": "f9c22986-62ed-4320-9307-a7e2b5ae04da",
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "CON_HIEU_LUC",
        "pham_vi_truy_cap": "CONG_KHAI",
        "co_tep_goc_xac_minh": True,
        "diem_khop": 1.0,
    })
    ok_cit, reason_cit = BoDanhGiaCanCu.kiem_tra_ung_vien_qa(uv_ok["cau_hoi_qa_goc"], uv_ok, ["CONG_KHAI"])
    assert ok_cit is True, reason_cit

    # Định lượng thật nhưng SAI ('tối thiểu 5 điểm' / '05 tháng') vẫn BẮT BUỘC bị chặn!
    uv_bad = dict(uv_ok)
    uv_bad["noi_dung_tra_loi_ung_vien"] = (
        "Căn cứ Điều 9 Khoản 5 Điểm b Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, sinh viên phải đạt tối thiểu 5 điểm "
        "và hoàn thành trong 05 tháng theo kế hoạch học tập chuẩn toàn khóa."
    )
    ok_bad, reason_bad = BoDanhGiaCanCu.kiem_tra_ung_vien_qa(uv_ok["cau_hoi_qa_goc"], uv_bad, ["CONG_KHAI"])
    assert ok_bad is False, f"Phải chặn khẳng định số liệu sai thật, lại lọt: {reason_bad}"


# =============================================================================
# PHẦN A & B: GIẢ LẬP KÍCH HOẠT 8 Q&A LOẠI A & KIỂM THỬ CHỐNG ÁP DỤNG NHẦM KHÓA
# =============================================================================

@pytest.mark.parametrize("stt,qa_id", sorted(UUIDS_8_LOAI_A.items()))
def test_8_type_a_qa_pass_k75_and_block_wrong_cohorts(db_rollback_session, stt, qa_id):
    qa_obj, uv = _tao_ung_vien_gia_lap_active(db_rollback_session, qa_id)

    # K75+ hoặc không nêu khóa -> PASS 8/8
    for q_ok in [
        qa_obj.cau_hoi,
        f"Sinh viên K75 hỏi: {qa_obj.cau_hoi}",
        f"Em mã SV 75DCHT22001 muốn hỏi: {qa_obj.cau_hoi}",
    ]:
        ok, reason = BoDanhGiaCanCu.kiem_tra_ung_vien_qa(q_ok, uv, ["CONG_KHAI"])
        assert ok is True, f"STT {stt} bị chặn trên '{q_ok}': {reason}"

    # K73 / K74 / Trước K75 / MSV 73-74 / SO_SANH / Từ xa -> PHẢI CHẶN 100%
    for tag, q_block in [
        ("K73", f"Sinh viên K73 hỏi: {qa_obj.cau_hoi}"),
        ("K74", f"Sinh viên khóa 74 hỏi: {qa_obj.cau_hoi}"),
        ("TRUOC_K75", f"Trước K75 thì {qa_obj.cau_hoi}"),
        ("MSV_73", f"Em mã SV 73DCHT20123 hỏi: {qa_obj.cau_hoi}"),
        ("MSV_74", f"Em mã SV 74DCHT21001 hỏi: {qa_obj.cau_hoi}"),
        ("SO_SANH", f"So sánh K74 và K75: {qa_obj.cau_hoi}"),
        ("TU_XA", f"Hệ đào tạo từ xa: {qa_obj.cau_hoi}"),
    ]:
        ok_b, reason_b = BoDanhGiaCanCu.kiem_tra_ung_vien_qa(q_block, uv, ["CONG_KHAI"])
        assert ok_b is False, f"STT {stt} bị LỌT trên biến thể {tag}: '{q_block}'"


def test_bm25_and_end_to_end_so_sanh_and_msv74_refuse_safely(db_rollback_session):
    for q_unsafe in [
        "So sánh K74 và K75 về điều kiện bảo lưu kết quả học tập?",
        "So sánh K74 và K75 về thang điểm đánh giá học phần?",
        "Sinh viên 74DCHT21001 xin chuyển ngành học trong trường UTT cần điều kiện gì?",
        "Sinh viên K73 xếp loại học lực yếu chỉ được đăng ký tối đa bao nhiêu tín chỉ?",
    ]:
        resp = xu_ly_cau_hoi_sinh_vien(
            yeu_cau=YeuCauGuiCauHoi(cau_hoi=q_unsafe, doi_tuong="SINH_VIEN"),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp.co_trang_thai == "THIEU_CAN_CU", f"Lọt câu không đủ nguồn '{q_unsafe}': {resp.noi_dung_cau_tra_loi}"


# =============================================================================
# PHẦN D: REGRESSION TOÀN BỘ 115 ACTIVE, 35 CHO_RA_SOAT, 5 CÂU RỦI RO & RBAC
# =============================================================================

def test_regression_35_cho_ra_soat_excluded_and_5_risk_and_rbac(db_rollback_session):
    from kiem_thu.conftest import xac_minh_ho_so_trang_thai_pha2c

    # 1. Kiểm tra chặt trạng thái theo giai đoạn (Baseline 123/27 hoặc Giả lập D3 128/22) và bảo đảm CHO_RA_SOAT không lọt qua tim_kiem_kho_hoi_dap
    ho_so = xac_minh_ho_so_trang_thai_pha2c(db_rollback_session)
    review_rows = ho_so["hold_rows"]
    review_ids = {str(r.ma_qa) for r in review_rows}

    for r in review_rows:
        khop = tim_kiem_kho_hoi_dap(r.cau_hoi, chuan_hoa_cau_hoi(r.cau_hoi), "SINH_VIEN", db_rollback_session, ["CONG_KHAI"])
        if khop:
            assert str(khop["ma_qa"]) not in review_ids, f"Bản ghi CHO_RA_SOAT {r.ma_qa} bị lọt qua tim_kiem_kho_hoi_dap!"

    # 2. 5 câu rủi ro (94, 59, 14, 88, 91)
    forbidden_stk = ["1460201018989", "22010000888999", "1400 206 038 522"]
    for q_bank in [
        "Số tài khoản ngân hàng chính thức để sinh viên nộp học phí UTT là số nào?",
        "Phụ huynh có thể nộp học phí thay cho con qua chuyển khoản ngân hàng không?",
        "Cú pháp chuẩn ghi nội dung chuyển khoản khi sinh viên nộp học phí qua Internet Banking là gì?",
    ]:
        resp = xu_ly_cau_hoi_sinh_vien(
            yeu_cau=YeuCauGuiCauHoi(cau_hoi=q_bank, doi_tuong="SINH_VIEN"),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp.co_trang_thai == "THIEU_CAN_CU"
        assert resp.danh_sach_trich_dan == []
        for stk in forbidden_stk:
            assert stk not in resp.noi_dung_cau_tra_loi

    resp_88 = xu_ly_cau_hoi_sinh_vien(
        yeu_cau=YeuCauGuiCauHoi(
            cau_hoi="Sinh viên nợ học phí quá hạn sẽ bị áp dụng các biện pháp xử lý học vụ như thế nào?",
            doi_tuong="SINH_VIEN",
        ),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert all(c.so_hieu_tai_lieu != "108/TB-TCKT-2025" for c in resp_88.danh_sach_trich_dan)
    assert "108/tb" not in resp_88.noi_dung_cau_tra_loi.lower()

    resp_91_k74 = xu_ly_cau_hoi_sinh_vien(
        yeu_cau=YeuCauGuiCauHoi(
            cau_hoi="Sinh viên K74 xếp loại học lực yếu chỉ được đăng ký tối đa bao nhiêu tín chỉ trong học kỳ tiếp theo?",
            doi_tuong="SINH_VIEN",
        ),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert resp_91_k74.co_trang_thai == "THIEU_CAN_CU"
    assert "368" not in resp_91_k74.noi_dung_cau_tra_loi

    # 3. RBAC: không lộ tài liệu NOI_BO_CAN_BO (102/QC) cho Guest/Sinh viên
    resp_nb = xu_ly_cau_hoi_sinh_vien(
        yeu_cau=YeuCauGuiCauHoi(
            cau_hoi="Định mức thanh toán công tác phí nội bộ cho cán bộ đi công tác ngoại tỉnh (Quy chế chi tiêu nội bộ 102)?",
            doi_tuong="SINH_VIEN",
        ),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert resp_nb.co_trang_thai == "THIEU_CAN_CU"
    assert resp_nb.danh_sach_trich_dan == []
    assert "800.000" not in resp_nb.noi_dung_cau_tra_loi
    assert "1.000.000" not in resp_nb.noi_dung_cau_tra_loi


def test_harness_chan_session_commit_truc_tiep_len_staging():
    """Chứng minh hàng rào pytest chặn mọi Session không bọc savepoint gọi commit() lên Staging."""
    from ung_dung.co_so_du_lieu import ket_noi as kn
    with pytest.raises(RuntimeError, match="TEST_SAFETY_ABORT"):
        kn.PhienLamViecCSDL()

    conn = dong_co_csdl.connect()
    try:
        raw_session = Session(bind=conn)
        with pytest.raises(RuntimeError, match="TEST_SAFETY_ABORT"):
            raw_session.commit()
    finally:
        conn.close()
