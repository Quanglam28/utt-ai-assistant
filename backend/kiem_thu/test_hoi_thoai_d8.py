"""Kiểm thử 4 nhóm sửa lỗi hội thoại D8 trên PostgreSQL tạm, 0 quota Gemini.

Từ thư mục backend chạy:
    python -B -X utf8 kiem_thu/test_hoi_thoai_d8.py
"""

# ruff: noqa: E402
import json
import os
import runpy
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
import pytest

if __name__ == "__main__":
    from chay_d8_doc_lap import main

    with TemporaryDirectory(prefix="utt_hoi_thoai_d8_") as tmp:
        home = Path(tmp).resolve()
        assert not home.is_relative_to(Path(__file__).resolve().parents[2])
        os.environ.update(
            BAT_XET_TUYEN_THU="True",
            THU_MUC_MINH_CHUNG_TUYEN_SINH=str(home / "anh"),
            PYTEST_ADDOPTS=(
                f'--basetemp="{home.as_posix()}/pytest" -v -k test_hoi_thoai_d8 '
                "kiem_thu/test_hoi_thoai_d8.py"
            ),
        )
        sys.argv = [sys.argv[0], "--ai"]
        sys.exit(main())

if not os.getenv("D8_TEST_HOME") or os.getenv("BAT_D8_AI") != "True":
    pytest.skip("Chỉ chạy bằng harness D8-AI cô lập", allow_module_level=True)

from kiem_thu.test_vong_doi_tai_lieu_d8 import (
    ASK,
    CHUNK,
    publish,
    upload,
)
from sqlalchemy import text
from ung_dung.cau_hinh.cai_dat import CauHinhHeThong, lay_cau_hinh
from ung_dung.luoc_do.khuon_mau import PhanHoiCauTraLoi, ThongTinTrichDan
from ung_dung.mo_hinh.csdl import PhienHoiThoai, TinNhan, TrichDanTinNhan
from ung_dung.vong_doi_tai_lieu import (
    ai_adapter as ai,
    dieu_phoi,
    hoi_thoai,
    nguon_chat,
)

pytest_plugins = ("kiem_thu.test_vong_doi_tai_lieu_d8",)
cfg = lay_cau_hinh()
KEY = "synthetic-for-hoi-thoai-tests"


def ask(client, q: str, doi_tuong: str = "SINH_VIEN", **fields):
    r = client.post(ASK, json={"cau_hoi": q, "doi_tuong": doi_tuong, **fields})
    assert r.status_code == 200, r.text
    return r.json()


@pytest.fixture(scope="module", autouse=True)
def migration(cluster):
    directory = Path(__file__).resolve().parents[1] / "di_chuyen_du_lieu"
    with cluster.connect().execution_options(isolation_level="AUTOCOMMIT") as db:
        for name in ("d8_ocr_up", "d8_ai_up", "xet_tuyen_thu_up"):
            db.exec_driver_sql(
                (directory / f"{name}.sql").read_text("utf8"),
                execution_options={"no_parameters": True},
            )


class FakeAi:
    def __init__(self):
        self.requests = []
        self.responses = []

    def respond(self, request):
        self.requests.append(request)
        if not self.responses:
            raise AssertionError("Không mong đợi gọi Gemini ngoài dự kiến!")
        nxt = self.responses.pop(0)
        if nxt == "timeout":
            raise httpx.ReadTimeout("mock")
        return httpx.Response(
            200, json={"candidates": [{"content": {"parts": [{"text": nxt}]}}]}
        )


@pytest.fixture(autouse=True)
def isolate_ai(monkeypatch, tmp_path):
    stub = FakeAi()
    monkeypatch.setattr(
        httpx.HTTPTransport,
        "handle_request",
        lambda self, request: stub.respond(request),
    )
    monkeypatch.setattr(cfg, "GEMINI_API_KEY", KEY)
    monkeypatch.setattr(cfg, "BAT_D8_AI_CHAT_TAI_LIEU", True)
    monkeypatch.setattr(cfg, "BAT_XET_TUYEN_THU", True)
    limiter = ai.lay_bo_kiem_soat_han_muc()
    monkeypatch.setattr(limiter, "duong_dan_tep_shared", str(tmp_path / "quota.json"))
    monkeypatch.setattr(limiter, "duong_dan_khoa", str(tmp_path / "quota.lock"))
    yield stub
    limiter.dat_lai_thong_ke()


def _mock_d6_reply(
    monkeypatch,
    body: str,
    *,
    so_hieu: str = "1710/QĐ-ĐHCNGTVT",
    ten_tai_lieu: str = "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT",
    excerpt: str | None = None,
    status: str = "DA_TRA_LOI",
    captured_queries: list | None = None,
):
    def fake_d6(req, db, nguoi_dung_xac_thuc):
        if captured_queries is not None:
            captured_queries.append(req.cau_hoi)
        session = (
            db.query(PhienHoiThoai).filter_by(khoa_phien=req.khoa_phien).first()
            if req.khoa_phien
            else None
        )
        if not session:
            session = PhienHoiThoai(
                khoa_phien="phien_" + uuid.uuid4().hex[:10],
                doi_tuong=req.doi_tuong or "KHAC",
            )
            db.add(session)
            db.flush()
        db.add(
            TinNhan(
                phien_id=session.ma_phien,
                vai_tro="nguoi_dung",
                doi_tuong_nguoi_dung=req.doi_tuong or "KHAC",
                noi_dung=req.cau_hoi,
            )
        )
        msg = TinNhan(
            phien_id=session.ma_phien,
            vai_tro="tro_ly",
            doi_tuong_nguoi_dung=req.doi_tuong or "KHAC",
            noi_dung=body,
            co_trang_thai=status,
        )
        db.add(msg)
        db.flush()
        cites = []
        if status == "DA_TRA_LOI":
            snippet = excerpt if excerpt is not None else body
            ref = TrichDanTinNhan(
                tin_nhan_id=msg.ma_tin_nhan,
                doan_id=CHUNK,
                so_trang=3,
                doan_trich_yeu=snippet,
                diem_tin_cay=0.65,
                thu_tu_uu_tien=1,
            )
            db.add(ref)
            db.flush()
            cites.append(
                ThongTinTrichDan(
                    ma_trich_dan=ref.ma_trich_dan,
                    ma_doan=CHUNK,
                    ten_tai_lieu=ten_tai_lieu,
                    so_hieu_tai_lieu=so_hieu,
                    so_trang=3,
                    doan_trich_yeu=snippet,
                    diem_tin_cay=0.65,
                    thu_tu_uu_tien=1,
                )
            )
        db.commit()
        return PhanHoiCauTraLoi(
            ma_tin_nhan=msg.ma_tin_nhan,
            khoa_phien=session.khoa_phien,
            doi_tuong=req.doi_tuong or "KHAC",
            noi_dung_cau_hoi=req.cau_hoi,
            noi_dung_cau_tra_loi=body,
            co_trang_thai=status,
            danh_sach_trich_dan=cites,
            thoi_gian_xu_ly_ms=1.0,
            thoi_gian_tao=datetime.now(timezone.utc),
        )

    monkeypatch.setattr(dieu_phoi, "xu_ly_cau_hoi_sinh_vien", fake_d6)


def test_group1_broad_questions_clarify_honestly(client, isolate_ai):
    # S01: học phí — nêu rõ có NĐ 238/2025 & QĐ 2754, trung thực chưa có mức thu/thanh toán, không bẫy "cách thanh toán"
    r_hp = ask(client, "học phí", doi_tuong="THI_SINH")
    assert r_hp["co_trang_thai"] == "DA_TRA_LOI"
    assert r_hp["nguon_sinh_tra_loi"] == "LAM_RO_CAU_HOI"
    assert r_hp["danh_sach_trich_dan"] == []
    body_hp = r_hp["noi_dung_cau_tra_loi"]
    assert "238/2025/NĐ-CP" in body_hp and "2754/QĐ-ĐHCNGTVT" in body_hp
    assert "chưa có bản gốc xác minh" in body_hp.lower()
    assert "cách thanh toán" not in body_hp.lower()

    # S04: chuẩn đầu ra — phân biệt Ngoại ngữ (QĐ 6500) và CNTT (QĐ 6868), kể cả viết tắt "cđr"
    for q_cdr in ("chuẩn đầu ra", "cđr"):
        r_cdr = ask(client, q_cdr, doi_tuong="SINH_VIEN")
        assert r_cdr["nguon_sinh_tra_loi"] == "LAM_RO_CAU_HOI"
        assert "6500" in r_cdr["noi_dung_cau_tra_loi"] and "6868" in r_cdr["noi_dung_cau_tra_loi"]

    # S02: học bổng — nêu QĐ 4030 và gợi ý điều kiện xét / mức / quy trình
    r_hb = ask(client, "học bổng", doi_tuong="THI_SINH")
    assert r_hb["nguon_sinh_tra_loi"] == "LAM_RO_CAU_HOI"
    body_hb = r_hb["noi_dung_cau_tra_loi"]
    assert "4030" in body_hb and "điều kiện xét" in body_hb.lower() and "mức học bổng" in body_hb.lower()

    # S03: tuyển sinh — gợi ý Xét tuyển thử, Tra cứu hồ sơ HS-UTT-..., Live Chat
    for role in ("HOC_SINH_THPT", "THI_SINH", "SINH_VIEN"):
        r_ts = ask(client, "tuyển sinh", doi_tuong=role)
        assert r_ts["nguon_sinh_tra_loi"] == "LAM_RO_CAU_HOI"
        body_ts = r_ts["noi_dung_cau_tra_loi"]
        assert "Xét tuyển thử" in body_ts and "HS-UTT-" in body_ts and "Live Chat" in body_ts

    # 0 Gemini quota cho toàn bộ câu làm rõ
    assert not isolate_ai.requests


def test_group1_branch_34b_d6_tuition_trap_intercepted(client, monkeypatch, isolate_ai):
    # Nếu câu học phí lạ lọt vào nhánh 3.4b của D6, tầng D8 phải chuyển thành LAM_RO_CAU_HOI trung thực (bỏ bẫy "cách thanh toán")
    _mock_d6_reply(
        monkeypatch,
        (
            "Mình có thể hỗ trợ tra cứu học phí UTT. Bạn muốn xem mức thu theo tín chỉ, "
            "thời hạn nộp, cách thanh toán hay chính sách miễn giảm học phí?"
        ),
        status="THIEU_CAN_CU",
    )
    r = ask(client, "học phí mới", doi_tuong="THI_SINH")
    assert r["co_trang_thai"] == "DA_TRA_LOI"
    assert r["nguon_sinh_tra_loi"] == "LAM_RO_CAU_HOI"
    assert r["danh_sach_trich_dan"] == []
    assert "238/2025/NĐ-CP" in r["noi_dung_cau_tra_loi"]
    assert "cách thanh toán" not in r["noi_dung_cau_tra_loi"].lower()
    assert not isolate_ai.requests


def test_group2_multi_turn_narrowing_and_followup_expansions(client, monkeypatch, isolate_ai):
    # 1. "học phí" -> "miễn giảm" -> "mức hưởng": neo lượt 2 (miễn giảm học phí) ưu tiên hơn lượt 1 (học phí)
    captured = []
    _mock_d6_reply(
        monkeypatch,
        "Điều 19. Cơ chế miễn, giảm học phí và hỗ trợ chi phí học tập theo Nghị định 238/2025/NĐ-CP.",
        so_hieu="238/2025/NĐ-CP",
        ten_tai_lieu="Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí",
        captured_queries=captured,
    )
    isolate_ai.responses = ["timeout"]
    t1 = ask(client, "học phí", doi_tuong="THI_SINH")
    t2 = ask(client, "miễn giảm", doi_tuong="THI_SINH", khoa_phien=t1["khoa_phien"])
    assert t2["nguon_sinh_tra_loi"] == "LAM_RO_CAU_HOI"
    t3 = ask(client, "mức hưởng", doi_tuong="THI_SINH", khoa_phien=t1["khoa_phien"])
    assert captured == ["mức miễn giảm học phí theo Nghị định 238/2025 và Quyết định 2754"]
    assert t3["noi_dung_cau_hoi"] == "mức hưởng"
    assert t3["co_trang_thai"] == "DA_TRA_LOI"

    # 2. "học bổng" -> "quy trình xét" khớp Điều 3 QĐ 4030 ("phương thức xét cấp")
    captured.clear()
    _mock_d6_reply(
        monkeypatch,
        "Điều 3. Phương thức xét, cấp HBKKHT theo điểm TBCHT từ cao xuống thấp.",
        so_hieu="4030/QĐ-ĐHCNGTVT",
        ten_tai_lieu="Quy định xét, cấp học bổng khuyến khích học tập",
        captured_queries=captured,
    )
    isolate_ai.responses = ["timeout"]
    hb1 = ask(client, "học bổng", doi_tuong="THI_SINH")
    hb2 = ask(client, "quy trình xét", doi_tuong="THI_SINH", khoa_phien=hb1["khoa_phien"])
    assert captured == ["phương thức xét cấp học bổng khuyến khích học tập QĐ 4030"]
    assert hb2["co_trang_thai"] == "DA_TRA_LOI"
    assert hb2["noi_dung_cau_hoi"] == "quy trình xét"

    # 3. "tuyển sinh" -> "hồ sơ" mở rộng thành "hồ sơ đăng ký xét tuyển đại học chính quy" (tránh dính Điều 20 hồ sơ giả)
    captured.clear()
    _mock_d6_reply(monkeypatch, "Không tìm thấy.", status="THIEU_CAN_CU", captured_queries=captured)
    ts1 = ask(client, "tuyển sinh", doi_tuong="THI_SINH")
    ts2 = ask(client, "hồ sơ", doi_tuong="THI_SINH", khoa_phien=ts1["khoa_phien"])
    assert captured == ["hồ sơ đăng ký xét tuyển đại học chính quy"]
    assert ts2["nguon_sinh_tra_loi"] == "TU_VAN_TUYEN_SINH"
    assert ts2["noi_dung_cau_hoi"] == "hồ sơ"


def test_group3_payment_variants_and_d6_synonym_postcheck(client, monkeypatch, isolate_ai):
    # Các biến thể thanh toán/nộp học phí bị chặn sạch (0 trích dẫn lạc đề, 0 Gemini)
    for q_pay in (
        "nộp hp",
        "nộp học phí",
        "đóng học phí",
        "thanh toán tiền học",
        "nộp học phí qua ngân hàng nào",
    ):
        r = ask(client, q_pay, doi_tuong="SINH_VIEN")
        assert r["co_trang_thai"] == "THIEU_CAN_CU", q_pay
        assert r["danh_sach_trich_dan"] == [], q_pay
        assert "Phòng Tài chính – Kế toán" in r["noi_dung_cau_tra_loi"], q_pay
    assert not isolate_ai.requests

    # Câu ngắn dùng viết tắt/đồng nghĩa D6 ("đuổi học", "đkhp", "thi cuối kỳ", "kì thi") KHÔNG bị hậu kiểm dấu chặn nhầm
    for q_short, d6_text in (
        ("đuổi học", "Điều 15. Sinh viên bị buộc thôi học nếu vi phạm quy chế."),
        ("đkhp", "Điều 7. Tổ chức đăng ký học phần theo học chế tín chỉ."),
        ("thi cuối kỳ", "Điều 9. Tổ chức thi kết thúc học phần cho sinh viên."),
        ("kì thi", "Điều 9. Sinh viên dự kỳ thi kết thúc học phần đúng lịch."),
    ):
        _mock_d6_reply(monkeypatch, d6_text, so_hieu="1710/QĐ-ĐHCNGTVT")
        isolate_ai.responses = ["timeout"]
        r = ask(client, q_short, doi_tuong="SINH_VIEN")
        assert r["co_trang_thai"] == "DA_TRA_LOI", q_short
        assert r["danh_sach_trich_dan"], q_short


def test_group1_dynamic_d8_tuition_doc_overrides_missing_notice(client, isolate_ai):
    # Khi cán bộ phát hành PDF D8 công khai về mức thu học phí, không khóa cứng thông báo "chưa có"
    publish(
        client,
        upload(
            client,
            number="999/TB-TCKT",
            tieu_de="Thông báo mức thu học phí và hướng dẫn nộp học phí năm học 2026-2027",
            body="Điều 1. Mức thu học phí theo tín chỉ là 450.000 đồng một tín chỉ. Sinh viên nộp học phí qua cổng thanh toán chính thức.",
        ),
    )
    r_hp = ask(client, "học phí", doi_tuong="SINH_VIEN")
    assert r_hp["nguon_sinh_tra_loi"] == "LAM_RO_CAU_HOI"
    assert "999/TB-TCKT" in r_hp["noi_dung_cau_tra_loi"]
    assert "chưa có bản gốc xác minh" not in r_hp["noi_dung_cau_tra_loi"].lower()
    assert not isolate_ai.requests


def test_group2_and_group3_tuition_payment_followup_and_s15(client, isolate_ai):
    # S05: "học phí" -> "cách thanh toán" bị chặn sạch, không trích QĐ 1710, giữ nguyên câu hỏi gốc
    r1 = ask(client, "học phí", doi_tuong="THI_SINH")
    r2 = ask(client, "cách thanh toán", doi_tuong="THI_SINH", khoa_phien=r1["khoa_phien"])
    assert r2["co_trang_thai"] == "THIEU_CAN_CU"
    assert r2["danh_sach_trich_dan"] == []
    assert r2["noi_dung_cau_hoi"] == "cách thanh toán"
    assert "1710" not in r2["noi_dung_cau_tra_loi"]
    assert hoi_thoai.TIEU_DE_TUYEN_SINH_D6 not in r2["noi_dung_cau_tra_loi"]
    assert "Cổng thông tin sinh viên" in r2["noi_dung_cau_tra_loi"]

    # S15: "cách đăng nhập cổng sinh viên đóng tiền" bị chặn sạch, không trích Điều 21
    r15 = ask(client, "cách đăng nhập cổng sinh viên đóng tiền", doi_tuong="SINH_VIEN")
    assert r15["co_trang_thai"] == "THIEU_CAN_CU"
    assert r15["danh_sach_trich_dan"] == []
    assert "Điều 21" not in r15["noi_dung_cau_tra_loi"]
    assert "1710" not in r15["noi_dung_cau_tra_loi"]
    assert not isolate_ai.requests


def test_group2_scholarship_followup_preserves_original_question(client, monkeypatch, isolate_ai):
    # S07: "học bổng" -> "điều kiện xét" mở rộng nội bộ thành "điều kiện xét học bổng khuyến khích học tập"
    captured = []
    dieu2_text = (
        "Thông tin tuyển sinh và điều kiện xét tuyển chính thức của UTT:\n\n"
        "Điều 2. Tiêu chuẩn và mức xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy."
    )
    _mock_d6_reply(
        monkeypatch,
        dieu2_text,
        so_hieu="4030/QĐ-ĐHCNGTVT",
        ten_tai_lieu="Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy",
        captured_queries=captured,
    )
    isolate_ai.responses = ["timeout"]  # ép fallback để kiểm tra cả sửa tiêu đề THI_SINH

    r1 = ask(client, "học bổng", doi_tuong="THI_SINH")
    r2 = ask(client, "điều kiện xét", doi_tuong="THI_SINH", khoa_phien=r1["khoa_phien"])

    assert captured == ["điều kiện xét học bổng khuyến khích học tập"]
    assert r2["co_trang_thai"] == "DA_TRA_LOI"
    assert r2["noi_dung_cau_hoi"] == "điều kiện xét"
    assert "Điều 2." in r2["noi_dung_cau_tra_loi"]
    assert "Điều 5" not in r2["noi_dung_cau_tra_loi"]
    # Nhóm 3.5: bỏ tiêu đề tuyển sinh sai chủ đề khi vai trò THI_SINH fallback sang QĐ 4030
    assert hoi_thoai.TIEU_DE_TUYEN_SINH_D6 not in r2["noi_dung_cau_tra_loi"]
    assert r2["noi_dung_cau_tra_loi"].startswith(hoi_thoai.TIEU_DE_TRUNG_TINH_D6)

    # Kiểm tra public.tin_nhan giữ nguyên câu hỏi gốc "điều kiện xét" (không lưu câu đã mở rộng)
    saved_user_msgs = client.conn.execute(
        text(
            """SELECT m.noi_dung FROM public.tin_nhan m
               JOIN public.phien_hoi_thoai s ON s.ma_phien=m.phien_id
               WHERE s.khoa_phien=:k AND m.vai_tro='nguoi_dung'
               ORDER BY m.thoi_gian_tao ASC"""
        ),
        {"k": r1["khoa_phien"]},
    ).scalars().all()
    assert saved_user_msgs == ["học bổng", "điều kiện xét"]


def test_group3_respects_gemini_insufficient_no_raw_d6_fallback(client, monkeypatch, isolate_ai):
    # Khi Gemini edit_legacy trả du_can_cu=False (INSUFFICIENT), TUYỆT ĐỐI KHÔNG rơi về câu trả lời thô sai đề của D6
    _mock_d6_reply(
        monkeypatch,
        "Điều 2. Thời gian tối đa để sinh viên hoàn thành khóa học là 02 lần thời gian thiết kế.",
        so_hieu="1710/QĐ-ĐHCNGTVT",
        excerpt="Điều 2. Thời gian tối đa để sinh viên hoàn thành khóa học là 02 lần thời gian thiết kế.",
    )
    isolate_ai.responses = [json.dumps({"du_can_cu": False, "cac_y": []})]

    r = ask(client, "Làm sao để xin xác nhận vay vốn ngân hàng chính sách xã hội?", doi_tuong="SINH_VIEN")
    assert r["co_trang_thai"] == "THIEU_CAN_CU"
    assert r["danh_sach_trich_dan"] == []
    assert r["nguon_sinh_tra_loi"] is None
    assert "Thời gian tối đa" not in r["noi_dung_cau_tra_loi"]
    assert "Live Chat" in r["noi_dung_cau_tra_loi"]
    assert len(isolate_ai.requests) == 1

    # Không lưu nguồn sai trong cả public.trich_dan_tin_nhan lẫn d8.trich_dan_tin_nhan
    assert (
        client.conn.scalar(
            text("SELECT count(*) FROM public.trich_dan_tin_nhan WHERE tin_nhan_id=:m"),
            {"m": r["ma_tin_nhan"]},
        )
        == 0
    )
    assert (
        client.conn.scalar(
            text("SELECT count(*) FROM d8.trich_dan_tin_nhan WHERE tin_nhan_id=:m"),
            {"m": r["ma_tin_nhan"]},
        )
        == 0
    )
    # Hỏi "xem nguồn" ngay sau đó cũng không lộ nguồn lạc đề
    src = ask(client, "xem nguồn", khoa_phien=r["khoa_phien"])
    assert src["noi_dung_cau_tra_loi"] == nguon_chat.NO_SOURCE


def test_group3_accented_bigram_postcheck_blocks_diacritic_collision(client, monkeypatch, isolate_ai):
    # Câu ngắn có dấu "phí kiểm toán" không được khớp giả vào văn bản chỉ có "kiếm" và "toàn"
    _mock_d6_reply(
        monkeypatch,
        "Điều 2. Sinh viên tìm kiếm thông tin trên toàn khóa học theo kế hoạch chuẩn.",
        so_hieu="1710/QĐ-ĐHCNGTVT",
        excerpt="Điều 2. Sinh viên tìm kiếm thông tin trên toàn khóa học theo kế hoạch chuẩn.",
    )
    # Đặt response nếu AI bị gọi sẽ fail (hậu kiểm có dấu phải chặn TRƯỚC khi gọi Gemini)
    r = ask(client, "phí kiểm toán", doi_tuong="SINH_VIEN")
    assert r["co_trang_thai"] == "THIEU_CAN_CU"
    assert r["danh_sach_trich_dan"] == []
    assert "tìm kiếm" not in r["noi_dung_cau_tra_loi"]
    assert not isolate_ai.requests


def test_group3_s06_mghp_not_hijacked_by_narrow_thuong_binh_qa(client, isolate_ai):
    # S06: "miễn giảm học phí" (kể cả nối sau "học phí") không bị QA hẹp con thương binh chiếm chỗ
    r1 = ask(client, "học phí", doi_tuong="THI_SINH")
    r2 = ask(client, "miễn giảm học phí", doi_tuong="THI_SINH", khoa_phien=r1["khoa_phien"])
    assert r2["co_trang_thai"] == "DA_TRA_LOI"
    assert r2["nguon_sinh_tra_loi"] == "LAM_RO_CAU_HOI"
    body = r2["noi_dung_cau_tra_loi"]
    assert "238/2025/NĐ-CP" in body and "2754/QĐ-ĐHCNGTVT" in body
    assert "Giảm 70%" in body and "Giảm 50%" in body and "Miễn 100%" in body
    assert not body.startswith("Sinh viên hệ đại học chính quy là con thương binh")
    assert not isolate_ai.requests


def test_group3_thi_sinh_header_kept_only_for_admission_docs(client, monkeypatch, isolate_ai):
    # Tài liệu tuyển sinh thật (01/DA) giữ nguyên tiêu đề tuyển sinh
    admission_body = (
        f"{hoi_thoai.TIEU_DE_TUYEN_SINH_D6}\n\n"
        "Phương thức xét tuyển đại học chính quy năm 2025 theo Đề án tuyển sinh."
    )
    _mock_d6_reply(
        monkeypatch,
        admission_body,
        so_hieu="01/DA-DHCNGTVT-2025",
        ten_tai_lieu="Đề án tuyển sinh trình độ đại học chính quy năm 2025",
    )
    isolate_ai.responses = ["timeout"]
    r_adm = ask(client, "Phương thức xét tuyển đại học chính quy năm 2025 gồm những gì?", doi_tuong="THI_SINH")
    assert r_adm["noi_dung_cau_tra_loi"].startswith(hoi_thoai.TIEU_DE_TUYEN_SINH_D6)


def test_group3_security_102_and_3318_still_blocked_both_roles(client, isolate_ai):
    for role in ("THI_SINH", "SINH_VIEN"):
        r102 = client.post(
            ASK,
            json={
                "cau_hoi": "Định mức thanh toán công tác phí theo Quy chế 102/QC-DHCNGTVT-NB?",
                "doi_tuong": role,
            },
        )
        assert r102.status_code == 200
        j102 = r102.json()
        assert j102["co_trang_thai"] == "THIEU_CAN_CU"
        assert j102["danh_sach_trich_dan"] == []
        assert "nội bộ" in j102["noi_dung_cau_tra_loi"].lower()

        r3318 = client.post(
            ASK,
            json={
                "cau_hoi": "Tiêu chí đánh giá xếp loại kết quả lao động hàng tháng theo Quy chế 3318?",
                "doi_tuong": role,
            },
        )
        assert r3318.status_code == 200
        j3318 = r3318.json()
        assert j3318["co_trang_thai"] == "THIEU_CAN_CU"
        assert j3318["danh_sach_trich_dan"] == []
    assert not isolate_ai.requests


def test_all_8_flags_default_false_and_d6_untouched(monkeypatch):
    defaults = CauHinhHeThong.model_fields
    flags = (
        "BAT_DE_XUAT_QA_LIVE_CHAT",
        "BAT_KIEM_DUYET_QA",
        "BAT_XUAT_BAN_QA_LIVE_CHAT",
        "BAT_QUAN_LY_VONG_DOI_TAI_LIEU",
        "BAT_OCR_PDF_SCAN",
        "BAT_D8_AI",
        "BAT_D8_AI_CHAT_TAI_LIEU",
        "BAT_XET_TUYEN_THU",
    )
    for flag in flags:
        assert defaults[flag].default is False, f"{flag} phải mặc định False"
        monkeypatch.setattr(cfg, flag, False)

    from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien

    app = runpy.run_path(
        str(Path(__file__).resolve().parents[1] / "ung_dung/chinh.py")
    )["ung_dung"]
    assert any(getattr(r, "endpoint", None) is xu_ly_cau_hoi_sinh_vien for r in app.routes)
    assert not any(getattr(r, "endpoint", None) is dieu_phoi.question for r in app.routes)
    assert not any(r.path.startswith("/api/v1/d8") for r in app.routes)
