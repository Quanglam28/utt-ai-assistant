"""
Trình ký phát hành Artifact SQL bất biến và Trình chạy triển khai đáng tin cậy (Trusted Runner).

Thiết kế chuẩn hóa, dễ kiểm toán, KHÔNG tự triển khai mật mã tùy biến:
1. Sử dụng chuẩn mật mã công nghiệp X.509 / PEM SubjectPublicKeyInfo RSA-2048
   (`RSASSA-PKCS1-v1_5` + `SHA-256`, RFC 8017) qua thư viện chuẩn `cryptography`
   (tương thích 1-1 với lệnh kiểm toán độc lập `openssl dgst -sha256 -verify`).
2. Ràng buộc trực tiếp mã băm `sql_file_sha256` và kích thước byte của chính tệp `.sql`
   vào tệp `.manifest.json` đã ký bởi Người phê duyệt độc lập (`Approver`).
3. Chống tuyệt đối lỗ hổng TOCTOU (Time-of-Check to Time-of-Use):
   Đọc tệp `.sql` ĐÚNG MỘT LẦN duy nhất vào bộ nhớ (`sql_bytes`), xác minh chữ ký
   RSA-2048 và `sha256(sql_bytes) == manifest["sql_file_sha256"]` TRƯỚC KHI mở kết nối,
   sau đó truyền trực tiếp `sql_bytes` từ bộ nhớ qua `stdin` vào `psql` (không bao giờ
   để `psql -f` đọc lại đường dẫn tệp trên đĩa).
4. Nếu tệp `.sql` bị sửa đổi dù chỉ 1 byte (kể cả khoảng trắng hoặc chú thích SQL)
   sau khi ký, trình chạy DỪNG NGAY LẬP TỨC với mã thoát != 0 trước khi gọi `psql`
   (0 kết nối DB, 0 DDL, 0 DML).
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

MANIFEST_SCHEMA_VERSION = "UTT-RELEASE-MANIFEST-V1"


def tim_duong_dan_psql(psql_bin: Optional[str] = None) -> str:
    """Tìm tệp thực thi psql chuẩn trên hệ thống."""
    if psql_bin:
        if Path(psql_bin).is_file():
            return psql_bin
        raise FileNotFoundError(f"Không tìm thấy psql tại đường dẫn chỉ định: {psql_bin}")

    found = shutil.which("psql")
    if found:
        return found

    win_pg16 = Path(r"C:\Program Files\PostgreSQL\16\bin\psql.exe")
    if win_pg16.is_file():
        return str(win_pg16)

    raise FileNotFoundError("Không tìm thấy tệp thực thi psql trên hệ thống.")


def tinh_pubkey_sha256_tu_pem(public_key_pem_bytes: bytes) -> tuple[rsa.RSAPublicKey, str, bytes]:
    """Tải khóa công khai RSA từ PEM và trả về (public_key, spki_der_sha256_hex, canonical_pem_bytes)."""
    pub_key = serialization.load_pem_public_key(public_key_pem_bytes)
    if not isinstance(pub_key, rsa.RSAPublicKey):
        raise ValueError("Khóa công khai phê duyệt bắt buộc phải là khóa RSA.")
    if pub_key.key_size < 2048:
        raise ValueError(f"Độ dài khóa RSA ({pub_key.key_size} bit) không đạt chuẩn tối thiểu 2048 bit.")

    spki_der = pub_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    canonical_pem = pub_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return pub_key, hashlib.sha256(spki_der).hexdigest(), canonical_pem


def chuan_hoa_manifest_bytes(manifest_dict: Dict[str, Any]) -> bytes:
    """Chuẩn hóa JSON manifest tất định (sorted keys, compact UTF-8, LF cuối dòng)."""
    return (json.dumps(manifest_dict, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("utf-8")


def tao_sql_dang_ky_approved_release(manifest: Dict[str, Any], manifest_sha256: str, signature_sha256: str) -> str:
    """
    Sinh câu lệnh SQL dành riêng cho kênh Người phê duyệt / DBA độc lập (`utt_audit_owner`)
    để ghim bản phát hành đã duyệt vào bảng chỉ-đọc `audit_ops.approved_releases`.
    KHÔNG chứa bất kỳ khóa bí mật hay chữ ký thô nào.
    """
    def _sql_str_or_null(val: Optional[str]) -> str:
        if val is None:
            return "NULL"
        safe = str(val).replace("'", "''")
        return f"'{safe}'"

    def _sql_uuid_or_null(val: Optional[str]) -> str:
        if val is None:
            return "NULL"
        safe = str(uuid.UUID(str(val)))
        return f"'{safe}'::uuid"

    def _sql_int_or_null(val: Optional[int]) -> str:
        if val is None:
            return "NULL"
        return str(int(val))

    return (
        "-- Thực thi độc lập bởi DBA / utt_audit_owner (utt_migrator KHÔNG có quyền ghi bảng này):\n"
        "BEGIN;\n"
        "SET LOCAL ROLE utt_audit_owner;\n"
        "INSERT INTO audit_ops.approved_releases (\n"
        "    approval_id, key_id, operation_code, plan_code,\n"
        "    target_database, system_identifier, server_port, script_version,\n"
        "    expected_script_sha256, sql_file_size_bytes,\n"
        "    qa8_sha256, pairs21_sha256, target_run_id, expected_del_count, del_links_sha256,\n"
        "    manifest_sha256, signature_sha256, issued_at_epoch, expires_at_epoch, registered_by\n"
        ") VALUES (\n"
        f"    {_sql_uuid_or_null(manifest['approval_id'])},\n"
        f"    {_sql_str_or_null(manifest['key_id'])},\n"
        f"    {_sql_str_or_null(manifest['operation_code'])},\n"
        f"    {_sql_str_or_null(manifest['plan_code'])},\n"
        f"    {_sql_str_or_null(manifest['target_db'])},\n"
        f"    {int(manifest['target_sysid'])},\n"
        f"    {int(manifest['target_port'])},\n"
        f"    {_sql_str_or_null(manifest['script_version'])},\n"
        f"    {_sql_str_or_null(manifest['sql_file_sha256'])},\n"
        f"    {int(manifest['sql_file_size_bytes'])},\n"
        f"    {_sql_str_or_null(manifest['qa8_sha256'])},\n"
        f"    {_sql_str_or_null(manifest.get('pairs21_sha256'))},\n"
        f"    {_sql_uuid_or_null(manifest.get('target_run_id'))},\n"
        f"    {_sql_int_or_null(manifest.get('del_count'))},\n"
        f"    {_sql_str_or_null(manifest.get('del_links_sha256'))},\n"
        f"    '{manifest_sha256}',\n"
        f"    '{signature_sha256}',\n"
        f"    {int(manifest['issued_at_epoch'])},\n"
        f"    {int(manifest['expires_at_epoch'])},\n"
        "    current_user\n"
        ");\n"
        "RESET ROLE;\n"
        "COMMIT;\n"
    )


def ky_artifact_sql(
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
    pairs21_sha256: Optional[str] = None,
    target_run_id: Optional[str] = None,
    del_count: Optional[int] = None,
    del_links_sha256: Optional[str] = None,
    approval_id: Optional[str] = None,
    iat_epoch: Optional[int] = None,
    ttl_seconds: int = 900,
    dba_sql_out_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Ký phát hành ngoại tuyến gói Artifact SQL bất biến bằng chuẩn PEM RSA-2048 + SHA-256."""
    sql_bytes = sql_path.read_bytes()
    if not sql_bytes:
        raise ValueError(f"Tệp SQL rỗng: {sql_path}")

    priv_key = serialization.load_pem_private_key(private_key_pem_path.read_bytes(), password=None)
    if not isinstance(priv_key, rsa.RSAPrivateKey) or priv_key.key_size < 2048:
        raise ValueError("Khóa riêng phê duyệt bắt buộc là RSA >= 2048 bit.")

    pub_pem = priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    _, pubkey_sha256, _ = tinh_pubkey_sha256_tu_pem(pub_pem)

    if operation_code not in ("PHASE1_APPLY", "PHASE1_UNDO"):
        raise ValueError(f"operation_code không hợp lệ: {operation_code}")

    if operation_code == "PHASE1_APPLY" and not pairs21_sha256:
        raise ValueError("PHASE1_APPLY bắt buộc có pairs21_sha256.")
    if operation_code == "PHASE1_UNDO" and (not target_run_id or del_count is None or not del_links_sha256):
        raise ValueError("PHASE1_UNDO bắt buộc có target_run_id, del_count và del_links_sha256.")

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
        "pairs21_sha256": pairs21_sha256.lower() if pairs21_sha256 else None,
        "target_run_id": str(uuid.UUID(target_run_id)) if target_run_id else None,
        "del_count": int(del_count) if del_count is not None else None,
        "del_links_sha256": del_links_sha256.lower() if del_links_sha256 else None,
        "issued_at_epoch": now_ep,
        "expires_at_epoch": exp_ep,
    }

    manifest_bytes = chuan_hoa_manifest_bytes(manifest_dict)
    signature_bytes = priv_key.sign(manifest_bytes, padding.PKCS1v15(), hashes.SHA256())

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


def xac_minh_va_chay_artifact_sql(
    *,
    sql_path: Path,
    manifest_path: Path,
    sig_path: Path,
    public_key_pem_path: Path,
    expected_pubkey_sha256: Optional[str] = None,
    execution_target: str = "STAGING_5435_APPROVED",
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
    """
    Xác minh chữ ký RSA-2048 chuẩn PEM trên manifest VÀ mã băm SHA-256 của chính byte tệp SQL
    trong bộ nhớ trước khi gọi psql qua stdin (0 TOCTOU).
    """
    # 1. Đọc tệp SQL đúng 1 lần duy nhất vào bộ nhớ để loại bỏ hoàn toàn lỗ hổng TOCTOU
    sql_bytes = sql_path.read_bytes()
    actual_sql_sha256 = hashlib.sha256(sql_bytes).hexdigest()
    actual_sql_size = len(sql_bytes)

    manifest_bytes = manifest_path.read_bytes()
    sig_bytes = sig_path.read_bytes()
    pub_key, pubkey_sha256, _ = tinh_pubkey_sha256_tu_pem(public_key_pem_path.read_bytes())

    if expected_pubkey_sha256 and not hmac.compare_digest(pubkey_sha256, expected_pubkey_sha256.lower()):
        raise PermissionError(
            f"ABORT_RUNNER_PUBKEY_PIN_MISMATCH: Khóa công khai {pubkey_sha256} khác khóa đã ghim {expected_pubkey_sha256}!"
        )

    # 2. Xác minh chữ ký số chuẩn RSASSA-PKCS1-v1_5 + SHA-256 trên nguyên văn manifest_bytes TRƯỚC khi parse JSON
    try:
        pub_key.verify(sig_bytes, manifest_bytes, padding.PKCS1v15(), hashes.SHA256())
    except InvalidSignature as exc:
        raise PermissionError(
            "ABORT_RUNNER_INVALID_SIGNATURE: Chữ ký RSA-2048 trên manifest không hợp lệ hoặc manifest đã bị sửa!"
        ) from exc

    manifest = json.loads(manifest_bytes.decode("utf-8"))
    if manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION:
        raise PermissionError(f"ABORT_RUNNER_MANIFEST_SCHEMA: schema_version không hợp lệ: {manifest.get('schema_version')}")

    if not hmac.compare_digest(pubkey_sha256, str(manifest.get("approver_pubkey_sha256", "")).lower()):
        raise PermissionError("ABORT_RUNNER_MANIFEST_KEY_MISMATCH: approver_pubkey_sha256 trong manifest không khớp khóa PEM!")

    # 3. KIỂM TRA TOÀN VẸN CHÍNH TỆP SQL ĐANG THỰC THI (PHÁT HIỆN DÙ CHỈ SỬA 1 BYTE!)
    expected_sql_sha256 = str(manifest.get("sql_file_sha256", "")).lower()
    expected_sql_size = int(manifest.get("sql_file_size_bytes", -1))

    if not hmac.compare_digest(actual_sql_sha256, expected_sql_sha256) or actual_sql_size != expected_sql_size:
        raise PermissionError(
            "ABORT_RUNNER_SQL_TAMPER_DETECTED: Tệp SQL đã bị thay đổi sau khi ký! "
            f"expected_sha256={expected_sql_sha256} (size={expected_sql_size}), "
            f"actual_sha256={actual_sql_sha256} (size={actual_sql_size}). "
            "DỪNG NGAY TRƯỚC KHI MỞ KẾT NỐI POSTGRESQL (0 DDL / 0 DML)!"
        )

    # 4. Kiểm tra cửa sổ thời gian hiệu lực của chứng chỉ phát hành
    now_ep = int(time.time()) if now_epoch_override is None else int(now_epoch_override)
    iat_ep = int(manifest["issued_at_epoch"])
    exp_ep = int(manifest["expires_at_epoch"])
    if exp_ep <= iat_ep or now_ep > exp_ep or iat_ep > (now_ep + 300):
        raise PermissionError(
            f"ABORT_RUNNER_EXPIRED_MANIFEST: Thời hạn manifest [{iat_ep}..{exp_ep}] không hợp lệ tại epoch {now_ep}!"
        )

    target_port = int(db_port if db_port is not None else manifest["target_port"])
    target_db = str(db_name if db_name is not None else manifest["target_db"])
    if target_port != int(manifest["target_port"]) or target_db != str(manifest["target_db"]):
        raise PermissionError(
            f"ABORT_RUNNER_TARGET_MISMATCH: Đích kết nối ({target_db}:{target_port}) "
            f"khác đích đã ký trong manifest ({manifest['target_db']}:{manifest['target_port']})!"
        )

    approval_id = str(uuid.UUID(str(manifest["approval_id"])))
    op_code = str(manifest["operation_code"])

    if dry_verify_only:
        return {
            "verified": True,
            "executed": False,
            "approval_id": approval_id,
            "sql_file_sha256": actual_sql_sha256,
            "sql_file_size_bytes": actual_sql_size,
        }

    # 5. Truyền trực tiếp sql_bytes đã xác minh qua stdin vào psql (0 đọc lại tệp trên đĩa -> 0 TOCTOU!)
    psql_exe = tim_duong_dan_psql(psql_bin)
    pg_opts = [
        f"-c utt.execution_target={execution_target}",
        f"-c utt.approval_id={approval_id}",
        f"-c utt.runner_verified_script_sha256={actual_sql_sha256}",
    ]
    if op_code == "PHASE1_UNDO":
        undo_target = str(uuid.UUID(str(run_id or manifest["target_run_id"])))
        pg_opts.append(f"-c utt.undo_run_id={undo_target}")
    elif run_id:
        pg_opts.append(f"-c utt.run_id={uuid.UUID(str(run_id))}")

    env = os.environ.copy()
    existing_pgopts = env.get("PGOPTIONS", "").strip()
    env["PGOPTIONS"] = (existing_pgopts + " " + " ".join(pg_opts)).strip()
    if db_password is not None:
        env["PGPASSWORD"] = db_password

    cmd = [
        psql_exe,
        "-X",
        "-v",
        "ON_ERROR_STOP=1",
        "-h",
        db_host,
        "-p",
        str(target_port),
        "-U",
        db_user,
        "-d",
        target_db,
    ]
    proc = subprocess.run(
        cmd,
        input=sql_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        check=False,
    )
    stdout_txt = proc.stdout.decode("utf-8", errors="replace")
    stderr_txt = proc.stderr.decode("utf-8", errors="replace")

    if proc.returncode != 0:
        raise RuntimeError(
            f"PSQL_EXECUTION_ABORTED (exit={proc.returncode}):\nSTDOUT:\n{stdout_txt}\nSTDERR:\n{stderr_txt}"
        )

    return {
        "verified": True,
        "executed": True,
        "returncode": proc.returncode,
        "approval_id": approval_id,
        "sql_file_sha256": actual_sql_sha256,
        "sql_file_size_bytes": actual_sql_size,
        "stdout": stdout_txt,
        "stderr": stderr_txt,
    }


def _build_cli() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Ký và thực thi an toàn Artifact SQL đã ký chuẩn PEM RSA-2048.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_sign = sub.add_parser("sign", help="Ký ngoại tuyến tệp SQL và xuất manifest.json + manifest.sig chuẩn RSA-2048.")
    p_sign.add_argument("--sql", required=True, type=Path)
    p_sign.add_argument("--private-key", required=True, type=Path)
    p_sign.add_argument("--manifest-out", required=True, type=Path)
    p_sign.add_argument("--sig-out", required=True, type=Path)
    p_sign.add_argument("--dba-sql-out", type=Path, default=None)
    p_sign.add_argument("--key-id", required=True)
    p_sign.add_argument("--op", required=True, choices=["PHASE1_APPLY", "PHASE1_UNDO"])
    p_sign.add_argument("--plan-code", default="PHASE1_1710_LINKS")
    p_sign.add_argument("--target-db", default="utt_ai_assistant_staging")
    p_sign.add_argument("--target-sysid", required=True, type=int)
    p_sign.add_argument("--target-port", default=5435, type=int)
    p_sign.add_argument("--script-version", required=True)
    p_sign.add_argument("--qa8-sha256", required=True)
    p_sign.add_argument("--pairs21-sha256", default=None)
    p_sign.add_argument("--target-run-id", default=None)
    p_sign.add_argument("--del-count", type=int, default=None)
    p_sign.add_argument("--del-links-sha256", default=None)
    p_sign.add_argument("--approval-id", default=None)
    p_sign.add_argument("--ttl-seconds", type=int, default=900)

    p_exec = sub.add_parser("verify-and-exec", help="Xác minh chữ ký + SHA-256 tệp SQL trước khi truyền qua stdin tới psql.")
    p_exec.add_argument("--sql", required=True, type=Path)
    p_exec.add_argument("--manifest", required=True, type=Path)
    p_exec.add_argument("--sig", required=True, type=Path)
    p_exec.add_argument("--public-key", required=True, type=Path)
    p_exec.add_argument("--expected-pubkey-sha256", default=None)
    p_exec.add_argument("--execution-target", default="STAGING_5435_APPROVED")
    p_exec.add_argument("--run-id", default=None)
    p_exec.add_argument("--db-host", default="127.0.0.1")
    p_exec.add_argument("--db-port", type=int, default=None)
    p_exec.add_argument("--db-name", default=None)
    p_exec.add_argument("--db-user", default="utt_migrator")
    p_exec.add_argument("--psql-bin", default=None)
    p_exec.add_argument("--dry-verify-only", action="store_true")

    return parser


def main() -> int:
    parser = _build_cli()
    args = parser.parse_args()
    try:
        if args.command == "sign":
            res = ky_artifact_sql(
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
                pairs21_sha256=args.pairs21_sha256,
                target_run_id=args.target_run_id,
                del_count=args.del_count,
                del_links_sha256=args.del_links_sha256,
                approval_id=args.approval_id,
                ttl_seconds=args.ttl_seconds,
            )
            print(json.dumps({"status": "SIGNED_OK", "approval_id": res["manifest"]["approval_id"], "sql_file_sha256": res["manifest"]["sql_file_sha256"]}))
            return 0

        res = xac_minh_va_chay_artifact_sql(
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
            psql_bin=args.psql_bin,
            dry_verify_only=args.dry_verify_only,
        )
        print(json.dumps({"status": "VERIFIED_OK", "executed": res["executed"], "approval_id": res["approval_id"], "sql_file_sha256": res["sql_file_sha256"]}))
        return 0
    except PermissionError as exc:
        sys.stderr.write(f"[SECURITY_GATE_BLOCKED] {exc}\n")
        return 2
    except Exception as exc:
        sys.stderr.write(f"[EXECUTION_ERROR] {exc}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
