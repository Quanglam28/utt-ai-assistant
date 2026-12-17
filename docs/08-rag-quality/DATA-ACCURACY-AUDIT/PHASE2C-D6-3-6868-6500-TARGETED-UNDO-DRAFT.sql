-- ============================================================================
-- PHASE2C-D6-3-6868-6500-TARGETED-UNDO-DRAFT.sql
-- Exact targeted rollback by target_run_id for PHA 2C-D6-3.
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id   UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256 TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_undo_run_id   UUID := gen_random_uuid();
    v_target_run_id UUID;
    v_pre_links     INT;
    v_cnt           INT;
BEGIN
    IF v_approval_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_D6_3_UNDO_MISSING_RUNNER_BINDING';
    END IF;

    SELECT target_run_id INTO v_target_run_id
      FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    SELECT COUNT(*) INTO v_pre_links FROM public.hoi_dap_nguon;

    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256, issued_at_epoch, expires_at_epoch
    )
    SELECT r.approval_id, r.key_id, r.operation_code, r.plan_code, r.target_run_id,
           r.script_version, v_script_sha256, r.manifest_sha256, r.signature_sha256, r.issued_at_epoch, r.expires_at_epoch
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    INSERT INTO audit_ops.audit_runs (
        run_id, plan_code, execution_mode, target_database, system_identifier, server_port,
        approval_id, approver_key_id, manifest_sha256, signature_sha256,
        pre_total_links, pre_target_qa_links, inserted_count, post_total_links
    )
    SELECT v_undo_run_id, r.plan_code, r.operation_code, r.target_database, r.system_identifier, r.server_port,
           r.approval_id, r.key_id, r.manifest_sha256, r.signature_sha256,
           v_pre_links, 8, 3, v_pre_links - 8 + 3
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    -- 1. Delete 8 created links
    DELETE FROM public.hoi_dap_nguon h
     USING audit_ops.audit_created_links c
     WHERE c.run_id = v_target_run_id AND h.ma_lien_ket = c.ma_lien_ket;
    GET DIAGNOSTICS v_cnt = ROW_COUNT;
    IF v_cnt <> 8 THEN RAISE EXCEPTION 'ABORT_D6_3_UNDO_DEL_LINKS: %', v_cnt; END IF;

    -- 2. Restore 3 Q&As from before-image
    UPDATE public.kho_hoi_dap q
       SET cau_tra_loi = b.cau_tra_loi,
           dieu_khoan = b.dieu_khoan,
           so_trang = b.so_trang,
           trang_thai_hieu_luc = b.trang_thai_hieu_luc,
           thoi_gian_cap_nhat = b.thoi_gian_cap_nhat
      FROM audit_ops.audit_before_image_qa_v2 b
     WHERE b.run_id = v_target_run_id AND q.ma_qa = b.ma_qa;

    -- 3. Restore 3 old 1892 links
    INSERT INTO public.hoi_dap_nguon (
        ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT b.ma_lien_ket, b.qa_id, b.tai_lieu_id, b.phien_ban_id, b.doan_id, b.so_hieu_van_ban, b.ten_van_ban
      FROM audit_ops.audit_before_image_links b
     WHERE b.run_id = v_target_run_id;

    -- 4. Delete created tep_tai_lieu & doc objects in reverse FK order
    DELETE FROM public.tep_tai_lieu t
     USING audit_ops.audit_created_files f
     WHERE f.run_id = v_target_run_id AND t.ma_tep = f.ma_tep;

    DELETE FROM public.tai_lieu_chu_de x
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'tai_lieu_chu_de'
       AND x.ma_tai_lieu::text || ':' || x.ma_chu_de::text = o.object_id;

    DELETE FROM public.tai_lieu_doi_tuong x
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'tai_lieu_doi_tuong'
       AND x.ma_tai_lieu::text || ':' || x.ma_doi_tuong::text = o.object_id;

    DELETE FROM public.doan_tai_lieu x
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'doan_tai_lieu'
       AND x.ma_doan::text = o.object_id;

    DELETE FROM public.trang_tai_lieu x
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'trang_tai_lieu'
       AND x.ma_trang::text = o.object_id;

    DELETE FROM public.phien_ban_tai_lieu x
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'phien_ban_tai_lieu'
       AND x.ma_phien_ban::text = o.object_id;

    DELETE FROM public.tai_lieu x
     USING audit_ops.audit_d5_created_doc_objects o
     WHERE o.run_id = v_target_run_id AND o.object_table = 'tai_lieu'
       AND x.ma_tai_lieu::text = o.object_id;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    ) VALUES
        (v_target_run_id, v_approval_id, 'UNDO', current_user, 45, v_pre_links - 8 + 3, 'PHA2C_D6_3_6868_6500_UNDO completed.');
END $$;

COMMIT;
