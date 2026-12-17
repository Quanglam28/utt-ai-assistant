-- ============================================================================
-- PHASE2C_D2_TARGETED_UNDO_DRAFT.sql
-- Targeted Undo by target_run_id for PHASE2C_REVISE_LINK_QA:
--   1. Deletes ONLY the 18 ma_lien_ket rows recorded in audit_ops.audit_created_links for target_run_id.
--   2. Restores cau_tra_loi, dieu_khoan, so_trang, thoi_gian_cap_nhat of the 6 Q&As from audit_before_image_qa_v2.
--   3. Preserves 150 Q&A (123 CON_HIEU_LUC / 27 CHO_RA_SOAT), 157 baseline links, and all chat history.
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id   UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256 TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_target_run_id UUID;
    v_del_cnt       INT;
    v_upd_cnt       INT;
    v_post_links    INT;
BEGIN
    IF v_approval_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_MISSING_RUNNER_SESSION_BINDING';
    END IF;

    SELECT target_run_id INTO v_target_run_id
      FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF v_target_run_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_UNDO_MISSING_TARGET_RUN_ID';
    END IF;

    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256, issued_at_epoch, expires_at_epoch
    )
    SELECT r.approval_id, r.key_id, r.operation_code, r.plan_code, v_target_run_id,
           r.script_version, v_script_sha256, r.manifest_sha256, r.signature_sha256, r.issued_at_epoch, r.expires_at_epoch
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    DELETE FROM public.hoi_dap_nguon h
     USING audit_ops.audit_created_links c
     WHERE c.run_id = v_target_run_id
       AND h.ma_lien_ket = c.ma_lien_ket;
    GET DIAGNOSTICS v_del_cnt = ROW_COUNT;
    IF v_del_cnt <> 18 THEN
        RAISE EXCEPTION 'ABORT_UNDO_DELETE_ROWCOUNT: expected 18, got %', v_del_cnt;
    END IF;

    UPDATE public.kho_hoi_dap q
       SET cau_tra_loi = b.cau_tra_loi,
           dieu_khoan = b.dieu_khoan,
           so_trang = b.so_trang,
           thoi_gian_cap_nhat = b.thoi_gian_cap_nhat
      FROM audit_ops.audit_before_image_qa_v2 b
     WHERE b.run_id = v_target_run_id
       AND q.ma_qa = b.ma_qa;
    GET DIAGNOSTICS v_upd_cnt = ROW_COUNT;
    IF v_upd_cnt <> 6 THEN
        RAISE EXCEPTION 'ABORT_UNDO_RESTORE_ROWCOUNT: expected 6, got %', v_upd_cnt;
    END IF;

    SELECT COUNT(*) INTO v_post_links FROM public.hoi_dap_nguon;
    IF v_post_links <> 157 THEN
        RAISE EXCEPTION 'ABORT_UNDO_POST_LINKS: expected 157, got %', v_post_links;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    )
    VALUES (
        v_target_run_id, v_approval_id, 'UNDO', session_user, 24, v_post_links,
        'PHASE2C_UNDO_REVISE_QA targeted revert of 6 Q&As + 18 links'
    );
END $$;

COMMIT;
