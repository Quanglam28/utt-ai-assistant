-- ============================================================================
-- PHASE2C-DBA-D4-GATE.sql
-- Hardens public.tep_tai_lieu + extends audit_ops for PHASE2C_REGISTER_1710_PDF
-- & PHASE2C_UNDO_1710_PDF using dedicated triggers (zero risk to Pha 1..D3 gates).
-- ============================================================================

BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_audit_owner') THEN
        RAISE EXCEPTION 'Missing utt_audit_owner role';
    END IF;
END $$;

-- 1. Extend approved_releases & consumed_approvals operation scopes safely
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
        'PHASE2C_UNDO_ACTIVATE_5QA'::text,
        'PHASE2C_REGISTER_1710_PDF'::text,
        'PHASE2C_UNDO_1710_PDF'::text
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
        OR ((operation_code)::text = 'PHASE2C_REGISTER_1710_PDF'::text AND pairs21_sha256 IS NOT NULL AND target_run_id IS NULL AND expected_del_count IS NULL)
        OR ((operation_code)::text = 'PHASE2C_UNDO_1710_PDF'::text AND target_run_id IS NOT NULL AND expected_del_count = 1)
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
        'PHASE2C_UNDO_ACTIVATE_5QA'::text,
        'PHASE2C_REGISTER_1710_PDF'::text,
        'PHASE2C_UNDO_1710_PDF'::text
    ]));

-- 2. Harden public.tep_tai_lieu schema integrity constraints
ALTER TABLE public.tep_tai_lieu
    DROP CONSTRAINT IF EXISTS tep_tai_lieu_sha256_hex_check,
    DROP CONSTRAINT IF EXISTS tep_tai_lieu_size_pos_check,
    DROP CONSTRAINT IF EXISTS tep_tai_lieu_loai_tep_check,
    DROP CONSTRAINT IF EXISTS tep_tai_lieu_safe_path_check;

ALTER TABLE public.tep_tai_lieu
    ADD CONSTRAINT tep_tai_lieu_sha256_hex_check CHECK (ma_bam_sha256 ~ '^[0-9a-f]{64}$'),
    ADD CONSTRAINT tep_tai_lieu_size_pos_check CHECK (kich_thuoc_bytes > 0),
    ADD CONSTRAINT tep_tai_lieu_loai_tep_check CHECK (loai_tep IN ('pdf', 'docx')),
    ADD CONSTRAINT tep_tai_lieu_safe_path_check CHECK (
        duong_dan_luu ~ '^du_lieu/[A-Za-z0-9_./-]+$'
        AND position('..' IN duong_dan_luu) = 0
    );

-- 3. Immutable audit trail table for registered file records
CREATE TABLE IF NOT EXISTS audit_ops.audit_created_files (
    run_id           UUID NOT NULL REFERENCES audit_ops.audit_runs(run_id),
    ma_tep           UUID NOT NULL,
    phien_ban_id     UUID NOT NULL,
    ma_bam_sha256    VARCHAR(64) NOT NULL,
    kich_thuoc_bytes BIGINT NOT NULL,
    duong_dan_luu    VARCHAR(500) NOT NULL,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (run_id, ma_tep)
);

GRANT SELECT, INSERT ON audit_ops.audit_created_files TO utt_migrator;
GRANT SELECT ON audit_ops.audit_created_files TO utt_audit_owner, utt_approver;
REVOKE UPDATE, DELETE, TRUNCATE ON audit_ops.audit_created_files FROM PUBLIC, utt_migrator, utt_app_runtime;

DROP TRIGGER IF EXISTS trg_forbid_row_mutation ON audit_ops.audit_created_files;
CREATE TRIGGER trg_forbid_row_mutation
    BEFORE UPDATE OR DELETE ON audit_ops.audit_created_files
    FOR EACH ROW EXECUTE FUNCTION audit_ops.forbid_audit_mutation();

DROP TRIGGER IF EXISTS trg_guard_audit_child_insert ON audit_ops.audit_created_files;
CREATE TRIGGER trg_guard_audit_child_insert
    BEFORE INSERT ON audit_ops.audit_created_files
    FOR EACH ROW EXECUTE FUNCTION audit_ops.guard_audit_child_insert();

-- 4. Least-privilege RBAC on public.tep_tai_lieu (runtime strictly read-only; migrator trigger-gated)
REVOKE ALL ON public.tep_tai_lieu FROM PUBLIC;
GRANT SELECT ON public.tep_tai_lieu TO utt_app_runtime, utt_audit_owner, utt_migrator;
GRANT INSERT, DELETE ON public.tep_tai_lieu TO utt_migrator;

-- 5. Dedicated pre-execution & DML triggers for D4 (never bypassing Pha 1..D3 gates)
CREATE OR REPLACE FUNCTION audit_ops.guard_d4_consumed_approvals_insert()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_tep_cnt  INT;
    v_qa_tot   INT;
    v_qa_act   INT;
    v_qa_hold  INT;
    v_lnks     INT;
    v_s52_st   TEXT;
    v_s52_lk   INT;
    v_s91_st   TEXT;
    v_s91_lk   INT;
BEGIN
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_tot, v_qa_act, v_qa_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_lnks FROM public.hoi_dap_nguon;
    SELECT trang_thai_hieu_luc INTO v_s52_st FROM public.kho_hoi_dap WHERE ma_qa = 'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid;
    SELECT COUNT(*) INTO v_s52_lk FROM public.hoi_dap_nguon WHERE qa_id = 'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid;
    SELECT trang_thai_hieu_luc INTO v_s91_st FROM public.kho_hoi_dap WHERE ma_qa = '07185dd2-2d22-4869-91a7-ac3b06b21355'::uuid;
    SELECT COUNT(*) INTO v_s91_lk FROM public.hoi_dap_nguon WHERE qa_id = '07185dd2-2d22-4869-91a7-ac3b06b21355'::uuid;

    IF v_qa_tot <> 150 OR v_qa_act <> 128 OR v_qa_hold <> 22 OR v_lnks <> 175
       OR v_s52_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s52_lk <> 2
       OR v_s91_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s91_lk <> 0 THEN
        RAISE EXCEPTION 'ABORT_D4_BASELINE_QA_DRIFT: tot=%, act=%, hold=%, lnks=%, s52=(%,%), s91=(%,%)!',
            v_qa_tot, v_qa_act, v_qa_hold, v_lnks, v_s52_st, v_s52_lk, v_s91_st, v_s91_lk;
    END IF;

    SELECT COUNT(*) INTO v_tep_cnt FROM public.tep_tai_lieu;
    IF NEW.operation_code = 'PHASE2C_REGISTER_1710_PDF' THEN
        IF v_tep_cnt <> 0 THEN
            RAISE EXCEPTION 'ABORT_D4_BASELINE_TEP_NONZERO: Expected tep_tai_lieu=0, got %!', v_tep_cnt;
        END IF;
    ELSIF NEW.operation_code = 'PHASE2C_UNDO_1710_PDF' THEN
        IF v_tep_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_D4_UNDO_TEP_COUNT: Expected tep_tai_lieu=1, got %!', v_tep_cnt;
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM audit_ops.audit_runs r
             WHERE r.run_id = NEW.target_run_id AND r.plan_code = NEW.plan_code
        ) THEN
            RAISE EXCEPTION 'ABORT_D4_UNDO_MISSING_RUN: %!', NEW.target_run_id;
        END IF;
    END IF;
    RETURN NEW;
END;
$function$;

DROP TRIGGER IF EXISTS trg_guard_d4_consumed_approvals_insert ON audit_ops.consumed_approvals;
CREATE TRIGGER trg_guard_d4_consumed_approvals_insert
    BEFORE INSERT ON audit_ops.consumed_approvals
    FOR EACH ROW
    WHEN (NEW.operation_code IN ('PHASE2C_REGISTER_1710_PDF', 'PHASE2C_UNDO_1710_PDF'))
    EXECUTE FUNCTION audit_ops.guard_d4_consumed_approvals_insert();

CREATE OR REPLACE FUNCTION audit_ops.guard_tep_tai_lieu_dml()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_pb_1710       CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_pdf_sha_1710  CONSTANT TEXT := '1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab';
    v_pdf_bytes     CONSTANT BIGINT := 1021476;
    v_rel           audit_ops.approved_releases%ROWTYPE;
    v_pb_hl         TEXT;
    v_tl_del        BOOLEAN;
    v_tl_sh         TEXT;
BEGIN
    IF TG_OP IN ('UPDATE', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_D4_FORBIDDEN_TEP_OP: % on tep_tai_lieu is forbidden!', TG_OP;
    END IF;

    SELECT r.* INTO v_rel
      FROM audit_ops.consumed_approvals c
      JOIN audit_ops.approved_releases r ON r.approval_id = c.approval_id
     WHERE c.consumed_xid = pg_current_xact_id();

    IF v_rel.approval_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_D4_UNAPPROVED_TEP_DML: Direct % outside approved release is forbidden!', TG_OP;
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF v_rel.operation_code IS DISTINCT FROM 'PHASE2C_REGISTER_1710_PDF' THEN
            RAISE EXCEPTION 'ABORT_D4_WRONG_OP_INSERT: op=%!', v_rel.operation_code;
        END IF;
        IF NEW.phien_ban_id IS DISTINCT FROM v_pb_1710 THEN
            RAISE EXCEPTION 'ABORT_D4_OUT_OF_SCOPE_PHIEN_BAN: Only 1710 phien_ban_id % allowed (got %)!', v_pb_1710, NEW.phien_ban_id;
        END IF;
        IF lower(trim(NEW.ma_bam_sha256)) IS DISTINCT FROM v_pdf_sha_1710
           OR NEW.kich_thuoc_bytes IS DISTINCT FROM v_pdf_bytes
           OR NEW.loai_tep IS DISTINCT FROM 'pdf'
           OR NEW.ten_tep_goc IS DISTINCT FROM 'QUYET_DINH_1710_QD_DHCNGTVT.pdf'
           OR NEW.duong_dan_luu IS DISTINCT FROM 'du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf' THEN
            RAISE EXCEPTION 'ABORT_D4_PDF_METADATA_MISMATCH: File metadata does not match pinned 1710 PDF!';
        END IF;
        SELECT pb.trang_thai_hieu_luc, tl.da_xoa, tl.so_hieu
          INTO v_pb_hl, v_tl_del, v_tl_sh
          FROM public.phien_ban_tai_lieu pb
          JOIN public.tai_lieu tl ON tl.ma_tai_lieu = pb.tai_lieu_id
         WHERE pb.ma_phien_ban = NEW.phien_ban_id;
        IF v_pb_hl IS DISTINCT FROM 'DA_XAC_MINH_HIEU_LUC'
           OR coalesce(v_tl_del, TRUE) IS TRUE
           OR v_tl_sh IS DISTINCT FROM '1710/QĐ-ĐHCNGTVT' THEN
            RAISE EXCEPTION 'ABORT_D4_INVALID_VERSION_STATE: hl=%, del=%, so_hieu=%!', v_pb_hl, v_tl_del, v_tl_sh;
        END IF;
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        IF v_rel.operation_code IS DISTINCT FROM 'PHASE2C_UNDO_1710_PDF' THEN
            RAISE EXCEPTION 'ABORT_D4_WRONG_OP_DELETE: op=%!', v_rel.operation_code;
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM audit_ops.audit_created_files f
             WHERE f.run_id = v_rel.target_run_id AND f.ma_tep = OLD.ma_tep AND f.phien_ban_id = OLD.phien_ban_id
        ) THEN
            RAISE EXCEPTION 'ABORT_D4_UNDO_UNMATCHED_TEP: ma_tep=% not created by run_id=%!', OLD.ma_tep, v_rel.target_run_id;
        END IF;
        RETURN OLD;
    END IF;
    RAISE EXCEPTION 'ABORT_D4_UNEXPECTED_OP: %', TG_OP;
END;
$function$;

DROP TRIGGER IF EXISTS trg_guard_tep_tai_lieu_row ON public.tep_tai_lieu;
CREATE TRIGGER trg_guard_tep_tai_lieu_row
    BEFORE INSERT OR UPDATE OR DELETE ON public.tep_tai_lieu
    FOR EACH ROW EXECUTE FUNCTION audit_ops.guard_tep_tai_lieu_dml();

DROP TRIGGER IF EXISTS trg_guard_tep_tai_lieu_truncate ON public.tep_tai_lieu;
CREATE TRIGGER trg_guard_tep_tai_lieu_truncate
    BEFORE TRUNCATE ON public.tep_tai_lieu
    FOR EACH STATEMENT EXECUTE FUNCTION audit_ops.forbid_audit_mutation();

CREATE OR REPLACE FUNCTION audit_ops.verify_d4_release_commit()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_rel          audit_ops.approved_releases%ROWTYPE;
    v_tep_after    INT;
    v_file_cnt     INT;
    v_ev_cnt       INT;
    v_qa_tot       INT;
    v_qa_act       INT;
    v_qa_hold      INT;
    v_lnks         INT;
    v_s52_st       TEXT;
    v_s52_lk       INT;
    v_s91_st       TEXT;
    v_s91_lk       INT;
BEGIN
    SELECT r.* INTO v_rel FROM audit_ops.approved_releases r WHERE r.approval_id = NEW.approval_id;
    SELECT COUNT(*) INTO v_tep_after FROM public.tep_tai_lieu;
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc='CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc='CHO_RA_SOAT')
      INTO v_qa_tot, v_qa_act, v_qa_hold FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_lnks FROM public.hoi_dap_nguon;
    SELECT trang_thai_hieu_luc INTO v_s52_st FROM public.kho_hoi_dap WHERE ma_qa = 'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid;
    SELECT COUNT(*) INTO v_s52_lk FROM public.hoi_dap_nguon WHERE qa_id = 'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid;
    SELECT trang_thai_hieu_luc INTO v_s91_st FROM public.kho_hoi_dap WHERE ma_qa = '07185dd2-2d22-4869-91a7-ac3b06b21355'::uuid;
    SELECT COUNT(*) INTO v_s91_lk FROM public.hoi_dap_nguon WHERE qa_id = '07185dd2-2d22-4869-91a7-ac3b06b21355'::uuid;

    IF v_qa_tot <> 150 OR v_qa_act <> 128 OR v_qa_hold <> 22 OR v_lnks <> 175
       OR v_s52_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s52_lk <> 2
       OR v_s91_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s91_lk <> 0 THEN
        RAISE EXCEPTION 'ABORT_D4_COMMIT_QA_DRIFT: tot=% act=% hold=% lnks=% s52=(%,%) s91=(%,%)!',
            v_qa_tot, v_qa_act, v_qa_hold, v_lnks, v_s52_st, v_s52_lk, v_s91_st, v_s91_lk;
    END IF;

    IF v_rel.operation_code = 'PHASE2C_REGISTER_1710_PDF' THEN
        IF v_tep_after <> 1 THEN
            RAISE EXCEPTION 'ABORT_D4_COMMIT_TEP_COUNT: Expected 1, got %!', v_tep_after;
        END IF;
        SELECT COUNT(*) INTO v_file_cnt
          FROM audit_ops.audit_created_files f
          JOIN public.tep_tai_lieu t ON t.ma_tep = f.ma_tep
         WHERE f.run_id = NEW.target_run_id
           AND t.phien_ban_id = '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid
           AND t.ma_bam_sha256 = '1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab';
        IF v_file_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_D4_COMMIT_AUDIT_FILE_MISSING: matched=%!', v_file_cnt;
        END IF;
        SELECT COUNT(*) INTO v_ev_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = NEW.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'APPLY' AND e.affected_rows = 1;
        IF v_ev_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_D4_COMMIT_MISSING_APPLY_EVENT!';
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_UNDO_1710_PDF' THEN
        IF v_tep_after <> 0 THEN
            RAISE EXCEPTION 'ABORT_D4_COMMIT_UNDO_TEP_REMAINING: %!', v_tep_after;
        END IF;
        SELECT COUNT(*) INTO v_ev_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = v_rel.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'UNDO' AND e.affected_rows = 1;
        IF v_ev_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_D4_COMMIT_MISSING_UNDO_EVENT!';
        END IF;
    END IF;
    RETURN NULL;
END;
$function$;

DROP TRIGGER IF EXISTS trg_commit_verify_d4_release ON audit_ops.consumed_approvals;
CREATE CONSTRAINT TRIGGER trg_commit_verify_d4_release
    AFTER INSERT ON audit_ops.consumed_approvals
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW
    WHEN (NEW.operation_code IN ('PHASE2C_REGISTER_1710_PDF', 'PHASE2C_UNDO_1710_PDF'))
    EXECUTE FUNCTION audit_ops.verify_d4_release_commit();

COMMIT;
