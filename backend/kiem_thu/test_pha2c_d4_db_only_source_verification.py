"""
Kiểm thử Pha 2C-D4b-1:
Xác minh nguồn tệp gốc từ bảng public.tep_tai_lieu + tệp vật lý trên đĩa,
chế độ chuyển tiếp (CHUYEN_TIEP) vs bắt buộc DB (DB_ONLY), toàn bộ ca âm tính fail-closed
và kiểm định tính toàn vẹn Runner D4.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import uuid
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

os.environ.setdefault("URL_CSDL", "postgresql+psycopg://utt_ung_dung@127.0.0.1:5435/utt_ai_assistant_staging")
os.environ["BAT_LLM"] = "False"
os.environ["GEMINI_API_KEY"] = ""
os.environ["FAISS_ACTIVE"] = "False"
os.environ["CHE_DO_CHIA_DOAN_BO_NHO"] = "DIEU_KHOAN_LIEN_TRANG"
os.environ["BAT_SUBCHUNK_DIEU"] = "False"

from cong_cu import chay_artifact_sql_p2c_d4 as runner_d4
from kiem_thu.conftest import tao_phien_kiem_thu_rollback
from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien
from ung_dung.luoc_do.khuon_mau import YeuCauGuiCauHoi
from ung_dung.mo_hinh.csdl import PhienBanTaiLieu, TaiLieu, TepTaiLieu
from ung_dung.tao_cau_tra_loi import xac_minh_tep_goc as xm_mod
from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
from ung_dung.tao_cau_tra_loi.ung_vien_rag import chuan_hoa_ung_vien_doan, xay_dung_trich_dan_tu_ung_vien

PB_1710 = "0bfb5194-97e0-4e31-84d3-1deef5e75253"
SHA_1710 = "1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab"
BYTES_1710 = 1021476


@pytest.fixture(scope="module")
def db_rollback_session():
    with tao_phien_kiem_thu_rollback() as session:
        yield session


def _fake_db(pb_obj, tl_obj, tep_objs):
    """Giả lập Session SQLAlchemy đơn giản phục vụ kiểm thử đơn vị âm tính ngoại tuyến."""
    class _FakeQuery:
        def __init__(self, model):
            self.model = model

        def filter(self, *args, **kwargs):
            return self

        def first(self):
            if self.model is PhienBanTaiLieu:
                return pb_obj
            if self.model is TaiLieu:
                return tl_obj
            return None

        def all(self):
            if self.model is TepTaiLieu:
                return list(tep_objs)
            return []

    class _FakeDB:
        def query(self, model):
            return _FakeQuery(model)

    return _FakeDB()


def test_db_only_rejects_unregistered_1710_whitelist_and_synthetic_candidates(monkeypatch):
    """Trong chế độ DB_ONLY, SO_HIEU_CO_TEP_GOC_XAC_MINH bị bỏ qua hoàn toàn -> fail-closed."""
    monkeypatch.setenv("CHE_DO_XAC_MINH_TEP_GOC", "DB_ONLY")

    pb = SimpleNamespace(ma_phien_ban=uuid.UUID(PB_1710), tai_lieu_id=uuid.uuid4(), trang_thai_hieu_luc="DA_XAC_MINH_HIEU_LUC")
    tl = SimpleNamespace(ma_tai_lieu=pb.tai_lieu_id, so_hieu="1710/QĐ-ĐHCNGTVT", da_xoa=False)
    fake_db = _fake_db(pb, tl, [])

    res = xm_mod.xac_minh_tep_goc_theo_phien_ban(fake_db, PB_1710, so_hieu="1710/QĐ-ĐHCNGTVT")
    assert res["hop_le"] is False
    assert res["nguon_xac_minh"] == "NONE"
    assert res["ly_do"] == "KHONG_CO_BAN_GHI_TEP_TAI_LIEU"

    uv_synthetic_1710 = chuan_hoa_ung_vien_doan({
        "ma_doan": str(uuid.uuid4()),
        "phien_ban_id": PB_1710,
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_tai_lieu": "Quy chế đào tạo",
        "so_trang": 19,
        "noi_dung": "Sinh viên được đăng ký học cải thiện điểm để cải thiện điểm TBC tích lũy.",
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "pham_vi_truy_cap": "CONG_KHAI",
        "diem_bm25": 9.5,
        "diem_rerank": 0.9,
    })
    ok_bm, reason_bm, _ = BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro(
        "Điều kiện để sinh viên được đăng ký học cải thiện điểm học phần tại UTT là gì?",
        [uv_synthetic_1710],
        pham_vi_cho_phep=["CONG_KHAI"],
    )
    assert ok_bm is False
    assert "DB_ONLY" in reason_bm or "fail-closed" in reason_bm

    td = xay_dung_trich_dan_tu_ung_vien(uv_synthetic_1710, thu_tu_uu_tien=1)
    assert td is not None and td["da_xac_minh_tep_goc"] is False


def test_db_physical_negative_tamper_wrong_sha_missing_file_bad_version_and_db_error(tmp_path, monkeypatch):
    """Kiểm tra mọi trường hợp sai lệch dữ liệu/tệp/phiên bản/lỗi DB đều bị chặn fail-closed."""
    monkeypatch.setenv("CHE_DO_XAC_MINH_TEP_GOC", "DB_ONLY")

    du_lieu_dir = tmp_path / "du_lieu"
    du_lieu_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = du_lieu_dir / "QUYET_DINH_1710_QD_DHCNGTVT.pdf"
    good_bytes = b"%PDF-1.4\nUTT-1710-TEST-PAYLOAD\n"
    pdf_path.write_bytes(good_bytes)
    good_sha = hashlib.sha256(good_bytes).hexdigest()
    good_size = len(good_bytes)

    pb_uuid = uuid.UUID(PB_1710)
    tl_uuid = uuid.uuid4()
    pb = SimpleNamespace(ma_phien_ban=pb_uuid, tai_lieu_id=tl_uuid, trang_thai_hieu_luc="DA_XAC_MINH_HIEU_LUC")
    tl = SimpleNamespace(ma_tai_lieu=tl_uuid, so_hieu="1710/QĐ-ĐHCNGTVT", da_xoa=False)
    tep = SimpleNamespace(
        ma_tep=uuid.uuid4(),
        phien_ban_id=pb_uuid,
        loai_tep="pdf",
        duong_dan_luu="du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf",
        kich_thuoc_bytes=good_size,
        ma_bam_sha256=good_sha,
    )

    # 1. Hợp lệ khớp 100%
    res_ok = xm_mod.xac_minh_tep_goc_theo_phien_ban(
        _fake_db(pb, tl, [tep]), PB_1710, thu_muc_goc_du_lieu=du_lieu_dir
    )
    assert res_ok["hop_le"] is True and res_ok["nguon_xac_minh"] == "DB_PHYSICAL"

    # 2. Sai 1 byte nội dung cùng kích thước -> SHA256_TEP_KHONG_KHOP
    pdf_path.write_bytes(b"%PDF-1.4\nUTT-1710-TEST-PAYLOAX\n")
    res_flip = xm_mod.xac_minh_tep_goc_theo_phien_ban(
        _fake_db(pb, tl, [tep]), PB_1710, thu_muc_goc_du_lieu=du_lieu_dir
    )
    assert res_flip["hop_le"] is False and res_flip["ly_do"] == "SHA256_TEP_KHONG_KHOP"

    # 3. Khôi phục file nhưng sai hash trong DB -> SHA256_TEP_KHONG_KHOP
    pdf_path.write_bytes(good_bytes)
    tep_bad_sha = SimpleNamespace(**{**tep.__dict__, "ma_bam_sha256": "0" * 64})
    res_bad_sha = xm_mod.xac_minh_tep_goc_theo_phien_ban(
        _fake_db(pb, tl, [tep_bad_sha]), PB_1710, thu_muc_goc_du_lieu=du_lieu_dir
    )
    assert res_bad_sha["hop_le"] is False and res_bad_sha["ly_do"] == "SHA256_TEP_KHONG_KHOP"

    # 4. File không tồn tại -> TEP_VAT_LY_KHONG_TON_TAI
    pdf_path.unlink()
    res_missing = xm_mod.xac_minh_tep_goc_theo_phien_ban(
        _fake_db(pb, tl, [tep]), PB_1710, thu_muc_goc_du_lieu=du_lieu_dir
    )
    assert res_missing["hop_le"] is False and res_missing["ly_do"] == "TEP_VAT_LY_KHONG_TON_TAI"
    pdf_path.write_bytes(good_bytes)

    # 5. Sai phien_ban_id / phiên bản chưa xác minh / tài liệu bị xóa
    tep_wrong_pb = SimpleNamespace(**{**tep.__dict__, "phien_ban_id": uuid.uuid4()})
    res_wpb = xm_mod.xac_minh_tep_goc_theo_phien_ban(
        _fake_db(pb, tl, [tep_wrong_pb]), PB_1710, thu_muc_goc_du_lieu=du_lieu_dir
    )
    assert res_wpb["hop_le"] is False and res_wpb["ly_do"] == "TEP_SAI_PHIEN_BAN_ID"

    pb_inactive = SimpleNamespace(ma_phien_ban=pb_uuid, tai_lieu_id=tl_uuid, trang_thai_hieu_luc="CHO_RA_SOAT")
    res_inact = xm_mod.xac_minh_tep_goc_theo_phien_ban(
        _fake_db(pb_inactive, tl, [tep]), PB_1710, thu_muc_goc_du_lieu=du_lieu_dir
    )
    assert res_inact["hop_le"] is False and res_inact["ly_do"] == "PHIEN_BAN_KHONG_HIEU_LUC_HOAC_DA_XOA"

    tl_deleted = SimpleNamespace(ma_tai_lieu=tl_uuid, so_hieu="1710/QĐ-ĐHCNGTVT", da_xoa=True)
    res_del = xm_mod.xac_minh_tep_goc_theo_phien_ban(
        _fake_db(pb, tl_deleted, [tep]), PB_1710, thu_muc_goc_du_lieu=du_lieu_dir
    )
    assert res_del["hop_le"] is False and res_del["ly_do"] == "PHIEN_BAN_KHONG_HIEU_LUC_HOAC_DA_XOA"

    # 6. Lỗi đọc DB -> fail-closed (dù đang ở CHUYEN_TIEP)
    monkeypatch.setenv("CHE_DO_XAC_MINH_TEP_GOC", "CHUYEN_TIEP")

    class _BrokenDB:
        def query(self, *_args, **_kwargs):
            raise RuntimeError("DB_CONNECTION_LOST")

    res_err = xm_mod.xac_minh_tep_goc_theo_phien_ban(
        _BrokenDB(), PB_1710, so_hieu="1710/QĐ-ĐHCNGTVT", thu_muc_goc_du_lieu=du_lieu_dir
    )
    assert res_err["hop_le"] is False and res_err["ly_do"].startswith("LOI_TRUY_VAN_DB:")


def test_path_traversal_absolute_and_symlink_junction_blocked(tmp_path):
    """Chặn đường dẫn tuyệt đối, '..', backslash, null byte và symlink/junction trỏ ra ngoài du_lieu/."""
    du_lieu_dir = tmp_path / "du_lieu"
    du_lieu_dir.mkdir()
    outside_dir = tmp_path / "outside"
    outside_dir.mkdir()
    secret_pdf = outside_dir / "secret.pdf"
    secret_pdf.write_bytes(b"%PDF-1.4\nSECRET")

    for bad_path in (
        "",
        "C:\\Windows\\System32\\drivers\\etc\\hosts",
        "/etc/passwd",
        "du_lieu\\QUYET_DINH_1710_QD_DHCNGTVT.pdf",
        "du_lieu/../outside/secret.pdf",
        "du_lieu/sub/../../outside/secret.pdf",
        "outside/secret.pdf",
        "du_lieu/test\x00.pdf",
    ):
        resolved, ly_do = xm_mod.giai_ma_va_kiem_tra_duong_dan_tep_goc(bad_path, thu_muc_goc_du_lieu=du_lieu_dir)
        assert resolved is None, f"Phải chặn đường dẫn không an toàn: {bad_path}"
        assert ly_do != "OK"

    # Tạo Windows directory junction thực tế từ du_lieu/link_ngoai -> outside (không cần quyền Admin)
    junc_dir = du_lieu_dir / "link_ngoai"
    proc = subprocess.run(
        ["cmd", "/c", "mklink", "/J", str(junc_dir), str(outside_dir)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode == 0:
        resolved_j, ly_do_j = xm_mod.giai_ma_va_kiem_tra_duong_dan_tep_goc(
            "du_lieu/link_ngoai/secret.pdf", thu_muc_goc_du_lieu=du_lieu_dir
        )
        assert resolved_j is None and "SYMLINK" in ly_do_j

    # Mô phỏng file symlink trực tiếp qua patch is_symlink
    sym_fake = du_lieu_dir / "sym.pdf"
    sym_fake.write_bytes(b"%PDF-1.4\nSYM")
    with patch.object(Path, "is_symlink", autospec=True, side_effect=lambda self: self == sym_fake):
        resolved_s, ly_do_s = xm_mod.giai_ma_va_kiem_tra_duong_dan_tep_goc(
            "du_lieu/sym.pdf", thu_muc_goc_du_lieu=du_lieu_dir
        )
        assert resolved_s is None and "SYMLINK" in ly_do_s


def test_e2e_db_only_behavior_on_live_db_and_tamper_fails_closed(db_rollback_session, tmp_path, monkeypatch):
    """
    Kiểm thử E2E trên dữ liệu thật của phiên CSDL hiện tại:
    - Nếu tep_tai_lieu chưa có 1710 (Config A/D): DB_ONLY chặn hoàn toàn 1710 (THIEU_CAN_CU).
    - Nếu tep_tai_lieu đã có 1710 (Config B): DB_ONLY cho phép 1710 (DB_PHYSICAL, da_xac_minh_tep_goc=True),
      vẫn chặn 28 văn bản khác, và ngay khi giả mạo file trên đĩa hoặc hỏng DB -> THIEU_CAN_CU fail-closed.
    """
    tep_1710 = db_rollback_session.query(TepTaiLieu).filter(TepTaiLieu.phien_ban_id == uuid.UUID(PB_1710)).first()
    q_1710_qa = "Điều kiện để sinh viên được đăng ký học cải thiện điểm học phần tại UTT là gì?"
    q_1710_bm = "Sinh viên bị ốm đau đột xuất trong ngày thi phải làm thủ tục xin hoãn thi thế nào?"
    q_other_doc = "Sinh viên nội trú ký túc xá UTT có bị cấm mang thú cưng hoặc nấu ăn trong phòng ở không?"

    monkeypatch.setenv("CHE_DO_XAC_MINH_TEP_GOC", "DB_ONLY")

    if tep_1710 is None:
        for q_test in (q_1710_qa, q_1710_bm):
            resp = xu_ly_cau_hoi_sinh_vien(
                YeuCauGuiCauHoi(cau_hoi=q_test, doi_tuong="SINH_VIEN"),
                db=db_rollback_session,
                nguoi_dung_xac_thuc=None,
            )
            assert resp.co_trang_thai == "THIEU_CAN_CU"
            assert resp.danh_sach_trich_dan == []
    else:
        for q_test in (q_1710_qa, q_1710_bm):
            resp_ok = xu_ly_cau_hoi_sinh_vien(
                YeuCauGuiCauHoi(cau_hoi=q_test, doi_tuong="SINH_VIEN"),
                db=db_rollback_session,
                nguoi_dung_xac_thuc=None,
            )
            assert resp_ok.co_trang_thai == "DA_TRA_LOI"
            assert len(resp_ok.danh_sach_trich_dan) >= 1
            assert all(c.da_xac_minh_tep_goc is True and c.so_hieu_tai_lieu == "1710/QĐ-ĐHCNGTVT" for c in resp_ok.danh_sach_trich_dan)

        # 28 văn bản khác không có trong tep_tai_lieu vẫn phải bị từ chối trong DB_ONLY
        resp_other = xu_ly_cau_hoi_sinh_vien(
            YeuCauGuiCauHoi(cau_hoi=q_other_doc, doi_tuong="SINH_VIEN"),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp_other.co_trang_thai == "THIEU_CAN_CU"
        assert resp_other.danh_sach_trich_dan == []

        # Giả mạo PDF vật lý qua thư mục du_lieu giả lập -> cả QA lẫn BM25 phải fail-closed
        tamper_dir = tmp_path / "du_lieu"
        tamper_dir.mkdir()
        (tamper_dir / "QUYET_DINH_1710_QD_DHCNGTVT.pdf").write_bytes(b"%PDF-1.4\nTAMPERED")
        monkeypatch.setattr(xm_mod, "THU_MUC_DU_LIEU_MAC_DINH", tamper_dir)

        for q_test in (q_1710_qa, q_1710_bm):
            resp_tamper = xu_ly_cau_hoi_sinh_vien(
                YeuCauGuiCauHoi(cau_hoi=q_test, doi_tuong="SINH_VIEN"),
                db=db_rollback_session,
                nguoi_dung_xac_thuc=None,
            )
            assert resp_tamper.co_trang_thai == "THIEU_CAN_CU"
            assert resp_tamper.danh_sach_trich_dan == []


def test_runner_d4_sql_integrity_and_scope_guards(tmp_path):
    """Kiểm tra Runner D4 từ chối SQL sửa ngoài phạm vi hoặc thay đổi 1 byte sau khi chốt."""
    reg_sql = Path(__file__).resolve().parents[2] / "docs" / "08-rag-quality" / "DATA-ACCURACY-AUDIT" / "PHASE2C-D4-REGISTER-1710.sql"
    undo_sql = Path(__file__).resolve().parents[2] / "docs" / "08-rag-quality" / "DATA-ACCURACY-AUDIT" / "PHASE2C-D4-TARGETED-UNDO.sql"

    runner_d4._kiem_tra_tinh_sql_d4(reg_sql.read_bytes(), "PHASE2C_REGISTER_1710_PDF")
    runner_d4._kiem_tra_tinh_sql_d4(undo_sql.read_bytes(), "PHASE2C_UNDO_1710_PDF")
    runner_d4._kiem_tra_tep_vat_ly_1710()

    with pytest.raises(PermissionError, match="ABORT_D4_FORBIDDEN_DML"):
        runner_d4._kiem_tra_tinh_sql_d4(
            b"UPDATE public.kho_hoi_dap SET trang_thai_hieu_luc='CON_HIEU_LUC';",
            "PHASE2C_REGISTER_1710_PDF",
        )
    with pytest.raises(PermissionError, match="ABORT_D4_REGISTER_SQL_MISSING"):
        runner_d4._kiem_tra_tinh_sql_d4(
            reg_sql.read_bytes().replace(PB_1710.encode(), str(uuid.uuid4()).encode()),
            "PHASE2C_REGISTER_1710_PDF",
        )
