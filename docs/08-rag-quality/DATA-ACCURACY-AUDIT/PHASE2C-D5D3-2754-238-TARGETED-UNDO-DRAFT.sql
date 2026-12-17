-- ============================================================================
-- PHASE2C-D5D3-2754-238-TARGETED-UNDO-DRAFT.sql (DRAFT FOR ISOLATED 5438)
-- Reverts ONLY the objects created/modified by target_run_id in D5d-3 APPLY:
--   1. Deletes 32 new 2754/238 links (matching audit_created_links).
--   2. Restores 4 exact old 512 links (matching audit_before_image_links).
--   3. Restores 4 Group A Q&A rows (matching audit_before_image_qa_v2).
--   4. Deletes 2 tep_tai_lieu + 46 doc objects (2754 & 238/2025) in FK-safe order.
-- DEL_LINKS32_SHA256 : c0dc8cdb8da71ca04cdfdaa796075ddeb77ef0084eadc0682861bc00899bce6d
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
    v_post_links    INT;
BEGIN
    IF v_approval_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_D5D3_UNDO_MISSING_BINDING';
    END IF;

    SELECT target_run_id INTO v_target_run_id
      FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF v_target_run_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_D5D3_UNDO_MISSING_TARGET_RUN_ID';
    END IF;

    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256, issued_at_epoch, expires_at_epoch
    )
    SELECT r.approval_id, r.key_id, r.operation_code, r.plan_code, v_target_run_id,
           r.script_version, v_script_sha256, r.manifest_sha256, r.signature_sha256, r.issued_at_epoch, r.expires_at_epoch
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    -- 1. Delete 32 created 2754/238 links
    DELETE FROM public.hoi_dap_nguon h
     USING audit_ops.audit_created_links c
     WHERE c.run_id = v_target_run_id
       AND h.ma_lien_ket = c.ma_lien_ket;
    GET DIAGNOSTICS v_del_lk = ROW_COUNT;
    IF v_del_lk <> 32 THEN
        RAISE EXCEPTION 'ABORT_D5D3_UNDO_DEL_LINKS: expected 32, got %', v_del_lk;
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
        RAISE EXCEPTION 'ABORT_D5D3_UNDO_RESTORE_LINKS: expected 4, got %', v_ins_lk;
    END IF;

    -- 3. Restore 4 Group A Q&As from before-image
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
        RAISE EXCEPTION 'ABORT_D5D3_UNDO_RESTORE_QA: expected 4, got %', v_upd_qa;
    END IF;

    -- 4. Delete 2 created PDF files & 46 doc objects in reverse FK order
    DELETE FROM public.tep_tai_lieu t
     USING audit_ops.audit_created_files f
     WHERE f.run_id = v_target_run_id AND t.ma_tep = f.ma_tep;
    GET DIAGNOSTICS v_del_tep = ROW_COUNT;
    IF v_del_tep <> 2 THEN
        RAISE EXCEPTION 'ABORT_D5D3_UNDO_DEL_TEP: expected 2, got %', v_del_tep;
    END IF;

    DELETE FROM public.doan_tai_lieu d
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'doan_tai_lieu' AND d.ma_doan::text = o.object_id;
    GET DIAGNOSTICS v_del_obj = ROW_COUNT;
    IF v_del_obj <> 23 THEN RAISE EXCEPTION 'ABORT_D5D3_UNDO_DEL_DOAN: %', v_del_obj; END IF;

    DELETE FROM public.trang_tai_lieu tr
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'trang_tai_lieu' AND tr.ma_trang::text = o.object_id;
    GET DIAGNOSTICS v_del_obj = ROW_COUNT;
    IF v_del_obj <> 15 THEN RAISE EXCEPTION 'ABORT_D5D3_UNDO_DEL_TRANG: %', v_del_obj; END IF;

    DELETE FROM public.phien_ban_tai_lieu pb
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'phien_ban_tai_lieu' AND pb.ma_phien_ban::text = o.object_id;
    GET DIAGNOSTICS v_del_obj = ROW_COUNT;
    IF v_del_obj <> 2 THEN RAISE EXCEPTION 'ABORT_D5D3_UNDO_DEL_PB: %', v_del_obj; END IF;

    DELETE FROM public.tai_lieu_chu_de cd
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'tai_lieu_chu_de' AND (cd.ma_tai_lieu::text || ':' || cd.ma_chu_de) = o.object_id;
    GET DIAGNOSTICS v_del_obj = ROW_COUNT;
    IF v_del_obj <> 2 THEN RAISE EXCEPTION 'ABORT_D5D3_UNDO_DEL_CD: %', v_del_obj; END IF;

    DELETE FROM public.tai_lieu_doi_tuong dt
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'tai_lieu_doi_tuong' AND (dt.ma_tai_lieu::text || ':' || dt.ma_doi_tuong) = o.object_id;
    GET DIAGNOSTICS v_del_obj = ROW_COUNT;
    IF v_del_obj <> 2 THEN RAISE EXCEPTION 'ABORT_D5D3_UNDO_DEL_DT: %', v_del_obj; END IF;

    DELETE FROM public.tai_lieu tl
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'tai_lieu' AND tl.ma_tai_lieu::text = o.object_id;
    GET DIAGNOSTICS v_del_obj = ROW_COUNT;
    IF v_del_obj <> 2 THEN RAISE EXCEPTION 'ABORT_D5D3_UNDO_DEL_TL: %', v_del_obj; END IF;

    SELECT COUNT(*) INTO v_post_links FROM public.hoi_dap_nguon;
    IF v_post_links <> 180 THEN
        RAISE EXCEPTION 'ABORT_D5D3_UNDO_POST_LINKS: expected 180, got %', v_post_links;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    ) VALUES (
        v_target_run_id, v_approval_id, 'UNDO', session_user, 88, v_post_links,
        'PHASE2C_D5D3_2754_238_UNDO targeted revert of 2754 & 238/2025 + 32 links + 4 Group A Q&As/links restored'
    );
END $$;

COMMIT;
