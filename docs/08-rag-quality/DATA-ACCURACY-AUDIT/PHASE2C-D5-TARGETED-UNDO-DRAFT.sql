-- ============================================================================
-- PHASE2C-D5-TARGETED-UNDO-DRAFT.sql (DRAFT FOR ISOLATED 5438 VERIFICATION)
-- Reverts ONLY the objects created/modified by target_run_id in D5 4030 APPLY:
--   1. Deletes 12 new 4030 links (matching audit_created_links).
--   2. Restores 4 exact old 512 links (matching audit_before_image_links).
--   3. Restores 4 Q&A rows (matching audit_before_image_qa_v2).
--   4. Deletes ONLY 1 tep_tai_lieu (audit_created_files) + 16 4030 doc objects
--      (audit_d5_created_doc_objects) in FK-safe reverse order.
-- Preserves 1710 PDF/chunks, 7 other 512 links, STT 52/91, and chat history.
-- DEL_LINKS12_SHA256 : 5e0de9425bb4f5e8c7da59d6949b7e136726f4467c6652dbc70d4561e7021d6c
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id   UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256 TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_target_run_id UUID;
    v_del_lk        INT;
    v_ins_lk        INT;
    v_upd_qa        INT;
    v_del_tep       INT;
    v_del_obj       INT;
    v_del_tot       INT := 0;
    v_post_links    INT;
BEGIN
    IF v_approval_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_D5_UNDO_MISSING_BINDING';
    END IF;

    SELECT target_run_id INTO v_target_run_id
      FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF v_target_run_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_D5_UNDO_MISSING_TARGET_RUN_ID';
    END IF;

    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256, issued_at_epoch, expires_at_epoch
    )
    SELECT r.approval_id, r.key_id, r.operation_code, r.plan_code, v_target_run_id,
           r.script_version, v_script_sha256, r.manifest_sha256, r.signature_sha256, r.issued_at_epoch, r.expires_at_epoch
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    -- 1. Delete 12 created 4030 links
    DELETE FROM public.hoi_dap_nguon h
     USING audit_ops.audit_created_links c
     WHERE c.run_id = v_target_run_id
       AND h.ma_lien_ket = c.ma_lien_ket;
    GET DIAGNOSTICS v_del_lk = ROW_COUNT;
    IF v_del_lk <> 12 THEN
        RAISE EXCEPTION 'ABORT_D5_UNDO_DEL_LINKS: expected 12, got %', v_del_lk;
    END IF;

    -- 2. Restore 4 original 512 links with exact NULLs
    INSERT INTO public.hoi_dap_nguon (
        ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT b.ma_lien_ket, b.qa_id, b.tai_lieu_id, b.phien_ban_id, b.doan_id, b.so_hieu_van_ban, b.ten_van_ban
      FROM audit_ops.audit_before_image_links b
     WHERE b.run_id = v_target_run_id;
    GET DIAGNOSTICS v_ins_lk = ROW_COUNT;
    IF v_ins_lk <> 4 THEN
        RAISE EXCEPTION 'ABORT_D5_UNDO_RESTORE_LINKS: expected 4, got %', v_ins_lk;
    END IF;

    -- 3. Restore 4 Q&As from before-image
    UPDATE public.kho_hoi_dap q
       SET cau_tra_loi = b.cau_tra_loi,
           dieu_khoan = b.dieu_khoan,
           so_trang = b.so_trang,
           thoi_gian_cap_nhat = b.thoi_gian_cap_nhat
      FROM audit_ops.audit_before_image_qa_v2 b
     WHERE b.run_id = v_target_run_id
       AND q.ma_qa = b.ma_qa;
    GET DIAGNOSTICS v_upd_qa = ROW_COUNT;
    IF v_upd_qa <> 4 THEN
        RAISE EXCEPTION 'ABORT_D5_UNDO_RESTORE_QA: expected 4, got %', v_upd_qa;
    END IF;

    -- 4. Delete created 4030 file & 16 doc objects in reverse FK order
    DELETE FROM public.tep_tai_lieu t
     USING audit_ops.audit_created_files f
     WHERE f.run_id = v_target_run_id AND t.ma_tep = f.ma_tep;
    GET DIAGNOSTICS v_del_tep = ROW_COUNT;
    IF v_del_tep <> 1 THEN
        RAISE EXCEPTION 'ABORT_D5_UNDO_DEL_TEP: expected 1, got %', v_del_tep;
    END IF;

    DELETE FROM public.doan_tai_lieu d
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'doan_tai_lieu' AND d.ma_doan::text = o.object_id;
    GET DIAGNOSTICS v_del_obj = ROW_COUNT;
    IF v_del_obj <> 6 THEN RAISE EXCEPTION 'ABORT_D5_UNDO_DEL_DOAN: %', v_del_obj; END IF;
    v_del_tot := v_del_tot + v_del_obj;

    DELETE FROM public.trang_tai_lieu tr
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'trang_tai_lieu' AND tr.ma_trang::text = o.object_id;
    GET DIAGNOSTICS v_del_obj = ROW_COUNT;
    IF v_del_obj <> 6 THEN RAISE EXCEPTION 'ABORT_D5_UNDO_DEL_TRANG: %', v_del_obj; END IF;
    v_del_tot := v_del_tot + v_del_obj;

    DELETE FROM public.phien_ban_tai_lieu pb
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'phien_ban_tai_lieu' AND pb.ma_phien_ban::text = o.object_id;
    GET DIAGNOSTICS v_del_obj = ROW_COUNT;
    IF v_del_obj <> 1 THEN RAISE EXCEPTION 'ABORT_D5_UNDO_DEL_PB: %', v_del_obj; END IF;
    v_del_tot := v_del_tot + v_del_obj;

    DELETE FROM public.tai_lieu_chu_de cd
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'tai_lieu_chu_de' AND (cd.ma_tai_lieu::text || ':' || cd.ma_chu_de) = o.object_id;
    GET DIAGNOSTICS v_del_obj = ROW_COUNT;
    IF v_del_obj <> 1 THEN RAISE EXCEPTION 'ABORT_D5_UNDO_DEL_CD: %', v_del_obj; END IF;
    v_del_tot := v_del_tot + v_del_obj;

    DELETE FROM public.tai_lieu_doi_tuong dt
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'tai_lieu_doi_tuong' AND (dt.ma_tai_lieu::text || ':' || dt.ma_doi_tuong) = o.object_id;
    GET DIAGNOSTICS v_del_obj = ROW_COUNT;
    IF v_del_obj <> 1 THEN RAISE EXCEPTION 'ABORT_D5_UNDO_DEL_DT: %', v_del_obj; END IF;
    v_del_tot := v_del_tot + v_del_obj;

    DELETE FROM public.tai_lieu tl
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'tai_lieu' AND tl.ma_tai_lieu::text = o.object_id;
    GET DIAGNOSTICS v_del_obj = ROW_COUNT;
    IF v_del_obj <> 1 THEN RAISE EXCEPTION 'ABORT_D5_UNDO_DEL_TL: %', v_del_obj; END IF;
    v_del_tot := v_del_tot + v_del_obj;

    SELECT COUNT(*) INTO v_post_links FROM public.hoi_dap_nguon;
    IF v_post_links <> 175 THEN
        RAISE EXCEPTION 'ABORT_D5_UNDO_POST_LINKS: expected 175, got %', v_post_links;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    ) VALUES (
        v_target_run_id, v_approval_id, 'UNDO', session_user, 37, v_post_links,
        'PHASE2C_D5_4030_UNDO targeted revert of 4030 doc/chunks/pdf + 12 links + 4 Q&As/links restored'
    );
END $$;

COMMIT;
