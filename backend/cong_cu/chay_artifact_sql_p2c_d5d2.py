"""
Trusted Runner D5d-2: Ký offline (RSA-2048 encrypted PEM trong bộ nhớ) và xác minh/thực thi
Gói PHA 2C-D5d-2 (chuyển 3 Q&A Nhóm B2 nguồn 512 sang CHO_RA_SOAT & gỡ 3 liên kết sai lệch,
0 TOCTOU single-read stdin to psql).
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

PINNED_STAGING_SYSID = 7714358299993459420
PINNED_QA3_SCOPE_SHA256 = "2b50242245fbf370de3bbf4379a421e61363fa82fa398f4d2472dc26ef337944"
PINNED_DEL_LINKS3_SHA256 = "ff9c39313d5536e1865efcf6523a52c46d101feffcd136f327756cc5ff244201"
PINNED_TARGET_3QA = (
    "6e15d902-a949-4541-bfd8-6ed22c1e522d",
    "7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0",
    "a4b694c8-56a9-40b8-a026-7187eaa4d08f",
)
PINNED_OLD_3LINKS = (
    "02834934-d0ca-4599-8c9a-73c48ec6df7a",
    "7dd3c2cc-166e-44c9-89ad-960ab020db59",
    "c0f535b2-7df7-4ad6-8699-715d5884be98",
)
ALLOWED_OPS_D5D2 = ("PHASE2C_D5D2_B2_APPLY", "PHASE2C_D5D2_B2_UNDO")


def _doc_passphrase_tu_terminal() -> bytes:
    """Đọc passphrase từ console tương tác thực sự; từ chối pipe/NUL."""
    if not sys.stdin.isatty():
        raise PermissionError("ABORT_INTERACTIVE_REQUIRED: Yêu cầu terminal tương tác để nhập passphrase!")
    if os.name == "nt":
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-10)
        mode = ctypes.c_uint32()
        if handle in (0, -1) or kernel32.GetConsoleMode(handle, ctypes.byref(mode)) == 0:
            raise PermissionError("ABORT_INTERACTIVE_REQUIRED: Yêu cầu Windows Console tương tác (từ chối NUL/pipe)!")
    secret = getpass.getpass("Nhap passphrase khoa rieng RSA-2048 (an ky tu): ")
    if not secret:
        raise ValueError("ABORT_EMPTY_PASSPHRASE: Khong chap nhan passphrase rong.")
    return secret.encode("utf-8")


def _kiem_tra_tinh_sql_d5d2(sql_bytes: bytes, operation_code: str) -> None:
    """Kiểm tra ranh giới SQL tĩnh trước khi ký hoặc gửi tới psql."""
    if not sql_bytes:
        raise PermissionError("ABORT_D5D2_EMPTY_SQL")
    txt = sql_bytes.decode("utf-8")

    for forbidden_pat in (
        r"\bDROP\s+(?:TABLE|SCHEMA|FUNCTION|TRIGGER)\b",
        r"\bTRUNCATE\b",
        r"\b(?:ALTER|CREATE|DROP)\s+ROLE\b",
        r"\bCOPY\s+",
        r"\\!",
        r"\b(?:INSERT\s+INTO|DELETE\s+FROM)\s+(?:public\.)?kho_hoi_dap\b",
        r"\bUPDATE\s+(?:public\.)?hoi_dap_nguon\b",
        r"\b(?:INSERT|UPDATE|DELETE)\s+(?:INTO|FROM)?\s*(?:public\.)?(?:tep_tai_lieu|tai_lieu|phien_ban_tai_lieu|doan_tai_lieu|trang_tai_lieu)\b",
    ):
        if re.search(forbidden_pat, txt, flags=re.IGNORECASE):
            raise PermissionError(f"ABORT_D5D2_FORBIDDEN_SQL_PATTERN: {forbidden_pat}")

    if operation_code == "PHASE2C_D5D2_B2_APPLY":
        required_literals = [
            "DELETE FROM public.hoi_dap_nguon",
            "UPDATE public.kho_hoi_dap",
            "INSERT INTO audit_ops.audit_before_image_qa_v2",
            "INSERT INTO audit_ops.audit_before_image_links",
            *PINNED_TARGET_3QA,
            *PINNED_OLD_3LINKS,
        ]
        for req in required_literals:
            if req not in txt:
                raise PermissionError(f"ABORT_D5D2_APPLY_SQL_MISSING: {req}")
    elif operation_code == "PHASE2C_D5D2_B2_UNDO":
        for req in (
            "INSERT INTO public.hoi_dap_nguon",
            "UPDATE public.kho_hoi_dap",
            "audit_ops.audit_before_image_links",
            "audit_ops.audit_before_image_qa_v2",
        ):
            if req not in txt:
                raise PermissionError(f"ABORT_D5D2_UNDO_SQL_MISSING: {req}")
        if re.search(r"\bDELETE\s+FROM\s+(?:public\.)?hoi_dap_nguon\b", txt, flags=re.IGNORECASE):
            raise PermissionError("ABORT_D5D2_UNDO_FORBIDDEN_DELETE")
    else:
        raise PermissionError(f"ABORT_D5D2_UNKNOWN_OP: {operation_code}")


def ky_artifact_sql_p2c_d5d2(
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
    scope_sha256: str = PINNED_QA3_SCOPE_SHA256,
    del_links_sha256: str = PINNED_DEL_LINKS3_SHA256,
    target_run_id: Optional[str] = None,
    del_count: int = 3,
    approval_id: Optional[str] = None,
    iat_epoch: Optional[int] = None,
    ttl_seconds: int = 1800,
    dba_sql_out_path: Optional[Path] = None,
    passphrase_bytes: Optional[bytes] = None,
    overwrite: bool = False,
) -> Dict[str, Any]:
    """Ký offline manifest PHA2C-D5d-2 bằng khóa PEM RSA-2048 mã hóa trong bộ nhớ."""
    if operation_code not in ALLOWED_OPS_D5D2:
        raise ValueError(f"Operation không hợp lệ cho Runner D5d-2: {operation_code}")
    if scope_sha256.lower() != PINNED_QA3_SCOPE_SHA256:
        raise ValueError("scope_sha256 không khớp hồ sơ 3 Q&A Nhóm B2!")
    if int(del_count) != 3 or del_links_sha256.lower() != PINNED_DEL_LINKS3_SHA256:
        raise ValueError("del_count phải bằng 3 và del_links_sha256 phải khớp 3 UUID liên kết B2!")
    if operation_code == "PHASE2C_D5D2_B2_APPLY" and target_run_id is not None:
        raise ValueError("PHASE2C_D5D2_B2_APPLY không nhận target_run_id.")
    if operation_code == "PHASE2C_D5D2_B2_UNDO" and not target_run_id:
        raise ValueError("PHASE2C_D5D2_B2_UNDO bắt buộc target_run_id.")

    for out_p in [manifest_out_path, sig_out_path] + ([dba_sql_out_path] if dba_sql_out_path else []):
        if not overwrite and out_p.exists():
            raise FileExistsError(f"ABORT_NO_OVERWRITE: Tệp đầu ra đã tồn tại ({out_p})!")

    sql_bytes = sql_path.read_bytes()
    _kiem_tra_tinh_sql_d5d2(sql_bytes, operation_code)

    pem_bytes = private_key_pem_path.read_bytes()
    pw = passphrase_bytes if passphrase_bytes is not None else _doc_passphrase_tu_terminal()
    try:
        priv_key = serialization.load_pem_private_key(pem_bytes, password=pw)
    except TypeError as exc:
        raise PermissionError("ABORT_UNENCRYPTED_OR_BAD_KEY_MODE: Khóa riêng phải được mã hóa!") from exc
    except ValueError as exc:
        raise PermissionError("ABORT_INVALID_PASSPHRASE: Sai passphrase hoặc tệp khóa hỏng!") from exc

    if not isinstance(priv_key, rsa.RSAPrivateKey) or priv_key.key_size < 2048:
        raise ValueError("Khóa RSA bắt buộc >= 2048 bit.")

    pub_pem = priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    _, pubkey_sha256, _ = tinh_pubkey_sha256_tu_pem(pub_pem)

    now_ep = int(time.time()) if iat_epoch is None else int(iat_epoch)
    exp_ep = now_ep + int(ttl_seconds)
    app_uuid = str(uuid.UUID(approval_id)) if approval_id else str(uuid.uuid4())
    sql_sha256 = hashlib.sha256(sql_bytes).hexdigest()

    manifest_dict: Dict[str, Any] = {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "approval_id": app_uuid,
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
        "sql_file_sha256": sql_sha256,
        "qa8_sha256": scope_sha256.lower(),
        "pairs21_sha256": None,
        "target_run_id": str(uuid.UUID(target_run_id)) if target_run_id else None,
        "del_count": 3,
        "del_links_sha256": del_links_sha256.lower(),
        "issued_at_epoch": now_ep,
        "expires_at_epoch": exp_ep,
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

    return {
        "manifest": manifest_dict,
        "manifest_sha256": manifest_sha256,
        "signature_sha256": signature_sha256,
        "dba_registration_sql": dba_sql,
    }


def _preflight_db_check_d5d2(
    *,
    db_host: str,
    db_port: int,
    db_name: str,
    db_user: str,
    db_password: Optional[str],
    manifest: Dict[str, Any],
    manifest_sha256: str,
    signature_sha256: str,
) -> None:
    dsn = f"host={db_host} port={db_port} dbname={db_name} user={db_user}"
    if db_password is not None:
        dsn += f" password={db_password}"

    approval_id = str(uuid.UUID(str(manifest["approval_id"])))
    op_code = str(manifest["operation_code"])

    with psycopg.connect(dsn, options="-c default_transaction_read_only=on") as conn:
        env_row = conn.execute(
            "SELECT current_database(), system_identifier::bigint, inet_server_port(), session_user "
            "FROM pg_control_system()"
        ).fetchone()
        if not env_row:
            raise RuntimeError("ABORT_D5D2_PREFLIGHT_NO_ENV")
        cur_db, cur_sysid, cur_port, cur_user = env_row
        if cur_db != manifest["target_db"] or int(cur_sysid) != int(manifest["target_sysid"]) or int(cur_port) != int(manifest["target_port"]):
            raise PermissionError(
                f"ABORT_D5D2_PREFLIGHT_TARGET_MISMATCH: DB=({cur_db},{cur_sysid},{cur_port}) != "
                f"manifest=({manifest['target_db']},{manifest['target_sysid']},{manifest['target_port']})"
            )
        if cur_user != "utt_migrator":
            raise PermissionError(f"ABORT_D5D2_PREFLIGHT_ROLE_MISMATCH: expected utt_migrator, got {cur_user}")

        rel = conn.execute(
            """
            SELECT r.key_id, r.operation_code, r.plan_code, r.expected_script_sha256, r.sql_file_size_bytes,
                   r.qa8_sha256, r.expected_del_count, r.del_links_sha256, r.target_run_id::text,
                   r.manifest_sha256, r.signature_sha256, k.pubkey_sha256, k.enabled
              FROM audit_ops.approved_releases r
              JOIN audit_ops.approval_public_keys k ON k.key_id = r.key_id
             WHERE r.approval_id = %s::uuid
            """,
            (approval_id,),
        ).fetchone()
        if not rel:
            raise PermissionError(f"ABORT_D5D2_PREFLIGHT_UNREGISTERED_APPROVAL: {approval_id}")
        if not rel[12]:
            raise PermissionError(f"ABORT_D5D2_PREFLIGHT_DISABLED_KEY: {rel[0]}")
        if (
            rel[0] != manifest["key_id"]
            or rel[1] != op_code
            or rel[2] != manifest["plan_code"]
            or str(rel[3]).strip().lower() != str(manifest["sql_file_sha256"]).lower()
            or int(rel[4]) != int(manifest["sql_file_size_bytes"])
            or str(rel[5]).strip().lower() != str(manifest["qa8_sha256"]).lower()
            or int(rel[6]) != 3
            or str(rel[7]).strip().lower() != str(manifest["del_links_sha256"]).lower()
            or str(rel[9]).strip().lower() != manifest_sha256.lower()
            or str(rel[10]).strip().lower() != signature_sha256.lower()
            or str(rel[11]).strip().lower() != str(manifest["approver_pubkey_sha256"]).lower()
        ):
            raise PermissionError("ABORT_D5D2_PREFLIGHT_RELEASE_MISMATCH")

        if conn.execute("SELECT 1 FROM audit_ops.consumed_approvals WHERE approval_id = %s::uuid", (approval_id,)).fetchone():
            raise PermissionError(f"ABORT_D5D2_PREFLIGHT_ALREADY_CONSUMED: {approval_id}")

        counts = conn.execute(
            """
            SELECT COUNT(*),
                   COUNT(*) FILTER (WHERE trang_thai_hieu_luc='CON_HIEU_LUC'),
                   COUNT(*) FILTER (WHERE trang_thai_hieu_luc='CHO_RA_SOAT'),
                   (SELECT COUNT(*) FROM public.hoi_dap_nguon),
                   (SELECT COUNT(*) FROM public.tep_tai_lieu),
                   (SELECT COUNT(*) FROM public.tai_lieu)
              FROM public.kho_hoi_dap
            """
        ).fetchone()
        if counts[0] != 150 or counts[4] != 2 or counts[5] != 30:
            raise PermissionError(f"ABORT_D5D2_PREFLIGHT_INVARIANT_DRIFT: {counts}")
        if op_code == "PHASE2C_D5D2_B2_APPLY" and counts[1:4] != (128, 22, 183):
            raise PermissionError(f"ABORT_D5D2_PREFLIGHT_APPLY_COUNTS: {counts[1:4]}")
        if op_code == "PHASE2C_D5D2_B2_UNDO" and counts[1:4] != (125, 25, 180):
            raise PermissionError(f"ABORT_D5D2_PREFLIGHT_UNDO_COUNTS: {counts[1:4]}")


def _post_audit_ambiguous_commit(
    *, db_host: str, db_port: int, db_name: str, db_user: str, db_password: Optional[str], approval_id: str,
) -> Dict[str, Any]:
    dsn = f"host={db_host} port={db_port} dbname={db_name} user={db_user}"
    if db_password is not None:
        dsn += f" password={db_password}"
    try:
        with psycopg.connect(dsn, options="-c default_transaction_read_only=on") as conn:
            cons = conn.execute(
                "SELECT target_run_id::text, consumed_at::text FROM audit_ops.consumed_approvals WHERE approval_id = %s::uuid",
                (approval_id,),
            ).fetchone()
            evt = conn.execute(
                "SELECT event_type, affected_rows FROM audit_ops.audit_events WHERE approval_id = %s::uuid ORDER BY event_seq DESC LIMIT 1",
                (approval_id,),
            ).fetchone()
            if cons and evt:
                return {"post_audit_state": "COMMITTED_ON_SERVER", "run_id": cons[0], "consumed_at": cons[1], "event": evt}
            return {"post_audit_state": "ROLLED_BACK_NOT_CONSUMED", "consumed": cons is not None, "event": evt is not None}
    except Exception as exc:
        return {"post_audit_state": f"AUDIT_QUERY_ERROR: {exc}"}


def xac_minh_va_chay_artifact_sql_p2c_d5d2(
    *,
    sql_path: Path,
    manifest_path: Path,
    sig_path: Path,
    public_key_pem_path: Path,
    expected_pubkey_sha256: Optional[str] = None,
    expected_sysid: Optional[int] = PINNED_STAGING_SYSID,
    execution_target: str = "STAGING_5435_D5D2_B2",
    run_id: Optional[str] = None,
    db_host: str = "127.0.0.1",
    db_port: Optional[int] = None,
    db_name: Optional[str] = None,
    db_user: str = "utt_migrator",
    db_password: Optional[str] = None,
    psql_bin: Optional[str] = None,
    dry_verify_only: bool = False,
    now_epoch_override: Optional[int] = None,
) -> Dict[str, Any]:
    """Xác minh RSA-2048 & thực thi một lần duy nhất qua stdin (0 TOCTOU)."""
    sql_bytes = sql_path.read_bytes()
    actual_sql_sha256 = hashlib.sha256(sql_bytes).hexdigest()
    actual_sql_size = len(sql_bytes)

    manifest_bytes = manifest_path.read_bytes()
    sig_bytes = sig_path.read_bytes()
    pub_key, pubkey_sha256, _ = tinh_pubkey_sha256_tu_pem(public_key_pem_path.read_bytes())

    if expected_pubkey_sha256 and not hmac.compare_digest(pubkey_sha256, expected_pubkey_sha256.lower()):
        raise PermissionError(f"ABORT_RUNNER_PUBKEY_PIN_MISMATCH: {pubkey_sha256} != {expected_pubkey_sha256}")

    try:
        pub_key.verify(sig_bytes, manifest_bytes, padding.PKCS1v15(), hashes.SHA256())
    except InvalidSignature as exc:
        raise PermissionError("ABORT_RUNNER_INVALID_SIGNATURE") from exc

    manifest = json.loads(manifest_bytes.decode("utf-8"))
    if manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION:
        raise PermissionError(f"ABORT_RUNNER_MANIFEST_SCHEMA: {manifest.get('schema_version')}")

    op_code = str(manifest.get("operation_code", ""))
    if op_code not in ALLOWED_OPS_D5D2:
        raise PermissionError(f"ABORT_D5D2_RUNNER_OP: {op_code}")

    if not hmac.compare_digest(pubkey_sha256, str(manifest.get("approver_pubkey_sha256", "")).lower()):
        raise PermissionError("ABORT_RUNNER_MANIFEST_KEY_MISMATCH")

    exp_sha = str(manifest.get("sql_file_sha256", "")).lower()
    exp_sz = int(manifest.get("sql_file_size_bytes", -1))
    if not hmac.compare_digest(actual_sql_sha256, exp_sha) or actual_sql_size != exp_sz:
        raise PermissionError(f"ABORT_RUNNER_SQL_TAMPER_DETECTED: {actual_sql_sha256}({actual_sql_size}) != {exp_sha}({exp_sz})")

    if str(manifest.get("qa8_sha256", "")).lower() != PINNED_QA3_SCOPE_SHA256:
        raise PermissionError(f"ABORT_D5D2_MANIFEST_SCOPE_MISMATCH: {manifest.get('qa8_sha256')}")
    if int(manifest.get("del_count") or -1) != 3 or str(manifest.get("del_links_sha256", "")).lower() != PINNED_DEL_LINKS3_SHA256:
        raise PermissionError(f"ABORT_D5D2_MANIFEST_LINKS3_MISMATCH: {manifest.get('del_links_sha256')}")

    _kiem_tra_tinh_sql_d5d2(sql_bytes, op_code)

    now_ep = int(time.time()) if now_epoch_override is None else int(now_epoch_override)
    iat_ep = int(manifest["issued_at_epoch"])
    exp_ep = int(manifest["expires_at_epoch"])
    if exp_ep <= iat_ep or now_ep > exp_ep or iat_ep > (now_ep + 300):
        raise PermissionError(f"ABORT_RUNNER_EXPIRED_MANIFEST: [{iat_ep}..{exp_ep}] tại {now_ep}")

    target_port = int(db_port if db_port is not None else manifest["target_port"])
    target_db = str(db_name if db_name is not None else manifest["target_db"])
    if target_port != int(manifest["target_port"]) or target_db != str(manifest["target_db"]):
        raise PermissionError("ABORT_RUNNER_TARGET_MISMATCH")
    if expected_sysid is not None and int(manifest["target_sysid"]) != int(expected_sysid):
        raise PermissionError(f"ABORT_RUNNER_SYSID_PIN_MISMATCH: {manifest['target_sysid']} != {expected_sysid}")

    approval_id = str(uuid.UUID(str(manifest["approval_id"])))
    if dry_verify_only:
        return {
            "verified": True,
            "executed": False,
            "approval_id": approval_id,
            "operation_code": op_code,
            "sql_file_sha256": actual_sql_sha256,
            "sql_file_size_bytes": actual_sql_size,
        }

    manifest_sha256 = hashlib.sha256(manifest_bytes).hexdigest()
    signature_sha256 = hashlib.sha256(sig_bytes).hexdigest()
    pw = db_password if db_password is not None else os.environ.get("PGPASSWORD")

    _preflight_db_check_d5d2(
        db_host=db_host,
        db_port=target_port,
        db_name=target_db,
        db_user=db_user,
        db_password=pw,
        manifest=manifest,
        manifest_sha256=manifest_sha256,
        signature_sha256=signature_sha256,
    )

    psql_exe = tim_duong_dan_psql(psql_bin)
    pg_opts = [
        f"-c utt.execution_target={execution_target}",
        f"-c utt.approval_id={approval_id}",
        f"-c utt.runner_verified_script_sha256={actual_sql_sha256}",
    ]
    if op_code == "PHASE2C_D5D2_B2_UNDO":
        undo_target = str(uuid.UUID(str(run_id or manifest["target_run_id"])))
        pg_opts.append(f"-c utt.undo_run_id={undo_target}")
    elif run_id:
        pg_opts.append(f"-c utt.run_id={uuid.UUID(str(run_id))}")

    env = os.environ.copy()
    existing_pgopts = env.get("PGOPTIONS", "").strip()
    env["PGOPTIONS"] = (existing_pgopts + " " + " ".join(pg_opts)).strip()
    if pw is not None:
        env["PGPASSWORD"] = pw

    proc = subprocess.run(
        [psql_exe, "-X", "-v", "ON_ERROR_STOP=1", "-h", db_host, "-p", str(target_port), "-U", db_user, "-d", target_db],
        input=sql_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        check=False,
    )
    stdout_txt = proc.stdout.decode("utf-8", errors="replace")
    stderr_txt = proc.stderr.decode("utf-8", errors="replace")
    if proc.returncode != 0:
        audit_rec = _post_audit_ambiguous_commit(
            db_host=db_host, db_port=target_port, db_name=target_db, db_user=db_user, db_password=pw, approval_id=approval_id
        )
        raise RuntimeError(f"PSQL_EXECUTION_ABORTED (exit={proc.returncode}) | POST_AUDIT={json.dumps(audit_rec)}\n{stdout_txt}\n{stderr_txt}")

    return {
        "verified": True,
        "executed": True,
        "returncode": proc.returncode,
        "approval_id": approval_id,
        "operation_code": op_code,
        "sql_file_sha256": actual_sql_sha256,
        "sql_file_size_bytes": actual_sql_size,
        "stdout": stdout_txt,
        "stderr": stderr_txt,
    }


def _build_cli() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Trình ký và chạy Artifact SQL Pha 2C-D5d-2 (Nhóm B2 nguồn 512).")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("sign")
    s.add_argument("--sql", required=True, type=Path)
    s.add_argument("--private-key", required=True, type=Path)
    s.add_argument("--manifest-out", required=True, type=Path)
    s.add_argument("--sig-out", required=True, type=Path)
    s.add_argument("--dba-sql-out", type=Path)
    s.add_argument("--key-id", required=True)
    s.add_argument("--op", required=True, choices=list(ALLOWED_OPS_D5D2))
    s.add_argument("--plan-code", required=True)
    s.add_argument("--target-db", required=True)
    s.add_argument("--target-sysid", required=True, type=int)
    s.add_argument("--target-port", required=True, type=int)
    s.add_argument("--script-version", required=True)
    s.add_argument("--scope-sha256", default=PINNED_QA3_SCOPE_SHA256)
    s.add_argument("--del-links-sha256", default=PINNED_DEL_LINKS3_SHA256)
    s.add_argument("--target-run-id")
    s.add_argument("--del-count", type=int, default=3)
    s.add_argument("--approval-id")
    s.add_argument("--ttl-seconds", type=int, default=1800)

    v = sub.add_parser("verify-and-exec")
    v.add_argument("--sql", required=True, type=Path)
    v.add_argument("--manifest", required=True, type=Path)
    v.add_argument("--sig", required=True, type=Path)
    v.add_argument("--public-key", required=True, type=Path)
    v.add_argument("--expected-pubkey-sha256")
    v.add_argument("--expected-sysid", type=int, default=PINNED_STAGING_SYSID)
    v.add_argument("--execution-target", default="STAGING_5435_D5D2_B2")
    v.add_argument("--run-id")
    v.add_argument("--db-host", default="127.0.0.1")
    v.add_argument("--db-port", type=int)
    v.add_argument("--db-name")
    v.add_argument("--db-user", default="utt_migrator")
    v.add_argument("--psql-bin")
    v.add_argument("--dry-verify-only", action="store_true")
    return p


def main(argv: Optional[list[str]] = None) -> int:
    try:
        args = _build_cli().parse_args(argv)
        if args.command == "sign":
            out = ky_artifact_sql_p2c_d5d2(
                sql_path=args.sql,
                private_key_pem_path=args.private_key,
                manifest_out_path=args.manifest_out,
                sig_out_path=args.sig_out,
                dba_sql_out_path=args.dba_sql_out,
                key_id=args.key_id,
                operation_code=args.op,
                plan_code=args.plan_code,
                target_db=args.target_db,
                target_sysid=args.target_sysid,
                target_port=args.target_port,
                script_version=args.script_version,
                scope_sha256=args.scope_sha256,
                del_links_sha256=args.del_links_sha256,
                target_run_id=args.target_run_id,
                del_count=args.del_count,
                approval_id=args.approval_id,
                ttl_seconds=args.ttl_seconds,
            )
            print(json.dumps({
                "signed": True,
                "approval_id": out["manifest"]["approval_id"],
                "manifest_sha256": out["manifest_sha256"],
                "signature_sha256": out["signature_sha256"],
            }, ensure_ascii=False))
            return 0
        out = xac_minh_va_chay_artifact_sql_p2c_d5d2(
            sql_path=args.sql,
            manifest_path=args.manifest,
            sig_path=args.sig,
            public_key_pem_path=args.public_key,
            expected_pubkey_sha256=args.expected_pubkey_sha256,
            expected_sysid=args.expected_sysid,
            execution_target=args.execution_target,
            run_id=args.run_id,
            db_host=args.db_host,
            db_port=args.db_port,
            db_name=args.db_name,
            db_user=args.db_user,
            psql_bin=args.psql_bin,
            dry_verify_only=args.dry_verify_only,
        )
        print(json.dumps(out, ensure_ascii=False))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
