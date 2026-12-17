-- ============================================================================
-- PHASE2C-D3-TARGETED-UNDO.sql
-- Targeted Undo by target_run_id for PHASE2C_ACTIVATE_5QA:
--   Restores exact trang_thai_hieu_luc ('CHO_RA_SOAT') & thoi_gian_cap_nhat
--   for the 5 Q&As recorded in audit_ops.audit_before_image_qa_v2.
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id   UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256 TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_target_run_id UUID;
    v_upd_cnt       INT;
    v_post_active   INT;
    v_post_hold     INT;
    v_post_links    INT;
BEGIN
    IF v_approval_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_D3_UNDO_MISSING_RUNNER_BINDING';
    END IF;

    SELECT target_run_id INTO v_target_run_id
      FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF v_target_run_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_D3_UNDO_MISSING_TARGET_RUN_ID';
    END IF;

    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256, issued_at_epoch, expires_at_epoch
    )
    SELECT r.approval_id, r.key_id, r.operation_code, r.plan_code, v_target_run_id,
           r.script_version, v_script_sha256, r.manifest_sha256, r.signature_sha256, r.issued_at_epoch, r.expires_at_epoch
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    UPDATE public.kho_hoi_dap q
       SET trang_thai_hieu_luc = b.trang_thai_hieu_luc,
           thoi_gian_cap_nhat = b.thoi_gian_cap_nhat
      FROM audit_ops.audit_before_image_qa_v2 b
     WHERE b.run_id = v_target_run_id
       AND q.ma_qa = b.ma_qa
       AND q.trang_thai_hieu_luc = 'CON_HIEU_LUC';
    GET DIAGNOSTICS v_upd_cnt = ROW_COUNT;
    IF v_upd_cnt <> 5 THEN
        RAISE EXCEPTION 'ABORT_D3_UNDO_ROWCOUNT: expected 5, got %', v_upd_cnt;
    END IF;

    SELECT COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_post_active, v_post_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_post_links FROM public.hoi_dap_nguon;

    IF v_post_active <> 123 OR v_post_hold <> 27 OR v_post_links <> 175 THEN
        RAISE EXCEPTION 'ABORT_D3_UNDO_POSTCONDITION: act=123?(%) hold=27?(%) links=175?(%)',
            v_post_active, v_post_hold, v_post_links;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    )
    VALUES (
        v_target_run_id, v_approval_id, 'UNDO', session_user, 5, v_post_links,
        'PHASE2C_UNDO_ACTIVATE_5QA: reverted 5 Q&As back to CHO_RA_SOAT (128/22 -> 123/27)'
    );
END $$;

COMMIT;
