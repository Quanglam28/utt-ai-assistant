"""
Module xác minh nguồn tài liệu từ bảng public.tep_tai_lieu kết hợp đối chiếu tệp vật lý trên đĩa.

Hỗ trợ hai chế độ vận hành qua biến môi trường CHE_DO_XAC_MINH_TEP_GOC (hoặc BAT_BUOC_TEP_GOC_TU_DB):
- CHUYEN_TIEP (mặc định khi chưa cấu hình): Ưu tiên xác minh bản ghi tep_tai_lieu + tệp vật lý trên đĩa;
  CHỈ khi tep_tai_lieu chưa có bản ghi cho phiên bản hợp lệ mới tra cứu tập chuyển tiếp SO_HIEU_CO_TEP_GOC_XAC_MINH.
  Nếu bản ghi tep_tai_lieu đã tồn tại nhưng sai SHA-256, sai kích thước, sai đường dẫn hoặc lỗi truy vấn DB -> FAIL CLOSED.
- DB_ONLY (bắt buộc tuyệt đối từ DB khi đã hoàn tất D4): Không bao giờ tra cứu danh sách trắng hardcode.
  Mọi phiên bản tài liệu bắt buộc có đúng 1 bản ghi tep_tai_lieu hợp lệ, tệp vật lý nằm an toàn trong du_lieu/
  (chặn đường dẫn tuyệt đối, traversal '..', symlink/junction), khớp kích thước bytes và khớp SHA-256.
  Bất kỳ lỗi thiếu bản ghi, sai hash, thiếu tệp hoặc lỗi đọc DB đều trả kết quả fail-closed.
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import os
import re
import uuid
from pathlib import Path, PurePosixPath
from typing import Any, Dict, Iterable, Optional, Tuple

from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

CHE_DO_CHUYEN_TIEP = "CHUYEN_TIEP"
CHE_DO_DB_ONLY = "DB_ONLY"

# Tập chuyển tiếp CHỈ dùng trong chế độ CHUYEN_TIEP khi Staging chưa chạy giao dịch đăng ký D4.
# Trong chế độ DB_ONLY, tập này hoàn toàn bị bỏ qua.
SO_HIEU_CO_TEP_GOC_XAC_MINH = {
    "1710/QĐ-ĐHCNGTVT",
}

THU_MUC_BACKEND = Path(__file__).resolve().parents[2]
THU_MUC_REPO = Path(__file__).resolve().parents[3]
THU_MUC_DU_LIEU_MAC_DINH = THU_MUC_REPO / "du_lieu"

_REGEX_DUONG_DAN_HOP_LE = re.compile(r"^du_lieu/[A-Za-z0-9_./-]+$")
_REGEX_SHA256_HEX = re.compile(r"^[0-9a-f]{64}$")
_LOAI_TEP_CHO_PHEP = {"pdf", "docx"}

_LY_DO_CHUA_DANG_KY_CHO_PHEP_CHUYEN_TIEP = {
    "CHUA_DANG_KY_TEP_GOC_XAC_MINH",
    "CHUYEN_TIEP_CHO_DANG_KY_TEP_TAI_LIEU",
    "CHUYEN_TIEP_CHUA_CO_PHIEN_BAN_ID",
    "TRANSITIONAL_WHITELIST",
}


def lay_che_do_xac_minh_tep_goc() -> str:
    """Đọc chế độ xác minh tệp gốc hiện tại từ cấu hình môi trường."""
    che_do_env = (os.getenv("CHE_DO_XAC_MINH_TEP_GOC") or "").strip().upper()
    if che_do_env == CHE_DO_DB_ONLY:
        return CHE_DO_DB_ONLY
    if che_do_env == CHE_DO_CHUYEN_TIEP:
        return CHE_DO_CHUYEN_TIEP
    bat_buoc_db = (os.getenv("BAT_BUOC_TEP_GOC_TU_DB") or "").strip().lower()
    if bat_buoc_db in ("1", "true", "yes", "on"):
        return CHE_DO_DB_ONLY
    return CHE_DO_CHUYEN_TIEP


def la_che_do_db_only() -> bool:
    """Trả về True nếu runtime đang chạy chế độ bắt buộc xác minh DB_ONLY."""
    return lay_che_do_xac_minh_tep_goc() == CHE_DO_DB_ONLY


def tinh_sha256_va_kich_thuoc_tep(duong_dan: Path) -> Tuple[str, int]:
    """Đọc tệp vật lý theo khối 64KB và trả về (sha256_hex_thuong, kich_thuoc_bytes)."""
    h = hashlib.sha256()
    tong_bytes = 0
    with duong_dan.open("rb") as fh:
        while True:
            khoi = fh.read(65536)
            if not khoi:
                break
            h.update(khoi)
            tong_bytes += len(khoi)
    return h.hexdigest().lower(), tong_bytes


def _co_la_lien_ket_bieu_tuong(p: Path) -> bool:
    """Kiểm tra symlink hoặc junction/reparse point trên Windows/POSIX."""
    if p.is_symlink():
        return True
    try:
        st = os.lstat(p)
        reparse = getattr(st, "st_reparse_tag", 0)
        if reparse:
            return True
    except OSError:
        return True
    return False


def giai_ma_va_kiem_tra_duong_dan_tep_goc(
    duong_dan_luu: str,
    thu_muc_goc_du_lieu: Optional[Path] = None,
) -> Tuple[Optional[Path], str]:
    """
    Xác thực đường dẫn lưu tương đối nằm chặt bên trong thư mục du_lieu/,
    chặn null byte, backslash, ổ đĩa/đường dẫn tuyệt đối, '..' và symlink/junction.
    """
    if not isinstance(duong_dan_luu, str) or not duong_dan_luu.strip():
        return None, "DUONG_DAN_TEP_RONG"

    raw = duong_dan_luu.strip()
    if "\x00" in raw or "\\" in raw:
        return None, "DUONG_DAN_CHUA_KY_TU_CAM"
    if raw.startswith("/") or ":" in raw or PurePosixPath(raw).is_absolute() or Path(raw).is_absolute():
        return None, "DUONG_DAN_TUYET_DOI_BI_CHAN"
    if "//" in raw or ".." in raw.split("/"):
        return None, "DUONG_DAN_TRAVERSAL_BI_CHAN"
    if not _REGEX_DUONG_DAN_HOP_LE.fullmatch(raw):
        return None, "DUONG_DAN_NGOAI_PHAM_VI_DU_LIEU"

    base_root = Path(thu_muc_goc_du_lieu) if thu_muc_goc_du_lieu is not None else THU_MUC_DU_LIEU_MAC_DINH
    if not base_root.exists() or not base_root.is_dir():
        return None, "THU_MUC_GOC_DU_LIEU_KHONG_TON_TAI"
    if _co_la_lien_ket_bieu_tuong(base_root):
        return None, "DUONG_DAN_SYMLINK_BI_CHAN"

    base_real = base_root.resolve(strict=True)
    rel_sub = raw[len("du_lieu/"):]
    rel_parts = rel_sub.split("/")

    cur = base_root
    for part in rel_parts:
        if part in ("", ".", ".."):
            return None, "DUONG_DAN_TRAVERSAL_BI_CHAN"
        cur = cur / part
        if cur.exists() or cur.is_symlink():
            if _co_la_lien_ket_bieu_tuong(cur):
                return None, "DUONG_DAN_SYMLINK_BI_CHAN"

    if not cur.exists():
        return None, "TEP_VAT_LY_KHONG_TON_TAI"
    if not cur.is_file():
        return None, "TEP_VAT_LY_KHONG_PHAI_FILE"

    try:
        resolved = cur.resolve(strict=True)
    except OSError:
        return None, "TEP_VAT_LY_KHONG_DOC_DUOC"

    try:
        chung = os.path.commonpath([str(base_real), str(resolved)])
    except ValueError:
        return None, "DUONG_DAN_THOAT_KHOI_DU_LIEU"

    if os.path.normcase(chung) != os.path.normcase(str(base_real)) or os.path.normcase(str(resolved)) == os.path.normcase(str(base_real)):
        return None, "DUONG_DAN_THOAT_KHOI_DU_LIEU"

    return resolved, "OK"


def xac_minh_ban_ghi_tep(
    tep: Any,
    pb: Any,
    tl: Any,
    thu_muc_goc_du_lieu: Optional[Path] = None,
    che_do: Optional[str] = None,
) -> Dict[str, Any]:
    """Xác minh toàn vẹn 1 bản ghi TepTaiLieu kèm trạng thái PhienBanTaiLieu/TaiLieu và tệp vật lý."""
    mode = che_do or lay_che_do_xac_minh_tep_goc()
    pb_id_str = str(getattr(pb, "ma_phien_ban", "")) if pb is not None else None
    so_hieu_tl = str(getattr(tl, "so_hieu", "") or "") if tl is not None else ""

    def _fail(ly_do: str, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        res = {
            "hop_le": False,
            "nguon_xac_minh": "NONE",
            "ly_do": ly_do,
            "phien_ban_id": pb_id_str,
            "ma_tep": str(getattr(tep, "ma_tep", "")) if tep is not None else None,
            "duong_dan_luu": getattr(tep, "duong_dan_luu", None) if tep is not None else None,
            "ma_bam_sha256": getattr(tep, "ma_bam_sha256", None) if tep is not None else None,
            "so_hieu": so_hieu_tl,
            "che_do": mode,
        }
        if extra:
            res.update(extra)
        return res

    if pb is None or tl is None:
        return _fail("THIEU_PHIEN_BAN_HOAC_TAI_LIEU")
    if bool(getattr(tl, "da_xoa", False)):
        return _fail("TAI_LIEU_DA_XOA")
    if getattr(pb, "trang_thai_hieu_luc", None) != "DA_XAC_MINH_HIEU_LUC":
        return _fail("PHIEN_BAN_CHUA_XAC_MINH_HIEU_LUC")
    if tep is None:
        return _fail("KHONG_CO_BAN_GHI_TEP_TAI_LIEU")
    if str(getattr(tep, "phien_ban_id", "")) != str(getattr(pb, "ma_phien_ban", "")):
        return _fail("TEP_SAI_PHIEN_BAN_ID")

    loai_tep = (getattr(tep, "loai_tep", "") or "").strip().lower()
    if loai_tep not in _LOAI_TEP_CHO_PHEP:
        return _fail("LOAI_TEP_KHONG_HOP_LE")

    expected_sha = (getattr(tep, "ma_bam_sha256", "") or "").strip().lower()
    if not _REGEX_SHA256_HEX.fullmatch(expected_sha):
        return _fail("SHA256_BAN_GHI_KHONG_HOP_LE")

    try:
        expected_size = int(getattr(tep, "kich_thuoc_bytes", 0) or 0)
    except (TypeError, ValueError):
        return _fail("KICH_THUOC_BAN_GHI_KHONG_HOP_LE")
    if expected_size <= 0:
        return _fail("KICH_THUOC_BAN_GHI_KHONG_HOP_LE")

    duong_dan_luu = getattr(tep, "duong_dan_luu", "") or ""
    duong_dan_thuc, ly_do_path = giai_ma_va_kiem_tra_duong_dan_tep_goc(
        duong_dan_luu, thu_muc_goc_du_lieu=thu_muc_goc_du_lieu
    )
    if duong_dan_thuc is None:
        return _fail(ly_do_path)

    try:
        stat_size = duong_dan_thuc.stat().st_size
        if stat_size != expected_size:
            return _fail("KICH_THUOC_TEP_KHONG_KHOP")
        actual_sha, actual_size = tinh_sha256_va_kich_thuoc_tep(duong_dan_thuc)
    except OSError as exc:
        logger.warning("Không đọc được tệp vật lý %s: %s", duong_dan_luu, exc)
        return _fail("LOI_DOC_TEP_VAT_LY")

    if actual_size != expected_size:
        return _fail("KICH_THUOC_TEP_KHONG_KHOP")
    if not hmac.compare_digest(actual_sha, expected_sha):
        return _fail("SHA256_TEP_KHONG_KHOP")

    return {
        "hop_le": True,
        "nguon_xac_minh": "DB_PHYSICAL",
        "ly_do": "XAC_MINH_TEP_GOC_DB_THANH_CONG",
        "phien_ban_id": pb_id_str,
        "ma_tep": str(getattr(tep, "ma_tep", "")),
        "duong_dan_luu": duong_dan_luu,
        "ma_bam_sha256": expected_sha,
        "kich_thuoc_bytes": expected_size,
        "so_hieu": so_hieu_tl,
        "che_do": mode,
    }


def _ket_qua_khong_co_ban_ghi(
    mode: str,
    phien_ban_id: Optional[str],
    so_hieu: str,
) -> Dict[str, Any]:
    """Quyết định fail-closed (DB_ONLY) hoặc fallback chuyển tiếp (CHUYEN_TIEP) khi chưa có bản ghi tep_tai_lieu."""
    so_hieu_norm = (so_hieu or "").strip()
    if mode == CHE_DO_CHUYEN_TIEP and so_hieu_norm in SO_HIEU_CO_TEP_GOC_XAC_MINH:
        return {
            "hop_le": True,
            "nguon_xac_minh": "TRANSITIONAL_WHITELIST",
            "ly_do": (
                "CHUYEN_TIEP_CHUA_CO_PHIEN_BAN_ID"
                if not phien_ban_id
                else "CHUYEN_TIEP_CHO_DANG_KY_TEP_TAI_LIEU"
            ),
            "phien_ban_id": phien_ban_id,
            "ma_tep": None,
            "duong_dan_luu": None,
            "ma_bam_sha256": None,
            "so_hieu": so_hieu_norm,
            "che_do": mode,
        }
    return {
        "hop_le": False,
        "nguon_xac_minh": "NONE",
        "ly_do": "THIEU_PHIEN_BAN_ID" if (mode == CHE_DO_DB_ONLY and not phien_ban_id) else "KHONG_CO_BAN_GHI_TEP_TAI_LIEU",
        "phien_ban_id": phien_ban_id,
        "ma_tep": None,
        "duong_dan_luu": None,
        "ma_bam_sha256": None,
        "so_hieu": so_hieu_norm,
        "che_do": mode,
    }


def xac_minh_tep_goc_theo_phien_ban(
    db: Optional[Session],
    phien_ban_id: Any,
    so_hieu: str = "",
    thu_muc_goc_du_lieu: Optional[Path] = None,
    che_do: Optional[str] = None,
) -> Dict[str, Any]:
    """Xác minh nguồn tệp gốc từ PostgreSQL (public.tep_tai_lieu) và đĩa cho một phien_ban_id."""
    mode = che_do or lay_che_do_xac_minh_tep_goc()
    if phien_ban_id is None or str(phien_ban_id).strip() == "":
        return _ket_qua_khong_co_ban_ghi(mode, None, so_hieu)

    try:
        pb_uuid = phien_ban_id if isinstance(phien_ban_id, uuid.UUID) else uuid.UUID(str(phien_ban_id))
    except (TypeError, ValueError):
        return {
            "hop_le": False,
            "nguon_xac_minh": "NONE",
            "ly_do": "PHIEN_BAN_ID_KHONG_HOP_LE",
            "phien_ban_id": str(phien_ban_id),
            "so_hieu": so_hieu,
            "che_do": mode,
        }

    if db is None:
        return {
            "hop_le": False,
            "nguon_xac_minh": "NONE",
            "ly_do": "KHONG_CO_PHIEN_CSDL",
            "phien_ban_id": str(pb_uuid),
            "so_hieu": so_hieu,
            "che_do": mode,
        }

    try:
        from ung_dung.mo_hinh.csdl import PhienBanTaiLieu, TaiLieu, TepTaiLieu

        pb = db.query(PhienBanTaiLieu).filter(PhienBanTaiLieu.ma_phien_ban == pb_uuid).first()
        if pb is None:
            return {
                "hop_le": False,
                "nguon_xac_minh": "NONE",
                "ly_do": "PHIEN_BAN_KHONG_TON_TAI",
                "phien_ban_id": str(pb_uuid),
                "so_hieu": so_hieu,
                "che_do": mode,
            }
        tl = db.query(TaiLieu).filter(TaiLieu.ma_tai_lieu == pb.tai_lieu_id).first()
        if tl is None or bool(tl.da_xoa) or pb.trang_thai_hieu_luc != "DA_XAC_MINH_HIEU_LUC":
            return {
                "hop_le": False,
                "nguon_xac_minh": "NONE",
                "ly_do": "PHIEN_BAN_KHONG_HIEU_LUC_HOAC_DA_XOA",
                "phien_ban_id": str(pb_uuid),
                "so_hieu": getattr(tl, "so_hieu", so_hieu) if tl else so_hieu,
                "che_do": mode,
            }
        tep_list = db.query(TepTaiLieu).filter(TepTaiLieu.phien_ban_id == pb_uuid).all()
    except Exception as exc:
        logger.warning("Lỗi truy vấn xác minh tệp gốc cho phien_ban_id=%s: %s", pb_uuid, exc)
        return {
            "hop_le": False,
            "nguon_xac_minh": "NONE",
            "ly_do": f"LOI_TRUY_VAN_DB:{type(exc).__name__}",
            "phien_ban_id": str(pb_uuid),
            "so_hieu": so_hieu,
            "che_do": mode,
        }

    so_hieu_tl = str(getattr(tl, "so_hieu", "") or so_hieu or "").strip()
    if not tep_list:
        return _ket_qua_khong_co_ban_ghi(mode, str(pb_uuid), so_hieu_tl)
    if len(tep_list) != 1:
        return {
            "hop_le": False,
            "nguon_xac_minh": "NONE",
            "ly_do": "SO_BAN_GHI_TEP_BAT_THUONG",
            "phien_ban_id": str(pb_uuid),
            "so_hieu": so_hieu_tl,
            "che_do": mode,
        }
    return xac_minh_ban_ghi_tep(
        tep_list[0], pb, tl, thu_muc_goc_du_lieu=thu_muc_goc_du_lieu, che_do=mode
    )


def xac_minh_nhieu_phien_ban(
    db: Optional[Session],
    phien_ban_ids: Iterable[Any],
    so_hieu_theo_pb: Optional[Dict[str, str]] = None,
    thu_muc_goc_du_lieu: Optional[Path] = None,
    che_do: Optional[str] = None,
) -> Dict[str, Dict[str, Any]]:
    """Xác minh hàng loạt tập phien_ban_id trong 1 lượt truy vấn (dùng khi đồng bộ chỉ mục / lọc ứng viên)."""
    mode = che_do or lay_che_do_xac_minh_tep_goc()
    ket_qua: Dict[str, Dict[str, Any]] = {}
    sh_map = so_hieu_theo_pb or {}

    uuid_list = []
    seen = set()
    for raw_id in phien_ban_ids:
        if raw_id is None:
            continue
        raw_str = str(raw_id).strip()
        if not raw_str or raw_str in seen:
            continue
        seen.add(raw_str)
        try:
            uuid_list.append((raw_str, raw_id if isinstance(raw_id, uuid.UUID) else uuid.UUID(raw_str)))
        except (TypeError, ValueError):
            ket_qua[raw_str] = {
                "hop_le": False,
                "nguon_xac_minh": "NONE",
                "ly_do": "PHIEN_BAN_ID_KHONG_HOP_LE",
                "phien_ban_id": raw_str,
                "so_hieu": sh_map.get(raw_str, ""),
                "che_do": mode,
            }

    if not uuid_list:
        return ket_qua

    if db is None:
        for raw_str, _ in uuid_list:
            ket_qua[raw_str] = {
                "hop_le": False,
                "nguon_xac_minh": "NONE",
                "ly_do": "KHONG_CO_PHIEN_CSDL",
                "phien_ban_id": raw_str,
                "so_hieu": sh_map.get(raw_str, ""),
                "che_do": mode,
            }
        return ket_qua

    try:
        from ung_dung.mo_hinh.csdl import PhienBanTaiLieu, TaiLieu, TepTaiLieu

        uuids = [u for _, u in uuid_list]
        pbs = {
            str(pb.ma_phien_ban): pb
            for pb in db.query(PhienBanTaiLieu).filter(PhienBanTaiLieu.ma_phien_ban.in_(uuids)).all()
        }
        tl_ids = {pb.tai_lieu_id for pb in pbs.values() if pb.tai_lieu_id is not None}
        tls = (
            {str(tl.ma_tai_lieu): tl for tl in db.query(TaiLieu).filter(TaiLieu.ma_tai_lieu.in_(list(tl_ids))).all()}
            if tl_ids
            else {}
        )
        tep_theo_pb: Dict[str, list] = {}
        for t in db.query(TepTaiLieu).filter(TepTaiLieu.phien_ban_id.in_(uuids)).all():
            tep_theo_pb.setdefault(str(t.phien_ban_id), []).append(t)
    except Exception as exc:
        logger.warning("Lỗi truy vấn hàng loạt xác minh tệp gốc: %s", exc)
        for raw_str, _ in uuid_list:
            ket_qua[raw_str] = {
                "hop_le": False,
                "nguon_xac_minh": "NONE",
                "ly_do": f"LOI_TRUY_VAN_DB:{type(exc).__name__}",
                "phien_ban_id": raw_str,
                "so_hieu": sh_map.get(raw_str, ""),
                "che_do": mode,
            }
        return ket_qua

    for raw_str, _ in uuid_list:
        pb = pbs.get(raw_str)
        if pb is None:
            ket_qua[raw_str] = {
                "hop_le": False,
                "nguon_xac_minh": "NONE",
                "ly_do": "PHIEN_BAN_KHONG_TON_TAI",
                "phien_ban_id": raw_str,
                "so_hieu": sh_map.get(raw_str, ""),
                "che_do": mode,
            }
            continue
        tl = tls.get(str(pb.tai_lieu_id))
        if tl is None or bool(tl.da_xoa) or pb.trang_thai_hieu_luc != "DA_XAC_MINH_HIEU_LUC":
            ket_qua[raw_str] = {
                "hop_le": False,
                "nguon_xac_minh": "NONE",
                "ly_do": "PHIEN_BAN_KHONG_HIEU_LUC_HOAC_DA_XOA",
                "phien_ban_id": raw_str,
                "so_hieu": getattr(tl, "so_hieu", sh_map.get(raw_str, "")) if tl else sh_map.get(raw_str, ""),
                "che_do": mode,
            }
            continue
        so_hieu_tl = str(getattr(tl, "so_hieu", "") or sh_map.get(raw_str, "") or "").strip()
        teps = tep_theo_pb.get(raw_str, [])
        if not teps:
            ket_qua[raw_str] = _ket_qua_khong_co_ban_ghi(mode, raw_str, so_hieu_tl)
        elif len(teps) != 1:
            ket_qua[raw_str] = {
                "hop_le": False,
                "nguon_xac_minh": "NONE",
                "ly_do": "SO_BAN_GHI_TEP_BAT_THUONG",
                "phien_ban_id": raw_str,
                "so_hieu": so_hieu_tl,
                "che_do": mode,
            }
        else:
            ket_qua[raw_str] = xac_minh_ban_ghi_tep(
                teps[0], pb, tl, thu_muc_goc_du_lieu=thu_muc_goc_du_lieu, che_do=mode
            )
    return ket_qua


def da_co_tep_goc_xac_minh(ung_vien: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Đánh giá ứng viên RAG/Q&A có nguồn tệp gốc hợp lệ hay không.
    - Nếu ứng viên đã được gắn cờ co_tep_goc_xac_minh từ DB+ổ đĩa -> dùng đúng kết quả đó (không fallback).
    - Nếu thiếu cờ (từ điển tổng hợp): trong DB_ONLY -> FAIL CLOSED (False);
      trong CHUYEN_TIEP -> fallback SO_HIEU_CO_TEP_GOC_XAC_MINH.
    """
    mode = lay_che_do_xac_minh_tep_goc()
    if "co_tep_goc_xac_minh" in ung_vien and ung_vien.get("co_tep_goc_xac_minh") is not None:
        hop_le = bool(ung_vien.get("co_tep_goc_xac_minh"))
        ly_do = str(
            ung_vien.get("ly_do_xac_minh_tep_goc")
            or ("XAC_MINH_TEP_GOC_DB_THANH_CONG" if hop_le else "KHONG_XAC_MINH_TEP_GOC")
        )
        return hop_le, ly_do

    if mode == CHE_DO_DB_ONLY:
        return False, "DB_ONLY_THIEU_XAC_MINH_TEP_GOC_DB"

    so_hieu = (ung_vien.get("so_hieu") or "").strip()
    if so_hieu in SO_HIEU_CO_TEP_GOC_XAC_MINH:
        return True, "TRANSITIONAL_WHITELIST"
    return False, "CHUA_DANG_KY_TEP_GOC_XAC_MINH"


def la_loi_toan_ven_tep_hoac_db(ly_do: str) -> bool:
    """Trả về True nếu lý do phản ánh lỗi toàn vẹn dữ liệu/tệp/DB (luôn phải chặn dù ở chế độ CHUYEN_TIEP)."""
    return bool(ly_do) and ly_do not in _LY_DO_CHUA_DANG_KY_CHO_PHEP_CHUYEN_TIEP and ly_do != "XAC_MINH_TEP_GOC_DB_THANH_CONG"
