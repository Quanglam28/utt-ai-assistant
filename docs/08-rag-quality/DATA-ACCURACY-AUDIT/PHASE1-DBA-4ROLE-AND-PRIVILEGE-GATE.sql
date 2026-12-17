-- =============================================================================
-- TỆP: PHASE1-DBA-4ROLE-AND-PRIVILEGE-GATE.sql (PHIÊN BẢN V2 - ZERO AD-HOC DML)
-- DỰ ÁN: UTT AI Assistant — Kịch bản Quản trị DBA cho Cổng Phát hành Pha 1
-- TRẠNG THÁI: CHƯA CHẠY TRÊN STAGING THẬT 5435 (CHỈ KIỂM CHỨNG TRÊN CỤM CÔ LẬP 5438).
--
-- MỤC TIÊU BẢO MẬT & THU HẸP ĐẶC QUYỀN TỐI THIỂU (LEAST PRIVILEGE + PAYLOAD GATE):
--   1. Tách 4 Role độc lập (Separation of Duties - SoD):
--      - utt_audit_owner (NOLOGIN, NOSUPERUSER): Chủ sở hữu duy nhất của schema
--        audit_ops, các bảng sổ cái bất biến và các hàm SECURITY DEFINER kiểm định.
--      - utt_approver    (NOLOGIN / Offline Key Holder): Giữ khóa riêng RSA-2048
--        ngoại tuyến để ký .manifest.json + .manifest.sig chuẩn X.509 / PEM.
--      - utt_migrator    (LOGIN, NOSUPERUSER, NOCREATEDB, NOCREATEROLE, NOBYPASSRLS):
--        * Trên public.kho_hoi_dap: CHỈ CÓ QUYỀN SELECT (0 INSERT, 0 UPDATE, 0 DELETE, 0 TRUNCATE).
--        * Trên public.hoi_dap_nguon: CHỈ CÓ SELECT, INSERT, DELETE (0 UPDATE, 0 TRUNCATE),
--          NHƯNG BỊ KHÓA CỨNG BỞI ENABLE ALWAYS TRIGGER + DEFERRABLE CONSTRAINT TRIGGER:
--          chỉ cho phép thực thi khi giao dịch hiện tại (pg_current_xact_id()) đã tiêu thụ
--          một bản ghi hợp lệ trong audit_ops.approved_releases VÀ kết quả cuối giao dịch
--          khớp tuyệt đối mã băm phạm vi đã phê duyệt (qa8_sha256 + pairs21_sha256 hoặc
--          target_run_id + expected_del_count + del_links_sha256), đồng thời bảo vệ bất biến
--          100% 150 dòng kho_hoi_dap (115 CON_HIEU_LUC / 35 CHO_RA_SOAT) và 136 liên kết gốc.
--        * Mọi câu lệnh SQL tùy ý chạy trực tiếp qua psql ngoài phạm vi đã duyệt đều bị
--          chặn ngay ở tầng kernel/trigger PostgreSQL với 0 thay đổi được commit!
--      - utt_app_runtime (LOGIN, NOSUPERUSER, NOCREATEDB, NOCREATEROLE, NOBYPASSRLS):
--        * SELECT-only trên toàn bộ 23 bảng tri thức & RBAC (0 quyền ghi kho tri thức).
--        * SELECT, INSERT, UPDATE chỉ trên bảng hội thoại / đánh giá / Live Support.
--        * 0 quyền truy cập (REVOKE ALL) đối với schema audit_ops.
-- =============================================================================

BEGIN;

-- 1. Khởi tạo 4 Role đặc quyền tối thiểu với toàn bộ cờ hệ thống nguy hiểm bị tắt cứng
DO $create_least_priv_roles$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_audit_owner') THEN
        CREATE ROLE utt_audit_owner NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
    END IF;

    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_approver') THEN
        CREATE ROLE utt_approver NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
    END IF;

    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_migrator') THEN
        CREATE ROLE utt_migrator LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
    END IF;

    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_app_runtime') THEN
        CREATE ROLE utt_app_runtime LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
    END IF;
END $create_least_priv_roles$;

REVOKE utt_audit_owner FROM utt_migrator, utt_app_runtime;
REVOKE utt_approver    FROM utt_migrator, utt_app_runtime;

-- Thu hồi quyền CREATE DDL trên schema public (chuẩn bảo mật PostgreSQL 15/16+)
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
REVOKE CREATE ON SCHEMA public FROM utt_migrator, utt_app_runtime, utt_audit_owner;
GRANT USAGE ON SCHEMA public TO utt_migrator, utt_app_runtime, utt_audit_owner;

-- Cấp quyền SELECT tối thiểu cho utt_audit_owner trên 3 bảng tra cứu để hàm SECURITY DEFINER hậu kiểm độc lập
GRANT SELECT ON public.kho_hoi_dap, public.hoi_dap_nguon, public.doan_tai_lieu TO utt_audit_owner;

-- 2. Khởi tạo schema sổ cái bất biến audit_ops thuộc sở hữu độc quyền của utt_audit_owner
CREATE SCHEMA IF NOT EXISTS audit_ops AUTHORIZATION utt_audit_owner;
REVOKE ALL ON SCHEMA audit_ops FROM PUBLIC;
REVOKE ALL ON SCHEMA audit_ops FROM utt_app_runtime;

SET LOCAL ROLE utt_audit_owner;

CREATE TABLE IF NOT EXISTS audit_ops.approval_public_keys (
    key_id                  VARCHAR(64) PRIMARY KEY,
    public_key_pem          TEXT NOT NULL CHECK (position('-----BEGIN PUBLIC KEY-----' in public_key_pem) = 1),
    pubkey_sha256           CHAR(64) NOT NULL CHECK (pubkey_sha256 ~ '^[0-9a-f]{64}$'),
    approver_identity       TEXT NOT NULL,
    enabled                 BOOLEAN NOT NULL DEFAULT TRUE,
    registered_at           TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE IF NOT EXISTS audit_ops.approved_releases (
    approval_id             UUID PRIMARY KEY,
    key_id                  VARCHAR(64) NOT NULL REFERENCES audit_ops.approval_public_keys(key_id),
    operation_code          VARCHAR(32) NOT NULL CHECK (operation_code IN ('PHASE1_APPLY', 'PHASE1_UNDO')),
    plan_code               VARCHAR(64) NOT NULL,
    target_database         TEXT NOT NULL,
    system_identifier       BIGINT NOT NULL,
    server_port             INT NOT NULL,
    script_version          VARCHAR(64) NOT NULL,
    expected_script_sha256  CHAR(64) NOT NULL CHECK (expected_script_sha256 ~ '^[0-9a-f]{64}$'),
    sql_file_size_bytes     INT NOT NULL CHECK (sql_file_size_bytes > 0),
    qa8_sha256              CHAR(64) NOT NULL CHECK (qa8_sha256 ~ '^[0-9a-f]{64}$'),
    pairs21_sha256          CHAR(64) NULL CHECK (pairs21_sha256 IS NULL OR pairs21_sha256 ~ '^[0-9a-f]{64}$'),
    target_run_id           UUID NULL,
    expected_del_count      INT NULL CHECK (expected_del_count IS NULL OR expected_del_count >= 0),
    del_links_sha256        CHAR(64) NULL CHECK (del_links_sha256 IS NULL OR del_links_sha256 ~ '^[0-9a-f]{64}$'),
    manifest_sha256         CHAR(64) NOT NULL CHECK (manifest_sha256 ~ '^[0-9a-f]{64}$'),
    signature_sha256        CHAR(64) NOT NULL CHECK (signature_sha256 ~ '^[0-9a-f]{64}$'),
    issued_at_epoch         BIGINT NOT NULL,
    expires_at_epoch        BIGINT NOT NULL CHECK (expires_at_epoch > issued_at_epoch),
    registered_by           TEXT NOT NULL,
    registered_at           TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    CHECK (
        (operation_code = 'PHASE1_APPLY' AND pairs21_sha256 IS NOT NULL AND target_run_id IS NULL)
     OR (operation_code = 'PHASE1_UNDO'  AND target_run_id IS NOT NULL AND expected_del_count IS NOT NULL AND del_links_sha256 IS NOT NULL)
    )
);

CREATE TABLE IF NOT EXISTS audit_ops.consumed_approvals (
    approval_id             UUID PRIMARY KEY REFERENCES audit_ops.approved_releases(approval_id),
    key_id                  VARCHAR(64) NOT NULL REFERENCES audit_ops.approval_public_keys(key_id),
    operation_code          VARCHAR(32) NOT NULL CHECK (operation_code IN ('PHASE1_APPLY', 'PHASE1_UNDO')),
    plan_code               VARCHAR(64) NOT NULL,
    target_run_id           UUID NOT NULL,
    script_version          VARCHAR(64) NOT NULL,
    script_sha256           CHAR(64) NOT NULL,
    manifest_sha256         CHAR(64) NOT NULL,
    signature_sha256        CHAR(64) NOT NULL,
    issued_at_epoch         BIGINT NOT NULL,
    expires_at_epoch        BIGINT NOT NULL,
    consumed_by             TEXT NOT NULL,
    consumed_at             TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    consumed_xid            xid8 NOT NULL DEFAULT pg_current_xact_id() UNIQUE,
    baseline_links_count    INT NOT NULL DEFAULT 0,
    baseline_qa150_sha256   CHAR(64) NOT NULL DEFAULT repeat('0', 64)
);

CREATE TABLE IF NOT EXISTS audit_ops.audit_runs (
    run_id                  UUID PRIMARY KEY,
    plan_code               VARCHAR(64) NOT NULL,
    execution_mode          VARCHAR(32) NOT NULL,
    target_database         TEXT NOT NULL,
    system_identifier       BIGINT NOT NULL,
    server_port             INT NOT NULL,
    approval_id             UUID NOT NULL REFERENCES audit_ops.consumed_approvals(approval_id),
    approver_key_id         VARCHAR(64) NOT NULL,
    manifest_sha256         CHAR(64) NOT NULL,
    signature_sha256        CHAR(64) NOT NULL,
    started_at              TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    pre_total_links         INT NOT NULL,
    pre_target_qa_links     INT NOT NULL,
    inserted_count          INT NOT NULL,
    post_total_links        INT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_ops.audit_events (
    event_seq               BIGSERIAL PRIMARY KEY,
    run_id                  UUID NOT NULL REFERENCES audit_ops.audit_runs(run_id),
    approval_id             UUID NOT NULL REFERENCES audit_ops.consumed_approvals(approval_id),
    event_type              VARCHAR(32) NOT NULL CHECK (event_type IN ('APPLY', 'APPLY_NOOP', 'UNDO', 'UNDO_NOOP')),
    actor_user              TEXT NOT NULL,
    affected_rows           INT NOT NULL,
    total_links_after       INT NOT NULL,
    note                    TEXT NULL,
    recorded_at             TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE IF NOT EXISTS audit_ops.audit_before_image_qa (
    run_id                  UUID NOT NULL REFERENCES audit_ops.audit_runs(run_id),
    ma_qa                   UUID NOT NULL,
    cau_hoi                 TEXT NOT NULL,
    cau_tra_loi             TEXT NOT NULL,
    trang_thai_xac_minh     VARCHAR NOT NULL,
    trang_thai_hieu_luc     VARCHAR NOT NULL,
    pham_vi_truy_cap        VARCHAR NOT NULL,
    la_thu_nghiem           BOOLEAN NOT NULL,
    thoi_gian_cap_nhat      TIMESTAMPTZ NOT NULL,
    captured_at             TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (run_id, ma_qa)
);

CREATE TABLE IF NOT EXISTS audit_ops.audit_before_image_links (
    run_id                  UUID NOT NULL REFERENCES audit_ops.audit_runs(run_id),
    ma_lien_ket             UUID NOT NULL,
    qa_id                   UUID NOT NULL,
    tai_lieu_id             UUID NULL,
    phien_ban_id            UUID NULL,
    doan_id                 UUID NULL,
    so_hieu_van_ban         VARCHAR NULL,
    ten_van_ban             VARCHAR NULL,
    captured_at             TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (run_id, ma_lien_ket)
);

CREATE TABLE IF NOT EXISTS audit_ops.audit_created_links (
    run_id                  UUID NOT NULL REFERENCES audit_ops.audit_runs(run_id),
    ma_lien_ket             UUID NOT NULL,
    qa_id                   UUID NOT NULL,
    tai_lieu_id             UUID NOT NULL,
    phien_ban_id            UUID NOT NULL,
    doan_id                 UUID NOT NULL,
    so_hieu_van_ban         VARCHAR NOT NULL,
    ten_van_ban             VARCHAR NOT NULL,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (run_id, ma_lien_ket)
);

-- Hàm tính mã băm SHA-256 toàn bảng 150 dòng public.kho_hoi_dap (bảo chứng 0 dòng / 0 cột bị sửa)
CREATE OR REPLACE FUNCTION audit_ops.compute_kho_hoi_dap_sha256()
RETURNS TEXT
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = pg_catalog, audit_ops, public
AS $fn$
    SELECT coalesce(
        encode(
            sha256(
                convert_to(
                    string_agg(
                        concat_ws(
                             E'\x1f',
                            lower(k.ma_qa::text),
                            coalesce(k.trang_thai_hieu_luc, ''),
                            coalesce(k.trang_thai_xac_minh, ''),
                            coalesce(k.pham_vi_truy_cap, ''),
                            coalesce(k.la_thu_nghiem::text, ''),
                            encode(sha256(convert_to(coalesce(k.cau_hoi, ''), 'UTF8')), 'hex'),
                            encode(sha256(convert_to(coalesce(k.cau_tra_loi, ''), 'UTF8')), 'hex'),
                            coalesce(k.dieu_khoan, ''),
                            coalesce(k.so_trang::text, ''),
                            coalesce(k.url_nguon, ''),
                            coalesce(to_char(k.thoi_gian_cap_nhat AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.US'), '')
                        ),
                        E'\n' ORDER BY lower(k.ma_qa::text)
                    ),
                    'UTF8'
                )
            ),
            'hex'
        ),
        repeat('0', 64)
    )
    FROM public.kho_hoi_dap k;
$fn$;

-- Trigger bất biến chống UPDATE / DELETE / TRUNCATE trên toàn bộ 7 bảng sổ cái audit_ops
CREATE OR REPLACE FUNCTION audit_ops.forbid_audit_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $fn$
BEGIN
    RAISE EXCEPTION 'IMMUTABLE_AUDIT_VIOLATION: Operation % on audit_ops.% is strictly forbidden; audit history is append-only!',
        TG_OP, TG_TABLE_NAME;
END;
$fn$;

-- Trigger kiểm soát chặt chẽ thời điểm tiêu thụ phê duyệt (chụp cứng baseline trước mọi DML!)
CREATE OR REPLACE FUNCTION audit_ops.guard_consumed_approvals_insert()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, audit_ops, public
AS $fn$
DECLARE
    v_rel           audit_ops.approved_releases%ROWTYPE;
    v_key_enabled   BOOLEAN;
    v_sys_id        BIGINT;
    v_now_epoch     BIGINT := extract(epoch FROM clock_timestamp())::bigint;
    v_guc_app       TEXT := lower(trim(coalesce(current_setting('utt.approval_id', true), '')));
    v_guc_sha       TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_qa_total      INT;
    v_qa_active     INT;
    v_qa_hold       INT;
BEGIN
    IF session_user IS DISTINCT FROM 'utt_migrator' THEN
        RAISE EXCEPTION 'ABORT_GATE_EXECUTOR_ROLE: Only dedicated least-privilege role utt_migrator may consume an approved release (got session_user=%)!',
            session_user;
    END IF;

    SELECT r.* INTO v_rel
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = NEW.approval_id;

    IF v_rel.approval_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_GATE_UNREGISTERED_APPROVAL: approval_id % does not exist in audit_ops.approved_releases!',
            NEW.approval_id;
    END IF;

    SELECT k.enabled INTO v_key_enabled
      FROM audit_ops.approval_public_keys k
     WHERE k.key_id = v_rel.key_id;

    IF coalesce(v_key_enabled, FALSE) IS NOT TRUE THEN
        RAISE EXCEPTION 'ABORT_GATE_DISABLED_KEY: Approver public key "%" is disabled or missing!', v_rel.key_id;
    END IF;

    SELECT system_identifier INTO v_sys_id FROM pg_control_system();

    IF v_rel.target_database IS DISTINCT FROM current_database()
       OR v_rel.system_identifier IS DISTINCT FROM v_sys_id
       OR v_rel.server_port IS DISTINCT FROM inet_server_port() THEN
        RAISE EXCEPTION 'ABORT_GATE_ENV_MISMATCH: Approved release bound to (% / sys=% / port=%), connected to (% / sys=% / port=%)!',
            v_rel.target_database, v_rel.system_identifier, v_rel.server_port,
            current_database(), v_sys_id, inet_server_port();
    END IF;

    IF v_rel.expires_at_epoch <= v_rel.issued_at_epoch
       OR v_now_epoch > v_rel.expires_at_epoch
       OR v_rel.issued_at_epoch > (v_now_epoch + 300) THEN
        RAISE EXCEPTION 'ABORT_GATE_EXPIRED_RELEASE: Release window [%..%] invalid at epoch %!',
            v_rel.issued_at_epoch, v_rel.expires_at_epoch, v_now_epoch;
    END IF;

    IF v_guc_app IS DISTINCT FROM lower(NEW.approval_id::text)
       OR v_guc_sha IS DISTINCT FROM lower(trim(v_rel.expected_script_sha256))
       OR lower(trim(NEW.script_sha256)) IS DISTINCT FROM lower(trim(v_rel.expected_script_sha256))
       OR NEW.operation_code IS DISTINCT FROM v_rel.operation_code
       OR NEW.plan_code IS DISTINCT FROM v_rel.plan_code
       OR NEW.script_version IS DISTINCT FROM v_rel.script_version THEN
        RAISE EXCEPTION 'ABORT_GATE_ARTIFACT_MISMATCH: Session/consumed metadata does not match Approver-pinned release %!',
            NEW.approval_id;
    END IF;

    IF v_rel.operation_code = 'PHASE1_UNDO' AND NEW.target_run_id IS DISTINCT FROM v_rel.target_run_id THEN
        RAISE EXCEPTION 'ABORT_GATE_UNDO_TARGET_MISMATCH: Expected target_run_id %, got %!',
            v_rel.target_run_id, NEW.target_run_id;
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_total, v_qa_active, v_qa_hold
      FROM public.kho_hoi_dap;

    IF v_qa_total <> 150 OR v_qa_active <> 115 OR v_qa_hold <> 35 THEN
        RAISE EXCEPTION 'ABORT_GATE_BASELINE_115_35_VIOLATED: Pre-transaction kho_hoi_dap must be 150 (115/35), got % (% / %)!',
            v_qa_total, v_qa_active, v_qa_hold;
    END IF;

    -- Ghim cứng xid8 của kernel và ảnh chụp số lượng liên kết / SHA-256 150 Q&A trước mọi DML
    NEW.consumed_by           := session_user;
    NEW.consumed_xid          := pg_current_xact_id();
    NEW.baseline_links_count  := (SELECT COUNT(*) FROM public.hoi_dap_nguon);
    NEW.baseline_qa150_sha256 := audit_ops.compute_kho_hoi_dap_sha256();
    RETURN NEW;
END;
$fn$;

-- Trigger chặn ghi rác vào các bảng audit_runs / audit_events / audit_before_image_* / audit_created_links ngoài giao dịch đã duyệt
CREATE OR REPLACE FUNCTION audit_ops.guard_audit_child_insert()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, audit_ops, public
AS $fn$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM audit_ops.consumed_approvals c
         WHERE c.consumed_xid = pg_current_xact_id()
    ) THEN
        RAISE EXCEPTION 'ABORT_UNAPPROVED_AUDIT_WRITE: Direct ad-hoc INSERT into audit_ops.% outside an active approved release transaction is strictly forbidden!',
            TG_TABLE_NAME;
    END IF;
    RETURN NEW;
END;
$fn$;

-- Trigger khóa cứng bảng public.hoi_dap_nguon: CHẶN 100% SQL TÙY Ý NGOÀI GIAO DỊCH ĐÃ PHÊ DUYỆT
CREATE OR REPLACE FUNCTION audit_ops.guard_hoi_dap_nguon_dml()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, audit_ops, public
AS $fn$
DECLARE
    v_tl_1710       CONSTANT UUID := '437e269e-8acc-4cca-8973-aa1cdb9bf4d9';
    v_pb_1710       CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_blocked_stt91 CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';
    v_rel           audit_ops.approved_releases%ROWTYPE;
BEGIN
    IF TG_OP IN ('UPDATE', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_FORBIDDEN_HOI_DAP_NGUON_OP: % on public.hoi_dap_nguon is strictly forbidden in Phase 1!',
            TG_OP;
    END IF;

    SELECT r.*
      INTO v_rel
      FROM audit_ops.consumed_approvals c
      JOIN audit_ops.approved_releases r ON r.approval_id = c.approval_id
     WHERE c.consumed_xid = pg_current_xact_id();

    IF v_rel.approval_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_UNAPPROVED_DML_ON_HOI_DAP_NGUON: Direct ad-hoc % on public.hoi_dap_nguon outside an active approved release transaction is strictly forbidden!',
            TG_OP;
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF v_rel.operation_code IS DISTINCT FROM 'PHASE1_APPLY' THEN
            RAISE EXCEPTION 'ABORT_WRONG_RELEASE_OP_FOR_INSERT: Active approval % has operation_code=%, cannot INSERT!',
                v_rel.approval_id, v_rel.operation_code;
        END IF;

        IF NEW.qa_id = v_blocked_stt91 THEN
            RAISE EXCEPTION 'ABORT_GATE_STT91_BLOCKED: Linking blocked STT 91 (%) is forbidden at trigger level!',
                v_blocked_stt91;
        END IF;

        IF NEW.tai_lieu_id IS DISTINCT FROM v_tl_1710
           OR NEW.phien_ban_id IS DISTINCT FROM v_pb_1710
           OR NEW.doan_id IS NULL
           OR NEW.so_hieu_van_ban IS DISTINCT FROM '1710/QĐ-ĐHCNGTVT' THEN
            RAISE EXCEPTION 'ABORT_GATE_OUT_OF_SCOPE_LINK: Phase 1 only permits verified links to 1710/QĐ-ĐHCNGTVT (got tl=%, pb=%, doan=%, sh=%)!',
                NEW.tai_lieu_id, NEW.phien_ban_id, NEW.doan_id, NEW.so_hieu_van_ban;
        END IF;

        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        IF v_rel.operation_code IS DISTINCT FROM 'PHASE1_UNDO' THEN
            RAISE EXCEPTION 'ABORT_WRONG_RELEASE_OP_FOR_DELETE: Active approval % has operation_code=%, cannot DELETE!',
                v_rel.approval_id, v_rel.operation_code;
        END IF;

        IF NOT EXISTS (
            SELECT 1
              FROM audit_ops.audit_created_links c
             WHERE c.run_id = v_rel.target_run_id
               AND c.ma_lien_ket = OLD.ma_lien_ket
               AND c.qa_id = OLD.qa_id
               AND c.tai_lieu_id = OLD.tai_lieu_id
               AND c.phien_ban_id = OLD.phien_ban_id
               AND c.doan_id = OLD.doan_id
        ) OR EXISTS (
            SELECT 1
              FROM audit_ops.audit_before_image_links b
             WHERE b.run_id = v_rel.target_run_id
               AND b.ma_lien_ket = OLD.ma_lien_ket
        ) THEN
            RAISE EXCEPTION 'ABORT_PROTECTED_BASELINE_LINK: Cannot delete ma_lien_ket=% because it is a pre-existing/foreign link outside approved target_run_id=%!',
                OLD.ma_lien_ket, v_rel.target_run_id;
        END IF;

        RETURN OLD;
    END IF;

    RAISE EXCEPTION 'ABORT_UNEXPECTED_TG_OP: %', TG_OP;
END;
$fn$;

-- Trigger hậu kiểm bắt buộc tại thời điểm COMMIT: đảm bảo giao dịch thực thi ĐÚNG VÀ ĐỦ 100% payload đã ký duyệt!
CREATE OR REPLACE FUNCTION audit_ops.verify_approved_release_commit()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, audit_ops, public
AS $fn$
DECLARE
    v_tl_1710               CONSTANT UUID := '437e269e-8acc-4cca-8973-aa1cdb9bf4d9';
    v_pb_1710               CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_blocked_stt91         CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';

    v_rel                   audit_ops.approved_releases%ROWTYPE;
    v_ar                    audit_ops.audit_runs%ROWTYPE;
    v_qa_total_after        INT;
    v_qa_active_after       INT;
    v_qa_hold_after         INT;
    v_qa150_sha_after       TEXT;
    v_live_links_after      INT;

    v_qa8_cnt               INT;
    v_qa8_sha               TEXT;
    v_created_cnt           INT;
    v_created_live_match    INT;
    v_live_pairs21_cnt      INT;
    v_live_pairs21_sha      TEXT;
    v_event_cnt             INT;
    v_remaining_undo_rows   INT;
    v_preserved_pre_rows    INT;
    v_expected_pre_rows     INT;
BEGIN
    SELECT r.* INTO v_rel
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = NEW.approval_id;

    -- 1. Hậu kiểm bất biến tuyệt đối 150 dòng kho_hoi_dap (115 CON_HIEU_LUC / 35 CHO_RA_SOAT + SHA-256 toàn bảng)
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_total_after, v_qa_active_after, v_qa_hold_after
      FROM public.kho_hoi_dap;

    v_qa150_sha_after := audit_ops.compute_kho_hoi_dap_sha256();

    ASSERT v_qa_total_after = 150
       AND v_qa_active_after = 115
       AND v_qa_hold_after = 35
       AND v_qa150_sha_after = trim(NEW.baseline_qa150_sha256),
        'ASSERT_COMMIT_GATE_QA_115_35_INVARIANT_FAILED';

    IF v_qa_total_after <> 150
       OR v_qa_active_after <> 115
       OR v_qa_hold_after <> 35
       OR v_qa150_sha_after IS DISTINCT FROM trim(NEW.baseline_qa150_sha256) THEN
        RAISE EXCEPTION 'ABORT_COMMIT_GATE_QA_MUTATED: kho_hoi_dap invariant 150 (115/35) or SHA-256 digest changed!';
    END IF;

    IF EXISTS (SELECT 1 FROM public.hoi_dap_nguon WHERE qa_id = v_blocked_stt91) THEN
        RAISE EXCEPTION 'ABORT_COMMIT_GATE_STT91_LINKED: Blocked STT 91 must have 0 links!';
    END IF;

    SELECT COUNT(*) INTO v_live_links_after FROM public.hoi_dap_nguon;

    -- 2. Đối chiếu phạm vi mật mã của từng loại thao tác phát hành trước khi cho phép COMMIT
    IF v_rel.operation_code = 'PHASE1_APPLY' THEN
        SELECT ar.* INTO v_ar
          FROM audit_ops.audit_runs ar
         WHERE ar.run_id = NEW.target_run_id
           AND ar.approval_id = NEW.approval_id;

        IF v_ar.run_id IS NULL THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_MISSING_AUDIT_RUN: Consumed approval % has no matching audit_ops.audit_runs record (ad-hoc approval burn blocked)!',
                NEW.approval_id;
        END IF;

        IF v_ar.pre_total_links <> NEW.baseline_links_count
           OR v_ar.inserted_count < 0
           OR v_ar.inserted_count > 21
           OR v_ar.post_total_links <> (NEW.baseline_links_count + v_ar.inserted_count)
           OR v_live_links_after <> v_ar.post_total_links THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_LINK_COUNT_DRIFT: baseline=%, inserted=%, recorded_post=%, live_after=%!',
                NEW.baseline_links_count, v_ar.inserted_count, v_ar.post_total_links, v_live_links_after;
        END IF;

        SELECT COUNT(*),
               coalesce(encode(sha256(convert_to(string_agg(lower(ma_qa::text), ',' ORDER BY lower(ma_qa::text)), 'UTF8')), 'hex'), '')
          INTO v_qa8_cnt, v_qa8_sha
          FROM audit_ops.audit_before_image_qa
         WHERE run_id = NEW.target_run_id;

        IF v_qa8_cnt <> 8 OR v_qa8_sha IS DISTINCT FROM trim(v_rel.qa8_sha256) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_QA8_HASH_MISMATCH: Recorded 8-QA set (cnt=%, sha=%) != approved qa8_sha256 (%)!',
                v_qa8_cnt, v_qa8_sha, trim(v_rel.qa8_sha256);
        END IF;

        SELECT COUNT(*) INTO v_created_cnt
          FROM audit_ops.audit_created_links
         WHERE run_id = NEW.target_run_id;

        SELECT COUNT(*) INTO v_created_live_match
          FROM audit_ops.audit_created_links c
          JOIN public.hoi_dap_nguon h
            ON h.ma_lien_ket = c.ma_lien_ket
           AND h.qa_id = c.qa_id
           AND h.tai_lieu_id = c.tai_lieu_id
           AND h.phien_ban_id = c.phien_ban_id
           AND h.doan_id = c.doan_id
         WHERE c.run_id = NEW.target_run_id;

        IF v_created_cnt <> v_ar.inserted_count OR v_created_live_match <> v_ar.inserted_count THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_UNRECORDED_LINK_DML: created_cnt=%, live_match=%, expected=%!',
                v_created_cnt, v_created_live_match, v_ar.inserted_count;
        END IF;

        SELECT COUNT(*),
               coalesce(encode(sha256(convert_to(string_agg(
                   lower(h.qa_id::text) || ':' || lower(h.doan_id::text) || ':' || lower(h.tai_lieu_id::text) || ':' || lower(h.phien_ban_id::text) || ':p' || d.so_trang::text,
                   '|' ORDER BY lower(h.qa_id::text), lower(h.doan_id::text)
               ), 'UTF8')), 'hex'), '')
          INTO v_live_pairs21_cnt, v_live_pairs21_sha
          FROM public.hoi_dap_nguon h
          JOIN public.doan_tai_lieu d ON d.ma_doan = h.doan_id
         WHERE h.qa_id IN (SELECT ma_qa FROM audit_ops.audit_before_image_qa WHERE run_id = NEW.target_run_id)
           AND h.tai_lieu_id = v_tl_1710
           AND h.phien_ban_id = v_pb_1710;

        IF v_live_pairs21_cnt <> 21 OR v_live_pairs21_sha IS DISTINCT FROM trim(v_rel.pairs21_sha256) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_PAIRS21_HASH_MISMATCH: Live 1710 link set (cnt=%, sha=%) != Approver-pinned pairs21_sha256 (%)!',
                v_live_pairs21_cnt, v_live_pairs21_sha, trim(v_rel.pairs21_sha256);
        END IF;

        SELECT COUNT(*) INTO v_event_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = NEW.target_run_id
           AND e.approval_id = NEW.approval_id
           AND e.event_type IN ('APPLY', 'APPLY_NOOP')
           AND e.affected_rows = v_ar.inserted_count
           AND e.total_links_after = v_live_links_after;

        IF v_event_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_MISSING_APPLY_EVENT: Expected 1 matching APPLY/APPLY_NOOP audit_event for approval %!',
                NEW.approval_id;
        END IF;

    ELSIF v_rel.operation_code = 'PHASE1_UNDO' THEN
        IF v_live_links_after <> (NEW.baseline_links_count - v_rel.expected_del_count) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_UNDO_COUNT_MISMATCH: baseline=%, expected_del=%, live_after=%!',
                NEW.baseline_links_count, v_rel.expected_del_count, v_live_links_after;
        END IF;

        SELECT COUNT(*) INTO v_remaining_undo_rows
          FROM public.hoi_dap_nguon h
          JOIN audit_ops.audit_created_links c ON c.ma_lien_ket = h.ma_lien_ket
         WHERE c.run_id = v_rel.target_run_id;

        IF v_remaining_undo_rows <> 0 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_INCOMPLETE_UNDO: % created link(s) of run_id % still remain!',
                v_remaining_undo_rows, v_rel.target_run_id;
        END IF;

        SELECT r.pre_target_qa_links INTO v_expected_pre_rows
          FROM audit_ops.audit_runs r
         WHERE r.run_id = v_rel.target_run_id;

        SELECT COUNT(*) INTO v_preserved_pre_rows
          FROM audit_ops.audit_before_image_links b
          JOIN public.hoi_dap_nguon h ON h.ma_lien_ket = b.ma_lien_ket
         WHERE b.run_id = v_rel.target_run_id;

        IF v_preserved_pre_rows IS DISTINCT FROM v_expected_pre_rows THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_PRE_LINKS_DAMAGED: Expected % pre-existing target links, found %!',
                v_expected_pre_rows, v_preserved_pre_rows;
        END IF;

        SELECT COUNT(*) INTO v_event_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = v_rel.target_run_id
           AND e.approval_id = NEW.approval_id
           AND e.event_type IN ('UNDO', 'UNDO_NOOP')
           AND e.affected_rows = v_rel.expected_del_count
           AND e.total_links_after = v_live_links_after;

        IF v_event_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_MISSING_UNDO_EVENT: Expected 1 matching UNDO/UNDO_NOOP audit_event for approval %!',
                NEW.approval_id;
        END IF;
    END IF;

    RETURN NULL;
END;
$fn$;

-- Gắn 14 ENABLE ALWAYS TRIGGER chống sửa/xóa trên cả 7 bảng sổ cái bất biến
DO $install_always_triggers$
DECLARE
    v_tbl TEXT;
BEGIN
    FOREACH v_tbl IN ARRAY ARRAY[
        'approved_releases',
        'consumed_approvals',
        'audit_runs',
        'audit_events',
        'audit_before_image_qa',
        'audit_before_image_links',
        'audit_created_links'
    ] LOOP
        IF NOT EXISTS (
            SELECT 1 FROM pg_trigger tg
            JOIN pg_class c ON c.oid = tg.tgrelid
            JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = 'audit_ops' AND c.relname = v_tbl AND tg.tgname = 'trg_forbid_row_mutation'
        ) THEN
            EXECUTE format(
                'CREATE TRIGGER trg_forbid_row_mutation BEFORE UPDATE OR DELETE ON audit_ops.%I FOR EACH ROW EXECUTE FUNCTION audit_ops.forbid_audit_mutation()',
                v_tbl
            );
        END IF;
        EXECUTE format('ALTER TABLE audit_ops.%I ENABLE ALWAYS TRIGGER trg_forbid_row_mutation', v_tbl);

        IF NOT EXISTS (
            SELECT 1 FROM pg_trigger tg
            JOIN pg_class c ON c.oid = tg.tgrelid
            JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = 'audit_ops' AND c.relname = v_tbl AND tg.tgname = 'trg_forbid_truncate'
        ) THEN
            EXECUTE format(
                'CREATE TRIGGER trg_forbid_truncate BEFORE TRUNCATE ON audit_ops.%I FOR EACH STATEMENT EXECUTE FUNCTION audit_ops.forbid_audit_mutation()',
                v_tbl
            );
        END IF;
        EXECUTE format('ALTER TABLE audit_ops.%I ENABLE ALWAYS TRIGGER trg_forbid_truncate', v_tbl);
    END LOOP;

    -- Gắn ENABLE ALWAYS TRIGGER kiểm định tiêu thụ phê duyệt & hậu kiểm tại thời điểm COMMIT
    DROP TRIGGER IF EXISTS trg_guard_consumed_approvals_insert ON audit_ops.consumed_approvals;
    CREATE TRIGGER trg_guard_consumed_approvals_insert
        BEFORE INSERT ON audit_ops.consumed_approvals
        FOR EACH ROW EXECUTE FUNCTION audit_ops.guard_consumed_approvals_insert();
    ALTER TABLE audit_ops.consumed_approvals ENABLE ALWAYS TRIGGER trg_guard_consumed_approvals_insert;

    DROP TRIGGER IF EXISTS trg_commit_verify_consumed_approval ON audit_ops.consumed_approvals;
    CREATE CONSTRAINT TRIGGER trg_commit_verify_consumed_approval
        AFTER INSERT ON audit_ops.consumed_approvals
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION audit_ops.verify_approved_release_commit();
    ALTER TABLE audit_ops.consumed_approvals ENABLE ALWAYS TRIGGER trg_commit_verify_consumed_approval;

    -- Chặn ghi trực tiếp ngoài giao dịch đã duyệt lên 5 bảng nhật ký con của audit_ops
    FOREACH v_tbl IN ARRAY ARRAY[
        'audit_runs',
        'audit_events',
        'audit_before_image_qa',
        'audit_before_image_links',
        'audit_created_links'
    ] LOOP
        EXECUTE format('DROP TRIGGER IF EXISTS trg_guard_audit_child_insert ON audit_ops.%I', v_tbl);
        EXECUTE format(
            'CREATE TRIGGER trg_guard_audit_child_insert BEFORE INSERT ON audit_ops.%I FOR EACH ROW EXECUTE FUNCTION audit_ops.guard_audit_child_insert()',
            v_tbl
        );
        EXECUTE format('ALTER TABLE audit_ops.%I ENABLE ALWAYS TRIGGER trg_guard_audit_child_insert', v_tbl);
    END LOOP;
END $install_always_triggers$;

RESET ROLE;

-- Gắn ENABLE ALWAYS TRIGGER trên bảng public.hoi_dap_nguon (DBA/chủ bảng cài đặt, utt_migrator KHÔNG THỂ DROP/DISABLE!)
DROP TRIGGER IF EXISTS trg_guard_hoi_dap_nguon_row ON public.hoi_dap_nguon;
CREATE TRIGGER trg_guard_hoi_dap_nguon_row
    BEFORE INSERT OR UPDATE OR DELETE ON public.hoi_dap_nguon
    FOR EACH ROW EXECUTE FUNCTION audit_ops.guard_hoi_dap_nguon_dml();
ALTER TABLE public.hoi_dap_nguon ENABLE ALWAYS TRIGGER trg_guard_hoi_dap_nguon_row;

DROP TRIGGER IF EXISTS trg_guard_hoi_dap_nguon_truncate ON public.hoi_dap_nguon;
CREATE TRIGGER trg_guard_hoi_dap_nguon_truncate
    BEFORE TRUNCATE ON public.hoi_dap_nguon
    FOR EACH STATEMENT EXECUTE FUNCTION audit_ops.guard_hoi_dap_nguon_dml();
ALTER TABLE public.hoi_dap_nguon ENABLE ALWAYS TRIGGER trg_guard_hoi_dap_nguon_truncate;

-- 3. Phân quyền tối thiểu (Least Privilege ACLs) cho utt_migrator
GRANT USAGE ON SCHEMA audit_ops TO utt_migrator;
REVOKE ALL ON ALL TABLES IN SCHEMA audit_ops FROM PUBLIC, utt_migrator, utt_app_runtime;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA audit_ops FROM PUBLIC, utt_migrator, utt_app_runtime;

GRANT SELECT ON
    audit_ops.approval_public_keys,
    audit_ops.approved_releases
TO utt_migrator;

GRANT SELECT, INSERT ON
    audit_ops.consumed_approvals,
    audit_ops.audit_runs,
    audit_ops.audit_events,
    audit_ops.audit_before_image_qa,
    audit_ops.audit_before_image_links,
    audit_ops.audit_created_links
TO utt_migrator;

GRANT USAGE, SELECT ON SEQUENCE audit_ops.audit_events_event_seq_seq TO utt_migrator;
GRANT EXECUTE ON FUNCTION audit_ops.compute_kho_hoi_dap_sha256() TO utt_migrator;

-- Quyền tối thiểu trên schema public cho utt_migrator:
-- TUYỆT ĐỐI KHÔNG CẤP UPDATE/INSERT/DELETE/TRUNCATE TRÊN public.kho_hoi_dap (CHỈ SELECT!)
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM utt_migrator;
GRANT SELECT ON
    public.kho_hoi_dap,
    public.tai_lieu,
    public.phien_ban_tai_lieu,
    public.doan_tai_lieu,
    public.tin_nhan,
    public.phien_hoi_thoai,
    public.trich_dan_tin_nhan
TO utt_migrator;

-- Trên public.hoi_dap_nguon: chỉ cấp SELECT, INSERT, DELETE (0 UPDATE, 0 TRUNCATE), toàn bộ DML chịu sự kiểm soát của ENABLE ALWAYS TRIGGER
GRANT SELECT, INSERT, DELETE ON public.hoi_dap_nguon TO utt_migrator;

-- 4. Phân quyền tối thiểu (Least Privilege ACLs) cho utt_app_runtime (FastAPI: 0 quyền ghi kho tri thức!)
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM utt_app_runtime;
GRANT SELECT ON
    public.bien_the_cau_hoi,
    public.cau_hinh_he_thong,
    public.cau_hoi_kiem_thu,
    public.chu_de_tai_lieu,
    public.doan_tai_lieu,
    public.doi_tuong_nguoi_dung,
    public.hoi_dap_chu_de,
    public.hoi_dap_doi_tuong,
    public.hoi_dap_nguon,
    public.ket_qua_kiem_thu,
    public.kho_hoi_dap,
    public.lich_su_cap_nhat_hoi_dap,
    public.nguoi_dung,
    public.phien_ban_tai_lieu,
    public.sieu_du_lieu_tai_lieu,
    public.tai_lieu,
    public.tai_lieu_chu_de,
    public.tai_lieu_doi_tuong,
    public.tep_tai_lieu,
    public.trang_tai_lieu,
    public.tu_dien_thuat_ngu,
    public.vai_tro,
    public.vai_tro_nguoi_dung
TO utt_app_runtime;

GRANT SELECT, INSERT, UPDATE ON
    public.danh_gia_phan_hoi,
    public.nhat_ky_he_thong,
    public.phien_ho_tro_truc_tiep,
    public.phien_hoi_thoai,
    public.tac_vu_xu_ly,
    public.ticket_ho_tro,
    public.tin_nhan,
    public.tin_nhan_ho_tro,
    public.trang_thai_can_bo,
    public.trich_dan_tin_nhan
TO utt_app_runtime;

GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO utt_app_runtime;

COMMIT;
