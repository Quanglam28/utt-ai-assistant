-- ============================================================================
-- PHASE2C-D4-REGISTER-1710.sql
-- Registers exact 1 verified PDF record in public.tep_tai_lieu for 1710/QĐ-ĐHCNGTVT.
-- Scoped exclusively to tai_lieu 437e269e-... & phien_ban 0bfb5194-... (no changes to 28 other docs or Q&A).
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id    UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256  TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_run_id         UUID := gen_random_uuid();
    v_ma_tep         UUID := gen_random_uuid();
    v_tl_1710        CONSTANT UUID := '437e269e-8acc-4cca-8973-aa1cdb9bf4d9';
    v_pb_1710        CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_sha_1710       CONSTANT TEXT := '1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab';
    v_bytes_1710     CONSTANT BIGINT := 1021476;
    v_ten_tep        CONSTANT TEXT := 'QUYET_DINH_1710_QD_DHCNGTVT.pdf';
    v_duong_dan      CONSTANT TEXT := 'du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf';
    v_qa_tot         INT;
    v_qa_act         INT;
    v_qa_hold        INT;
    v_lnks           INT;
    v_s52_st         TEXT;
    v_s52_lk         INT;
    v_s91_st         TEXT;
    v_s91_lk         INT;
    v_doan_cnt       INT;
    v_tep_cnt        INT;
    v_ins_cnt        INT;
BEGIN
    IF v_approval_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_D4_MISSING_RUNNER_BINDING';
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_tot, v_qa_act, v_qa_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_lnks FROM public.hoi_dap_nguon;
    SELECT trang_thai_hieu_luc INTO v_s52_st FROM public.kho_hoi_dap WHERE ma_qa = 'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid;
    SELECT COUNT(*) INTO v_s52_lk FROM public.hoi_dap_nguon WHERE qa_id = 'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid;
    SELECT trang_thai_hieu_luc INTO v_s91_st FROM public.kho_hoi_dap WHERE ma_qa = '07185dd2-2d22-4869-91a7-ac3b06b21355'::uuid;
    SELECT COUNT(*) INTO v_s91_lk FROM public.hoi_dap_nguon WHERE qa_id = '07185dd2-2d22-4869-91a7-ac3b06b21355'::uuid;

    IF v_qa_tot <> 150 OR v_qa_act <> 128 OR v_qa_hold <> 22 OR v_lnks <> 175
       OR v_s52_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s52_lk <> 2
       OR v_s91_st IS DISTINCT FROM 'CHO_RA_SOAT' OR v_s91_lk <> 0 THEN
        RAISE EXCEPTION 'ABORT_D4_PRECONDITION_BASELINE_DRIFT';
    END IF;

    SELECT COUNT(*) INTO v_tep_cnt FROM public.tep_tai_lieu;
    IF v_tep_cnt <> 0 THEN
        RAISE EXCEPTION 'ABORT_D4_PRECONDITION_TEP_COUNT: expected 0, got %', v_tep_cnt;
    END IF;

    SELECT COUNT(*) INTO v_doan_cnt
      FROM public.doan_tai_lieu d
      JOIN public.phien_ban_tai_lieu pb ON pb.ma_phien_ban = d.phien_ban_id
      JOIN public.tai_lieu tl ON tl.ma_tai_lieu = pb.tai_lieu_id
     WHERE pb.ma_phien_ban = v_pb_1710
       AND pb.tai_lieu_id = v_tl_1710
       AND pb.trang_thai_hieu_luc = 'DA_XAC_MINH_HIEU_LUC'
       AND tl.da_xoa = FALSE
       AND tl.so_hieu = '1710/QĐ-ĐHCNGTVT';
    IF v_doan_cnt <> 30 THEN
        RAISE EXCEPTION 'ABORT_D4_PRECONDITION_1710_CHUNKS: expected 30, got %', v_doan_cnt;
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
           175, 44, 0, 175
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    INSERT INTO public.tep_tai_lieu (
        ma_tep, phien_ban_id, ten_tep_goc, loai_tep, duong_dan_luu, kich_thuoc_bytes, ma_bam_sha256
    )
    VALUES (
        v_ma_tep, v_pb_1710, v_ten_tep, 'pdf', v_duong_dan, v_bytes_1710, v_sha_1710
    );
    GET DIAGNOSTICS v_ins_cnt = ROW_COUNT;
    IF v_ins_cnt <> 1 THEN
        RAISE EXCEPTION 'ABORT_D4_INSERT_ROWCOUNT: %', v_ins_cnt;
    END IF;

    INSERT INTO audit_ops.audit_created_files (
        run_id, ma_tep, phien_ban_id, ma_bam_sha256, kich_thuoc_bytes, duong_dan_luu
    )
    VALUES (
        v_run_id, v_ma_tep, v_pb_1710, v_sha_1710, v_bytes_1710, v_duong_dan
    );

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    )
    VALUES (
        v_run_id, v_approval_id, 'APPLY', session_user, 1, 175,
        'PHASE2C_REGISTER_1710_PDF: register 1710/QD-DHCNGTVT verified PDF in tep_tai_lieu'
    );
END $$;

COMMIT;
