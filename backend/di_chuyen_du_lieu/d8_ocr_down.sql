BEGIN;
DO $$
BEGIN
 IF current_database() !~ '^utt_d[78]_(dev|test)(_[a-z0-9_]+)?$'
    OR inet_server_port() IS NULL OR inet_server_port() IN (5432,5433,5435,5438,55464)
 THEN RAISE EXCEPTION 'OCR requires a separate D8 DEV/test cluster'; END IF;
END $$;
SET LOCAL search_path = pg_catalog;

-- Dừng an toàn nếu còn tác vụ hoặc bản nháp chưa tương thích ràng buộc cũ.
DO $$ BEGIN
 IF EXISTS(SELECT 1 FROM d8.tac_vu_ocr WHERE trang_thai='DANG_OCR')
 THEN RAISE EXCEPTION 'OCR still running'; END IF;
END $$;
ALTER TABLE d8.tac_vu_xu_ly DROP CONSTRAINT d8_ocr_doan,
 ADD CONSTRAINT tac_vu_xu_ly_tong_so_doan_check CHECK(tong_so_doan>0);
DROP FUNCTION d8.chia_lai_ocr(uuid,integer,boolean);
DROP TABLE d8.tac_vu_ocr;
DROP TRIGGER bao_ve_ocr ON d8.trang;
DROP FUNCTION d8.bao_ve_ocr();
ALTER TABLE d8.trang DROP CONSTRAINT d8_ocr_state,
 DROP COLUMN nguon_trich_xuat, DROP COLUMN trang_thai_ocr,
 DROP COLUMN van_ban_ocr_tho, DROP COLUMN van_ban_hieu_dinh,
 DROP COLUMN diem_tin_cay_ocr, DROP COLUMN canh_bao_thuc_the,
 DROP COLUMN lech_so_hieu, DROP COLUMN loi_ocr,
 DROP COLUMN nguoi_soat_ocr_id, DROP COLUMN thoi_gian_soat_ocr;
COMMIT;
