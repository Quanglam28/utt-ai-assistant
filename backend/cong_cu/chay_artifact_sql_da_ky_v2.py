"""
Trình ký phát hành Artifact SQL độc lập — Phiên bản V2 (CHỈ DÀNH CHO KÝ NGOẠI TUYẾN).

Thiết kế bảo mật tối giản để Người phê duyệt sử dụng độc lập trên máy/tài khoản riêng:
1. Không ghi đè Runner V1 chính thức (`chay_artifact_sql_da_ky.py`); Runner V1 tiếp tục
   đảm nhiệm `verify-and-exec` khi triển khai.
2. Chỉ sử dụng thư viện chuẩn Python + `cryptography` (RSASSA-PKCS1-v1_5 + SHA-256,
   SubjectPublicKeyInfo PEM + SPKI DER SHA-256) — giữ nguyên 100% định dạng manifest,
   chữ ký `.sig` và SQL đăng ký `approved_releases` tương thích hoàn toàn với Runner V1 & OpenSSL.
3. Không có mã truy cập mạng, không `subprocess`/thực thi lệnh ngoài, không đọc biến môi trường,
   không nhận passphrase qua tham số dòng lệnh và không ghi bất kỳ tệp khóa riêng plaintext nào ra đĩa.
4. Bắt buộc có terminal tương tác an toàn (TTY) để nhập passphrase; tự động DỪNG NGAY nếu
   không có TTY an toàn hoặc nhập sai/thiếu passphrase.
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import sys
import time
import uuid
import warnings
from pathlib import Path
from typing import Any, Dict, Optional

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

MANIFEST_SCHEMA_VERSION = "UTT-RELEASE-MANIFEST-V1"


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


def _kiem_tra_terminal_an_toan() -> None:
    """Từ chối thực thi nếu stdin/stderr không gắn với terminal tương tác thật (TTY)."""
    if (
        sys.stdin is None
        or sys.stdin is not sys.__stdin__
        or not sys.stdin.isatty()
        or sys.stderr is None
        or not sys.stderr.isatty()
    ):
        raise PermissionError(
            "ABORT_UNSAFE_TERMINAL: Không có terminal tương tác an toàn (TTY) để nhập passphrase; từ chối ký."
        )


def _doc_khoa_rieng_trong_ram(private_key_pem_path: Path, allow_unencrypted: bool = False) -> rsa.RSAPrivateKey:
    """
    Đọc khóa riêng RSA-2048 PEM vào RAM. Bắt buộc khóa được mã hóa bằng mật khẩu
    khi chạy ký chính thức (trừ khi bật allow_unencrypted=True trong kiểm thử đơn vị).
    """
    priv_pem_bytes = private_key_pem_path.read_bytes()
    if not priv_pem_bytes.strip():
        raise ValueError(f"Tệp khóa riêng rỗng: {private_key_pem_path}")

    try:
        priv_key = serialization.load_pem_private_key(priv_pem_bytes, password=None)
        if not allow_unencrypted:
            raise PermissionError(
                "ABORT_UNENCRYPTED_PRIVATE_KEY: Khóa riêng PEM không được bảo vệ bằng mật khẩu; từ chối ký chính thức."
            )
    except TypeError:
        _kiem_tra_terminal_an_toan()
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            pw_text = getpass.getpass("Nhập passphrase bảo vệ khóa riêng RSA-2048: ")
        if not pw_text:
            raise PermissionError("ABORT_EMPTY_PASSPHRASE: Passphrase không được để trống.")
        try:
            priv_key = serialization.load_pem_private_key(priv_pem_bytes, password=pw_text.encode("utf-8"))
        except ValueError as exc:
            raise PermissionError("ABORT_INVALID_PASSPHRASE: Sai passphrase hoặc khóa PEM mã hóa không hợp lệ.") from exc
        finally:
            pw_text = ""

    if not isinstance(priv_key, rsa.RSAPrivateKey) or priv_key.key_size < 2048:
        raise ValueError("Khóa riêng phê duyệt bắt buộc là RSA >= 2048 bit.")
    return priv_key


def ky_artifact_sql_v2(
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
    ttl_seconds: int = 1800,
    dba_sql_out_path: Optional[Path] = None,
    allow_unencrypted: bool = False,
) -> Dict[str, Any]:
    """Ký phát hành ngoại tuyến gói Artifact SQL bất biến bằng khóa RSA-2048 PEM mã hóa trong RAM."""
    sql_bytes = sql_path.read_bytes()
    if not sql_bytes:
        raise ValueError(f"Tệp SQL rỗng: {sql_path}")

    if operation_code not in ("PHASE1_APPLY", "PHASE1_UNDO"):
        raise ValueError(f"operation_code không hợp lệ: {operation_code}")
    if operation_code == "PHASE1_APPLY" and not pairs21_sha256:
        raise ValueError("PHASE1_APPLY bắt buộc có pairs21_sha256.")
    if operation_code == "PHASE1_UNDO" and (not target_run_id or del_count is None or not del_links_sha256):
        raise ValueError("PHASE1_UNDO bắt buộc có target_run_id, del_count và del_links_sha256.")

    priv_key = _doc_khoa_rieng_trong_ram(private_key_pem_path, allow_unencrypted=allow_unencrypted)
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
        "pubkey_sha256": pubkey_sha256,
        "dba_registration_sql": dba_sql,
    }


def _build_cli() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Công cụ ký độc lập V2 cho Artifact SQL bằng khóa RSA-2048 PEM mã hóa (không thực thi DB)."
    )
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
    p_sign.add_argument("--ttl-seconds", type=int, default=1800)

    p_pub = sub.add_parser("pubkey-hash", help="Kiểm tra khóa công khai PEM và xuất SPKI DER SHA-256.")
    p_pub.add_argument("--public-key", required=True, type=Path)
    return parser


def main() -> int:
    parser = _build_cli()
    args = parser.parse_args()
    try:
        if args.command == "pubkey-hash":
            _, pub_sha, _ = tinh_pubkey_sha256_tu_pem(args.public_key.read_bytes())
            print(json.dumps({"pubkey_sha256": pub_sha}))
            return 0

        res = ky_artifact_sql_v2(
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
            allow_unencrypted=False,
        )
        print(
            json.dumps(
                {
                    "status": "SIGNED_OK",
                    "approval_id": res["manifest"]["approval_id"],
                    "pubkey_sha256": res["pubkey_sha256"],
                    "sql_file_sha256": res["manifest"]["sql_file_sha256"],
                }
            )
        )
        return 0
    except PermissionError as exc:
        sys.stderr.write(f"[SIGNING_SECURITY_BLOCKED] {exc}\n")
        return 2
    except Exception as exc:
        sys.stderr.write(f"[SIGNING_ERROR] {exc}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
