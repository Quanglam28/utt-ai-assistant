BEGIN;
DO $$
BEGIN
 IF current_database() !~ '^utt_d[78]_(dev|test)(_[a-z0-9_]+)?$'
    OR inet_server_port() IS NULL OR inet_server_port() IN (5432,5433,5435,5438,55464)
 THEN RAISE EXCEPTION 'D8 requires a separate DEV/test cluster'; END IF;
END $$;
SET LOCAL search_path = pg_catalog;

-- Không CASCADE sang đối tượng ngoài phạm vi D8.
DROP TABLE d8.lich_su_thao_tac, d8.dot_phat_hanh, d8.tac_dong_qa, d8.nguon_qa,
 d8.trich_dan_tin_nhan, d8.tac_vu_xu_ly, d8.quan_he_tai_lieu, d8.phan_loai,
 d8.pham_vi_ap_dung, d8.doan, d8.trang, d8.tep, d8.phien_ban, d8.tai_lieu;
DROP FUNCTION d8.khoa_noi_dung(), d8.kiem_tra_quan_he();
DROP SCHEMA d8;
COMMIT;
