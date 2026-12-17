-- =============================================================================
-- TỆP: PHASE1-DRYRUN-STRICT-GUARD.sql
-- DỰ ÁN: UTT AI Assistant
-- MÔI TRƯỜNG ĐÍCH DUY NHẤT: CSDL nháp khôi phục cô lập `utt_staging_dryrun_YYYYMMDD[_HHMMSS]`
--                           trên cụm PostgreSQL Staging cổng 5435 (system_identifier = 7714358299993459420).
-- BẢO ĐẢM AN TOÀN:
--   1. Chốt chặn 5 nhân tố chạy ĐẦU TIÊN trước mọi câu lệnh DDL/DML (0 DDL nếu sai DB).
--   2. CHẶN TUYỆT ĐỐI `utt_ai_assistant_staging` (Staging thật), `utt_ai_assistant` (Docker/Prod),
--      cổng 5433/5432, cụm PostgreSQL lạ và mọi phiên thiếu `utt.execution_target = 'DRYRUN_ISOLATED'`.
--   3. Sổ cái `audit_ops` dạng Append-Only bất biến có `run_id` riêng cho từng lần chạy và
--      Trigger PostgreSQL cấm `UPDATE / DELETE / TRUNCATE` lịch sử kiểm toán.
--
-- CÁCH GỌI TRÊN CSDL NHÁP CÔ LẬP:
--   psql -h 127.0.0.1 -p 5435 -U utt_ung_dung -d utt_staging_dryrun_20261207 \
--     -v ON_ERROR_STOP=1 \
--     -c "SET utt.execution_target = 'DRYRUN_ISOLATED';" \
--     -f PHASE1-DRYRUN-STRICT-GUARD.sql
-- =============================================================================

BEGIN;

SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '15s';

-- =============================================================================
-- BƯỚC 0: STRICT MULTI-FACTOR DATABASE GUARD (TRƯỚC MỌI CÂU LỆNH DDL / DML)
-- =============================================================================
DO $strict_db_guard$
DECLARE
    v_expected_sys_id   CONSTANT BIGINT := 7714358299993459420;
    v_expected_port     CONSTANT INT    := 5435;
    v_expected_user     CONSTANT TEXT   := 'utt_ung_dung';
    v_expected_mode     CONSTANT TEXT   := 'DRYRUN_ISOLATED';

    v_cur_db            TEXT := current_database();
    v_cur_user          TEXT := current_user;
    v_cur_port          INT  := inet_server_port();
    v_cur_sys_id        BIGINT;
    v_exec_target       TEXT := coalesce(current_setting('utt.execution_target', true), '');
BEGIN
    -- 1. Chặn tuyệt đối Staging thật, Docker/Production và CSDL hệ thống; chỉ cho phép tên DB nháp chuẩn
    IF v_cur_db IN ('utt_ai_assistant_staging', 'utt_ai_assistant', 'postgres', 'template0', 'template1')
       OR v_cur_db !~ '^utt_staging_dryrun_[0-9]{8}(_[0-9]{6})?$' THEN
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [DRYRUN_ONLY]: Target database "%" is FORBIDDEN for dry-run script!', v_cur_db;
    END IF;

    -- 2. Xác minh cổng TCP thực tế của tiến trình PostgreSQL (chặn cứng Docker 5433 & Prod 5432)
    IF v_cur_port IS DISTINCT FROM v_expected_port THEN
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [WRONG_PORT]: Expected port %, connected to port %',
            v_expected_port, coalesce(v_cur_port::text, 'LOCAL_SOCKET_OR_NULL');
    END IF;

    -- 3. Xác minh định danh cụm vật lý mức initdb (chặn 2 cụm khác nhau dù trùng tên DB, trùng schema và trùng dữ liệu)
    SELECT system_identifier INTO v_cur_sys_id FROM pg_control_system();
    IF v_cur_sys_id IS DISTINCT FROM v_expected_sys_id THEN
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [WRONG_CLUSTER]: Expected system_identifier %, got %',
            v_expected_sys_id, v_cur_sys_id;
    END IF;

    -- 4. Xác minh role kết nối
    IF v_cur_user IS DISTINCT FROM v_expected_user THEN
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [WRONG_ROLE]: Expected user %, got %', v_expected_user, v_cur_user;
    END IF;

    -- 5. Xác minh hợp đồng phiên thực thi tường minh
    IF v_exec_target IS DISTINCT FROM v_expected_mode THEN
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [MISSING_EXECUTION_CONTRACT]: Session setting utt.execution_target must equal "%", got "%"',
            v_expected_mode, v_exec_target;
    END IF;
END $strict_db_guard$;

-- =============================================================================
-- BƯỚC 1: KHỞI TẠO SỔ CÁI KIỂM TOÁN APPEND-ONLY & TRIGGER CHỐNG XÓA LỊCH SỬ
--         (Chỉ được phép chạy SAU KHI vượt qua $strict_db_guard$)
-- =============================================================================
CREATE SCHEMA IF NOT EXISTS audit_ops;

CREATE TABLE IF NOT EXISTS audit_ops.audit_runs (
    run_id                  UUID PRIMARY KEY,
    plan_code               VARCHAR(64) NOT NULL,
    execution_mode          VARCHAR(32) NOT NULL,
    target_database         TEXT NOT NULL,
    system_identifier       BIGINT NOT NULL,
    server_port             INT NOT NULL,
    approval_ticket         TEXT NULL,
    started_at              TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    pre_total_links         INT NOT NULL,
    pre_target_qa_links     INT NOT NULL,
    inserted_count          INT NOT NULL,
    post_total_links        INT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_ops.audit_events (
    event_seq               BIGSERIAL PRIMARY KEY,
    run_id                  UUID NOT NULL REFERENCES audit_ops.audit_runs(run_id),
    event_type              VARCHAR(32) NOT NULL CHECK (event_type IN ('APPLY', 'APPLY_NOOP', 'UNDO', 'UNDO_NOOP')),
    actor_user              TEXT NOT NULL,
    affected_rows           INT NOT NULL,
    total_links_after       INT NOT NULL,
    note                    TEXT NULL,
    recorded_at             TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE IF NOT EXISTS audit_ops.audit_before_image_qa (
    run_id                  UUID NOT NULL REFERENCES audit_ops.audit_runs(run_id),
    ma_qa                   UUID NOT NULL,
    cau_hoi                 TEXT NOT NULL,
    cau_tra_loi             TEXT NOT NULL,
    trang_thai_xac_minh     VARCHAR NOT NULL,
    trang_thai_hieu_luc     VARCHAR NOT NULL,
    pham_vi_truy_cap        VARCHAR NOT NULL,
    la_thu_nghiem           BOOLEAN NOT NULL,
    thoi_gian_cap_nhat      TIMESTAMPTZ NOT NULL,
    captured_at             TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (run_id, ma_qa)
);

CREATE TABLE IF NOT EXISTS audit_ops.audit_before_image_links (
    run_id                  UUID NOT NULL REFERENCES audit_ops.audit_runs(run_id),
    ma_lien_ket             UUID NOT NULL,
    qa_id                   UUID NOT NULL,
    tai_lieu_id             UUID NULL,
    phien_ban_id            UUID NULL,
    doan_id                 UUID NULL,
    so_hieu_van_ban         VARCHAR NULL,
    ten_van_ban             VARCHAR NULL,
    captured_at             TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (run_id, ma_lien_ket)
);

CREATE TABLE IF NOT EXISTS audit_ops.audit_created_links (
    run_id                  UUID NOT NULL REFERENCES audit_ops.audit_runs(run_id),
    ma_lien_ket             UUID NOT NULL,
    qa_id                   UUID NOT NULL,
    tai_lieu_id             UUID NOT NULL,
    phien_ban_id            UUID NOT NULL,
    doan_id                 UUID NOT NULL,
    so_hieu_van_ban         VARCHAR NOT NULL,
    ten_van_ban             VARCHAR NOT NULL,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (run_id, ma_lien_ket)
);

CREATE OR REPLACE FUNCTION audit_ops.forbid_audit_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $fn$
BEGIN
    RAISE EXCEPTION 'IMMUTABLE_AUDIT_VIOLATION: Operation % on audit_ops.% is strictly forbidden; audit history is append-only!',
        TG_OP, TG_TABLE_NAME;
END;
$fn$;

DO $install_triggers$
DECLARE
    v_tbl TEXT;
BEGIN
    FOREACH v_tbl IN ARRAY ARRAY[
        'audit_runs',
        'audit_events',
        'audit_before_image_qa',
        'audit_before_image_links',
        'audit_created_links'
    ] LOOP
        IF NOT EXISTS (
            SELECT 1 FROM pg_trigger tg
            JOIN pg_class c ON c.oid = tg.tgrelid
            JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = 'audit_ops' AND c.relname = v_tbl AND tg.tgname = 'trg_forbid_row_mutation'
        ) THEN
            EXECUTE format(
                'CREATE TRIGGER trg_forbid_row_mutation BEFORE UPDATE OR DELETE ON audit_ops.%I FOR EACH ROW EXECUTE FUNCTION audit_ops.forbid_audit_mutation()',
                v_tbl
            );
        END IF;

        IF NOT EXISTS (
            SELECT 1 FROM pg_trigger tg
            JOIN pg_class c ON c.oid = tg.tgrelid
            JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = 'audit_ops' AND c.relname = v_tbl AND tg.tgname = 'trg_forbid_truncate'
        ) THEN
            EXECUTE format(
                'CREATE TRIGGER trg_forbid_truncate BEFORE TRUNCATE ON audit_ops.%I FOR EACH STATEMENT EXECUTE FUNCTION audit_ops.forbid_audit_mutation()',
                v_tbl
            );
        END IF;
    END LOOP;
END $install_triggers$;

-- =============================================================================
-- BƯỚC 2: KIỂM ĐỊNH SCHEMA, PRECONDITIONS, CHỤP BEFORE-IMAGE & GẮN 21 LIÊN KẾT
-- =============================================================================
DO $phase1_apply$
DECLARE
    v_plan_code         CONSTANT VARCHAR(64) := 'PHASE1_1710_LINKS';
    v_exec_mode         CONSTANT VARCHAR(32) := 'DRYRUN_ISOLATED';
    v_tl_1710           CONSTANT UUID := '437e269e-8acc-4cca-8973-aa1cdb9bf4d9';
    v_pb_1710           CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_blocked_stt91     CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';

    v_requested_run_id  TEXT := trim(coalesce(current_setting('utt.run_id', true), ''));
    v_run_id            UUID;
    v_sys_id            BIGINT;
    v_so_hieu_1710      VARCHAR;
    v_ten_vb_1710       VARCHAR;

    v_col_count         INT;
    v_pk_ok             BOOLEAN;
    v_fk_count          INT;
    v_tg_count          INT;

    v_qa_total_before   INT;
    v_qa_active_before  INT;
    v_qa_hold_before    INT;
    v_qa_max_upd_before TIMESTAMPTZ;
    v_msg_before        BIGINT;
    v_sess_before       BIGINT;
    v_cite_before       BIGINT;
    v_links_before      INT;
    v_pre_target_links  INT;
    v_stt91_links       INT;
    v_stt91_status      VARCHAR;
    v_chunks_1710       INT;

    v_verified_pairs    INT;
    v_inserted          INT;

    v_qa_total_after    INT;
    v_qa_active_after   INT;
    v_qa_hold_after     INT;
    v_qa_max_upd_after  TIMESTAMPTZ;
    v_msg_after         BIGINT;
    v_sess_after        BIGINT;
    v_cite_after        BIGINT;
    v_links_after       INT;
    v_target_1710_links INT;
    v_null_col_rows     INT;
BEGIN
    -- Tuần tự hóa tuyệt đối các tiến trình apply/undo song song
    PERFORM pg_advisory_xact_lock(17102024, 1);
    LOCK TABLE public.hoi_dap_nguon IN SHARE ROW EXCLUSIVE MODE;

    -- Cấp phát run_id duy nhất cho lần chạy này (cấm tuyệt đối tái sử dụng run_id cũ)
    IF v_requested_run_id <> '' THEN
        v_run_id := v_requested_run_id::uuid;
    ELSE
        v_run_id := gen_random_uuid();
    END IF;

    IF EXISTS (SELECT 1 FROM audit_ops.audit_runs WHERE run_id = v_run_id) THEN
        RAISE EXCEPTION 'ABORT_DUPLICATE_RUN_ID: run_id % already exists in audit_ops.audit_runs; reuse is forbidden!', v_run_id;
    END IF;

    SELECT system_identifier INTO v_sys_id FROM pg_control_system();

    -- 1. Kiểm định schema thực của public.hoi_dap_nguon (7 cột, PK, 4 FK, 0 user trigger)
    SELECT COUNT(*) INTO v_col_count
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'hoi_dap_nguon'
      AND (
          (column_name = 'ma_lien_ket'     AND data_type = 'uuid'              AND is_nullable = 'NO')
       OR (column_name = 'qa_id'           AND data_type = 'uuid'              AND is_nullable = 'NO')
       OR (column_name = 'tai_lieu_id'     AND data_type = 'uuid'              AND is_nullable = 'YES')
       OR (column_name = 'phien_ban_id'    AND data_type = 'uuid'              AND is_nullable = 'YES')
       OR (column_name = 'doan_id'         AND data_type = 'uuid'              AND is_nullable = 'YES')
       OR (column_name = 'so_hieu_van_ban' AND data_type = 'character varying' AND is_nullable = 'YES')
       OR (column_name = 'ten_van_ban'     AND data_type = 'character varying' AND is_nullable = 'YES')
      );
    IF v_col_count <> 7 THEN
        RAISE EXCEPTION 'ABORT_SCHEMA_MISMATCH: Expected 7 verified columns on public.hoi_dap_nguon, matched %', v_col_count;
    END IF;

    SELECT EXISTS (
        SELECT 1 FROM pg_constraint c JOIN pg_class t ON c.conrelid = t.oid
        WHERE t.relname = 'hoi_dap_nguon' AND c.contype = 'p'
          AND pg_get_constraintdef(c.oid) = 'PRIMARY KEY (ma_lien_ket)'
    ) INTO v_pk_ok;
    IF NOT v_pk_ok THEN
        RAISE EXCEPTION 'ABORT_SCHEMA_PK: Missing PRIMARY KEY (ma_lien_ket) on public.hoi_dap_nguon';
    END IF;

    SELECT COUNT(*) INTO v_fk_count
    FROM pg_constraint c JOIN pg_class t ON c.conrelid = t.oid
    WHERE t.relname = 'hoi_dap_nguon' AND c.contype = 'f';
    IF v_fk_count <> 4 THEN
        RAISE EXCEPTION 'ABORT_SCHEMA_FK: Expected 4 FOREIGN KEY constraints on public.hoi_dap_nguon, found %', v_fk_count;
    END IF;

    SELECT COUNT(*) INTO v_tg_count
    FROM pg_trigger tg JOIN pg_class t ON tg.tgrelid = t.oid
    WHERE t.relname IN ('hoi_dap_nguon', 'kho_hoi_dap') AND NOT tg.tgisinternal;
    IF v_tg_count <> 0 THEN
        RAISE EXCEPTION 'ABORT_UNEXPECTED_TRIGGER: Found % user trigger(s) on hoi_dap_nguon/kho_hoi_dap', v_tg_count;
    END IF;

    -- 2. Kiểm tra Preconditions bất biến
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT'),
           MAX(thoi_gian_cap_nhat)
      INTO v_qa_total_before, v_qa_active_before, v_qa_hold_before, v_qa_max_upd_before
      FROM public.kho_hoi_dap;

    IF v_qa_total_before <> 150 OR v_qa_active_before <> 115 OR v_qa_hold_before <> 35 THEN
        RAISE EXCEPTION 'ABORT_QA_BASELINE: Expected 150 (115/35) in kho_hoi_dap, found % (% / %)',
            v_qa_total_before, v_qa_active_before, v_qa_hold_before;
    END IF;

    SELECT t.so_hieu, t.tieu_de, COUNT(d.ma_doan)
      INTO v_so_hieu_1710, v_ten_vb_1710, v_chunks_1710
      FROM public.tai_lieu t
      JOIN public.phien_ban_tai_lieu pb ON pb.tai_lieu_id = t.ma_tai_lieu
      JOIN public.doan_tai_lieu d ON d.phien_ban_id = pb.ma_phien_ban
     WHERE t.ma_tai_lieu = v_tl_1710
       AND pb.ma_phien_ban = v_pb_1710
       AND t.da_xoa = FALSE
       AND pb.trang_thai_hieu_luc = 'DA_XAC_MINH_HIEU_LUC'
     GROUP BY t.so_hieu, t.tieu_de;

    IF v_so_hieu_1710 IS DISTINCT FROM '1710/QĐ-ĐHCNGTVT' OR v_chunks_1710 <> 30 THEN
        RAISE EXCEPTION 'ABORT_DOC_1710: Invalid 1710/QD metadata or chunk count (so_hieu=%, chunks=%)',
            v_so_hieu_1710, v_chunks_1710;
    END IF;

    SELECT trang_thai_hieu_luc INTO v_stt91_status FROM public.kho_hoi_dap WHERE ma_qa = v_blocked_stt91;
    SELECT COUNT(*) INTO v_stt91_links FROM public.hoi_dap_nguon WHERE qa_id = v_blocked_stt91;
    IF v_stt91_status IS DISTINCT FROM 'CHO_RA_SOAT' OR v_stt91_links <> 0 THEN
        RAISE EXCEPTION 'ABORT_BLOCKED_STT91: STT 91 must remain CHO_RA_SOAT with 0 links (status=%, links=%)',
            v_stt91_status, v_stt91_links;
    END IF;

    SELECT COUNT(*) INTO v_msg_before   FROM public.tin_nhan;
    SELECT COUNT(*) INTO v_sess_before  FROM public.phien_hoi_thoai;
    SELECT COUNT(*) INTO v_cite_before  FROM public.trich_dan_tin_nhan;
    SELECT COUNT(*) INTO v_links_before FROM public.hoi_dap_nguon;

    -- 3. Khai báo 21 cặp (qa_id, doan_id) với ma_lien_ket sinh tất định riêng theo v_run_id
    CREATE TEMP TABLE tmp_phase1_verified_links (
        stt_json                INT NOT NULL,
        ma_lien_ket             UUID NOT NULL PRIMARY KEY,
        qa_id                   UUID NOT NULL,
        doan_id                 UUID NOT NULL,
        expected_page           INT NOT NULL,
        expected_q_snippet      TEXT NOT NULL,
        expected_a_snippet      TEXT NOT NULL,
        expected_chunk_snippet  TEXT NOT NULL,
        UNIQUE (qa_id, doan_id)
    ) ON COMMIT DROP;

    INSERT INTO tmp_phase1_verified_links (
        stt_json, ma_lien_ket, qa_id, doan_id, expected_page,
        expected_q_snippet, expected_a_snippet, expected_chunk_snippet
    )
    SELECT
        raw.stt_json,
        md5(v_run_id::text || ':' || raw.qa_id::text || ':' || raw.doan_id::text)::uuid,
        raw.qa_id::uuid,
        raw.doan_id::uuid,
        raw.expected_page,
        raw.expected_q_snippet,
        raw.expected_a_snippet,
        raw.expected_chunk_snippet
    FROM (VALUES
        (13,  'dea7c68a-59cc-402c-b180-36f26edb0257', 'f8f33fb0-2100-4e93-b6c4-40a997e0e7c1', 23, 'Các đợt xét tốt nghiệp', 'tối thiểu 4 đợt', 'tối thiểu 4 đợt'),
        (13,  'dea7c68a-59cc-402c-b180-36f26edb0257', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'Các đợt xét tốt nghiệp', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (70,  '3ad10334-d677-4a95-a584-c47db43eaf95', '0f812d74-4a47-43ee-baa6-1cab80729915', 24, 'Sau khi tốt nghiệp bao lâu', 'trong thời hạn 03 tháng', 'trong thời hạn 03 tháng'),
        (70,  '3ad10334-d677-4a95-a584-c47db43eaf95', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'Sau khi tốt nghiệp bao lâu', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (83,  'a8684a92-f6a6-4738-84dd-a1f173023e1b', 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6', 25, 'chuyển ngành học trong trường UTT', 'năm thứ nhất hoặc năm cuối khóa', 'chuyển sang học một chương trình'),
        (83,  'a8684a92-f6a6-4738-84dd-a1f173023e1b', 'b27b995a-4637-4919-9946-1df4e7b43fbc', 26, 'chuyển ngành học trong trường UTT', 'Trưởng phòng Đào tạo', 'trưởng phòng Đào tạo'),
        (83,  'a8684a92-f6a6-4738-84dd-a1f173023e1b', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'chuyển ngành học trong trường UTT', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (85,  '1bb98959-1553-49a2-a0fb-ce4c36a4d4fe', 'd9ba6cf2-2bc4-4ca6-b331-5aa2d9c05063', 27, 'học cùng lúc hai chương trình', 'chương trình thứ hai sớm nhất', 'chương trình thứ hai'),
        (85,  '1bb98959-1553-49a2-a0fb-ce4c36a4d4fe', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'học cùng lúc hai chương trình', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (96,  'ead23672-c7e4-4078-9924-6c39a6cf382a', '9272a128-bfc7-484b-8fcb-6ccec511e440', 15, 'Thang điểm đánh giá học phần', '8,0 đến 8,4', '8,0 đến 8,4'),
        (96,  'ead23672-c7e4-4078-9924-6c39a6cf382a', 'f37ce6ea-5764-446e-abb2-8e75e06c7263', 20, 'Thang điểm đánh giá học phần', 'Điều 10 Khoản 2', 'điểm chữ của học phần được quy đổi về điểm số'),
        (96,  'ead23672-c7e4-4078-9924-6c39a6cf382a', '64d8903f-b526-4e0d-bcd1-fbf56cb71bf6', 21, 'Thang điểm đánh giá học phần', '3,5', '3,5'),
        (96,  'ead23672-c7e4-4078-9924-6c39a6cf382a', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'Thang điểm đánh giá học phần', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (140, '5db03556-61e1-4eeb-b17d-a4ba2b620733', 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6', 25, 'xin nghỉ học tạm thời', 'tối thiểu 01 học kỳ tại Trường', 'tối thiểu 01 học kỳ'),
        (140, '5db03556-61e1-4eeb-b17d-a4ba2b620733', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'xin nghỉ học tạm thời', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (141, '4c2cf9a4-e070-44ad-b7f7-4109df926c25', 'f9c22986-62ed-4320-9307-a7e2b5ae04da', 19, 'học cải thiện điểm học phần', 'kế hoạch học tập chuẩn toàn khóa', 'học cải thiện'),
        (141, '4c2cf9a4-e070-44ad-b7f7-4109df926c25', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'học cải thiện điểm học phần', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (145, '199c133b-47c5-4396-b45b-5909fe80a916', 'cdf1ae66-7262-4f3f-823f-e83825baa119', 13, 'Điểm tổng hợp học phần', 'tối thiểu 02 điểm thành phần', '02 điểm thành'),
        (145, '199c133b-47c5-4396-b45b-5909fe80a916', '0fd6dcf6-8f45-4b1c-b818-2be7ba386e04', 14, 'Điểm tổng hợp học phần', '0,2*ĐCC', '0,2'),
        (145, '199c133b-47c5-4396-b45b-5909fe80a916', '9272a128-bfc7-484b-8fcb-6ccec511e440', 15, 'Điểm tổng hợp học phần', 'ĐKT >= 2,0', '2,0'),
        (145, '199c133b-47c5-4396-b45b-5909fe80a916', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'Điểm tổng hợp học phần', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau')
    ) AS raw(stt_json, qa_id, doan_id, expected_page, expected_q_snippet, expected_a_snippet, expected_chunk_snippet);

    IF EXISTS (SELECT 1 FROM tmp_phase1_verified_links WHERE qa_id = v_blocked_stt91) THEN
        RAISE EXCEPTION 'ABORT_SAFETY_STT91: Blocked STT 91 must never appear in Phase 1 link table!';
    END IF;

    SELECT COUNT(*) INTO v_verified_pairs
    FROM tmp_phase1_verified_links t
    JOIN public.kho_hoi_dap k ON k.ma_qa = t.qa_id
    JOIN public.doan_tai_lieu d ON d.ma_doan = t.doan_id
    JOIN public.phien_ban_tai_lieu pb ON pb.ma_phien_ban = d.phien_ban_id
    WHERE k.trang_thai_hieu_luc = 'CHO_RA_SOAT'
      AND regexp_replace(k.cau_hoi, '\s+', ' ', 'g') LIKE '%' || t.expected_q_snippet || '%'
      AND regexp_replace(k.cau_tra_loi, '\s+', ' ', 'g') LIKE '%' || t.expected_a_snippet || '%'
      AND pb.tai_lieu_id = v_tl_1710
      AND d.phien_ban_id = v_pb_1710
      AND d.so_trang = t.expected_page
      AND regexp_replace(d.noi_dung, '\s+', ' ', 'g') LIKE '%' || t.expected_chunk_snippet || '%';

    IF v_verified_pairs <> 21 THEN
        RAISE EXCEPTION 'ABORT_PAIR_VERIFICATION: Expected 21 verified pairs, matched only %', v_verified_pairs;
    END IF;

    SELECT COUNT(*) INTO v_pre_target_links
    FROM public.hoi_dap_nguon h
    WHERE h.qa_id IN (SELECT DISTINCT qa_id FROM tmp_phase1_verified_links);

    -- 4. Khởi tạo bản ghi run bất biến trước, sau đó chụp Before-Image gắn với run_id này (KHÔNG XÓA bất kỳ run_id cũ nào!)
    INSERT INTO audit_ops.audit_runs (
        run_id, plan_code, execution_mode, target_database, system_identifier,
        server_port, approval_ticket, pre_total_links, pre_target_qa_links,
        inserted_count, post_total_links
    )
    SELECT
        v_run_id, v_plan_code, v_exec_mode, current_database(), v_sys_id,
        inet_server_port(), NULL, v_links_before, v_pre_target_links,
        COUNT(*) FILTER (WHERE NOT EXISTS (
            SELECT 1 FROM public.hoi_dap_nguon h
            WHERE h.qa_id = t.qa_id AND h.doan_id = t.doan_id
              AND h.tai_lieu_id = v_tl_1710 AND h.phien_ban_id = v_pb_1710
        )),
        v_links_before + COUNT(*) FILTER (WHERE NOT EXISTS (
            SELECT 1 FROM public.hoi_dap_nguon h
            WHERE h.qa_id = t.qa_id AND h.doan_id = t.doan_id
              AND h.tai_lieu_id = v_tl_1710 AND h.phien_ban_id = v_pb_1710
        ))
    FROM tmp_phase1_verified_links t;

    INSERT INTO audit_ops.audit_before_image_qa (
        run_id, ma_qa, cau_hoi, cau_tra_loi, trang_thai_xac_minh,
        trang_thai_hieu_luc, pham_vi_truy_cap, la_thu_nghiem, thoi_gian_cap_nhat
    )
    SELECT v_run_id, k.ma_qa, k.cau_hoi, k.cau_tra_loi, k.trang_thai_xac_minh,
           k.trang_thai_hieu_luc, k.pham_vi_truy_cap, k.la_thu_nghiem, k.thoi_gian_cap_nhat
    FROM public.kho_hoi_dap k
    WHERE k.ma_qa IN (SELECT DISTINCT qa_id FROM tmp_phase1_verified_links);

    INSERT INTO audit_ops.audit_before_image_links (
        run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT v_run_id, h.ma_lien_ket, h.qa_id, h.tai_lieu_id, h.phien_ban_id,
           h.doan_id, h.so_hieu_van_ban, h.ten_van_ban
    FROM public.hoi_dap_nguon h
    WHERE h.qa_id IN (SELECT DISTINCT qa_id FROM tmp_phase1_verified_links);

    -- 5. INSERT đầy đủ 7 cột cho các cặp chưa tồn tại và ghi nhận đúng các dòng mới tạo vào audit_created_links
    WITH inserted_rows AS (
        INSERT INTO public.hoi_dap_nguon (
            ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
        )
        SELECT
            t.ma_lien_ket, t.qa_id, v_tl_1710, v_pb_1710, t.doan_id, v_so_hieu_1710, v_ten_vb_1710
        FROM tmp_phase1_verified_links t
        WHERE NOT EXISTS (
            SELECT 1 FROM public.hoi_dap_nguon h
            WHERE h.qa_id = t.qa_id
              AND h.doan_id = t.doan_id
              AND h.tai_lieu_id = v_tl_1710
              AND h.phien_ban_id = v_pb_1710
        )
        RETURNING ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    INSERT INTO audit_ops.audit_created_links (
        run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT
        v_run_id, i.ma_lien_ket, i.qa_id, i.tai_lieu_id, i.phien_ban_id, i.doan_id, i.so_hieu_van_ban, i.ten_van_ban
    FROM inserted_rows i;

    GET DIAGNOSTICS v_inserted = ROW_COUNT;

    -- 6. Kiểm tra Postconditions nghiêm ngặt
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT'),
           MAX(thoi_gian_cap_nhat)
      INTO v_qa_total_after, v_qa_active_after, v_qa_hold_after, v_qa_max_upd_after
      FROM public.kho_hoi_dap;

    IF v_qa_total_after <> 150 OR v_qa_active_after <> 115 OR v_qa_hold_after <> 35
       OR v_qa_max_upd_after IS DISTINCT FROM v_qa_max_upd_before THEN
        RAISE EXCEPTION 'ABORT_POST_QA_MUTATED: kho_hoi_dap was unexpectedly modified!';
    END IF;

    IF EXISTS (SELECT 1 FROM public.hoi_dap_nguon WHERE qa_id = v_blocked_stt91) THEN
        RAISE EXCEPTION 'ABORT_POST_STT91: Blocked STT 91 unexpectedly gained a source link!';
    END IF;

    SELECT COUNT(*) INTO v_target_1710_links
    FROM public.hoi_dap_nguon h
    JOIN tmp_phase1_verified_links t ON t.qa_id = h.qa_id AND t.doan_id = h.doan_id
    WHERE h.tai_lieu_id = v_tl_1710 AND h.phien_ban_id = v_pb_1710;

    SELECT COUNT(*) INTO v_null_col_rows
    FROM audit_ops.audit_created_links c
    JOIN public.hoi_dap_nguon h ON h.ma_lien_ket = c.ma_lien_ket
    WHERE c.run_id = v_run_id
      AND (
          h.tai_lieu_id IS NULL OR h.phien_ban_id IS NULL OR h.doan_id IS NULL
       OR h.so_hieu_van_ban IS NULL OR h.ten_van_ban IS NULL
      );

    SELECT COUNT(*) INTO v_links_after FROM public.hoi_dap_nguon;
    SELECT COUNT(*) INTO v_msg_after   FROM public.tin_nhan;
    SELECT COUNT(*) INTO v_sess_after  FROM public.phien_hoi_thoai;
    SELECT COUNT(*) INTO v_cite_after  FROM public.trich_dan_tin_nhan;

    IF v_target_1710_links <> 21
       OR v_null_col_rows <> 0
       OR v_links_after <> (v_links_before + v_inserted) THEN
        RAISE EXCEPTION 'ABORT_POST_LINKS: target_1710_links=%, null_cols=%, before=%, inserted=%, after=%',
            v_target_1710_links, v_null_col_rows, v_links_before, v_inserted, v_links_after;
    END IF;

    IF v_msg_after <> v_msg_before OR v_sess_after <> v_sess_before OR v_cite_after <> v_cite_before THEN
        RAISE EXCEPTION 'ABORT_POST_CHAT_TABLES_TOUCHED: msg=%->%, sess=%->%, cite=%->%',
            v_msg_before, v_msg_after, v_sess_before, v_sess_after, v_cite_before, v_cite_after;
    END IF;

    -- 7. Ghi sự kiện nối thêm (Append-Only) vào audit_events
    INSERT INTO audit_ops.audit_events (
        run_id, event_type, actor_user, affected_rows, total_links_after, note
    ) VALUES (
        v_run_id,
        CASE WHEN v_inserted > 0 THEN 'APPLY' ELSE 'APPLY_NOOP' END,
        current_user,
        v_inserted,
        v_links_after,
        format('Dry-run Phase 1 apply on %s (pre_target=%s, inserted=%s)', current_database(), v_pre_target_links, v_inserted)
    );

    RAISE NOTICE 'DRYRUN_APPLY_OK run_id=% db=%: inserted=% new row(s), total_hoi_dap_nguon=%, CHO_RA_SOAT=35, STT91_links=0.',
        v_run_id, current_database(), v_inserted, v_links_after;
END $phase1_apply$;

COMMIT;
