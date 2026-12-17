-- =============================================================================
-- TỆP: PHASE1-SQL-SCHEMA-VERIFIED.sql
-- DỰ ÁN: UTT AI Assistant
-- MỤC ĐÍCH: Gắn 21 liên kết nguồn nguyên tử (hoi_dap_nguon) cho 8 câu Q&A thuộc
--           Quyết định 1710/QĐ-ĐHCNGTVT đã chuẩn hóa nội dung trên Staging,
--           GIỮ NGUYÊN trạng thái CHO_RA_SOAT (35 câu) và CHẶN CỨNG STT 91.
-- TRẠNG THÁI: CHƯA CHẠY TRÊN STAGING THẬT (utt_ai_assistant_staging).
--             Đã kiểm thử thực tế trên CSDL khôi phục cô lập.
-- =============================================================================
--
-- HƯỚNG DẪN TÁCH BIỆT VÒNG ĐỜI CSDL NHÁP KHI CHẠY THỬ CÔ LẬP (KHÔNG GỘP CHUNG):
--   Lưu ý: Trên cụm PostgreSQL 16 cổng 5435 hiện tại, role superuser đăng nhập là
--   `utt_ung_dung` (không tồn tại role `postgres`); LC_COLLATE = 'C', LC_CTYPE = 'C'.
--
--   [BƯỚC ĐỘC LẬP A - TẠO CSDL NHÁP CÔ LẬP (chỉ chạy sau khi kiểm tra chưa tồn tại)]:
--     psql -h 127.0.0.1 -p 5435 -U utt_ung_dung -d postgres -v ON_ERROR_STOP=1 -c "
--       DO \$\$ BEGIN
--         IF EXISTS (SELECT 1 FROM pg_database WHERE datname = 'utt_staging_dryrun_20261206') THEN
--           RAISE EXCEPTION 'ABORT_CREATE: Scratch DB already exists!';
--         END IF;
--       END \$\$;
--     "
--     psql -h 127.0.0.1 -p 5435 -U utt_ung_dung -d postgres -v ON_ERROR_STOP=1 \
--       -c "CREATE DATABASE utt_staging_dryrun_20261206 OWNER utt_ung_dung TEMPLATE template0 ENCODING 'UTF8' LC_COLLATE 'C' LC_CTYPE 'C';"
--
--   [BƯỚC ĐỘC LẬP B - KHÔI PHỤC TỪ BẢN DUMP SANG CSDL NHÁP CÔ LẬP]:
--     pg_restore -h 127.0.0.1 -p 5435 -U utt_ung_dung -d utt_staging_dryrun_20261206 --exit-on-error <path_to_dump>
--
--   [BƯỚC ĐỘC LẬP C - DỌN DẸP CSDL NHÁP SAU KHI HOÀN TẤT THỬ NGHIỆM (CÓ CHỐT CHẶN TÊN & KẾT NỐI)]:
--     psql -h 127.0.0.1 -p 5435 -U utt_ung_dung -d postgres -v ON_ERROR_STOP=1 -c "
--       DO \$\$
--       DECLARE v_target TEXT := 'utt_staging_dryrun_20261206'; v_active INT;
--       BEGIN
--         IF v_target !~ '^utt_staging_dryrun_[0-9]{8}(_[0-9]{6})?$'
--            OR v_target IN ('utt_ai_assistant_staging', 'utt_ai_assistant', 'postgres', 'template0', 'template1') THEN
--           RAISE EXCEPTION 'ABORT_DROP_UNSAFE_NAME: Refusing to drop database %', v_target;
--         END IF;
--         SELECT COUNT(*) INTO v_active FROM pg_stat_activity WHERE datname = v_target AND pid <> pg_backend_pid();
--         IF v_active > 0 THEN
--           RAISE EXCEPTION 'ABORT_DROP_ACTIVE_SESSIONS: % active session(s) on %', v_active, v_target;
--         END IF;
--       END \$\$;
--     "
--     psql -h 127.0.0.1 -p 5435 -U utt_ung_dung -d postgres -v ON_ERROR_STOP=1 \
--       -c "DROP DATABASE utt_staging_dryrun_20261206;"
-- =============================================================================

BEGIN;

SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '15s';

-- 1. Khởi tạo schema kiểm toán tách biệt (không chạm các bảng ứng dụng ngoài hoi_dap_nguon)
CREATE SCHEMA IF NOT EXISTS audit_ops;

CREATE TABLE IF NOT EXISTS audit_ops.phase1_batch_runs (
    batch_id                VARCHAR(64) PRIMARY KEY,
    target_database         TEXT NOT NULL,
    applied_at              TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    undone_at               TIMESTAMPTZ NULL,
    status                  VARCHAR(20) NOT NULL CHECK (status IN ('APPLIED', 'UNDONE')),
    pre_total_links         INT NOT NULL,
    pre_target_qa_links     INT NOT NULL,
    inserted_links_count    INT NOT NULL,
    post_total_links        INT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_ops.phase1_before_image_qa (
    batch_id                VARCHAR(64) NOT NULL,
    ma_qa                   UUID NOT NULL,
    cau_hoi                 TEXT NOT NULL,
    cau_tra_loi             TEXT NOT NULL,
    trang_thai_xac_minh     VARCHAR NOT NULL,
    trang_thai_hieu_luc     VARCHAR NOT NULL,
    pham_vi_truy_cap        VARCHAR NOT NULL,
    la_thu_nghiem           BOOLEAN NOT NULL,
    thoi_gian_cap_nhat      TIMESTAMPTZ NOT NULL,
    captured_at             TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (batch_id, ma_qa)
);

CREATE TABLE IF NOT EXISTS audit_ops.phase1_before_image_links (
    batch_id                VARCHAR(64) NOT NULL,
    ma_lien_ket             UUID NOT NULL,
    qa_id                   UUID NOT NULL,
    tai_lieu_id             UUID NULL,
    phien_ban_id            UUID NULL,
    doan_id                 UUID NULL,
    so_hieu_van_ban         VARCHAR NULL,
    ten_van_ban             VARCHAR NULL,
    captured_at             TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (batch_id, ma_lien_ket)
);

CREATE TABLE IF NOT EXISTS audit_ops.phase1_created_links (
    batch_id                VARCHAR(64) NOT NULL,
    ma_lien_ket             UUID NOT NULL,
    qa_id                   UUID NOT NULL,
    tai_lieu_id             UUID NOT NULL,
    phien_ban_id            UUID NOT NULL,
    doan_id                 UUID NOT NULL,
    so_hieu_van_ban         VARCHAR NOT NULL,
    ten_van_ban             VARCHAR NOT NULL,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    undone_at               TIMESTAMPTZ NULL,
    PRIMARY KEY (batch_id, ma_lien_ket)
);

DO $$
DECLARE
    v_batch_id          CONSTANT VARCHAR(64) := 'PHASE1_1710_LINKS_V2';
    v_tl_1710           CONSTANT UUID := '437e269e-8acc-4cca-8973-aa1cdb9bf4d9';
    v_pb_1710           CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_blocked_stt91     CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';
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
    v_stt91_links       INT;
    v_stt91_status      VARCHAR;
    v_chunks_1710       INT;

    v_verified_pairs    INT;
    v_already_applied   BOOLEAN;
    v_pre_target_links  INT;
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
    -- 0. Chốt chặn tên CSDL hệ thống
    IF current_database() IN ('postgres', 'template0', 'template1') THEN
        RAISE EXCEPTION 'ABORT_UNSAFE_DB: Cannot execute on system database %', current_database();
    END IF;

    -- 1. Kiểm định schema thực tế của bảng public.hoi_dap_nguon (7 cột, PK, 4 FK, 0 Trigger)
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

    -- Khóa bảng hoi_dap_nguon ở chế độ SHARE ROW EXCLUSIVE để chống race condition do bảng chưa có UNIQUE(qa_id, doan_id)
    LOCK TABLE public.hoi_dap_nguon IN SHARE ROW EXCLUSIVE MODE;

    -- 2. Kiểm tra Preconditions trên dữ liệu nền và chụp số đếm bất biến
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

    SELECT COUNT(*) INTO v_msg_before  FROM public.tin_nhan;
    SELECT COUNT(*) INTO v_sess_before FROM public.phien_hoi_thoai;
    SELECT COUNT(*) INTO v_cite_before FROM public.trich_dan_tin_nhan;
    SELECT COUNT(*) INTO v_links_before FROM public.hoi_dap_nguon;

    -- 3. Khai báo chính xác 21 cặp (ma_lien_ket, qa_id, doan_id) đã đối soát câu hỏi + đáp án DB + đoạn PDF gốc
    --    Lưu ý: STT 96 gắn các trang [15, 20, 21, 1] (đã thay Trang 16 thừa bằng Trang 20 chứa tiêu đề Điều 10 Khoản 2).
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
    ) VALUES
        -- STT 13 (2 liên kết: Trang 23 - Điều 14 Khoản 1; Trang 1 - Điều 2 QĐ hiệu lực K75+)
        (13,  '6ff52fb8-c930-5400-b28f-5c3537096637', 'dea7c68a-59cc-402c-b180-36f26edb0257', 'f8f33fb0-2100-4e93-b6c4-40a997e0e7c1', 23,
              'Các đợt xét tốt nghiệp', 'tối thiểu 4 đợt', 'tối thiểu 4 đợt'),
        (13,  '5773515f-ae86-53a0-a38d-76ff19f241ba', 'dea7c68a-59cc-402c-b180-36f26edb0257', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,
              'Các đợt xét tốt nghiệp', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),

        -- STT 70 (2 liên kết: Trang 24 - Điều 14 Khoản 3; Trang 1 - Điều 2 QĐ hiệu lực K75+)
        (70,  'e2106e9d-cba4-5209-bd10-cf2450fc6356', '3ad10334-d677-4a95-a584-c47db43eaf95', '0f812d74-4a47-43ee-baa6-1cab80729915', 24,
              'Sau khi tốt nghiệp bao lâu', 'trong thời hạn 03 tháng', 'trong thời hạn 03 tháng'),
        (70,  '1a806fc6-6974-51a7-97d4-4b9cdf3e6824', '3ad10334-d677-4a95-a584-c47db43eaf95', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,
              'Sau khi tốt nghiệp bao lâu', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),

        -- STT 83 (3 liên kết: Trang 25 - Điều 16 Khoản 1a-c; Trang 26 - Điều 16 Khoản 1d & Khoản 4; Trang 1 - Điều 2 QĐ)
        (83,  '7249b025-a40d-5452-ae73-32782ade0858', 'a8684a92-f6a6-4738-84dd-a1f173023e1b', 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6', 25,
              'chuyển ngành học trong trường UTT', 'năm thứ nhất hoặc năm cuối khóa', 'chuyển sang học một chương trình'),
        (83,  '002b7395-0d6b-5a44-b789-f68a60d1d1c5', 'a8684a92-f6a6-4738-84dd-a1f173023e1b', 'b27b995a-4637-4919-9946-1df4e7b43fbc', 26,
              'chuyển ngành học trong trường UTT', 'Trưởng phòng Đào tạo', 'trưởng phòng Đào tạo'),
        (83,  '28b1f2ae-4dd4-533b-a430-96f9c1a68899', 'a8684a92-f6a6-4738-84dd-a1f173023e1b', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,
              'chuyển ngành học trong trường UTT', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),

        -- STT 85 (2 liên kết: Trang 27 - Điều 18 Khoản 2; Trang 1 - Điều 2 QĐ hiệu lực K75+)
        (85,  '7c701487-3138-541c-ba70-7598e979502b', '1bb98959-1553-49a2-a0fb-ce4c36a4d4fe', 'd9ba6cf2-2bc4-4ca6-b331-5aa2d9c05063', 27,
              'học cùng lúc hai chương trình', 'chương trình thứ hai sớm nhất', 'chương trình thứ hai'),
        (85,  'fca3fda4-89f7-55b5-b1ec-7fa2e9fb22a7', '1bb98959-1553-49a2-a0fb-ce4c36a4d4fe', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,
              'học cùng lúc hai chương trình', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),

        -- STT 96 (4 liên kết: Trang 15 - Điều 9.3.4 thang 10 & điểm P/F; Trang 20 - dẫn nhập Điều 10 Khoản 2; Trang 21 - bảng hệ 4; Trang 1 - Điều 2 QĐ)
        (96,  '5622b90e-a6e3-53ca-a8b1-899c6b78315f', 'ead23672-c7e4-4078-9924-6c39a6cf382a', '9272a128-bfc7-484b-8fcb-6ccec511e440', 15,
              'Thang điểm đánh giá học phần', '8,0 đến 8,4', '8,0 đến 8,4'),
        (96,  '3da49e57-aa2f-5a34-b305-1ba3337dcd77', 'ead23672-c7e4-4078-9924-6c39a6cf382a', 'f37ce6ea-5764-446e-abb2-8e75e06c7263', 20,
              'Thang điểm đánh giá học phần', 'Điều 10 Khoản 2', 'điểm chữ của học phần được quy đổi về điểm số'),
        (96,  'ae97473d-13e9-5acc-ab48-b7052e042f1f', 'ead23672-c7e4-4078-9924-6c39a6cf382a', '64d8903f-b526-4e0d-bcd1-fbf56cb71bf6', 21,
              'Thang điểm đánh giá học phần', '3,5', '3,5'),
        (96,  '99e6e3d1-575b-5856-8f74-ae6ac8cedebb', 'ead23672-c7e4-4078-9924-6c39a6cf382a', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,
              'Thang điểm đánh giá học phần', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),

        -- STT 140 (2 liên kết: Trang 25 - Điều 15 Khoản 1; Trang 1 - Điều 2 QĐ hiệu lực K75+)
        (140, '9b642ee4-07a9-53cc-b556-8ab3136f09e9', '5db03556-61e1-4eeb-b17d-a4ba2b620733', 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6', 25,
              'xin nghỉ học tạm thời', 'tối thiểu 01 học kỳ tại Trường', 'tối thiểu 01 học kỳ'),
        (140, 'a86c39bc-d721-5a38-8bda-ed7db678a782', '5db03556-61e1-4eeb-b17d-a4ba2b620733', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,
              'xin nghỉ học tạm thời', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),

        -- STT 141 (2 liên kết: Trang 19 - Điều 9 Khoản 3.6 & Khoản 5b; Trang 1 - Điều 2 QĐ hiệu lực K75+)
        (141, '45c43aa3-89bd-5a55-b2dc-34bbc789a4d9', '4c2cf9a4-e070-44ad-b7f7-4109df926c25', 'f9c22986-62ed-4320-9307-a7e2b5ae04da', 19,
              'học cải thiện điểm học phần', 'kế hoạch học tập chuẩn toàn khóa', 'học cải thiện'),
        (141, '048c3ed7-a2c1-536d-8703-931a56c72aea', '4c2cf9a4-e070-44ad-b7f7-4109df926c25', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,
              'học cải thiện điểm học phần', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),

        -- STT 145 (4 liên kết: Trang 13 - Điều 9 Khoản 1; Trang 14 - Điều 9 Khoản 3.1 & 3.2; Trang 15 - ĐKT doanh nghiệp & ĐKT >= 2,0; Trang 1 - Điều 2 QĐ)
        (145, 'ff70c6fc-ba51-5d93-9c13-c19896c38981', '199c133b-47c5-4396-b45b-5909fe80a916', 'cdf1ae66-7262-4f3f-823f-e83825baa119', 13,
              'Điểm tổng hợp học phần', 'tối thiểu 02 điểm thành phần', '02 điểm thành'),
        (145, '834ba658-aba8-534f-9b59-fcf4ad64f033', '199c133b-47c5-4396-b45b-5909fe80a916', '0fd6dcf6-8f45-4b1c-b818-2be7ba386e04', 14,
              'Điểm tổng hợp học phần', '0,2*ĐCC', '0,2'),
        (145, 'd4b064d8-893a-5f9c-a024-845003e9e3db', '199c133b-47c5-4396-b45b-5909fe80a916', '9272a128-bfc7-484b-8fcb-6ccec511e440', 15,
              'Điểm tổng hợp học phần', 'ĐKT >= 2,0', '2,0'),
        (145, '6c8f0027-309f-5b32-b491-a083946858d7', '199c133b-47c5-4396-b45b-5909fe80a916', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,
              'Điểm tổng hợp học phần', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau');

    IF EXISTS (SELECT 1 FROM tmp_phase1_verified_links WHERE qa_id = v_blocked_stt91) THEN
        RAISE EXCEPTION 'ABORT_SAFETY_STT91: Blocked STT 91 must never appear in Phase 1 link table!';
    END IF;

    -- Đối soát đồng thời ma_qa, trạng thái CHO_RA_SOAT, câu hỏi, đáp án DB, tai_lieu_id, phien_ban_id, trang PDF và nội dung đoạn nguồn
    -- (Dùng khớp chính xác hoa-thường chuẩn Unicode tiếng Việt, tương thích LC_CTYPE = 'C' trên PostgreSQL Windows)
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
        RAISE EXCEPTION 'ABORT_PAIR_VERIFICATION: Expected 21 verified pairs, matched only % (auto-locking inconsistent rows)',
            v_verified_pairs;
    END IF;

    -- 4. Chụp Before-Image bất biến (chỉ chụp trước lần áp dụng đầu tiên của batch hoặc sau khi đã UNDONE hoàn toàn)
    SELECT EXISTS (
        SELECT 1 FROM audit_ops.phase1_batch_runs WHERE batch_id = v_batch_id AND status = 'APPLIED'
    ) INTO v_already_applied;

    IF NOT v_already_applied THEN
        -- Nếu batch từng chạy và đã UNDONE trước đó, dọn lịch sử cũ của cùng mã batch trước khi ghi chu kỳ mới
        DELETE FROM audit_ops.phase1_before_image_qa    WHERE batch_id = v_batch_id;
        DELETE FROM audit_ops.phase1_before_image_links WHERE batch_id = v_batch_id;
        DELETE FROM audit_ops.phase1_created_links      WHERE batch_id = v_batch_id;
        DELETE FROM audit_ops.phase1_batch_runs         WHERE batch_id = v_batch_id;

        INSERT INTO audit_ops.phase1_before_image_qa (
            batch_id, ma_qa, cau_hoi, cau_tra_loi, trang_thai_xac_minh,
            trang_thai_hieu_luc, pham_vi_truy_cap, la_thu_nghiem, thoi_gian_cap_nhat
        )
        SELECT v_batch_id, k.ma_qa, k.cau_hoi, k.cau_tra_loi, k.trang_thai_xac_minh,
               k.trang_thai_hieu_luc, k.pham_vi_truy_cap, k.la_thu_nghiem, k.thoi_gian_cap_nhat
        FROM public.kho_hoi_dap k
        WHERE k.ma_qa IN (SELECT DISTINCT qa_id FROM tmp_phase1_verified_links);

        INSERT INTO audit_ops.phase1_before_image_links (
            batch_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
        )
        SELECT v_batch_id, h.ma_lien_ket, h.qa_id, h.tai_lieu_id, h.phien_ban_id,
               h.doan_id, h.so_hieu_van_ban, h.ten_van_ban
        FROM public.hoi_dap_nguon h
        WHERE h.qa_id IN (SELECT DISTINCT qa_id FROM tmp_phase1_verified_links);

        SELECT COUNT(*) INTO v_pre_target_links
        FROM audit_ops.phase1_before_image_links WHERE batch_id = v_batch_id;
    ELSE
        SELECT pre_target_qa_links INTO v_pre_target_links
        FROM audit_ops.phase1_batch_runs WHERE batch_id = v_batch_id;
    END IF;

    -- Bảo vệ chống xung đột ma_lien_ket với bất kỳ liên kết nào đã tồn tại từ trước batch
    IF EXISTS (
        SELECT 1
        FROM tmp_phase1_verified_links t
        JOIN public.hoi_dap_nguon h ON h.ma_lien_ket = t.ma_lien_ket
        WHERE NOT (h.qa_id = t.qa_id AND h.doan_id = t.doan_id AND h.tai_lieu_id = v_tl_1710 AND h.phien_ban_id = v_pb_1710)
    ) THEN
        RAISE EXCEPTION 'ABORT_PK_COLLISION: Deterministic ma_lien_ket collides with an unrelated existing row!';
    END IF;

    -- 5. Thực thi INSERT đầy đủ cả 7 cột vào public.hoi_dap_nguon và ghi chính xác các dòng mới vào phase1_created_links
    WITH inserted_rows AS (
        INSERT INTO public.hoi_dap_nguon (
            ma_lien_ket,
            qa_id,
            tai_lieu_id,
            phien_ban_id,
            doan_id,
            so_hieu_van_ban,
            ten_van_ban
        )
        SELECT
            t.ma_lien_ket,
            t.qa_id,
            v_tl_1710,
            v_pb_1710,
            t.doan_id,
            v_so_hieu_1710,
            v_ten_vb_1710
        FROM tmp_phase1_verified_links t
        WHERE NOT EXISTS (
            SELECT 1
            FROM public.hoi_dap_nguon h
            WHERE h.qa_id = t.qa_id
              AND h.doan_id = t.doan_id
              AND h.tai_lieu_id = v_tl_1710
              AND h.phien_ban_id = v_pb_1710
        )
        RETURNING ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    INSERT INTO audit_ops.phase1_created_links (
        batch_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT
        v_batch_id, i.ma_lien_ket, i.qa_id, i.tai_lieu_id, i.phien_ban_id, i.doan_id, i.so_hieu_van_ban, i.ten_van_ban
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
    WHERE h.tai_lieu_id = v_tl_1710
      AND h.phien_ban_id = v_pb_1710;

    SELECT COUNT(*) INTO v_null_col_rows
    FROM audit_ops.phase1_created_links c
    JOIN public.hoi_dap_nguon h ON h.ma_lien_ket = c.ma_lien_ket
    WHERE c.batch_id = v_batch_id
      AND c.undone_at IS NULL
      AND (
          h.tai_lieu_id IS NULL
       OR h.phien_ban_id IS NULL
       OR h.doan_id IS NULL
       OR h.so_hieu_van_ban IS NULL
       OR h.ten_van_ban IS NULL
      );

    SELECT COUNT(*) INTO v_links_after FROM public.hoi_dap_nguon;
    SELECT COUNT(*) INTO v_msg_after   FROM public.tin_nhan;
    SELECT COUNT(*) INTO v_sess_after  FROM public.phien_hoi_thoai;
    SELECT COUNT(*) INTO v_cite_after  FROM public.trich_dan_tin_nhan;

    IF v_target_1710_links <> 21
       OR v_null_col_rows <> 0
       OR v_links_after <> (v_links_before + v_inserted)
       OR (NOT v_already_applied AND v_inserted > 21)
       OR (v_already_applied AND v_inserted <> 0) THEN
        RAISE EXCEPTION 'ABORT_POST_LINKS: target_1710_links=%, null_cols=%, before=%, inserted=%, after=%',
            v_target_1710_links, v_null_col_rows, v_links_before, v_inserted, v_links_after;
    END IF;

    IF v_msg_after <> v_msg_before OR v_sess_after <> v_sess_before OR v_cite_after <> v_cite_before THEN
        RAISE EXCEPTION 'ABORT_POST_CHAT_TABLES_TOUCHED: msg=%->%, sess=%->%, cite=%->%',
            v_msg_before, v_msg_after, v_sess_before, v_sess_after, v_cite_before, v_cite_after;
    END IF;

    IF NOT v_already_applied THEN
        INSERT INTO audit_ops.phase1_batch_runs (
            batch_id, target_database, status,
            pre_total_links, pre_target_qa_links, inserted_links_count, post_total_links
        ) VALUES (
            v_batch_id, current_database(), 'APPLIED',
            v_links_before, v_pre_target_links, v_inserted, v_links_after
        );
    END IF;

    RAISE NOTICE 'PHASE1_APPLY_OK on db=%: inserted=% new row(s), total_hoi_dap_nguon=%, CHO_RA_SOAT=% (preserved), STT91_links=0.',
        current_database(), v_inserted, v_links_after, v_qa_hold_after;
END $$;

COMMIT;
