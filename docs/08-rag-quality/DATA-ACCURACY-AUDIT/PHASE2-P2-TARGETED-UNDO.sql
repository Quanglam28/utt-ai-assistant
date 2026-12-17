-- ============================================================================
-- UTT AI ASSISTANT - PHASE 2B-P2: TARGETED UNDO BẰNG BEFORE-IMAGE THEO RUN_ID
-- Thực thi: CHỈ qua chay_artifact_sql_p2.py dưới utt_migrator với approval PHASE2_UNDO_QA.
-- Tác dụng: Khôi phục trang_thai_hieu_luc & thoi_gian_cap_nhat của ĐÚNG 8 UUID về CHO_RA_SOAT.
-- ============================================================================

\set ON_ERROR_STOP on

DO $$
DECLARE
    v_exec_target   TEXT := trim(coalesce(current_setting('utt.execution_target', true), ''));
    v_approval_txt  TEXT := trim(coalesce(current_setting('utt.approval_id', true), ''));
    v_undo_run_txt  TEXT := trim(coalesce(current_setting('utt.undo_run_id', true), ''));
    v_script_sha    TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_sys_id        BIGINT;
BEGIN
    IF session_user IS DISTINCT FROM 'utt_migrator' THEN
        RAISE EXCEPTION 'ABORT_P2_UNDO_ROLE: Requires utt_migrator, got %!', session_user;
    END IF;
    SELECT system_identifier INTO v_sys_id FROM pg_control_system();
    IF v_exec_target IS DISTINCT FROM 'STAGING_5435_APPROVED'
       OR current_database() IS DISTINCT FROM 'utt_ai_assistant_staging'
       OR inet_server_port() IS DISTINCT FROM 5435
       OR v_sys_id IS DISTINCT FROM 7714358299993459420 THEN
        RAISE EXCEPTION 'ABORT_P2_UNDO_TARGET: target=%, db=%, port=%, sysid=%!',
            v_exec_target, current_database(), inet_server_port(), v_sys_id;
    END IF;
    IF v_approval_txt = '' OR v_undo_run_txt = '' OR v_script_sha !~ '^[0-9a-f]{64}$' THEN
        RAISE EXCEPTION 'ABORT_P2_UNDO_MISSING_GUC: Missing approval_id, undo_run_id, or verified script SHA-256!';
    END IF;
END $$;

BEGIN;

DO $$
DECLARE
    v_approval_id    UUID := trim(current_setting('utt.approval_id', true))::uuid;
    v_target_run_id  UUID := trim(current_setting('utt.undo_run_id', true))::uuid;
    v_script_sha     TEXT := lower(trim(current_setting('utt.runner_verified_script_sha256', true)));
    v_rel            audit_ops.approved_releases%ROWTYPE;

    v_bi_cnt         INT;
    v_live_active    INT;
    v_restored_cnt   INT;
    v_links_now      INT;
    v_active_after   INT;
    v_hold_after     INT;
BEGIN
    SELECT * INTO v_rel FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF v_rel.approval_id IS NULL
       OR v_rel.operation_code IS DISTINCT FROM 'PHASE2_UNDO_QA'
       OR v_rel.target_run_id IS DISTINCT FROM v_target_run_id THEN
        RAISE EXCEPTION 'ABORT_P2_UNDO_APPROVAL_MISMATCH: approval=% target_run_id=%!',
            v_approval_id, v_target_run_id;
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE q.trang_thai_hieu_luc = 'CON_HIEU_LUC')
      INTO v_bi_cnt, v_live_active
      FROM audit_ops.audit_before_image_qa b
      JOIN public.kho_hoi_dap q ON q.ma_qa = b.ma_qa
     WHERE b.run_id = v_target_run_id
       AND b.trang_thai_hieu_luc = 'CHO_RA_SOAT';

    IF v_bi_cnt <> 8 OR v_live_active <> 8 THEN
        RAISE EXCEPTION 'ABORT_P2_UNDO_PRECHECK: Expected 8 CON_HIEU_LUC targets from before-image, got bi=%, active=%!',
            v_bi_cnt, v_live_active;
    END IF;

    SELECT COUNT(*) INTO v_links_now FROM public.hoi_dap_nguon;

    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256,
        issued_at_epoch, expires_at_epoch
    ) VALUES (
        v_rel.approval_id, v_rel.key_id, v_rel.operation_code, v_rel.plan_code, v_target_run_id,
        v_rel.script_version, v_script_sha, v_rel.manifest_sha256, v_rel.signature_sha256,
        v_rel.issued_at_epoch, v_rel.expires_at_epoch
    );

    UPDATE public.kho_hoi_dap q
       SET trang_thai_hieu_luc = b.trang_thai_hieu_luc,
           thoi_gian_cap_nhat  = b.thoi_gian_cap_nhat
      FROM audit_ops.audit_before_image_qa b
     WHERE b.run_id = v_target_run_id
       AND q.ma_qa = b.ma_qa
       AND q.trang_thai_hieu_luc = 'CON_HIEU_LUC';

    GET DIAGNOSTICS v_restored_cnt = ROW_COUNT;
    IF v_restored_cnt <> 8 THEN
        RAISE EXCEPTION 'ABORT_P2_UNDO_ROWCOUNT: Expected 8 restored rows, got %!', v_restored_cnt;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    ) VALUES (
        v_target_run_id, v_rel.approval_id, 'UNDO', session_user, 8, v_links_now,
        'Targeted Undo for Phase 2B-P2 (8 Type-A Q&As restored to CHO_RA_SOAT)'
    );

    SELECT COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_active_after, v_hold_after
      FROM public.kho_hoi_dap;

    IF v_active_after <> 115 OR v_hold_after <> 35 THEN
        RAISE EXCEPTION 'ABORT_P2_UNDO_POST: Expected 115/35, got % / %!', v_active_after, v_hold_after;
    END IF;

    RAISE NOTICE 'PHASE2_P2_TARGETED_UNDO_OK: restored_run_id=%, approval_id=%, active=115, hold=35',
        v_target_run_id, v_approval_id;
END $$;

COMMIT;
