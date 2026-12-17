"""Offline D6-3 RSA signer. No database connection or SQL execution."""
import argparse
import getpass
import hashlib
import json
import re
import sys
import time
import uuid
import warnings
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cong_cu import chay_artifact_sql_p2c_d6_3 as runner


APPLY, UNDO = runner.ALLOWED_OPS_D6_3
SQL_HASH = {
    APPLY: "d392f9b573974d4f0f2d49f3daa43cf6b426daa5de51a9c2ceccddb1857eeaf2",
    UNDO: "f6e087fde20c55b84b1ef96e7dedd801af8a8f1a90874393581562286739aa23",
}
TARGETS = {5435: 7714358299993459420, 5438: 7719108662472740996}
OWNER = "UTT-OWNER-RSA2048-2026"
OWNER_SHA = "1e363f2a17e39fd8d2c637c77db6215cb3d4af83d77daadc1d6abc5a25f6184d"


def arguments():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sign = parser.add_subparsers(required=True).add_parser("sign", allow_abbrev=False)
    for name in ("sql", "private-key", "manifest-out", "sig-out", "dba-sql-out"):
        sign.add_argument("--" + name, type=Path, required=True)
    sign.add_argument("--key-id", required=True)
    sign.add_argument("--op", choices=SQL_HASH, required=True)
    sign.add_argument("--plan-code", default="PHA2C_D6_3_6868_6500")
    sign.add_argument("--target-db", default="utt_ai_assistant_staging",
                      choices=["utt_ai_assistant_staging"])
    sign.add_argument("--target-sysid", type=int, required=True)
    sign.add_argument("--target-port", type=int, default=5435, choices=TARGETS)
    sign.add_argument("--script-version", required=True)
    sign.add_argument("--ttl-seconds", type=int, default=1800)
    sign.add_argument("--target-run-id", type=uuid.UUID)
    sign.add_argument("--overwrite", action="store_true")
    a = parser.parse_args()
    if (a.op == UNDO) != (a.target_run_id is not None):
        parser.error("--target-run-id bắt buộc và chỉ hợp lệ cho UNDO")
    if TARGETS[a.target_port] != a.target_sysid:
        parser.error("Sai cặp port/sysid")
    if not 0 < a.ttl_seconds <= 1800:
        parser.error("TTL phải từ 1 đến 1800 giây")
    if (a.target_port == 5435) != (a.key_id == OWNER):
        parser.error("Sai key-id cho môi trường đích")
    for value in (a.key_id, a.plan_code, a.script_version):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", value):
            parser.error("Mã khóa, kế hoạch hoặc phiên bản không hợp lệ")
    return a


def load_key(path):
    # Không cho getpass chuyển sang chế độ nhập hiện rõ.
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        password = getpass.getpass("Mật khẩu khóa RSA: ").encode("utf-8")
    if not password:
        raise ValueError("Mật khẩu trống")
    try:
        key = serialization.load_pem_private_key(path.read_bytes(), password=password)
    except (TypeError, ValueError):
        raise ValueError("Cần khóa PEM mã hóa và mật khẩu hợp lệ") from None
    if not isinstance(key, rsa.RSAPrivateKey) or key.key_size != 2048:
        raise ValueError("Cần khóa RSA-2048")
    return key


def sign(a):
    outputs = (a.manifest_out, a.sig_out, a.dba_sql_out)
    paths = [*outputs, a.sql, a.private_key]
    if len({p.resolve() for p in paths}) != len(paths):
        raise ValueError("Đường dẫn trùng nhau")
    for path in outputs:
        if path.is_symlink() or (path.exists() and (
                not a.overwrite or not path.is_file() or path.stat().st_nlink != 1)):
            raise FileExistsError(f"Từ chối ghi đè {path}")

    sql = a.sql.read_bytes()
    digest = hashlib.sha256(sql).hexdigest()
    if digest != SQL_HASH[a.op]:
        raise ValueError("SHA-256 SQL khác artifact đã khóa")
    runner._kiem_tra_tinh_sql_d6_3(sql, a.op)
    key = load_key(a.private_key)
    pem = key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    _, fingerprint, _ = runner.tinh_pubkey_sha256_tu_pem(pem)
    if (a.target_port == 5435) != (fingerprint == OWNER_SHA):
        raise ValueError("Khóa công khai không phù hợp môi trường đích")

    now = int(time.time())
    undo = a.op == UNDO
    manifest = {
        "schema_version": runner.MANIFEST_SCHEMA_VERSION,
        "approval_id": str(uuid.uuid4()),
        "key_id": a.key_id,
        "pubkey_sha256": fingerprint,
        "operation_code": a.op,
        "plan_code": a.plan_code,
        "target_host": "127.0.0.1",
        "target_db": a.target_db,
        "target_sysid": a.target_sysid,
        "target_port": a.target_port,
        "script_version": a.script_version,
        "sql_file_name": a.sql.name,
        "sql_file_size_bytes": len(sql),
        "sql_file_sha256": digest,
        "qa8_sha256": runner.PINNED_QA3_SCOPE_SHA256,
        "old_1892_links3_sha256": runner.PINNED_OLD_1892_LINKS3_SHA256,
        "pairs21_sha256": None if undo else runner.PINNED_PAIRS8_SHA256,
        "target_run_id": str(a.target_run_id) if undo else None,
        "del_count": 8 if undo else None,
        "del_links_sha256": runner.PINNED_DEL_LINKS8_SHA256 if undo else None,
        "issued_at_epoch": now,
        "expires_at_epoch": now + a.ttl_seconds,
    }
    raw = runner.chuan_hoa_manifest_bytes(manifest)
    sig = key.sign(raw, padding.PKCS1v15(), hashes.SHA256())
    mh, sh = hashlib.sha256(raw).hexdigest(), hashlib.sha256(sig).hexdigest()
    registration = runner.tao_sql_dang_ky_approved_release(manifest, mh, sh)
    for path in outputs:
        path.parent.mkdir(parents=True, exist_ok=True)
    for path, content in zip(outputs, (raw, sig, registration.encode("utf-8"))):
        with path.open("wb" if a.overwrite else "xb") as out:
            out.write(content)
    print(json.dumps({
        "signed": True, "approval_id": manifest["approval_id"],
        "manifest_sha256": mh, "signature_sha256": sh,
        "issued_at_epoch": now, "expires_at_epoch": manifest["expires_at_epoch"],
    }, indent=2))


if __name__ == "__main__":
    try:
        sign(arguments())
    except (ValueError, OSError, EOFError, getpass.GetPassWarning) as exc:
        sys.exit(f"ABORT D6-3: {exc}")
