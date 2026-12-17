"""D6-4 pinned release verification and single-read execution."""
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


ALLOWED_OPS_D6_4 = ("PHASE2C_D6_4_1545_APPLY", "PHASE2C_D6_4_1545_UNDO")
PLAN = "PHA2C_D6_4_1545"
OWNER = "UTT-OWNER-RSA2048-2026"
OWNER_SHA = "1e363f2a17e39fd8d2c637c77db6215cb3d4af83d77daadc1d6abc5a25f6184d"
DBS = {5435: "utt_ai_assistant_staging", 5438: "utt_d64_test_20261217"}
SYSIDS = {5435: PINNED_STAGING_SYSID, 5438: 7719108662472740996}
CONTRACT = {'after': {'bien_the_cau_hoi': '0a19c27b388660037118126164182eaf46cc12564f76382dd2504b977cfd1036',
           'doan_tai_lieu': '81ef3e7ffc05dfed56c5cb746a252db130d918017c1bec413f230165f47c0c76',
           'hoi_dap_nguon': 'c71fd1543e7199539956cbb9ea61e26f248520bc8767b7c2cd20efcec71517c3',
           'kho_hoi_dap': '051a3e6ff9fd6eead4874c4c80ee7d83117a464b021a3ffb25a9467c0293447e',
           'phien_ban_tai_lieu': '4ef9fe61cd7af1511b347b68fd61c8feae980b6b97b87334855c0afcf2ff884c',
           'tai_lieu': '7d1d45b69316001eee8e0ae4990212d01f65c74c7d262615e004379cbd0f82f7',
           'tep_tai_lieu': '99a22587a6073ccd46a6d4556c564d3ee31f90b9a33c3867b634debb7ec2be27',
           'trang_tai_lieu': '050f2a1d1e8b18d01bbded258a4f807ce69900c80aa659da490aacb7a0d86e83'},
 'before': {'bien_the_cau_hoi': '0a19c27b388660037118126164182eaf46cc12564f76382dd2504b977cfd1036',
            'doan_tai_lieu': '37986041688fc887adf0c250c2180c5c9f78a6979a4674b1fe2176461d94b662',
            'hoi_dap_nguon': '8dd11f50b7ec2ab955ba877669c82f87ce975157d0883efd687e4f00cf30be4f',
            'kho_hoi_dap': 'c424aa1bfee12f65051034546dca3c04f8c9f74b9cb054776080052109ef297f',
            'phien_ban_tai_lieu': '25de37709e70f7df4d88b808f023d28b04108449ee75d0f454110f4d305dc5c3',
            'tai_lieu': '3e02f6fc06a410bf2d75d2859490e9076654ea2e764318ccfc4608e51e0c5ee9',
            'tep_tai_lieu': '19d314d6e58bbb3ef45e9b7f6be35e75c8d8ee40a16c14b13201ec12d36f2d3a',
            'trang_tai_lieu': '449d8f997dcba3b312e71e1f06767c2159f5267b72339373b616dbc539a0d000',
            'trich_dan_tin_nhan': 'b7b6334c3486dd95401529424a25f41314b75f2728e47f6dac4539b33fff4df1'},
 'chunks': 100,
 'doc': '8b7dccf5-5681-4ea7-9f60-f1342eea260a',
 'file': {'duong_dan_luu': 'du_lieu/QUYET_DINH_1545_QD_DHCNGTVT.pdf',
          'kich_thuoc_bytes': 486944,
          'loai_tep': 'pdf',
          'ma_bam_sha256': '67836d384c2ba8fc1f767cc0459ae5dffaa2e83af9b769ae0bfaae807ccbd174',
          'ma_tep': '68f4f8d2-4db9-5b75-b51f-5fa3a03217e8',
          'phien_ban_id': '7dcf973b-eca1-5e08-98b9-ea82f86e6a13',
          'ten_tep_goc': 'QUYET_DINH_1545_QD_DHCNGTVT.pdf'},
 'history_count': 18,
 'input_hashes': {'doan_tai_lieu.json': '07824c706bb0249c0a5b366a9b8c077f0354c8046f854f9702701882f2cd4777',
                  'grounding.json': 'a344b6dfacfad32cca741bfc9ae863af5d193e1d04e36d5ccd633c8714c428d0',
                  'pages.json': '1fce698dcbec0bcd9642705d4b6509c01294ffab088e5771f13f833979c066f1'},
 'label': '2025.03.12',
 'links': [{'doan_id': '22b398e5-d680-53e8-9eee-c7e4715c82f1',
            'ma_lien_ket': '2ebe6d4e-3631-5b26-b578-33dadd68883d',
            'phien_ban_id': '7dcf973b-eca1-5e08-98b9-ea82f86e6a13',
            'qa_id': 'be49ddae-1f5d-41cf-a817-ecaf1f50b302',
            'so_hieu_van_ban': '1545/QĐ-ĐHCNGTVT',
            'tai_lieu_id': '8b7dccf5-5681-4ea7-9f60-f1342eea260a',
            'ten_van_ban': 'Quyết định ban hành Quy chế đào tạo từ xa trình độ đại học của Trường Đại học Công '
                           'nghệ Giao thông vận tải'},
           {'doan_id': '9a4184b7-5603-5347-97ac-b53dc498ebc8',
            'ma_lien_ket': 'a0fda813-fc4c-50d0-89f0-86a8eba4ddd1',
            'phien_ban_id': '7dcf973b-eca1-5e08-98b9-ea82f86e6a13',
            'qa_id': 'be49ddae-1f5d-41cf-a817-ecaf1f50b302',
            'so_hieu_van_ban': '1545/QĐ-ĐHCNGTVT',
            'tai_lieu_id': '8b7dccf5-5681-4ea7-9f60-f1342eea260a',
            'ten_van_ban': 'Quyết định ban hành Quy chế đào tạo từ xa trình độ đại học của Trường Đại học Công '
                           'nghệ Giao thông vận tải'},
           {'doan_id': '2abb0f28-9365-5bae-9c40-17ab6c959a69',
            'ma_lien_ket': 'e08599c0-a283-5e04-b955-84716b9a2952',
            'phien_ban_id': '7dcf973b-eca1-5e08-98b9-ea82f86e6a13',
            'qa_id': 'be49ddae-1f5d-41cf-a817-ecaf1f50b302',
            'so_hieu_van_ban': '1545/QĐ-ĐHCNGTVT',
            'tai_lieu_id': '8b7dccf5-5681-4ea7-9f60-f1342eea260a',
            'ten_van_ban': 'Quyết định ban hành Quy chế đào tạo từ xa trình độ đại học của Trường Đại học Công '
                           'nghệ Giao thông vận tải'},
           {'doan_id': 'a2d7f30d-0f53-5b1f-8ca2-a26566887154',
            'ma_lien_ket': 'd54f93af-d200-5405-857e-264cba64f32c',
            'phien_ban_id': '7dcf973b-eca1-5e08-98b9-ea82f86e6a13',
            'qa_id': 'be49ddae-1f5d-41cf-a817-ecaf1f50b302',
            'so_hieu_van_ban': '1545/QĐ-ĐHCNGTVT',
            'tai_lieu_id': '8b7dccf5-5681-4ea7-9f60-f1342eea260a',
            'ten_van_ban': 'Quyết định ban hành Quy chế đào tạo từ xa trình độ đại học của Trường Đại học Công '
                           'nghệ Giao thông vận tải'}],
 'old_chunk': '0e113717-2b9f-451f-a316-dd115be41d8d',
 'old_link': '0f29cb1a-724f-47f9-b134-7bd10633f079',
 'old_version': '2f3e8047-ea3e-46f8-86ef-998a93d9d1d0',
 'pages': 37,
 'qa': 'be49ddae-1f5d-41cf-a817-ecaf1f50b302',
 'rows': {'doan_tai_lieu': '5ee2a945ae8d50b14a800bacbc424079dc6114b92f053f33de12eed02fa90b0a',
          'hoi_dap_nguon': 'a9fc9806bf8720e0da6330289238988a4c80135a980b0fa157d2f2e2c7534560',
          'phien_ban_tai_lieu': '532590195af5cb95aeaf7af6706c9a0f2b2e263f29a84c250eafd6710b9c76b4',
          'tep_tai_lieu': 'b573e2f0c16e0f2456455f3b683a1a7162e95def5cd47c2944024d09b404250a',
          'trang_tai_lieu': '23f125d039e4d1930e074121398dde2b9e4801a10c0c6d1a112748ae592b5413'},
 'version': '7dcf973b-eca1-5e08-98b9-ea82f86e6a13'}
SQL_FILES = {'PHASE2C_D6_4_1545_APPLY': ['7748c0861b3873e5e4a708473c5d9037048b4a8414d6786089c3f9b6184e7a4b', 229244],
 'PHASE2C_D6_4_1545_UNDO': ['b1d19ff26e04c3785f8de99104bf9a7a68c6908a963b07c2943ca5921a9a78de', 8208]}
SCOPE = '44a1f0c4a0b7e8ae524ad67bc0269c09358cc5a20eb8f5399a4371a67df505ee'
PAIRS = 'a9fc9806bf8720e0da6330289238988a4c80135a980b0fa157d2f2e2c7534560'
DELETIONS = 'bc9ced4adad730ed704d60ab03708b76f7de79bb9dec366d18fd268b9b268fca'


def _kiem_tra_tinh_sql_d6_4(data, op):
    if [hashlib.sha256(data).hexdigest(), len(data)] != SQL_FILES[op]:
        raise PermissionError("ABORT_D6_4_SQL_PIN")


def check_manifest(m, raw, op, host, port, db, sysid, user, pub_sha):
    undo = op == ALLOWED_OPS_D6_4[1]
    if host != "127.0.0.1" or user != "utt_migrator" or DBS.get(port) != db or SYSIDS.get(port) != sysid:
        raise PermissionError("D64_TARGET")
    if (port == 5435) != (pub_sha == OWNER_SHA) or (port == 5435) != (m["key_id"] == OWNER):
        raise PermissionError("D64_OWNER")
    if raw != chuan_hoa_manifest_bytes(m) or str(uuid.UUID(m["approval_id"])) != m["approval_id"]:
        raise PermissionError("D64_ENCODING")
    if undo and str(uuid.UUID(m["target_run_id"])) != m["target_run_id"]:
        raise PermissionError("D64_RUN")
    expected = dict(contract=CONTRACT, target_host=host, plan_code=PLAN, script_version="1.0",
                    sql_file_size_bytes=SQL_FILES[op][1], qa8_sha256=SCOPE,
                    pairs21_sha256=None if undo else PAIRS,
                    del_count=4 if undo else None, del_links_sha256=DELETIONS if undo else None,
                    target_run_id=m["target_run_id"] if undo else None)
    if any(m[k] != v for k, v in expected.items()):
        raise PermissionError("D64_CONTRACT")
    issued, expires = m["issued_at_epoch"], m["expires_at_epoch"]
    if not (1 <= expires - issued <= 1800 and issued <= time.time() < expires):
        raise PermissionError("D64_TTL")


def _kiem_tra_tep_vat_ly(duong_dan_tuong_doi: str, expected_sha256: str, expected_bytes: int, repo_root: Path) -> Dict[str, Any]:
    du_lieu_dir = repo_root if repo_root.name == "du_lieu" else (repo_root / "du_lieu")
    abs_path, ly_do_path = giai_ma_va_kiem_tra_duong_dan_tep_goc(
        duong_dan_tuong_doi, thu_muc_goc_du_lieu=du_lieu_dir
    )
    if not abs_path:
        raise FileNotFoundError(f"ABORT_D6_4_PDF_PATH_INVALID: {duong_dan_tuong_doi} ({ly_do_path})")
    sha_thuc, size_thuc = tinh_sha256_va_kich_thuoc_tep(abs_path)
    if size_thuc != expected_bytes or sha_thuc != expected_sha256:
        raise PermissionError(f"ABORT_D6_4_PDF_HASH_OR_SIZE_MISMATCH: {duong_dan_tuong_doi} size={size_thuc} sha={sha_thuc}")
    return {"abs_path": abs_path, "size": size_thuc, "sha256": sha_thuc}


def xac_minh_va_thuc_thi_d6_4(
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
    if expected_op not in ALLOWED_OPS_D6_4:
        raise ValueError(f"ABORT_D6_4_UNSUPPORTED_OP: {expected_op}")
    if repo_root is None:
        repo_root = _BACKEND_DIR.parent

    sql_bytes = Path(sql_path).read_bytes()
    sql_sha = hashlib.sha256(sql_bytes).hexdigest()
    _kiem_tra_tinh_sql_d6_4(sql_bytes, expected_op)

    manifest_raw = Path(manifest_path).read_bytes()
    manifest = json.loads(manifest_raw.decode("utf-8"))
    sig_bytes = Path(sig_path).read_bytes()
    pub_pem_bytes = Path(pubkey_path).read_bytes()
    pub_key, pub_sha256, _ = tinh_pubkey_sha256_tu_pem(pub_pem_bytes)

    canonical = chuan_hoa_manifest_bytes(manifest)
    try:
        pub_key.verify(sig_bytes, canonical, padding.PKCS1v15(), hashes.SHA256())
    except InvalidSignature as exc:
        raise PermissionError("ABORT_D6_4_INVALID_SIGNATURE") from exc

    now_epoch = int(time.time())
    if manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION:
        raise PermissionError("ABORT_D6_4_SCHEMA_VERSION")
    if manifest.get("operation_code") != expected_op:
        raise PermissionError(f"ABORT_D6_4_OP_MISMATCH: {manifest.get('operation_code')} != {expected_op}")
    if manifest.get("target_db") != expected_db or int(manifest.get("target_port") or 0) != expected_port:
        raise PermissionError("ABORT_D6_4_TARGET_MISMATCH")
    if int(manifest.get("target_sysid") or 0) != expected_sysid:
        raise PermissionError(f"ABORT_D6_4_SYSID_MISMATCH: {manifest.get('target_sysid')} != {expected_sysid}")
    if str(manifest.get("sql_file_sha256") or "").lower() != sql_sha:
        raise PermissionError("ABORT_RUNNER_SQL_TAMPER_DETECTED: Manifest sql_file_sha256 != SQL SHA-256")
    if str(manifest.get("pubkey_sha256") or "").lower() != pub_sha256:
        raise PermissionError("ABORT_D6_4_PUBKEY_SHA_MISMATCH")
    if now_epoch > int(manifest.get("expires_at_epoch") or 0):
        raise PermissionError("ABORT_D6_4_MANIFEST_EXPIRED")


    if pub_key.key_size != 2048 or manifest["sql_file_name"] != Path(sql_path).name:
        raise PermissionError("D64_KEY_OR_NAME")
    check_manifest(manifest, manifest_raw, expected_op, expected_host, expected_port, expected_db,
                   expected_sysid, runner_user, pub_sha256)
    if expected_port == 5435:
        repo_root = _BACKEND_DIR.parent
    f = CONTRACT["file"]
    _kiem_tra_tep_vat_ly(f["duong_dan_luu"], f["ma_bam_sha256"], f["kich_thuoc_bytes"], repo_root)

    manifest_sha = hashlib.sha256(manifest_raw).hexdigest()
    sig_sha = hashlib.sha256(sig_bytes).hexdigest()

    if dry_verify_only:
        return {"verified": True, "executed": False, "approval_id": manifest["approval_id"], "script_sha256": sql_sha, "manifest_sha256": manifest_sha, "signature_sha256": sig_sha}

    if not runner_password:
        raise PermissionError("ABORT_D6_4_MISSING_RUNNER_PASSWORD")

    # Pre-check DB sysid & approval_id via psycopg
    with psycopg.connect(host=expected_host, port=expected_port, dbname=expected_db, user=runner_user, password=runner_password) as conn:
        db_sysid = int(conn.execute("SELECT system_identifier FROM pg_control_system()").fetchone()[0])
        if db_sysid != expected_sysid:
            raise PermissionError(f"ABORT_D6_4_LIVE_SYSID_MISMATCH: {db_sysid} != {expected_sysid}")
        row = conn.execute(
            "SELECT r.manifest_sha256, r.signature_sha256, k.pubkey_sha256 "
            "FROM audit_ops.approved_releases r "
            "JOIN audit_ops.approval_public_keys k ON k.key_id = r.key_id "
            "WHERE r.approval_id = %s::uuid AND k.enabled = TRUE AND r.key_id = %s AND r.operation_code = %s AND r.target_run_id IS NOT DISTINCT FROM %s::uuid",
            (manifest["approval_id"], manifest["key_id"], expected_op, manifest["target_run_id"]),
        ).fetchone()
        if not row:
            raise PermissionError("ABORT_D6_4_APPROVAL_NOT_REGISTERED")
        if not (hmac.compare_digest(row[0], manifest_sha) and hmac.compare_digest(row[1], sig_sha) and hmac.compare_digest(row[2], pub_sha256)):
            raise PermissionError("ABORT_D6_4_REGISTERED_HASH_MISMATCH")

    # Single-read stdin execution with psql.exe (0 TOCTOU)
    psql = tim_duong_dan_psql()
    binding_prefix = (
        f"SET utt.approval_id = '{manifest['approval_id']}';\n"
        f"SET utt.runner_verified_script_sha256 = '{sql_sha}';\n"
    ).encode("utf-8")
    env = os.environ.copy()
    env["PGPASSWORD"] = runner_password
    proc = subprocess.run(
        [psql, "-X", "-h", expected_host, "-p", str(expected_port), "-U", runner_user, "-d", expected_db, "-v", "ON_ERROR_STOP=1", "-f", "-"],
        input=binding_prefix + sql_bytes,
        capture_output=True,
        env=env,
        timeout=120,
    )
    stdout = proc.stdout.decode("utf-8", errors="replace")
    stderr = proc.stderr.decode("utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"ABORT_D6_4_PSQL_EXEC_FAILED (exit={proc.returncode}): {stderr}")

    return {"verified": True, "executed": True, "approval_id": manifest["approval_id"], "script_sha256": sql_sha, "manifest_sha256": manifest_sha, "signature_sha256": sig_sha, "stdout": stdout, "stderr": stderr}


def _main() -> int:
    parser = argparse.ArgumentParser(description="Trusted Runner D6-4 (1545)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_ve = sub.add_parser("verify-and-exec")
    p_ve.add_argument("--sql", required=True)
    p_ve.add_argument("--manifest", required=True)
    p_ve.add_argument("--sig", required=True)
    p_ve.add_argument("--pubkey", required=True)
    p_ve.add_argument("--expected-op", required=True, choices=ALLOWED_OPS_D6_4)
    p_ve.add_argument("--host", default="127.0.0.1")
    p_ve.add_argument("--port", type=int, default=5435)
    p_ve.add_argument("--db", default="utt_ai_assistant_staging")
    p_ve.add_argument("--sysid", type=int, default=PINNED_STAGING_SYSID)
    p_ve.add_argument("--user", default="utt_migrator")
    p_ve.add_argument("--repo-root", type=Path, help="Isolated 5438 PDF root")
    p_ve.add_argument("--dry-verify-only", action="store_true")
    args = parser.parse_args()

    res = xac_minh_va_thuc_thi_d6_4(
        sql_path=args.sql, manifest_path=args.manifest, sig_path=args.sig, pubkey_path=args.pubkey,
        expected_op=args.expected_op, expected_host=args.host, expected_port=args.port,
        expected_db=args.db, expected_sysid=args.sysid, runner_user=args.user,
        runner_password=os.environ.get("PGPASSWORD"), dry_verify_only=args.dry_verify_only, repo_root=args.repo_root,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
