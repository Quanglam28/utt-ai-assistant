-- ============================================================================
-- PHASE2C-D4-TARGETED-UNDO.sql
-- Reverts ONLY the exact tep_tai_lieu row recorded by target_run_id.
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id    UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256  TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_target_run_id  UUID := NULLIF(trim(coalesce(current_setting('utt.undo_run_id', true), '')), '')::uuid;
    v_del_cnt        INT;
    v_tep_after      INT;
    v_qa_tot         INT;
    v_qa_act         INT;
    v_qa_hold        INT;
    v_lnks           INT;
BEGIN
    IF v_approval_id IS NULL OR v_target_run_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_D4_UNDO_MISSING_BINDING';
    END IF;

    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256, issued_at_epoch, expires_at_epoch
    )
    SELECT r.approval_id, r.key_id, r.operation_code, r.plan_code, v_target_run_id,
           r.script_version, v_script_sha256, r.manifest_sha256, r.signature_sha256, r.issued_at_epoch, r.expires_at_epoch
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    DELETE FROM public.tep_tai_lieu t
     USING audit_ops.audit_created_files f
     WHERE f.run_id = v_target_run_id
       AND t.ma_tep = f.ma_tep
       AND t.phien_ban_id = f.phien_ban_id;
    GET DIAGNOSTICS v_del_cnt = ROW_COUNT;
    IF v_del_cnt <> 1 THEN
        RAISE EXCEPTION 'ABORT_D4_UNDO_ROWCOUNT: expected 1, got %', v_del_cnt;
    END IF;

    SELECT COUNT(*) INTO v_tep_after FROM public.tep_tai_lieu;
    IF v_tep_after <> 0 THEN
        RAISE EXCEPTION 'ABORT_D4_UNDO_REMAINING_FILES: %', v_tep_after;
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_tot, v_qa_act, v_qa_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_lnks FROM public.hoi_dap_nguon;
    IF v_qa_tot <> 150 OR v_qa_act <> 128 OR v_qa_hold <> 22 OR v_lnks <> 175 THEN
        RAISE EXCEPTION 'ABORT_D4_UNDO_QA_DRIFT: tot=%, act=%, hold=%, lnks=%', v_qa_tot, v_qa_act, v_qa_hold, v_lnks;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    )
    VALUES (
        v_target_run_id, v_approval_id, 'UNDO', session_user, 1, 175,
        'PHASE2C_UNDO_1710_PDF: targeted undo removed 1710 tep_tai_lieu record -> tep_tai_lieu=0'
    );
END $$;

COMMIT;
