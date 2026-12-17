-- ============================================================================
-- UTT AI ASSISTANT - PHASE 2 DBA GATE & AUDIT EXTENSION FOR P2 (8-QA ACTIVATE)
-- Mục đích: Mở rộng tối thiểu RBAC và schema audit_ops của Pha 1 để hỗ trợ
--           riêng thao tác PHASE2_ACTIVATE_QA và PHASE2_UNDO_QA trên Staging 5435,
--           trong khi giữ nguyên 100% cơ chế khóa & bất biến của Pha 1.
-- Thực thi: CHỈ chạy bởi DBA (utt_dba_breakglass) SAU KHI ĐƯỢC PHÊ DUYỆT RIÊNG.
-- ============================================================================

\set ON_ERROR_STOP on

DO $$
DECLARE
    v_sys_id BIGINT;
BEGIN
    SELECT system_identifier INTO v_sys_id FROM pg_control_system();
    IF current_database() IS DISTINCT FROM 'utt_ai_assistant_staging'
       OR inet_server_port() IS DISTINCT FROM 5435
       OR v_sys_id IS DISTINCT FROM 7714358299993459420 THEN
        RAISE EXCEPTION 'ABORT_P2_DBA_WRONG_TARGET: db=%, port=%, sysid=%',
            current_database(), inet_server_port(), v_sys_id;
    END IF;
END $$;

BEGIN;

-- 1. Mở rộng ràng buộc operation_code trên audit_ops.approved_releases & consumed_approvals
ALTER TABLE audit_ops.approved_releases
    DROP CONSTRAINT IF EXISTS approved_releases_operation_code_check;
ALTER TABLE audit_ops.approved_releases
    ADD CONSTRAINT approved_releases_operation_code_check
    CHECK ((operation_code)::text = ANY (ARRAY[
        'PHASE1_APPLY'::text,
        'PHASE1_UNDO'::text,
        'PHASE2_ACTIVATE_QA'::text,
        'PHASE2_UNDO_QA'::text
    ]));

ALTER TABLE audit_ops.approved_releases
    DROP CONSTRAINT IF EXISTS approved_releases_check1;
ALTER TABLE audit_ops.approved_releases
    ADD CONSTRAINT approved_releases_check1
    CHECK (
        (
            (operation_code)::text = 'PHASE1_APPLY'::text
            AND pairs21_sha256 IS NOT NULL
            AND target_run_id IS NULL
        ) OR (
            (operation_code)::text = 'PHASE1_UNDO'::text
            AND target_run_id IS NOT NULL
            AND expected_del_count IS NOT NULL
            AND del_links_sha256 IS NOT NULL
        ) OR (
            (operation_code)::text = 'PHASE2_ACTIVATE_QA'::text
            AND pairs21_sha256 IS NULL
            AND target_run_id IS NULL
        ) OR (
            (operation_code)::text = 'PHASE2_UNDO_QA'::text
            AND target_run_id IS NOT NULL
            AND expected_del_count = 8
        )
    );

ALTER TABLE audit_ops.consumed_approvals
    DROP CONSTRAINT IF EXISTS consumed_approvals_operation_code_check;
ALTER TABLE audit_ops.consumed_approvals
    ADD CONSTRAINT consumed_approvals_operation_code_check
    CHECK ((operation_code)::text = ANY (ARRAY[
        'PHASE1_APPLY'::text,
        'PHASE1_UNDO'::text,
        'PHASE2_ACTIVATE_QA'::text,
        'PHASE2_UNDO_QA'::text
    ]));

-- 2. Cập nhật guard_consumed_approvals_insert() để giữ nguyên P1 và kiểm soát P2 baseline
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

    IF v_rel.operation_code IN ('PHASE1_UNDO', 'PHASE2_UNDO_QA')
       AND NEW.target_run_id IS DISTINCT FROM v_rel.target_run_id THEN
        RAISE EXCEPTION 'ABORT_GATE_UNDO_TARGET_MISMATCH: Expected target_run_id %, got %!',
            v_rel.target_run_id, NEW.target_run_id;
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_total, v_qa_active, v_qa_hold
      FROM public.kho_hoi_dap;

    IF v_rel.operation_code IN ('PHASE1_APPLY', 'PHASE1_UNDO', 'PHASE2_ACTIVATE_QA') THEN
        IF v_qa_total <> 150 OR v_qa_active <> 115 OR v_qa_hold <> 35 THEN
            RAISE EXCEPTION 'ABORT_GATE_BASELINE_115_35_VIOLATED: Pre-transaction kho_hoi_dap must be 150 (115/35), got % (% / %)!',
                v_qa_total, v_qa_active, v_qa_hold;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2_UNDO_QA' THEN
        IF v_qa_total <> 150 OR v_qa_active <> 123 OR v_qa_hold <> 27 THEN
            RAISE EXCEPTION 'ABORT_GATE_P2_UNDO_BASELINE_VIOLATED: Pre-undo kho_hoi_dap must be 150 (123/27), got % (% / %)!',
                v_qa_total, v_qa_active, v_qa_hold;
        END IF;
        SELECT COUNT(*) INTO v_orig_apply
          FROM audit_ops.audit_runs r
         WHERE r.run_id = v_rel.target_run_id
           AND r.plan_code = v_rel.plan_code;
        IF v_orig_apply <> 1 THEN
            RAISE EXCEPTION 'ABORT_GATE_P2_UNDO_MISSING_RUN: Target run_id % not found for plan %!',
                v_rel.target_run_id, v_rel.plan_code;
        END IF;
    END IF;

    NEW.consumed_by           := session_user;
    NEW.consumed_xid          := pg_current_xact_id();
    NEW.baseline_links_count  := (SELECT COUNT(*) FROM public.hoi_dap_nguon);
    NEW.baseline_qa150_sha256 := audit_ops.compute_kho_hoi_dap_sha256();
    RETURN NEW;
END;
$function$;

-- 3. Trigger bảo vệ public.kho_hoi_dap: chỉ cho phép UPDATE đúng cột trạng thái/thời gian trong giao dịch P2 đã duyệt
CREATE OR REPLACE FUNCTION audit_ops.guard_kho_hoi_dap_p2_dml()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'pg_catalog', 'audit_ops', 'public'
AS $function$
DECLARE
    v_blocked_stt91 CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';
    v_rel           audit_ops.approved_releases%ROWTYPE;
BEGIN
    IF TG_OP IN ('INSERT', 'DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_FORBIDDEN_KHO_HOI_DAP_OP: % on public.kho_hoi_dap is forbidden!', TG_OP;
    END IF;

    SELECT r.*
      INTO v_rel
      FROM audit_ops.consumed_approvals c
      JOIN audit_ops.approved_releases r ON r.approval_id = c.approval_id
     WHERE c.consumed_xid = pg_current_xact_id();

    IF v_rel.approval_id IS NULL OR v_rel.operation_code NOT IN ('PHASE2_ACTIVATE_QA', 'PHASE2_UNDO_QA') THEN
        RAISE EXCEPTION 'ABORT_UNAPPROVED_DML_ON_KHO_HOI_DAP: Direct ad-hoc UPDATE on public.kho_hoi_dap outside an active PHASE2_ACTIVATE_QA/PHASE2_UNDO_QA release is strictly forbidden!';
    END IF;

    IF OLD.ma_qa = v_blocked_stt91 THEN
        RAISE EXCEPTION 'ABORT_GATE_STT91_BLOCKED: Modifying blocked STT 91 (%) is strictly forbidden!', v_blocked_stt91;
    END IF;

    IF NEW.ma_qa IS DISTINCT FROM OLD.ma_qa
       OR NEW.cau_hoi IS DISTINCT FROM OLD.cau_hoi
       OR NEW.cau_tra_loi IS DISTINCT FROM OLD.cau_tra_loi
       OR NEW.trang_thai_xac_minh IS DISTINCT FROM OLD.trang_thai_xac_minh
       OR NEW.pham_vi_truy_cap IS DISTINCT FROM OLD.pham_vi_truy_cap
       OR NEW.la_thu_nghiem IS DISTINCT FROM OLD.la_thu_nghiem
       OR NEW.dieu_khoan IS DISTINCT FROM OLD.dieu_khoan
       OR NEW.so_trang IS DISTINCT FROM OLD.so_trang
       OR NEW.url_nguon IS DISTINCT FROM OLD.url_nguon
       OR NEW.thoi_gian_tao IS DISTINCT FROM OLD.thoi_gian_tao THEN
        RAISE EXCEPTION 'ABORT_P2_IMMUTABLE_QA_FIELDS_CHANGED: Only trang_thai_hieu_luc and thoi_gian_cap_nhat may change in P2!';
    END IF;

    IF v_rel.operation_code = 'PHASE2_ACTIVATE_QA' THEN
        IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
           OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC'
           OR OLD.trang_thai_xac_minh IS DISTINCT FROM 'DA_XAC_MINH'
           OR OLD.la_thu_nghiem IS TRUE THEN
            RAISE EXCEPTION 'ABORT_P2_INVALID_ACTIVATE_TRANSITION: Invalid Q&A state for ma_qa=% (% / xac_minh=% / thu_nghiem=%)!',
                OLD.ma_qa, OLD.trang_thai_hieu_luc, OLD.trang_thai_xac_minh, OLD.la_thu_nghiem;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2_UNDO_QA' THEN
        IF OLD.trang_thai_hieu_luc IS DISTINCT FROM 'CON_HIEU_LUC'
           OR NEW.trang_thai_hieu_luc IS DISTINCT FROM 'CHO_RA_SOAT'
           OR NOT EXISTS (
               SELECT 1 FROM audit_ops.audit_before_image_qa b
                WHERE b.run_id = v_rel.target_run_id AND b.ma_qa = OLD.ma_qa
           ) THEN
            RAISE EXCEPTION 'ABORT_P2_INVALID_UNDO_TRANSITION: ma_qa=% is not a before-image member of target_run_id=%!',
                OLD.ma_qa, v_rel.target_run_id;
        END IF;
    END IF;

    RETURN NEW;
END;
$function$;

DROP TRIGGER IF EXISTS trg_guard_kho_hoi_dap_p2_row ON public.kho_hoi_dap;
CREATE TRIGGER trg_guard_kho_hoi_dap_p2_row
    BEFORE INSERT OR UPDATE OR DELETE ON public.kho_hoi_dap
    FOR EACH ROW EXECUTE FUNCTION audit_ops.guard_kho_hoi_dap_p2_dml();

-- 4. Cập nhật verify_approved_release_commit() bổ sung hậu kiểm commit-gate cho PHASE2_ACTIVATE_QA và PHASE2_UNDO_QA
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
    v_p2_active_match       INT;
    v_p2_restored_match     INT;
    v_stt91_status          TEXT;
BEGIN
    SELECT r.* INTO v_rel
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = NEW.approval_id;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_total_after, v_qa_active_after, v_qa_hold_after
      FROM public.kho_hoi_dap;

    IF EXISTS (SELECT 1 FROM public.hoi_dap_nguon WHERE qa_id = v_blocked_stt91) THEN
        RAISE EXCEPTION 'ABORT_COMMIT_GATE_STT91_LINKED: Blocked STT 91 must have 0 links!';
    END IF;

    SELECT trang_thai_hieu_luc INTO v_stt91_status
      FROM public.kho_hoi_dap WHERE ma_qa = v_blocked_stt91;
    IF v_stt91_status IS DISTINCT FROM 'CHO_RA_SOAT' THEN
        RAISE EXCEPTION 'ABORT_COMMIT_GATE_STT91_ACTIVATED: Blocked STT 91 must stay CHO_RA_SOAT!';
    END IF;

    SELECT COUNT(*) INTO v_live_links_after FROM public.hoi_dap_nguon;

    IF v_rel.operation_code IN ('PHASE1_APPLY', 'PHASE1_UNDO') THEN
        v_qa150_sha_after := audit_ops.compute_kho_hoi_dap_sha256();
        IF v_qa_total_after <> 150
           OR v_qa_active_after <> 115
           OR v_qa_hold_after <> 35
           OR v_qa150_sha_after IS DISTINCT FROM trim(NEW.baseline_qa150_sha256) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_QA_MUTATED: kho_hoi_dap invariant 150 (115/35) or SHA-256 digest changed!';
        END IF;
    END IF;

    IF v_rel.operation_code = 'PHASE1_APPLY' THEN
        SELECT ar.* INTO v_ar
          FROM audit_ops.audit_runs ar
         WHERE ar.run_id = NEW.target_run_id
           AND ar.approval_id = NEW.approval_id;

        IF v_ar.run_id IS NULL THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_MISSING_AUDIT_RUN: Consumed approval % has no matching audit_ops.audit_runs record!',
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

        SELECT COUNT(*) INTO v_created_cnt FROM audit_ops.audit_created_links WHERE run_id = NEW.target_run_id;
        SELECT COUNT(*) INTO v_created_live_match
          FROM audit_ops.audit_created_links c
          JOIN public.hoi_dap_nguon h
            ON h.ma_lien_ket = c.ma_lien_ket AND h.qa_id = c.qa_id AND h.tai_lieu_id = c.tai_lieu_id
           AND h.phien_ban_id = c.phien_ban_id AND h.doan_id = c.doan_id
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
           AND h.tai_lieu_id = v_tl_1710 AND h.phien_ban_id = v_pb_1710;

        IF v_live_pairs21_cnt <> 21 OR v_live_pairs21_sha IS DISTINCT FROM trim(v_rel.pairs21_sha256) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_PAIRS21_HASH_MISMATCH: cnt=%, sha=% != %!',
                v_live_pairs21_cnt, v_live_pairs21_sha, trim(v_rel.pairs21_sha256);
        END IF;

        SELECT COUNT(*) INTO v_event_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = NEW.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type IN ('APPLY', 'APPLY_NOOP') AND e.affected_rows = v_ar.inserted_count
           AND e.total_links_after = v_live_links_after;
        IF v_event_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_MISSING_APPLY_EVENT: approval=%!', NEW.approval_id;
        END IF;

    ELSIF v_rel.operation_code = 'PHASE1_UNDO' THEN
        IF v_live_links_after <> (NEW.baseline_links_count - v_rel.expected_del_count) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_UNDO_COUNT_MISMATCH!';
        END IF;
        SELECT COUNT(*) INTO v_remaining_undo_rows FROM public.hoi_dap_nguon h JOIN audit_ops.audit_created_links c ON c.ma_lien_ket = h.ma_lien_ket WHERE c.run_id = v_rel.target_run_id;
        IF v_remaining_undo_rows <> 0 THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_INCOMPLETE_UNDO!'; END IF;
        SELECT r.pre_target_qa_links INTO v_expected_pre_rows FROM audit_ops.audit_runs r WHERE r.run_id = v_rel.target_run_id;
        SELECT COUNT(*) INTO v_preserved_pre_rows FROM audit_ops.audit_before_image_links b JOIN public.hoi_dap_nguon h ON h.ma_lien_ket = b.ma_lien_ket WHERE b.run_id = v_rel.target_run_id;
        IF v_preserved_pre_rows IS DISTINCT FROM v_expected_pre_rows THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_PRE_LINKS_DAMAGED!'; END IF;
        SELECT COUNT(*) INTO v_event_cnt FROM audit_ops.audit_events e WHERE e.run_id = v_rel.target_run_id AND e.approval_id = NEW.approval_id AND e.event_type IN ('UNDO', 'UNDO_NOOP') AND e.affected_rows = v_rel.expected_del_count AND e.total_links_after = v_live_links_after;
        IF v_event_cnt <> 1 THEN RAISE EXCEPTION 'ABORT_COMMIT_GATE_MISSING_UNDO_EVENT!'; END IF;

    ELSIF v_rel.operation_code = 'PHASE2_ACTIVATE_QA' THEN
        IF v_qa_total_after <> 150 OR v_qa_active_after <> 123 OR v_qa_hold_after <> 27 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_COUNT_MISMATCH: Expected 150 (123/27), got % (% / %)!',
                v_qa_total_after, v_qa_active_after, v_qa_hold_after;
        END IF;
        IF v_live_links_after IS DISTINCT FROM NEW.baseline_links_count THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_LINKS_CHANGED: links % != baseline %!', v_live_links_after, NEW.baseline_links_count;
        END IF;

        SELECT ar.* INTO v_ar FROM audit_ops.audit_runs ar WHERE ar.run_id = NEW.target_run_id AND ar.approval_id = NEW.approval_id;
        IF v_ar.run_id IS NULL THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_MISSING_RUN: approval=%!', NEW.approval_id;
        END IF;

        SELECT COUNT(*),
               coalesce(encode(sha256(convert_to(string_agg(lower(ma_qa::text), ',' ORDER BY lower(ma_qa::text)), 'UTF8')), 'hex'), '')
          INTO v_qa8_cnt, v_qa8_sha
          FROM audit_ops.audit_before_image_qa WHERE run_id = NEW.target_run_id;
        IF v_qa8_cnt <> 8 OR v_qa8_sha IS DISTINCT FROM trim(v_rel.qa8_sha256) THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_QA8_MISMATCH: cnt=%, sha=% != %!', v_qa8_cnt, v_qa8_sha, trim(v_rel.qa8_sha256);
        END IF;

        SELECT COUNT(*) INTO v_p2_active_match
          FROM audit_ops.audit_before_image_qa b
          JOIN public.kho_hoi_dap q ON q.ma_qa = b.ma_qa
         WHERE b.run_id = NEW.target_run_id
           AND b.trang_thai_hieu_luc = 'CHO_RA_SOAT'
           AND q.trang_thai_hieu_luc = 'CON_HIEU_LUC'
           AND q.cau_hoi = b.cau_hoi
           AND q.cau_tra_loi = b.cau_tra_loi;
        IF v_p2_active_match <> 8 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_ACTIVE_MATCH_FAILED: matched=%/8!', v_p2_active_match;
        END IF;

        SELECT COUNT(*) INTO v_event_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = NEW.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'APPLY' AND e.affected_rows = 8 AND e.total_links_after = v_live_links_after;
        IF v_event_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_MISSING_EVENT!';
        END IF;

    ELSIF v_rel.operation_code = 'PHASE2_UNDO_QA' THEN
        IF v_qa_total_after <> 150 OR v_qa_active_after <> 115 OR v_qa_hold_after <> 35 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_UNDO_COUNT_MISMATCH: Expected 150 (115/35), got % (% / %)!',
                v_qa_total_after, v_qa_active_after, v_qa_hold_after;
        END IF;
        IF v_live_links_after IS DISTINCT FROM NEW.baseline_links_count THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_UNDO_LINKS_CHANGED!';
        END IF;
        SELECT COUNT(*) INTO v_p2_restored_match
          FROM audit_ops.audit_before_image_qa b
          JOIN public.kho_hoi_dap q ON q.ma_qa = b.ma_qa
         WHERE b.run_id = v_rel.target_run_id
           AND q.trang_thai_hieu_luc = b.trang_thai_hieu_luc
           AND q.thoi_gian_cap_nhat = b.thoi_gian_cap_nhat
           AND q.cau_hoi = b.cau_hoi
           AND q.cau_tra_loi = b.cau_tra_loi;
        IF v_p2_restored_match <> 8 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_RESTORE_MISMATCH: restored=%/8!', v_p2_restored_match;
        END IF;
        SELECT COUNT(*) INTO v_event_cnt
          FROM audit_ops.audit_events e
         WHERE e.run_id = v_rel.target_run_id AND e.approval_id = NEW.approval_id
           AND e.event_type = 'UNDO' AND e.affected_rows = 8 AND e.total_links_after = v_live_links_after;
        IF v_event_cnt <> 1 THEN
            RAISE EXCEPTION 'ABORT_COMMIT_GATE_P2_UNDO_MISSING_EVENT!';
        END IF;
    END IF;

    RETURN NULL;
END;
$function$;

-- 5. Cấp quyền tối thiểu theo cột cho utt_migrator (KHÔNG cấp cho utt_app_runtime)
REVOKE ALL ON public.kho_hoi_dap FROM utt_migrator;
GRANT SELECT ON public.kho_hoi_dap TO utt_migrator;
GRANT UPDATE (trang_thai_hieu_luc, thoi_gian_cap_nhat) ON public.kho_hoi_dap TO utt_migrator;
GRANT INSERT, SELECT ON audit_ops.audit_before_image_qa TO utt_migrator;

COMMIT;
