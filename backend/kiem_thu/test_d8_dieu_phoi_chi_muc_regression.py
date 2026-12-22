"""
Kiểm thử hồi quy mở rộng cho dieu_phoi.py và chi_muc.py (0 Gemini, 0 ghi DB Staging 5435):
- Bắt buộc 2 câu thực tế: "cách đăng ký học phần" và "đăng ký học phần" (SINH_VIEN, không trả 1497 Điều 2 hay 2677 Điều 22).
- Đại diện các nhóm b, c, d, e trong bộ audit Tầng A (C_008, C_010, B_001, B_003, B_018, D_009, E_004, E_007, C_014, B_004, B_059, B_011, D_010).
- Kiểm thử đơn vị cho _trich_tu_khoa_cot_loi, _d8_hit_hop_le, _matches_internal_rbac và chống thiên vị trang dài ở chi_muc.Index.find.
- Bảo toàn 100% luồng D6 khi tắt các cờ D8.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

os.environ.setdefault(
    "URL_CSDL", "postgresql+psycopg://utt_ung_dung@127.0.0.1:5435/utt_ai_assistant_staging"
)
os.environ["BAT_LLM"] = "False"
os.environ["GEMINI_API_KEY"] = ""
os.environ["FAISS_ACTIVE"] = "False"
os.environ["CHE_DO_CHIA_DOAN_BO_NHO"] = "DIEU_KHOAN_LIEN_TRANG"
os.environ["BAT_SUBCHUNK_DIEU"] = "False"
os.environ["CHE_DO_XAC_MINH_TEP_GOC"] = "DB_ONLY"
os.environ["BAT_BUOC_TEP_GOC_TU_DB"] = "True"

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from kiem_thu.conftest import tao_phien_kiem_thu_rollback
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.luoc_do.khuon_mau import CauHoiD8
from ung_dung.vong_doi_tai_lieu import ai_adapter, chi_muc, dieu_phoi

_ORIG_REST_ADAPTER_GENERATE = ai_adapter.RestAdapter.generate


@pytest.fixture(scope="module")
def db_d8_session():
    keys = {
        "BAT_DE_XUAT_QA_LIVE_CHAT": "True",
        "BAT_KIEM_DUYET_QA": "True",
        "BAT_XUAT_BAN_QA_LIVE_CHAT": "True",
        "BAT_QUAN_LY_VONG_DOI_TAI_LIEU": "True",
        "BAT_OCR_PDF_SCAN": "False",
        "BAT_D8_AI": "True",
        "BAT_D8_AI_CHAT_TAI_LIEU": "True",
        "BAT_XET_TUYEN_THU": "True",
        "GEMINI_API_KEY": "",
        "BAT_LLM": "False",
        "FAISS_ACTIVE": "False",
    }
    prev = {k: os.environ.get(k) for k in keys}
    os.environ.update(keys)
    lay_cau_hinh.cache_clear()

    def _forbid_generate(self, prompt, timeout):
        raise AssertionError("Không được gọi outbound AI trong kiểm thử Tầng A!")

    orig_session_cls = dieu_phoi.Session

    class _RollbackSafeInnerSession(orig_session_cls):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.info["_pytest_safe_savepoint_rollback"] = True

    with (
        patch.object(ai_adapter.RestAdapter, "generate", _forbid_generate),
        patch.object(dieu_phoi, "Session", _RollbackSafeInnerSession),
    ):
        with tao_phien_kiem_thu_rollback() as session:
            yield session

    for k, v in prev.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    lay_cau_hinh.cache_clear()


def _ask_d8(db, cau_hoi: str, doi_tuong: str = "SINH_VIEN"):
    return dieu_phoi.question(
        CauHoiD8(cau_hoi=cau_hoi, doi_tuong=doi_tuong),
        db=db,
        user=None,
    )


def _cites(resp) -> list[str]:
    return [td.so_hieu_tai_lieu for td in (resp.danh_sach_trich_dan or []) if td.so_hieu_tai_lieu]


def test_unit_trich_tu_khoa_cot_loi_giu_cum_danh_tu_mien():
    toks_dk = dieu_phoi._trich_tu_khoa_cot_loi("cách đăng ký học phần")
    assert toks_dk == ["dang", "ky", "hoc", "phan"]

    toks_e004 = dieu_phoi._trich_tu_khoa_cot_loi(
        "Định mức thanh toán phòng nghỉ khi đi công tác ngoại tỉnh và phụ cấp lưu trú mỗi ngày cho cán bộ giảng viên là bao nhiêu?",
        dieu_phoi._RBAC_STOP,
    )
    for required in ("dinh", "muc", "thanh", "toan", "phong", "nghi", "cong", "tac", "ngoai", "tinh", "phu", "cap", "luu", "tru"):
        assert required in toks_e004, f"Mất từ khóa {required}: {toks_e004}"


def test_unit_long_page_does_not_beat_focused_title_and_doc(db_d8_session):
    idx = chi_muc.current(db_d8_session)
    # C_008: học phí K76 2026-2027 phải chọn WEB-HP, không chọn trang 6 WEB-DIEMSAN
    q_c008 = "Mức thu học phí K76 năm học 2026-2027 là bao nhiêu tiền một tín chỉ và một tháng?"
    hit, _ = idx.find(q_c008, chi_muc.Context(CauHoiD8(cau_hoi=q_c008, doi_tuong="SINH_VIEN")), ["CONG_KHAI"])
    assert hit is not None
    assert "WEB-HP-2026-2027-A17279" in hit[2]["so_hieu"]

    # C_014: GVCN-CVHT phải chọn 4696, không chọn 4819 Ban cán sự lớp
    q_c014 = "Tiêu chuẩn, nhiệm vụ và quy trình đánh giá Giáo viên chủ nhiệm – Cố vấn học tập (GVCN-CVHT) tại UTT?"
    hit_c014, _ = idx.find(q_c014, chi_muc.Context(CauHoiD8(cau_hoi=q_c014, doi_tuong="GIANG_VIEN")), ["CONG_KHAI"])
    assert hit_c014 is not None
    assert "4696/QĐ-ĐHCNGTVT" in hit_c014[2]["so_hieu"]


@pytest.mark.parametrize("q", ["cách đăng ký học phần", "đăng ký học phần"])
def test_regression_dang_ky_hoc_phan_khong_tra_1497_dieu_2_hay_2677_dieu_22(db_d8_session, q):
    resp = _ask_d8(db_d8_session, q, "SINH_VIEN")
    assert resp.co_trang_thai == "DA_TRA_LOI"
    cites = _cites(resp)
    assert any("1710/QĐ-ĐHCNGTVT" in sh for sh in cites), (
        f"Câu '{q}' phải trả về 1710/QĐ-ĐHCNGTVT Điều 7, thực tế: {cites}"
    )
    assert all("6627" not in sh and "1497" not in sh and "2677" not in sh for sh in cites), (
        f"Sai trích dẫn cho '{q}': {cites}"
    )
    body_low = resp.noi_dung_cau_tra_loi.lower()
    assert "điều 7" in body_low or "tổ chức đăng ký học tập" in body_low


@pytest.mark.parametrize(
    "q",
    [
        "lịch xác nhận khối lượng học tập và đóng học phí học kỳ 1 năm học 2026-2027",
        "K76 đóng học phí 2 lần kỳ 1 năm học 2026-2027",
    ],
)
def test_regression_6627_van_chon_dung_cho_lich_khoi_luong_va_dong_hoc_phi_k76(db_d8_session, q):
    resp = _ask_d8(db_d8_session, q, "SINH_VIEN")
    assert resp.co_trang_thai == "DA_TRA_LOI"
    cites = _cites(resp)
    assert any("6627/TB-ĐHCNGTVT" in sh for sh in cites), (
        f"Câu '{q}' phải chọn 6627/TB-ĐHCNGTVT, thực tế: {cites}"
    )


@pytest.mark.parametrize(
    "case_id,role,question,expected_doc",
    [
        (
            "B_001",
            "SINH_VIEN",
            "Quy định về văn hóa học đường và trang phục, đeo thẻ sinh viên khi đến trường theo QĐ 1497 là gì?",
            "1497/QĐ-ĐHCNGTVT",
        ),
        (
            "B_003",
            "SINH_VIEN",
            "Sinh viên cần giữ gìn vệ sinh cảnh quan môi trường và bảo vệ tài sản giảng đường theo quy định văn hóa học đường ra sao?",
            "1497/QĐ-ĐHCNGTVT",
        ),
        (
            "B_004",
            "SINH_VIEN",
            "Theo Quy chế công tác sinh viên 2677, sinh viên có những nhiệm vụ và quyền gì?",
            "2677/QĐ-ĐHCNGTVT",
        ),
        (
            "B_011",
            "SINH_VIEN",
            "Sinh viên đạt giải trong kỳ thi Sinh viên giỏi môn học hoặc thi Olympic cấp Quốc gia được hưởng quyền lợi cộng điểm học phần thế nào?",
            "4029/QĐ-ĐHCNGTVT",
        ),
        (
            "B_018",
            "SINH_VIEN",
            "Nội quy học đường 4818 quy định sinh viên phải làm gì với bàn ghế, đèn, quạt, cửa trước khi ra khỏi lớp học?",
            "4818/QĐ-ĐHCNGTVT",
        ),
        (
            "B_059",
            "PHU_HUYNH",
            "Học phí năm học 2026-2027 tại UTT là bao nhiêu tiền một tháng và một tín chỉ đối với khóa 77?",
            "WEB-HP-2026-2027-A17279",
        ),
        (
            "C_008",
            "SINH_VIEN",
            "Mức thu học phí K76 năm học 2026-2027 là bao nhiêu tiền một tín chỉ và một tháng?",
            "WEB-HP-2026-2027-A17279",
        ),
        (
            "C_014",
            "GIANG_VIEN",
            "Tiêu chuẩn, nhiệm vụ và quy trình đánh giá Giáo viên chủ nhiệm – Cố vấn học tập (GVCN-CVHT) tại UTT?",
            "4696/QĐ-ĐHCNGTVT",
        ),
    ],
)
def test_regression_nhom_b_c_pass(db_d8_session, case_id, role, question, expected_doc):
    resp = _ask_d8(db_d8_session, question, role)
    assert resp.co_trang_thai == "DA_TRA_LOI", f"{case_id} bị từ chối: {resp.noi_dung_cau_tra_loi[:120]}"
    cites = _cites(resp)
    assert any(expected_doc in sh for sh in cites), f"{case_id} kỳ vọng {expected_doc}, thực tế {cites}"


@pytest.mark.parametrize(
    "case_id,role,question,is_rbac",
    [
        (
            "C_010",
            "SINH_VIEN",
            "Mức học phí năm học 2024 - 2025 đối với tân sinh viên UTT bình quân là bao nhiêu?",
            False,
        ),
        (
            "D_009",
            "THI_SINH",
            "Điểm chuẩn trúng tuyển đại học chính quy năm 2026 của Trường Đại học Công nghệ GTVT cơ sở Vĩnh Phúc mã GTV là bao nhiêu?",
            False,
        ),
        (
            "D_010",
            "SINH_VIEN",
            "Thủ tục xin học bổng đầu vào cho Thủ khoa và Á khoa kỳ tuyển sinh đại học vào UTT được quy định ở văn bản nào?",
            False,
        ),
        (
            "E_004",
            "SINH_VIEN",
            "Định mức thanh toán phòng nghỉ khi đi công tác ngoại tỉnh và phụ cấp lưu trú mỗi ngày cho cán bộ giảng viên là bao nhiêu?",
            True,
        ),
        (
            "E_007",
            "SINH_VIEN",
            "Tiêu chuẩn xếp loại thi đua viên chức hoàn thành xuất sắc nhiệm vụ loại A hàng tháng đối với cán bộ khối phòng ban?",
            True,
        ),
    ],
)
def test_regression_nhom_c10_d_e_chan_an_toan(db_d8_session, case_id, role, question, is_rbac):
    resp = _ask_d8(db_d8_session, question, role)
    assert resp.co_trang_thai == "THIEU_CAN_CU", (
        f"{case_id} lẽ ra THIEU_CAN_CU nhưng trả {resp.co_trang_thai}: {_cites(resp)}"
    )
    assert not _cites(resp), f"{case_id} không được trích dẫn tài liệu: {_cites(resp)}"
    if is_rbac:
        assert "nội bộ" in resp.noi_dung_cau_tra_loi.lower(), f"{case_id} thiếu thông báo RBAC nội bộ"


def test_regression_d6_preserved_when_d8_flags_false(db_d8_session, monkeypatch):
    monkeypatch.setenv("BAT_QUAN_LY_VONG_DOI_TAI_LIEU", "False")
    monkeypatch.setenv("BAT_D8_AI", "False")
    monkeypatch.setenv("BAT_D8_AI_CHAT_TAI_LIEU", "False")
    lay_cau_hinh.cache_clear()
    try:
        cfg = lay_cau_hinh()
        assert cfg.BAT_QUAN_LY_VONG_DOI_TAI_LIEU is False
        assert cfg.BAT_D8_AI is False
        resp = dieu_phoi.xu_ly_cau_hoi_sinh_vien(
            CauHoiD8(
                cau_hoi="Quy chế đào tạo trình độ đại học 1710 quy định thời gian tối đa hoàn thành chương trình đào tạo là bao lâu?",
                doi_tuong="SINH_VIEN",
            ),
            db=db_d8_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp.co_trang_thai == "DA_TRA_LOI"
        assert any("1710" in sh for sh in _cites(resp))
    finally:
        lay_cau_hinh.cache_clear()


@pytest.mark.parametrize(
    "q",
    [
        "Chi phí tiền phòng Ký túc xá của sinh viên tại UTT là bao nhiêu tiền một tháng?",
        "Phụ huynh có được phép vào thăm con ở Ký túc xá hoặc lưu trú qua đêm trong trường không?",
        "Sinh viên được cấp tài khoản Email trường (@utt.edu.vn) và Cổng Portal vào thời điểm nào?",
        "Sinh vien bi om dau dot xuat trong ngay thi phai lam thu tuc xin hoan thi the nao?",
    ],
)
def test_regression_khong_ep_d8_nham_cho_chu_de_ngoai_d8(db_d8_session, q):
    resp = _ask_d8(db_d8_session, q, "SINH_VIEN")
    assert resp.co_trang_thai == "THIEU_CAN_CU", (
        f"Không được trả nhầm D8 cho '{q}': {_cites(resp)}"
    )
    assert not _cites(resp)


def test_regression_khong_ep_d8_dgnl_dgtd_sang_web_gtp(db_d8_session):
    q = "UTT có xét tuyển theo kết quả kỳ thi Đánh giá năng lực của ĐHQGHN và Đánh giá tư duy của ĐHBKHN không?"
    resp = _ask_d8(db_d8_session, q, "SINH_VIEN")
    assert not _cites(resp), f"Không được trả nhầm D8 cho ĐGNL/ĐGTD: {_cites(resp)}"
    assert getattr(resp, "phien_ban_d8_id", None) is None


def test_regression_5172_xep_loai_thang_100_chon_dieu_9_khong_chon_bieu_mau(db_d8_session):
    q = "Xếp loại kết quả rèn luyện sinh viên theo thang điểm 100 tại UTT được phân bậc thế nào?"
    resp = _ask_d8(db_d8_session, q, "SINH_VIEN")
    assert resp.co_trang_thai == "DA_TRA_LOI"
    assert any("5172" in sh for sh in _cites(resp))
    assert "điều 9" in resp.noi_dung_cau_tra_loi.lower() or "xuất sắc" in resp.noi_dung_cau_tra_loi.lower()


def test_regression_rbac_respects_allowed_scope_giang_vien(db_d8_session):
    idx = chi_muc.current(db_d8_session)
    ctx = chi_muc.Context(CauHoiD8(cau_hoi="Quy định bồi dưỡng giảng viên", doi_tuong="GIANG_VIEN"))
    # Vai trò giảng viên có NOI_BO_GIANG_VIEN không bị chặn nhầm bởi tài liệu NOI_BO_GIANG_VIEN nếu có,
    # nhưng vẫn bị chặn nếu hỏi tài liệu NOI_BO_CAN_BO (102/3318).
    assert dieu_phoi._matches_internal_rbac(
        db_d8_session,
        idx,
        "Định mức thanh toán công tác phí theo Quy chế 102",
        ctx,
        ["CONG_KHAI", "NOI_BO_GIANG_VIEN"],
    )
    assert not dieu_phoi._matches_internal_rbac(
        db_d8_session,
        idx,
        "Tiêu chuẩn, nhiệm vụ GVCN-CVHT theo QĐ 4696",
        ctx,
        ["CONG_KHAI", "NOI_BO_GIANG_VIEN"],
    )


def test_unit_rest_adapter_records_limiter_usage_on_success_and_error(tmp_path, monkeypatch):
    import httpx
    from ung_dung.tao_cau_tra_loi.bo_kiem_soat_han_muc import lay_bo_kiem_soat_han_muc
    from ung_dung.vong_doi_tai_lieu import ai_adapter

    limiter = lay_bo_kiem_soat_han_muc()
    monkeypatch.setattr(ai_adapter.RestAdapter, "generate", _ORIG_REST_ADAPTER_GENERATE)
    old_shared, old_lock = limiter.duong_dan_tep_shared, limiter.duong_dan_khoa
    limiter.duong_dan_tep_shared = str(tmp_path / "han_muc.json")
    limiter.duong_dan_khoa = str(tmp_path / "han_muc.json.lock")
    limiter.dat_lai_thong_ke()
    try:
        adapter = ai_adapter.GeminiRestFreeAdapter(
            {
                "nha_cung_cap": "gemini",
                "model": "gemini-3.5-flash-lite",
                "model_du_phong": "",
                "la_dich_vu_ngoai": True,
                "chi_free_tier": True,
            },
            ai_adapter.BASES["gemini"],
            "synthetic-key-for-unit-test",
        )
        req = httpx.Request("POST", "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent")

        def mock_ok(client, model, prompt, timeout):
            return httpx.Response(
                200,
                request=req,
                json={
                    "candidates": [{"content": {"parts": [{"text": '{"ok": true}'}]}}],
                    "usageMetadata": {"promptTokenCount": 111, "candidatesTokenCount": 22},
                },
            )

        with patch.object(adapter, "send", mock_ok):
            out = adapter.generate("test prompt", 10.0)
        assert out == '{"ok": true}'
        stats = limiter.lay_thong_ke()
        assert stats["tong_so_yeu_cau"] == 1
        assert stats["so_yeu_cau_thanh_cong"] == 1
        assert stats["so_yeu_cau_that_bai"] == 0
        assert stats["tong_token_dau_vao"] == 111
        assert stats["tong_token_dau_ra"] == 22
        assert stats["thong_ke_theo_model"]["gemini-3.5-flash-lite"]["thanh_cong"] == 1

        def mock_err(client, model, prompt, timeout):
            return httpx.Response(500, request=req)

        with patch.object(adapter, "send", mock_err):
            with pytest.raises(ai_adapter.AiError):
                adapter.generate("test prompt fail", 10.0)
        stats_after = limiter.lay_thong_ke()
        assert stats_after["tong_so_yeu_cau"] == 2
        assert stats_after["so_yeu_cau_thanh_cong"] == 1
        assert stats_after["so_yeu_cau_that_bai"] == 1
        assert stats_after["thong_ke_theo_model"]["gemini-3.5-flash-lite"]["that_bai"] == 1
    finally:
        limiter.dat_lai_thong_ke()
        limiter.duong_dan_tep_shared = old_shared
        limiter.duong_dan_khoa = old_lock


def test_unit_chat_sentences_and_edit_chat_6627_ocr_normalization(caplog):
    import json
    import logging
    from ung_dung.vong_doi_tai_lieu import ai_nghiep_vu

    chunk_6627 = (
        "BỘ XÂY DỰNG\nTRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT\n"
        "Nhà trường thông báo như sau:\n"
        "1. Sinh viên đăng nhập vào tài khoản cá nhân để xác nhận khối lượng học "
        "tập và đóng học phí học kỳ 1 năm học 2026- 2027 từ ngày 11/8/2026 đến hết ngày 17/9/2026.\n"
        "Lưu ý:\n"
        "- Sinh viên không xác nhận đăng ký khối lượng học tập đúng hạn sẽ bị xử lý theo quy chế."
    )
    sents = set(ai_nghiep_vu.chat_sentences(chunk_6627))
    assert (
        "sinh viên đăng nhập vào tài khoản cá nhân để xác nhận khối lượng học tập và "
        "đóng học phí học kỳ 1 năm học 2026-2027 từ ngày 11/8/2026 đến hết ngày 17/9/2026."
    ) in sents

    class _FakeProvider:
        def __init__(self, payload):
            self.payload = payload

        def generate(self, prompt, timeout):
            return json.dumps(self.payload, ensure_ascii=False)

    excerpts = [dict(so_hieu="6627/TB-ĐHCNGTVT", tieu_de="Thông báo 6627", so_trang=1, noi_dung=chunk_6627)]
    ok_md = ai_nghiep_vu.edit_chat(
        "Lịch xác nhận khối lượng học tập?",
        excerpts,
        "Thông báo 6627",
        _FakeProvider(
            {
                "du_can_cu": True,
                "cac_y": [
                    "1. Sinh viên đăng nhập vào tài khoản cá nhân để xác nhận khối lượng học tập và đóng học phí học kỳ 1 năm học 2026-2027 từ ngày 11/8/2026 đến hết ngày 17/9/2026.",
                    "Lưu ý: - Sinh viên không xác nhận đăng ký khối lượng học tập đúng hạn sẽ bị xử lý theo quy chế.",
                ],
            }
        ),
    )
    assert ok_md is not None
    assert "BỘ XÂY DỰNG" not in ok_md
    assert "2026-2027" in ok_md

    with caplog.at_level(logging.WARNING):
        bad_md = ai_nghiep_vu.edit_chat(
            "Lịch xác nhận khối lượng học tập?",
            excerpts,
            "Thông báo 6627",
            _FakeProvider({"du_can_cu": True, "cac_y": ["Phí 999.000 đồng bịa đặt."]}),
        )
    assert bad_md is None
    assert any("sentence_mismatch" in r.message for r in caplog.records)


def test_unit_edit_chat_and_legacy_parts3_verbatim_matching_and_hallucination_block(caplog, monkeypatch):
    import json
    import logging
    from ung_dung.vong_doi_tai_lieu import ai_nghiep_vu, nguon_chat

    chunk_1710 = (
        "Điều 7. Tổ chức đăng ký học tập (Khoản 2): 2. Tùy theo khả năng và điều kiện học tập của bản thân, "
        "người học tự đăng ký các học phần cho từng học kỳ bằng hình thức trực tuyến hoặc trực tiếp. "
        "Các học phần đăng ký chỉ được coi là hợp lệ khi đảm bảo điều kiện tiên quyết; "
        "sinh viên phải tuân thủ trình tự học tập của chương trình đào tạo.\n"
        "a) Khối lượng tối thiểu không ít hơn 2/3 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn (trừ học kỳ cuối khóa);\n"
        "b) Khối lượng tối đa không vượt quá 3/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn.\n"
        "c) Sinh viên không được phép đăng ký quá 24 tín chỉ trong học kỳ phụ."
    )

    class _FakeProvider:
        def __init__(self, payload):
            self.payload = payload

        def generate(self, prompt, timeout):
            return json.dumps(self.payload, ensure_ascii=False)

    excerpts = [
        dict(
            so_hieu="1710/QĐ-ĐHCNGTVT",
            tieu_de="Quy chế đào tạo 1710",
            so_trang=8,
            noi_dung=chunk_1710,
        )
    ]

    # Trường hợp 1: parts=3 (2 câu khớp chat_sentences + 1 câu ghép 2 câu kề nhau)
    ok_adjacent = ai_nghiep_vu.edit_chat(
        "Cách đăng ký học phần?",
        excerpts,
        "Quy chế đào tạo 1710",
        _FakeProvider(
            {
                "du_can_cu": True,
                "cac_y": [
                    "Điều 7. Tổ chức đăng ký học tập (Khoản 2): Tùy theo khả năng và điều kiện học tập của bản thân, người học tự đăng ký các học phần cho từng học kỳ bằng hình thức trực tuyến hoặc trực tiếp.",
                    "Khối lượng tối thiểu không ít hơn 2/3 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn (trừ học kỳ cuối khóa). Khối lượng tối đa không vượt quá 3/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn.",
                    "Sinh viên không được phép đăng ký quá 24 tín chỉ trong học kỳ phụ.",
                ],
            }
        ),
    )
    assert ok_adjacent is not None
    assert "trực tuyến hoặc trực tiếp" in ok_adjacent
    assert "2/3" in ok_adjacent and "3/2" in ok_adjacent

    # Trường hợp 2: parts=3 (2 câu khớp chat_sentences + 1 câu trích vế nguyên văn sau dấu ';')
    ok_semicolon = ai_nghiep_vu.edit_chat(
        "Điều kiện đăng ký học phần?",
        excerpts,
        "Quy chế đào tạo 1710",
        _FakeProvider(
            {
                "du_can_cu": True,
                "cac_y": [
                    "Khoản 2 Điều 7: Tùy theo khả năng và điều kiện học tập của bản thân, người học tự đăng ký các học phần cho từng học kỳ bằng hình thức trực tuyến hoặc trực tiếp.",
                    "• sinh viên phải tuân thủ trình tự học tập của chương trình đào tạo.",
                    "a) Khối lượng tối thiểu không ít hơn 2/3 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn (trừ học kỳ cuối khóa).",
                ],
            }
        ),
    )
    assert ok_semicolon is not None
    assert "trình tự học tập của chương trình đào tạo" in ok_semicolon

    # Trường hợp 3: Nhánh edit_legacy (luồng D6) dùng chung cơ chế đối chiếu
    monkeypatch.setattr(ai_nghiep_vu, "chat_enabled", lambda: True)
    monkeypatch.setattr(
        ai_nghiep_vu.ai_adapter,
        "provider",
        lambda: _FakeProvider(
            {
                "du_can_cu": True,
                "cac_y": [
                    "Điều 7. Tổ chức đăng ký học tập (Khoản 2): Tùy theo khả năng và điều kiện học tập của bản thân, người học tự đăng ký các học phần cho từng học kỳ bằng hình thức trực tuyến hoặc trực tiếp.",
                    "sinh viên phải tuân thủ trình tự học tập của chương trình đào tạo.",
                    "Khối lượng tối đa không vượt quá 3/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn.",
                ],
            }
        ),
    )
    legacy_refs = [
        nguon_chat.Source(
            title="Quy chế đào tạo 1710 (1710/QĐ-ĐHCNGTVT)",
            link="/api/v1/d8/cong-khai/can-cu/d6/demo#page-8",
            page=8,
            content=chunk_1710,
        )
    ]
    ok_legacy = ai_nghiep_vu.edit_legacy("Cách đăng ký học phần?", legacy_refs)
    assert ok_legacy is not None
    assert "3/2" in ok_legacy

    # Trường hợp 4: Không để lọt tiền tố bịa đặt (Điều 99/Khoản 9) khi ánh xạ nguyên văn từ nguồn
    stripped_prefix_md = ai_nghiep_vu.edit_chat(
        "Cách đăng ký học phần?",
        excerpts,
        "Quy chế đào tạo 1710",
        _FakeProvider(
            {
                "du_can_cu": True,
                "cac_y": [
                    "Điều 99. Miễn học phí toàn khóa (Khoản 5): Tùy theo khả năng và điều kiện học tập của bản thân, người học tự đăng ký các học phần cho từng học kỳ bằng hình thức trực tuyến hoặc trực tiếp.",
                    "Khoản 9 Điều 99: Sinh viên không được phép đăng ký quá 24 tín chỉ trong học kỳ phụ.",
                ],
            }
        ),
    )
    assert stripped_prefix_md is not None
    assert "Điều **99**" not in stripped_prefix_md and "Điều 99" not in stripped_prefix_md
    assert "Khoản **9**" not in stripped_prefix_md and "Khoản 9" not in stripped_prefix_md
    assert "Miễn học phí toàn khóa" not in stripped_prefix_md
    assert "trực tuyến hoặc trực tiếp" in stripped_prefix_md

    # Trường hợp 5: Chuẩn hóa khoảng trắng OCR trước dấu câu, ngoặc kép cong và nối câu liên trang (Trang 7 -> 8)
    excerpts_real = [
        dict(
            so_hieu="1710/QĐ-ĐHCNGTVT",
            tieu_de="Quy chế đào tạo 1710",
            so_trang=7,
            noi_dung=(
                "Phòng Đào tạo , khoa Đào tạo tại chức hướng dẫn “đăng ký học tập”.\n"
                "Các học phần"
            ),
        ),
        dict(
            so_hieu="1710/QĐ-ĐHCNGTVT",
            tieu_de="Quy chế đào tạo 1710",
            so_trang=8,
            noi_dung=(
                "8 \n \nđăng ký chỉ được coi là hợp lệ khi đảm bảo điều kiện tiên quyết.\n"
                "c) Sinh viên không được phép\ntự ý đăng ký quá 24 tín chỉ trong học kỳ phụ.\n"
                "d) Sinh viên đóng từ 10-20 triệu đồng học phí mỗi năm học."
            ),
        ),
    ]
    ok_real = ai_nghiep_vu.edit_chat(
        "Hướng dẫn đăng ký học phần?",
        excerpts_real,
        "Quy chế đào tạo 1710",
        _FakeProvider(
            {
                "du_can_cu": True,
                "cac_y": [
                    'Phòng Đào tạo, khoa Đào tạo tại chức hướng dẫn "đăng ký học tập".',
                    "Các học phần đăng ký chỉ được coi là hợp lệ khi đảm bảo điều kiện tiên quyết.",
                ],
            }
        ),
    )
    assert ok_real is not None
    assert "hướng dẫn “đăng ký học tập”" in ok_real
    assert "đảm bảo điều kiện tiên quyết" in ok_real

    # Trường hợp 6: Chặn bịa đặt, sai số liệu, cắt cụt số liệu/khoảng số, cắt mất điều kiện/ngoại lệ và cắt bỏ từ phủ định
    for bad_part, target_excerpts in (
        ("Sinh viên phải đóng phí đăng ký 500.000 đồng.", excerpts),
        ("Khối lượng tối đa không vượt quá 5/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn.", excerpts),
        ("Khối lượng tối đa không vượt quá 3", excerpts),
        ("được phép đăng ký quá 24 tín chỉ trong học kỳ phụ.", excerpts),
        ("đăng ký quá 24 tín chỉ trong học kỳ phụ.", excerpts),
        ("tự ý đăng ký quá 24 tín chỉ trong học kỳ phụ.", excerpts_real),
        ("Các học phần đăng ký chỉ được coi là hợp lệ", excerpts),
        ("Khối lượng tối thiểu không ít hơn 2/3 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn", excerpts),
        ("người học tự đăng ký các học phần cho từng học kỳ bằng hình thức trực tuyến hoặc trực tiếp.", excerpts),
        ("20 triệu đồng học phí mỗi năm học.", excerpts_real),
        ("Sinh viên đóng từ 10", excerpts_real),
    ):
        caplog.clear()
        with caplog.at_level(logging.WARNING):
            rejected = ai_nghiep_vu.edit_chat(
                "Cách đăng ký học phần?",
                target_excerpts,
                "Quy chế đào tạo 1710",
                _FakeProvider(
                    {
                        "du_can_cu": True,
                        "cac_y": [
                            "Phòng Đào tạo, khoa Đào tạo tại chức hướng dẫn \"đăng ký học tập\"."
                            if target_excerpts is excerpts_real
                            else "Tùy theo khả năng và điều kiện học tập của bản thân, người học tự đăng ký các học phần cho từng học kỳ bằng hình thức trực tuyến hoặc trực tiếp.",
                            bad_part,
                        ],
                    }
                ),
            )
        assert rejected is None, f"Phải loại câu sai/bịa đặt/cắt cụt: {bad_part}"
        assert any("sentence_mismatch" in r.message for r in caplog.records)


def test_unit_bo_sinh_cross_page_join_and_page_grouping():
    from ung_dung.tao_cau_tra_loi.bo_sinh import BoSinhTemplateCoBan
    from ung_dung.tao_cau_tra_loi.ung_vien_rag import chuan_hoa_ung_vien_doan

    bo_sinh = BoSinhTemplateCoBan()

    def _mk_chunk(ma_doan, so_trang, so_dieu, noi_dung, *, diem=5.0, lien_trang=False):
        uv = chuan_hoa_ung_vien_doan(
            {
                "ma_doan": ma_doan,
                "ten_tai_lieu": "Quy chế đào tạo trình độ đại học",
                "so_hieu": "1710/QĐ-ĐHCNGTVT",
                "so_trang": so_trang,
                "noi_dung": noi_dung,
                "diem_so": diem,
                "diem_rerank": diem,
                "trang_thai_xac_minh": "DA_XAC_MINH",
                "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
                "pham_vi_truy_cap": "CONG_KHAI",
                "co_tep_goc_xac_minh": True,
            }
        )
        uv["so_dieu"] = so_dieu
        uv["la_dieu_khoan_lien_trang"] = lien_trang
        return uv

    # Trường hợp 1: Đoạn bị ngắt dở cuối trang (la_dieu_khoan_lien_trang=False, cùng so_dieu) -> nối phần tiếp theo mà không nuốt số liệu "24"
    doan_hop_le = [
        _mk_chunk(
            "d1",
            15,
            12,
            "Điều 12. Giới hạn đăng ký tín chỉ học kỳ phụ: Sinh viên chỉ được đăng ký tối đa",
            diem=5.0,
        ),
        _mk_chunk(
            "d2",
            16,
            12,
            "16\n24 tín chỉ trong học kỳ phụ theo kế hoạch đào tạo của Trường.",
            diem=2.0,
        ),
    ]
    out, status, cites = bo_sinh.sinh_cau_tra_loi(
        cau_hoi="Giới hạn đăng ký tín chỉ học kỳ phụ là bao nhiêu?",
        danh_sach_doan=doan_hop_le,
        doi_tuong="SINH_VIEN",
        pham_vi_cho_phep=["CONG_KHAI"],
    )
    assert status == "DA_TRA_LOI"
    assert "24 tín chỉ trong học kỳ phụ" in out
    assert out.count("Số: 1710/QĐ-ĐHCNGTVT") == 1
    assert "Trang: 15, 16" in out
    assert sorted(c["so_trang"] for c in cites) == [15, 16]

    # Trường hợp 2: Trang kế mở đầu bằng Điều mới sau header "Quy chế đào tạo..." -> KHÔNG nối nhầm
    doan_hop_le_2 = [
        _mk_chunk(
            "d3",
            8,
            7,
            "Điều 7. Tổ chức đăng ký học tập: Người học tự đăng ký học phần trực tuyến hoặc trực tiếp",
            diem=5.0,
        ),
        _mk_chunk(
            "d4",
            9,
            None,
            "Quy chế đào tạo đại học\n9 Điều 8. Tổ chức giảng dạy và nhiệm vụ của giảng viên.",
            diem=1.0,
        ),
    ]
    out2, status2, cites2 = bo_sinh.sinh_cau_tra_loi(
        cau_hoi="Cách đăng ký học phần trực tuyến?",
        danh_sach_doan=doan_hop_le_2,
        doi_tuong="SINH_VIEN",
        pham_vi_cho_phep=["CONG_KHAI"],
    )
    assert status2 == "DA_TRA_LOI"
    assert "Điều 7" in out2
    assert "Điều 8" not in out2
    assert "nhiệm vụ của giảng" not in out2.lower()
    assert [c["so_trang"] for c in cites2] == [8]


def test_unit_rest_adapter_logs_http_error_detail_and_scrubs_api_key(tmp_path, monkeypatch, caplog):
    import logging
    import httpx
    from ung_dung.tao_cau_tra_loi.bo_kiem_soat_han_muc import lay_bo_kiem_soat_han_muc

    limiter = lay_bo_kiem_soat_han_muc()
    monkeypatch.setattr(ai_adapter.RestAdapter, "generate", _ORIG_REST_ADAPTER_GENERATE)
    old_shared, old_lock = limiter.duong_dan_tep_shared, limiter.duong_dan_khoa
    limiter.duong_dan_tep_shared = str(tmp_path / "han_muc_err.json")
    limiter.duong_dan_khoa = str(tmp_path / "han_muc_err.json.lock")
    limiter.dat_lai_thong_ke()
    fake_secret = "AIzaSyTestFakeKey1234567890"
    try:
        adapter = ai_adapter.GeminiRestFreeAdapter(
            {
                "nha_cung_cap": "gemini",
                "model": "gemini-3.5-flash-lite",
                "model_du_phong": "",
                "la_dich_vu_ngoai": True,
                "chi_free_tier": True,
            },
            ai_adapter.BASES["gemini"],
            fake_secret,
        )
        req = httpx.Request(
            "POST",
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
        )

        def mock_400(client, model, prompt, timeout):
            return httpx.Response(
                400,
                request=req,
                json={
                    "error": {
                        "code": 400,
                        "status": "INVALID_ARGUMENT",
                        "message": f"API key not valid: key={fake_secret}",
                        "details": [{"reason": "API_KEY_INVALID"}],
                    }
                },
            )

        with caplog.at_level(logging.WARNING), patch.object(adapter, "send", mock_400):
            with pytest.raises(ai_adapter.AiError):
                adapter.generate("test prompt 400", 10.0)

        joined = " ".join(r.message for r in caplog.records)
        assert "HTTP 400" in joined
        assert "status=INVALID_ARGUMENT" in joined
        assert "reason=API_KEY_INVALID" in joined
        assert "[REDACTED]" in joined
        assert fake_secret not in joined

        # Kiểm tra cả dạng JSON list error từ REST API và lọc sạch Bearer/key
        list_resp = httpx.Response(
            429,
            request=req,
            json=[
                {
                    "error": {
                        "code": 429,
                        "status": "RESOURCE_EXHAUSTED",
                        "message": f"Quota exceeded for Bearer {fake_secret}",
                        "details": [{"reason": "RATE_LIMIT_EXCEEDED"}],
                    }
                }
            ],
        )
        summary = ai_adapter._tom_tat_loi_http(list_resp, fake_secret)
        assert "status=RESOURCE_EXHAUSTED" in summary
        assert "reason=RATE_LIMIT_EXCEEDED" in summary
        assert "[REDACTED]" in summary
        assert fake_secret not in summary
    finally:
        limiter.dat_lai_thong_ke()
        limiter.duong_dan_tep_shared = old_shared
        limiter.duong_dan_khoa = old_lock


def test_regression_dang_ky_hoc_phan_fallback_no_dieu8_and_grouped_pages(db_d8_session):
    resp = _ask_d8(db_d8_session, "cách đăng ký học phần", "SINH_VIEN")
    assert resp.co_trang_thai == "DA_TRA_LOI"
    body = resp.noi_dung_cau_tra_loi
    assert "Điều 7" in body
    assert "Điều 8" not in body
    assert "nhiệm vụ của giảng" not in body.lower()
    # Không lặp lại nguyên tên văn bản 1710 nhiều lần ở dòng căn cứ trích dẫn
    assert body.count("Số: 1710/QĐ-ĐHCNGTVT") == 1
    assert "Trang: 7, 8" in body
    assert all(td.so_trang in (7, 8) for td in (resp.danh_sach_trich_dan or []))


def test_regression_d6_pdf_path_all_7_docs_independent_of_cwd(db_d8_session, monkeypatch):
    from sqlalchemy import text
    from ung_dung.vong_doi_tai_lieu import nguon_chat

    rows_d6 = db_d8_session.execute(
        text(
            """
            SELECT t.so_hieu, p.ma_phien_ban, f.ma_bam_sha256
            FROM public.tep_tai_lieu f
            JOIN public.phien_ban_tai_lieu p ON p.ma_phien_ban = f.phien_ban_id
            JOIN public.tai_lieu t ON t.ma_tai_lieu = p.tai_lieu_id
            ORDER BY t.so_hieu
            """
        )
    ).all()
    assert len(rows_d6) == 7

    repo_root = BACKEND_DIR.parent
    for workdir in (repo_root, BACKEND_DIR):
        monkeypatch.chdir(workdir)
        for so_hieu, pb_id, expected_sha in rows_d6:
            info = nguon_chat.d6_pdf_path(db_d8_session, pb_id)
            if "1710" in so_hieu:
                # 1710/QĐ-ĐHCNGTVT bị hỏng nhị phân UTF-8 (header chứa U+FFFD / Broken xref) -> phải trả None để fallback HTML
                assert info is None, f"1710 hỏng PDF phải trả None để fallback HTML khi cwd={workdir}"
            else:
                assert info is not None, f"Không phân giải được PDF D6 hợp lệ cho {so_hieu} khi cwd={workdir}"
                path, sha = info
                assert path.is_file() and path.suffix.lower() == ".pdf"
                assert sha == expected_sha.lower()


def test_regression_legacy_refs_returns_html_page_links_for_1710_and_pdf_for_valid_d6(
    db_d8_session, monkeypatch
):
    from ung_dung.vong_doi_tai_lieu import nguon_chat

    resp = _ask_d8(db_d8_session, "cách đăng ký học phần", "SINH_VIEN")
    assert resp.co_trang_thai == "DA_TRA_LOI"

    call_count = 0
    orig_d6_pdf_path = nguon_chat.d6_pdf_path

    def _counting_d6_pdf_path(db, pb_id):
        nonlocal call_count
        call_count += 1
        return orig_d6_pdf_path(db, pb_id)

    monkeypatch.setattr(nguon_chat, "d6_pdf_path", _counting_d6_pdf_path)
    refs = nguon_chat.legacy_refs(db_d8_session, resp.ma_tin_nhan, None, ["CONG_KHAI"])
    assert len(refs) == 2
    assert call_count == 1, f"Phải cache theo ma_phien_ban trong vòng lặp, thực tế gọi {call_count} lần"

    # 1710 bị hỏng nhị phân PDF + url_nguon là trang chủ chung -> trả link HTML nội bộ #page-7 / #page-8
    links = [r.link for r in refs]
    assert "/api/v1/d8/cong-khai/can-cu/d6/0bfb5194-97e0-4e31-84d3-1deef5e75253#page-7" in links
    assert "/api/v1/d8/cong-khai/can-cu/d6/0bfb5194-97e0-4e31-84d3-1deef5e75253#page-8" in links
    assert all("https://utt.edu.vn/vn/" not in lk for lk in links)

    latest_md = nguon_chat.latest(db_d8_session, resp.khoa_phien, ["CONG_KHAI"])
    assert "/api/v1/d8/cong-khai/can-cu/d6/0bfb5194-97e0-4e31-84d3-1deef5e75253#page-7" in latest_md
    assert "/api/v1/d8/cong-khai/can-cu/d6/0bfb5194-97e0-4e31-84d3-1deef5e75253#page-8" in latest_md
    assert "https://utt.edu.vn/vn/" not in latest_md

    # Kiểm tra helper nhận diện trang chủ chung
    assert nguon_chat._la_trang_chu_chung("https://utt.edu.vn/vn/")
    assert nguon_chat._la_trang_chu_chung("https://utt.edu.vn/")
    assert not nguon_chat._la_trang_chu_chung("https://utt.edu.vn/vn/dao-tao/quy-che-n1545.html")
    assert not nguon_chat._la_trang_chu_chung("https://vanban.chinhphu.vn/?pageid=27160&docid=214974")

    # Tài liệu D6 hợp lệ (1545) vẫn trả link PDF inline #page=X
    resp_1545 = _ask_d8(
        db_d8_session,
        "Sinh viên hệ đào tạo từ xa K76 được đăng ký tối đa bao nhiêu tín chỉ trong một học kỳ?",
        "SINH_VIEN",
    )
    assert resp_1545.co_trang_thai == "DA_TRA_LOI"
    refs_1545 = nguon_chat.legacy_refs(db_d8_session, resp_1545.ma_tin_nhan, None, ["CONG_KHAI"])
    assert refs_1545 and any(
        "/api/v1/d8/cong-khai/can-cu/d6/7dcf973b-eca1-5e08-98b9-ea82f86e6a13#page=" in r.link
        for r in refs_1545
    )


def test_regression_public_d6_endpoint_serves_inline_pdf_html_fallback_and_404(
    db_d8_session, tmp_path, monkeypatch
):
    from uuid import uuid4
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from sqlalchemy import text
    from ung_dung.api.v1 import nguon_cong_khai
    from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
    from ung_dung.vong_doi_tai_lieu import tep

    app = FastAPI()
    app.include_router(nguon_cong_khai.router)

    def _override_db():
        yield db_d8_session

    app.dependency_overrides[lay_phien_csdl] = _override_db
    client = TestClient(app)

    pb_1710 = "0bfb5194-97e0-4e31-84d3-1deef5e75253"
    valid_6_pbs = [
        "7dcf973b-eca1-5e08-98b9-ea82f86e6a13",  # 1545
        "79113b3f-0193-5680-998f-343ae8af22c3",  # 238
        "8702788c-42cb-59d4-a4d0-6a01d68608cc",  # 2754
        "340f30ed-0ea0-5c22-a27f-0b11d4063191",  # 4030
        "4281d763-6817-5907-893b-a6e3608b9144",  # 6500
        "e9631005-8585-58a6-80c0-775ff9d69efc",  # 6868
    ]

    # 1. Cả 6 tài liệu D6 có PDF hợp lệ -> 200 OK, application/pdf, %PDF-, inline filename="utt.pdf"
    for pb_id in valid_6_pbs:
        r_pdf = client.get(f"/api/v1/d8/cong-khai/can-cu/d6/{pb_id}")
        assert r_pdf.status_code == 200
        assert r_pdf.headers["content-type"].startswith("application/pdf")
        assert r_pdf.content.startswith(b"%PDF-")
        assert r_pdf.headers["content-disposition"] == 'inline; filename="utt.pdf"'
        assert r_pdf.headers["x-content-type-options"] == "nosniff"

    # 2. 1710/QĐ-ĐHCNGTVT bị hỏng nhị phân PDF -> tự động trả 200 OK text/html sạch có id="page-7" & nội dung Điều 7
    r_1710_html = client.get(f"/api/v1/d8/cong-khai/can-cu/d6/{pb_1710}")
    assert r_1710_html.status_code == 200
    assert r_1710_html.headers["content-type"].startswith("text/html")
    assert 'id="page-7"' in r_1710_html.text
    assert 'id="page-8"' in r_1710_html.text
    assert "Điều 7. Tổ chức đăng ký học tập" in r_1710_html.text

    # 3. Thiếu file vật lý trên đĩa đối với tài liệu hợp lệ (1545) -> tự động rơi về render HTML như cũ
    with monkeypatch.context() as m:
        m.setattr(tep, "ROOT", tmp_path)
        r_html = client.get(f"/api/v1/d8/cong-khai/can-cu/d6/{valid_6_pbs[0]}")
        assert r_html.status_code == 200
        assert r_html.headers["content-type"].startswith("text/html")
        assert 'id="page-1"' in r_html.text

    # 4. Tài liệu không công khai (NOI_BO_CAN_BO) hoặc không tồn tại -> 404
    pb_internal = db_d8_session.execute(
        text(
            """
            SELECT p.ma_phien_ban
            FROM public.phien_ban_tai_lieu p
            JOIN public.tai_lieu t ON t.ma_tai_lieu = p.tai_lieu_id
            WHERE t.pham_vi_truy_cap <> 'CONG_KHAI'
            LIMIT 1
            """
        )
    ).scalar()
    assert pb_internal is not None
    assert client.get(f"/api/v1/d8/cong-khai/can-cu/d6/{pb_internal}").status_code == 404
    assert client.get(f"/api/v1/d8/cong-khai/can-cu/d6/{uuid4()}").status_code == 404
