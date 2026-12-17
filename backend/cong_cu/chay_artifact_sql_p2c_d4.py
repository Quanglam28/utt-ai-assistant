"""
Trình ký và Trình chạy triển khai Pha 2C-D4 (PHASE2C_REGISTER_1710_PDF & PHASE2C_UNDO_1710_PDF).

Hoàn toàn tách biệt với Runner V1/V2/P2/P2C-D2/P2C-D3 đã khóa:
- Chỉ chấp nhận đúng 1 tài liệu 1710/QĐ-ĐHCNGTVT:
  tai_lieu_id  = 437e269e-8acc-4cca-8973-aa1cdb9bf4d9
  phien_ban_id = 0bfb5194-97e0-4e31-84d3-1deef5e75253
  pdf_sha256   = 1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab
  pdf_bytes    = 1021476
  duong_dan    = du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf
- Cấm tuyệt đối DML lên kho_hoi_dap / hoi_dap_nguon, giữ nguyên 150 Q&A (128/22), 175 liên kết, STT 52 và STT 91.
- Đọc SQL 1 lần từ bộ nhớ qua stdin (0 TOCTOU), kiểm tra RSA-2048 + TTL 1800s + tệp vật lý + preflight DB + hậu kiểm.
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

from cong_cu.chay_artifact_sql_da_ky import (
    MANIFEST_SCHEMA_VERSION,
    chuan_hoa_manifest_bytes,
    tao_sql_dang_ky_approved_release,
    tim_duong_dan_psql,
    tinh_pubkey_sha256_tu_pem,
)
from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import (
    giai_ma_va_kiem_tra_duong_dan_tep_goc,
    tinh_sha256_va_kich_thuoc_tep,
)

ALLOWED_OPS_D4 = ("PHASE2C_REGISTER_1710_PDF", "PHASE2C_UNDO_1710_PDF")
PINNED_STAGING_SYSID = 7714358299993459420
STT52_UUID = "e26da540-1606-4030-bde2-1269a3b7f8dc"
STT91_UUID = "07185dd2-2d22-4869-91a7-ac3b06b21355"

PINNED_TAI_LIEU_1710_UUID = "437e269e-8acc-4cca-8973-aa1cdb9bf4d9"
PINNED_PHIEN_BAN_1710_UUID = "0bfb5194-97e0-4e31-84d3-1deef5e75253"
PINNED_PDF_1710_SHA256 = "1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab"
PINNED_PDF_1710_BYTES = 1021476
PINNED_PDF_1710_REL_PATH = "du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf"
PINNED_PDF_1710_FILENAME = "QUYET_DINH_1710_QD_DHCNGTVT.pdf"

PINNED_1710_SCOPE_SHA256 = hashlib.sha256(
    (
        f"{PINNED_TAI_LIEU_1710_UUID}:{PINNED_PHIEN_BAN_1710_UUID}:"
        f"{PINNED_PDF_1710_SHA256}:{PINNED_PDF_1710_BYTES}:{PINNED_PDF_1710_REL_PATH}"
    ).encode("utf-8")
).hexdigest()


def _doc_passphrase_tu_terminal() -> bytes:
    if not sys.stdin or not sys.stdin.isatty():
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


def _kiem_tra_tinh_sql_d4(sql_bytes: bytes, operation_code: str) -> None:
    if not sql_bytes:
        raise PermissionError("ABORT_D4_EMPTY_SQL")
    txt = sql_bytes.decode("utf-8")

    for forbidden_tbl in ("kho_hoi_dap", "hoi_dap_nguon", "tai_lieu", "phien_ban_tai_lieu", "doan_tai_lieu"):
        if re.search(rf"\b(?:INSERT\s+INTO|UPDATE|DELETE\s+FROM|TRUNCATE(?:\s+TABLE)?)\s+(?:public\.)?{forbidden_tbl}\b", txt, flags=re.IGNORECASE):
            raise PermissionError(f"ABORT_D4_FORBIDDEN_DML: Cấm DML lên bảng {forbidden_tbl} trong D4!")

    if operation_code == "PHASE2C_REGISTER_1710_PDF":
        for required_literal in (
            PINNED_TAI_LIEU_1710_UUID,
            PINNED_PHIEN_BAN_1710_UUID,
            PINNED_PDF_1710_SHA256,
            str(PINNED_PDF_1710_BYTES),
            PINNED_PDF_1710_REL_PATH,
            "INSERT INTO public.tep_tai_lieu",
            "INSERT INTO audit_ops.audit_created_files",
        ):
            if required_literal not in txt:
                raise PermissionError(f"ABORT_D4_REGISTER_SQL_MISSING: {required_literal}")
        if re.search(r"\b(?:UPDATE|DELETE\s+FROM)\s+(?:public\.)?tep_tai_lieu\b", txt, flags=re.IGNORECASE):
            raise PermissionError("ABORT_D4_REGISTER_FORBIDDEN_TEP_MUTATION")
    elif operation_code == "PHASE2C_UNDO_1710_PDF":
        if "DELETE FROM public.tep_tai_lieu" not in txt or "audit_ops.audit_created_files" not in txt:
            raise PermissionError("ABORT_D4_UNDO_SQL_STRUCTURE_MISMATCH")
        if re.search(r"\bINSERT\s+INTO\s+(?:public\.)?tep_tai_lieu\b", txt, flags=re.IGNORECASE):
            raise PermissionError("ABORT_D4_UNDO_FORBIDDEN_INSERT")
    else:
        raise PermissionError(f"ABORT_D4_UNKNOWN_OP: {operation_code}")


def _kiem_tra_tep_vat_ly_1710(thu_muc_du_lieu: Optional[Path] = None) -> None:
    path_thuc, ly_do = giai_ma_va_kiem_tra_duong_dan_tep_goc(
        PINNED_PDF_1710_REL_PATH, thu_muc_goc_du_lieu=thu_muc_du_lieu
    )
    if path_thuc is None:
        raise PermissionError(f"ABORT_D4_PDF_PATH_INVALID: {ly_do}")
    actual_sha, actual_size = tinh_sha256_va_kich_thuoc_tep(path_thuc)
    if actual_size != PINNED_PDF_1710_BYTES or not hmac.compare_digest(actual_sha, PINNED_PDF_1710_SHA256):
        raise PermissionError(
            f"ABORT_D4_PDF_INTEGRITY_MISMATCH: size={actual_size} vs {PINNED_PDF_1710_BYTES}, sha={actual_sha}"
        )


def ky_artifact_sql_p2c_d4(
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
    scope_sha256: str = PINNED_1710_SCOPE_SHA256,
    pdf_sha256: str = PINNED_PDF_1710_SHA256,
    target_run_id: Optional[str] = None,
    del_count: Optional[int] = None,
    approval_id: Optional[str] = None,
    iat_epoch: Optional[int] = None,
    ttl_seconds: int = 1800,
    dba_sql_out_path: Optional[Path] = None,
    passphrase_bytes: Optional[bytes] = None,
    overwrite: bool = False,
) -> Dict[str, Any]:
    """Ký offline manifest PHA2C-D4 bằng khóa PEM RSA-2048 mã hóa (không ghi plaintext key)."""
    if operation_code not in ALLOWED_OPS_D4:
        raise ValueError(f"Operation không hợp lệ cho Runner D4: {operation_code}")
    if scope_sha256.lower() != PINNED_1710_SCOPE_SHA256:
        raise ValueError("scope_sha256 không khớp hồ sơ 1710 đã chốt!")
    if operation_code == "PHASE2C_REGISTER_1710_PDF":
        if target_run_id is not None or del_count is not None:
            raise ValueError("PHASE2C_REGISTER_1710_PDF không nhận target_run_id/del_count.")
        if pdf_sha256.lower() != PINNED_PDF_1710_SHA256:
            raise ValueError("pdf_sha256 không khớp tệp 1710 đã chốt!")
    elif operation_code == "PHASE2C_UNDO_1710_PDF":
        if not target_run_id or del_count != 1:
            raise ValueError("PHASE2C_UNDO_1710_PDF bắt buộc target_run_id và del_count=1.")

    for out_p in [manifest_out_path, sig_out_path] + ([dba_sql_out_path] if dba_sql_out_path else []):
        if not overwrite and out_p.exists():
            raise FileExistsError(f"ABORT_NO_OVERWRITE: Tệp đầu ra đã tồn tại ({out_p})!")

    sql_bytes = sql_path.read_bytes()
    _kiem_tra_tinh_sql_d4(sql_bytes, operation_code)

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
        "pairs21_sha256": pdf_sha256.lower() if pdf_sha256 else None,
        "target_run_id": str(uuid.UUID(target_run_id)) if target_run_id else None,
        "del_count": int(del_count) if del_count is not None else None,
        "del_links_sha256": None,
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


def _preflight_db_check_d4(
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
            "SELECT current_database(), inet_server_port(), (SELECT system_identifier FROM pg_control_system());"
        ).fetchone()
        if not env_row:
            raise PermissionError("ABORT_D4_PREFLIGHT_ENV_EMPTY")
        actual_db, actual_port, actual_sysid = env_row[0], int(env_row[1]), int(env_row[2])
        if actual_db != str(manifest["target_db"]) or actual_port != int(manifest["target_port"]) or actual_sysid != int(manifest["target_sysid"]):
            raise PermissionError(
                f"ABORT_D4_ENV_MISMATCH: DB=({actual_db}:{actual_port} sysid={actual_sysid}) != manifest=({manifest['target_db']}:{manifest['target_port']} sysid={manifest['target_sysid']})"
            )

        cons = conn.execute(
            "SELECT target_run_id::text, consumed_at::text FROM audit_ops.consumed_approvals WHERE approval_id = %s::uuid",
            (approval_id,),
        ).fetchone()
        if cons is not None:
            raise PermissionError(f"ABORT_D4_APPROVAL_ALREADY_CONSUMED: {approval_id} (run_id={cons[0]}, at={cons[1]})")

        rel = conn.execute(
            """
            SELECT r.key_id, r.operation_code, r.plan_code, r.target_database, r.system_identifier, r.server_port,
                   r.script_version, r.expected_script_sha256, r.sql_file_size_bytes,
                   r.qa8_sha256, r.pairs21_sha256, r.target_run_id::text, r.expected_del_count,
                   r.manifest_sha256, r.signature_sha256, k.enabled, k.pubkey_sha256
              FROM audit_ops.approved_releases r
              JOIN audit_ops.approval_public_keys k ON k.key_id = r.key_id
             WHERE r.approval_id = %s::uuid
            """,
            (approval_id,),
        ).fetchone()
        if rel is None:
            raise PermissionError(f"ABORT_D4_UNREGISTERED_APPROVAL: {approval_id}")
        if not rel[15]:
            raise PermissionError(f"ABORT_D4_DISABLED_KEY: {rel[0]}")
        if (
            rel[0] != manifest["key_id"]
            or rel[1] != op_code
            or rel[2] != manifest["plan_code"]
            or rel[3] != manifest["target_db"]
            or int(rel[4]) != int(manifest["target_sysid"])
            or int(rel[5]) != int(manifest["target_port"])
            or rel[6] != manifest["script_version"]
            or not hmac.compare_digest(rel[7].lower(), manifest["sql_file_sha256"].lower())
            or int(rel[8]) != int(manifest["sql_file_size_bytes"])
            or not hmac.compare_digest(rel[9].lower(), manifest["qa8_sha256"].lower())
            or (rel[10] or "") != (manifest.get("pairs21_sha256") or "")
            or (rel[11] or "") != (manifest.get("target_run_id") or "")
            or rel[12] != manifest.get("del_count")
            or not hmac.compare_digest(rel[13].lower(), manifest_sha256.lower())
            or not hmac.compare_digest(rel[14].lower(), signature_sha256.lower())
            or not hmac.compare_digest(rel[16].lower(), manifest["approver_pubkey_sha256"].lower())
        ):
            raise PermissionError("ABORT_D4_DB_RELEASE_MISMATCH")

        counts = conn.execute(
            """
            SELECT count(*),
                   count(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
                   count(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT'),
                   (SELECT count(*) FROM hoi_dap_nguon),
                   (SELECT count(*) FROM tep_tai_lieu),
                   (SELECT trang_thai_hieu_luc FROM kho_hoi_dap WHERE ma_qa = %s::uuid),
                   (SELECT count(*) FROM hoi_dap_nguon WHERE qa_id = %s::uuid),
                   (SELECT trang_thai_hieu_luc FROM kho_hoi_dap WHERE ma_qa = %s::uuid),
                   (SELECT count(*) FROM hoi_dap_nguon WHERE qa_id = %s::uuid)
              FROM kho_hoi_dap
            """,
            (STT52_UUID, STT52_UUID, STT91_UUID, STT91_UUID),
        ).fetchone()
        tot, act, hold, lnks, tep_cnt, s52_st, s52_lk, s91_st, s91_lk = counts
        if (
            tot != 150
            or (act, hold) != (128, 22)
            or lnks != 175
            or (s52_st, s52_lk) != ("CHO_RA_SOAT", 2)
            or (s91_st, s91_lk) != ("CHO_RA_SOAT", 0)
        ):
            raise PermissionError(
                f"ABORT_D4_INVARIANTS_DRIFT: tot={tot}, act={act}, hold={hold}, lnks={lnks}, stt52={(s52_st, s52_lk)}, stt91={(s91_st, s91_lk)}"
            )

        if op_code == "PHASE2C_REGISTER_1710_PDF":
            if tep_cnt != 0:
                raise PermissionError(f"ABORT_D4_PRECONDITION_TEP_NONZERO: got {tep_cnt}")
            chunk_cnt = conn.execute(
                """
                SELECT count(*)
                  FROM doan_tai_lieu d
                  JOIN phien_ban_tai_lieu pb ON pb.ma_phien_ban = d.phien_ban_id
                  JOIN tai_lieu tl ON tl.ma_tai_lieu = pb.tai_lieu_id
                 WHERE pb.ma_phien_ban = %s::uuid
                   AND tl.ma_tai_lieu = %s::uuid
                   AND pb.trang_thai_hieu_luc = 'DA_XAC_MINH_HIEU_LUC'
                   AND tl.da_xoa = FALSE
                   AND tl.so_hieu = '1710/QĐ-ĐHCNGTVT'
                """,
                (PINNED_PHIEN_BAN_1710_UUID, PINNED_TAI_LIEU_1710_UUID),
            ).fetchone()[0]
            if chunk_cnt != 30:
                raise PermissionError(f"ABORT_D4_PRECONDITION_1710_CHUNKS: expected 30, got {chunk_cnt}")
        elif op_code == "PHASE2C_UNDO_1710_PDF":
            if tep_cnt != 1:
                raise PermissionError(f"ABORT_D4_UNDO_PRECONDITION_TEP_COUNT: got {tep_cnt}")
            t_run = str(uuid.UUID(str(manifest["target_run_id"])))
            matched = conn.execute(
                """
                SELECT count(*)
                  FROM audit_ops.audit_created_files f
                  JOIN public.tep_tai_lieu t ON t.ma_tep = f.ma_tep AND t.phien_ban_id = f.phien_ban_id
                 WHERE f.run_id = %s::uuid
                """,
                (t_run,),
            ).fetchone()[0]
            if matched != 1:
                raise PermissionError(f"ABORT_D4_UNDO_TARGET_NOT_FOUND: run_id={t_run}")


def _post_audit_ambiguous_commit(
    *,
    db_host: str,
    db_port: int,
    db_name: str,
    db_user: str,
    db_password: Optional[str],
    approval_id: str,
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
                "SELECT event_type, affected_rows FROM audit_ops.audit_events WHERE approval_id = %s::uuid ORDER BY event_time DESC LIMIT 1",
                (approval_id,),
            ).fetchone()
            if cons and evt:
                return {"post_audit_state": "COMMITTED_ON_SERVER", "run_id": cons[0], "consumed_at": cons[1], "event": evt}
            return {"post_audit_state": "ROLLED_BACK_NOT_CONSUMED", "consumed": cons is not None, "event": evt is not None}
    except Exception as exc:
        return {"post_audit_state": f"AUDIT_QUERY_ERROR: {exc}"}


def xac_minh_va_chay_artifact_sql_p2c_d4(
    *,
    sql_path: Path,
    manifest_path: Path,
    sig_path: Path,
    public_key_pem_path: Path,
    expected_pubkey_sha256: Optional[str] = None,
    expected_sysid: Optional[int] = PINNED_STAGING_SYSID,
    execution_target: str = "STAGING_5435_D4_REGISTER_1710",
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
        raise PermissionError(f"ABORT_RUNNER_PUBKEY_PIN_MISMATCH: {pubkey_sha256} != {expected_pubkey_sha256}")

    try:
        pub_key.verify(sig_bytes, manifest_bytes, padding.PKCS1v15(), hashes.SHA256())
    except InvalidSignature as exc:
        raise PermissionError("ABORT_RUNNER_INVALID_SIGNATURE") from exc

    manifest = json.loads(manifest_bytes.decode("utf-8"))
    if manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION:
        raise PermissionError(f"ABORT_RUNNER_MANIFEST_SCHEMA: {manifest.get('schema_version')}")

    op_code = str(manifest.get("operation_code", ""))
    if op_code not in ALLOWED_OPS_D4:
        raise PermissionError(f"ABORT_D4_RUNNER_OP: {op_code}")

    if not hmac.compare_digest(pubkey_sha256, str(manifest.get("approver_pubkey_sha256", "")).lower()):
        raise PermissionError("ABORT_RUNNER_MANIFEST_KEY_MISMATCH")

    exp_sha = str(manifest.get("sql_file_sha256", "")).lower()
    exp_sz = int(manifest.get("sql_file_size_bytes", -1))
    if not hmac.compare_digest(actual_sql_sha256, exp_sha) or actual_sql_size != exp_sz:
        raise PermissionError(f"ABORT_RUNNER_SQL_TAMPER_DETECTED: {actual_sql_sha256}({actual_sql_size}) != {exp_sha}({exp_sz})")

    if str(manifest.get("qa8_sha256", "")).lower() != PINNED_1710_SCOPE_SHA256:
        raise PermissionError(f"ABORT_D4_MANIFEST_SCOPE_MISMATCH: {manifest.get('qa8_sha256')}")
    if op_code == "PHASE2C_REGISTER_1710_PDF" and str(manifest.get("pairs21_sha256", "")).lower() != PINNED_PDF_1710_SHA256:
        raise PermissionError(f"ABORT_D4_MANIFEST_PDF_SHA_MISMATCH: {manifest.get('pairs21_sha256')}")

    _kiem_tra_tinh_sql_d4(sql_bytes, op_code)
    if op_code == "PHASE2C_REGISTER_1710_PDF":
        _kiem_tra_tep_vat_ly_1710(thu_muc_du_lieu=thu_muc_du_lieu)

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

    _preflight_db_check_d4(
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
    if op_code == "PHASE2C_UNDO_1710_PDF":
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
    p = argparse.ArgumentParser(description="Trình ký và chạy Artifact SQL Pha 2C-D4 (PDF 1710).")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("sign")
    s.add_argument("--sql", required=True, type=Path)
    s.add_argument("--private-key", required=True, type=Path)
    s.add_argument("--manifest-out", required=True, type=Path)
    s.add_argument("--sig-out", required=True, type=Path)
    s.add_argument("--dba-sql-out", type=Path)
    s.add_argument("--key-id", required=True)
    s.add_argument("--op", required=True, choices=list(ALLOWED_OPS_D4))
    s.add_argument("--plan-code", required=True)
    s.add_argument("--target-db", required=True)
    s.add_argument("--target-sysid", required=True, type=int)
    s.add_argument("--target-port", required=True, type=int)
    s.add_argument("--script-version", required=True)
    s.add_argument("--scope-sha256", default=PINNED_1710_SCOPE_SHA256)
    s.add_argument("--pdf-sha256", default=PINNED_PDF_1710_SHA256)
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
    v.add_argument("--execution-target", default="STAGING_5435_D4_REGISTER_1710")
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
            out = ky_artifact_sql_p2c_d4(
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
                pdf_sha256=args.pdf_sha256,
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
        out = xac_minh_va_chay_artifact_sql_p2c_d4(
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
