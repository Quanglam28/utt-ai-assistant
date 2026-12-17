-- ============================================================================
-- PHASE2C-DBA-D3-GATE.sql
-- DBA Gate D3 extending operation_code & strict row/commit triggers for PHASE2C_ACTIVATE_5QA / PHASE2C_UNDO_ACTIVATE_5QA
-- Purpose:
--   1. Extend operation_code to support PHASE2C_REVISE_LINK_QA and PHASE2C_UNDO_REVISE_QA.
--   2. Add audit_ops.audit_before_image_qa_v2 preserving dieu_khoan & so_trang alongside cau_tra_loi.
--   3. Grant utt_migrator column-level UPDATE (cau_tra_loi, dieu_khoan, so_trang, trang_thai_hieu_luc, thoi_gian_cap_nhat)
--      while triggers strictly scope which columns may change per operation_code.
--   4. Extend guard triggers & deferrable commit gate with RAISE EXCEPTION (independent of check_asserts).
-- ============================================================================

BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_audit_owner') THEN
        RAISE EXCEPTION 'Missing utt_audit_owner role';
    END IF;
END $$;

ALTER TABLE audit_ops.approved_releases
    DROP CONSTRAINT IF EXISTS approved_releases_operation_code_check;
ALTER TABLE audit_ops.approved_releases
    ADD CONSTRAINT approved_releases_operation_code_check
    CHECK ((operation_code)::text = ANY (ARRAY[
        'PHASE1_APPLY'::text,
        'PHASE1_UNDO'::text,
        'PHASE2_ACTIVATE_QA'::text,
        'PHASE2_UNDO_QA'::text,
        'PHASE2C_REVISE_LINK_QA'::text,
        'PHASE2C_UNDO_REVISE_QA'::text,
        'PHASE2C_ACTIVATE_5QA'::text,
        'PHASE2C_UNDO_ACTIVATE_5QA'::text
    ]));

ALTER TABLE audit_ops.approved_releases
    DROP CONSTRAINT IF EXISTS approved_releases_check1;
ALTER TABLE audit_ops.approved_releases
    ADD CONSTRAINT approved_releases_check1
    CHECK (
        ((operation_code)::text = 'PHASE1_APPLY'::text AND pairs21_sha256 IS NOT NULL AND target_run_id IS NULL)
        OR ((operation_code)::text = 'PHASE1_UNDO'::text AND target_run_id IS NOT NULL AND expected_del_count IS NOT NULL AND del_links_sha256 IS NOT NULL)
        OR ((operation_code)::text = 'PHASE2_ACTIVATE_QA'::text AND pairs21_sha256 IS NULL AND target_run_id IS NULL)
        OR ((operation_code)::text = 'PHASE2_UNDO_QA'::text AND target_run_id IS NOT NULL AND expected_del_count = 8)
        OR ((operation_code)::text = 'PHASE2C_REVISE_LINK_QA'::text AND pairs21_sha256 IS NOT NULL AND target_run_id IS NULL)
        OR ((operation_code)::text = 'PHASE2C_UNDO_REVISE_QA'::text AND target_run_id IS NOT NULL AND expected_del_count = 18 AND del_links_sha256 IS NOT NULL)
        OR ((operation_code)::text = 'PHASE2C_ACTIVATE_5QA'::text AND pairs21_sha256 IS NOT NULL AND target_run_id IS NULL)
        OR ((operation_code)::text = 'PHASE2C_UNDO_ACTIVATE_5QA'::text AND target_run_id IS NOT NULL AND expected_del_count = 5)
    );

ALTER TABLE audit_ops.consumed_approvals
    DROP CONSTRAINT IF EXISTS consumed_approvals_operation_code_check;
ALTER TABLE audit_ops.consumed_approvals
    ADD CONSTRAINT consumed_approvals_operation_code_check
    CHECK ((operation_code)::text = ANY (ARRAY[
        'PHASE1_APPLY'::text,
        'PHASE1_UNDO'::text,
        'PHASE2_ACTIVATE_QA'::text,
        'PHASE2_UNDO_QA'::text,
        'PHASE2C_REVISE_LINK_QA'::text,
        'PHASE2C_UNDO_REVISE_QA'::text,
        'PHASE2C_ACTIVATE_5QA'::text,
        'PHASE2C_UNDO_ACTIVATE_5QA'::text
    ]));

CREATE TABLE IF NOT EXISTS audit_ops.audit_before_image_qa_v2 (
    run_id               UUID NOT NULL REFERENCES audit_ops.audit_runs(run_id),
    ma_qa                UUID NOT NULL,
    cau_hoi              TEXT NOT NULL,
    cau_tra_loi          TEXT NOT NULL,
    dieu_khoan           VARCHAR NULL,
    so_trang             INTEGER NULL,
    trang_thai_xac_minh  VARCHAR NOT NULL,
    trang_thai_hieu_luc  VARCHAR NOT NULL,
    pham_vi_truy_cap     VARCHAR NOT NULL,
    la_thu_nghiem        BOOLEAN NOT NULL,
    thoi_gian_cap_nhat   TIMESTAMPTZ NOT NULL,
    captured_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (run_id, ma_qa)
);

GRANT SELECT, INSERT ON audit_ops.audit_before_image_qa_v2 TO utt_migrator;
GRANT SELECT ON audit_ops.audit_before_image_qa_v2 TO utt_audit_owner, utt_approver;
REVOKE UPDATE, DELETE, TRUNCATE ON audit_ops.audit_before_image_qa_v2 FROM PUBLIC, utt_migrator, utt_app_runtime;

DROP TRIGGER IF EXISTS trg_forbid_row_mutation ON audit_ops.audit_before_image_qa_v2;
CREATE TRIGGER trg_forbid_row_mutation
    BEFORE UPDATE OR DELETE ON audit_ops.audit_before_image_qa_v2
    FOR EACH ROW EXECUTE FUNCTION audit_ops.forbid_audit_mutation();

DROP TRIGGER IF EXISTS trg_guard_audit_child_insert ON audit_ops.audit_before_image_qa_v2;
CREATE TRIGGER trg_guard_audit_child_insert
    BEFORE INSERT ON audit_ops.audit_before_image_qa_v2
    FOR EACH ROW EXECUTE FUNCTION audit_ops.guard_audit_child_insert();

GRANT SELECT ON public.tai_lieu, public.phien_ban_tai_lieu, public.doan_tai_lieu, public.kho_hoi_dap, public.hoi_dap_nguon
    TO utt_audit_owner;

GRANT UPDATE (cau_tra_loi, dieu_khoan, so_trang, trang_thai_hieu_luc, thoi_gian_cap_nhat)
    ON public.kho_hoi_dap TO utt_migrator;

CREATE OR REPLACE FUNCTION audit_ops.guard_consumed_approvals_insert()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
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
    v_orig_apply    INT;
BEGIN
    IF session_user IS DISTINCT FROM 'utt_migrator' THEN
        RAISE EXCEPTION 'ABORT_GATE_EXECUTOR_ROLE: Only utt_migrator may consume an approved release (got %)!', session_user;
    END IF;

    SELECT r.* INTO v_rel FROM audit_ops.approved_releases r WHERE r.approval_id = NEW.approval_id;
    IF v_rel.approval_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_GATE_UNREGISTERED_APPROVAL: approval_id % missing!', NEW.approval_id;
    END IF;

    SELECT k.enabled INTO v_key_enabled FROM audit_ops.approval_public_keys k WHERE k.key_id = v_rel.key_id;
    IF coalesce(v_key_enabled, FALSE) IS NOT TRUE THEN
        RAISE EXCEPTION 'ABORT_GATE_DISABLED_KEY: key "%" disabled/missing!', v_rel.key_id;
    END IF;

    SELECT system_identifier INTO v_sys_id FROM pg_control_system();
    IF v_rel.target_database IS DISTINCT FROM current_database()
       OR v_rel.system_identifier IS DISTINCT FROM v_sys_id
       OR v_rel.server_port IS DISTINCT FROM inet_server_port() THEN
        RAISE EXCEPTION 'ABORT_GATE_ENV_MISMATCH: (% / % / %) vs (% / % / %)!',
            v_rel.target_database, v_rel.system_identifier, v_rel.server_port,
            current_database(), v_sys_id, inet_server_port();
    END IF;

    IF v_rel.expires_at_epoch <= v_rel.issued_at_epoch
       OR v_now_epoch > v_rel.expires_at_epoch
       OR v_rel.issued_at_epoch > (v_now_epoch + 300) THEN
        RAISE EXCEPTION 'ABORT_GATE_EXPIRED_RELEASE: [%..%] at %!', v_rel.issued_at_epoch, v_rel.expires_at_epoch, v_now_epoch;
    END IF;

    IF v_guc_app IS DISTINCT FROM lower(NEW.approval_id::text)
       OR v_guc_sha IS DISTINCT FROM lower(trim(v_rel.expected_script_sha256))
       OR lower(trim(NEW.script_sha256)) IS DISTINCT FROM lower(trim(v_rel.expected_script_sha256))
       OR NEW.operation_code IS DISTINCT FROM v_rel.operation_code
       OR NEW.plan_code IS DISTINCT FROM v_rel.plan_code
       OR NEW.script_version IS DISTINCT FROM v_rel.script_version THEN
        RAISE EXCEPTION 'ABORT_GATE_ARTIFACT_MISMATCH: approval=%!', NEW.approval_id;
    END IF;

    IF v_rel.operation_code IN ('PHASE1_UNDO', 'PHASE2_UNDO_QA', 'PHASE2C_UNDO_REVISE_QA', 'PHASE2C_UNDO_ACTIVATE_5QA')
       AND NEW.target_run_id IS DISTINCT FROM v_rel.target_run_id THEN
        RAISE EXCEPTION 'ABORT_GATE_UNDO_TARGET_MISMATCH: Expected %, got %!', v_rel.target_run_id, NEW.target_run_id;
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_total, v_qa_active, v_qa_hold
      FROM public.kho_hoi_dap;

    IF v_rel.operation_code IN ('PHASE1_APPLY', 'PHASE1_UNDO', 'PHASE2_ACTIVATE_QA') THEN
        IF v_qa_total <> 150 OR v_qa_active <> 115 OR v_qa_hold <> 35 THEN
            RAISE EXCEPTION 'ABORT_GATE_BASELINE_115_35_VIOLATED: got % (% / %)!', v_qa_total, v_qa_active, v_qa_hold;
        END IF;
    ELSIF v_rel.operation_code IN ('PHASE2_UNDO_QA', 'PHASE2C_REVISE_LINK_QA', 'PHASE2C_UNDO_REVISE_QA', 'PHASE2C_ACTIVATE_5QA') THEN
        IF v_qa_total <> 150 OR v_qa_active <> 123 OR v_qa_hold <> 27 THEN
            RAISE EXCEPTION 'ABORT_GATE_BASELINE_123_27_VIOLATED: got % (% / %)!', v_qa_total, v_qa_active, v_qa_hold;
        END IF;
        IF v_rel.operation_code IN ('PHASE2_UNDO_QA', 'PHASE2C_UNDO_REVISE_QA') THEN
            SELECT COUNT(*) INTO v_orig_apply
              FROM audit_ops.audit_runs r
             WHERE r.run_id = v_rel.target_run_id AND r.plan_code = v_rel.plan_code;
            IF v_orig_apply <> 1 THEN
                RAISE EXCEPTION 'ABORT_GATE_UNDO_MISSING_RUN: %!', v_rel.target_run_id;
            END IF;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_UNDO_ACTIVATE_5QA' THEN
        IF v_qa_total <> 150 OR v_qa_active <> 128 OR v_qa_hold <> 22 THEN
            RAISE EXCEPTION 'ABORT_GATE_BASELINE_128_22_VIOLATED: got % (% / %)!', v_qa_total, v_qa_active, v_qa_hold;
        END IF;
        SELECT COUNT(*) INTO v_orig_apply
          FROM audit_ops.audit_runs r
         WHERE r.run_id = v_rel.target_run_id AND r.plan_code = v_rel.plan_code;
        IF v_orig_apply <> 1 THEN
            RAISE EXCEPTION 'ABORT_GATE_D3_UNDO_MISSING_RUN: %!', v_rel.target_run_id;
        END IF;
    END IF;

    NEW.consumed_by := session_user;
    NEW.consumed_xid := pg_current_xact_id();
    NEW.baseline_links_count := (SELECT COUNT(*) FROM public.hoi_dap_nguon);
    NEW.baseline_qa150_sha256 := audit_ops.compute_kho_hoi_dap_sha256();
    RETURN NEW;
END;
$function$;

CREATE OR REPLACE FUNCTION audit_ops.guard_kho_hoi_dap_p2_dml()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_blocked_stt91 CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';
    v_blocked_stt52 CONSTANT UUID := 'e26da540-1606-4030-bde2-1269a3b7f8dc';
    v_allowed_6qa   CONSTANT UUID[] := ARRAY[
        'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid,
        'da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid,
        '4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid,
        'df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid,
        '56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid,
        'cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid
    ];
    v_allowed_5qa   CONSTANT UUID[] := ARRAY[
        'da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid,
        '4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid,
        'df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid,
        '56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid,
        'cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid
    ];
    v_rel           audit_ops.approved_releases%ROWTYPE;
    v_cons_run_id   UUID;
BEGIN
    IF TG_OP IN ('INSERT', 'DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_FORBIDDEN_KHO_HOI_DAP_OP: % on public.kho_hoi_dap is forbidden!', TG_OP;
    END IF;

    SELECT r.*
      INTO v_rel
      FROM audit_ops.consumed_approvals c
      JOIN audit_ops.approved_releases r ON r.approval_id = c.approval_id
     WHERE c.consumed_xid = pg_current_xact_id();

    SELECT c.target_run_id
      INTO v_cons_run_id
      FROM audit_ops.consumed_approvals c
     WHERE c.consumed_xid = pg_current_xact_id();

    IF v_rel.approval_id IS NULL OR v_rel.operation_code NOT IN (
        'PHASE2_ACTIVATE_QA', 'PHASE2_UNDO_QA', 'PHASE2C_REVISE_LINK_QA', 'PHASE2C_UNDO_REVISE_QA', 'PHASE2C_ACTIVATE_5QA', 'PHASE2C_UNDO_ACTIVATE_5QA'
    ) THEN
        RAISE EXCEPTION 'ABORT_UNAPPROVED_DML_ON_KHO_HOI_DAP: Direct ad-hoc UPDATE outside approved release is forbidden!';
    END IF;

    IF OLD.ma_qa = v_blocked_stt91 THEN
        RAISE EXCEPTION 'ABORT_GATE_STT91_BLOCKED: Modifying blocked STT 91 (%) is forbidden!', v_blocked_stt91;
    END IF;

    IF NEW.ma_qa IS DISTINCT FROM OLD.ma_qa
       OR NEW.cau_hoi IS DISTINCT FROM OLD.cau_hoi
       OR NEW.trang_thai_xac_minh IS DISTINCT FROM OLD.trang_thai_xac_minh
       OR NEW.pham_vi_truy_cap IS DISTINCT FROM OLD.pham_vi_truy_cap
       OR NEW.la_thu_nghiem IS DISTINCT FROM OLD.la_thu_nghiem
       OR NEW.url_nguon IS DISTINCT FROM OLD.url_nguon
       OR NEW.thoi_gian_tao IS DISTINCT FROM OLD.thoi_gian_tao THEN
        RAISE EXCEPTION 'ABORT_IMMUTABLE_QA_CORE_FIELDS_CHANGED: Core fields ma_qa/cau_hoi/xac_minh/pham_vi/thu_nghiem/url/tao cannot change!';
    END IF;

    IF v_rel.operation_code IN ('PHASE2_ACTIVATE_QA', 'PHASE2_UNDO_QA') THEN
        IF NEW.cau_tra_loi IS DISTINCT FROM OLD.cau_tra_loi
           OR NEW.dieu_khoan IS DISTINCT FROM OLD.dieu_khoan
           OR NEW.so_trang IS DISTINCT FROM OLD.so_trang THEN
            RAISE EXCEPTION 'ABORT_P2_IMMUTABLE_QA_FIELDS_CHANGED: Only trang_thai_hieu_luc and thoi_gian_cap_nhat may change in %!', v_rel.operation_code;
        END IF;
        IF v_rel.operation_code = 'PHASE2_ACTIVATE_QA' AND (
            OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
            OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC'
            OR OLD.trang_thai_xac_minh IS DISTINCT FROM 'DA_XAC_MINH'
            OR OLD.la_thu_nghiem IS TRUE
        ) THEN
            RAISE EXCEPTION 'ABORT_P2_INVALID_ACTIVATE_TRANSITION: ma_qa=%!', OLD.ma_qa;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_REVISE_LINK_QA' THEN
        IF OLD.pham_vi_truy_cap IS DISTINCT FROM 'CONG_KHAI' THEN
            RAISE EXCEPTION 'ABORT_P2C_NON_PUBLIC_QA_BLOCKED: Q&A % has pham_vi_truy_cap=%!', OLD.ma_qa, OLD.pham_vi_truy_cap;
        END IF;
        IF NOT (OLD.ma_qa = ANY(v_allowed_6qa)) THEN
            RAISE EXCEPTION 'ABORT_P2C_OUT_OF_SCOPE_QA_UUID: Q&A % is outside approved 6-UUID whitelist!', OLD.ma_qa;
        END IF;
        IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
           OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
           OR OLD.trang_thai_xac_minh IS DISTINCT FROM 'DA_XAC_MINH'
           OR OLD.la_thu_nghiem IS TRUE THEN
            RAISE EXCEPTION 'ABORT_P2C_REVISE_STATUS_VIOLATION: Q&A % must stay CHO_RA_SOAT during PHASE2C_REVISE_LINK_QA!', OLD.ma_qa;
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b
             WHERE b.run_id = v_cons_run_id AND b.ma_qa = OLD.ma_qa
        ) THEN
            RAISE EXCEPTION 'ABORT_P2C_MISSING_BEFORE_IMAGE: Must snapshot Q&A % into audit_before_image_qa_v2 before UPDATE!', OLD.ma_qa;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_UNDO_REVISE_QA' THEN
        IF OLD.pham_vi_truy_cap IS DISTINCT FROM 'CONG_KHAI' THEN
            RAISE EXCEPTION 'ABORT_P2C_NON_PUBLIC_QA_BLOCKED: Q&A % has pham_vi_truy_cap=%!', OLD.ma_qa, OLD.pham_vi_truy_cap;
        END IF;
        IF NOT (OLD.ma_qa = ANY(v_allowed_6qa)) THEN
            RAISE EXCEPTION 'ABORT_P2C_OUT_OF_SCOPE_QA_UUID: Q&A % is outside approved 6-UUID whitelist!', OLD.ma_qa;
        END IF;
        IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
           OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
           OR NOT EXISTS (
               SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b
                WHERE b.run_id = v_rel.target_run_id AND b.ma_qa = OLD.ma_qa
           ) THEN
            RAISE EXCEPTION 'ABORT_P2C_INVALID_UNDO_TRANSITION: ma_qa=% not in target_run_id=%!', OLD.ma_qa, v_rel.target_run_id;
        END IF;
    ELSIF v_rel.operation_code IN ('PHASE2C_ACTIVATE_5QA', 'PHASE2C_UNDO_ACTIVATE_5QA') THEN
        IF OLD.ma_qa = v_blocked_stt52 THEN
            RAISE EXCEPTION 'ABORT_D3_STT52_BLOCKED: STT 52 (%) must stay CHO_RA_SOAT during D3!', v_blocked_stt52;
        END IF;
        IF OLD.pham_vi_truy_cap IS DISTINCT FROM 'CONG_KHAI' THEN
            RAISE EXCEPTION 'ABORT_D3_NON_PUBLIC_QA_BLOCKED: ma_qa=% has pham_vi=%!', OLD.ma_qa, OLD.pham_vi_truy_cap;
        END IF;
        IF NOT (OLD.ma_qa = ANY(v_allowed_5qa)) THEN
            RAISE EXCEPTION 'ABORT_D3_OUT_OF_SCOPE_QA_UUID: Q&A % outside 5-UUID whitelist!', OLD.ma_qa;
        END IF;
        IF NEW.cau_tra_loi IS DISTINCT FROM OLD.cau_tra_loi
           OR NEW.dieu_khoan IS DISTINCT FROM OLD.dieu_khoan
           OR NEW.so_trang IS DISTINCT FROM OLD.so_trang THEN
            RAISE EXCEPTION 'ABORT_D3_IMMUTABLE_CONTENT: Only trang_thai_hieu_luc and thoi_gian_cap_nhat may change in %!', v_rel.operation_code;
        END IF;
        IF v_rel.operation_code = 'PHASE2C_ACTIVATE_5QA' THEN
            IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
               OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC'
               OR OLD.trang_thai_xac_minh IS DISTINCT FROM 'DA_XAC_MINH'
               OR OLD.la_thu_nghiem IS TRUE THEN
                RAISE EXCEPTION 'ABORT_D3_INVALID_ACTIVATE_TRANSITION: ma_qa=%!', OLD.ma_qa;
            END IF;
            IF NOT EXISTS (
                SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b
                 WHERE b.run_id = v_cons_run_id AND b.ma_qa = OLD.ma_qa
            ) THEN
                RAISE EXCEPTION 'ABORT_D3_MISSING_BEFORE_IMAGE: Q&A % must be snapped in audit_before_image_qa_v2 before activation!', OLD.ma_qa;
            END IF;
        ELSE
            IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC'
               OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
               OR NOT EXISTS (
                   SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b
                    WHERE b.run_id = v_rel.target_run_id AND b.ma_qa = OLD.ma_qa
               ) THEN
                RAISE EXCEPTION 'ABORT_D3_INVALID_UNDO_TRANSITION: ma_qa=% not in target_run_id=%!', OLD.ma_qa, v_rel.target_run_id;
            END IF;
        END IF;
    END IF;

    RETURN NEW;
END;
$function$;

CREATE OR REPLACE FUNCTION audit_ops.guard_hoi_dap_nguon_dml()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_tl_1710       CONSTANT UUID := '437e269e-8acc-4cca-8973-aa1cdb9bf4d9';
    v_pb_1710       CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_blocked_stt91 CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';
    v_blocked_stt52 CONSTANT UUID := 'e26da540-1606-4030-bde2-1269a3b7f8dc';
    v_allowed_6qa   CONSTANT UUID[] := ARRAY[
        'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid,
        'da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid,
        '4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid,
        'df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid,
        '56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid,
        'cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid
    ];
    v_allowed_5qa   CONSTANT UUID[] := ARRAY[
        'da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid,
        '4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid,
        'df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid,
        '56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid,
        'cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid
    ];
    v_rel           audit_ops.approved_releases%ROWTYPE;
    v_qa_scope      TEXT;
    v_doc_scope     TEXT;
BEGIN
    IF TG_OP IN ('UPDATE', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_FORBIDDEN_HOI_DAP_NGUON_OP: % forbidden!', TG_OP;
    END IF;

    SELECT r.* INTO v_rel
      FROM audit_ops.consumed_approvals c
      JOIN audit_ops.approved_releases r ON r.approval_id = c.approval_id
     WHERE c.consumed_xid = pg_current_xact_id();

    IF v_rel.approval_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_UNAPPROVED_DML_ON_HOI_DAP_NGUON: Direct % outside release forbidden!', TG_OP;
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF v_rel.operation_code NOT IN ('PHASE1_APPLY', 'PHASE2C_REVISE_LINK_QA') THEN
            RAISE EXCEPTION 'ABORT_WRONG_RELEASE_OP_FOR_INSERT: op=%!', v_rel.operation_code;
        END IF;
        IF NEW.qa_id = v_blocked_stt91 THEN
            RAISE EXCEPTION 'ABORT_GATE_STT91_BLOCKED: Linking STT 91 forbidden!';
        END IF;
        IF v_rel.operation_code = 'PHASE2C_REVISE_LINK_QA' AND NOT (NEW.qa_id = ANY(v_allowed_6qa)) THEN
            RAISE EXCEPTION 'ABORT_P2C_OUT_OF_SCOPE_LINK_QA: qa_id=% outside approved 6-UUID whitelist!', NEW.qa_id;
        END IF;
        IF NEW.tai_lieu_id IS DISTINCT FROM v_tl_1710
           OR NEW.phien_ban_id IS DISTINCT FROM v_pb_1710
           OR NEW.doan_id IS NULL
           OR NEW.so_hieu_van_ban IS DISTINCT FROM '1710/QĐ-ĐHCNGTVT' THEN
            RAISE EXCEPTION 'ABORT_GATE_OUT_OF_SCOPE_LINK: Only 1710/QĐ-ĐHCNGTVT allowed (got tl=%, pb=%, doan=%, sh=%)!',
                NEW.tai_lieu_id, NEW.phien_ban_id, NEW.doan_id, NEW.so_hieu_van_ban;
        END IF;
        SELECT pham_vi_truy_cap INTO v_qa_scope FROM public.kho_hoi_dap WHERE ma_qa = NEW.qa_id;
        SELECT pham_vi_truy_cap INTO v_doc_scope FROM public.tai_lieu WHERE ma_tai_lieu = NEW.tai_lieu_id;
        IF v_qa_scope IS DISTINCT FROM 'CONG_KHAI' OR v_doc_scope IS DISTINCT FROM 'CONG_KHAI' THEN
            RAISE EXCEPTION 'ABORT_GATE_NOI_BO_CAN_BO_FORBIDDEN: Non-public scope detected (qa=%, doc=%)!', v_qa_scope, v_doc_scope;
        END IF;
        IF NOT EXISTS (SELECT 1 FROM public.doan_tai_lieu d WHERE d.ma_doan = NEW.doan_id AND d.phien_ban_id = v_pb_1710) THEN
            RAISE EXCEPTION 'ABORT_GATE_INVALID_CHUNK_1710: doan_id=% not in 1710!', NEW.doan_id;
        END IF;
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        IF v_rel.operation_code NOT IN ('PHASE1_UNDO', 'PHASE2C_UNDO_REVISE_QA') THEN
            RAISE EXCEPTION 'ABORT_WRONG_RELEASE_OP_FOR_DELETE: op=%!', v_rel.operation_code;
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM audit_ops.audit_created_links c
             WHERE c.run_id = v_rel.target_run_id
               AND c.ma_lien_ket = OLD.ma_lien_ket
               AND c.qa_id = OLD.qa_id
               AND c.tai_lieu_id = OLD.tai_lieu_id
               AND c.phien_ban_id = OLD.phien_ban_id
               AND c.doan_id = OLD.doan_id
        ) OR EXISTS (
            SELECT 1 FROM audit_ops.audit_before_image_links b
             WHERE b.run_id = v_rel.target_run_id
               AND b.ma_lien_ket = OLD.ma_lien_ket
        ) THEN
            RAISE EXCEPTION 'ABORT_PROTECTED_BASELINE_LINK: ma_lien_ket=% protected!', OLD.ma_lien_ket;
        END IF;
        RETURN OLD;
    END IF;
    RAISE EXCEPTION 'ABORT_UNEXPECTED_TG_OP: %', TG_OP;
END;
$function$;

CREATE OR REPLACE FUNCTION audit_ops.verify_approved_release_commit()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_tl_1710               CONSTANT UUID := '437e269e-8acc-4cca-8973-aa1cdb9bf4d9';
    v_pb_1710               CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_blocked_stt91         CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';
    v_blocked_stt52         CONSTANT UUID := 'e26da540-1606-4030-bde2-1269a3b7f8dc';
    v_rel                   audit_ops.approved_releases%ROWTYPE;
    v_ar                    audit_ops.audit_runs%ROWTYPE;
    v_qa_total_after        INT;
    v_qa_active_after       INT;
    v_qa_hold_after         INT;
    v_qa150_sha_after       TEXT;
    v_live_links_after      INT;
    v_qa8_cnt               INT;
    v_qa8_sha               TEXT;
    v_qa_cnt                INT;
    v_qa_sha                TEXT;
    v_created_cnt           INT;
    v_created_live_match    INT;
    v_live_pairs21_cnt      INT;
    v_live_pairs21_sha      TEXT;
    v_live_pairs_sha        TEXT;
    v_event_cnt             INT;
    v_remaining_undo_rows   INT;
    v_preserved_pre_rows    INT;
    v_expected_pre_rows     INT;
    v_p2_active_match       INT;
    v_p2_restored_match     INT;
    v_restored_match        INT;
    v_stt91_status          TEXT;
BEGIN
    SELECT r.* INTO v_rel FROM audit_ops.approved_releases r WHERE r.approval_id = NEW.approval_id;
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_total_after, v_qa_active_after, v_qa_hold_after
      FROM public.kho_hoi_dap;

    IF EXISTS (SELECT 1 FROM public.hoi_dap_nguon WHERE qa_id = v_blocked_stt91) THEN
        RAISE EXCEPTION 'ABORT_COMMIT_GATE_STT91_LINKED: Blocked STT 91 must have 0 links!';
    END IF;
    SELECT trang_thai_hieu_luc INTO v_stt91_status FROM public.kho_hoi_dap WHERE ma_qa = v_blocked_stt91;
    IF v_stt91_status IS DISTINCT FROM 'CHO_RA_SOAT' THEN
        RAISE EXCEPTION 'ABORT_COMMIT_GATE_STT91_ACTIVATED: Blocked STT 91 must stay CHO_RA_SOAT!';
    END IF;

    SELECT COUNT(*) INTO v_live_links_after FROM public.hoi_dap_nguon;

    IF v_rel.operation_code IN ('PHASE1_APPLY', 'PHASE1_UNDO') THEN
        v_qa150_sha_after := audit_ops.compute_kho_hoi_dap_sha256();
        IF v_qa_total_after <> 150 OR v_qa_active_after <> 115 OR v_qa_hold_after <> 35 OR v_qa150_sha_after IS DISTINCT FROM trim(NEW.baseline_qa150_sha256) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_QA_MUTATED!';
        END IF;
    END IF;

    IF v_rel.operation_code = 'PHASE1_APPLY' THEN
        SELECT ar.* INTO v_ar FROM audit_ops.audit_runs ar WHERE ar.run_id = NEW.target_run_id AND ar.approval_id = NEW.approval_id;
        IF v_ar.run_id IS NULL THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_MISSING_AUDIT_RUN!'; END IF;
        IF v_ar.pre_total_links <> NEW.baseline_links_count OR v_ar.inserted_count < 0 OR v_ar.inserted_count > 21 OR v_ar.post_total_links <> (NEW.baseline_links_count + v_ar.inserted_count) OR v_live_links_after <> v_ar.post_total_links THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_LINK_COUNT_DRIFT!';
        END IF;
        SELECT COUNT(*), coalesce(encode(sha256(convert_to(string_agg(lower(ma_qa::text), ',' ORDER BY lower(ma_qa::text)), 'UTF8')), 'hex'), '') INTO v_qa8_cnt, v_qa8_sha FROM audit_ops.audit_before_image_qa WHERE run_id = NEW.target_run_id;
        IF v_qa8_cnt <> 8 OR v_qa8_sha IS DISTINCT FROM trim(v_rel.qa8_sha256) THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_QA8_HASH_MISMATCH!'; END IF;
        SELECT COUNT(*) INTO v_created_cnt FROM audit_ops.audit_created_links WHERE run_id = NEW.target_run_id;
        SELECT COUNT(*) INTO v_created_live_match FROM audit_ops.audit_created_links c JOIN public.hoi_dap_nguon h ON h.ma_lien_ket = c.ma_lien_ket AND h.qa_id = c.qa_id AND h.tai_lieu_id = c.tai_lieu_id AND h.phien_ban_id = c.phien_ban_id AND h.doan_id = c.doan_id WHERE c.run_id = NEW.target_run_id;
        IF v_created_cnt <> v_ar.inserted_count OR v_created_live_match <> v_ar.inserted_count THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_UNRECORDED_LINK_DML!'; END IF;
        SELECT COUNT(*), coalesce(encode(sha256(convert_to(string_agg(lower(h.qa_id::text) || ':' || lower(h.doan_id::text) || ':' || lower(h.tai_lieu_id::text) || ':' || lower(h.phien_ban_id::text) || ':p' || d.so_trang::text, '|' ORDER BY lower(h.qa_id::text), lower(h.doan_id::text)), 'UTF8')), 'hex'), '') INTO v_live_pairs21_cnt, v_live_pairs21_sha FROM public.hoi_dap_nguon h JOIN public.doan_tai_lieu d ON d.ma_doan = h.doan_id WHERE h.qa_id IN (SELECT ma_qa FROM audit_ops.audit_before_image_qa WHERE run_id = NEW.target_run_id) AND h.tai_lieu_id = v_tl_1710 AND h.phien_ban_id = v_pb_1710;
        IF v_live_pairs21_cnt <> 21 OR v_live_pairs21_sha IS DISTINCT FROM trim(v_rel.pairs21_sha256) THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_PAIRS21_HASH_MISMATCH!'; END IF;
        SELECT COUNT(*) INTO v_event_cnt FROM audit_ops.audit_events e WHERE e.run_id = NEW.target_run_id AND e.approval_id = NEW.approval_id AND e.event_type IN ('APPLY', 'APPLY_NOOP') AND e.affected_rows = v_ar.inserted_count AND e.total_links_after = v_live_links_after;
        IF v_event_cnt <> 1 THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_MISSING_APPLY_EVENT!'; END IF;
    ELSIF v_rel.operation_code = 'PHASE1_UNDO' THEN
        IF v_live_links_after <> (NEW.baseline_links_count - v_rel.expected_del_count) THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_UNDO_COUNT_MISMATCH!'; END IF;
        SELECT COUNT(*) INTO v_remaining_undo_rows FROM public.hoi_dap_nguon h JOIN audit_ops.audit_created_links c ON c.ma_lien_ket = h.ma_lien_ket WHERE c.run_id = v_rel.target_run_id;
        IF v_remaining_undo_rows <> 0 THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_INCOMPLETE_UNDO!'; END IF;
        SELECT r.pre_target_qa_links INTO v_expected_pre_rows FROM audit_ops.audit_runs r WHERE r.run_id = v_rel.target_run_id;
        SELECT COUNT(*) INTO v_preserved_pre_rows FROM audit_ops.audit_before_image_links b JOIN public.hoi_dap_nguon h ON h.ma_lien_ket = b.ma_lien_ket WHERE b.run_id = v_rel.target_run_id;
        IF v_preserved_pre_rows IS DISTINCT FROM v_expected_pre_rows THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_PRE_LINKS_DAMAGED!'; END IF;
        SELECT COUNT(*) INTO v_event_cnt FROM audit_ops.audit_events e WHERE e.run_id = v_rel.target_run_id AND e.approval_id = NEW.approval_id AND e.event_type IN ('UNDO', 'UNDO_NOOP') AND e.affected_rows = v_rel.expected_del_count AND e.total_links_after = v_live_links_after;
        IF v_event_cnt <> 1 THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_MISSING_UNDO_EVENT!'; END IF;
    ELSIF v_rel.operation_code = 'PHASE2_ACTIVATE_QA' THEN
        IF v_qa_total_after <> 150 OR v_qa_active_after <> 123 OR v_qa_hold_after <> 27 THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_COUNT_MISMATCH!'; END IF;
        IF v_live_links_after IS DISTINCT FROM NEW.baseline_links_count THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_LINKS_CHANGED!'; END IF;
        SELECT ar.* INTO v_ar FROM audit_ops.audit_runs ar WHERE ar.run_id = NEW.target_run_id AND ar.approval_id = NEW.approval_id;
        IF v_ar.run_id IS NULL THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_MISSING_RUN!'; END IF;
        SELECT COUNT(*), coalesce(encode(sha256(convert_to(string_agg(lower(ma_qa::text), ',' ORDER BY lower(ma_qa::text)), 'UTF8')), 'hex'), '') INTO v_qa8_cnt, v_qa8_sha FROM audit_ops.audit_before_image_qa WHERE run_id = NEW.target_run_id;
        IF v_qa8_cnt <> 8 OR v_qa8_sha IS DISTINCT FROM trim(v_rel.qa8_sha256) THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_QA8_MISMATCH!'; END IF;
        SELECT COUNT(*) INTO v_p2_active_match FROM audit_ops.audit_before_image_qa b JOIN public.kho_hoi_dap q ON q.ma_qa = b.ma_qa WHERE b.run_id = NEW.target_run_id AND b.trang_thai_hieu_luc = 'CHO_RA_SOAT' AND q.trang_thai_hieu_luc = 'CON_HIEU_LUC' AND q.cau_hoi = b.cau_hoi AND q.cau_tra_loi = b.cau_tra_loi;
        IF v_p2_active_match <> 8 THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_ACTIVE_MATCH_FAILED!'; END IF;
        SELECT COUNT(*) INTO v_event_cnt FROM audit_ops.audit_events e WHERE e.run_id = NEW.target_run_id AND e.approval_id = NEW.approval_id AND e.event_type = 'APPLY' AND e.affected_rows = 8 AND e.total_links_after = v_live_links_after;
        IF v_event_cnt <> 1 THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_MISSING_EVENT!'; END IF;
    ELSIF v_rel.operation_code = 'PHASE2_UNDO_QA' THEN
        IF v_qa_total_after <> 150 OR v_qa_active_after <> 115 OR v_qa_hold_after <> 35 THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_UNDO_COUNT_MISMATCH!'; END IF;
        IF v_live_links_after IS DISTINCT FROM NEW.baseline_links_count THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_UNDO_LINKS_CHANGED!'; END IF;
        SELECT COUNT(*) INTO v_p2_restored_match FROM audit_ops.audit_before_image_qa b JOIN public.kho_hoi_dap q ON q.ma_qa = b.ma_qa WHERE b.run_id = v_rel.target_run_id AND q.trang_thai_hieu_luc = b.trang_thai_hieu_luc AND q.thoi_gian_cap_nhat = b.thoi_gian_cap_nhat AND q.cau_hoi = b.cau_hoi AND q.cau_tra_loi = b.cau_tra_loi;
        IF v_p2_restored_match <> 8 THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_RESTORE_MISMATCH!'; END IF;
        SELECT COUNT(*) INTO v_event_cnt FROM audit_ops.audit_events e WHERE e.run_id = v_rel.target_run_id AND e.approval_id = NEW.approval_id AND e.event_type = 'UNDO' AND e.affected_rows = 8 AND e.total_links_after = v_live_links_after;
        IF v_event_cnt <> 1 THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_UNDO_MISSING_EVENT!'; END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_REVISE_LINK_QA' THEN
        IF v_qa_total_after <> 150 OR v_qa_active_after <> 123 OR v_qa_hold_after <> 27 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2C_COUNT_MISMATCH: got % (% / %)!', v_qa_total_after, v_qa_active_after, v_qa_hold_after;
        END IF;
        IF v_live_links_after IS DISTINCT FROM (NEW.baseline_links_count + 18) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2C_LINKS_MISMATCH: after=% != baseline+18=%!', v_live_links_after, NEW.baseline_links_count + 18;
        END IF;

        SELECT ar.* INTO v_ar FROM audit_ops.audit_runs ar WHERE ar.run_id = NEW.target_run_id AND ar.approval_id = NEW.approval_id;
        IF v_ar.run_id IS NULL THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2C_MISSING_RUN!';
        END IF;

        SELECT COUNT(*),
               coalesce(encode(sha256(convert_to(string_agg(lower(ma_qa::text), ',' ORDER BY lower(ma_qa::text)), 'UTF8')), 'hex'), '')
          INTO v_qa_cnt, v_qa_sha
          FROM audit_ops.audit_before_image_qa_v2 WHERE run_id = NEW.target_run_id;
        IF v_qa_cnt <> 6 OR v_qa_sha IS DISTINCT FROM trim(v_rel.qa8_sha256) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2C_QA6_MISMATCH: cnt=%, sha=% != %!', v_qa_cnt, v_qa_sha, trim(v_rel.qa8_sha256);
        END IF;

        SELECT COUNT(*) INTO v_created_cnt FROM audit_ops.audit_created_links WHERE run_id = NEW.target_run_id;
        SELECT COUNT(*) INTO v_created_live_match
          FROM audit_ops.audit_created_links c
          JOIN public.hoi_dap_nguon h ON h.ma_lien_ket = c.ma_lien_ket
         WHERE c.run_id = NEW.target_run_id AND h.qa_id = c.qa_id AND h.doan_id = c.doan_id;
        SELECT coalesce(encode(sha256(convert_to(string_agg(lower(qa_id::text) || ':' || lower(doan_id::text), ',' ORDER BY lower(qa_id::text) || ':' || lower(doan_id::text)), 'UTF8')), 'hex'), '')
          INTO v_live_pairs_sha
          FROM audit_ops.audit_created_links WHERE run_id = NEW.target_run_id;
        IF v_created_cnt <> 18 OR v_created_live_match <> 18 OR v_live_pairs_sha IS DISTINCT FROM trim(v_rel.pairs21_sha256) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2C_LINKS18_MISMATCH: cnt=%, match=%, sha=%!', v_created_cnt, v_created_live_match, v_live_pairs_sha;
        END IF;

        SELECT COUNT(*) INTO v_event_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = NEW.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'APPLY' AND e.affected_rows = 24 AND e.total_links_after = v_live_links_after;
        IF v_event_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2C_MISSING_EVENT!';
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_UNDO_REVISE_QA' THEN
        IF v_qa_total_after <> 150 OR v_qa_active_after <> 123 OR v_qa_hold_after <> 27 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2C_UNDO_COUNT_MISMATCH!';
        END IF;
        IF v_live_links_after IS DISTINCT FROM (NEW.baseline_links_count - 18) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2C_UNDO_LINKS_MISMATCH: after=% vs expected=%!', v_live_links_after, NEW.baseline_links_count - 18;
        END IF;
        SELECT COUNT(*) INTO v_remaining_undo_rows
          FROM public.hoi_dap_nguon h JOIN audit_ops.audit_created_links c ON c.ma_lien_ket = h.ma_lien_ket
         WHERE c.run_id = v_rel.target_run_id;
        IF v_remaining_undo_rows <> 0 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2C_UNDO_LINKS_REMAINING: %!', v_remaining_undo_rows;
        END IF;
        SELECT coalesce(encode(sha256(convert_to(string_agg(lower(ma_lien_ket::text), ',' ORDER BY lower(ma_lien_ket::text)), 'UTF8')), 'hex'), '')
          INTO v_live_pairs_sha
          FROM audit_ops.audit_created_links WHERE run_id = v_rel.target_run_id;
        IF v_live_pairs_sha IS DISTINCT FROM trim(v_rel.del_links_sha256) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2C_UNDO_DEL_HASH_MISMATCH: % != %!', v_live_pairs_sha, trim(v_rel.del_links_sha256);
        END IF;
        SELECT COUNT(*) INTO v_restored_match
          FROM audit_ops.audit_before_image_qa_v2 b
          JOIN public.kho_hoi_dap q ON q.ma_qa = b.ma_qa
         WHERE b.run_id = v_rel.target_run_id
           AND q.cau_tra_loi = b.cau_tra_loi
           AND q.dieu_khoan IS NOT DISTINCT FROM b.dieu_khoan
           AND q.so_trang IS NOT DISTINCT FROM b.so_trang
           AND q.thoi_gian_cap_nhat = b.thoi_gian_cap_nhat
           AND q.trang_thai_hieu_luc = b.trang_thai_hieu_luc;
        IF v_restored_match <> 6 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2C_UNDO_QA_MISMATCH: restored=%/6!', v_restored_match;
        END IF;
        SELECT COUNT(*) INTO v_event_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = v_rel.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'UNDO' AND e.affected_rows = 24 AND e.total_links_after = v_live_links_after;
        IF v_event_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2C_UNDO_MISSING_EVENT!';
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_ACTIVATE_5QA' THEN
        IF v_qa_total_after <> 150 OR v_qa_active_after <> 128 OR v_qa_hold_after <> 22 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_D3_COUNT_MISMATCH: Expected 150 (128/22), got % (% / %)!',
                v_qa_total_after, v_qa_active_after, v_qa_hold_after;
        END IF;
        IF v_live_links_after IS DISTINCT FROM NEW.baseline_links_count THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_D3_LINKS_CHANGED: % != %!', v_live_links_after, NEW.baseline_links_count;
        END IF;
        IF (SELECT trang_thai_hieu_luc FROM public.kho_hoi_dap WHERE ma_qa = v_blocked_stt52) IS DISTINCT FROM 'CHO_RA_SOAT'
           OR (SELECT COUNT(*) FROM public.hoi_dap_nguon WHERE qa_id = v_blocked_stt52) <> 2 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_D3_STT52_TAMPERED: STT 52 must remain CHO_RA_SOAT with 2 links!';
        END IF;
        SELECT ar.* INTO v_ar FROM audit_ops.audit_runs ar WHERE ar.run_id = NEW.target_run_id AND ar.approval_id = NEW.approval_id;
        IF v_ar.run_id IS NULL THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_D3_MISSING_RUN!';
        END IF;
        SELECT COUNT(*),
               coalesce(encode(sha256(convert_to(string_agg(lower(ma_qa::text), ',' ORDER BY lower(ma_qa::text)), 'UTF8')), 'hex'), '')
          INTO v_qa_cnt, v_qa_sha
          FROM audit_ops.audit_before_image_qa_v2 WHERE run_id = NEW.target_run_id;
        IF v_qa_cnt <> 5 OR v_qa_sha IS DISTINCT FROM trim(v_rel.qa8_sha256) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_D3_QA5_MISMATCH: cnt=%, sha=% != %!', v_qa_cnt, v_qa_sha, trim(v_rel.qa8_sha256);
        END IF;
        SELECT COUNT(*),
               coalesce(encode(sha256(convert_to(string_agg(
                   lower(qa_id::text) || ':' || lower(tai_lieu_id::text) || ':' || lower(phien_ban_id::text) || ':' || lower(doan_id::text) || ':' || so_hieu_van_ban,
                   ',' ORDER BY lower(qa_id::text) || ':' || lower(tai_lieu_id::text) || ':' || lower(phien_ban_id::text) || ':' || lower(doan_id::text) || ':' || so_hieu_van_ban
               ), 'UTF8')), 'hex'), '')
          INTO v_created_cnt, v_live_pairs_sha
          FROM public.hoi_dap_nguon
         WHERE qa_id IN (SELECT ma_qa FROM audit_ops.audit_before_image_qa_v2 WHERE run_id = NEW.target_run_id);
        IF v_created_cnt <> 16 OR v_live_pairs_sha IS DISTINCT FROM trim(v_rel.pairs21_sha256) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_D3_LINKS16_MISMATCH: cnt=%, sha=% != %!', v_created_cnt, v_live_pairs_sha, trim(v_rel.pairs21_sha256);
        END IF;
        SELECT COUNT(*) INTO v_p2_active_match
          FROM audit_ops.audit_before_image_qa_v2 b
          JOIN public.kho_hoi_dap q ON q.ma_qa = b.ma_qa
         WHERE b.run_id = NEW.target_run_id
           AND b.trang_thai_hieu_luc = 'CHO_RA_SOAT'
           AND q.trang_thai_hieu_luc = 'CON_HIEU_LUC'
           AND q.cau_hoi = b.cau_hoi
           AND q.cau_tra_loi = b.cau_tra_loi
           AND q.dieu_khoan IS NOT DISTINCT FROM b.dieu_khoan
           AND q.so_trang IS NOT DISTINCT FROM b.so_trang;
        IF v_p2_active_match <> 5 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_D3_ACTIVE_MATCH_FAILED: matched=%/5!', v_p2_active_match;
        END IF;
        SELECT COUNT(*) INTO v_event_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = NEW.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'APPLY' AND e.affected_rows = 5 AND e.total_links_after = v_live_links_after;
        IF v_event_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_D3_MISSING_EVENT!';
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_UNDO_ACTIVATE_5QA' THEN
        IF v_qa_total_after <> 150 OR v_qa_active_after <> 123 OR v_qa_hold_after <> 27 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_D3_UNDO_COUNT_MISMATCH: Expected 150 (123/27), got % (% / %)!',
                v_qa_total_after, v_qa_active_after, v_qa_hold_after;
        END IF;
        IF v_live_links_after IS DISTINCT FROM NEW.baseline_links_count THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_D3_UNDO_LINKS_CHANGED!';
        END IF;
        SELECT COUNT(*) INTO v_restored_match
          FROM audit_ops.audit_before_image_qa_v2 b
          JOIN public.kho_hoi_dap q ON q.ma_qa = b.ma_qa
         WHERE b.run_id = v_rel.target_run_id
           AND q.trang_thai_hieu_luc = b.trang_thai_hieu_luc
           AND q.thoi_gian_cap_nhat = b.thoi_gian_cap_nhat
           AND q.cau_hoi = b.cau_hoi
           AND q.cau_tra_loi = b.cau_tra_loi
           AND q.dieu_khoan IS NOT DISTINCT FROM b.dieu_khoan
           AND q.so_trang IS NOT DISTINCT FROM b.so_trang;
        IF v_restored_match <> 5 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_D3_UNDO_RESTORE_MISMATCH: restored=%/5!', v_restored_match;
        END IF;
        SELECT COUNT(*) INTO v_event_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = v_rel.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'UNDO' AND e.affected_rows = 5 AND e.total_links_after = v_live_links_after;
        IF v_event_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_D3_UNDO_MISSING_EVENT!';
        END IF;
    END IF;

    RETURN NULL;
END;
$function$;

COMMIT;
