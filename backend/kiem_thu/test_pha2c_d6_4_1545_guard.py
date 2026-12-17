"""D6-4 regression across pre, apply and targeted undo."""
import os

import pytest

from kiem_thu.conftest import tao_phien_kiem_thu_rollback
from ung_dung.api.v1.dieu_tuyen import lay_quan_ly_dong_bo
from ung_dung.tien_ich import guard_1545 as tx
from ung_dung.tao_cau_tra_loi import xac_minh_tep_goc as xm
from ung_dung.tao_cau_tra_loi.ung_vien_rag import ung_vien_hop_le_bao_mat
from kiem_thu.test_pha2c_d6_3_6868_6500_guard import _ask, _cites

ACTIVE = os.getenv("UTT_TEST_RELEASE_STAGE") == "P2C_D6_4_1545"


@pytest.fixture(scope="module")
def session():
    with tao_phien_kiem_thu_rollback() as s:
        yield s


def test_contract(session, tmp_path):
    manager = lay_quan_ly_dong_bo()
    assert len(manager.bo_bm25.danh_sach_doan) == 174
    rows = manager.bm25_1545.danh_sach_doan
    assert len(rows) == (100 if ACTIVE else 0)
    assert not ung_vien_hop_le_bao_mat(dict(so_hieu=tx.NUMBER, ma_doan=tx.SUMMARY,
        phien_ban_id=tx.OLD, trang_thai_hieu_luc="CON_HIEU_LUC", trang_thai_xac_minh="DA_XAC_MINH"))
    info = xm.xac_minh_tep_goc_theo_phien_ban(session, tx.PB, so_hieu=tx.NUMBER)
    assert tx.verify_rows(rows, info) == ACTIVE
    if ACTIVE:
        for key, bad in [("ma_doan", tx.SUMMARY), ("phien_ban_id", tx.OLD),
                         ("tai_lieu_id", tx.QA), ("pham_vi_truy_cap", "NOI_BO_CAN_BO"),
                         ("raw_page_text", "tamper")]:
            assert not tx.verify_rows([dict(rows[0], **{key: bad}), *rows[1:]], info)
        assert not tx.verify_rows(rows[:-1], info)
        src = xm.THU_MUC_DU_LIEU_MAC_DINH / tx.PATH.split("/")[-1]
        buf = src.read_bytes()
        dest = tmp_path / "du_lieu" / src.name
        dest.parent.mkdir()
        for data in (buf[:-1], bytes([buf[0] ^ 1]) + buf[1:]):
            dest.write_bytes(data)
            assert not xm.xac_minh_tep_goc_theo_phien_ban(
                session, tx.PB, so_hieu=tx.NUMBER, thu_muc_goc_du_lieu=dest.parent)["hop_le"]


def test_general_and_variants(session):
    for q in ("UTT có hệ đào tạo từ xa trình độ đại học cho người vừa đi làm vừa học không?",
              "Trường UTT có đào tạo đại học từ xa không?",
              "chuong trinh dao tao tu xa trinh do dai hoc truong utt"):
        r = _ask(session, q)
        if ACTIVE:
            assert r.co_trang_thai == "DA_TRA_LOI"
            assert _cites(r) == [tx.NUMBER] * 4
            assert [str(c.ma_doan) for c in r.danh_sach_trich_dan] == [tx.uid(k) for k in tx.GENERAL]
            assert "K76" in r.noi_dung_cau_tra_loi and tx.safe_answer(r.noi_dung_cau_tra_loi)
        else:
            assert r.co_trang_thai == "THIEU_CAN_CU" and not _cites(r)


def test_personal(session):
    for question, ref, token in [
        ("Thời gian tối đa để hoàn thành khóa học?", "D5-5", "2 lần"),
        ("Đăng ký học phần tối đa bao nhiêu tín chỉ?", "D12-2", "3/2"),
        ("Khi nào bị cảnh báo học tập?", "D18-1", "24"),
        ("Điều kiện dự thi học phần lý thuyết?", "D16-2", "60%"),
        ("Điều kiện dự thi thực hành?", "D16-2", "đầy đủ"),
    ]:
        r = _ask(session, "ĐTTX K76 " + question)
        if ACTIVE:
            assert r.co_trang_thai == "DA_TRA_LOI" and _cites(r) == [tx.NUMBER] * 2
            assert str(r.danh_sach_trich_dan[-1].ma_doan) == tx.uid(ref)
            assert token in " ".join(r.noi_dung_cau_tra_loi.split())
        else:
            assert r.co_trang_thai == "THIEU_CAN_CU" and not _cites(r)


def test_refusals_and_transfer(session):
    questions = ["Vừa đi làm vừa học đại học từ xa UTT có những ngành nào?",
                 "Sinh viên hệ đào tạo từ xa bị buộc thôi học nếu quá hạn không?",
                 "Hệ đào tạo từ xa vắng mặt bao nhiêu thì bị cấm thi?"]
    questions += [f"Hệ từ xa {k} cảnh báo học tập khi nào?" for k in
                  ("K73", "K74", "K75", "73DCHT20123", "74DCHT20123", "75DCHT20123")]
    questions += ["ĐTTX K76 " + q for q in ("học phí", "chỉ tiêu", "điểm chuẩn", "tuyển sinh 2025",
                  "học bổng", "miễn giảm", "chuẩn đầu ra", "Điều 17 quy định gì?")]
    for q in questions:
        r = _ask(session, q)
        assert r.co_trang_thai == "THIEU_CAN_CU" and not _cites(r), q
    r = _ask(session, "Sinh viên K75 đang học chính quy bị buộc thôi học có được chuyển sang hệ đào tạo từ xa không?")
    assert r.co_trang_thai == "DA_TRA_LOI" and _cites(r) and all("1710" in x for x in _cites(r))


def test_intent_boundaries():
    for s in ("trực tuyến", "online", "LMS", "dịch vụ công", "Portal trực tuyến",
              "K76 cảnh báo học tập", "1710", "4030", "2754", "238", "6868", "6500"):
        assert tx.route(s) is None
    for s in ("70% online", "40/60", "thi cuối kỳ trực tuyến tùy chọn", "Quản trị kinh doanh"):
        assert not tx.safe_answer(s)
    assert tx.safe_answer("Điểm học phần = 0,3 * ĐQT + 0,7 * ĐKT")
