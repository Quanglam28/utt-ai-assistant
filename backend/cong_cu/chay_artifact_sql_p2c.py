"""
Trình ký và Trình chạy triển khai Pha 2C-D2 (PHASE2C_REVISE_LINK_QA & PHASE2C_UNDO_REVISE_QA).

Bảo vệ đa tầng (không sửa Runner V1/V2/P2 đã khóa):
1. Đọc tệp SQL ĐÚNG 1 LẦN duy nhất vào bộ nhớ (`sql_bytes`), chống TOCTOU.
2. Kiểm tra RSA-2048 (`RSASSA-PKCS1-v1_5` + `SHA-256`) và `sha256(sql_bytes)` + kích thước byte.
3. Kiểm tra tĩnh nội dung SQL: đúng 6 UUID mục tiêu (`PINNED_QA6_UUIDS`), đúng 18 liên kết PDF 1710
   (`PINNED_PAIRS18_SHA256`), tuyệt đối cấm `STT 91` và cấm đổi trạng thái sang `CON_HIEU_LUC`.
4. Nhập passphrase tương tác qua `getpass` trên TTY trong bộ nhớ khi ký (không ghi plaintext key).
5. Tiền kiểm read-only trên PostgreSQL trước khi chạy: kiểm tra `system_identifier`, database, port,
   bản phát hành trong `audit_ops.approved_releases`, chống replay (`consumed_approvals`), baseline `150 (123/27)`
   và `157` liên kết, `STT 91` khóa, và before-image SHA-256 của 6 Q&A.
6. Nếu `psql` thất bại / không rõ trạng thái COMMIT: chạy hậu kiểm `audit_ops` read-only để kết luận
   `COMMITTED_IN_AUDIT` hay `ROLLED_BACK_NOT_CONSUMED`, tuyệt đối không tự chạy lặp lại.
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
from typing import Any, Dict, List, Optional, Tuple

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

ALLOWED_OPS_P2C = ("PHASE2C_REVISE_LINK_QA", "PHASE2C_UNDO_REVISE_QA")
PINNED_STAGING_SYSID = 7714358299993459420
PINNED_TL_1710 = "437e269e-8acc-4cca-8973-aa1cdb9bf4d9"
PINNED_PB_1710 = "0bfb5194-97e0-4e31-84d3-1deef5e75253"
BLOCKED_STT91_UUID = "07185dd2-2d22-4869-91a7-ac3b06b21355"

PINNED_QA6_UUIDS: Tuple[str, ...] = tuple(
    sorted(
        [
            "e26da540-1606-4030-bde2-1269a3b7f8dc",  # STT 52
            "da390703-e30a-4f03-a85f-61ee3f3f0e56",  # STT 71
            "4a08050d-1edc-492d-8bbe-1d68c5d3681e",  # STT 73
            "df6b864a-39ba-4df5-8ac2-fced15d42e00",  # STT 74
            "56911e66-c82c-4e42-9308-f658fb9f4c3c",  # STT 109
            "cb34050e-4659-49e7-b5fc-a5bd04d6d1ec",  # STT 138
        ]
    )
)
PINNED_QA6_SHA256 = hashlib.sha256(",".join(PINNED_QA6_UUIDS).encode("utf-8")).hexdigest()
PINNED_PAIRS18_SHA256 = "60e927e22898d01704f8007941869925b9fd76cb2d73f010cbec986bc0742780"
PINNED_PRE_6QA_CONTENT_SHA256 = "6b7d59b4c76ea54fe2796a4e28bfef8952f2fbb05a7fc7a15c4c55366c325bf7"


def _doc_passphrase_tu_terminal() -> bytes:
    if not sys.stdin or not sys.stdin.isatty():
        raise PermissionError("ABORT_INTERACTIVE_REQUIRED: Yêu cầu terminal tương tác để nhập passphrase!")
    if os.name == "nt":
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-10)  # STD_INPUT_HANDLE
        mode = ctypes.c_uint32()
        if handle in (0, -1) or kernel32.GetConsoleMode(handle, ctypes.byref(mode)) == 0:
            raise PermissionError("ABORT_INTERACTIVE_REQUIRED: Yêu cầu Windows Console tương tác (từ chối NUL/pipe)!")
    secret = getpass.getpass("Nhap passphrase khoa rieng RSA-2048 (an ky tu): ")
    if not secret:
        raise ValueError("ABORT_EMPTY_PASSPHRASE: Khong chap nhan passphrase rong.")
    return secret.encode("utf-8")


def _trich_xuat_va_kiem_tra_sql_p2c(sql_bytes: bytes, operation_code: str) -> None:
    """Kiểm tra tĩnh chặt chẽ phạm vi 6 UUID, 18 cặp liên kết 1710 và cấm sửa trạng thái hiệu lực."""
    if not sql_bytes:
        raise PermissionError("ABORT_P2C_EMPTY_SQL: Tệp SQL rỗng.")
    sql_txt = sql_bytes.decode("utf-8")

    if operation_code == "PHASE2C_REVISE_LINK_QA":
        for m_set in re.finditer(r"\bUPDATE\b[^\n;]*\bSET\b(.*?)\bWHERE\b", sql_txt, flags=re.DOTALL | re.IGNORECASE):
            if re.search(r"\btrang_thai_hieu_luc\s*=", m_set.group(1), flags=re.IGNORECASE):
                raise PermissionError("ABORT_P2C_STATUS_CHANGE_FORBIDDEN: Script D2 không được phép cập nhật trang_thai_hieu_luc trong SET!")

        m_rev = re.search(
            r"INSERT\s+INTO\s+_p2c_qa_revisions\s+VALUES\s+(.*?)(?=\s*CREATE\s+TEMP\s+TABLE\s+_p2c_new_links)",
            sql_txt,
            flags=re.DOTALL | re.IGNORECASE,
        )
        m_lnk = re.search(
            r"INSERT\s+INTO\s+_p2c_new_links\s+VALUES\s+(.*?)(?=\s*SELECT\s+COUNT\(\*\)\s+INTO\s+v_target_cnt)",
            sql_txt,
            flags=re.DOTALL | re.IGNORECASE,
        )
        if not m_rev or not m_lnk:
            raise PermissionError("ABORT_P2C_SQL_STRUCTURE_MISMATCH: Thiếu khối _p2c_qa_revisions hoặc _p2c_new_links.")

        rev_uuids = sorted(u.lower() for u in re.findall(r"'([0-9a-fA-F-]{36})'::uuid", m_rev.group(1)))
        if tuple(rev_uuids) != PINNED_QA6_UUIDS:
            raise PermissionError(
                f"ABORT_P2C_QA6_SCOPE_MISMATCH: Danh sách UUID sửa trong SQL ({len(rev_uuids)}) khác đúng 6 UUID đã phê duyệt!"
            )

        link_tuples = re.findall(
            r"\(\s*'([0-9a-fA-F-]{36})'::uuid\s*,\s*'([0-9a-fA-F-]{36})'::uuid\s*,\s*'([0-9a-fA-F-]{36})'::uuid\s*,\s*'([0-9a-fA-F-]{36})'::uuid",
            m_lnk.group(1),
        )
        if len(link_tuples) != 18:
            raise PermissionError(
                f"ABORT_P2C_LINK_COUNT_MISMATCH: Bắt buộc đúng 18 liên kết, tìm thấy {len(link_tuples)}!"
            )
        pairs: List[str] = []
        for qid, tl_id, pb_id, doan_id in link_tuples:
            ql = qid.lower()
            if ql == BLOCKED_STT91_UUID or ql not in PINNED_QA6_UUIDS:
                raise PermissionError(f"ABORT_P2C_OUT_OF_SCOPE_LINK_QA: {qid}")
            if tl_id.lower() != PINNED_TL_1710 or pb_id.lower() != PINNED_PB_1710:
                raise PermissionError(f"ABORT_P2C_OUT_OF_SCOPE_DOC: tl={tl_id}, pb={pb_id}")
            pairs.append(f"{ql}:{doan_id.lower()}")

        calc_pairs_sha = hashlib.sha256(",".join(sorted(pairs)).encode("utf-8")).hexdigest()
        if not hmac.compare_digest(calc_pairs_sha, PINNED_PAIRS18_SHA256):
            raise PermissionError(
                f"ABORT_P2C_PAIRS18_HASH_MISMATCH: {calc_pairs_sha} != {PINNED_PAIRS18_SHA256}"
            )
    elif operation_code == "PHASE2C_UNDO_REVISE_QA":
        if "audit_before_image_qa_v2" not in sql_txt or "audit_created_links" not in sql_txt:
            raise PermissionError("ABORT_P2C_UNDO_SQL_STRUCTURE_MISMATCH: Thiếu đối chiếu audit_before_image_qa_v2 / audit_created_links.")
        if BLOCKED_STT91_UUID in sql_txt:
            raise PermissionError("ABORT_P2C_UNDO_STT91_REFERENCE: Script Undo không được chứa STT 91.")
    else:
        raise PermissionError(f"ABORT_P2C_RUNNER_OP: Không hỗ trợ operation_code={operation_code}")


def ky_artifact_sql_p2c(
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
    qa6_sha256: str = PINNED_QA6_SHA256,
    pairs18_sha256: Optional[str] = PINNED_PAIRS18_SHA256,
    target_run_id: Optional[str] = None,
    del_count: Optional[int] = None,
    del_links_sha256: Optional[str] = None,
    approval_id: Optional[str] = None,
    iat_epoch: Optional[int] = None,
    ttl_seconds: int = 1800,
    dba_sql_out_path: Optional[Path] = None,
    passphrase_bytes: Optional[bytes] = None,
    overwrite: bool = False,
) -> Dict[str, Any]:
    """Ký phát hành Artifact Pha 2C-D2 bằng khóa riêng RSA-2048 mã hóa trong bộ nhớ (TTL mặc định 1800s)."""
    if operation_code not in ALLOWED_OPS_P2C:
        raise ValueError(f"operation_code Pha 2C không hợp lệ: {operation_code}")
    if qa6_sha256.lower() != PINNED_QA6_SHA256:
        raise ValueError(f"qa6_sha256 không khớp baseline đã chốt: {qa6_sha256} != {PINNED_QA6_SHA256}")

    if operation_code == "PHASE2C_REVISE_LINK_QA":
        if not pairs18_sha256 or pairs18_sha256.lower() != PINNED_PAIRS18_SHA256:
            raise ValueError(f"PHASE2C_REVISE_LINK_QA bắt buộc pairs18_sha256={PINNED_PAIRS18_SHA256}.")
        if target_run_id is not None or del_count is not None or del_links_sha256 is not None:
            raise ValueError("PHASE2C_REVISE_LINK_QA không nhận tham số Undo.")
    else:
        if not target_run_id or del_count != 18 or not del_links_sha256:
            raise ValueError("PHASE2C_UNDO_REVISE_QA bắt buộc có target_run_id, del_count=18 và del_links_sha256.")
        pairs18_sha256 = None

    for out_p in [manifest_out_path, sig_out_path] + ([dba_sql_out_path] if dba_sql_out_path else []):
        if not overwrite and out_p.exists():
            raise FileExistsError(f"ABORT_NO_OVERWRITE: Tệp đầu ra đã tồn tại ({out_p})!")

    sql_bytes = sql_path.read_bytes()
    _trich_xuat_va_kiem_tra_sql_p2c(sql_bytes, operation_code)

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
        "qa8_sha256": qa6_sha256.lower(),
        "pairs21_sha256": pairs18_sha256.lower() if pairs18_sha256 else None,
        "target_run_id": str(uuid.UUID(target_run_id)) if target_run_id else None,
        "del_count": int(del_count) if del_count is not None else None,
        "del_links_sha256": del_links_sha256.lower() if del_links_sha256 else None,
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


def _preflight_db_check_p2c(
    *,
    db_host: str,
    db_port: int,
    db_name: str,
    db_user: str,
    db_password: Optional[str],
    manifest: Dict[str, Any],
    manifest_sha256: str,
    signature_sha256: str,
    expected_before_content_sha256: Optional[str],
) -> None:
    """Tiền kiểm read-only toàn diện trước khi mở phiên thực thi `psql`."""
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
            raise PermissionError("ABORT_P2C_PREFLIGHT_ENV_EMPTY")
        actual_db, actual_port, actual_sysid = env_row[0], int(env_row[1]), int(env_row[2])
        if (
            actual_db != str(manifest["target_db"])
            or actual_port != int(manifest["target_port"])
            or actual_sysid != int(manifest["target_sysid"])
        ):
            raise PermissionError(
                f"ABORT_P2C_ENV_MISMATCH: DB=({actual_db}:{actual_port} sysid={actual_sysid}) != "
                f"manifest=({manifest['target_db']}:{manifest['target_port']} sysid={manifest['target_sysid']})!"
            )

        cons = conn.execute(
            "SELECT approval_id::text, target_run_id::text, consumed_at::text FROM audit_ops.consumed_approvals WHERE approval_id = %s::uuid",
            (approval_id,),
        ).fetchone()
        if cons is not None:
            raise PermissionError(
                f"ABORT_P2C_APPROVAL_ALREADY_CONSUMED: approval_id={approval_id} đã tiêu thụ (run_id={cons[1]}, at={cons[2]}). Tuyệt đối không chạy lặp!"
            )

        rel = conn.execute(
            """
            SELECT r.key_id, r.operation_code, r.plan_code, r.target_database, r.system_identifier, r.server_port,
                   r.script_version, r.expected_script_sha256, r.sql_file_size_bytes,
                   r.qa8_sha256, r.pairs21_sha256, r.target_run_id::text, r.expected_del_count, r.del_links_sha256,
                   r.manifest_sha256, r.signature_sha256, k.enabled, k.pubkey_sha256
              FROM audit_ops.approved_releases r
              JOIN audit_ops.approval_public_keys k ON k.key_id = r.key_id
             WHERE r.approval_id = %s::uuid
            """,
            (approval_id,),
        ).fetchone()
        if rel is None:
            raise PermissionError(f"ABORT_P2C_UNREGISTERED_APPROVAL: approval_id={approval_id} chưa được đăng ký trong audit_ops.approved_releases!")
        if not rel[16]:
            raise PermissionError(f"ABORT_P2C_DISABLED_KEY: key_id={rel[0]} đang bị vô hiệu hóa!")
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
            or (rel[13] or "") != (manifest.get("del_links_sha256") or "")
            or not hmac.compare_digest(rel[14].lower(), manifest_sha256.lower())
            or not hmac.compare_digest(rel[15].lower(), signature_sha256.lower())
            or not hmac.compare_digest(rel[17].lower(), manifest["approver_pubkey_sha256"].lower())
        ):
            raise PermissionError("ABORT_P2C_DB_RELEASE_MISMATCH: Bản đăng ký trong approved_releases không khớp 1-1 với manifest đã ký!")

        qa_counts = conn.execute(
            """
            SELECT count(*),
                   count(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
                   count(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT'),
                   (SELECT count(*) FROM hoi_dap_nguon),
                   (SELECT trang_thai_hieu_luc FROM kho_hoi_dap WHERE ma_qa = %s::uuid),
                   (SELECT count(*) FROM hoi_dap_nguon WHERE qa_id = %s::uuid)
              FROM kho_hoi_dap
            """,
            (BLOCKED_STT91_UUID, BLOCKED_STT91_UUID),
        ).fetchone()
        total_qa, active_qa, hold_qa, total_links, stt91_status, stt91_links = qa_counts
        if (total_qa, active_qa, hold_qa) != (150, 123, 27) or stt91_status != "CHO_RA_SOAT" or stt91_links != 0:
            raise PermissionError(
                f"ABORT_P2C_BASELINE_DRIFT: qa=({total_qa}, {active_qa}/{hold_qa}), stt91=({stt91_status}, links={stt91_links})!"
            )

        if op_code == "PHASE2C_REVISE_LINK_QA":
            if total_links != 157:
                raise PermissionError(f"ABORT_P2C_LINKS_BASELINE: Expected 157 hoi_dap_nguon rows, got {total_links}!")
            target_rows = conn.execute(
                """
                SELECT ma_qa::text, cau_tra_loi, coalesce(dieu_khoan, ''), coalesce(so_trang, -1), trang_thai_hieu_luc
                  FROM kho_hoi_dap
                 WHERE ma_qa::text = ANY(%s)
                   AND trang_thai_hieu_luc = 'CHO_RA_SOAT'
                   AND trang_thai_xac_minh = 'DA_XAC_MINH'
                   AND pham_vi_truy_cap = 'CONG_KHAI'
                   AND la_thu_nghiem = FALSE
                 ORDER BY lower(ma_qa::text)
                """,
                (list(PINNED_QA6_UUIDS),),
            ).fetchall()
            if len(target_rows) != 6:
                raise PermissionError(f"ABORT_P2C_TARGET6_PRECONDITION: Chỉ khớp {len(target_rows)}/6 Q&A hợp lệ!")
            before_sha = hashlib.sha256(
                json.dumps([list(r) for r in target_rows], ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            ).hexdigest()
            if expected_before_content_sha256 and not hmac.compare_digest(before_sha, expected_before_content_sha256.lower()):
                raise PermissionError(
                    f"ABORT_P2C_BEFORE_IMAGE_MISMATCH: SHA-256 nội dung hiện tại ({before_sha}) khác bản before-image đã chốt ({expected_before_content_sha256})!"
                )
            existing_target_links = conn.execute(
                "SELECT count(*) FROM hoi_dap_nguon WHERE qa_id::text = ANY(%s)",
                (list(PINNED_QA6_UUIDS),),
            ).fetchone()[0]
            if existing_target_links != 0:
                raise PermissionError(f"ABORT_P2C_TARGET_HAS_LINKS: 6 Q&A phải có 0 liên kết trước APPLY (hiện có {existing_target_links})!")
        else:
            target_run = str(uuid.UUID(str(manifest["target_run_id"])))
            if total_links != 175:
                raise PermissionError(f"ABORT_P2C_UNDO_LINKS_BASELINE: Expected 175 hoi_dap_nguon rows, got {total_links}!")
            bi_cnt = conn.execute("SELECT count(*) FROM audit_ops.audit_before_image_qa_v2 WHERE run_id = %s::uuid", (target_run,)).fetchone()[0]
            cl_rows = conn.execute(
                "SELECT coalesce(encode(sha256(convert_to(string_agg(lower(ma_lien_ket::text), ',' ORDER BY lower(ma_lien_ket::text)), 'UTF8')), 'hex'), ''), count(*) "
                "FROM audit_ops.audit_created_links WHERE run_id = %s::uuid",
                (target_run,),
            ).fetchone()
            if bi_cnt != 6 or int(cl_rows[1]) != 18 or not hmac.compare_digest(cl_rows[0], manifest["del_links_sha256"].lower()):
                raise PermissionError(
                    f"ABORT_P2C_UNDO_TARGET_MISMATCH: before_image_cnt={bi_cnt}, created_links={cl_rows[1]}, del_hash={cl_rows[0]}!"
                )


def _post_audit_ambiguous_commit(
    *,
    db_host: str,
    db_port: int,
    db_name: str,
    db_user: str,
    db_password: Optional[str],
    approval_id: str,
) -> Dict[str, Any]:
    """Hậu kiểm trạng thái thực tế trong audit_ops khi kết quả psql bất định; tuyệt đối không tự chạy lặp."""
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
                "SELECT event_type, affected_rows, total_links_after, recorded_at::text FROM audit_ops.audit_events WHERE approval_id = %s::uuid",
                (approval_id,),
            ).fetchone()
            if cons and evt:
                return {
                    "post_audit_state": "COMMITTED_IN_AUDIT_DO_NOT_RETRY",
                    "run_id": cons[0],
                    "consumed_at": cons[1],
                    "event": {"type": evt[0], "affected_rows": evt[1], "total_links_after": evt[2], "recorded_at": evt[3]},
                }
            return {"post_audit_state": "ROLLED_BACK_NOT_CONSUMED", "consumed": cons is not None, "event": evt is not None}
    except Exception as exc:
        return {"post_audit_state": f"AUDIT_QUERY_ERROR: {exc}"}


def xac_minh_va_chay_artifact_sql_p2c(
    *,
    sql_path: Path,
    manifest_path: Path,
    sig_path: Path,
    public_key_pem_path: Path,
    expected_pubkey_sha256: Optional[str] = None,
    expected_sysid: Optional[int] = PINNED_STAGING_SYSID,
    expected_before_content_sha256: Optional[str] = PINNED_PRE_6QA_CONTENT_SHA256,
    execution_target: str = "STAGING_5435_P2C_REVISE",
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
    """Xác minh RSA-2048 + SHA-256 + phạm vi SQL + preflight DB, rồi chạy stdin không TOCTOU."""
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
        raise PermissionError("ABORT_RUNNER_INVALID_SIGNATURE: Chữ ký RSA-2048 trên manifest không hợp lệ!") from exc

    manifest = json.loads(manifest_bytes.decode("utf-8"))
    if manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION:
        raise PermissionError(f"ABORT_RUNNER_MANIFEST_SCHEMA: {manifest.get('schema_version')}")

    op_code = str(manifest.get("operation_code", ""))
    if op_code not in ALLOWED_OPS_P2C:
        raise PermissionError(f"ABORT_P2C_RUNNER_OP: Chỉ chấp nhận {ALLOWED_OPS_P2C}, nhận {op_code}!")

    if not hmac.compare_digest(pubkey_sha256, str(manifest.get("approver_pubkey_sha256", "")).lower()):
        raise PermissionError("ABORT_RUNNER_MANIFEST_KEY_MISMATCH")

    expected_sql_sha256 = str(manifest.get("sql_file_sha256", "")).lower()
    expected_sql_size = int(manifest.get("sql_file_size_bytes", -1))
    if not hmac.compare_digest(actual_sql_sha256, expected_sql_sha256) or actual_sql_size != expected_sql_size:
        raise PermissionError(
            f"ABORT_RUNNER_SQL_TAMPER_DETECTED: expected={expected_sql_sha256}({expected_sql_size}) vs actual={actual_sql_sha256}({actual_sql_size})."
        )

    if str(manifest.get("qa8_sha256", "")).lower() != PINNED_QA6_SHA256:
        raise PermissionError(f"ABORT_P2C_MANIFEST_QA6_MISMATCH: {manifest.get('qa8_sha256')}")
    if op_code == "PHASE2C_REVISE_LINK_QA" and str(manifest.get("pairs21_sha256", "")).lower() != PINNED_PAIRS18_SHA256:
        raise PermissionError(f"ABORT_P2C_MANIFEST_PAIRS18_MISMATCH: {manifest.get('pairs21_sha256')}")

    _trich_xuat_va_kiem_tra_sql_p2c(sql_bytes, op_code)

    now_ep = int(time.time()) if now_epoch_override is None else int(now_epoch_override)
    iat_ep = int(manifest["issued_at_epoch"])
    exp_ep = int(manifest["expires_at_epoch"])
    if exp_ep <= iat_ep or now_ep > exp_ep or iat_ep > (now_ep + 300):
        raise PermissionError(f"ABORT_RUNNER_EXPIRED_MANIFEST: [{iat_ep}..{exp_ep}] tại epoch {now_ep}")

    target_port = int(db_port if db_port is not None else manifest["target_port"])
    target_db = str(db_name if db_name is not None else manifest["target_db"])
    if target_port != int(manifest["target_port"]) or target_db != str(manifest["target_db"]):
        raise PermissionError(f"ABORT_RUNNER_TARGET_MISMATCH: ({target_db}:{target_port}) vs manifest=({manifest['target_db']}:{manifest['target_port']})")
    if expected_sysid is not None and int(manifest["target_sysid"]) != int(expected_sysid):
        raise PermissionError(f"ABORT_RUNNER_SYSID_PIN_MISMATCH: manifest={manifest['target_sysid']} != expected={expected_sysid}")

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

    _preflight_db_check_p2c(
        db_host=db_host,
        db_port=target_port,
        db_name=target_db,
        db_user=db_user,
        db_password=pw,
        manifest=manifest,
        manifest_sha256=manifest_sha256,
        signature_sha256=signature_sha256,
        expected_before_content_sha256=expected_before_content_sha256,
    )

    psql_exe = tim_duong_dan_psql(psql_bin)
    pg_opts = [
        f"-c utt.execution_target={execution_target}",
        f"-c utt.approval_id={approval_id}",
        f"-c utt.runner_verified_script_sha256={actual_sql_sha256}",
    ]
    if op_code == "PHASE2C_UNDO_REVISE_QA":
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
        audit_recovery = _post_audit_ambiguous_commit(
            db_host=db_host,
            db_port=target_port,
            db_name=target_db,
            db_user=db_user,
            db_password=pw,
            approval_id=approval_id,
        )
        raise RuntimeError(
            f"PSQL_EXECUTION_ABORTED (exit={proc.returncode}) | POST_AUDIT={json.dumps(audit_recovery, ensure_ascii=False)}\n"
            f"STDOUT:\n{stdout_txt}\nSTDERR:\n{stderr_txt}"
        )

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
    p = argparse.ArgumentParser(description="Trình ký và chạy Artifact SQL Pha 2C-D2.")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("sign")
    s.add_argument("--sql", required=True, type=Path)
    s.add_argument("--private-key", required=True, type=Path)
    s.add_argument("--manifest-out", required=True, type=Path)
    s.add_argument("--sig-out", required=True, type=Path)
    s.add_argument("--dba-sql-out", type=Path)
    s.add_argument("--key-id", required=True)
    s.add_argument("--op", required=True, choices=list(ALLOWED_OPS_P2C))
    s.add_argument("--plan-code", required=True)
    s.add_argument("--target-db", required=True)
    s.add_argument("--target-sysid", required=True, type=int)
    s.add_argument("--target-port", required=True, type=int)
    s.add_argument("--script-version", required=True)
    s.add_argument("--qa6-sha256", default=PINNED_QA6_SHA256)
    s.add_argument("--pairs18-sha256", default=None)
    s.add_argument("--target-run-id")
    s.add_argument("--del-count", type=int)
    s.add_argument("--del-links-sha256")
    s.add_argument("--approval-id")
    s.add_argument("--ttl-seconds", type=int, default=1800)

    v = sub.add_parser("verify-and-exec")
    v.add_argument("--sql", required=True, type=Path)
    v.add_argument("--manifest", required=True, type=Path)
    v.add_argument("--sig", required=True, type=Path)
    v.add_argument("--public-key", required=True, type=Path)
    v.add_argument("--expected-pubkey-sha256")
    v.add_argument("--expected-sysid", type=int, default=PINNED_STAGING_SYSID)
    v.add_argument("--expected-before-sha256", default=PINNED_PRE_6QA_CONTENT_SHA256)
    v.add_argument("--execution-target", default="STAGING_5435_P2C_REVISE")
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
            out = ky_artifact_sql_p2c(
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
                qa6_sha256=args.qa6_sha256,
                pairs18_sha256=args.pairs18_sha256,
                target_run_id=args.target_run_id,
                del_count=args.del_count,
                del_links_sha256=args.del_links_sha256,
                approval_id=args.approval_id,
                ttl_seconds=args.ttl_seconds,
            )
            print(json.dumps({
                "status": "SIGNED_OK",
                "approval_id": out["manifest"]["approval_id"],
                "manifest_sha256": out["manifest_sha256"],
                "signature_sha256": out["signature_sha256"],
                "sql_file_sha256": out["manifest"]["sql_file_sha256"],
            }, indent=2))
            return 0

        if args.command == "verify-and-exec":
            out = xac_minh_va_chay_artifact_sql_p2c(
                sql_path=args.sql,
                manifest_path=args.manifest,
                sig_path=args.sig,
                public_key_pem_path=args.public_key,
                expected_pubkey_sha256=args.expected_pubkey_sha256,
                expected_sysid=args.expected_sysid,
                expected_before_content_sha256=args.expected_before_sha256,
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
    except PermissionError as exc:
        sys.stderr.write(f"[SECURITY_GATE_BLOCKED] {exc}\n")
        return 2
    except Exception as exc:
        sys.stderr.write(f"[EXECUTION_ERROR] {exc}\n")
        return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
