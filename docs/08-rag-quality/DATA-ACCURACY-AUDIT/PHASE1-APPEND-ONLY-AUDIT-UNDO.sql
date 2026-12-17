-- =============================================================================
-- TỆP: PHASE1-APPEND-ONLY-AUDIT-UNDO.sql
-- DỰ ÁN: UTT AI Assistant
-- MỤC ĐÍCH: Hoàn tác có mục tiêu (Targeted Undo) theo `run_id` trên sổ cái
--           Append-Only `audit_ops`:
--   1. Chốt chặn Strict Multi-Factor DB Guard chạy ĐẦU TIÊN trước mọi thao tác.
--   2. TUYỆT ĐỐI KHÔNG `DELETE` HAY `UPDATE` bất kỳ bảng nào trong `audit_ops.*`
--      (lịch sử tất cả các lần chạy trước được giữ nguyên 100%).
--   3. Chỉ xóa trong `public.hoi_dap_nguon` đúng các `ma_lien_ket` do `run_id` mục tiêu
--      tạo ra VÀ không nằm trong `audit_before_image_links` của `run_id` đó.
--   4. Ghi nối thêm (append) một bản ghi sự kiện `UNDO` hoặc `UNDO_NOOP` vào `audit_ops.audit_events`.
--
-- CÁCH GỌI TRÊN CSDL NHÁP CÔ LẬP:
--   psql -h 127.0.0.1 -p 5435 -U utt_ung_dung -d utt_staging_dryrun_20261207 \
--     -v ON_ERROR_STOP=1 \
--     -c "SET utt.execution_target = 'DRYRUN_ISOLATED';" \
--     -c "SET utt.undo_run_id = '<uuid_tuy_chon_hoac_de_trong_lay_active_run_duy_nhat>';" \
--     -f PHASE1-APPEND-ONLY-AUDIT-UNDO.sql
-- =============================================================================

BEGIN;

SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '15s';

-- =============================================================================
-- BƯỚC 0: STRICT MULTI-FACTOR DATABASE GUARD (TRƯỚC MỌI THAO TÁC)
-- =============================================================================
DO $strict_undo_guard$
DECLARE
    v_expected_sys_id   CONSTANT BIGINT := 7714358299993459420;
    v_expected_port     CONSTANT INT    := 5435;
    v_expected_user     CONSTANT TEXT   := 'utt_ung_dung';

    v_cur_db            TEXT := current_database();
    v_cur_user          TEXT := current_user;
    v_cur_port          INT  := inet_server_port();
    v_cur_sys_id        BIGINT;
    v_exec_target       TEXT := coalesce(current_setting('utt.execution_target', true), '');
    v_approval_ticket   TEXT := trim(coalesce(current_setting('utt.approval_ticket', true), ''));
BEGIN
    IF v_cur_port IS DISTINCT FROM v_expected_port THEN
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [WRONG_PORT]: Expected port %, connected to port %',
            v_expected_port, coalesce(v_cur_port::text, 'LOCAL_SOCKET_OR_NULL');
    END IF;

    SELECT system_identifier INTO v_cur_sys_id FROM pg_control_system();
    IF v_cur_sys_id IS DISTINCT FROM v_expected_sys_id THEN
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [WRONG_CLUSTER]: Expected system_identifier %, got %',
            v_expected_sys_id, v_cur_sys_id;
    END IF;

    IF v_cur_user IS DISTINCT FROM v_expected_user THEN
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [WRONG_ROLE]: Expected user %, got %', v_expected_user, v_cur_user;
    END IF;

    IF v_exec_target = 'DRYRUN_ISOLATED' THEN
        IF v_cur_db IN ('utt_ai_assistant_staging', 'utt_ai_assistant', 'postgres', 'template0', 'template1')
           OR v_cur_db !~ '^utt_staging_dryrun_[0-9]{8}(_[0-9]{6})?$' THEN
            RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [DRYRUN_MISMATCH]: Cannot run DRYRUN_ISOLATED undo on database "%"', v_cur_db;
        END IF;
    ELSE
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [DRYRUN_ONLY_SCRIPT]: PHASE1-APPEND-ONLY-AUDIT-UNDO.sql is restricted to DRYRUN_ISOLATED only; for Staging 5435 use STRICT-RUN-ID-UNDO.sql with RSA-2048 UNDO certificate and mandatory run_id! (got "%")',
            v_exec_target;
    END IF;
END $strict_undo_guard$;

-- =============================================================================
-- BƯỚC 1: HOÀN TÁC THEO RUN_ID & GHI SỰ KIỆN APPEND-ONLY (0 XÓA/SỬA LỊCH SỬ)
-- =============================================================================
DO $append_only_undo$
DECLARE
    v_plan_code             CONSTANT VARCHAR(64) := 'PHASE1_1710_LINKS';
    v_requested_undo_id     TEXT := trim(coalesce(current_setting('utt.undo_run_id', true), ''));
    v_target_run_id         UUID;
    v_active_count          INT;
    v_already_undone        BOOLEAN;
    v_run_inserted_count    INT;
    v_pre_total_recorded    INT;
    v_pre_target_recorded   INT;

    v_audit_runs_before     INT;
    v_audit_events_before   INT;
    v_qa_total_before       INT;
    v_qa_active_before      INT;
    v_qa_hold_before        INT;
    v_qa_max_upd_before     TIMESTAMPTZ;
    v_msg_before            BIGINT;
    v_sess_before           BIGINT;
    v_cite_before           BIGINT;
    v_links_before_undo     INT;

    v_deleted               INT := 0;
    v_remaining_run_rows    INT;
    v_preserved_pre_links   INT;

    v_audit_runs_after      INT;
    v_audit_events_after    INT;
    v_qa_total_after        INT;
    v_qa_active_after       INT;
    v_qa_hold_after         INT;
    v_qa_max_upd_after      TIMESTAMPTZ;
    v_msg_after             BIGINT;
    v_sess_after            BIGINT;
    v_cite_after            BIGINT;
    v_links_after_undo      INT;
BEGIN
    IF to_regclass('audit_ops.audit_runs') IS NULL
       OR to_regclass('audit_ops.audit_events') IS NULL
       OR to_regclass('audit_ops.audit_created_links') IS NULL
       OR to_regclass('audit_ops.audit_before_image_links') IS NULL THEN
        RAISE EXCEPTION 'ABORT_MISSING_AUDIT_LEDGER: Append-only audit_ops tables do not exist; refusing blind DELETE!';
    END IF;

    PERFORM pg_advisory_xact_lock(17102024, 1);
    LOCK TABLE public.hoi_dap_nguon IN SHARE ROW EXCLUSIVE MODE;

    SELECT COUNT(*) INTO v_audit_runs_before   FROM audit_ops.audit_runs;
    SELECT COUNT(*) INTO v_audit_events_before FROM audit_ops.audit_events;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT'),
           MAX(thoi_gian_cap_nhat)
      INTO v_qa_total_before, v_qa_active_before, v_qa_hold_before, v_qa_max_upd_before
      FROM public.kho_hoi_dap;

    SELECT COUNT(*) INTO v_msg_before        FROM public.tin_nhan;
    SELECT COUNT(*) INTO v_sess_before       FROM public.phien_hoi_thoai;
    SELECT COUNT(*) INTO v_cite_before       FROM public.trich_dan_tin_nhan;
    SELECT COUNT(*) INTO v_links_before_undo FROM public.hoi_dap_nguon;

    -- 1. Xác định run_id mục tiêu cần hoàn tác
    IF v_requested_undo_id <> '' THEN
        v_target_run_id := v_requested_undo_id::uuid;
        IF NOT EXISTS (SELECT 1 FROM audit_ops.audit_runs WHERE run_id = v_target_run_id AND plan_code = v_plan_code) THEN
            RAISE EXCEPTION 'ABORT_RUN_ID_NOT_FOUND: run_id % not found in audit_ops.audit_runs for plan %',
                v_target_run_id, v_plan_code;
        END IF;
    ELSE
        -- Tìm các run_id có tạo dữ liệu mới và chưa có sự kiện UNDO
        SELECT COUNT(*) INTO v_active_count
        FROM audit_ops.audit_runs r
        WHERE r.plan_code = v_plan_code
          AND r.inserted_count > 0
          AND NOT EXISTS (
              SELECT 1 FROM audit_ops.audit_events e
              WHERE e.run_id = r.run_id AND e.event_type = 'UNDO'
          );

        IF v_active_count > 1 THEN
            RAISE EXCEPTION 'ABORT_AMBIGUOUS_ACTIVE_RUNS: Found % active un-undone runs; specify SET utt.undo_run_id explicitly!',
                v_active_count;
        ELSIF v_active_count = 1 THEN
            SELECT r.run_id INTO v_target_run_id
            FROM audit_ops.audit_runs r
            WHERE r.plan_code = v_plan_code
              AND r.inserted_count > 0
              AND NOT EXISTS (
                  SELECT 1 FROM audit_ops.audit_events e
                  WHERE e.run_id = r.run_id AND e.event_type = 'UNDO'
              );
        ELSE
            -- Không còn run active nào -> kiểm tra lần chạy gần nhất để hỗ trợ Re-Undo idempotent
            SELECT r.run_id INTO v_target_run_id
            FROM audit_ops.audit_runs r
            WHERE r.plan_code = v_plan_code
            ORDER BY r.started_at DESC
            LIMIT 1;

            IF v_target_run_id IS NULL THEN
                RAISE EXCEPTION 'ABORT_NO_RUNS_RECORDED: audit_ops.audit_runs has 0 runs for plan %', v_plan_code;
            END IF;
        END IF;
    END IF;

    SELECT r.inserted_count, r.pre_total_links, r.pre_target_qa_links,
           EXISTS (SELECT 1 FROM audit_ops.audit_events e WHERE e.run_id = r.run_id AND e.event_type = 'UNDO')
      INTO v_run_inserted_count, v_pre_total_recorded, v_pre_target_recorded, v_already_undone
      FROM audit_ops.audit_runs r
     WHERE r.run_id = v_target_run_id;

    -- 2. Nếu run_id này đã được hoàn tác trước đó (hoặc là lần chạy APPLY_NOOP có inserted_count = 0) -> Idempotent UNDO_NOOP
    IF v_already_undone OR v_run_inserted_count = 0 THEN
        SELECT COUNT(*) INTO v_remaining_run_rows
        FROM public.hoi_dap_nguon h
        JOIN audit_ops.audit_created_links c ON c.ma_lien_ket = h.ma_lien_ket
        WHERE c.run_id = v_target_run_id;

        IF v_remaining_run_rows <> 0 THEN
            RAISE EXCEPTION 'ABORT_CORRUPT_UNDO_STATE: run_id % was marked undone/noop, yet % created row(s) still exist!',
                v_target_run_id, v_remaining_run_rows;
        END IF;

        INSERT INTO audit_ops.audit_events (
            run_id, event_type, actor_user, affected_rows, total_links_after, note
        ) VALUES (
            v_target_run_id, 'UNDO_NOOP', current_user, 0, v_links_before_undo,
            'Idempotent re-undo: 0 rows deleted, all prior audit history preserved.'
        );

        RAISE NOTICE 'APPEND_ONLY_UNDO_NOOP run_id=% db=%: 0 rows deleted, total_hoi_dap_nguon=%.',
            v_target_run_id, current_database(), v_links_before_undo;
        RETURN;
    END IF;

    -- 3. Chỉ xóa đúng các dòng ma_lien_ket do chính v_target_run_id tạo ra VÀ không nằm trong Before-Image của v_target_run_id
    DELETE FROM public.hoi_dap_nguon h
    WHERE EXISTS (
        SELECT 1 FROM audit_ops.audit_created_links c
        WHERE c.run_id = v_target_run_id
          AND c.ma_lien_ket = h.ma_lien_ket
    )
    AND NOT EXISTS (
        SELECT 1 FROM audit_ops.audit_before_image_links b
        WHERE b.run_id = v_target_run_id
          AND b.ma_lien_ket = h.ma_lien_ket
    );

    GET DIAGNOSTICS v_deleted = ROW_COUNT;

    IF v_deleted <> v_run_inserted_count THEN
        RAISE EXCEPTION 'ABORT_UNDO_ROWCOUNT_MISMATCH: Expected to delete % row(s) for run_id %, deleted %',
            v_run_inserted_count, v_target_run_id, v_deleted;
    END IF;

    -- 4. Xác minh 100% liên kết có trước v_target_run_id vẫn còn nguyên vẹn theo Before-Image
    SELECT COUNT(*) INTO v_preserved_pre_links
    FROM audit_ops.audit_before_image_links b
    JOIN public.hoi_dap_nguon h
      ON h.ma_lien_ket = b.ma_lien_ket
     AND h.qa_id = b.qa_id
     AND h.tai_lieu_id IS NOT DISTINCT FROM b.tai_lieu_id
     AND h.phien_ban_id IS NOT DISTINCT FROM b.phien_ban_id
     AND h.doan_id IS NOT DISTINCT FROM b.doan_id
     AND h.so_hieu_van_ban IS NOT DISTINCT FROM b.so_hieu_van_ban
     AND h.ten_van_ban IS NOT DISTINCT FROM b.ten_van_ban
    WHERE b.run_id = v_target_run_id;

    IF v_preserved_pre_links <> v_pre_target_recorded THEN
        RAISE EXCEPTION 'ABORT_BEFORE_IMAGE_VIOLATION: Expected % pre-existing target link(s) intact for run_id %, found %',
            v_pre_target_recorded, v_target_run_id, v_preserved_pre_links;
    END IF;

    -- 5. Ghi nối thêm sự kiện UNDO vào audit_events (KHÔNG UPDATE hay DELETE bất kỳ bảng nào trong audit_ops!)
    SELECT COUNT(*) INTO v_links_after_undo FROM public.hoi_dap_nguon;

    INSERT INTO audit_ops.audit_events (
        run_id, event_type, actor_user, affected_rows, total_links_after, note
    ) VALUES (
        v_target_run_id, 'UNDO', current_user, v_deleted, v_links_after_undo,
        format('Targeted undo completed for run_id=%s (preserved_pre_links=%s)', v_target_run_id, v_preserved_pre_links)
    );

    -- 6. Kiểm tra Postconditions toàn cục & bất biến Append-Only
    SELECT COUNT(*) INTO v_audit_runs_after   FROM audit_ops.audit_runs;
    SELECT COUNT(*) INTO v_audit_events_after FROM audit_ops.audit_events;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT'),
           MAX(thoi_gian_cap_nhat)
      INTO v_qa_total_after, v_qa_active_after, v_qa_hold_after, v_qa_max_upd_after
      FROM public.kho_hoi_dap;

    SELECT COUNT(*) INTO v_msg_after  FROM public.tin_nhan;
    SELECT COUNT(*) INTO v_sess_after FROM public.phien_hoi_thoai;
    SELECT COUNT(*) INTO v_cite_after FROM public.trich_dan_tin_nhan;

    IF v_audit_runs_after <> v_audit_runs_before
       OR v_audit_events_after <> (v_audit_events_before + 1) THEN
        RAISE EXCEPTION 'ABORT_AUDIT_HISTORY_CORRUPTION: Audit history counts violated append-only invariant!';
    END IF;

    IF v_links_after_undo <> (v_links_before_undo - v_deleted) THEN
        RAISE EXCEPTION 'ABORT_POST_UNDO_COUNT: before=%, deleted=%, after=%',
            v_links_before_undo, v_deleted, v_links_after_undo;
    END IF;

    IF v_qa_total_after <> v_qa_total_before
       OR v_qa_active_after <> v_qa_active_before
       OR v_qa_hold_after <> v_qa_hold_before
       OR v_qa_max_upd_after IS DISTINCT FROM v_qa_max_upd_before
       OR v_msg_after <> v_msg_before
       OR v_sess_after <> v_sess_before
       OR v_cite_after <> v_cite_before THEN
        RAISE EXCEPTION 'ABORT_OUT_OF_SCOPE_MUTATION: Non-target table counts changed during undo!';
    END IF;

    RAISE NOTICE 'APPEND_ONLY_UNDO_OK run_id=% db=%: deleted=% row(s), preserved=% pre-existing link(s), total_hoi_dap_nguon=%, audit_events=%',
        v_target_run_id, current_database(), v_deleted, v_preserved_pre_links, v_links_after_undo, v_audit_events_after;
END $append_only_undo$;

COMMIT;
