-- ============================================================================
-- PHASE2C-D3-ACTIVATE-5QA.sql
-- Transaction-gated activation of 5 verified Q&As (STT 71, 73, 74, 109, 138)
-- Transitions ONLY trang_thai_hieu_luc: CHO_RA_SOAT -> CON_HIEU_LUC (+thoi_gian_cap_nhat)
-- Leaves STT 52 & STT 91 CHO_RA_SOAT. Leaves all 175 hoi_dap_nguon unchanged.
-- Pinned QA5_UUID_SHA256    : 0231ef7cdb27bad598a148eb503112b8e3c65ab50a9eea444b090b52e15eb3c3
-- Pinned QA5_CONTENT_SHA256 : 5f78b7cc1ee1eaf5d3218b5414d2670409d75cba892d520e6155d0e16e4b959e
-- Pinned LINKS16_SHA256     : 708ff4564ec59c0241a809388795f6a9e40a7a8e2a40db6a02fa939eaea0aa86
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id       UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256     TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_run_id            UUID := gen_random_uuid();
    v_blocked_stt52     CONSTANT UUID := 'e26da540-1606-4030-bde2-1269a3b7f8dc';
    v_blocked_stt91     CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';
    v_target_5          CONSTANT UUID[] := ARRAY[
        'da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid,
        '4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid,
        'df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid,
        '56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid,
        'cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid
    ];
    v_pre_total         INT;
    v_pre_active        INT;
    v_pre_hold          INT;
    v_pre_links         INT;
    v_ready_cnt         INT;
    v_links_cnt         INT;
    v_links_sha         TEXT;
    v_upd_cnt           INT;
    v_post_total        INT;
    v_post_active       INT;
    v_post_hold         INT;
    v_post_links        INT;
BEGIN
    IF v_approval_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_D3_MISSING_RUNNER_BINDING';
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_pre_total, v_pre_active, v_pre_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_pre_links FROM public.hoi_dap_nguon;

    IF v_pre_total <> 150 OR v_pre_active <> 123 OR v_pre_hold <> 27 OR v_pre_links <> 175 THEN
        RAISE EXCEPTION 'ABORT_D3_PRECONDITION_COUNTS: qa=150?(%) act=123?(%) hold=27?(%) links=175?(%)',
            v_pre_total, v_pre_active, v_pre_hold, v_pre_links;
    END IF;

    IF (SELECT trang_thai_hieu_luc FROM public.kho_hoi_dap WHERE ma_qa = v_blocked_stt52) IS DISTINCT FROM 'CHO_RA_SOAT'
       OR (SELECT COUNT(*) FROM public.hoi_dap_nguon WHERE qa_id = v_blocked_stt52) <> 2 THEN
        RAISE EXCEPTION 'ABORT_D3_PRECONDITION_STT52';
    END IF;

    IF (SELECT trang_thai_hieu_luc FROM public.kho_hoi_dap WHERE ma_qa = v_blocked_stt91) IS DISTINCT FROM 'CHO_RA_SOAT'
       OR (SELECT COUNT(*) FROM public.hoi_dap_nguon WHERE qa_id = v_blocked_stt91) <> 0 THEN
        RAISE EXCEPTION 'ABORT_D3_PRECONDITION_STT91';
    END IF;

    SELECT COUNT(*) INTO v_ready_cnt
      FROM public.kho_hoi_dap
     WHERE ma_qa = ANY(v_target_5)
       AND trang_thai_hieu_luc = 'CHO_RA_SOAT'
       AND trang_thai_xac_minh = 'DA_XAC_MINH'
       AND pham_vi_truy_cap = 'CONG_KHAI'
       AND la_thu_nghiem = FALSE;
    IF v_ready_cnt <> 5 THEN
        RAISE EXCEPTION 'ABORT_D3_TARGET5_NOT_READY: matched=%/5', v_ready_cnt;
    END IF;

    SELECT COUNT(*),
           coalesce(encode(sha256(convert_to(string_agg(
               lower(qa_id::text) || ':' || lower(tai_lieu_id::text) || ':' || lower(phien_ban_id::text) || ':' || lower(doan_id::text) || ':' || so_hieu_van_ban,
               ',' ORDER BY lower(qa_id::text) || ':' || lower(tai_lieu_id::text) || ':' || lower(phien_ban_id::text) || ':' || lower(doan_id::text) || ':' || so_hieu_van_ban
           ), 'UTF8')), 'hex'), '')
      INTO v_links_cnt, v_links_sha
      FROM public.hoi_dap_nguon
     WHERE qa_id = ANY(v_target_5);
    IF v_links_cnt <> 16 OR v_links_sha IS DISTINCT FROM '708ff4564ec59c0241a809388795f6a9e40a7a8e2a40db6a02fa939eaea0aa86' THEN
        RAISE EXCEPTION 'ABORT_D3_LINKS16_MISMATCH: cnt=%, sha=%', v_links_cnt, v_links_sha;
    END IF;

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
           v_pre_links, 16, 0, v_pre_links
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    INSERT INTO audit_ops.audit_before_image_qa_v2 (
        run_id, ma_qa, cau_hoi, cau_tra_loi, dieu_khoan, so_trang,
        trang_thai_xac_minh, trang_thai_hieu_luc, pham_vi_truy_cap, la_thu_nghiem, thoi_gian_cap_nhat
    )
    SELECT v_run_id, q.ma_qa, q.cau_hoi, q.cau_tra_loi, q.dieu_khoan, q.so_trang,
           q.trang_thai_xac_minh, q.trang_thai_hieu_luc, q.pham_vi_truy_cap, q.la_thu_nghiem, q.thoi_gian_cap_nhat
      FROM public.kho_hoi_dap q
     WHERE q.ma_qa = ANY(v_target_5);

    UPDATE public.kho_hoi_dap
       SET trang_thai_hieu_luc = 'CON_HIEU_LUC',
           thoi_gian_cap_nhat = clock_timestamp()
     WHERE ma_qa = ANY(v_target_5)
       AND trang_thai_hieu_luc = 'CHO_RA_SOAT';
    GET DIAGNOSTICS v_upd_cnt = ROW_COUNT;
    IF v_upd_cnt <> 5 THEN
        RAISE EXCEPTION 'ABORT_D3_UPDATE_ROWCOUNT: expected 5, got %', v_upd_cnt;
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_post_total, v_post_active, v_post_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_post_links FROM public.hoi_dap_nguon;

    IF v_post_total <> 150 OR v_post_active <> 128 OR v_post_hold <> 22 OR v_post_links <> 175 THEN
        RAISE EXCEPTION 'ABORT_D3_POSTCONDITION_COUNTS: qa=150?(%) act=128?(%) hold=22?(%) links=175?(%)',
            v_post_total, v_post_active, v_post_hold, v_post_links;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    )
    VALUES (
        v_run_id, v_approval_id, 'APPLY', session_user, 5, v_post_links,
        'PHASE2C_ACTIVATE_5QA: activate STT 71, 73, 74, 109, 138 (123/27 -> 128/22); STT 52 & 91 stay CHO_RA_SOAT'
    );
END $$;

COMMIT;
