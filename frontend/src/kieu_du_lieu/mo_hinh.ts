// Kiểu dữ liệu TypeScript tiếng Việt không dấu cho Frontend UTT AI Assistant
// Bổ sung hỗ trợ Cá nhân hóa theo đối tượng và chủ đề (STEP 4.6)

export interface DoiTuongDto {
  ma_doi_tuong: string;
  ten_doi_tuong: string;
  mo_ta?: string;
  thu_tu_hien_thi: number;
}

export interface ChuDeDto {
  ma_chu_de: string;
  ten_chu_de: string;
  mo_ta?: string;
  thu_tu_hien_thi: number;
}

export interface ThongKeDoiTuongDto {
  ma_doi_tuong: string;
  ten_doi_tuong: string;
  so_luong_tai_lieu: number;
  so_luong_da_xac_minh: number;
  canh_bao_thieu_du_lieu: boolean;
}

export interface ThongTinTrichDanDto {
  ma_trich_dan: string;
  ma_doan?: string | null;
  ten_tai_lieu: string;
  so_hieu_tai_lieu: string;
  nhan_phien_ban: string;
  so_trang?: number | null;
  doan_trich_yeu: string;
  diem_tin_cay: number;
  thu_tu_uu_tien: number;
  da_xac_minh_tep_goc?: boolean;
  nhan_xac_minh_nguon?: string;
}

export interface TinNhanDto {
  ma_tin_nhan: string;
  vai_tro: 'nguoi_dung' | 'tro_ly';
  noi_dung: string;
  doi_tuong_nguoi_dung?: string;
  co_trang_thai?: string;
  danh_sach_trich_dan?: ThongTinTrichDanDto[];
  thoi_gian_xu_ly_ms?: number;
  thoi_gian_tao: string;
}

export interface TaiLieuDto {
  ma_tai_lieu: string;
  tieu_de: string;
  so_hieu: string;
  don_vi_ban_hanh: string;
  pham_vi_ap_dung?: string;
  url_nguon?: string;
  ngay_thu_thap?: string;
  la_thu_nghiem?: boolean;
  pham_vi_truy_cap?: string;
  danh_sach_doi_tuong?: string[];
  danh_sach_chu_de?: string[];
  da_xoa: boolean;
  thoi_gian_tao: string;
  so_luong_phien_ban: number;
  nhan_phien_ban_moi_nhat?: string;
  ma_phien_ban_moi_nhat?: string;
  trang_thai_hieu_luc?: string;
  trang_thai_xu_ly?: string;
  nguoi_xac_minh?: string;
  tong_so_trang?: number;
  tong_so_doan?: number;
}

export interface PhanHoiTaiLenDto {
  thanh_cong: boolean;
  ma_tai_lieu: string;
  ma_phien_ban: string;
  tieu_de: string;
  so_hieu: string;
  ten_tep: string;
  loai_tep: string;
  tong_so_trang: number;
  tong_so_doan: number;
  trang_thai_hieu_luc: string;
  trang_thai_xu_ly: string;
  la_thu_nghiem?: boolean;
  thong_bao: string;
}

export interface ThongTinTrangXemTruocDto {
  ma_trang: string;
  so_trang: number;
  do_dai_ky_tu: number;
  canh_bao_scan: boolean;
  van_ban_trich_yeu: string;
}

export interface ThongTinDoanXemTruocDto {
  ma_doan: string;
  thu_tu_doan: number;
  so_trang?: number | null;
  duong_dan_tieu_de?: string | null;
  noi_dung: string;
  so_luong_token: number;
}

export interface PhanHoiXemTruocTaiLieuDto {
  ma_tai_lieu: string;
  tieu_de: string;
  so_hieu: string;
  don_vi_ban_hanh: string;
  url_nguon?: string | null;
  ngay_thu_thap?: string | null;
  la_thu_nghiem: boolean;
  nhan_phien_ban: string;
  ma_phien_ban?: string | null;
  trang_thai_hieu_luc: string;
  nguoi_xac_minh?: string | null;
  tong_so_trang: number;
  tong_so_doan: number;
  danh_sach_trang: ThongTinTrangXemTruocDto[];
  danh_sach_doan: ThongTinDoanXemTruocDto[];
}

export interface PhanHoiDangNhapDto {
  ma_truy_cap: string;
  loai_token: string;
  ten_dang_nhap: string;
  ho_va_ten: string;
  danh_sach_vai_tro: string[];
  thoi_gian_het_han_phut: number;
}

export interface TrangThaiCanBoDto {
  so_can_bo_online: number;
  co_can_bo_truc_tuyen: boolean;
  thong_bao: string;
}

export interface TinNhanLiveChatDto {
  ma_tin_nhan: string;
  phien_ho_tro_id: string;
  client_msg_id?: string | null;
  nguoi_gui_loai: 'NGUOI_DUNG' | 'CAN_BO' | 'HE_THONG' | 'TRO_LY_AI' | string;
  ten_nguoi_gui: string;
  noi_dung: string;
  thoi_gian_gui: string;
}

export interface PhienLiveChatDto {
  ma_phien_ho_tro: string;
  ma_hien_thi: string;
  ten_nguoi_yeu_cau?: string | null;
  doi_tuong: string;
  chu_de_ho_tro?: string | null;
  trang_thai: 'CHO_TIEP_NHAN' | 'DANG_TU_VAN' | 'DA_KET_THUC' | string;
  can_bo_phu_trach_id?: string | null;
  ten_can_bo_phu_trach?: string | null;
  nguoi_dong_phien?: string | null;
  thoi_gian_tao: string;
  thoi_gian_tiep_nhan?: string | null;
  thoi_gian_ket_thuc?: string | null;
  thoi_gian_cap_nhat: string;
}

export interface TicketHoTroDto {
  ma_ticket: string;
  ma_ticket_hien_thi: string;
  phien_ho_tro_id?: string | null;
  tieu_de: string;
  mo_ta?: string | null;
  trang_thai: 'MOI' | 'DANG_XU_LY' | 'DA_GIAI_QUYET' | 'DA_DONG' | string;
  muc_do_uu_tien: 'THAP' | 'TRUNG_BINH' | 'CAO' | string;
  can_bo_phu_trach_id?: string | null;
  ten_can_bo_phu_trach?: string | null;
  ghi_chu_noi_bo?: string | null;
  thoi_gian_tao: string;
  thoi_gian_cap_nhat: string;
}

export interface PhanHoiTaoPhienLiveChatDto {
  phien: PhienLiveChatDto;
  session_token: string;
  ticket?: TicketHoTroDto | null;
  co_can_bo_truc_tuyen: boolean;
  so_can_bo_online: number;
}

export interface PhanHoiChiTietPhienLiveChatDto {
  phien: PhienLiveChatDto;
  tin_nhan: TinNhanLiveChatDto[];
  ticket?: TicketHoTroDto | null;
}

export interface PhanHoiTongQuanLiveChatDto {
  cho_tiep_nhan: number;
  dang_tu_van: number;
  da_ket_thuc: number;
  ticket_chua_giai_quyet: number;
  can_bo_online: number;
}
