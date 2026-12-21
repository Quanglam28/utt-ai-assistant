BEGIN;
DO $$
BEGIN
    IF current_setting('app.allow_cloud_prod', true) IS DISTINCT FROM 'on' AND NOT (
        current_database() = 'utt_ai_assistant_staging'
        AND inet_server_port() = 5435
        AND current_setting('app.allow_staging_5435', true) = 'on'
    ) AND (
        current_database() !~ '^utt_d7_(test|dev)(_[a-z0-9_]+)?$'
        OR inet_server_port() IN (5432,5433,5435,5438)
        OR inet_server_port() IS NULL
    ) THEN
        RAISE EXCEPTION 'D7 requires a separate utt_d7_test or utt_d7_dev database';
    END IF;
END $$;
SET LOCAL search_path = pg_catalog, public;

CREATE TABLE public.de_xuat_hoi_dap (
    ma_de_xuat uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    phien_ho_tro_id uuid NOT NULL REFERENCES public.phien_ho_tro_truc_tiep(ma_phien_ho_tro),
    tin_nhan_hoi_id uuid NOT NULL REFERENCES public.tin_nhan_ho_tro(ma_tin_nhan),
    tin_nhan_tra_loi_id uuid NOT NULL REFERENCES public.tin_nhan_ho_tro(ma_tin_nhan),
    nguoi_de_xuat_id uuid NOT NULL REFERENCES public.nguoi_dung(ma_nguoi_dung),
    cau_hoi_chuan text NOT NULL CHECK (length(trim(cau_hoi_chuan)) > 0),
    cau_tra_loi_chuan text NOT NULL CHECK (length(trim(cau_tra_loi_chuan)) > 0),
    loai_kien_thuc text NOT NULL CHECK (loai_kien_thuc IN ('QUY_CHE','HUONG_DAN_NGHIEP_VU')),
    doi_tuong text NOT NULL,
    pham_vi_ap_dung jsonb NOT NULL CHECK (jsonb_typeof(pham_vi_ap_dung)='object'),
    trang_thai text NOT NULL DEFAULT 'CHO_RA_SOAT' CHECK (trang_thai IN
        ('CHO_RA_SOAT','YEU_CAU_CHINH_SUA','TU_CHOI','DA_XUAT_BAN','HET_HAN','DA_THU_HOI')),
    nguoi_duyet_id uuid REFERENCES public.nguoi_dung(ma_nguoi_dung),
    ly_do_xu_ly text,
    ma_bam_noi_dung char(64) NOT NULL,
    phien_ban integer NOT NULL DEFAULT 1 CHECK (phien_ban>0),
    thoi_gian_tao timestamptz NOT NULL DEFAULT now(),
    thoi_gian_cap_nhat timestamptz NOT NULL DEFAULT now(),
    ngay_het_han timestamptz,
    thoi_diem_xuat_ban timestamptz,
    so_lan_su_dung integer NOT NULL DEFAULT 0 CHECK (so_lan_su_dung>=0),
    so_lan_bao_sai integer NOT NULL DEFAULT 0 CHECK (so_lan_bao_sai>=0),
    CHECK (tin_nhan_hoi_id <> tin_nhan_tra_loi_id),
    CHECK (nguoi_duyet_id IS NULL OR nguoi_duyet_id <> nguoi_de_xuat_id),
    CHECK (trang_thai <> 'DA_XUAT_BAN' OR (nguoi_duyet_id IS NOT NULL AND thoi_diem_xuat_ban IS NOT NULL
        AND (loai_kien_thuc <> 'HUONG_DAN_NGHIEP_VU' OR ngay_het_han IS NOT NULL)
        AND (ngay_het_han IS NULL OR ngay_het_han > thoi_diem_xuat_ban)))
);
CREATE UNIQUE INDEX d7_tin_chua_tu_choi ON public.de_xuat_hoi_dap(tin_nhan_tra_loi_id)
    WHERE trang_thai <> 'TU_CHOI';
CREATE INDEX d7_hang_doi ON public.de_xuat_hoi_dap(trang_thai,ngay_het_han);
CREATE UNIQUE INDEX d7_cau_hoi_hieu_luc ON public.de_xuat_hoi_dap
    (lower(trim(cau_hoi_chuan)), doi_tuong, pham_vi_ap_dung)
    WHERE trang_thai='DA_XUAT_BAN';

CREATE TABLE public.de_xuat_hoi_dap_nguon (
    ma_lien_ket uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    de_xuat_id uuid NOT NULL REFERENCES public.de_xuat_hoi_dap(ma_de_xuat),
    tai_lieu_id uuid NOT NULL REFERENCES public.tai_lieu(ma_tai_lieu),
    phien_ban_id uuid NOT NULL REFERENCES public.phien_ban_tai_lieu(ma_phien_ban),
    doan_id uuid NOT NULL REFERENCES public.doan_tai_lieu(ma_doan),
    dieu_khoan text,
    so_trang integer,
    thu_tu_uu_tien integer NOT NULL CHECK (thu_tu_uu_tien>0),
    UNIQUE(de_xuat_id,doan_id)
);

CREATE TABLE public.lich_su_duyet_hoi_dap (
    ma_lich_su uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    de_xuat_id uuid NOT NULL REFERENCES public.de_xuat_hoi_dap(ma_de_xuat),
    nguoi_thuc_hien_id uuid REFERENCES public.nguoi_dung(ma_nguoi_dung),
    hanh_dong text NOT NULL CHECK (hanh_dong IN ('DE_XUAT','CHINH_SUA','GUI_LAI','YEU_CAU_SUA',
        'DUYET_XUAT_BAN','TU_CHOI','THU_HOI','TU_DONG_HET_HAN','SINH_VIEN_BAO_SAI')),
    trang_thai_cu text,
    trang_thai_moi text NOT NULL,
    ma_bam_noi_dung char(64) NOT NULL,
    ghi_chu text,
    thoi_gian timestamptz NOT NULL DEFAULT clock_timestamp(),
    run_id uuid,
    ma_bam_phan_hoi char(64) UNIQUE
);
CREATE INDEX d7_lich_su ON public.lich_su_duyet_hoi_dap(de_xuat_id,thoi_gian);
REVOKE ALL ON public.de_xuat_hoi_dap, public.de_xuat_hoi_dap_nguon, public.lich_su_duyet_hoi_dap FROM PUBLIC;
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_app_runtime') THEN
        REVOKE ALL ON public.de_xuat_hoi_dap, public.de_xuat_hoi_dap_nguon, public.lich_su_duyet_hoi_dap FROM utt_app_runtime;
        GRANT SELECT, INSERT, UPDATE ON public.de_xuat_hoi_dap TO utt_app_runtime;
        GRANT SELECT, INSERT, DELETE ON public.de_xuat_hoi_dap_nguon TO utt_app_runtime;
        GRANT SELECT, INSERT ON public.lich_su_duyet_hoi_dap TO utt_app_runtime;
    END IF;
END $$;
COMMIT;
