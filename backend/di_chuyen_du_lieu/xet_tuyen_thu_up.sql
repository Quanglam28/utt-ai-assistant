BEGIN;

CREATE TABLE IF NOT EXISTS public.ho_so_tuyen_sinh (
    id BIGSERIAL PRIMARY KEY,
    ma_ho_so VARCHAR(32) UNIQUE NOT NULL CHECK (ma_ho_so ~ '^HS-UTT-[0-9]{4}-[A-Z0-9]{4}$'),
    phien_chat_id VARCHAR(128),
    ho_ten VARCHAR(150) NOT NULL,
    so_dien_thoai VARCHAR(30) NOT NULL,
    email VARCHAR(150),
    phuong_thuc VARCHAR(64) NOT NULL,
    to_hop_mon VARCHAR(32),
    bang_diem_json JSONB NOT NULL CHECK (jsonb_typeof(bang_diem_json) = 'object'),
    khu_vuc_uu_tien VARCHAR(16) NOT NULL DEFAULT 'KV3',
    doi_tuong_uu_tien VARCHAR(16) NOT NULL DEFAULT 'KHONG',
    diem_goc NUMERIC(6,2) NOT NULL,
    diem_uu_tien NUMERIC(6,2) NOT NULL DEFAULT 0,
    tong_diem NUMERIC(6,2) NOT NULL,
    nhom_nganh_quan_tam VARCHAR(150),
    ket_qua_goi_y_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    ten_tep_minh_chung VARCHAR(255) UNIQUE,
    loai_tep_minh_chung VARCHAR(64),
    ocr_tom_tat_json JSONB,
    dong_y_lien_he BOOLEAN NOT NULL DEFAULT TRUE CHECK (dong_y_lien_he),
    trang_thai VARCHAR(32) NOT NULL DEFAULT 'MOI_GUI'
        CHECK (trang_thai IN ('MOI_GUI','DANG_RA_SOAT','DU_DIEU_KIEN_SO_BO','CAN_BO_SUNG','DA_TU_VAN')),
    ghi_chu_can_bo TEXT,
    can_bo_phu_trach VARCHAR(120),
    tao_luc TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    cap_nhat_luc TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK ((ten_tep_minh_chung IS NULL AND loai_tep_minh_chung IS NULL) OR
        (ten_tep_minh_chung IS NOT NULL AND ten_tep_minh_chung ~ '^[0-9a-f]{32}\.(jpg|png|webp)$'
        AND loai_tep_minh_chung IS NOT NULL AND loai_tep_minh_chung IN ('image/jpeg','image/png','image/webp')))
);

CREATE TABLE IF NOT EXISTS public.lich_su_ho_so_tuyen_sinh (
    id BIGSERIAL PRIMARY KEY,
    ho_so_id BIGINT NOT NULL REFERENCES public.ho_so_tuyen_sinh(id) ON DELETE CASCADE,
    trang_thai_cu VARCHAR(32),
    trang_thai_moi VARCHAR(32) NOT NULL,
    ghi_chu TEXT,
    nguoi_thuc_hien VARCHAR(120) NOT NULL,
    thoi_gian TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- UNIQUE đã tạo chỉ mục cho ma_ho_so.
CREATE INDEX IF NOT EXISTS hs_ts_trang_thai ON public.ho_so_tuyen_sinh(trang_thai, tao_luc DESC);
CREATE INDEX IF NOT EXISTS hs_ts_phuong_thuc ON public.ho_so_tuyen_sinh(phuong_thuc);
CREATE INDEX IF NOT EXISTS hs_ts_lich_su ON public.lich_su_ho_so_tuyen_sinh(ho_so_id, id);
REVOKE ALL ON public.ho_so_tuyen_sinh, public.lich_su_ho_so_tuyen_sinh FROM PUBLIC;
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_app_runtime') THEN
        GRANT SELECT, INSERT ON public.ho_so_tuyen_sinh, public.lich_su_ho_so_tuyen_sinh TO utt_app_runtime;
        GRANT UPDATE(trang_thai, ghi_chu_can_bo, can_bo_phu_trach, cap_nhat_luc)
            ON public.ho_so_tuyen_sinh TO utt_app_runtime;
        GRANT USAGE ON SEQUENCE public.ho_so_tuyen_sinh_id_seq, public.lich_su_ho_so_tuyen_sinh_id_seq TO utt_app_runtime;
    END IF;
END $$;

COMMIT;
