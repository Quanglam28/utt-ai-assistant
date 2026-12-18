BEGIN;
DO $$
BEGIN
    IF current_database() !~ '^utt_d7_(test|dev)(_[a-z0-9_]+)?$'
       OR inet_server_port() IN (5432,5433,5435,5438)
       OR inet_server_port() IS NULL THEN
        RAISE EXCEPTION 'D7 requires a separate utt_d7_test or utt_d7_dev database';
    END IF;
END $$;
SET LOCAL search_path = pg_catalog, public;

-- Chỉ tháo bản thử khi đã lưu dữ liệu cần giữ. Không dùng CASCADE.
DROP TABLE public.lich_su_duyet_hoi_dap;
DROP TABLE public.de_xuat_hoi_dap_nguon;
DROP TABLE public.de_xuat_hoi_dap;
COMMIT;
