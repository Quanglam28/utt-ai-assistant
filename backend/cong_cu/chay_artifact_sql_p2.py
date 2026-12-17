"""
Trình ký và Trình chạy triển khai Pha 2B-P2 (PHASE2_ACTIVATE_QA & PHASE2_UNDO_QA).
Kế thừa nguyên chuẩn RSA-2048 PEM + SHA-256 + stdin không TOCTOU và nhập passphrase
tương tác trong bộ nhớ (không tạo khóa bí mật plaintext, không đụng Runner V1/V2 Pha 1).
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from cong_cu.chay_artifact_sql_da_ky import (
    MANIFEST_SCHEMA_VERSION,
    chuan_hoa_manifest_bytes,
    tao_sql_dang_ky_approved_release,
    tinh_pubkey_sha256_tu_pem,
    xac_minh_va_chay_artifact_sql as _runner_v1_exec,
)


def _doc_passphrase_tu_terminal() -> bytes:
    if not sys.stdin or not sys.stdin.isatty():
        raise PermissionError("ABORT_INTERACTIVE_REQUIRED: Yêu cầu terminal tương tác để nhập passphrase!")
    secret = getpass.getpass("Nhap passphrase khoa rieng RSA-2048 (an ky tu): ")
    if not secret:
        raise ValueError("ABORT_EMPTY_PASSPHRASE: Khong chap nhan passphrase rong.")
    return secret.encode("utf-8")


def ky_artifact_sql_p2(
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
    qa8_sha256: str,
    target_run_id: Optional[str] = None,
    del_count: Optional[int] = None,
    approval_id: Optional[str] = None,
    iat_epoch: Optional[int] = None,
    ttl_seconds: int = 1800,
    dba_sql_out_path: Optional[Path] = None,
    passphrase_bytes: Optional[bytes] = None,
) -> Dict[str, Any]:
    """Ký phát hành Artifact Pha 2 bằng khóa RSA-2048 mã hóa trong bộ nhớ."""
    if operation_code not in ("PHASE2_ACTIVATE_QA", "PHASE2_UNDO_QA"):
        raise ValueError(f"operation_code Pha 2 không hợp lệ: {operation_code}")
    if operation_code == "PHASE2_UNDO_QA" and (not target_run_id or del_count != 8):
        raise ValueError("PHASE2_UNDO_QA bắt buộc có target_run_id và del_count=8.")

    sql_bytes = sql_path.read_bytes()
    if not sql_bytes:
        raise ValueError(f"Tệp SQL rỗng: {sql_path}")

    pem_bytes = private_key_pem_path.read_bytes()
    pw = passphrase_bytes if passphrase_bytes is not None else _doc_passphrase_tu_terminal()
    try:
        priv_key = serialization.load_pem_private_key(pem_bytes, password=pw)
    except TypeError as exc:
        raise PermissionError("ABORT_UNENCRYPTED_OR_BAD_KEY_MODE: Khóa riêng phải được mã hóa bằng passphrase!") from exc
    except ValueError as exc:
        raise PermissionError("ABORT_INVALID_PASSPHRASE: Passphrase không đúng hoặc tệp khóa hỏng!") from exc

    if not isinstance(priv_key, rsa.RSAPrivateKey) or priv_key.key_size < 2048:
        raise ValueError("Khóa riêng phê duyệt bắt buộc là RSA >= 2048 bit.")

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
        "qa8_sha256": qa8_sha256.lower(),
        "pairs21_sha256": None,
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


def xac_minh_va_chay_artifact_sql_p2(**kwargs: Any) -> Dict[str, Any]:
    """Xác minh RSA-2048 + SHA-256 TOCTOU-free và thực thi qua stdin đối với Pha 2."""
    manifest_path = Path(kwargs["manifest_path"])
    manifest = json.loads(manifest_path.read_bytes().decode("utf-8"))
    op_code = str(manifest.get("operation_code", ""))
    if op_code not in ("PHASE2_ACTIVATE_QA", "PHASE2_UNDO_QA"):
        raise PermissionError(f"ABORT_P2_RUNNER_OP: Chỉ chấp nhận PHASE2_ACTIVATE_QA hoặc PHASE2_UNDO_QA (nhận {op_code})!")
    res = _runner_v1_exec(**kwargs)
    return res


def _build_cli() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Trình ký và chạy Artifact SQL Pha 2B-P2.")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("sign")
    s.add_argument("--sql", required=True, type=Path)
    s.add_argument("--private-key", required=True, type=Path)
    s.add_argument("--manifest-out", required=True, type=Path)
    s.add_argument("--sig-out", required=True, type=Path)
    s.add_argument("--dba-sql-out", type=Path)
    s.add_argument("--key-id", required=True)
    s.add_argument("--op", required=True, choices=["PHASE2_ACTIVATE_QA", "PHASE2_UNDO_QA"])
    s.add_argument("--plan-code", required=True)
    s.add_argument("--target-db", required=True)
    s.add_argument("--target-sysid", required=True, type=int)
    s.add_argument("--target-port", required=True, type=int)
    s.add_argument("--script-version", required=True)
    s.add_argument("--qa8-sha256", required=True)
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
    v.add_argument("--execution-target", default="STAGING_5435_APPROVED")
    v.add_argument("--run-id")
    v.add_argument("--db-host", default="127.0.0.1")
    v.add_argument("--db-port", type=int)
    v.add_argument("--db-name")
    v.add_argument("--db-user", default="utt_migrator")
    v.add_argument("--psql-bin")
    v.add_argument("--dry-verify-only", action="store_true")
    return p


def main(argv: Optional[list[str]] = None) -> int:
    args = _build_cli().parse_args(argv)
    if args.command == "sign":
        out = ky_artifact_sql_p2(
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
            qa8_sha256=args.qa8_sha256,
            target_run_id=args.target_run_id,
            del_count=args.del_count,
            approval_id=args.approval_id,
            ttl_seconds=args.ttl_seconds,
        )
        print(json.dumps({
            "approval_id": out["manifest"]["approval_id"],
            "manifest_sha256": out["manifest_sha256"],
            "signature_sha256": out["signature_sha256"],
            "sql_file_sha256": out["manifest"]["sql_file_sha256"],
        }, indent=2))
        return 0

    if args.command == "verify-and-exec":
        manifest = json.loads(args.manifest.read_bytes().decode("utf-8"))
        if manifest.get("operation_code") == "PHASE2_UNDO_QA":
            undo_target = str(uuid.UUID(str(args.run_id or manifest["target_run_id"])))
            cur_opts = os.environ.get("PGOPTIONS", "").strip()
            os.environ["PGOPTIONS"] = f"{cur_opts} -c utt.undo_run_id={undo_target}".strip()
        out = xac_minh_va_chay_artifact_sql_p2(
            sql_path=args.sql,
            manifest_path=args.manifest,
            sig_path=args.sig,
            public_key_pem_path=args.public_key,
            expected_pubkey_sha256=args.expected_pubkey_sha256,
            execution_target=args.execution_target,
            run_id=args.run_id,
            db_host=args.db_host,
            db_port=args.db_port,
            db_name=args.db_name,
            db_user=args.db_user,
            db_password=os.environ.get("PGPASSWORD"),
            psql_bin=args.psql_bin,
            dry_verify_only=args.dry_verify_only,
        )
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
