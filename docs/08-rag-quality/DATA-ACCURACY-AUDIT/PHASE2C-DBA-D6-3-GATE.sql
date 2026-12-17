-- ============================================================================
-- PHASE2C-DBA-D6-3-GATE.sql
-- Extends audit_ops RBAC & PostgreSQL SECURITY DEFINER triggers for:
--   - PHASE2C_D6_3_6868_6500_APPLY
--   - PHASE2C_D6_3_6868_6500_UNDO
-- Preserves all Pha 1..D5d-3 invariants, STT 52/91, 3 Group B2 (CHO_RA_SOAT),
-- 1710/4030/2754/238, least-privilege RBAC, and check_asserts=off safety.
-- ============================================================================

BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_audit_owner')
       OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_migrator')
       OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_app_runtime') THEN
        RAISE EXCEPTION 'ABORT_D6_3_GATE_MISSING_ROLES';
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
        'PHASE2C_UNDO_ACTIVATE_5QA'::text,
        'PHASE2C_REGISTER_1710_PDF'::text,
        'PHASE2C_UNDO_1710_PDF'::text,
        'PHASE2C_D5_4030_APPLY'::text,
        'PHASE2C_D5_4030_UNDO'::text,
        'PHASE2C_D5D2_B2_APPLY'::text,
        'PHASE2C_D5D2_B2_UNDO'::text,
        'PHASE2C_D5D3_2754_238_APPLY'::text,
        'PHASE2C_D5D3_2754_238_UNDO'::text,
        'PHASE2C_D6_3_6868_6500_APPLY'::text,
        'PHASE2C_D6_3_6868_6500_UNDO'::text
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
        OR ((operation_code)::text = 'PHASE2C_D6_3_6868_6500_APPLY'::text AND pairs21_sha256 IS NOT NULL AND target_run_id IS NULL AND expected_del_count IS NULL)
        OR ((operation_code)::text = 'PHASE2C_D6_3_6868_6500_UNDO'::text AND target_run_id IS NOT NULL AND expected_del_count = 8 AND del_links_sha256 IS NOT NULL)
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
        'PHASE2C_D5D3_2754_238_UNDO'::text,
        'PHASE2C_D6_3_6868_6500_APPLY'::text,
        'PHASE2C_D6_3_6868_6500_UNDO'::text
    ]));

-- Scoped pre-execution baseline trigger for D6-3
CREATE OR REPLACE FUNCTION audit_ops.guard_d6_3_consumed_approvals_insert()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'audit_ops', 'public', 'pg_temp'
AS $function$
DECLARE
    v_rel           audit_ops.approved_releases%ROWTYPE;
    v_qa_tot        INT;
    v_qa_act        INT;
    v_qa_hold       INT;
    v_links         INT;
    v_tep           INT;
    v_tl            INT;
    v_apply_run_cnt INT;
BEGIN
    SELECT * INTO v_rel FROM audit_ops.approved_releases WHERE approval_id = NEW.approval_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'ABORT_D6_3_APPROVAL_NOT_FOUND: %', NEW.approval_id;
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_tot, v_qa_act, v_qa_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_links FROM public.hoi_dap_nguon;
    SELECT COUNT(*) INTO v_tep FROM public.tep_tai_lieu;
    SELECT COUNT(*) INTO v_tl FROM public.tai_lieu;

    IF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_APPLY' THEN
        IF v_qa_tot <> 150 OR v_qa_act <> 125 OR v_qa_hold <> 25 OR v_links <> 208 OR v_tep <> 4 OR v_tl <> 32 THEN
            RAISE EXCEPTION 'ABORT_D6_3_APPLY_BASELINE: tot=% act=% hold=% lnks=% tep=% tl=%',
                v_qa_tot, v_qa_act, v_qa_hold, v_links, v_tep, v_tl;
        END IF;
        IF v_rel.qa8_sha256 <> '415ea2ad44f1e121116d903062109426c0af97a10516fe7c014e4d124f98d9d0' OR v_rel.pairs21_sha256 <> 'a1c9ae2c4625826dc8186664e8cf567dae9a633fe9ad9cc45286992da0015564' THEN
            RAISE EXCEPTION 'ABORT_D6_3_APPLY_HASH_MISMATCH!';
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_UNDO' THEN
        IF v_qa_tot <> 150 OR v_qa_act <> 124 OR v_qa_hold <> 26 OR v_links <> 213 OR v_tep <> 6 OR v_tl <> 34 THEN
            RAISE EXCEPTION 'ABORT_D6_3_UNDO_BASELINE: tot=% act=% hold=% lnks=% tep=% tl=%',
                v_qa_tot, v_qa_act, v_qa_hold, v_links, v_tep, v_tl;
        END IF;
        SELECT COUNT(*) INTO v_apply_run_cnt
          FROM audit_ops.audit_runs r
         WHERE r.run_id = v_rel.target_run_id AND r.execution_mode = 'PHASE2C_D6_3_6868_6500_APPLY';
        IF v_apply_run_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_D6_3_UNDO_TARGET_RUN_NOT_FOUND: %', v_rel.target_run_id;
        END IF;
        IF v_rel.del_links_sha256 <> '4d50d8756fefbf76a830df13f3a4669a8eae88746256b59b07d8094492e83ba0' THEN
            RAISE EXCEPTION 'ABORT_D6_3_UNDO_DEL_HASH_MISMATCH!';
        END IF;
    END IF;
    RETURN NEW;
END;
$function$;

DROP TRIGGER IF EXISTS trg_guard_d6_3_consumed_approvals_insert ON audit_ops.consumed_approvals;
CREATE TRIGGER trg_guard_d6_3_consumed_approvals_insert
    BEFORE INSERT ON audit_ops.consumed_approvals
    FOR EACH ROW
    WHEN (NEW.operation_code IN ('PHASE2C_D6_3_6868_6500_APPLY', 'PHASE2C_D6_3_6868_6500_UNDO'))
    EXECUTE FUNCTION audit_ops.guard_d6_3_consumed_approvals_insert();

-- Update guard_kho_hoi_dap_p2_dml to whitelist D6-3 ONLY for 3 target Q&As
CREATE OR REPLACE FUNCTION audit_ops.guard_kho_hoi_dap_p2_dml()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'audit_ops', 'public', 'pg_temp'
AS $function$
DECLARE
    v_approval_raw TEXT;
    v_approval_id  UUID;
    v_rel          audit_ops.approved_releases%ROWTYPE;
    v_target_5     CONSTANT UUID[] := ARRAY[
        'da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid,
        '4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid,
        'df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid,
        '56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid,
        'cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid
    ];
    v_target_6     CONSTANT UUID[] := ARRAY[
        'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid,
        'da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid,
        '4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid,
        'df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid,
        '56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid,
        'cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid
    ];
    v_target_b2    CONSTANT UUID[] := ARRAY[
        '6e15d902-a949-4541-bfd8-6ed22c1e522d'::uuid,
        '7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0'::uuid,
        'a4b694c8-56a9-40b8-a026-7187eaa4d08f'::uuid
    ];
    v_target_4     CONSTANT UUID[] := ARRAY[
        '0075b5f1-8805-4135-bf91-a815185d060f'::uuid,
        '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid,
        '3a260751-0691-4ad7-ac56-071326596a3c'::uuid,
        'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid
    ];
    v_target_d6_3  CONSTANT UUID[] := ARRAY[
        '91c5966c-d103-4389-9cf4-996017987b56'::uuid,
        'a0792008-2b51-4ae5-a255-065cfc686402'::uuid,
        'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid
    ];
BEGIN
    IF TG_OP IN ('INSERT', 'DELETE') THEN
        RAISE EXCEPTION 'ABORT_P2_FORBIDDEN_QA_OP: % on public.kho_hoi_dap is forbidden!', TG_OP;
    END IF;

    v_approval_raw := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '');
    IF v_approval_raw IS NULL THEN
        RAISE EXCEPTION 'ABORT_P2_UNAPPROVED_QA_UPDATE: Direct UPDATE on public.kho_hoi_dap outside signed release is forbidden!';
    END IF;
    v_approval_id := v_approval_raw::uuid;

    SELECT * INTO v_rel FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'ABORT_P2_UNKNOWN_APPROVAL_ID: %', v_approval_id;
    END IF;

    IF v_rel.operation_code IN ('PHASE2C_D6_3_6868_6500_APPLY', 'PHASE2C_D6_3_6868_6500_UNDO') THEN
        IF NOT (OLD.ma_qa = ANY(v_target_d6_3)) THEN
            RAISE EXCEPTION 'ABORT_D6_3_OUT_OF_SCOPE_QA: %', OLD.ma_qa;
        END IF;
        IF NEW.ma_qa <> OLD.ma_qa OR NEW.cau_hoi IS DISTINCT FROM OLD.cau_hoi
           OR NEW.url_nguon IS DISTINCT FROM OLD.url_nguon
           OR NEW.trang_thai_xac_minh IS DISTINCT FROM OLD.trang_thai_xac_minh
           OR NEW.pham_vi_truy_cap IS DISTINCT FROM OLD.pham_vi_truy_cap
           OR NEW.la_thu_nghiem IS DISTINCT FROM OLD.la_thu_nghiem
           OR NEW.thoi_gian_tao IS DISTINCT FROM OLD.thoi_gian_tao THEN
            RAISE EXCEPTION 'ABORT_D6_3_IMMUTABLE_QA_COLUMN: Only cau_tra_loi/dieu_khoan/so_trang/trang_thai_hieu_luc/thoi_gian_cap_nhat allowed for %!', OLD.ma_qa;
        END IF;
        IF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_APPLY' THEN
            IF OLD.ma_qa = 'a0792008-2b51-4ae5-a255-065cfc686402'::uuid THEN
                IF OLD.trang_thai_hieu_luc <> 'CON_HIEU_LUC' OR NEW.trang_thai_hieu_luc <> 'CHO_RA_SOAT'
                   OR NEW.cau_tra_loi IS DISTINCT FROM OLD.cau_tra_loi THEN
                    RAISE EXCEPTION 'ABORT_D6_3_PT_STATUS_ONLY: %', OLD.ma_qa;
                END IF;
            ELSE
                IF OLD.trang_thai_hieu_luc <> 'CON_HIEU_LUC' OR NEW.trang_thai_hieu_luc <> 'CON_HIEU_LUC' THEN
                    RAISE EXCEPTION 'ABORT_D6_3_QA_STATUS_DRIFT: %', OLD.ma_qa;
                END IF;
            END IF;
        END IF;
        RETURN NEW;
    END IF;

    IF v_rel.operation_code IN ('PHASE2C_D5D3_2754_238_APPLY', 'PHASE2C_D5D3_2754_238_UNDO') THEN
        IF NOT (OLD.ma_qa = ANY(v_target_4)) THEN
            RAISE EXCEPTION 'ABORT_D5D3_OUT_OF_SCOPE_QA: %', OLD.ma_qa;
        END IF;
        IF NEW.ma_qa <> OLD.ma_qa OR NEW.cau_hoi IS DISTINCT FROM OLD.cau_hoi
           OR NEW.url_nguon IS DISTINCT FROM OLD.url_nguon
           OR NEW.trang_thai_xac_minh IS DISTINCT FROM OLD.trang_thai_xac_minh
           OR NEW.trang_thai_hieu_luc IS DISTINCT FROM OLD.trang_thai_hieu_luc
           OR NEW.pham_vi_truy_cap IS DISTINCT FROM OLD.pham_vi_truy_cap
           OR NEW.la_thu_nghiem IS DISTINCT FROM OLD.la_thu_nghiem
           OR NEW.thoi_gian_tao IS DISTINCT FROM OLD.thoi_gian_tao THEN
            RAISE EXCEPTION 'ABORT_D5D3_IMMUTABLE_QA_COLUMN: %', OLD.ma_qa;
        END IF;
        RETURN NEW;
    END IF;

    IF v_rel.operation_code IN ('PHASE2C_D5D2_B2_APPLY', 'PHASE2C_D5D2_B2_UNDO') THEN
        IF NOT (OLD.ma_qa = ANY(v_target_b2)) THEN
            RAISE EXCEPTION 'ABORT_D5D2_OUT_OF_SCOPE_QA: %', OLD.ma_qa;
        END IF;
        IF NEW.ma_qa <> OLD.ma_qa OR NEW.cau_hoi IS DISTINCT FROM OLD.cau_hoi
           OR NEW.cau_tra_loi IS DISTINCT FROM OLD.cau_tra_loi
           OR NEW.dieu_khoan IS DISTINCT FROM OLD.dieu_khoan
           OR NEW.so_trang IS DISTINCT FROM OLD.so_trang
           OR NEW.url_nguon IS DISTINCT FROM OLD.url_nguon
           OR NEW.trang_thai_xac_minh IS DISTINCT FROM OLD.trang_thai_xac_minh
           OR NEW.pham_vi_truy_cap IS DISTINCT FROM OLD.pham_vi_truy_cap
           OR NEW.la_thu_nghiem IS DISTINCT FROM OLD.la_thu_nghiem
           OR NEW.thoi_gian_tao IS DISTINCT FROM OLD.thoi_gian_tao THEN
            RAISE EXCEPTION 'ABORT_D5D2_IMMUTABLE_QA_COLUMN: %', OLD.ma_qa;
        END IF;
        RETURN NEW;
    END IF;

    IF v_rel.operation_code IN ('PHASE2C_ACTIVATE_5QA', 'PHASE2C_UNDO_ACTIVATE_5QA') THEN
        IF NOT (OLD.ma_qa = ANY(v_target_5)) THEN
            RAISE EXCEPTION 'ABORT_P2C_D3_OUT_OF_SCOPE_QA: %', OLD.ma_qa;
        END IF;
        RETURN NEW;
    END IF;

    IF v_rel.operation_code IN ('PHASE2C_REVISE_LINK_QA', 'PHASE2C_UNDO_REVISE_QA') THEN
        IF NOT (OLD.ma_qa = ANY(v_target_6)) THEN
            RAISE EXCEPTION 'ABORT_P2C_OUT_OF_SCOPE_QA: %', OLD.ma_qa;
        END IF;
        RETURN NEW;
    END IF;

    IF v_rel.operation_code NOT IN ('PHASE2_ACTIVATE_QA', 'PHASE2_UNDO_QA') THEN
        RAISE EXCEPTION 'ABORT_P2_UNEXPECTED_OP_FOR_QA: %', v_rel.operation_code;
    END IF;

    RETURN NEW;
END;
$function$;

-- Update guard_hoi_dap_nguon_dml for D6-3 (DELETE 3 old 1892 links, INSERT 8 new 6868/6500 links)
CREATE OR REPLACE FUNCTION audit_ops.guard_hoi_dap_nguon_dml()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'audit_ops', 'public', 'pg_temp'
AS $function$
DECLARE
    v_approval_raw TEXT;
    v_approval_id  UUID;
    v_rel          audit_ops.approved_releases%ROWTYPE;
    v_old_1892     CONSTANT UUID[] := ARRAY[
        '3e077622-d9c1-4d07-a408-4f34b6394c9c'::uuid,
        '9ecfd854-19f1-4caa-98bb-065a536b7c30'::uuid,
        'd99f2fe9-a9c1-40ff-9473-5fd30f2b37d0'::uuid
    ];
    v_old_512      CONSTANT UUID[] := ARRAY[
        '47a7270d-7fa3-4d3b-ad29-c40dda5d544f'::uuid,
        '4abfe8af-04c1-4264-a35e-b9aadaf9de7d'::uuid,
        '6d524316-d3c2-4154-a2d5-ff0bba304329'::uuid,
        '89370055-1a3a-4537-90d5-71cf5284bad7'::uuid
    ];
    v_b2_512       CONSTANT UUID[] := ARRAY[
        '8ccbd0ad-0a54-47b6-b62c-1ad5fc257cc3'::uuid,
        '539f6490-ad4b-4e92-88fe-9c42230ae523'::uuid,
        'bb663051-f543-4950-a7d5-a054341e3528'::uuid
    ];
BEGIN
    IF TG_OP = 'UPDATE' THEN
        RAISE EXCEPTION 'ABORT_FORBIDDEN_LINK_UPDATE: UPDATE on public.hoi_dap_nguon is forbidden!';
    END IF;

    v_approval_raw := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '');
    IF v_approval_raw IS NULL THEN
        RAISE EXCEPTION 'ABORT_UNAPPROVED_LINK_DML: Direct % on public.hoi_dap_nguon outside signed release is forbidden!', TG_OP;
    END IF;
    v_approval_id := v_approval_raw::uuid;

    SELECT * INTO v_rel FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'ABORT_UNKNOWN_APPROVAL_ID_FOR_LINK: %', v_approval_id;
    END IF;

    IF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_APPLY' THEN
        IF TG_OP = 'DELETE' THEN
            IF NOT (OLD.ma_lien_ket = ANY(v_old_1892)) OR OLD.tai_lieu_id <> '733961e9-a366-41c7-bc62-9bedfc11a659'::uuid THEN
                RAISE EXCEPTION 'ABORT_D6_3_PROTECTED_LINK_DELETE: %', OLD.ma_lien_ket;
            END IF;
            RETURN OLD;
        ELSIF TG_OP = 'INSERT' THEN
            IF NOT (
                (NEW.qa_id = '91c5966c-d103-4389-9cf4-996017987b56'::uuid AND NEW.tai_lieu_id = 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid AND NEW.phien_ban_id = '4281d763-6817-5907-893b-a6e3608b9144'::uuid)
                OR (NEW.qa_id = 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid AND NEW.tai_lieu_id = 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid AND NEW.phien_ban_id = 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid)
            ) THEN
                RAISE EXCEPTION 'ABORT_D6_3_OUT_OF_SCOPE_LINK_INSERT: qa=% tl=%', NEW.qa_id, NEW.tai_lieu_id;
            END IF;
            RETURN NEW;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_UNDO' THEN
        IF TG_OP = 'DELETE' THEN
            IF NOT EXISTS (
                SELECT 1 FROM audit_ops.audit_created_links c
                 WHERE c.run_id = v_rel.target_run_id AND c.ma_lien_ket = OLD.ma_lien_ket
            ) THEN
                RAISE EXCEPTION 'ABORT_D6_3_PROTECTED_LINK_DELETE_UNDO: %', OLD.ma_lien_ket;
            END IF;
            RETURN OLD;
        ELSIF TG_OP = 'INSERT' THEN
            IF NOT (NEW.ma_lien_ket = ANY(v_old_1892)) OR NEW.tai_lieu_id <> '733961e9-a366-41c7-bc62-9bedfc11a659'::uuid THEN
                RAISE EXCEPTION 'ABORT_D6_3_UNDO_LINK_RESTORE_MISMATCH: %', NEW.ma_lien_ket;
            END IF;
            RETURN NEW;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
        IF TG_OP = 'DELETE' THEN
            IF NOT (OLD.ma_lien_ket = ANY(v_old_512)) THEN
                RAISE EXCEPTION 'ABORT_D5D3_PROTECTED_LINK_DELETE: %', OLD.ma_lien_ket;
            END IF;
            RETURN OLD;
        ELSIF TG_OP = 'INSERT' THEN
            RETURN NEW;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_UNDO' THEN
        IF TG_OP = 'DELETE' THEN
            IF NOT EXISTS (
                SELECT 1 FROM audit_ops.audit_created_links c
                 WHERE c.run_id = v_rel.target_run_id AND c.ma_lien_ket = OLD.ma_lien_ket
            ) THEN
                RAISE EXCEPTION 'ABORT_D5D3_PROTECTED_LINK_DELETE_UNDO: %', OLD.ma_lien_ket;
            END IF;
            RETURN OLD;
        ELSIF TG_OP = 'INSERT' THEN
            IF NOT (NEW.ma_lien_ket = ANY(v_old_512)) THEN
                RAISE EXCEPTION 'ABORT_D5D3_UNDO_LINK_RESTORE_MISMATCH: %', NEW.ma_lien_ket;
            END IF;
            RETURN NEW;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D5D2_B2_APPLY' THEN
        IF TG_OP = 'DELETE' AND (OLD.ma_lien_ket = ANY(v_b2_512)) THEN
            RETURN OLD;
        END IF;
        RAISE EXCEPTION 'ABORT_D5D2_FORBIDDEN_LINK_OP';
    ELSIF v_rel.operation_code = 'PHASE2C_D5D2_B2_UNDO' THEN
        IF TG_OP = 'INSERT' AND (NEW.ma_lien_ket = ANY(v_b2_512)) THEN
            RETURN NEW;
        END IF;
        RAISE EXCEPTION 'ABORT_D5D2_FORBIDDEN_LINK_UNDO_OP';
    ELSIF TG_OP = 'DELETE' THEN
        IF NOT EXISTS (
            SELECT 1 FROM audit_ops.audit_created_links c
             WHERE c.run_id = v_rel.target_run_id AND c.ma_lien_ket = OLD.ma_lien_ket
        ) THEN
            RAISE EXCEPTION 'ABORT_PROTECTED_LINK_DELETE: %', OLD.ma_lien_ket;
        END IF;
        RETURN OLD;
    END IF;

    RETURN NEW;
END;
$function$;

-- Update guard_tep_tai_lieu_dml for D6-3 (6868 & 6500 PDFs)
CREATE OR REPLACE FUNCTION audit_ops.guard_tep_tai_lieu_dml()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'audit_ops', 'public', 'pg_temp'
AS $function$
DECLARE
    v_approval_raw TEXT;
    v_approval_id  UUID;
    v_rel          audit_ops.approved_releases%ROWTYPE;
BEGIN
    IF TG_OP = 'UPDATE' THEN
        RAISE EXCEPTION 'ABORT_FORBIDDEN_TEP_UPDATE: UPDATE on public.tep_tai_lieu is forbidden!';
    END IF;

    v_approval_raw := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '');
    IF v_approval_raw IS NULL THEN
        RAISE EXCEPTION 'ABORT_UNAPPROVED_TEP_DML: Direct % on public.tep_tai_lieu outside signed release is forbidden!', TG_OP;
    END IF;
    v_approval_id := v_approval_raw::uuid;

    SELECT * INTO v_rel FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'ABORT_UNKNOWN_APPROVAL_ID_FOR_TEP: %', v_approval_id;
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_APPLY' THEN
            IF (NEW.ma_tep = '3f8a7901-8b09-56e2-8131-59b6c852bed8'::uuid
                AND NEW.phien_ban_id = 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid
                AND NEW.duong_dan_luu = 'du_lieu/QUYET_DINH_6868_QD_DHCNGTVT.pdf'
                AND NEW.kich_thuoc_bytes = 1392112
                AND NEW.ma_bam_sha256 = '95210c27be75be39c5c1f0144f48bd3d5b23580148e0bfeb53ec1e7a8f1ec56d')
               OR (NEW.ma_tep = 'f32741e8-0a7a-5860-ab51-5eafe86fddd1'::uuid
                AND NEW.phien_ban_id = '4281d763-6817-5907-893b-a6e3608b9144'::uuid
                AND NEW.duong_dan_luu = 'du_lieu/QUYET_DINH_6500_QD_DHCNGTVT.pdf'
                AND NEW.kich_thuoc_bytes = 1505602
                AND NEW.ma_bam_sha256 = '9342386d7471b3426362d5d54111ce48520698385a0705df4531756c2e5b0973') THEN
                RETURN NEW;
            END IF;
            RAISE EXCEPTION 'ABORT_D6_3_INVALID_TEP_INSERT: %', NEW.ma_tep;
        ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
            IF (NEW.phien_ban_id = '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid AND NEW.ma_bam_sha256 = '52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de')
               OR (NEW.phien_ban_id = '79113b3f-0193-5680-998f-343ae8af22c3'::uuid AND NEW.ma_bam_sha256 = 'b9bb871fa524482a1f61d48ba953c0ae5f776326df34292298cf7ce0d2bf5c46') THEN
                RETURN NEW;
            END IF;
            RAISE EXCEPTION 'ABORT_D5D3_INVALID_TEP_INSERT: %', NEW.ma_tep;
        ELSIF v_rel.operation_code = 'PHASE2C_D5_4030_APPLY' THEN
            RETURN NEW;
        ELSIF v_rel.operation_code = 'PHASE2C_REGISTER_1710_PDF' THEN
            RETURN NEW;
        ELSE
            RAISE EXCEPTION 'ABORT_WRONG_OP_TEP_INSERT: %', v_rel.operation_code;
        END IF;
    ELSIF TG_OP = 'DELETE' THEN
        IF v_rel.operation_code NOT IN ('PHASE2C_D6_3_6868_6500_UNDO', 'PHASE2C_D5D3_2754_238_UNDO', 'PHASE2C_D5_4030_UNDO', 'PHASE2C_UNDO_1710_PDF') THEN
            RAISE EXCEPTION 'ABORT_WRONG_OP_TEP_DELETE: %', v_rel.operation_code;
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM audit_ops.audit_created_files f
             WHERE f.run_id = v_rel.target_run_id AND f.ma_tep = OLD.ma_tep
        ) THEN
            RAISE EXCEPTION 'ABORT_PROTECTED_TEP_DELETE: %', OLD.ma_tep;
        END IF;
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$function$;

-- Update guard_d5_doc_table_dml with nested IF on TG_TABLE_NAME + D6-3 support
CREATE OR REPLACE FUNCTION audit_ops.guard_d5_doc_table_dml()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'audit_ops', 'public', 'pg_temp'
AS $function$
DECLARE
    v_approval_raw TEXT;
    v_approval_id  UUID;
    v_rel          audit_ops.approved_releases%ROWTYPE;
    v_obj_id       TEXT;
    v_tl_ok        BOOLEAN := FALSE;
    v_pb_ok        BOOLEAN := FALSE;
BEGIN
    IF TG_OP = 'UPDATE' THEN
        RAISE EXCEPTION 'ABORT_D5_FORBIDDEN_DOC_OP: % on public.% is forbidden!', TG_OP, TG_TABLE_NAME;
    END IF;

    v_approval_raw := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '');
    IF v_approval_raw IS NULL THEN
        RAISE EXCEPTION 'ABORT_D5_UNAPPROVED_DOC_DML: Direct % on public.% outside release forbidden!', TG_OP, TG_TABLE_NAME;
    END IF;
    v_approval_id := v_approval_raw::uuid;

    SELECT * INTO v_rel FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'ABORT_D5_UNKNOWN_APPROVAL_ID_DOC: %', v_approval_id;
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_APPLY' THEN
            IF TG_TABLE_NAME = 'tai_lieu' THEN
                v_tl_ok := (NEW.ma_tai_lieu = 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid AND NEW.so_hieu = '6868/QĐ-ĐHCNGTVT')
                        OR (NEW.ma_tai_lieu = 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid AND NEW.so_hieu = '6500/QĐ-ĐHCNGTVT');
                IF NOT v_tl_ok THEN RAISE EXCEPTION 'ABORT_D6_3_INVALID_TAI_LIEU: %', NEW.ma_tai_lieu; END IF;
            ELSIF TG_TABLE_NAME = 'phien_ban_tai_lieu' THEN
                v_pb_ok := (NEW.ma_phien_ban = 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid AND NEW.tai_lieu_id = 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid)
                        OR (NEW.ma_phien_ban = '4281d763-6817-5907-893b-a6e3608b9144'::uuid AND NEW.tai_lieu_id = 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid);
                IF NOT v_pb_ok THEN RAISE EXCEPTION 'ABORT_D6_3_INVALID_PHIEN_BAN: %', NEW.ma_phien_ban; END IF;
            ELSIF TG_TABLE_NAME IN ('trang_tai_lieu', 'doan_tai_lieu') THEN
                IF NEW.phien_ban_id NOT IN ('e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid) THEN
                    RAISE EXCEPTION 'ABORT_D6_3_INVALID_DOC_CHILD_PB: %', NEW.phien_ban_id;
                END IF;
            ELSIF TG_TABLE_NAME IN ('tai_lieu_chu_de', 'tai_lieu_doi_tuong') THEN
                IF NEW.ma_tai_lieu NOT IN ('d562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid) THEN
                    RAISE EXCEPTION 'ABORT_D6_3_INVALID_TAXONOMY: %', NEW.ma_tai_lieu;
                END IF;
            END IF;
            RETURN NEW;
        ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
            IF TG_TABLE_NAME IN ('tai_lieu', 'tai_lieu_chu_de', 'tai_lieu_doi_tuong') THEN
                IF NEW.ma_tai_lieu NOT IN ('1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid) THEN
                    RAISE EXCEPTION 'ABORT_D5D3_INVALID_DOC_TL: %', NEW.ma_tai_lieu;
                END IF;
            ELSIF TG_TABLE_NAME = 'phien_ban_tai_lieu' THEN
                IF NEW.tai_lieu_id NOT IN ('1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid) THEN
                    RAISE EXCEPTION 'ABORT_D5D3_INVALID_DOC_PB: %', NEW.ma_phien_ban;
                END IF;
            ELSIF TG_TABLE_NAME IN ('trang_tai_lieu', 'doan_tai_lieu') THEN
                IF NEW.phien_ban_id NOT IN ('8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid) THEN
                    RAISE EXCEPTION 'ABORT_D5D3_INVALID_DOC_CHILD: %', NEW.phien_ban_id;
                END IF;
            END IF;
            RETURN NEW;
        ELSIF v_rel.operation_code = 'PHASE2C_D5_4030_APPLY' THEN
            RETURN NEW;
        ELSE
            RAISE EXCEPTION 'ABORT_D5_WRONG_OP_DOC_INSERT: op=% on %!', v_rel.operation_code, TG_TABLE_NAME;
        END IF;
    ELSIF TG_OP = 'DELETE' THEN
        IF v_rel.operation_code NOT IN ('PHASE2C_D6_3_6868_6500_UNDO', 'PHASE2C_D5D3_2754_238_UNDO', 'PHASE2C_D5_4030_UNDO') THEN
            RAISE EXCEPTION 'ABORT_D5_WRONG_OP_DOC_DELETE: op=% on %!', v_rel.operation_code, TG_TABLE_NAME;
        END IF;
        IF TG_TABLE_NAME = 'tai_lieu' THEN v_obj_id := OLD.ma_tai_lieu::text;
        ELSIF TG_TABLE_NAME = 'phien_ban_tai_lieu' THEN v_obj_id := OLD.ma_phien_ban::text;
        ELSIF TG_TABLE_NAME = 'trang_tai_lieu' THEN v_obj_id := OLD.ma_trang::text;
        ELSIF TG_TABLE_NAME = 'doan_tai_lieu' THEN v_obj_id := OLD.ma_doan::text;
        ELSIF TG_TABLE_NAME = 'tai_lieu_chu_de' THEN v_obj_id := OLD.ma_tai_lieu::text || ':' || OLD.ma_chu_de::text;
        ELSIF TG_TABLE_NAME = 'tai_lieu_doi_tuong' THEN v_obj_id := OLD.ma_tai_lieu::text || ':' || OLD.ma_doi_tuong::text;
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM audit_ops.audit_d5_created_doc_objects o
             WHERE o.run_id = v_rel.target_run_id AND o.object_table = TG_TABLE_NAME AND o.object_id = v_obj_id
        ) THEN
            RAISE EXCEPTION 'ABORT_D5_PROTECTED_DOC_DELETE: %.% not created by run %!', TG_TABLE_NAME, v_obj_id, v_rel.target_run_id;
        END IF;
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$function$;

-- Deferred commit verifier for D6-3
CREATE OR REPLACE FUNCTION audit_ops.verify_d6_3_release_commit()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO 'audit_ops', 'public', 'pg_temp'
AS $function$
DECLARE
    v_rel          audit_ops.approved_releases%ROWTYPE;
    v_lnks         INT;
    v_tep_cnt      INT;
    v_tl_cnt       INT;
    v_qa_act       INT;
    v_qa_hold      INT;
    v_file_cnt     INT;
    v_doc_obj_cnt  INT;
    v_ev_cnt       INT;
    v_restored_qa  INT;
    v_restored_lk  INT;
BEGIN
    SELECT * INTO v_rel FROM audit_ops.approved_releases WHERE approval_id = NEW.approval_id;
    SELECT COUNT(*) INTO v_lnks FROM public.hoi_dap_nguon;
    SELECT COUNT(*) INTO v_tep_cnt FROM public.tep_tai_lieu;
    SELECT COUNT(*) INTO v_tl_cnt FROM public.tai_lieu;
    SELECT COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_act, v_qa_hold FROM public.kho_hoi_dap;

    IF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_APPLY' THEN
        IF v_lnks <> 213 OR v_tep_cnt <> 6 OR v_tl_cnt <> 34 OR v_qa_act <> 124 OR v_qa_hold <> 26 THEN
            RAISE EXCEPTION 'ABORT_D6_3_COMMIT_COUNTS: lnks=% tep=% tl=% act=% hold=%',
                v_lnks, v_tep_cnt, v_tl_cnt, v_qa_act, v_qa_hold;
        END IF;
        IF EXISTS (SELECT 1 FROM public.hoi_dap_nguon WHERE tai_lieu_id = '733961e9-a366-41c7-bc62-9bedfc11a659'::uuid) THEN
            RAISE EXCEPTION 'ABORT_D6_3_COMMIT_1892_LINKS_REMAINING!';
        END IF;
        IF (SELECT trang_thai_hieu_luc FROM public.kho_hoi_dap WHERE ma_qa = 'a0792008-2b51-4ae5-a255-065cfc686402'::uuid) <> 'CHO_RA_SOAT' THEN
            RAISE EXCEPTION 'ABORT_D6_3_COMMIT_PT_NOT_HOLD!';
        END IF;
        SELECT COUNT(*) INTO v_file_cnt FROM audit_ops.audit_created_files WHERE run_id = NEW.target_run_id;
        IF v_file_cnt <> 2 THEN RAISE EXCEPTION 'ABORT_D6_3_COMMIT_FILES_CNT: %', v_file_cnt; END IF;
        SELECT COUNT(*) INTO v_doc_obj_cnt FROM audit_ops.audit_d5_created_doc_objects WHERE run_id = NEW.target_run_id;
        IF v_doc_obj_cnt <> 32 THEN RAISE EXCEPTION 'ABORT_D6_3_COMMIT_DOC_OBJS_CNT: %', v_doc_obj_cnt; END IF;
        SELECT COUNT(*) INTO v_ev_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = NEW.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'APPLY' AND e.total_links_after = v_lnks;
        IF v_ev_cnt <> 1 THEN RAISE EXCEPTION 'ABORT_D6_3_COMMIT_MISSING_EVENT!'; END IF;

    ELSIF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_UNDO' THEN
        IF v_lnks <> 208 OR v_tep_cnt <> 4 OR v_tl_cnt <> 32 OR v_qa_act <> 125 OR v_qa_hold <> 25 THEN
            RAISE EXCEPTION 'ABORT_D6_3_COMMIT_UNDO_COUNTS: lnks=% tep=% tl=% act=% hold=%',
                v_lnks, v_tep_cnt, v_tl_cnt, v_qa_act, v_qa_hold;
        END IF;
        IF EXISTS (SELECT 1 FROM public.tai_lieu WHERE ma_tai_lieu IN ('d562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid)) THEN
            RAISE EXCEPTION 'ABORT_D6_3_COMMIT_UNDO_DOCS_REMAINING!';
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
        IF v_restored_qa <> 3 THEN RAISE EXCEPTION 'ABORT_D6_3_COMMIT_UNDO_QA_MISMATCH: %/3', v_restored_qa; END IF;

        SELECT COUNT(*) INTO v_restored_lk
          FROM audit_ops.audit_before_image_links b
          JOIN public.hoi_dap_nguon h ON h.ma_lien_ket = b.ma_lien_ket
         WHERE b.run_id = v_rel.target_run_id
           AND h.qa_id = b.qa_id
           AND h.tai_lieu_id IS NOT DISTINCT FROM b.tai_lieu_id
           AND h.phien_ban_id IS NOT DISTINCT FROM b.phien_ban_id
           AND h.doan_id IS NOT DISTINCT FROM b.doan_id;
        IF v_restored_lk <> 3 THEN RAISE EXCEPTION 'ABORT_D6_3_COMMIT_UNDO_LINKS_MISMATCH: %/3', v_restored_lk; END IF;

        SELECT COUNT(*) INTO v_ev_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = v_rel.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'UNDO' AND e.total_links_after = v_lnks;
        IF v_ev_cnt <> 1 THEN RAISE EXCEPTION 'ABORT_D6_3_COMMIT_MISSING_UNDO_EVENT!'; END IF;
    END IF;
    RETURN NULL;
END;
$function$;

DROP TRIGGER IF EXISTS trg_commit_verify_d6_3_release ON audit_ops.consumed_approvals;
CREATE CONSTRAINT TRIGGER trg_commit_verify_d6_3_release
    AFTER INSERT ON audit_ops.consumed_approvals
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW
    WHEN (NEW.operation_code IN ('PHASE2C_D6_3_6868_6500_APPLY', 'PHASE2C_D6_3_6868_6500_UNDO'))
    EXECUTE FUNCTION audit_ops.verify_d6_3_release_commit();

ALTER FUNCTION audit_ops.guard_d6_3_consumed_approvals_insert() OWNER TO utt_audit_owner;
ALTER FUNCTION audit_ops.verify_d6_3_release_commit() OWNER TO utt_audit_owner;
ALTER FUNCTION audit_ops.guard_kho_hoi_dap_p2_dml() OWNER TO utt_audit_owner;
ALTER FUNCTION audit_ops.guard_hoi_dap_nguon_dml() OWNER TO utt_audit_owner;
ALTER FUNCTION audit_ops.guard_tep_tai_lieu_dml() OWNER TO utt_audit_owner;
ALTER FUNCTION audit_ops.guard_d5_doc_table_dml() OWNER TO utt_audit_owner;

REVOKE ALL ON FUNCTION audit_ops.guard_d6_3_consumed_approvals_insert() FROM PUBLIC;
REVOKE ALL ON FUNCTION audit_ops.verify_d6_3_release_commit() FROM PUBLIC;

COMMIT;
