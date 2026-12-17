"""
Trusted Runner D6-3: Ký offline (RSA-2048 encrypted PEM trong bộ nhớ) và xác minh/thực thi
công cụ triển khai 6868/QĐ-ĐHCNGTVT & 6500/QĐ-ĐHCNGTVT cho PHA 2C-D6-3 (0 TOCTOU single-read stdin to psql).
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

PINNED_TAI_LIEU_6868_UUID = "d562c6be-a1d9-5f56-a1c4-9ee386c5b41d"
PINNED_PHIEN_BAN_6868_UUID = "e9631005-8585-58a6-80c0-775ff9d69efc"
PINNED_TEP_6868_UUID = "3f8a7901-8b09-56e2-8131-59b6c852bed8"
PINNED_PDF_6868_SHA256 = "95210c27be75be39c5c1f0144f48bd3d5b23580148e0bfeb53ec1e7a8f1ec56d"
PINNED_PDF_6868_BYTES = 1392112
PINNED_PDF_6868_REL_PATH = "du_lieu/QUYET_DINH_6868_QD_DHCNGTVT.pdf"

PINNED_TAI_LIEU_6500_UUID = "d90c061c-f85c-50c1-a630-dc39d617ac76"
PINNED_PHIEN_BAN_6500_UUID = "4281d763-6817-5907-893b-a6e3608b9144"
PINNED_TEP_6500_UUID = "f32741e8-0a7a-5860-ab51-5eafe86fddd1"
PINNED_PDF_6500_SHA256 = "9342386d7471b3426362d5d54111ce48520698385a0705df4531756c2e5b0973"
PINNED_PDF_6500_BYTES = 1505602
PINNED_PDF_6500_REL_PATH = "du_lieu/QUYET_DINH_6500_QD_DHCNGTVT.pdf"

PINNED_QA3_SCOPE_SHA256 = "415ea2ad44f1e121116d903062109426c0af97a10516fe7c014e4d124f98d9d0"
PINNED_PAIRS8_SHA256 = "a1c9ae2c4625826dc8186664e8cf567dae9a633fe9ad9cc45286992da0015564"
PINNED_DEL_LINKS8_SHA256 = "4d50d8756fefbf76a830df13f3a4669a8eae88746256b59b07d8094492e83ba0"
PINNED_OLD_1892_LINKS3_SHA256 = "9190cf87a8b691dbd1178fe48c7940cfac06e2ded52703342f12445b84d3468a"

PINNED_TARGET_3QA = ('91c5966c-d103-4389-9cf4-996017987b56', 'a0792008-2b51-4ae5-a255-065cfc686402', 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4')
PINNED_OLD_1892_LINKS = ('3e077622-d9c1-4d07-a408-4f34b6394c9c', '9ecfd854-19f1-4caa-98bb-065a536b7c30', 'd99f2fe9-a9c1-40ff-9473-5fd30f2b37d0')
ALLOWED_OPS_D6_3 = ("PHASE2C_D6_3_6868_6500_APPLY", "PHASE2C_D6_3_6868_6500_UNDO")


def _doc_passphrase_tu_terminal() -> bytes:
    if not sys.stdin.isatty():
        raise PermissionError("ABORT_INTERACTIVE_REQUIRED: Yêu cầu terminal tương tác để nhập passphrase!")
    secret = getpass.getpass("Nhap passphrase khoa rieng RSA-2048 (an ky tu): ")
    if not secret:
        raise ValueError("ABORT_EMPTY_PASSPHRASE: Khong chap nhan passphrase rong.")
    return secret.encode("utf-8")


def _kiem_tra_tinh_sql_d6_3(sql_bytes: bytes, operation_code: str) -> None:
    if not sql_bytes:
        raise PermissionError("ABORT_D6_3_EMPTY_SQL")
    txt = sql_bytes.decode("utf-8")
    for forbidden_pat in (
        r"\bDROP\s+(?:TABLE|SCHEMA|FUNCTION|TRIGGER)\b",
        r"\bTRUNCATE\b",
        r"\bALTER\s+(?:ROLE|USER|SYSTEM|DATABASE)\b",
        r"\bCOPY\b",
    ):
        if re.search(forbidden_pat, txt, flags=re.IGNORECASE):
            raise PermissionError(f"ABORT_D6_3_FORBIDDEN_SQL_PATTERN: {forbidden_pat}")
    if operation_code == "PHASE2C_D6_3_6868_6500_APPLY":
        for req in (
            PINNED_TAI_LIEU_6868_UUID, PINNED_PHIEN_BAN_6868_UUID, PINNED_TEP_6868_UUID,
            PINNED_PDF_6868_SHA256, PINNED_PDF_6868_REL_PATH,
            PINNED_TAI_LIEU_6500_UUID, PINNED_PHIEN_BAN_6500_UUID, PINNED_TEP_6500_UUID,
            PINNED_PDF_6500_SHA256, PINNED_PDF_6500_REL_PATH,
            *PINNED_TARGET_3QA, *PINNED_OLD_1892_LINKS,
        ):
            if req not in txt:
                raise PermissionError(f"ABORT_D6_3_APPLY_MISSING_PINNED_ID: {req}")
    elif operation_code == "PHASE2C_D6_3_6868_6500_UNDO":
        if "audit_before_image_qa_v2" not in txt or "audit_before_image_links" not in txt:
            raise PermissionError("ABORT_D6_3_UNDO_MISSING_BEFORE_IMAGE")


def _kiem_tra_tep_vat_ly(duong_dan_tuong_doi: str, expected_sha256: str, expected_bytes: int, repo_root: Path) -> Dict[str, Any]:
    du_lieu_dir = repo_root if repo_root.name == "du_lieu" else (repo_root / "du_lieu")
    abs_path, ly_do_path = giai_ma_va_kiem_tra_duong_dan_tep_goc(
        duong_dan_tuong_doi, thu_muc_goc_du_lieu=du_lieu_dir
    )
    if not abs_path:
        raise FileNotFoundError(f"ABORT_D6_3_PDF_PATH_INVALID: {duong_dan_tuong_doi} ({ly_do_path})")
    sha_thuc, size_thuc = tinh_sha256_va_kich_thuoc_tep(abs_path)
    if size_thuc != expected_bytes or sha_thuc != expected_sha256:
        raise PermissionError(f"ABORT_D6_3_PDF_HASH_OR_SIZE_MISMATCH: {duong_dan_tuong_doi} size={size_thuc} sha={sha_thuc}")
    return {"abs_path": abs_path, "size": size_thuc, "sha256": sha_thuc}


def xac_minh_va_thuc_thi_d6_3(
    *,
    sql_path: str,
    manifest_path: str,
    sig_path: str,
    pubkey_path: str,
    expected_op: str,
    expected_host: str = "127.0.0.1",
    expected_port: int = 5435,
    expected_db: str = "utt_ai_assistant_staging",
    expected_sysid: int = PINNED_STAGING_SYSID,
    runner_user: str = "utt_migrator",
    runner_password: Optional[str] = None,
    repo_root: Optional[Path] = None,
    dry_verify_only: bool = False,
) -> Dict[str, Any]:
    if expected_op not in ALLOWED_OPS_D6_3:
        raise ValueError(f"ABORT_D6_3_UNSUPPORTED_OP: {expected_op}")
    if repo_root is None:
        repo_root = _BACKEND_DIR.parent

    sql_bytes = Path(sql_path).read_bytes()
    sql_sha = hashlib.sha256(sql_bytes).hexdigest()
    _kiem_tra_tinh_sql_d6_3(sql_bytes, expected_op)

    manifest_raw = Path(manifest_path).read_bytes()
    manifest = json.loads(manifest_raw.decode("utf-8"))
    sig_bytes = Path(sig_path).read_bytes()
    pub_pem_bytes = Path(pubkey_path).read_bytes()
    pub_key, pub_sha256, _ = tinh_pubkey_sha256_tu_pem(pub_pem_bytes)

    canonical = chuan_hoa_manifest_bytes(manifest)
    try:
        pub_key.verify(sig_bytes, canonical, padding.PKCS1v15(), hashes.SHA256())
    except InvalidSignature as exc:
        raise PermissionError("ABORT_D6_3_INVALID_SIGNATURE") from exc

    now_epoch = int(time.time())
    if manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION:
        raise PermissionError("ABORT_D6_3_SCHEMA_VERSION")
    if manifest.get("operation_code") != expected_op:
        raise PermissionError(f"ABORT_D6_3_OP_MISMATCH: {manifest.get('operation_code')} != {expected_op}")
    if manifest.get("target_db") != expected_db or int(manifest.get("target_port") or 0) != expected_port:
        raise PermissionError("ABORT_D6_3_TARGET_MISMATCH")
    if int(manifest.get("target_sysid") or 0) != expected_sysid:
        raise PermissionError(f"ABORT_D6_3_SYSID_MISMATCH: {manifest.get('target_sysid')} != {expected_sysid}")
    if str(manifest.get("sql_file_sha256") or "").lower() != sql_sha:
        raise PermissionError("ABORT_RUNNER_SQL_TAMPER_DETECTED: Manifest sql_file_sha256 != SQL SHA-256")
    if str(manifest.get("pubkey_sha256") or "").lower() != pub_sha256:
        raise PermissionError("ABORT_D6_3_PUBKEY_SHA_MISMATCH")
    if now_epoch > int(manifest.get("expires_at_epoch") or 0):
        raise PermissionError("ABORT_D6_3_MANIFEST_EXPIRED")

    if expected_op == "PHASE2C_D6_3_6868_6500_APPLY":
        if str(manifest.get("qa8_sha256") or "").lower() != PINNED_QA3_SCOPE_SHA256:
            raise PermissionError("ABORT_D6_3_QA3_SCOPE_SHA_MISMATCH")
        if str(manifest.get("pairs21_sha256") or "").lower() != PINNED_PAIRS8_SHA256:
            raise PermissionError("ABORT_D6_3_PAIRS8_SHA_MISMATCH")
        _kiem_tra_tep_vat_ly(PINNED_PDF_6868_REL_PATH, PINNED_PDF_6868_SHA256, PINNED_PDF_6868_BYTES, repo_root)
        _kiem_tra_tep_vat_ly(PINNED_PDF_6500_REL_PATH, PINNED_PDF_6500_SHA256, PINNED_PDF_6500_BYTES, repo_root)
    else:
        if int(manifest.get("del_count") or 0) != 8 or str(manifest.get("del_links_sha256") or "").lower() != PINNED_DEL_LINKS8_SHA256:
            raise PermissionError("ABORT_D6_3_UNDO_SCOPE_MISMATCH")

    manifest_sha = hashlib.sha256(manifest_raw).hexdigest()
    sig_sha = hashlib.sha256(sig_bytes).hexdigest()

    if dry_verify_only:
        return {"verified": True, "executed": False, "approval_id": manifest["approval_id"], "script_sha256": sql_sha, "manifest_sha256": manifest_sha, "signature_sha256": sig_sha}

    if not runner_password:
        raise PermissionError("ABORT_D6_3_MISSING_RUNNER_PASSWORD")

    # Pre-check DB sysid & approval_id via psycopg
    with psycopg.connect(host=expected_host, port=expected_port, dbname=expected_db, user=runner_user, password=runner_password) as conn:
        db_sysid = int(conn.execute("SELECT system_identifier FROM pg_control_system()").fetchone()[0])
        if db_sysid != expected_sysid:
            raise PermissionError(f"ABORT_D6_3_LIVE_SYSID_MISMATCH: {db_sysid} != {expected_sysid}")
        row = conn.execute(
            "SELECT r.manifest_sha256, r.signature_sha256, k.pubkey_sha256 "
            "FROM audit_ops.approved_releases r "
            "JOIN audit_ops.approval_public_keys k ON k.key_id = r.key_id "
            "WHERE r.approval_id = %s::uuid AND k.enabled = TRUE",
            (manifest["approval_id"],),
        ).fetchone()
        if not row:
            raise PermissionError("ABORT_D6_3_APPROVAL_NOT_REGISTERED")
        if not (hmac.compare_digest(row[0], manifest_sha) and hmac.compare_digest(row[1], sig_sha) and hmac.compare_digest(row[2], pub_sha256)):
            raise PermissionError("ABORT_D6_3_REGISTERED_HASH_MISMATCH")

    # Single-read stdin execution with psql.exe (0 TOCTOU)
    psql = tim_duong_dan_psql()
    binding_prefix = (
        f"SET utt.approval_id = '{manifest['approval_id']}';\n"
        f"SET utt.runner_verified_script_sha256 = '{sql_sha}';\n"
    ).encode("utf-8")
    env = os.environ.copy()
    env["PGPASSWORD"] = runner_password
    proc = subprocess.run(
        [psql, "-h", expected_host, "-p", str(expected_port), "-U", runner_user, "-d", expected_db, "-v", "ON_ERROR_STOP=1", "-f", "-"],
        input=binding_prefix + sql_bytes,
        capture_output=True,
        env=env,
        timeout=120,
    )
    stdout = proc.stdout.decode("utf-8", errors="replace")
    stderr = proc.stderr.decode("utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"ABORT_D6_3_PSQL_EXEC_FAILED (exit={proc.returncode}): {stderr}")

    return {"verified": True, "executed": True, "approval_id": manifest["approval_id"], "script_sha256": sql_sha, "manifest_sha256": manifest_sha, "signature_sha256": sig_sha, "stdout": stdout, "stderr": stderr}


def _main() -> int:
    parser = argparse.ArgumentParser(description="Trusted Runner D6-3 (6868 & 6500)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_ve = sub.add_parser("verify-and-exec")
    p_ve.add_argument("--sql", required=True)
    p_ve.add_argument("--manifest", required=True)
    p_ve.add_argument("--sig", required=True)
    p_ve.add_argument("--pubkey", required=True)
    p_ve.add_argument("--expected-op", required=True, choices=ALLOWED_OPS_D6_3)
    p_ve.add_argument("--host", default="127.0.0.1")
    p_ve.add_argument("--port", type=int, default=5435)
    p_ve.add_argument("--db", default="utt_ai_assistant_staging")
    p_ve.add_argument("--sysid", type=int, default=PINNED_STAGING_SYSID)
    p_ve.add_argument("--user", default="utt_migrator")
    p_ve.add_argument("--dry-verify-only", action="store_true")
    args = parser.parse_args()

    res = xac_minh_va_thuc_thi_d6_3(
        sql_path=args.sql, manifest_path=args.manifest, sig_path=args.sig, pubkey_path=args.pubkey,
        expected_op=args.expected_op, expected_host=args.host, expected_port=args.port,
        expected_db=args.db, expected_sysid=args.sysid, runner_user=args.user,
        runner_password=os.environ.get("PGPASSWORD"), dry_verify_only=args.dry_verify_only,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
