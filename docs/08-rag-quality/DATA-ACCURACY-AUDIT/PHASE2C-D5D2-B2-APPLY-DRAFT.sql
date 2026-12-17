-- ============================================================================
-- PHASE2C-D5D2-B2-APPLY-DRAFT.sql (DRAFT FOR ISOLATED 5438 VERIFICATION)
-- Scope: Moves ONLY 3 ungrounded Group B2 512 Q&As (6e15d902, 7c2ae4cc,
-- a4b694c8) from CON_HIEU_LUC -> CHO_RA_SOAT and deletes their 3 ungrounded
-- 512 links (02834934, 7dd3c2cc, c0f535b2; hoi_dap_nguon 183 -> 180).
-- Preserves 4 Group A 512 Q&As, 4 4030 Q&As (12 links), STT 52/91, & chat.
-- QA3_SCOPE_SHA256  : 2b50242245fbf370de3bbf4379a421e61363fa82fa398f4d2472dc26ef337944
-- DEL_LINKS3_SHA256 : ff9c39313d5536e1865efcf6523a52c46d101feffcd136f327756cc5ff244201
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id       UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256     TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_run_id            UUID := gen_random_uuid();
    v_old_512_tl        CONSTANT UUID := 'f4346f0f-fa42-4e6b-bdfd-f65ba0ab36fe';
    v_target_3qa        CONSTANT UUID[] := ARRAY[
        '6e15d902-a949-4541-bfd8-6ed22c1e522d'::uuid,
        '7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0'::uuid,
        'a4b694c8-56a9-40b8-a026-7187eaa4d08f'::uuid
    ];
    v_target_3links     CONSTANT UUID[] := ARRAY[
        '02834934-d0ca-4599-8c9a-73c48ec6df7a'::uuid,
        '7dd3c2cc-166e-44c9-89ad-960ab020db59'::uuid,
        'c0f535b2-7df7-4ad6-8699-715d5884be98'::uuid
    ];
    v_qa_tot            INT;
    v_qa_act            INT;
    v_qa_hold           INT;
    v_pre_links         INT;
    v_pre_tep           INT;
    v_pre_tl            INT;
    v_del_lk_cnt        INT;
    v_upd_qa_cnt        INT;
    v_post_act          INT;
    v_post_hold         INT;
    v_post_links        INT;
BEGIN
    IF v_approval_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_D5D2_MISSING_RUNNER_BINDING';
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_tot, v_qa_act, v_qa_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_pre_links FROM public.hoi_dap_nguon;
    SELECT COUNT(*) INTO v_pre_tep FROM public.tep_tai_lieu;
    SELECT COUNT(*) INTO v_pre_tl FROM public.tai_lieu;

    IF v_qa_tot <> 150 OR v_qa_act <> 128 OR v_qa_hold <> 22 OR v_pre_links <> 183 OR v_pre_tep <> 2 OR v_pre_tl <> 30 THEN
        RAISE EXCEPTION 'ABORT_D5D2_PRECONDITION_BASELINE: tot=% act=% hold=% lnks=% tep=% tl=%',
            v_qa_tot, v_qa_act, v_qa_hold, v_pre_links, v_pre_tep, v_pre_tl;
    END IF;

    -- Consume approval & create run header
    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256, issued_at_epoch, expires_at_epoch
    )
    SELECT r.approval_id, r.key_id, r.operation_code, r.plan_code, v_run_id,
           r.script_version, v_script_sha256, r.manifest_sha256, r.signature_sha256, r.issued_at_epoch, r.expires_at_epoch
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    INSERT INTO audit_ops.audit_runs (
        run_id, plan_code, execution_mode, target_database, system_identifier, server_port,
        approval_id, approver_key_id, manifest_sha256, signature_sha256,
        pre_total_links, pre_target_qa_links, inserted_count, post_total_links
    )
    SELECT v_run_id, r.plan_code, r.operation_code, r.target_database, r.system_identifier, r.server_port,
           r.approval_id, r.key_id, r.manifest_sha256, r.signature_sha256,
           v_pre_links, 3, 0, v_pre_links - 3
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    -- Snapshot exact before-images (3 Q&As + 3 ungrounded 512 links)
    INSERT INTO audit_ops.audit_before_image_qa_v2 (
        run_id, ma_qa, cau_hoi, cau_tra_loi, dieu_khoan, so_trang,
        trang_thai_xac_minh, trang_thai_hieu_luc, pham_vi_truy_cap, la_thu_nghiem, thoi_gian_cap_nhat
    )
    SELECT v_run_id, q.ma_qa, q.cau_hoi, q.cau_tra_loi, q.dieu_khoan, q.so_trang,
           q.trang_thai_xac_minh, q.trang_thai_hieu_luc, q.pham_vi_truy_cap, q.la_thu_nghiem, q.thoi_gian_cap_nhat
      FROM public.kho_hoi_dap q
     WHERE q.ma_qa = ANY(v_target_3qa);

    INSERT INTO audit_ops.audit_before_image_links (
        run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT v_run_id, h.ma_lien_ket, h.qa_id, h.tai_lieu_id, h.phien_ban_id, h.doan_id, h.so_hieu_van_ban, h.ten_van_ban
      FROM public.hoi_dap_nguon h
     WHERE h.ma_lien_ket = ANY(v_target_3links)
       AND h.qa_id = ANY(v_target_3qa)
       AND h.tai_lieu_id = v_old_512_tl;

    -- 1. Remove the 3 ungrounded 512 links
    DELETE FROM public.hoi_dap_nguon
     WHERE ma_lien_ket = ANY(v_target_3links)
       AND qa_id = ANY(v_target_3qa)
       AND tai_lieu_id = v_old_512_tl;
    GET DIAGNOSTICS v_del_lk_cnt = ROW_COUNT;
    IF v_del_lk_cnt <> 3 THEN
        RAISE EXCEPTION 'ABORT_D5D2_DEL_LINKS_COUNT: expected 3, got %', v_del_lk_cnt;
    END IF;

    -- 2. Move the 3 Group B2 Q&As from CON_HIEU_LUC -> CHO_RA_SOAT (content unchanged)
    UPDATE public.kho_hoi_dap
       SET trang_thai_hieu_luc = 'CHO_RA_SOAT',
           thoi_gian_cap_nhat = clock_timestamp()
     WHERE ma_qa = ANY(v_target_3qa)
       AND trang_thai_hieu_luc = 'CON_HIEU_LUC';
    GET DIAGNOSTICS v_upd_qa_cnt = ROW_COUNT;
    IF v_upd_qa_cnt <> 3 THEN
        RAISE EXCEPTION 'ABORT_D5D2_UPD_QA_COUNT: expected 3, got %', v_upd_qa_cnt;
    END IF;

    SELECT COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_post_act, v_post_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_post_links FROM public.hoi_dap_nguon;

    IF v_post_act <> 125 OR v_post_hold <> 25 OR v_post_links <> 180 THEN
        RAISE EXCEPTION 'ABORT_D5D2_POSTCONDITION: act=% hold=% lnks=%', v_post_act, v_post_hold, v_post_links;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    )
    VALUES (
        v_run_id, v_approval_id, 'APPLY', session_user, 6, v_post_links,
        'PHASE2C_D5D2_B2_APPLY: moved 3 ungrounded Group B2 Q&As to CHO_RA_SOAT (128/22 -> 125/25) & removed 3 ungrounded 512 links (183 -> 180)'
    );
END $$;

COMMIT;
