-- ============================================================================
-- PHASE2C-DBA-D5D3-GATE.sql (DRAFT FOR ISOLATED 5438 VERIFICATION)
-- Extends audit_ops RBAC & PostgreSQL SECURITY DEFINER triggers for
-- PHASE2C_D5D3_2754_238_APPLY and PHASE2C_D5D3_2754_238_UNDO:
--   - Ingests pinned 2754/QĐ-ĐHCNGTVT & 238/2025/NĐ-CP (+46 doc objects, +2 PDFs)
--   - Updates ONLY 4 Group A Q&As, deletes 4 old 512 links, inserts 32 links (180 -> 208)
--   - Preserves all Pha 1..D5d-2 invariants, STT 52/91, 3 Group B2 (CHO_RA_SOAT),
--     4030 (12 links), least-privilege RBAC, and RAISE EXCEPTION (asserts=off safe).
-- ============================================================================

BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_audit_owner')
       OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_migrator')
       OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_app_runtime') THEN
        RAISE EXCEPTION 'ABORT_D5D3_GATE_MISSING_ROLES';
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
        'PHASE2C_D5D2_B2_UNDO'::text,
        'PHASE2C_D5D3_2754_238_APPLY'::text,
        'PHASE2C_D5D3_2754_238_UNDO'::text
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
        OR ((operation_code)::text = 'PHASE2C_D5D3_2754_238_APPLY'::text AND pairs21_sha256 IS NOT NULL AND target_run_id IS NULL AND expected_del_count IS NULL)
        OR ((operation_code)::text = 'PHASE2C_D5D3_2754_238_UNDO'::text AND target_run_id IS NOT NULL AND expected_del_count = 32 AND del_links_sha256 IS NOT NULL)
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
        'PHASE2C_D5D2_B2_UNDO'::text,
        'PHASE2C_D5D3_2754_238_APPLY'::text,
        'PHASE2C_D5D3_2754_238_UNDO'::text
    ]));

-- 2. Scoped pre-execution baseline trigger for D5d-3
CREATE OR REPLACE FUNCTION audit_ops.guard_d5d3_consumed_approvals_insert()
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
    v_b2_hold_cnt   INT;
    v_4030_links    INT;
    v_rem_512       INT;
BEGIN
    IF trim(coalesce(NEW.operation_code, '')) NOT IN ('PHASE2C_D5D3_2754_238_APPLY', 'PHASE2C_D5D3_2754_238_UNDO') THEN
        RAISE EXCEPTION 'ABORT_D5D3_UNEXPECTED_OP: %', NEW.operation_code;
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
    SELECT COUNT(*) INTO v_b2_hold_cnt FROM public.kho_hoi_dap
     WHERE ma_qa IN ('6e15d902-a949-4541-bfd8-6ed22c1e522d'::uuid, '7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0'::uuid, 'a4b694c8-56a9-40b8-a026-7187eaa4d08f'::uuid)
       AND trang_thai_hieu_luc = 'CHO_RA_SOAT';
    SELECT COUNT(*) INTO v_4030_links FROM public.hoi_dap_nguon WHERE tai_lieu_id = '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid;
    SELECT COUNT(*) INTO v_rem_512 FROM public.hoi_dap_nguon WHERE tai_lieu_id = v_old_512_tl;

    IF v_qa_tot <> 150 OR v_qa_act <> 125 OR v_qa_hold <> 25
       OR v_s52_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s52_lk <> 2
       OR v_s91_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s91_lk <> 0
       OR v_b2_hold_cnt <> 3 OR v_4030_links <> 12 THEN
        RAISE EXCEPTION 'ABORT_D5D3_PRE_INVARIANT_DRIFT!';
    END IF;

    IF NEW.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
        IF v_lnks <> 180 OR v_tep_cnt <> 2 OR v_tl_cnt <> 30 OR v_rem_512 <> 4 THEN
            RAISE EXCEPTION 'ABORT_D5D3_PRE_APPLY_COUNTS: lnks=%, tep=%, tl=%, rem512=%!', v_lnks, v_tep_cnt, v_tl_cnt, v_rem_512;
        END IF;
    ELSE
        IF v_lnks <> 208 OR v_tep_cnt <> 4 OR v_tl_cnt <> 32 OR v_rem_512 <> 0 THEN
            RAISE EXCEPTION 'ABORT_D5D3_PRE_UNDO_COUNTS: lnks=%, tep=%, tl=%, rem512=%!', v_lnks, v_tep_cnt, v_tl_cnt, v_rem_512;
        END IF;
    END IF;
    RETURN NEW;
END;
$function$;

DROP TRIGGER IF EXISTS trg_guard_d5d3_consumed_approvals_insert ON audit_ops.consumed_approvals;
CREATE TRIGGER trg_guard_d5d3_consumed_approvals_insert
    BEFORE INSERT ON audit_ops.consumed_approvals
    FOR EACH ROW
    WHEN (NEW.operation_code IN ('PHASE2C_D5D3_2754_238_APPLY', 'PHASE2C_D5D3_2754_238_UNDO'))
    EXECUTE FUNCTION audit_ops.guard_d5d3_consumed_approvals_insert();

-- 3. Extend guard_kho_hoi_dap_p2_dml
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
    v_allowed_4qa_a CONSTANT UUID[] := ARRAY[
        '0075b5f1-8805-4135-bf91-a815185d060f'::uuid,
        '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid,
        '3a260751-0691-4ad7-ac56-071326596a3c'::uuid,
        'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid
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
        'PHASE2C_D5D2_B2_APPLY', 'PHASE2C_D5D2_B2_UNDO',
        'PHASE2C_D5D3_2754_238_APPLY', 'PHASE2C_D5D3_2754_238_UNDO'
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
    ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
        IF OLD.ma_qa = v_blocked_stt52 OR OLD.pham_vi_truy_cap IS DISTINCT FROM 'CONG_KHAI' OR NOT (OLD.ma_qa = ANY(v_allowed_4qa_a)) THEN
            RAISE EXCEPTION 'ABORT_D5D3_OUT_OF_SCOPE_QA: ma_qa=%!', OLD.ma_qa;
        END IF;
        IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC'
           OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC'
           OR OLD.trang_thai_xac_minh IS DISTINCT FROM 'DA_XAC_MINH'
           OR OLD.la_thu_nghiem IS TRUE THEN
            RAISE EXCEPTION 'ABORT_D5D3_STATUS_VIOLATION: ma_qa=%!', OLD.ma_qa;
        END IF;
        IF NOT EXISTS (SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b WHERE b.run_id = v_cons_run_id AND b.ma_qa = OLD.ma_qa) THEN
            RAISE EXCEPTION 'ABORT_D5D3_MISSING_QA_BEFORE_IMAGE: ma_qa=%!', OLD.ma_qa;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_UNDO' THEN
        IF NOT (OLD.ma_qa = ANY(v_allowed_4qa_a)) THEN
            RAISE EXCEPTION 'ABORT_D5D3_UNDO_OUT_OF_SCOPE_QA: ma_qa=%!', OLD.ma_qa;
        END IF;
        IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC' OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC' THEN
            RAISE EXCEPTION 'ABORT_D5D3_UNDO_STATUS_VIOLATION: ma_qa=%!', OLD.ma_qa;
        END IF;
        IF NOT EXISTS (SELECT 1 FROM audit_ops.audit_before_image_qa_v2 b WHERE b.run_id = v_rel.target_run_id AND b.ma_qa = OLD.ma_qa) THEN
            RAISE EXCEPTION 'ABORT_D5D3_UNDO_MISSING_BEFORE_IMAGE: ma_qa=% not in run=%!', OLD.ma_qa, v_rel.target_run_id;
        END IF;
    END IF;
    RETURN NEW;
END;
$function$;

-- 4. Extend guard_hoi_dap_nguon_dml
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
    v_tl_2754           CONSTANT UUID := '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9';
    v_pb_2754           CONSTANT UUID := '8702788c-42cb-59d4-a4d0-6a01d68608cc';
    v_tl_238            CONSTANT UUID := '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e';
    v_pb_238            CONSTANT UUID := '79113b3f-0193-5680-998f-343ae8af22c3';
    v_allowed_4qa_a     CONSTANT UUID[] := ARRAY[
        '0075b5f1-8805-4135-bf91-a815185d060f'::uuid,
        '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid,
        '3a260751-0691-4ad7-ac56-071326596a3c'::uuid,
        'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid
    ];
    v_old_4_512_a_links CONSTANT UUID[] := ARRAY[
        '47a7270d-7fa3-4d3b-ad29-c40dda5d544f'::uuid,
        '4abfe8af-04c1-4264-a35e-b9aadaf9de7d'::uuid,
        '6d524316-d3c2-4154-a2d5-ff0bba304329'::uuid,
        '89370055-1a3a-4537-90d5-71cf5284bad7'::uuid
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
        ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
            IF NEW.qa_id = v_blocked_stt91 OR NOT (NEW.qa_id = ANY(v_allowed_4qa_a)) THEN
                RAISE EXCEPTION 'ABORT_D5D3_OUT_OF_SCOPE_LINK_QA: qa_id=%!', NEW.qa_id;
            END IF;
            IF NOT (
                (NEW.tai_lieu_id = v_tl_2754 AND NEW.phien_ban_id = v_pb_2754 AND NEW.so_hieu_van_ban = '2754/QĐ-ĐHCNGTVT')
                OR (NEW.tai_lieu_id = v_tl_238 AND NEW.phien_ban_id = v_pb_238 AND NEW.so_hieu_van_ban = '238/2025/NĐ-CP')
            ) OR NEW.doan_id IS NULL THEN
                RAISE EXCEPTION 'ABORT_D5D3_OUT_OF_SCOPE_LINK_DOC: tl=%, pb=%, sh=%!', NEW.tai_lieu_id, NEW.phien_ban_id, NEW.so_hieu_van_ban;
            END IF;
            SELECT pham_vi_truy_cap INTO v_qa_scope FROM public.kho_hoi_dap WHERE ma_qa = NEW.qa_id;
            SELECT pham_vi_truy_cap INTO v_doc_scope FROM public.tai_lieu WHERE ma_tai_lieu = NEW.tai_lieu_id;
            IF v_qa_scope IS DISTINCT FROM 'CONG_KHAI' OR v_doc_scope IS DISTINCT FROM 'CONG_KHAI' THEN
                RAISE EXCEPTION 'ABORT_D5D3_NON_PUBLIC_LINK_FORBIDDEN!';
            END IF;
            IF NOT EXISTS (SELECT 1 FROM public.doan_tai_lieu d WHERE d.ma_doan = NEW.doan_id AND d.phien_ban_id = NEW.phien_ban_id) THEN
                RAISE EXCEPTION 'ABORT_D5D3_INVALID_CHUNK: doan_id=%!', NEW.doan_id;
            END IF;
            RETURN NEW;
        ELSIF v_rel.operation_code IN ('PHASE2C_D5_4030_UNDO', 'PHASE2C_D5D2_B2_UNDO', 'PHASE2C_D5D3_2754_238_UNDO') THEN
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
        IF v_rel.operation_code IN ('PHASE1_UNDO', 'PHASE2C_UNDO_REVISE_QA', 'PHASE2C_D5_4030_UNDO', 'PHASE2C_D5D3_2754_238_UNDO') THEN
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
        ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
            IF NOT (OLD.ma_lien_ket = ANY(v_old_4_512_a_links))
               OR NOT (OLD.qa_id = ANY(v_allowed_4qa_a))
               OR OLD.tai_lieu_id IS DISTINCT FROM v_old_512_tl THEN
                RAISE EXCEPTION 'ABORT_D5D3_PROTECTED_LINK_DELETE: ma_lien_ket=% not in pinned 4 Group A 512 links!', OLD.ma_lien_ket;
            END IF;
            IF NOT EXISTS (
                SELECT 1 FROM audit_ops.audit_before_image_links b
                 WHERE b.run_id = v_cons_run_id AND b.ma_lien_ket = OLD.ma_lien_ket
            ) THEN
                RAISE EXCEPTION 'ABORT_D5D3_MISSING_LINK_BEFORE_IMAGE: %!', OLD.ma_lien_ket;
            END IF;
            RETURN OLD;
        ELSE
            RAISE EXCEPTION 'ABORT_WRONG_RELEASE_OP_FOR_DELETE: op=%!', v_rel.operation_code;
        END IF;
    END IF;
    RAISE EXCEPTION 'ABORT_UNEXPECTED_TG_OP: %', TG_OP;
END;
$function$;

-- 5. Extend guard_tep_tai_lieu_dml
CREATE OR REPLACE FUNCTION audit_ops.guard_tep_tai_lieu_dml()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_pb_1710       CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_pdf_sha_1710  CONSTANT TEXT := '1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab';
    v_pdf_bytes_1710 CONSTANT BIGINT := 1021476;
    v_pb_4030       CONSTANT UUID := '340f30ed-0ea0-5c22-a27f-0b11d4063191';
    v_pdf_sha_4030  CONSTANT TEXT := 'b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a';
    v_pdf_bytes_4030 CONSTANT BIGINT := 1654160;
    v_pb_2754       CONSTANT UUID := '8702788c-42cb-59d4-a4d0-6a01d68608cc';
    v_pdf_sha_2754  CONSTANT TEXT := '52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de';
    v_pdf_bytes_2754 CONSTANT BIGINT := 1788500;
    v_pb_238        CONSTANT UUID := '79113b3f-0193-5680-998f-343ae8af22c3';
    v_pdf_sha_238   CONSTANT TEXT := 'b9bb871fa524482a1f61d48ba953c0ae5f776326df34292298cf7ce0d2bf5c46';
    v_pdf_bytes_238 CONSTANT BIGINT := 1625263;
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
        IF v_rel.operation_code = 'PHASE2C_REGISTER_1710_PDF' THEN
            IF NEW.phien_ban_id IS DISTINCT FROM v_pb_1710
               OR lower(trim(NEW.ma_bam_sha256)) IS DISTINCT FROM v_pdf_sha_1710
               OR NEW.kich_thuoc_bytes IS DISTINCT FROM v_pdf_bytes_1710
               OR NEW.loai_tep IS DISTINCT FROM 'pdf'
               OR NEW.ten_tep_goc IS DISTINCT FROM 'QUYET_DINH_1710_QD_DHCNGTVT.pdf'
               OR NEW.duong_dan_luu IS DISTINCT FROM 'du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf' THEN
                RAISE EXCEPTION 'ABORT_D4_PDF_METADATA_MISMATCH!';
            END IF;
            SELECT pb.trang_thai_hieu_luc, tl.da_xoa, tl.so_hieu INTO v_pb_hl, v_tl_del, v_tl_sh
              FROM public.phien_ban_tai_lieu pb JOIN public.tai_lieu tl ON tl.ma_tai_lieu = pb.tai_lieu_id
             WHERE pb.ma_phien_ban = NEW.phien_ban_id;
            IF v_pb_hl IS DISTINCT FROM 'DA_XAC_MINH_HIEU_LUC' OR coalesce(v_tl_del, TRUE) IS TRUE OR v_tl_sh IS DISTINCT FROM '1710/QĐ-ĐHCNGTVT' THEN
                RAISE EXCEPTION 'ABORT_D4_INVALID_VERSION_STATE!';
            END IF;
            RETURN NEW;
        ELSIF v_rel.operation_code = 'PHASE2C_D5_4030_APPLY' THEN
            IF NEW.phien_ban_id IS DISTINCT FROM v_pb_4030
               OR lower(trim(NEW.ma_bam_sha256)) IS DISTINCT FROM v_pdf_sha_4030
               OR NEW.kich_thuoc_bytes IS DISTINCT FROM v_pdf_bytes_4030
               OR NEW.loai_tep IS DISTINCT FROM 'pdf'
               OR NEW.ten_tep_goc IS DISTINCT FROM 'QD_4030_2024_UTT_Hoc_bong_KKHT.pdf'
               OR NEW.duong_dan_luu IS DISTINCT FROM 'du_lieu/QUYET_DINH_4030_QD_DHCNGTVT.pdf' THEN
                RAISE EXCEPTION 'ABORT_D5_PDF_METADATA_MISMATCH: File metadata does not match pinned 4030 PDF!';
            END IF;
            SELECT pb.trang_thai_hieu_luc, tl.da_xoa, tl.so_hieu INTO v_pb_hl, v_tl_del, v_tl_sh
              FROM public.phien_ban_tai_lieu pb JOIN public.tai_lieu tl ON tl.ma_tai_lieu = pb.tai_lieu_id
             WHERE pb.ma_phien_ban = NEW.phien_ban_id;
            IF v_pb_hl IS DISTINCT FROM 'DA_XAC_MINH_HIEU_LUC' OR coalesce(v_tl_del, TRUE) IS TRUE OR v_tl_sh IS DISTINCT FROM '4030/QĐ-ĐHCNGTVT' THEN
                RAISE EXCEPTION 'ABORT_D5_INVALID_VERSION_STATE: hl=%, del=%, so_hieu=%!', v_pb_hl, v_tl_del, v_tl_sh;
            END IF;
            RETURN NEW;
        ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
            IF NOT (
                (NEW.phien_ban_id = v_pb_2754 AND lower(trim(NEW.ma_bam_sha256)) = v_pdf_sha_2754
                 AND NEW.kich_thuoc_bytes = v_pdf_bytes_2754 AND NEW.loai_tep = 'pdf'
                 AND NEW.ten_tep_goc = 'QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf'
                 AND NEW.duong_dan_luu = 'du_lieu/QUYET_DINH_2754_QD_DHCNGTVT.pdf')
                OR
                (NEW.phien_ban_id = v_pb_238 AND lower(trim(NEW.ma_bam_sha256)) = v_pdf_sha_238
                 AND NEW.kich_thuoc_bytes = v_pdf_bytes_238 AND NEW.loai_tep = 'pdf'
                 AND NEW.ten_tep_goc = 'ND_238_2025_ND_CP.signed.pdf'
                 AND NEW.duong_dan_luu = 'du_lieu/NGHI_DINH_238_2025_ND_CP.pdf')
            ) THEN
                RAISE EXCEPTION 'ABORT_D5D3_PDF_METADATA_MISMATCH: File metadata does not match pinned 2754/238 PDF!';
            END IF;
            SELECT pb.trang_thai_hieu_luc, tl.da_xoa, tl.so_hieu INTO v_pb_hl, v_tl_del, v_tl_sh
              FROM public.phien_ban_tai_lieu pb JOIN public.tai_lieu tl ON tl.ma_tai_lieu = pb.tai_lieu_id
             WHERE pb.ma_phien_ban = NEW.phien_ban_id;
            IF v_pb_hl IS DISTINCT FROM 'DA_XAC_MINH_HIEU_LUC' OR coalesce(v_tl_del, TRUE) IS TRUE
               OR v_tl_sh NOT IN ('2754/QĐ-ĐHCNGTVT', '238/2025/NĐ-CP') THEN
                RAISE EXCEPTION 'ABORT_D5D3_INVALID_VERSION_STATE: hl=%, del=%, sh=%!', v_pb_hl, v_tl_del, v_tl_sh;
            END IF;
            RETURN NEW;
        ELSE
            RAISE EXCEPTION 'ABORT_D4_WRONG_OP_INSERT: op=%!', v_rel.operation_code;
        END IF;
    ELSIF TG_OP = 'DELETE' THEN
        IF v_rel.operation_code NOT IN ('PHASE2C_UNDO_1710_PDF', 'PHASE2C_D5_4030_UNDO', 'PHASE2C_D5D3_2754_238_UNDO') THEN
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
    RAISE EXCEPTION 'ABORT_UNEXPECTED_TEP_OP: %', TG_OP;
END;
$function$;

-- 6. Extend guard_d5_doc_table_dml
CREATE OR REPLACE FUNCTION audit_ops.guard_d5_doc_table_dml()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_tl_4030   CONSTANT UUID := '76b2cd94-37c7-5fbd-8b98-7d9a3619bead';
    v_pb_4030   CONSTANT UUID := '340f30ed-0ea0-5c22-a27f-0b11d4063191';
    v_tl_2754   CONSTANT UUID := '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9';
    v_pb_2754   CONSTANT UUID := '8702788c-42cb-59d4-a4d0-6a01d68608cc';
    v_tl_238    CONSTANT UUID := '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e';
    v_pb_238    CONSTANT UUID := '79113b3f-0193-5680-998f-343ae8af22c3';
    v_rel       audit_ops.approved_releases%ROWTYPE;
    v_obj_id    TEXT;
BEGIN
    IF TG_OP IN ('UPDATE', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_D5_FORBIDDEN_DOC_OP: % on public.% is forbidden!', TG_OP, TG_TABLE_NAME;
    END IF;

    SELECT r.* INTO v_rel
      FROM audit_ops.consumed_approvals c
      JOIN audit_ops.approved_releases r ON r.approval_id = c.approval_id
     WHERE c.consumed_xid = pg_current_xact_id();

    IF v_rel.approval_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_D5_UNAPPROVED_DOC_DML: Direct % on public.% outside release forbidden!', TG_OP, TG_TABLE_NAME;
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF v_rel.operation_code = 'PHASE2C_D5_4030_APPLY' THEN
            IF TG_TABLE_NAME = 'tai_lieu' THEN
                IF NEW.ma_tai_lieu IS DISTINCT FROM v_tl_4030 OR NEW.so_hieu IS DISTINCT FROM '4030/QĐ-ĐHCNGTVT' OR NEW.pham_vi_truy_cap IS DISTINCT FROM 'CONG_KHAI' OR NEW.la_thu_nghiem IS NOT FALSE OR NEW.da_xoa IS NOT FALSE THEN
                    RAISE EXCEPTION 'ABORT_D5_INVALID_TAI_LIEU_ROW!';
                END IF;
            ELSIF TG_TABLE_NAME = 'phien_ban_tai_lieu' THEN
                IF NEW.ma_phien_ban IS DISTINCT FROM v_pb_4030 OR NEW.tai_lieu_id IS DISTINCT FROM v_tl_4030 OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'DA_XAC_MINH_HIEU_LUC' OR NEW.trang_thai_xu_ly IS DISTINCT FROM 'HOAN_TAT' THEN
                    RAISE EXCEPTION 'ABORT_D5_INVALID_PHIEN_BAN_ROW!';
                END IF;
            ELSIF TG_TABLE_NAME = 'trang_tai_lieu' THEN
                IF NEW.phien_ban_id IS DISTINCT FROM v_pb_4030 OR NEW.so_trang < 1 OR NEW.so_trang > 6 THEN
                    RAISE EXCEPTION 'ABORT_D5_INVALID_TRANG_ROW!';
                END IF;
            ELSIF TG_TABLE_NAME = 'doan_tai_lieu' THEN
                IF NEW.phien_ban_id IS DISTINCT FROM v_pb_4030 OR NEW.so_trang < 1 OR NEW.so_trang > 6 THEN
                    RAISE EXCEPTION 'ABORT_D5_INVALID_DOAN_ROW!';
                END IF;
            ELSIF TG_TABLE_NAME = 'tai_lieu_chu_de' THEN
                IF NEW.ma_tai_lieu IS DISTINCT FROM v_tl_4030 OR NEW.ma_chu_de IS DISTINCT FROM 'HOC_PHI_HOC_BONG' THEN
                    RAISE EXCEPTION 'ABORT_D5_INVALID_CHU_DE_ROW!';
                END IF;
            ELSIF TG_TABLE_NAME = 'tai_lieu_doi_tuong' THEN
                IF NEW.ma_tai_lieu IS DISTINCT FROM v_tl_4030 OR NEW.ma_doi_tuong IS DISTINCT FROM 'SINH_VIEN' THEN
                    RAISE EXCEPTION 'ABORT_D5_INVALID_DOI_TUONG_ROW!';
                END IF;
            END IF;
            RETURN NEW;
        ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
            IF TG_TABLE_NAME = 'tai_lieu' THEN
                IF NOT (
                    ((NEW.ma_tai_lieu = v_tl_2754 AND NEW.so_hieu = '2754/QĐ-ĐHCNGTVT') OR (NEW.ma_tai_lieu = v_tl_238 AND NEW.so_hieu = '238/2025/NĐ-CP'))
                    AND NEW.pham_vi_truy_cap = 'CONG_KHAI' AND NEW.la_thu_nghiem IS FALSE AND NEW.da_xoa IS FALSE
                ) THEN
                    RAISE EXCEPTION 'ABORT_D5D3_INVALID_TAI_LIEU_ROW!';
                END IF;
            ELSIF TG_TABLE_NAME = 'phien_ban_tai_lieu' THEN
                IF NOT (
                    ((NEW.ma_phien_ban = v_pb_2754 AND NEW.tai_lieu_id = v_tl_2754) OR (NEW.ma_phien_ban = v_pb_238 AND NEW.tai_lieu_id = v_tl_238))
                    AND NEW.trang_thai_hieu_luc = 'DA_XAC_MINH_HIEU_LUC' AND NEW.trang_thai_xu_ly = 'HOAN_TAT'
                ) THEN
                    RAISE EXCEPTION 'ABORT_D5D3_INVALID_PHIEN_BAN_ROW!';
                END IF;
            ELSIF TG_TABLE_NAME IN ('trang_tai_lieu', 'doan_tai_lieu') THEN
                IF NOT (
                    (NEW.phien_ban_id = v_pb_2754 AND NEW.so_trang BETWEEN 1 AND 6)
                    OR (NEW.phien_ban_id = v_pb_238 AND NEW.so_trang = ANY(ARRAY[1,14,15,16,17,19,21,22,28]))
                ) THEN
                    RAISE EXCEPTION 'ABORT_D5D3_INVALID_PAGE_OR_CHUNK_ROW!';
                END IF;
            ELSIF TG_TABLE_NAME = 'tai_lieu_chu_de' THEN
                IF NEW.ma_tai_lieu NOT IN (v_tl_2754, v_tl_238) OR NEW.ma_chu_de IS DISTINCT FROM 'HOC_PHI_HOC_BONG' THEN
                    RAISE EXCEPTION 'ABORT_D5D3_INVALID_CHU_DE_ROW!';
                END IF;
            ELSIF TG_TABLE_NAME = 'tai_lieu_doi_tuong' THEN
                IF NEW.ma_tai_lieu NOT IN (v_tl_2754, v_tl_238) OR NEW.ma_doi_tuong IS DISTINCT FROM 'SINH_VIEN' THEN
                    RAISE EXCEPTION 'ABORT_D5D3_INVALID_DOI_TUONG_ROW!';
                END IF;
            END IF;
            RETURN NEW;
        ELSE
            RAISE EXCEPTION 'ABORT_D5_WRONG_OP_DOC_INSERT: op=% on %!', v_rel.operation_code, TG_TABLE_NAME;
        END IF;
    ELSIF TG_OP = 'DELETE' THEN
        IF v_rel.operation_code NOT IN ('PHASE2C_D5_4030_UNDO', 'PHASE2C_D5D3_2754_238_UNDO') THEN
            RAISE EXCEPTION 'ABORT_D5_WRONG_OP_DOC_DELETE: op=% on %!', v_rel.operation_code, TG_TABLE_NAME;
        END IF;
        IF TG_TABLE_NAME = 'tai_lieu' THEN v_obj_id := OLD.ma_tai_lieu::text;
        ELSIF TG_TABLE_NAME = 'phien_ban_tai_lieu' THEN v_obj_id := OLD.ma_phien_ban::text;
        ELSIF TG_TABLE_NAME = 'trang_tai_lieu' THEN v_obj_id := OLD.ma_trang::text;
        ELSIF TG_TABLE_NAME = 'doan_tai_lieu' THEN v_obj_id := OLD.ma_doan::text;
        ELSIF TG_TABLE_NAME = 'tai_lieu_chu_de' THEN v_obj_id := OLD.ma_tai_lieu::text || ':' || OLD.ma_chu_de;
        ELSIF TG_TABLE_NAME = 'tai_lieu_doi_tuong' THEN v_obj_id := OLD.ma_tai_lieu::text || ':' || OLD.ma_doi_tuong;
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM audit_ops.audit_d5_created_doc_objects o
             WHERE o.run_id = v_rel.target_run_id
               AND o.object_table = TG_TABLE_NAME
               AND o.object_id = v_obj_id
        ) THEN
            RAISE EXCEPTION 'ABORT_D5_PROTECTED_DOC_DELETE: %.% not created by run %!', TG_TABLE_NAME, v_obj_id, v_rel.target_run_id;
        END IF;
        RETURN OLD;
    END IF;
    RAISE EXCEPTION 'ABORT_D5_UNEXPECTED_DOC_OP: %', TG_OP;
END;
$function$;

-- 7. Deferred COMMIT verification trigger for D5d-3 (100% RAISE EXCEPTION, asserts=off safe)
CREATE OR REPLACE FUNCTION audit_ops.verify_d5d3_release_commit()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_tl_2754      CONSTANT UUID := '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9';
    v_pb_2754      CONSTANT UUID := '8702788c-42cb-59d4-a4d0-6a01d68608cc';
    v_tl_238       CONSTANT UUID := '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e';
    v_pb_238       CONSTANT UUID := '79113b3f-0193-5680-998f-343ae8af22c3';
    v_old_512_tl   CONSTANT UUID := 'f4346f0f-fa42-4e6b-bdfd-f65ba0ab36fe';
    v_rel          audit_ops.approved_releases%ROWTYPE;
    v_ar           audit_ops.audit_runs%ROWTYPE;
    v_qa_tot       INT;
    v_qa_act       INT;
    v_qa_hold      INT;
    v_lnks         INT;
    v_tep_cnt      INT;
    v_tl_cnt       INT;
    v_s52_st       TEXT;
    v_s52_lk       INT;
    v_s91_st       TEXT;
    v_s91_lk       INT;
    v_qa_cnt       INT;
    v_qa_sha       TEXT;
    v_pairs_cnt    INT;
    v_pairs_sha    TEXT;
    v_file_cnt     INT;
    v_doc_obj_cnt  INT;
    v_ev_cnt       INT;
    v_restored_qa  INT;
    v_restored_lk  INT;
    v_b2_hold_cnt  INT;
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
    SELECT COUNT(*) INTO v_b2_hold_cnt FROM public.kho_hoi_dap
     WHERE ma_qa IN ('6e15d902-a949-4541-bfd8-6ed22c1e522d'::uuid, '7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0'::uuid, 'a4b694c8-56a9-40b8-a026-7187eaa4d08f'::uuid)
       AND trang_thai_hieu_luc = 'CHO_RA_SOAT';

    IF v_qa_tot <> 150 OR v_qa_act <> 125 OR v_qa_hold <> 25
       OR v_s52_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s52_lk <> 2
       OR v_s91_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s91_lk <> 0
       OR v_b2_hold_cnt <> 3 THEN
        RAISE EXCEPTION 'ABORT_D5D3_COMMIT_QA_DRIFT!';
    END IF;

    IF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
        IF v_lnks <> 208 OR v_tep_cnt <> 4 OR v_tl_cnt <> 32 THEN
            RAISE EXCEPTION 'ABORT_D5D3_COMMIT_APPLY_COUNTS: lnks=%, tep=%, tl=%!', v_lnks, v_tep_cnt, v_tl_cnt;
        END IF;
        SELECT ar.* INTO v_ar FROM audit_ops.audit_runs ar WHERE ar.run_id = NEW.target_run_id AND ar.approval_id = NEW.approval_id;
        IF v_ar.run_id IS NULL THEN RAISE EXCEPTION 'ABORT_D5D3_COMMIT_MISSING_RUN!'; END IF;

        SELECT COUNT(*), coalesce(encode(sha256(convert_to(string_agg(lower(ma_qa::text), ',' ORDER BY lower(ma_qa::text)), 'UTF8')), 'hex'), '')
          INTO v_qa_cnt, v_qa_sha
          FROM audit_ops.audit_before_image_qa_v2 WHERE run_id = NEW.target_run_id;
        IF v_qa_cnt <> 4 OR v_qa_sha IS DISTINCT FROM trim(v_rel.qa8_sha256) THEN
            RAISE EXCEPTION 'ABORT_D5D3_COMMIT_QA4_MISMATCH: cnt=%, sha=%!', v_qa_cnt, v_qa_sha;
        END IF;
        IF (SELECT COUNT(*) FROM audit_ops.audit_before_image_links WHERE run_id = NEW.target_run_id) <> 4 THEN
            RAISE EXCEPTION 'ABORT_D5D3_COMMIT_MISSING_LINK_BEFORE_IMAGE!';
        END IF;

        SELECT COUNT(*), coalesce(encode(sha256(convert_to(string_agg(
                   lower(qa_id::text) || ':' || lower(tai_lieu_id::text) || ':' || lower(phien_ban_id::text) || ':' || lower(doan_id::text) || ':' || so_hieu_van_ban,
                   ',' ORDER BY lower(qa_id::text) || ':' || lower(tai_lieu_id::text) || ':' || lower(phien_ban_id::text) || ':' || lower(doan_id::text) || ':' || so_hieu_van_ban
               ), 'UTF8')), 'hex'), '')
          INTO v_pairs_cnt, v_pairs_sha
          FROM public.hoi_dap_nguon
         WHERE qa_id IN (SELECT ma_qa FROM audit_ops.audit_before_image_qa_v2 WHERE run_id = NEW.target_run_id);
        IF v_pairs_cnt <> 32 OR v_pairs_sha IS DISTINCT FROM trim(v_rel.pairs21_sha256) THEN
            RAISE EXCEPTION 'ABORT_D5D3_COMMIT_PAIRS32_MISMATCH: cnt=%, sha=%!', v_pairs_cnt, v_pairs_sha;
        END IF;

        IF (SELECT COUNT(*) FROM public.hoi_dap_nguon WHERE tai_lieu_id = v_old_512_tl) <> 0 THEN
            RAISE EXCEPTION 'ABORT_D5D3_COMMIT_OLD_512_LINKS_REMAINING!';
        END IF;

        SELECT COUNT(*) INTO v_file_cnt
          FROM audit_ops.audit_created_files f
          JOIN public.tep_tai_lieu t ON t.ma_tep = f.ma_tep
         WHERE f.run_id = NEW.target_run_id
           AND ((t.phien_ban_id = v_pb_2754 AND t.ma_bam_sha256 = '52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de')
             OR (t.phien_ban_id = v_pb_238 AND t.ma_bam_sha256 = 'b9bb871fa524482a1f61d48ba953c0ae5f776326df34292298cf7ce0d2bf5c46'));
        IF v_file_cnt <> 2 THEN RAISE EXCEPTION 'ABORT_D5D3_COMMIT_CREATED_FILES_MISSING: %!', v_file_cnt; END IF;

        SELECT COUNT(*) INTO v_doc_obj_cnt FROM audit_ops.audit_d5_created_doc_objects WHERE run_id = NEW.target_run_id;
        IF v_doc_obj_cnt <> 46 THEN RAISE EXCEPTION 'ABORT_D5D3_COMMIT_DOC_OBJECTS_COUNT: %!', v_doc_obj_cnt; END IF;

        IF (SELECT COUNT(*) FROM public.doan_tai_lieu WHERE phien_ban_id = v_pb_2754) <> 11
           OR (SELECT COUNT(*) FROM public.doan_tai_lieu WHERE phien_ban_id = v_pb_238) <> 12
           OR EXISTS (SELECT 1 FROM public.doan_tai_lieu WHERE phien_ban_id = v_pb_2754 AND noi_dung LIKE '%2677%') THEN
            RAISE EXCEPTION 'ABORT_D5D3_COMMIT_CHUNKS_DRIFT!';
        END IF;

        SELECT COUNT(*) INTO v_ev_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = NEW.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'APPLY' AND e.affected_rows = 88 AND e.total_links_after = v_lnks;
        IF v_ev_cnt <> 1 THEN RAISE EXCEPTION 'ABORT_D5D3_COMMIT_MISSING_APPLY_EVENT!'; END IF;

    ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_UNDO' THEN
        IF v_lnks <> 180 OR v_tep_cnt <> 2 OR v_tl_cnt <> 30 THEN
            RAISE EXCEPTION 'ABORT_D5D3_COMMIT_UNDO_COUNTS: lnks=%, tep=%, tl=%!', v_lnks, v_tep_cnt, v_tl_cnt;
        END IF;
        IF EXISTS (SELECT 1 FROM public.tai_lieu WHERE ma_tai_lieu IN (v_tl_2754, v_tl_238) OR so_hieu IN ('2754/QĐ-ĐHCNGTVT', '238/2025/NĐ-CP')) THEN
            RAISE EXCEPTION 'ABORT_D5D3_COMMIT_UNDO_DOCS_REMAINING!';
        END IF;
        SELECT COUNT(*) INTO v_restored_qa
          FROM audit_ops.audit_before_image_qa_v2 b
          JOIN public.kho_hoi_dap q ON q.ma_qa = b.ma_qa
         WHERE b.run_id = v_rel.target_run_id
           AND q.cau_tra_loi = b.cau_tra_loi
           AND q.dieu_khoan IS NOT DISTINCT FROM b.dieu_khoan
           AND q.so_trang IS NOT DISTINCT FROM b.so_trang
           AND q.thoi_gian_cap_nhat = b.thoi_gian_cap_nhat
           AND q.trang_thai_hieu_luc = b.trang_thai_hieu_luc;
        IF v_restored_qa <> 4 THEN RAISE EXCEPTION 'ABORT_D5D3_COMMIT_UNDO_QA_MISMATCH: %/4!', v_restored_qa; END IF;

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
        IF v_restored_lk <> 4 THEN RAISE EXCEPTION 'ABORT_D5D3_COMMIT_UNDO_LINKS_MISMATCH: %/4!', v_restored_lk; END IF;

        SELECT COUNT(*) INTO v_ev_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = v_rel.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'UNDO' AND e.affected_rows = 88 AND e.total_links_after = v_lnks;
        IF v_ev_cnt <> 1 THEN RAISE EXCEPTION 'ABORT_D5D3_COMMIT_MISSING_UNDO_EVENT!'; END IF;
    END IF;
    RETURN NULL;
END;
$function$;

DROP TRIGGER IF EXISTS trg_commit_verify_d5d3_release ON audit_ops.consumed_approvals;
CREATE CONSTRAINT TRIGGER trg_commit_verify_d5d3_release
    AFTER INSERT ON audit_ops.consumed_approvals
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW
    WHEN (NEW.operation_code IN ('PHASE2C_D5D3_2754_238_APPLY', 'PHASE2C_D5D3_2754_238_UNDO'))
    EXECUTE FUNCTION audit_ops.verify_d5d3_release_commit();

-- Ensure ownership & least-privilege RBAC
ALTER FUNCTION audit_ops.guard_d5d3_consumed_approvals_insert() OWNER TO utt_audit_owner;
ALTER FUNCTION audit_ops.verify_d5d3_release_commit() OWNER TO utt_audit_owner;
ALTER FUNCTION audit_ops.guard_kho_hoi_dap_p2_dml() OWNER TO utt_audit_owner;
ALTER FUNCTION audit_ops.guard_hoi_dap_nguon_dml() OWNER TO utt_audit_owner;
ALTER FUNCTION audit_ops.guard_tep_tai_lieu_dml() OWNER TO utt_audit_owner;
ALTER FUNCTION audit_ops.guard_d5_doc_table_dml() OWNER TO utt_audit_owner;

REVOKE ALL ON FUNCTION audit_ops.guard_d5d3_consumed_approvals_insert() FROM PUBLIC;
REVOKE ALL ON FUNCTION audit_ops.verify_d5d3_release_commit() FROM PUBLIC;

COMMIT;
