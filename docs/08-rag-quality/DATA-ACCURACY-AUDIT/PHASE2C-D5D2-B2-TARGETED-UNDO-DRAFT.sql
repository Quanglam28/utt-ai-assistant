-- ============================================================================
-- PHASE2C-D5D2-B2-TARGETED-UNDO-DRAFT.sql (DRAFT FOR ISOLATED 5438 VERIFICATION)
-- Reverts ONLY the exact 3 Group B2 Q&As and 3 original 512 links modified by
-- target_run_id in PHASE2C_D5D2_B2_APPLY (125/25 -> 128/22, 180 -> 183).
-- Preserves exact original ma_lien_ket UUIDs and thoi_gian_cap_nhat timestamps.
-- DEL_LINKS3_SHA256 : ff9c39313d5536e1865efcf6523a52c46d101feffcd136f327756cc5ff244201
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id   UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256 TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_target_run_id UUID;
    v_ins_lk        INT;
    v_upd_qa        INT;
    v_post_act      INT;
    v_post_hold     INT;
    v_post_links    INT;
BEGIN
    IF v_approval_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_D5D2_UNDO_MISSING_BINDING';
    END IF;

    SELECT target_run_id INTO v_target_run_id
      FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF v_target_run_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_D5D2_UNDO_MISSING_TARGET_RUN_ID';
    END IF;

    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256, issued_at_epoch, expires_at_epoch
    )
    SELECT r.approval_id, r.key_id, r.operation_code, r.plan_code, v_target_run_id,
           r.script_version, v_script_sha256, r.manifest_sha256, r.signature_sha256, r.issued_at_epoch, r.expires_at_epoch
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    -- 1. Restore the exact 3 original 512 links with original ma_lien_ket UUIDs
    INSERT INTO public.hoi_dap_nguon (
        ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT b.ma_lien_ket, b.qa_id, b.tai_lieu_id, b.phien_ban_id, b.doan_id, b.so_hieu_van_ban, b.ten_van_ban
      FROM audit_ops.audit_before_image_links b
     WHERE b.run_id = v_target_run_id;
    GET DIAGNOSTICS v_ins_lk = ROW_COUNT;
    IF v_ins_lk <> 3 THEN
        RAISE EXCEPTION 'ABORT_D5D2_UNDO_RESTORE_LINKS: expected 3, got %', v_ins_lk;
    END IF;

    -- 2. Restore exact trang_thai_hieu_luc ('CON_HIEU_LUC') and thoi_gian_cap_nhat
    UPDATE public.kho_hoi_dap q
       SET trang_thai_hieu_luc = b.trang_thai_hieu_luc,
           thoi_gian_cap_nhat = b.thoi_gian_cap_nhat
      FROM audit_ops.audit_before_image_qa_v2 b
     WHERE b.run_id = v_target_run_id
       AND q.ma_qa = b.ma_qa
       AND q.trang_thai_hieu_luc = 'CHO_RA_SOAT';
    GET DIAGNOSTICS v_upd_qa = ROW_COUNT;
    IF v_upd_qa <> 3 THEN
        RAISE EXCEPTION 'ABORT_D5D2_UNDO_RESTORE_QA: expected 3, got %', v_upd_qa;
    END IF;

    SELECT COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_post_act, v_post_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_post_links FROM public.hoi_dap_nguon;

    IF v_post_act <> 128 OR v_post_hold <> 22 OR v_post_links <> 183 THEN
        RAISE EXCEPTION 'ABORT_D5D2_UNDO_POSTCONDITION: act=% hold=% lnks=%', v_post_act, v_post_hold, v_post_links;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    )
    VALUES (
        v_target_run_id, v_approval_id, 'UNDO', session_user, 6, v_post_links,
        'PHASE2C_D5D2_B2_UNDO: restored 3 Group B2 Q&As to CON_HIEU_LUC (125/25 -> 128/22) & 3 exact 512 links (180 -> 183)'
    );
END $$;

COMMIT;
