"""
Trusted Runner D5d-3 (DRAFT): Ký offline (RSA-2048 encrypted PEM trong bộ nhớ) và xác minh/thực thi
công cụ triển khai 2754/QĐ-ĐHCNGTVT & 238/2025/NĐ-CP cho PHA 2C-D5d-3 (0 TOCTOU single-read stdin to psql).
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import hmac
import json
import os
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

import psycopg
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

_BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

from cong_cu.chay_artifact_sql_da_ky import (  # noqa: E402
    MANIFEST_SCHEMA_VERSION,
    chuan_hoa_manifest_bytes,
    tao_sql_dang_ky_approved_release,
    tim_duong_dan_psql,
    tinh_pubkey_sha256_tu_pem,
)
from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import (  # noqa: E402
    giai_ma_va_kiem_tra_duong_dan_tep_goc,
    tinh_sha256_va_kich_thuoc_tep,
)

PINNED_STAGING_SYSID = 7714358299993459420

PINNED_TAI_LIEU_2754_UUID = "1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9"
PINNED_PHIEN_BAN_2754_UUID = "8702788c-42cb-59d4-a4d0-6a01d68608cc"
PINNED_TEP_2754_UUID = "1fe3131b-8387-59db-9dc4-53bb217e801f"
PINNED_PDF_2754_SHA256 = "52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de"
PINNED_PDF_2754_BYTES = 1788500
PINNED_PDF_2754_REL_PATH = "du_lieu/QUYET_DINH_2754_QD_DHCNGTVT.pdf"

PINNED_TAI_LIEU_238_UUID = "9ef286c1-0636-51e6-8ca3-f5ff11c9be2e"
PINNED_PHIEN_BAN_238_UUID = "79113b3f-0193-5680-998f-343ae8af22c3"
PINNED_TEP_238_UUID = "5bbcfbba-1ee4-5d08-8445-742110e28ed4"
PINNED_PDF_238_SHA256 = "b9bb871fa524482a1f61d48ba953c0ae5f776326df34292298cf7ce0d2bf5c46"
PINNED_PDF_238_BYTES = 1625263
PINNED_PDF_238_REL_PATH = "du_lieu/NGHI_DINH_238_2025_ND_CP.pdf"

PINNED_QA4_SCOPE_SHA256 = "fa346b7168311c1df10cec841b8e12ed56073cc29b50a8778782a7fa06652778"
PINNED_PAIRS32_SHA256 = "e7fd6c36b64954b74f1cf4286afa09908428a922a03c84d282efdb11751cc82b"
PINNED_DEL_LINKS32_SHA256 = "c0dc8cdb8da71ca04cdfdaa796075ddeb77ef0084eadc0682861bc00899bce6d"
PINNED_OLD_512_LINKS4_SHA256 = "fc9ed9831095806660999059cf28065632ec33d1f71d3fb7cf063c477e8ba0a4"

PINNED_TARGET_4QA = (
    "0075b5f1-8805-4135-bf91-a815185d060f", "1d0f9096-5811-4cf0-8512-84677b17b405", "3a260751-0691-4ad7-ac56-071326596a3c", "cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a",
)
PINNED_OLD_512_LINKS = (
    "47a7270d-7fa3-4d3b-ad29-c40dda5d544f", "4abfe8af-04c1-4264-a35e-b9aadaf9de7d", "6d524316-d3c2-4154-a2d5-ff0bba304329", "89370055-1a3a-4537-90d5-71cf5284bad7",
)

ALLOWED_OPS_D5D3 = ("PHASE2C_D5D3_2754_238_APPLY", "PHASE2C_D5D3_2754_238_UNDO")


def _doc_passphrase_tu_terminal() -> bytes:
    if not sys.stdin.isatty():
        raise PermissionError("ABORT_INTERACTIVE_REQUIRED: Yêu cầu terminal tương tác để nhập passphrase!")
    if os.name == "nt":
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-10)
        mode = ctypes.c_uint32()
        if handle in (0, -1) or kernel32.GetConsoleMode(handle, ctypes.byref(mode)) == 0:
            raise PermissionError("ABORT_INTERACTIVE_REQUIRED: Yêu cầu Windows Console tương tác!")
    secret = getpass.getpass("Nhap passphrase khoa rieng RSA-2048 (an ky tu): ")
    if not secret:
        raise ValueError("ABORT_EMPTY_PASSPHRASE: Khong chap nhan passphrase rong.")
    return secret.encode("utf-8")


def _kiem_tra_tinh_sql_d5d3(sql_bytes: bytes, operation_code: str) -> None:
    if not sql_bytes:
        raise PermissionError("ABORT_D5D3_EMPTY_SQL")
    txt = sql_bytes.decode("utf-8")
    for forbidden_pat in (
        r"\bDROP\s+(?:TABLE|SCHEMA|FUNCTION|TRIGGER)\b",
        r"\bTRUNCATE\b",
        r"\b(?:ALTER|CREATE|DROP)\s+ROLE\b",
        r"\bCOPY\s+",
        r"\\!",
        r"\b(?:INSERT\s+INTO|DELETE\s+FROM)\s+(?:public\.)?kho_hoi_dap\b",
        r"\bUPDATE\s+(?:public\.)?hoi_dap_nguon\b",
        r"\bUPDATE\s+(?:public\.)?tep_tai_lieu\b",
    ):
        if re.search(forbidden_pat, txt, flags=re.IGNORECASE):
            raise PermissionError(f"ABORT_D5D3_FORBIDDEN_SQL_PATTERN: {forbidden_pat}")

    if operation_code == "PHASE2C_D5D3_2754_238_APPLY":
        for req in [
            PINNED_TAI_LIEU_2754_UUID, PINNED_PHIEN_BAN_2754_UUID, PINNED_TEP_2754_UUID,
            PINNED_PDF_2754_SHA256, str(PINNED_PDF_2754_BYTES), PINNED_PDF_2754_REL_PATH,
            PINNED_TAI_LIEU_238_UUID, PINNED_PHIEN_BAN_238_UUID, PINNED_TEP_238_UUID,
            PINNED_PDF_238_SHA256, str(PINNED_PDF_238_BYTES), PINNED_PDF_238_REL_PATH,
            "INSERT INTO public.tai_lieu", "INSERT INTO public.tep_tai_lieu",
            "INSERT INTO audit_ops.audit_before_image_qa_v2",
            "INSERT INTO audit_ops.audit_before_image_links",
            "INSERT INTO audit_ops.audit_created_links",
            "INSERT INTO audit_ops.audit_created_files",
            "INSERT INTO audit_ops.audit_d5_created_doc_objects",
            *PINNED_TARGET_4QA, *PINNED_OLD_512_LINKS,
        ]:
            if req not in txt:
                raise PermissionError(f"ABORT_D5D3_APPLY_SQL_MISSING: {req}")
    elif operation_code == "PHASE2C_D5D3_2754_238_UNDO":
        for req in (
            "DELETE FROM public.hoi_dap_nguon", "INSERT INTO public.hoi_dap_nguon",
            "UPDATE public.kho_hoi_dap", "DELETE FROM public.tep_tai_lieu",
            "DELETE FROM public.tai_lieu", "audit_ops.audit_created_links",
            "audit_ops.audit_before_image_links", "audit_ops.audit_before_image_qa_v2",
            "audit_ops.audit_created_files", "audit_ops.audit_d5_created_doc_objects",
        ):
            if req not in txt:
                raise PermissionError(f"ABORT_D5D3_UNDO_SQL_MISSING: {req}")
        if re.search(r"\bINSERT\s+INTO\s+(?:public\.)?(?:tai_lieu|tep_tai_lieu|doan_tai_lieu)\b", txt, flags=re.IGNORECASE):
            raise PermissionError("ABORT_D5D3_UNDO_FORBIDDEN_INSERT")
    else:
        raise PermissionError(f"ABORT_D5D3_UNKNOWN_OP: {operation_code}")


def _kiem_tra_tep_vat_ly_d5d3(thu_muc_du_lieu: Optional[Path] = None) -> None:
    for rel, exp_bytes, exp_sha, label in (
        (PINNED_PDF_2754_REL_PATH, PINNED_PDF_2754_BYTES, PINNED_PDF_2754_SHA256, "2754"),
        (PINNED_PDF_238_REL_PATH, PINNED_PDF_238_BYTES, PINNED_PDF_238_SHA256, "238"),
    ):
        path_thuc, ly_do = giai_ma_va_kiem_tra_duong_dan_tep_goc(rel, thu_muc_goc_du_lieu=thu_muc_du_lieu)
        if path_thuc is None:
            raise PermissionError(f"ABORT_D5D3_PDF_{label}_PATH_INVALID: {ly_do}")
        actual_sha, actual_size = tinh_sha256_va_kich_thuoc_tep(path_thuc)
        if actual_size != exp_bytes or not hmac.compare_digest(actual_sha, exp_sha):
            raise PermissionError(f"ABORT_D5D3_PDF_{label}_INTEGRITY_MISMATCH: size={actual_size} vs {exp_bytes}, sha={actual_sha}")


def ky_artifact_sql_p2c_d5d3(
    *,
    sql_path: Path,
    private_key_pem_path: Path,
    manifest_out_path: Path,
    sig_out_path: Path,
    key_id: str,
    operation_code: str,
    plan_code: str,
    target_db: str,
    target_sysid: int,
    target_port: int,
    script_version: str,
    scope_sha256: str = PINNED_QA4_SCOPE_SHA256,
    pairs32_sha256: str = PINNED_PAIRS32_SHA256,
    del_links_sha256: Optional[str] = None,
    target_run_id: Optional[str] = None,
    del_count: Optional[int] = None,
    approval_id: Optional[str] = None,
    iat_epoch: Optional[int] = None,
    ttl_seconds: int = 1800,
    dba_sql_out_path: Optional[Path] = None,
    passphrase_bytes: Optional[bytes] = None,
    overwrite: bool = False,
) -> Dict[str, Any]:
    if operation_code not in ALLOWED_OPS_D5D3:
        raise ValueError(f"Operation không hợp lệ cho Runner D5d-3: {operation_code}")
    if scope_sha256.lower() != PINNED_QA4_SCOPE_SHA256:
        raise ValueError("scope_sha256 không khớp hồ sơ 4 Q&A Nhóm A!")
    if operation_code == "PHASE2C_D5D3_2754_238_APPLY":
        if target_run_id is not None or del_count is not None or del_links_sha256 is not None:
            raise ValueError("APPLY không nhận target_run_id/del_count/del_links_sha256.")
        if pairs32_sha256.lower() != PINNED_PAIRS32_SHA256:
            raise ValueError("pairs32_sha256 không khớp 32 cặp liên kết 2754/238 đã chốt!")
    else:
        if not target_run_id or del_count != 32 or not del_links_sha256:
            raise ValueError("UNDO bắt buộc target_run_id, del_count=32 và del_links_sha256.")
        if del_links_sha256.lower() != PINNED_DEL_LINKS32_SHA256:
            raise ValueError("del_links_sha256 không khớp 32 UUID liên kết đã chốt!")

    for out_p in [manifest_out_path, sig_out_path] + ([dba_sql_out_path] if dba_sql_out_path else []):
        if not overwrite and out_p.exists():
            raise FileExistsError(f"ABORT_NO_OVERWRITE: Tệp đầu ra đã tồn tại ({out_p})!")

    sql_bytes = sql_path.read_bytes()
    _kiem_tra_tinh_sql_d5d3(sql_bytes, operation_code)

    pw = passphrase_bytes if passphrase_bytes is not None else _doc_passphrase_tu_terminal()
    try:
        priv_key = serialization.load_pem_private_key(private_key_pem_path.read_bytes(), password=pw)
    except TypeError as exc:
        raise PermissionError("ABORT_UNENCRYPTED_OR_BAD_KEY_MODE: Khóa riêng phải được mã hóa!") from exc
    except ValueError as exc:
        raise PermissionError("ABORT_INVALID_PASSPHRASE: Sai passphrase hoặc tệp khóa hỏng!") from exc

    if not isinstance(priv_key, rsa.RSAPrivateKey) or priv_key.key_size < 2048:
        raise ValueError("Khóa RSA bắt buộc >= 2048 bit.")

    pub_pem = priv_key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    _, pubkey_sha256, _ = tinh_pubkey_sha256_tu_pem(pub_pem)

    now_ep = int(time.time()) if iat_epoch is None else int(iat_epoch)
    manifest_dict: Dict[str, Any] = {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "approval_id": str(uuid.UUID(approval_id)) if approval_id else str(uuid.uuid4()),
        "key_id": key_id,
        "approver_pubkey_sha256": pubkey_sha256,
        "operation_code": operation_code,
        "plan_code": plan_code,
        "target_db": target_db,
        "target_sysid": int(target_sysid),
        "target_port": int(target_port),
        "script_version": script_version,
        "sql_file_name": sql_path.name,
        "sql_file_size_bytes": len(sql_bytes),
        "sql_file_sha256": hashlib.sha256(sql_bytes).hexdigest(),
        "qa8_sha256": scope_sha256.lower(),
        "pairs21_sha256": pairs32_sha256.lower() if operation_code == "PHASE2C_D5D3_2754_238_APPLY" else None,
        "target_run_id": str(uuid.UUID(target_run_id)) if target_run_id else None,
        "del_count": int(del_count) if del_count is not None else None,
        "del_links_sha256": del_links_sha256.lower() if del_links_sha256 else None,
        "issued_at_epoch": now_ep,
        "expires_at_epoch": now_ep + int(ttl_seconds),
    }

    manifest_bytes = chuan_hoa_manifest_bytes(manifest_dict)
    signature_bytes = priv_key.sign(manifest_bytes, padding.PKCS1v15(), hashes.SHA256())
    manifest_out_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_out_path.write_bytes(manifest_bytes)
    sig_out_path.write_bytes(signature_bytes)

    manifest_sha256 = hashlib.sha256(manifest_bytes).hexdigest()
    signature_sha256 = hashlib.sha256(signature_bytes).hexdigest()
    dba_sql = tao_sql_dang_ky_approved_release(manifest_dict, manifest_sha256, signature_sha256)
    if dba_sql_out_path:
        dba_sql_out_path.write_text(dba_sql, encoding="utf-8")

    return {"manifest": manifest_dict, "manifest_sha256": manifest_sha256, "signature_sha256": signature_sha256, "dba_registration_sql": dba_sql}


def _preflight_db_check_d5d3(*, db_host: str, db_port: int, db_name: str, db_user: str, db_password: Optional[str], manifest: Dict[str, Any], manifest_sha256: str, signature_sha256: str) -> None:
    dsn = f"host={db_host} port={db_port} dbname={db_name} user={db_user}"
    if db_password is not None:
        dsn += f" password={db_password}"
    approval_id = str(uuid.UUID(str(manifest["approval_id"])))
    op_code = str(manifest["operation_code"])

    with psycopg.connect(dsn, options="-c default_transaction_read_only=on") as conn:
        env_row = conn.execute("SELECT current_database(), system_identifier::bigint, inet_server_port(), session_user FROM pg_control_system()").fetchone()
        if not env_row:
            raise RuntimeError("ABORT_D5D3_PREFLIGHT_NO_ENV")
        cur_db, cur_sysid, cur_port, cur_user = env_row
        if cur_db != manifest["target_db"] or int(cur_sysid) != int(manifest["target_sysid"]) or int(cur_port) != int(manifest["target_port"]):
            raise PermissionError("ABORT_D5D3_PREFLIGHT_TARGET_MISMATCH")
        if cur_user != "utt_migrator":
            raise PermissionError(f"ABORT_D5D3_PREFLIGHT_ROLE_MISMATCH: {cur_user}")

        rel = conn.execute(
            "SELECT r.key_id, r.operation_code, r.plan_code, r.expected_script_sha256, r.sql_file_size_bytes, "
            "r.qa8_sha256, r.manifest_sha256, r.signature_sha256, k.pubkey_sha256, k.enabled "
            "FROM audit_ops.approved_releases r JOIN audit_ops.approval_public_keys k ON k.key_id = r.key_id "
            "WHERE r.approval_id = %s::uuid",
            (approval_id,),
        ).fetchone()
        if not rel or not rel[9]:
            raise PermissionError(f"ABORT_D5D3_PREFLIGHT_UNREGISTERED_OR_DISABLED: {approval_id}")
        if (
            rel[0] != manifest["key_id"] or rel[1] != op_code or rel[2] != manifest["plan_code"]
            or str(rel[3]).strip().lower() != str(manifest["sql_file_sha256"]).lower()
            or int(rel[4]) != int(manifest["sql_file_size_bytes"])
            or str(rel[5]).strip().lower() != str(manifest["qa8_sha256"]).lower()
            or str(rel[6]).strip().lower() != manifest_sha256.lower()
            or str(rel[7]).strip().lower() != signature_sha256.lower()
            or str(rel[8]).strip().lower() != str(manifest["approver_pubkey_sha256"]).lower()
        ):
            raise PermissionError("ABORT_D5D3_PREFLIGHT_RELEASE_MISMATCH")

        if conn.execute("SELECT 1 FROM audit_ops.consumed_approvals WHERE approval_id = %s::uuid", (approval_id,)).fetchone():
            raise PermissionError(f"ABORT_D5D3_PREFLIGHT_ALREADY_CONSUMED: {approval_id}")

        counts = conn.execute(
            "SELECT COUNT(*), COUNT(*) FILTER (WHERE trang_thai_hieu_luc='CON_HIEU_LUC'), "
            "COUNT(*) FILTER (WHERE trang_thai_hieu_luc='CHO_RA_SOAT'), "
            "(SELECT COUNT(*) FROM public.hoi_dap_nguon), "
            "(SELECT COUNT(*) FROM public.tep_tai_lieu), "
            "(SELECT COUNT(*) FROM public.tai_lieu) FROM public.kho_hoi_dap"
        ).fetchone()
        if counts[:3] != (150, 125, 25):
            raise PermissionError(f"ABORT_D5D3_PREFLIGHT_QA_DRIFT: {counts[:3]}")
        if op_code == "PHASE2C_D5D3_2754_238_APPLY" and counts[3:] != (180, 2, 30):
            raise PermissionError(f"ABORT_D5D3_PREFLIGHT_APPLY_COUNTS: {counts[3:]}")
        if op_code == "PHASE2C_D5D3_2754_238_UNDO" and counts[3:] != (208, 4, 32):
            raise PermissionError(f"ABORT_D5D3_PREFLIGHT_UNDO_COUNTS: {counts[3:]}")


def xac_minh_va_chay_artifact_sql_p2c_d5d3(
    *,
    sql_path: Path,
    manifest_path: Path,
    sig_path: Path,
    public_key_pem_path: Path,
    expected_pubkey_sha256: Optional[str] = None,
    expected_sysid: Optional[int] = PINNED_STAGING_SYSID,
    execution_target: str = "STAGING_5435_D5D3_2754_238",
    run_id: Optional[str] = None,
    db_host: str = "127.0.0.1",
    db_port: Optional[int] = None,
    db_name: Optional[str] = None,
    db_user: str = "utt_migrator",
    db_password: Optional[str] = None,
    psql_bin: Optional[str] = None,
    dry_verify_only: bool = False,
    now_epoch_override: Optional[int] = None,
    thu_muc_du_lieu: Optional[Path] = None,
) -> Dict[str, Any]:
    sql_bytes = sql_path.read_bytes()
    actual_sql_sha256 = hashlib.sha256(sql_bytes).hexdigest()
    actual_sql_size = len(sql_bytes)

    manifest_bytes = manifest_path.read_bytes()
    sig_bytes = sig_path.read_bytes()
    pub_key, pubkey_sha256, _ = tinh_pubkey_sha256_tu_pem(public_key_pem_path.read_bytes())

    if expected_pubkey_sha256 and not hmac.compare_digest(pubkey_sha256, expected_pubkey_sha256.lower()):
        raise PermissionError("ABORT_RUNNER_PUBKEY_PIN_MISMATCH")
    try:
        pub_key.verify(sig_bytes, manifest_bytes, padding.PKCS1v15(), hashes.SHA256())
    except InvalidSignature as exc:
        raise PermissionError("ABORT_RUNNER_INVALID_SIGNATURE") from exc

    manifest = json.loads(manifest_bytes.decode("utf-8"))
    if manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION:
        raise PermissionError("ABORT_RUNNER_MANIFEST_SCHEMA")
    op_code = str(manifest.get("operation_code", ""))
    if op_code not in ALLOWED_OPS_D5D3:
        raise PermissionError(f"ABORT_D5D3_RUNNER_OP: {op_code}")
    if not hmac.compare_digest(pubkey_sha256, str(manifest.get("approver_pubkey_sha256", "")).lower()):
        raise PermissionError("ABORT_RUNNER_MANIFEST_KEY_MISMATCH")
    if not hmac.compare_digest(actual_sql_sha256, str(manifest.get("sql_file_sha256", "")).lower()) or actual_sql_size != int(manifest.get("sql_file_size_bytes", -1)):
        raise PermissionError("ABORT_RUNNER_SQL_TAMPER_DETECTED")
    if str(manifest.get("qa8_sha256", "")).lower() != PINNED_QA4_SCOPE_SHA256:
        raise PermissionError("ABORT_D5D3_MANIFEST_SCOPE_MISMATCH")
    if op_code == "PHASE2C_D5D3_2754_238_APPLY" and str(manifest.get("pairs21_sha256", "")).lower() != PINNED_PAIRS32_SHA256:
        raise PermissionError("ABORT_D5D3_MANIFEST_PAIRS32_MISMATCH")
    if op_code == "PHASE2C_D5D3_2754_238_UNDO" and str(manifest.get("del_links_sha256", "")).lower() != PINNED_DEL_LINKS32_SHA256:
        raise PermissionError("ABORT_D5D3_MANIFEST_DEL32_MISMATCH")

    _kiem_tra_tinh_sql_d5d3(sql_bytes, op_code)
    if op_code == "PHASE2C_D5D3_2754_238_APPLY":
        _kiem_tra_tep_vat_ly_d5d3(thu_muc_du_lieu=thu_muc_du_lieu)

    now_ep = int(time.time()) if now_epoch_override is None else int(now_epoch_override)
    iat_ep, exp_ep = int(manifest["issued_at_epoch"]), int(manifest["expires_at_epoch"])
    if exp_ep <= iat_ep or now_ep > exp_ep or iat_ep > (now_ep + 300):
        raise PermissionError("ABORT_RUNNER_EXPIRED_MANIFEST")

    target_port = int(db_port if db_port is not None else manifest["target_port"])
    target_db = str(db_name if db_name is not None else manifest["target_db"])
    if target_port != int(manifest["target_port"]) or target_db != str(manifest["target_db"]):
        raise PermissionError("ABORT_RUNNER_TARGET_MISMATCH")
    if expected_sysid is not None and int(manifest["target_sysid"]) != int(expected_sysid):
        raise PermissionError("ABORT_RUNNER_SYSID_PIN_MISMATCH")

    approval_id = str(uuid.UUID(str(manifest["approval_id"])))
    if dry_verify_only:
        return {"verified": True, "executed": False, "approval_id": approval_id, "operation_code": op_code, "sql_file_sha256": actual_sql_sha256, "sql_file_size_bytes": actual_sql_size}

    pw = db_password if db_password is not None else os.environ.get("PGPASSWORD")
    _preflight_db_check_d5d3(
        db_host=db_host, db_port=target_port, db_name=target_db, db_user=db_user, db_password=pw,
        manifest=manifest, manifest_sha256=hashlib.sha256(manifest_bytes).hexdigest(), signature_sha256=hashlib.sha256(sig_bytes).hexdigest(),
    )

    psql_exe = tim_duong_dan_psql(psql_bin)
    pg_opts = [f"-c utt.execution_target={execution_target}", f"-c utt.approval_id={approval_id}", f"-c utt.runner_verified_script_sha256={actual_sql_sha256}"]
    if op_code == "PHASE2C_D5D3_2754_238_UNDO":
        pg_opts.append(f"-c utt.undo_run_id={uuid.UUID(str(run_id or manifest['target_run_id']))}")
    elif run_id:
        pg_opts.append(f"-c utt.run_id={uuid.UUID(str(run_id))}")

    env = os.environ.copy()
    env["PGOPTIONS"] = (env.get("PGOPTIONS", "").strip() + " " + " ".join(pg_opts)).strip()
    if pw is not None:
        env["PGPASSWORD"] = pw

    proc = subprocess.run(
        [psql_exe, "-X", "-v", "ON_ERROR_STOP=1", "-h", db_host, "-p", str(target_port), "-U", db_user, "-d", target_db],
        input=sql_bytes, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, check=False,
    )
    stdout_txt = proc.stdout.decode("utf-8", errors="replace")
    stderr_txt = proc.stderr.decode("utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"PSQL_EXECUTION_ABORTED (exit={proc.returncode})\n{stdout_txt}\n{stderr_txt}")

    return {"verified": True, "executed": True, "returncode": proc.returncode, "approval_id": approval_id, "operation_code": op_code, "sql_file_sha256": actual_sql_sha256, "sql_file_size_bytes": actual_sql_size, "stdout": stdout_txt, "stderr": stderr_txt}


def _build_cli() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Trình ký và chạy Artifact SQL Pha 2C-D5d-3 (2754 & 238/2025).")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("sign")
    s.add_argument("--sql", required=True, type=Path)
    s.add_argument("--private-key", required=True, type=Path)
    s.add_argument("--manifest-out", required=True, type=Path)
    s.add_argument("--sig-out", required=True, type=Path)
    s.add_argument("--dba-sql-out", type=Path)
    s.add_argument("--key-id", required=True)
    s.add_argument("--op", required=True, choices=list(ALLOWED_OPS_D5D3))
    s.add_argument("--plan-code", required=True)
    s.add_argument("--target-db", required=True)
    s.add_argument("--target-sysid", required=True, type=int)
    s.add_argument("--target-port", required=True, type=int)
    s.add_argument("--script-version", required=True)
    s.add_argument("--scope-sha256", default=PINNED_QA4_SCOPE_SHA256)
    s.add_argument("--pairs32-sha256", default=PINNED_PAIRS32_SHA256)
    s.add_argument("--del-links-sha256")
    s.add_argument("--target-run-id")
    s.add_argument("--del-count", type=int)
    s.add_argument("--approval-id")
    s.add_argument("--ttl-seconds", type=int, default=1800)

    v = sub.add_parser("verify-and-exec")
    v.add_argument("--sql", required=True, type=Path)
    v.add_argument("--manifest", required=True, type=Path)
    v.add_argument("--sig", required=True, type=Path)
    v.add_argument("--public-key", required=True, type=Path)
    v.add_argument("--expected-pubkey-sha256")
    v.add_argument("--expected-sysid", type=int, default=PINNED_STAGING_SYSID)
    v.add_argument("--execution-target", default="STAGING_5435_D5D3_2754_238")
    v.add_argument("--run-id")
    v.add_argument("--db-host", default="127.0.0.1")
    v.add_argument("--db-port", type=int)
    v.add_argument("--db-name")
    v.add_argument("--db-user", default="utt_migrator")
    v.add_argument("--psql-bin")
    v.add_argument("--data-dir", type=Path)
    v.add_argument("--dry-verify-only", action="store_true")
    return p


def main(argv: Optional[list[str]] = None) -> int:
    try:
        args = _build_cli().parse_args(argv)
        if args.command == "sign":
            out = ky_artifact_sql_p2c_d5d3(
                sql_path=args.sql, private_key_pem_path=args.private_key, manifest_out_path=args.manifest_out,
                sig_out_path=args.sig_out, dba_sql_out_path=args.dba_sql_out, key_id=args.key_id,
                operation_code=args.op, plan_code=args.plan_code, target_db=args.target_db,
                target_sysid=args.target_sysid, target_port=args.target_port, script_version=args.script_version,
                scope_sha256=args.scope_sha256, pairs32_sha256=args.pairs32_sha256,
                del_links_sha256=args.del_links_sha256, target_run_id=args.target_run_id,
                del_count=args.del_count, approval_id=args.approval_id, ttl_seconds=args.ttl_seconds,
            )
            print(json.dumps({"signed": True, "approval_id": out["manifest"]["approval_id"], "manifest_sha256": out["manifest_sha256"], "signature_sha256": out["signature_sha256"]}, ensure_ascii=False))
            return 0
        out = xac_minh_va_chay_artifact_sql_p2c_d5d3(
            sql_path=args.sql, manifest_path=args.manifest, sig_path=args.sig,
            public_key_pem_path=args.public_key, expected_pubkey_sha256=args.expected_pubkey_sha256,
            expected_sysid=args.expected_sysid, execution_target=args.execution_target, run_id=args.run_id,
            db_host=args.db_host, db_port=args.db_port, db_name=args.db_name, db_user=args.db_user,
            psql_bin=args.psql_bin, dry_verify_only=args.dry_verify_only, thu_muc_du_lieu=args.data_dir,
        )
        print(json.dumps(out, ensure_ascii=False))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
