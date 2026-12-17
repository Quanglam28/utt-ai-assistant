"""
Hàng rào an toàn chung cho pytest dưới backend/kiem_thu/:
- Chặn mọi thao tác mở phiên ghi hoặc db.commit() trực tiếp ngoài savepoint rollback trên Staging 5435.
- Kiểm tra trước/sau bằng kết nối READ ONLY độc lập để bảo đảm 0 dòng thay đổi trên mọi bảng Staging.
- Bỏ qua các script CLI cũ chạy ở cấp module khi thu thập pytest.
"""

import os
from contextlib import contextmanager
from typing import Dict, Iterator

import psycopg
import pytest
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

collect_ignore = [
    "test_quick.py",
    "test_tim_kiem_4_cau.py",
    "test_10_ca_that_bai.py",
]

TRACKED_TABLES = (
    "kho_hoi_dap",
    "hoi_dap_nguon",
    "tai_lieu",
    "doan_tai_lieu",
    "phien_hoi_thoai",
    "tin_nhan",
    "trich_dan_tin_nhan",
    "danh_gia_phan_hoi",
    "phien_ho_tro_truc_tiep",
    "tin_nhan_ho_tro",
    "ticket_ho_tro",
)


def _chuan_dsn_psycopg(url_csdl: str) -> str:
    return (url_csdl or "").replace("+psycopg2", "").replace("+psycopg", "")


def _xac_minh_muc_tieu_an_toan(url_csdl: str) -> None:
    parsed = make_url(url_csdl)
    if parsed.host not in ("127.0.0.1", "localhost") or parsed.port == 5432 or parsed.port == 5433:
        raise RuntimeError(
            f"TEST_SAFETY_ABORT: Từ chối chạy kiểm thử trên host/port không thuộc Staging an toàn ({parsed.host}:{parsed.port}/{parsed.database})."
        )
    if parsed.port == 5438 and parsed.database == "utt_d64_test_20261217":
        return
    if parsed.database != "utt_ai_assistant_staging":
        raise RuntimeError(
            f"TEST_SAFETY_ABORT: Database mục tiêu không hợp lệ ({parsed.database})."
        )


def snapshot_db_counts(url_csdl: str | None = None) -> Dict[str, int]:
    """Chụp số lượng bản ghi các bảng trọng yếu bằng giao dịch READ ONLY độc lập."""
    target = url_csdl or os.environ.get("URL_CSDL", "")
    _xac_minh_muc_tieu_an_toan(target)
    dsn = _chuan_dsn_psycopg(target)
    counts: Dict[str, int] = {}
    with psycopg.connect(dsn) as conn:
        conn.read_only = True
        with conn.cursor() as cur:
            for tbl in TRACKED_TABLES:
                cur.execute(f"SELECT COUNT(*) FROM public.{tbl};")
                counts[tbl] = int(cur.fetchone()[0])
    return counts


def assert_db_counts_unchanged(before: Dict[str, int], url_csdl: str | None = None, label: str = "pytest") -> Dict[str, int]:
    """Khẳng định số lượng bản ghi trước và sau không thay đổi dù chỉ 1 dòng."""
    after = snapshot_db_counts(url_csdl)
    diffs = {
        tbl: (before.get(tbl), after.get(tbl))
        for tbl in TRACKED_TABLES
        if before.get(tbl) != after.get(tbl)
    }
    assert not diffs, f"[{label}] PHÁT HIỆN GHI DỮ LIỆU NGOÀI Ý MUỐN TRÊN STAGING: {diffs}"
    return after


@pytest.fixture(scope="session", autouse=True)
def _bao_ve_khong_ghi_staging_trong_pytest():
    """
    Chốt bảo vệ cấp session:
    1) Không cho phép Session.commit() thực thi ngoài savepoint rollback được đánh dấu tường minh.
    2) Chặn PhienLamViecCSDL() tạo phiên tự do trỏ vào Staging trong lúc chạy test.
    3) Kiểm tra trước và sau toàn phiên pytest bằng kết nối READ ONLY.
    """
    from ung_dung.co_so_du_lieu import ket_noi as kn

    url_csdl = os.environ.get("URL_CSDL") or kn.cai_dat.URL_CSDL
    _xac_minh_muc_tieu_an_toan(url_csdl)
    before_session = snapshot_db_counts(url_csdl)

    orig_commit = Session.commit
    orig_sessionmaker = kn.PhienLamViecCSDL

    def _safe_commit(self: Session):
        if self.info.get("_pytest_safe_savepoint_rollback") is True:
            bind = self.get_bind()
            if hasattr(bind, "in_transaction") and bind.in_transaction():
                return orig_commit(self)
        raise RuntimeError(
            "TEST_SAFETY_ABORT: Cấm gọi Session.commit() ngoài ngữ cảnh savepoint rollback được bảo vệ (_pytest_safe_savepoint_rollback)."
        )

    def _blocked_sessionmaker(*args, **kwargs):
        raise RuntimeError(
            "TEST_SAFETY_ABORT: Cấm mở PhienLamViecCSDL() trực tiếp trong pytest; hãy dùng fixture db_rollback_session."
        )

    Session.commit = _safe_commit  # type: ignore[method-assign]
    kn.PhienLamViecCSDL = _blocked_sessionmaker  # type: ignore[assignment]
    try:
        yield
    finally:
        Session.commit = orig_commit  # type: ignore[method-assign]
        kn.PhienLamViecCSDL = orig_sessionmaker  # type: ignore[assignment]
        assert_db_counts_unchanged(before_session, url_csdl, label="session_end")


@contextmanager
def tao_phien_kiem_thu_rollback() -> Iterator[Session]:
    """Mở phiên làm việc bọc transaction ngoài + savepoint + kiểm tra trước/sau READ ONLY."""
    from ung_dung.co_so_du_lieu.ket_noi import dong_co_csdl
    from ung_dung.api.v1.dieu_tuyen import lay_quan_ly_dong_bo

    url_csdl = os.environ.get("URL_CSDL", "")
    before = snapshot_db_counts(url_csdl)
    conn = dong_co_csdl.connect()
    trans = conn.begin()
    session = Session(bind=conn, join_transaction_mode="create_savepoint")
    session.info["_pytest_safe_savepoint_rollback"] = True
    if make_url(url_csdl).port == 5435 and os.environ.get("UTT_TEST_READ_ONLY") == "1":
        import uuid
        from sqlalchemy import event
        from ung_dung.mo_hinh.csdl import PhienHoiThoai, TinNhan, TrichDanTinNhan
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")

        @event.listens_for(session, "before_flush")
        def keep_conversation_in_memory(s, *_):
            for obj in list(s.new):
                for model, field in ((PhienHoiThoai, "ma_phien"), (TinNhan, "ma_tin_nhan"),
                                     (TrichDanTinNhan, "ma_trich_dan")):
                    if isinstance(obj, model):
                        if getattr(obj, field) is None:
                            setattr(obj, field, uuid.uuid4())
                        # Mirror the timestamp normally populated by the database.
                        if isinstance(obj, TinNhan) and obj.thoi_gian_tao is None:
                            from datetime import datetime, timezone
                            obj.thoi_gian_tao = datetime.now(timezone.utc)
                        s.expunge(obj)
                        break
    ql = lay_quan_ly_dong_bo()
    ql.dong_bo_toan_bo(session, chi_lay_da_xac_minh=True)
    try:
        yield session
    finally:
        session.close()
        trans.rollback()
        conn.close()
        assert_db_counts_unchanged(before, url_csdl, label="module_rollback")


UUIDS_5_PHA2C_D3 = (
    "da390703-e30a-4f03-a85f-61ee3f3f0e56",  # STT 71
    "4a08050d-1edc-492d-8bbe-1d68c5d3681e",  # STT 73
    "df6b864a-39ba-4df5-8ac2-fced15d42e00",  # STT 74
    "56911e66-c82c-4e42-9308-f658fb9f4c3c",  # STT 109
    "cb34050e-4659-49e7-b5fc-a5bd04d6d1ec",  # STT 138
)


def xac_minh_ho_so_trang_thai_pha2c(session: Session) -> dict:
    """
    Phân biệt rành mạch hai kịch bản kiểm thử đã định chuẩn:
    - P2C_D2B_BASELINE (mặc định): 150 Q&A (123 CON_HIEU_LUC / 27 CHO_RA_SOAT), 175 liên kết, 5 UUID D3 vẫn CHO_RA_SOAT.
    - P2C_D3_5QA (khi đặt UTT_TEST_RELEASE_STAGE=P2C_D3_5QA trên DB cô lập): 150 Q&A (128/22), 175 liên kết, đúng 5 UUID D3 là CON_HIEU_LUC.
    Luôn khẳng định STT 52 và STT 91 giữ CHO_RA_SOAT.
    """
    from ung_dung.mo_hinh.csdl import KhoHoiDap, HoiDapNguon

    stage = os.environ.get("UTT_TEST_RELEASE_STAGE", "P2C_D2B_BASELINE").strip().upper()
    if stage == "P2C_D2B_BASELINE":
        exp = {"stage": stage, "total": 150, "active": 123, "hold": 27, "links": 175, "d3_status": "CHO_RA_SOAT"}
    elif stage == "P2C_D3_5QA":
        exp = {"stage": stage, "total": 150, "active": 128, "hold": 22, "links": 175, "d3_status": "CON_HIEU_LUC"}
    elif stage == "P2C_D5_4030":
        exp = {"stage": stage, "total": 150, "active": 128, "hold": 22, "links": 183, "d3_status": "CON_HIEU_LUC"}
    elif stage == "P2C_D5D_512_B2":
        exp = {"stage": stage, "total": 150, "active": 125, "hold": 25, "links": 180, "d3_status": "CON_HIEU_LUC"}
    elif stage == "P2C_D5D3_2754_238":
        exp = {"stage": stage, "total": 150, "active": 125, "hold": 25, "links": 208, "d3_status": "CON_HIEU_LUC"}
    elif stage == "P2C_D6_4_1545":
        exp = {"stage": stage, "total": 150, "active": 124, "hold": 26, "links": 216, "d3_status": "CON_HIEU_LUC"}
    elif stage == "P2C_D6_3_6868_6500":
        exp = {"stage": stage, "total": 150, "active": 124, "hold": 26, "links": 213, "d3_status": "CON_HIEU_LUC"}
    else:
        raise ValueError(f"UTT_TEST_RELEASE_STAGE không hợp lệ: {stage}")

    total = session.query(KhoHoiDap).count()
    active_cnt = session.query(KhoHoiDap).filter(KhoHoiDap.trang_thai_hieu_luc == "CON_HIEU_LUC").count()
    hold_rows = session.query(KhoHoiDap).filter(KhoHoiDap.trang_thai_hieu_luc == "CHO_RA_SOAT").all()
    links_cnt = session.query(HoiDapNguon).count()

    assert total == exp["total"], f"[{stage}] Tổng Q&A phải là {exp['total']}, thực tế={total}"
    assert active_cnt == exp["active"], f"[{stage}] CON_HIEU_LUC phải là {exp['active']}, thực tế={active_cnt}"
    assert len(hold_rows) == exp["hold"], f"[{stage}] CHO_RA_SOAT phải là {exp['hold']}, thực tế={len(hold_rows)}"
    assert links_cnt == exp["links"], f"[{stage}] Tổng hoi_dap_nguon phải là {exp['links']}, thực tế={links_cnt}"

    d3_rows = session.query(KhoHoiDap).filter(KhoHoiDap.ma_qa.in_(UUIDS_5_PHA2C_D3)).all()
    assert len(d3_rows) == 5
    assert all(r.trang_thai_hieu_luc == exp["d3_status"] for r in d3_rows), (
        f"[{stage}] 5 Q&A D3 phải ở trạng thái {exp['d3_status']}, thực tế={[(str(r.ma_qa), r.trang_thai_hieu_luc) for r in d3_rows]}"
    )

    hold_ids = {str(r.ma_qa) for r in hold_rows}
    assert "e26da540-1606-4030-bde2-1269a3b7f8dc" in hold_ids  # STT 52 phải giữ CHO_RA_SOAT
    assert "07185dd2-2d22-4869-91a7-ac3b06b21355" in hold_ids  # STT 91 phải giữ CHO_RA_SOAT
    return {**exp, "hold_rows": hold_rows}
