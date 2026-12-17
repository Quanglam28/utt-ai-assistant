-- ============================================================================
-- UTT AI ASSISTANT - PHASE 2B-P2: KÍCH HOẠT 8 Q&A LOẠI A (CHO_RA_SOAT -> CON_HIEU_LUC)
-- Thực thi: CHỈ qua chay_artifact_sql_p2.py dưới vai trò utt_migrator sau phê duyệt.
-- Phạm vi: ĐÚNG 8 UUID (STT 13, 70, 83, 85, 96, 140, 141, 145). ZERO sửa nội dung/nguồn.
-- ============================================================================

\set ON_ERROR_STOP on

DO $$
DECLARE
    v_exec_target  TEXT := trim(coalesce(current_setting('utt.execution_target', true), ''));
    v_approval_txt TEXT := trim(coalesce(current_setting('utt.approval_id', true), ''));
    v_run_txt      TEXT := trim(coalesce(current_setting('utt.run_id', true), ''));
    v_script_sha   TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_sys_id       BIGINT;
BEGIN
    IF session_user IS DISTINCT FROM 'utt_migrator' THEN
        RAISE EXCEPTION 'ABORT_P2_ROLE: Requires utt_migrator, got %!', session_user;
    END IF;
    SELECT system_identifier INTO v_sys_id FROM pg_control_system();
    IF v_exec_target IS DISTINCT FROM 'STAGING_5435_APPROVED'
       OR current_database() IS DISTINCT FROM 'utt_ai_assistant_staging'
       OR inet_server_port() IS DISTINCT FROM 5435
       OR v_sys_id IS DISTINCT FROM 7714358299993459420 THEN
        RAISE EXCEPTION 'ABORT_P2_TARGET: target=%, db=%, port=%, sysid=%!',
            v_exec_target, current_database(), inet_server_port(), v_sys_id;
    END IF;
    IF v_approval_txt = '' OR v_run_txt = '' OR v_script_sha !~ '^[0-9a-f]{64}$' THEN
        RAISE EXCEPTION 'ABORT_P2_MISSING_GUC: Missing approval_id, run_id, or verified script SHA-256!';
    END IF;
END $$;

BEGIN;

DO $$
DECLARE
    c_target_uuids CONSTANT UUID[] := ARRAY[
        'dea7c68a-59cc-402c-b180-36f26edb0257'::uuid, -- STT 13
        '3ad10334-d677-4a95-a584-c47db43eaf95'::uuid, -- STT 70
        'a8684a92-f6a6-4738-84dd-a1f173023e1b'::uuid, -- STT 83
        '1bb98959-1553-49a2-a0fb-ce4c36a4d4fe'::uuid, -- STT 85
        'ead23672-c7e4-4078-9924-6c39a6cf382a'::uuid, -- STT 96
        '5db03556-61e1-4eeb-b17d-a4ba2b620733'::uuid, -- STT 140
        '4c2cf9a4-e070-44ad-b7f7-4109df926c25'::uuid, -- STT 141
        '199c133b-47c5-4396-b45b-5909fe80a916'::uuid  -- STT 145
    ];
    c_blocked_stt91 CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355'::uuid;
    c_expected_qa8_content_sha CONSTANT TEXT := '3d9b31a2ab40cc4b246d33d80b54c2d5523b70e8d15c82b746c7dd574c5413e1';

    v_approval_id  UUID := trim(current_setting('utt.approval_id', true))::uuid;
    v_run_id       UUID := trim(current_setting('utt.run_id', true))::uuid;
    v_script_sha   TEXT := lower(trim(current_setting('utt.runner_verified_script_sha256', true)));
    v_rel          audit_ops.approved_releases%ROWTYPE;

    v_total_qa     INT;
    v_active_qa    INT;
    v_hold_qa      INT;
    v_links_pre    INT;
    v_target_cnt   INT;
    v_ready_cnt    INT;
    v_qa8_content  TEXT;
    v_links_8_cnt  INT;
    v_updated_cnt  INT;
    v_active_post  INT;
    v_hold_post    INT;
    v_links_post   INT;
    v_content_post TEXT;
BEGIN
    SELECT * INTO v_rel FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF v_rel.approval_id IS NULL OR v_rel.operation_code IS DISTINCT FROM 'PHASE2_ACTIVATE_QA' THEN
        RAISE EXCEPTION 'ABORT_P2_UNREGISTERED_RELEASE: approval_id=%!', v_approval_id;
    END IF;

    -- 1. Tiền kiểm baseline & before-image 8 Q&A
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_total_qa, v_active_qa, v_hold_qa
      FROM public.kho_hoi_dap;

    IF v_total_qa <> 150 OR v_active_qa <> 115 OR v_hold_qa <> 35 THEN
        RAISE EXCEPTION 'ABORT_P2_PRE_BASELINE: Expected 150 (115/35), got % (% / %)!',
            v_total_qa, v_active_qa, v_hold_qa;
    END IF;

    SELECT COUNT(*) INTO v_links_pre FROM public.hoi_dap_nguon;
    IF v_links_pre <> 157 THEN
        RAISE EXCEPTION 'ABORT_P2_PRE_LINKS: Expected 157 links, got %!', v_links_pre;
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM public.kho_hoi_dap q
         WHERE q.ma_qa = c_blocked_stt91
           AND q.trang_thai_hieu_luc = 'CHO_RA_SOAT'
           AND NOT EXISTS (SELECT 1 FROM public.hoi_dap_nguon h WHERE h.qa_id = q.ma_qa)
    ) THEN
        RAISE EXCEPTION 'ABORT_P2_STT91_INVARIANT!';
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (
               WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT'
                 AND trang_thai_xac_minh = 'DA_XAC_MINH'
                 AND pham_vi_truy_cap = 'CONG_KHAI'
                 AND la_thu_nghiem IS FALSE
           ),
           encode(sha256(convert_to(
               string_agg(lower(ma_qa::text) || ':' || encode(sha256(convert_to(cau_hoi || E'\n' || cau_tra_loi, 'UTF8')), 'hex'), '|' ORDER BY lower(ma_qa::text)),
               'UTF8'
           )), 'hex')
      INTO v_target_cnt, v_ready_cnt, v_qa8_content
      FROM public.kho_hoi_dap
     WHERE ma_qa = ANY(c_target_uuids);

    IF v_target_cnt <> 8 OR v_ready_cnt <> 8 OR v_qa8_content IS DISTINCT FROM c_expected_qa8_content_sha THEN
        RAISE EXCEPTION 'ABORT_P2_TARGET8_PREIMAGE_MISMATCH: cnt=%, ready=%, sha=%!',
            v_target_cnt, v_ready_cnt, v_qa8_content;
    END IF;

    SELECT COUNT(*) INTO v_links_8_cnt
      FROM public.hoi_dap_nguon
     WHERE qa_id = ANY(c_target_uuids) AND doan_id IS NOT NULL;
    IF v_links_8_cnt <> 21 THEN
        RAISE EXCEPTION 'ABORT_P2_TARGET8_LINKS_MISMATCH: Expected 21 verified links, got %!', v_links_8_cnt;
    END IF;

    -- 2. Tiêu thụ phê duyệt một lần + ghi nhận audit_runs + before-image
    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256,
        issued_at_epoch, expires_at_epoch
    ) VALUES (
        v_rel.approval_id, v_rel.key_id, v_rel.operation_code, v_rel.plan_code, v_run_id,
        v_rel.script_version, v_script_sha, v_rel.manifest_sha256, v_rel.signature_sha256,
        v_rel.issued_at_epoch, v_rel.expires_at_epoch
    );

    INSERT INTO audit_ops.audit_runs (
        run_id, plan_code, execution_mode, target_database, system_identifier, server_port,
        approval_id, approver_key_id, manifest_sha256, signature_sha256,
        pre_total_links, pre_target_qa_links, inserted_count, post_total_links
    ) VALUES (
        v_run_id, v_rel.plan_code, 'STAGING_P2_ACTIVATE', current_database(),
        (SELECT system_identifier FROM pg_control_system()), inet_server_port(),
        v_rel.approval_id, v_rel.key_id, v_rel.manifest_sha256, v_rel.signature_sha256,
        v_links_pre, v_links_8_cnt, 0, v_links_pre
    );

    INSERT INTO audit_ops.audit_before_image_qa (
        run_id, ma_qa, cau_hoi, cau_tra_loi, trang_thai_xac_minh,
        trang_thai_hieu_luc, pham_vi_truy_cap, la_thu_nghiem, thoi_gian_cap_nhat
    )
    SELECT v_run_id, ma_qa, cau_hoi, cau_tra_loi, trang_thai_xac_minh,
           trang_thai_hieu_luc, pham_vi_truy_cap, la_thu_nghiem, thoi_gian_cap_nhat
      FROM public.kho_hoi_dap
     WHERE ma_qa = ANY(c_target_uuids)
     ORDER BY ma_qa;

    -- 3. Kích hoạt nguyên tử ĐÚNG 8 Q&A
    UPDATE public.kho_hoi_dap
       SET trang_thai_hieu_luc = 'CON_HIEU_LUC',
           thoi_gian_cap_nhat  = clock_timestamp()
     WHERE ma_qa = ANY(c_target_uuids)
       AND trang_thai_hieu_luc = 'CHO_RA_SOAT'
       AND trang_thai_xac_minh = 'DA_XAC_MINH'
       AND pham_vi_truy_cap = 'CONG_KHAI'
       AND la_thu_nghiem IS FALSE;

    GET DIAGNOSTICS v_updated_cnt = ROW_COUNT;
    IF v_updated_cnt <> 8 THEN
        RAISE EXCEPTION 'ABORT_P2_ROWCOUNT: Expected exactly 8 updated rows, got %!', v_updated_cnt;
    END IF;

    -- 4. Ghi audit_events & hậu kiểm nội bộ
    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    ) VALUES (
        v_run_id, v_rel.approval_id, 'APPLY', session_user, 8, v_links_pre,
        'Phase 2B-P2 activation of 8 Type-A K75+ Q&As (CHO_RA_SOAT -> CON_HIEU_LUC)'
    );

    SELECT COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT'),
           encode(sha256(convert_to(
               string_agg(lower(ma_qa::text) || ':' || encode(sha256(convert_to(cau_hoi || E'\n' || cau_tra_loi, 'UTF8')), 'hex'), '|' ORDER BY lower(ma_qa::text))
                   FILTER (WHERE ma_qa = ANY(c_target_uuids)),
               'UTF8'
           )), 'hex')
      INTO v_active_post, v_hold_post, v_content_post
      FROM public.kho_hoi_dap;

    SELECT COUNT(*) INTO v_links_post FROM public.hoi_dap_nguon;

    IF v_active_post <> 123 OR v_hold_post <> 27 OR v_links_post <> 157
       OR v_content_post IS DISTINCT FROM c_expected_qa8_content_sha THEN
        RAISE EXCEPTION 'ABORT_P2_POST_CHECK: active=%, hold=%, links=%, content_sha=%!',
            v_active_post, v_hold_post, v_links_post, v_content_post;
    END IF;

    RAISE NOTICE 'PHASE2_P2_ACTIVATE_8QA_OK: run_id=%, approval_id=%, active=123, hold=27, links=157',
        v_run_id, v_approval_id;
END $$;

COMMIT;
