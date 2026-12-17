-- ============================================================================
-- PHASE2C-DBA-D5D2-GATE.sql (DRAFT FOR ISOLATED 5438 VERIFICATION)
-- Extends audit_ops RBAC & PostgreSQL SECURITY DEFINER triggers for
-- PHASE2C_D5D2_B2_APPLY and PHASE2C_D5D2_B2_UNDO (3 Group B2 512 Q&As ->
-- CHO_RA_SOAT & removal of their 3 ungrounded 512 links: 183 -> 180).
-- Preserves all Pha 1..D5 invariants, STT 52/91, 4030 (12 links), 4 Group A
-- links, least-privilege RBAC, and RAISE EXCEPTION checks (asserts=off safe).
-- ============================================================================

BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_audit_owner')
       OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_migrator')
       OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_app_runtime') THEN
        RAISE EXCEPTION 'ABORT_D5D2_GATE_MISSING_ROLES';
    END IF;
END $$;

-- 1. Extend approved_releases & consumed_approvals operation constraints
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
        'PHASE2C_UNDO_1710_PDF'::text,
        'PHASE2C_D5_4030_APPLY'::text,
        'PHASE2C_D5_4030_UNDO'::text,
        'PHASE2C_D5D2_B2_APPLY'::text,
        'PHASE2C_D5D2_B2_UNDO'::text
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
        OR ((operation_code)::text = 'PHASE2C_D5_4030_APPLY'::text AND pairs21_sha256 IS NOT NULL AND target_run_id IS NULL AND expected_del_count IS NULL)
        OR ((operation_code)::text = 'PHASE2C_D5_4030_UNDO'::text AND target_run_id IS NOT NULL AND expected_del_count = 12 AND del_links_sha256 IS NOT NULL)
        OR ((operation_code)::text = 'PHASE2C_D5D2_B2_APPLY'::text AND pairs21_sha256 IS NULL AND target_run_id IS NULL AND expected_del_count = 3 AND del_links_sha256 IS NOT NULL)
        OR ((operation_code)::text = 'PHASE2C_D5D2_B2_UNDO'::text AND pairs21_sha256 IS NULL AND target_run_id IS NOT NULL AND expected_del_count = 3 AND del_links_sha256 IS NOT NULL)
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
        'PHASE2C_UNDO_1710_PDF'::text,
        'PHASE2C_D5_4030_APPLY'::text,
        'PHASE2C_D5_4030_UNDO'::text,
        'PHASE2C_D5D2_B2_APPLY'::text,
        'PHASE2C_D5D2_B2_UNDO'::text
    ]));

-- 2. Scoped pre-execution baseline trigger for D5d-2
CREATE OR REPLACE FUNCTION audit_ops.guard_d5d2_consumed_approvals_insert()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_old_512_tl    CONSTANT UUID := 'f4346f0f-fa42-4e6b-bdfd-f65ba0ab36fe';
    v_qa_tot        INT;
    v_qa_act        INT;
    v_qa_hold       INT;
    v_lnks          INT;
    v_tep_cnt       INT;
    v_tl_cnt        INT;
    v_s52_st        TEXT;
    v_s52_lk        INT;
    v_s91_st        TEXT;
    v_s91_lk        INT;
    v_b2_ready_cnt  INT;
    v_b2_links_cnt  INT;
    v_4030_links    INT;
    v_grpa_links    INT;
BEGIN
    IF trim(coalesce(NEW.operation_code, '')) NOT IN ('PHASE2C_D5D2_B2_APPLY', 'PHASE2C_D5D2_B2_UNDO') THEN
        RAISE EXCEPTION 'ABORT_D5D2_UNEXPECTED_OP: %', NEW.operation_code;
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_tot, v_qa_act, v_qa_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_lnks FROM public.hoi_dap_nguon;
    SELECT COUNT(*) INTO v_tep_cnt FROM public.tep_tai_lieu;
    SELECT COUNT(*) INTO v_tl_cnt FROM public.tai_lieu;
    SELECT trang_thai_hieu_luc INTO v_s52_st FROM public.kho_hoi_dap WHERE ma_qa = 'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid;
    SELECT COUNT(*) INTO v_s52_lk FROM public.hoi_dap_nguon WHERE qa_id = 'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid;
    SELECT trang_thai_hieu_luc INTO v_s91_st FROM public.kho_hoi_dap WHERE ma_qa = '07185dd2-2d22-4869-91a7-ac3b06b21355'::uuid;
    SELECT COUNT(*) INTO v_s91_lk FROM public.hoi_dap_nguon WHERE qa_id = '07185dd2-2d22-4869-91a7-ac3b06b21355'::uuid;
    SELECT COUNT(*) INTO v_4030_links FROM public.hoi_dap_nguon WHERE tai_lieu_id = '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid;
    SELECT COUNT(*) INTO v_grpa_links
      FROM public.hoi_dap_nguon
     WHERE tai_lieu_id = v_old_512_tl
       AND qa_id = ANY (ARRAY[
           '0075b5f1-8805-4135-bf91-a815185d060f'::uuid,
           '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid,
           '3a260751-0691-4ad7-ac56-071326596a3c'::uuid,
           'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid
       ]);

    IF v_qa_tot <> 150 OR v_tep_cnt <> 2 OR v_tl_cnt <> 30
       OR v_s52_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s52_lk <> 2
       OR v_s91_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s91_lk <> 0
       OR v_4030_links <> 12 OR v_grpa_links <> 4 THEN
        RAISE EXCEPTION 'ABORT_D5D2_BASELINE_INVARIANT_DRIFT: tot=% tep=% tl=% s52=(%,%) s91=(%,%) l4030=% grpa=%!',
            v_qa_tot, v_tep_cnt, v_tl_cnt, v_s52_st, v_s52_lk, v_s91_st, v_s91_lk, v_4030_links, v_grpa_links;
    END IF;

    IF NEW.operation_code = 'PHASE2C_D5D2_B2_APPLY' THEN
        IF v_qa_act <> 128 OR v_qa_hold <> 22 OR v_lnks <> 183 THEN
            RAISE EXCEPTION 'ABORT_D5D2_APPLY_BASELINE_COUNT: act=%, hold=%, lnks=%!', v_qa_act, v_qa_hold, v_lnks;
        END IF;
        SELECT COUNT(*) INTO v_b2_ready_cnt
          FROM public.kho_hoi_dap
         WHERE ma_qa = ANY (ARRAY[
             '6e15d902-a949-4541-bfd8-6ed22c1e522d'::uuid,
             '7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0'::uuid,
             'a4b694c8-56a9-40b8-a026-7187eaa4d08f'::uuid
         ])
           AND trang_thai_hieu_luc = 'CON_HIEU_LUC'
           AND trang_thai_xac_minh = 'DA_XAC_MINH'
           AND pham_vi_truy_cap = 'CONG_KHAI'
           AND la_thu_nghiem = FALSE;
        IF v_b2_ready_cnt <> 3 THEN
            RAISE EXCEPTION 'ABORT_D5D2_APPLY_B2_QA_NOT_READY: %/3!', v_b2_ready_cnt;
        END IF;
        SELECT COUNT(*) INTO v_b2_links_cnt
          FROM public.hoi_dap_nguon
         WHERE ma_lien_ket = ANY (ARRAY[
             '02834934-d0ca-4599-8c9a-73c48ec6df7a'::uuid,
             '7dd3c2cc-166e-44c9-89ad-960ab020db59'::uuid,
             'c0f535b2-7df7-4ad6-8699-715d5884be98'::uuid
         ])
           AND tai_lieu_id = v_old_512_tl
           AND qa_id = ANY (ARRAY[
               '6e15d902-a949-4541-bfd8-6ed22c1e522d'::uuid,
               '7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0'::uuid,
               'a4b694c8-56a9-40b8-a026-7187eaa4d08f'::uuid
           ]);
        IF v_b2_links_cnt <> 3 THEN
            RAISE EXCEPTION 'ABORT_D5D2_APPLY_B2_LINKS_MISMATCH: %/3!', v_b2_links_cnt;
        END IF;
    ELSIF NEW.operation_code = 'PHASE2C_D5D2_B2_UNDO' THEN
        IF v_qa_act <> 125 OR v_qa_hold <> 25 OR v_lnks <> 180 THEN
            RAISE EXCEPTION 'ABORT_D5D2_UNDO_BASELINE_COUNT: act=%, hold=%, lnks=%!', v_qa_act, v_qa_hold, v_lnks;
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM audit_ops.audit_runs r
             WHERE r.run_id = NEW.target_run_id AND r.plan_code = NEW.plan_code AND r.execution_mode = 'PHASE2C_D5D2_B2_APPLY'
        ) THEN
            RAISE EXCEPTION 'ABORT_D5D2_UNDO_MISSING_APPLY_RUN: %!', NEW.target_run_id;
        END IF;
    END IF;
    RETURN NEW;
END;
$function$;

DROP TRIGGER IF EXISTS trg_guard_d5d2_consumed_approvals_insert ON audit_ops.consumed_approvals;
CREATE TRIGGER trg_guard_d5d2_consumed_approvals_insert
    BEFORE INSERT ON audit_ops.consumed_approvals
    FOR EACH ROW
    WHEN (NEW.operation_code IN ('PHASE2C_D5D2_B2_APPLY', 'PHASE2C_D5D2_B2_UNDO'))
    EXECUTE FUNCTION audit_ops.guard_d5d2_consumed_approvals_insert();

-- 3. Extend guard_kho_hoi_dap_p2_dml to support PHASE2C_D5D2_B2_APPLY & PHASE2C_D5D2_B2_UNDO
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
    v_allowed_4qa_d5 CONSTANT UUID[] := ARRAY[
        '22ab2d84-71df-4be4-ba03-455f87f957c3'::uuid,
        'baec2afa-4ffd-43ce-92ed-3cf0b61618ac'::uuid,
        'e00f0bf3-70aa-4128-bb77-7592742da8cc'::uuid,
        'ef22787d-14cc-49ea-9fce-505134dd2e91'::uuid
    ];
    v_allowed_3qa_b2 CONSTANT UUID[] := ARRAY[
        '6e15d902-a949-4541-bfd8-6ed22c1e522d'::uuid,
        '7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0'::uuid,
        'a4b694c8-56a9-40b8-a026-7187eaa4d08f'::uuid
    ];
    v_rel           audit_ops.approved_releases%ROWTYPE;
    v_cons_run_id   UUID;
BEGIN
    IF TG_OP IN ('INSERT', 'DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_FORBIDDEN_KHO_HOI_DAP_OP: % on public.kho_hoi_dap is forbidden!', TG_OP;
    END IF;

    SELECT r.* INTO v_rel
      FROM audit_ops.consumed_approvals c
      JOIN audit_ops.approved_releases r ON r.approval_id = c.approval_id
     WHERE c.consumed_xid = pg_current_xact_id();

    SELECT c.target_run_id INTO v_cons_run_id
      FROM audit_ops.consumed_approvals c
     WHERE c.consumed_xid = pg_current_xact_id();

    IF v_rel.approval_id IS NULL OR v_rel.operation_code NOT IN (
        'PHASE2_ACTIVATE_QA', 'PHASE2_UNDO_QA',
        'PHASE2C_REVISE_LINK_QA', 'PHASE2C_UNDO_REVISE_QA',
        'PHASE2C_ACTIVATE_5QA', 'PHASE2C_UNDO_ACTIVATE_5QA',
        'PHASE2C_D5_4030_APPLY', 'PHASE2C_D5_4030_UNDO',
        'PHASE2C_D5D2_B2_APPLY', 'PHASE2C_D5D2_B2_UNDO'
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
            RAISE EXCEPTION 'ABORT_P2_IMMUTABLE_QA_FIELDS_CHANGED';
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_REVISE_LINK_QA' THEN
        IF OLD.pham_vi_truy_cap IS DISTINCT FROM 'CONG_KHAI' OR NOT (OLD.ma_qa = ANY(v_allowed_6qa))
           OR OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT' OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
           OR OLD.trang_thai_xac_minh IS DISTINCT FROM 'DA_XAC_MINH' OR OLD.la_thu_nghiem IS TRUE THEN
            RAISE EXCEPTION 'ABORT_P2C_REVISE_VIOLATION: ma_qa=%!', OLD.ma_qa;
        END IF;
        IF NOT EXISTS (SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b WHERE b.run_id = v_cons_run_id AND b.ma_qa = OLD.ma_qa) THEN
            RAISE EXCEPTION 'ABORT_P2C_MISSING_BEFORE_IMAGE: ma_qa=%!', OLD.ma_qa;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_UNDO_REVISE_QA' THEN
        IF OLD.pham_vi_truy_cap IS DISTINCT FROM 'CONG_KHAI' OR NOT (OLD.ma_qa = ANY(v_allowed_6qa))
           OR OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT' OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
           OR NOT EXISTS (SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b WHERE b.run_id = v_rel.target_run_id AND b.ma_qa = OLD.ma_qa) THEN
            RAISE EXCEPTION 'ABORT_P2C_INVALID_UNDO_TRANSITION: ma_qa=%!', OLD.ma_qa;
        END IF;
    ELSIF v_rel.operation_code IN ('PHASE2C_ACTIVATE_5QA', 'PHASE2C_UNDO_ACTIVATE_5QA') THEN
        IF OLD.ma_qa = v_blocked_stt52 OR OLD.pham_vi_truy_cap IS DISTINCT FROM 'CONG_KHAI' OR NOT (OLD.ma_qa = ANY(v_allowed_5qa)) THEN
            RAISE EXCEPTION 'ABORT_D3_SCOPE_VIOLATION: ma_qa=%!', OLD.ma_qa;
        END IF;
        IF NEW.cau_tra_loi IS DISTINCT FROM OLD.cau_tra_loi OR NEW.dieu_khoan IS DISTINCT FROM OLD.dieu_khoan OR NEW.so_trang IS DISTINCT FROM OLD.so_trang THEN
            RAISE EXCEPTION 'ABORT_D3_IMMUTABLE_CONTENT!';
        END IF;
        IF v_rel.operation_code = 'PHASE2C_ACTIVATE_5QA' THEN
            IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT' OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC'
               OR NOT EXISTS (SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b WHERE b.run_id = v_cons_run_id AND b.ma_qa = OLD.ma_qa) THEN
                RAISE EXCEPTION 'ABORT_D3_INVALID_ACTIVATE_TRANSITION: ma_qa=%!', OLD.ma_qa;
            END IF;
        ELSE
            IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC' OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
               OR NOT EXISTS (SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b WHERE b.run_id = v_rel.target_run_id AND b.ma_qa = OLD.ma_qa) THEN
                RAISE EXCEPTION 'ABORT_D3_INVALID_UNDO_TRANSITION: ma_qa=%!', OLD.ma_qa;
            END IF;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D5_4030_APPLY' THEN
        IF OLD.ma_qa = v_blocked_stt52 OR OLD.pham_vi_truy_cap IS DISTINCT FROM 'CONG_KHAI' THEN
            RAISE EXCEPTION 'ABORT_D5_OUT_OF_SCOPE_OR_NONPUBLIC_QA: ma_qa=%!', OLD.ma_qa;
        END IF;
        IF NOT (OLD.ma_qa = ANY(v_allowed_4qa_d5)) THEN
            RAISE EXCEPTION 'ABORT_D5_OUT_OF_SCOPE_QA_UUID: Q&A % outside pinned 4-UUID HBKKHT whitelist!', OLD.ma_qa;
        END IF;
        IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC'
           OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC'
           OR OLD.trang_thai_xac_minh IS DISTINCT FROM 'DA_XAC_MINH'
           OR OLD.la_thu_nghiem IS TRUE THEN
            RAISE EXCEPTION 'ABORT_D5_STATUS_VIOLATION: ma_qa=%!', OLD.ma_qa;
        END IF;
        IF NOT EXISTS (SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b WHERE b.run_id = v_cons_run_id AND b.ma_qa = OLD.ma_qa) THEN
            RAISE EXCEPTION 'ABORT_D5_MISSING_QA_BEFORE_IMAGE: ma_qa=%!', OLD.ma_qa;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D5_4030_UNDO' THEN
        IF NOT (OLD.ma_qa = ANY(v_allowed_4qa_d5)) THEN
            RAISE EXCEPTION 'ABORT_D5_UNDO_OUT_OF_SCOPE_QA: ma_qa=%!', OLD.ma_qa;
        END IF;
        IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC' OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC' THEN
            RAISE EXCEPTION 'ABORT_D5_UNDO_STATUS_VIOLATION: ma_qa=%!', OLD.ma_qa;
        END IF;
        IF NOT EXISTS (SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b WHERE b.run_id = v_rel.target_run_id AND b.ma_qa = OLD.ma_qa) THEN
            RAISE EXCEPTION 'ABORT_D5_UNDO_MISSING_BEFORE_IMAGE: ma_qa=% not in run=%!', OLD.ma_qa, v_rel.target_run_id;
        END IF;
    ELSIF v_rel.operation_code IN ('PHASE2C_D5D2_B2_APPLY', 'PHASE2C_D5D2_B2_UNDO') THEN
        IF OLD.ma_qa = v_blocked_stt52 OR OLD.pham_vi_truy_cap IS DISTINCT FROM 'CONG_KHAI' OR NOT (OLD.ma_qa = ANY(v_allowed_3qa_b2)) THEN
            RAISE EXCEPTION 'ABORT_D5D2_OUT_OF_SCOPE_QA: ma_qa=%!', OLD.ma_qa;
        END IF;
        IF NEW.cau_tra_loi IS DISTINCT FROM OLD.cau_tra_loi
           OR NEW.dieu_khoan IS DISTINCT FROM OLD.dieu_khoan
           OR NEW.so_trang IS DISTINCT FROM OLD.so_trang THEN
            RAISE EXCEPTION 'ABORT_D5D2_IMMUTABLE_CONTENT!';
        END IF;
        IF v_rel.operation_code = 'PHASE2C_D5D2_B2_APPLY' THEN
            IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC'
               OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
               OR OLD.trang_thai_xac_minh IS DISTINCT FROM 'DA_XAC_MINH'
               OR OLD.la_thu_nghiem IS TRUE THEN
                RAISE EXCEPTION 'ABORT_D5D2_INVALID_APPLY_TRANSITION: ma_qa=%!', OLD.ma_qa;
            END IF;
            IF NOT EXISTS (SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b WHERE b.run_id = v_cons_run_id AND b.ma_qa = OLD.ma_qa) THEN
                RAISE EXCEPTION 'ABORT_D5D2_MISSING_QA_BEFORE_IMAGE: ma_qa=%!', OLD.ma_qa;
            END IF;
        ELSE
            IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
               OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC' THEN
                RAISE EXCEPTION 'ABORT_D5D2_INVALID_UNDO_TRANSITION: ma_qa=%!', OLD.ma_qa;
            END IF;
            IF NOT EXISTS (SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b WHERE b.run_id = v_rel.target_run_id AND b.ma_qa = OLD.ma_qa AND b.trang_thai_hieu_luc = 'CON_HIEU_LUC') THEN
                RAISE EXCEPTION 'ABORT_D5D2_UNDO_MISSING_BEFORE_IMAGE: ma_qa=% not in run=%!', OLD.ma_qa, v_rel.target_run_id;
            END IF;
        END IF;
    END IF;
    RETURN NEW;
END;
$function$;

-- 4. Extend guard_hoi_dap_nguon_dml to support PHASE2C_D5D2_B2_APPLY (delete 3 pinned B2 links) & UNDO
CREATE OR REPLACE FUNCTION audit_ops.guard_hoi_dap_nguon_dml()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_tl_1710           CONSTANT UUID := '437e269e-8acc-4cca-8973-aa1cdb9bf4d9';
    v_pb_1710           CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_tl_4030           CONSTANT UUID := '76b2cd94-37c7-5fbd-8b98-7d9a3619bead';
    v_pb_4030           CONSTANT UUID := '340f30ed-0ea0-5c22-a27f-0b11d4063191';
    v_old_512_tl        CONSTANT UUID := 'f4346f0f-fa42-4e6b-bdfd-f65ba0ab36fe';
    v_blocked_stt91     CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';
    v_allowed_6qa       CONSTANT UUID[] := ARRAY[
        'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid,
        'da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid,
        '4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid,
        'df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid,
        '56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid,
        'cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid
    ];
    v_allowed_4qa_d5    CONSTANT UUID[] := ARRAY[
        '22ab2d84-71df-4be4-ba03-455f87f957c3'::uuid,
        'baec2afa-4ffd-43ce-92ed-3cf0b61618ac'::uuid,
        'e00f0bf3-70aa-4128-bb77-7592742da8cc'::uuid,
        'ef22787d-14cc-49ea-9fce-505134dd2e91'::uuid
    ];
    v_old_512_links     CONSTANT UUID[] := ARRAY[
        '60ce98ea-21af-4d3b-8ae7-70d9905a6dad'::uuid,
        '58b70c5a-eb7d-4183-9de9-6d0a754aeacb'::uuid,
        'df8a6c94-f38e-4ff1-bfd7-f1429261f1d3'::uuid,
        '8554ee0f-dbfe-4fb5-bc82-89a50677e2eb'::uuid
    ];
    v_allowed_3qa_b2    CONSTANT UUID[] := ARRAY[
        '6e15d902-a949-4541-bfd8-6ed22c1e522d'::uuid,
        '7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0'::uuid,
        'a4b694c8-56a9-40b8-a026-7187eaa4d08f'::uuid
    ];
    v_old_3_512_b2_links CONSTANT UUID[] := ARRAY[
        '02834934-d0ca-4599-8c9a-73c48ec6df7a'::uuid,
        '7dd3c2cc-166e-44c9-89ad-960ab020db59'::uuid,
        'c0f535b2-7df7-4ad6-8699-715d5884be98'::uuid
    ];
    v_rel               audit_ops.approved_releases%ROWTYPE;
    v_cons_run_id       UUID;
    v_qa_scope          TEXT;
    v_doc_scope         TEXT;
BEGIN
    IF TG_OP IN ('UPDATE', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_FORBIDDEN_HOI_DAP_NGUON_OP: % forbidden!', TG_OP;
    END IF;

    SELECT r.* INTO v_rel
      FROM audit_ops.consumed_approvals c
      JOIN audit_ops.approved_releases r ON r.approval_id = c.approval_id
     WHERE c.consumed_xid = pg_current_xact_id();

    SELECT c.target_run_id INTO v_cons_run_id
      FROM audit_ops.consumed_approvals c
     WHERE c.consumed_xid = pg_current_xact_id();

    IF v_rel.approval_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_UNAPPROVED_DML_ON_HOI_DAP_NGUON: Direct % outside release forbidden!', TG_OP;
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF v_rel.operation_code IN ('PHASE1_APPLY', 'PHASE2C_REVISE_LINK_QA') THEN
            IF NEW.qa_id = v_blocked_stt91 THEN
                RAISE EXCEPTION 'ABORT_GATE_STT91_BLOCKED: Linking STT 91 forbidden!';
            END IF;
            IF v_rel.operation_code = 'PHASE2C_REVISE_LINK_QA' AND NOT (NEW.qa_id = ANY(v_allowed_6qa)) THEN
                RAISE EXCEPTION 'ABORT_P2C_OUT_OF_SCOPE_LINK_QA: qa_id=%!', NEW.qa_id;
            END IF;
            IF NEW.tai_lieu_id IS DISTINCT FROM v_tl_1710 OR NEW.phien_ban_id IS DISTINCT FROM v_pb_1710
               OR NEW.doan_id IS NULL OR NEW.so_hieu_van_ban IS DISTINCT FROM '1710/QĐ-ĐHCNGTVT' THEN
                RAISE EXCEPTION 'ABORT_GATE_OUT_OF_SCOPE_LINK!';
            END IF;
            SELECT pham_vi_truy_cap INTO v_qa_scope FROM public.kho_hoi_dap WHERE ma_qa = NEW.qa_id;
            SELECT pham_vi_truy_cap INTO v_doc_scope FROM public.tai_lieu WHERE ma_tai_lieu = NEW.tai_lieu_id;
            IF v_qa_scope IS DISTINCT FROM 'CONG_KHAI' OR v_doc_scope IS DISTINCT FROM 'CONG_KHAI' THEN
                RAISE EXCEPTION 'ABORT_GATE_NOI_BO_CAN_BO_FORBIDDEN!';
            END IF;
            IF NOT EXISTS (SELECT 1 FROM public.doan_tai_lieu d WHERE d.ma_doan = NEW.doan_id AND d.phien_ban_id = v_pb_1710) THEN
                RAISE EXCEPTION 'ABORT_GATE_INVALID_CHUNK_1710!';
            END IF;
            RETURN NEW;
        ELSIF v_rel.operation_code = 'PHASE2C_D5_4030_APPLY' THEN
            IF NEW.qa_id = v_blocked_stt91 OR NOT (NEW.qa_id = ANY(v_allowed_4qa_d5)) THEN
                RAISE EXCEPTION 'ABORT_D5_OUT_OF_SCOPE_LINK_QA: qa_id=%!', NEW.qa_id;
            END IF;
            IF NEW.tai_lieu_id IS DISTINCT FROM v_tl_4030
               OR NEW.phien_ban_id IS DISTINCT FROM v_pb_4030
               OR NEW.doan_id IS NULL
               OR NEW.so_hieu_van_ban IS DISTINCT FROM '4030/QĐ-ĐHCNGTVT' THEN
                RAISE EXCEPTION 'ABORT_D5_OUT_OF_SCOPE_LINK_DOC: Only 4030/QĐ-ĐHCNGTVT allowed (got tl=%, pb=%, sh=%)!',
                    NEW.tai_lieu_id, NEW.phien_ban_id, NEW.so_hieu_van_ban;
            END IF;
            SELECT pham_vi_truy_cap INTO v_qa_scope FROM public.kho_hoi_dap WHERE ma_qa = NEW.qa_id;
            SELECT pham_vi_truy_cap INTO v_doc_scope FROM public.tai_lieu WHERE ma_tai_lieu = NEW.tai_lieu_id;
            IF v_qa_scope IS DISTINCT FROM 'CONG_KHAI' OR v_doc_scope IS DISTINCT FROM 'CONG_KHAI' THEN
                RAISE EXCEPTION 'ABORT_D5_NON_PUBLIC_LINK_FORBIDDEN!';
            END IF;
            IF NOT EXISTS (SELECT 1 FROM public.doan_tai_lieu d WHERE d.ma_doan = NEW.doan_id AND d.phien_ban_id = v_pb_4030) THEN
                RAISE EXCEPTION 'ABORT_D5_INVALID_4030_CHUNK: doan_id=%!', NEW.doan_id;
            END IF;
            RETURN NEW;
        ELSIF v_rel.operation_code IN ('PHASE2C_D5_4030_UNDO', 'PHASE2C_D5D2_B2_UNDO') THEN
            IF v_rel.operation_code = 'PHASE2C_D5D2_B2_UNDO' AND NOT (NEW.qa_id = ANY(v_allowed_3qa_b2)) THEN
                RAISE EXCEPTION 'ABORT_D5D2_UNDO_OUT_OF_SCOPE_QA: %!', NEW.qa_id;
            END IF;
            IF NOT EXISTS (
                SELECT 1 FROM audit_ops.audit_before_image_links b
                 WHERE b.run_id = v_rel.target_run_id
                   AND b.ma_lien_ket = NEW.ma_lien_ket
                   AND b.qa_id = NEW.qa_id
                   AND b.tai_lieu_id IS NOT DISTINCT FROM NEW.tai_lieu_id
                   AND b.phien_ban_id IS NOT DISTINCT FROM NEW.phien_ban_id
                   AND b.doan_id IS NOT DISTINCT FROM NEW.doan_id
                   AND b.so_hieu_van_ban IS NOT DISTINCT FROM NEW.so_hieu_van_ban
                   AND b.ten_van_ban IS NOT DISTINCT FROM NEW.ten_van_ban
            ) THEN
                RAISE EXCEPTION 'ABORT_D5_UNDO_UNMATCHED_RESTORE_LINK: %!', NEW.ma_lien_ket;
            END IF;
            RETURN NEW;
        ELSE
            RAISE EXCEPTION 'ABORT_WRONG_RELEASE_OP_FOR_INSERT: op=%!', v_rel.operation_code;
        END IF;
    ELSIF TG_OP = 'DELETE' THEN
        IF v_rel.operation_code IN ('PHASE1_UNDO', 'PHASE2C_UNDO_REVISE_QA', 'PHASE2C_D5_4030_UNDO') THEN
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
        ELSIF v_rel.operation_code = 'PHASE2C_D5_4030_APPLY' THEN
            IF NOT (OLD.ma_lien_ket = ANY(v_old_512_links))
               OR NOT (OLD.qa_id = ANY(v_allowed_4qa_d5))
               OR OLD.tai_lieu_id IS DISTINCT FROM v_old_512_tl THEN
                RAISE EXCEPTION 'ABORT_D5_PROTECTED_LINK_DELETE: ma_lien_ket=% not in pinned 4 old 512 links!', OLD.ma_lien_ket;
            END IF;
            IF NOT EXISTS (
                SELECT 1 FROM audit_ops.audit_before_image_links b
                 WHERE b.run_id = v_cons_run_id AND b.ma_lien_ket = OLD.ma_lien_ket
            ) THEN
                RAISE EXCEPTION 'ABORT_D5_MISSING_LINK_BEFORE_IMAGE: Must snapshot link % before DELETE!', OLD.ma_lien_ket;
            END IF;
            RETURN OLD;
        ELSIF v_rel.operation_code = 'PHASE2C_D5D2_B2_APPLY' THEN
            IF NOT (OLD.ma_lien_ket = ANY(v_old_3_512_b2_links))
               OR NOT (OLD.qa_id = ANY(v_allowed_3qa_b2))
               OR OLD.tai_lieu_id IS DISTINCT FROM v_old_512_tl THEN
                RAISE EXCEPTION 'ABORT_D5D2_PROTECTED_LINK_DELETE: ma_lien_ket=% not in pinned 3 Group B2 512 links!', OLD.ma_lien_ket;
            END IF;
            IF NOT EXISTS (
                SELECT 1 FROM audit_ops.audit_before_image_links b
                 WHERE b.run_id = v_cons_run_id AND b.ma_lien_ket = OLD.ma_lien_ket
            ) THEN
                RAISE EXCEPTION 'ABORT_D5D2_MISSING_LINK_BEFORE_IMAGE: Must snapshot link % before DELETE!', OLD.ma_lien_ket;
            END IF;
            RETURN OLD;
        ELSE
            RAISE EXCEPTION 'ABORT_WRONG_RELEASE_OP_FOR_DELETE: op=%!', v_rel.operation_code;
        END IF;
    END IF;
    RAISE EXCEPTION 'ABORT_UNEXPECTED_TG_OP: %', TG_OP;
END;
$function$;

-- 5. Deferred COMMIT verification trigger for D5d-2 (100% RAISE EXCEPTION, independent of check_asserts)
CREATE OR REPLACE FUNCTION audit_ops.verify_d5d2_release_commit()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_old_512_tl    CONSTANT UUID := 'f4346f0f-fa42-4e6b-bdfd-f65ba0ab36fe';
    v_tl_4030       CONSTANT UUID := '76b2cd94-37c7-5fbd-8b98-7d9a3619bead';
    v_allowed_3qa   CONSTANT UUID[] := ARRAY[
        '6e15d902-a949-4541-bfd8-6ed22c1e522d'::uuid,
        '7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0'::uuid,
        'a4b694c8-56a9-40b8-a026-7187eaa4d08f'::uuid
    ];
    v_grpa_4qa      CONSTANT UUID[] := ARRAY[
        '0075b5f1-8805-4135-bf91-a815185d060f'::uuid,
        '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid,
        '3a260751-0691-4ad7-ac56-071326596a3c'::uuid,
        'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid
    ];
    v_4030_4qa      CONSTANT UUID[] := ARRAY[
        '22ab2d84-71df-4be4-ba03-455f87f957c3'::uuid,
        'baec2afa-4ffd-43ce-92ed-3cf0b61618ac'::uuid,
        'e00f0bf3-70aa-4128-bb77-7592742da8cc'::uuid,
        'ef22787d-14cc-49ea-9fce-505134dd2e91'::uuid
    ];
    v_rel           audit_ops.approved_releases%ROWTYPE;
    v_ar            audit_ops.audit_runs%ROWTYPE;
    v_qa_tot        INT;
    v_qa_act        INT;
    v_qa_hold       INT;
    v_lnks          INT;
    v_tep_cnt       INT;
    v_tl_cnt        INT;
    v_s52_st        TEXT;
    v_s52_lk        INT;
    v_s91_st        TEXT;
    v_s91_lk        INT;
    v_qa_cnt        INT;
    v_qa_sha        TEXT;
    v_lk_cnt        INT;
    v_lk_sha        TEXT;
    v_ev_cnt        INT;
    v_restored_qa   INT;
    v_restored_lk   INT;
    v_apply_qa_ok   INT;
BEGIN
    SELECT r.* INTO v_rel FROM audit_ops.approved_releases r WHERE r.approval_id = NEW.approval_id;
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_tot, v_qa_act, v_qa_hold FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_lnks FROM public.hoi_dap_nguon;
    SELECT COUNT(*) INTO v_tep_cnt FROM public.tep_tai_lieu;
    SELECT COUNT(*) INTO v_tl_cnt FROM public.tai_lieu;
    SELECT trang_thai_hieu_luc INTO v_s52_st FROM public.kho_hoi_dap WHERE ma_qa = 'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid;
    SELECT COUNT(*) INTO v_s52_lk FROM public.hoi_dap_nguon WHERE qa_id = 'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid;
    SELECT trang_thai_hieu_luc INTO v_s91_st FROM public.kho_hoi_dap WHERE ma_qa = '07185dd2-2d22-4869-91a7-ac3b06b21355'::uuid;
    SELECT COUNT(*) INTO v_s91_lk FROM public.hoi_dap_nguon WHERE qa_id = '07185dd2-2d22-4869-91a7-ac3b06b21355'::uuid;

    IF v_qa_tot <> 150 OR v_tep_cnt <> 2 OR v_tl_cnt <> 30
       OR v_s52_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s52_lk <> 2
       OR v_s91_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s91_lk <> 0 THEN
        RAISE EXCEPTION 'ABORT_D5D2_COMMIT_BASE_INVARIANT_DRIFT!';
    END IF;

    IF (SELECT COUNT(*) FROM public.hoi_dap_nguon WHERE tai_lieu_id = v_tl_4030 AND qa_id = ANY(v_4030_4qa)) <> 12
       OR (SELECT COUNT(*) FROM public.kho_hoi_dap WHERE ma_qa = ANY(v_4030_4qa) AND trang_thai_hieu_luc = 'CON_HIEU_LUC') <> 4
       OR (SELECT COUNT(*) FROM public.hoi_dap_nguon WHERE tai_lieu_id = v_old_512_tl AND qa_id = ANY(v_grpa_4qa)) <> 4
       OR (SELECT COUNT(*) FROM public.kho_hoi_dap WHERE ma_qa = ANY(v_grpa_4qa) AND trang_thai_hieu_luc = 'CON_HIEU_LUC') <> 4 THEN
        RAISE EXCEPTION 'ABORT_D5D2_COMMIT_4030_OR_GRPA_DRIFT!';
    END IF;

    IF v_rel.operation_code = 'PHASE2C_D5D2_B2_APPLY' THEN
        IF v_qa_act <> 125 OR v_qa_hold <> 25 OR v_lnks <> 180 THEN
            RAISE EXCEPTION 'ABORT_D5D2_COMMIT_APPLY_COUNTS: act=%, hold=%, lnks=%!', v_qa_act, v_qa_hold, v_lnks;
        END IF;
        SELECT ar.* INTO v_ar FROM audit_ops.audit_runs ar WHERE ar.run_id = NEW.target_run_id AND ar.approval_id = NEW.approval_id;
        IF v_ar.run_id IS NULL THEN
            RAISE EXCEPTION 'ABORT_D5D2_COMMIT_MISSING_RUN!';
        END IF;
        SELECT COUNT(*), coalesce(encode(sha256(convert_to(string_agg(lower(ma_qa::text), ',' ORDER BY lower(ma_qa::text)), 'UTF8')), 'hex'), '')
          INTO v_qa_cnt, v_qa_sha
          FROM audit_ops.audit_before_image_qa_v2 WHERE run_id = NEW.target_run_id;
        IF v_qa_cnt <> 3 OR v_qa_sha IS DISTINCT FROM trim(v_rel.qa8_sha256) THEN
            RAISE EXCEPTION 'ABORT_D5D2_COMMIT_QA3_MISMATCH: cnt=%, sha=%!', v_qa_cnt, v_qa_sha;
        END IF;
        SELECT COUNT(*), coalesce(encode(sha256(convert_to(string_agg(lower(ma_lien_ket::text), ',' ORDER BY lower(ma_lien_ket::text)), 'UTF8')), 'hex'), '')
          INTO v_lk_cnt, v_lk_sha
          FROM audit_ops.audit_before_image_links WHERE run_id = NEW.target_run_id;
        IF v_lk_cnt <> 3 OR v_lk_sha IS DISTINCT FROM trim(v_rel.del_links_sha256) THEN
            RAISE EXCEPTION 'ABORT_D5D2_COMMIT_DEL_LINKS3_MISMATCH: cnt=%, sha=%!', v_lk_cnt, v_lk_sha;
        END IF;
        SELECT COUNT(*) INTO v_apply_qa_ok
          FROM audit_ops.audit_before_image_qa_v2 b
          JOIN public.kho_hoi_dap q ON q.ma_qa = b.ma_qa
         WHERE b.run_id = NEW.target_run_id
           AND b.trang_thai_hieu_luc = 'CON_HIEU_LUC'
           AND q.trang_thai_hieu_luc = 'CHO_RA_SOAT'
           AND q.cau_hoi = b.cau_hoi
           AND q.cau_tra_loi = b.cau_tra_loi
           AND q.dieu_khoan IS NOT DISTINCT FROM b.dieu_khoan
           AND q.so_trang IS NOT DISTINCT FROM b.so_trang;
        IF v_apply_qa_ok <> 3 THEN
            RAISE EXCEPTION 'ABORT_D5D2_COMMIT_QA_APPLY_MATCH: %/3!', v_apply_qa_ok;
        END IF;
        IF EXISTS (SELECT 1 FROM public.hoi_dap_nguon WHERE qa_id = ANY(v_allowed_3qa))
           OR (SELECT COUNT(*) FROM public.hoi_dap_nguon WHERE tai_lieu_id = v_old_512_tl) <> 4 THEN
            RAISE EXCEPTION 'ABORT_D5D2_COMMIT_REMAINING_512_DRIFT!';
        END IF;
        SELECT COUNT(*) INTO v_ev_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = NEW.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'APPLY' AND e.affected_rows = 6 AND e.total_links_after = v_lnks;
        IF v_ev_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_D5D2_COMMIT_MISSING_APPLY_EVENT!';
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D5D2_B2_UNDO' THEN
        IF v_qa_act <> 128 OR v_qa_hold <> 22 OR v_lnks <> 183 THEN
            RAISE EXCEPTION 'ABORT_D5D2_COMMIT_UNDO_COUNTS: act=%, hold=%, lnks=%!', v_qa_act, v_qa_hold, v_lnks;
        END IF;
        SELECT COUNT(*) INTO v_restored_qa
          FROM audit_ops.audit_before_image_qa_v2 b
          JOIN public.kho_hoi_dap q ON q.ma_qa = b.ma_qa
         WHERE b.run_id = v_rel.target_run_id
           AND q.trang_thai_hieu_luc = b.trang_thai_hieu_luc
           AND q.thoi_gian_cap_nhat = b.thoi_gian_cap_nhat
           AND q.cau_hoi = b.cau_hoi
           AND q.cau_tra_loi = b.cau_tra_loi
           AND q.dieu_khoan IS NOT DISTINCT FROM b.dieu_khoan
           AND q.so_trang IS NOT DISTINCT FROM b.so_trang;
        IF v_restored_qa <> 3 THEN
            RAISE EXCEPTION 'ABORT_D5D2_COMMIT_UNDO_QA_MISMATCH: %/3!', v_restored_qa;
        END IF;
        SELECT COUNT(*) INTO v_restored_lk
          FROM audit_ops.audit_before_image_links b
          JOIN public.hoi_dap_nguon h ON h.ma_lien_ket = b.ma_lien_ket
         WHERE b.run_id = v_rel.target_run_id
           AND h.qa_id = b.qa_id
           AND h.tai_lieu_id IS NOT DISTINCT FROM b.tai_lieu_id
           AND h.phien_ban_id IS NOT DISTINCT FROM b.phien_ban_id
           AND h.doan_id IS NOT DISTINCT FROM b.doan_id
           AND h.so_hieu_van_ban IS NOT DISTINCT FROM b.so_hieu_van_ban
           AND h.ten_van_ban IS NOT DISTINCT FROM b.ten_van_ban;
        IF v_restored_lk <> 3 OR (SELECT COUNT(*) FROM public.hoi_dap_nguon WHERE tai_lieu_id = v_old_512_tl) <> 7 THEN
            RAISE EXCEPTION 'ABORT_D5D2_COMMIT_UNDO_LINKS_MISMATCH: %/3!', v_restored_lk;
        END IF;
        SELECT COUNT(*) INTO v_ev_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = v_rel.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'UNDO' AND e.affected_rows = 6 AND e.total_links_after = v_lnks;
        IF v_ev_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_D5D2_COMMIT_MISSING_UNDO_EVENT!';
        END IF;
    END IF;
    RETURN NULL;
END;
$function$;

DROP TRIGGER IF EXISTS trg_commit_verify_d5d2_release ON audit_ops.consumed_approvals;
CREATE CONSTRAINT TRIGGER trg_commit_verify_d5d2_release
    AFTER INSERT ON audit_ops.consumed_approvals
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW
    WHEN (NEW.operation_code IN ('PHASE2C_D5D2_B2_APPLY', 'PHASE2C_D5D2_B2_UNDO'))
    EXECUTE FUNCTION audit_ops.verify_d5d2_release_commit();

COMMIT;
