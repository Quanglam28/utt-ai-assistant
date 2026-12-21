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

export type LoaiQA = 'QUY_CHE' | 'HUONG_DAN_NGHIEP_VU';
export type TrangThaiQA = 'CHO_RA_SOAT' | 'YEU_CAU_CHINH_SUA' | 'DA_XUAT_BAN' | 'TU_CHOI' | 'DA_THU_HOI' | 'HET_HAN';
export interface ThongKeQA {
  tao: boolean; duyet: boolean; xuat_ban: boolean; dong_bang: boolean; cho_ra_soat: number;
}
export interface NoiDungQA {
  cau_hoi_chuan: string; cau_tra_loi_chuan: string; loai_kien_thuc: LoaiQA;
  doi_tuong: string; pham_vi_ap_dung: { khoa: string; he: string };
  ngay_het_han: string | null; doan_ids: string[];
}
export interface TaoQA extends NoiDungQA {
  phien_ho_tro_id: string; tin_nhan_hoi_id: string; tin_nhan_tra_loi_id: string;
}
export interface DongQA {
  ma_de_xuat: string; cau_hoi_chuan: string; trang_thai: TrangThaiQA; loai_kien_thuc: LoaiQA;
  doi_tuong: string; ngay_het_han: string | null; so_lan_su_dung: number; so_lan_bao_sai: number;
}
export interface NguonQA {
  doan_id: string; so_hieu: string; so_trang: number | null; dieu_khoan: string | null; noi_dung: string;
}
export interface ChiTietQA extends DongQA, TaoQA {
  phien_ban: number; ly_do_xu_ly: string | null; canh_bao_pii: string[];
  trung_lap: { id: string; loai: string; diem: number; q: string }[];
  nguon: (NguonQA | null)[];
}
export interface LichSuQA {
  hanh_dong: string; thoi_gian: string; ho_va_ten: string | null; ghi_chu: string | null;
  trang_thai_cu: TrangThaiQA | null; trang_thai_moi: TrangThaiQA;
}
export interface XacNhanQA {
  ma_de_xuat: string; ten_nguoi_duyet: string; loai_kien_thuc: LoaiQA;
  thoi_diem_xuat_ban: string; ngay_het_han: string | null; ma_phan_hoi: string;
}
export interface TinNhanDto {
  nguon_sinh_tra_loi?: 'D8_AI_CHAT' | 'D8_TRICH_DOAN_GOC' | 'D6_AI_CHAT' | 'D7_AI_CHAT' | 'XEM_NGUON' | 'TRA_CUU_HO_SO' | 'TU_VAN_TUYEN_SINH' | 'LAM_RO_CAU_HOI' | null;
  chat_nguon_gon?: boolean;
  phien_ban_d8_id?: string | null;
  sha256_d8?: string | null;
  loai_nguon_tra_loi?: 'QUY_CHE_PDF' | 'CAN_BO_XAC_NHAN' | null;
  thong_tin_xac_nhan_can_bo?: XacNhanQA | null;
  khoa_phien?: string;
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

export type LoaiD8 = 'THEM_MOI' | 'THAY_THE_TOAN_BO' | 'SUA_DOI_MOT_PHAN' | 'DINH_CHINH_PDF';
export type HeD8 = 'TAT_CA' | 'CHINH_QUY' | 'TU_XA' | 'VLVH' | 'LIEN_THONG';
export interface PhamViD8 {
  tieu_de: string; don_vi_ban_hanh: string; ngay_hieu_luc: string;
  doi_tuong: string; he_dao_tao: HeD8; khoa_tu: number | null; khoa_den: number | null;
  dieu_khoan: string | null;
}
export interface NhapD8 extends PhamViD8 {
  loai: LoaiD8; so_hieu: string; ngay_ban_hanh: string; chu_de: string;
  pham_vi_truy_cap: 'CONG_KHAI' | 'NOI_BO_CAN_BO' | 'NOI_BO_GIANG_VIEN';
  phien_ban_cu_id: string | null;
}
export interface TaiLieuD8 extends Partial<NhapD8> {
  id: string; kho?: 'D6'|'D8'; tai_lieu_id: string; tieu_de: string; so_hieu: string;
  trang_thai?: 'BAN_NHAP'|'CHO_RA_SOAT'|'YEU_CAU_CHINH_SUA'|'TU_CHOI'|'DA_PHAT_HANH';
  trang_thai_hieu_luc?: string; nhan_phien_ban: number|string; phien_ban?: number;
  sha256: string|null; cua_toi?: boolean; nguoi_tao_id?: string; nguoi_duyet_id?: string|null;
  tong_so_trang?: number; tong_so_doan?: number; kich_thuoc_bytes?: number; ten_tep_goc?: string;
  dot_id?: string|null; hoan_tac_id?: string|null; cu?: string|null; phien_ban_d6_id?: string|null;
  phien_ban_thay_the_id?: string; sua_doi?: string[]; tao_luc?: string;
  doi_tuong_d6?: string[]; chu_de_d6?: string[]; xu_ly?: string;
}
export interface GoiYD8 extends Pick<NhapD8, 'so_hieu'|'tieu_de'|'don_vi_ban_hanh'|'doi_tuong'|'chu_de'|'pham_vi_truy_cap'> {
  ly_do_ai?: string;
  id: string; nguon: 'D6'|'D8'; nhan_phien_ban: string|number; trang_thai: string;
  diem_phu_hop: number; ly_do_goi_y: string; cach_khop: 'SO_HIEU'|'BM25';
  tinh_huong_goi_y: Exclude<LoaiD8, 'THEM_MOI'>;
}
export interface PdfD8 {
  nguon_xep_hang?: 'AI_RERANK' | 'BM25_FALLBACK';
  ghi_chu_ai?: string;
  model_ai?: string;
  goi_y: GoiYD8[];
  sha256: string; kich_thuoc_bytes: number; tong_so_doan: number;
  trang: {so_trang:number; van_ban:string; canh_bao_scan:boolean}[];
}
export interface CauHinhOcrD8 {
  tesseract_san_sang: boolean; goi_vie: boolean; pymupdf: boolean; pillow: boolean;
  dpi: number; max_pixels: number; max_trang: number; timeout_trang: number;
  timeout_tac_vu: number; nguong_tin_cay: number;
}
export type CanhBaoOcrD8 = { bat_dau: number; ket_thuc: number } & (
  | { nhan: 'SO_HIEU' | 'SO_TIEN' | 'NGAY_THANG' | 'DIEM_TIN_CHI' | 'MA_KHOA'; gia_tri: string }
  | { nhan: 'TIN_CAY_THAP'; dong: number; diem: number }
);
export interface TrangOcrD8 {
  so_trang: number; canh_bao_scan: boolean; nguon_trich_xuat: 'TEXT_PDF' | 'OCR';
  trang_thai_ocr: 'KHONG_CAN' | 'CHO_OCR' | 'DANG_OCR' | 'CAN_SOAT' | 'DA_SOAT' | 'LOI_OCR';
  diem_tin_cay_ocr: number | null;
  van_ban_ocr_tho: string | null; van_ban_hieu_dinh: string | null;
  canh_bao_thuc_the: CanhBaoOcrD8[]; lech_so_hieu: boolean; loi_ocr: string | null;
  nguoi_soat_ocr_id: string | null; thoi_gian_soat_ocr: string | null;
}
export interface TienDoOcrD8 {
  phien_ban: number; lech_so_hieu: boolean; trang: TrangOcrD8[];
  tac_vu: null | {
    id: string; stt: number; phien_ban_id: string; nguoi_chay_id: string;
    trang_thai: 'DANG_OCR' | 'HOAN_TAT' | 'LOI_OCR';
    tong_so_trang: number; so_trang_xong: number; so_trang_loi: number;
    bat_dau: string; han_chot: string; ket_thuc: string | null; loi: string | null; qua_han: boolean;
  };
}
export interface HieuDinhTrangOcrD8 {
  van_ban_hieu_dinh?: string; da_soat?: boolean; phien_ban?: number;
}
export interface TrichXuatD8 {
  trang: {so_trang:number; van_ban_tho:string; van_ban_hieu_dinh?:string|null; canh_bao_scan:boolean}[];
  doan: {id:string; thu_tu:number; so_trang:number; noi_dung:string}[];
}
export interface CauHinhAiD8 {
  nha_cung_cap: string; model: string; model_du_phong: string;
  san_sang: boolean; da_co_key: boolean; chi_free_tier: boolean;
  la_dich_vu_ngoai: boolean; ghi_chu_ai: string;
  han_muc: null | {
    trang_thai: string; rpm_hien_tai: number; rpm_toi_da: number;
    rpd_hien_tai: number; rpd_toi_da: number; tpm_toi_da: number;
  };
}
export type NhanAiD8 = 'MAU_THUAN_TRUC_TIEP' | 'CAN_BO_SUNG_PHAM_VI' | 'KHONG_DOI_RO_RANG';
export interface TacDongQaAiD8 {
  qa_id: string | null; de_xuat_id: string | null;
  nhan_ai: NhanAiD8; ly_do_ai: string; trich_dan_doan_moi_ai: string;
  so_trang_doi_chieu_ai: number; do_tin_cay_ai: number;
  nha_cung_cap_ai: string; model_ai: string; nguoi_yeu_cau_ai_id: string; phan_tich_ai_luc: string;
}
export interface KetQuaAiD8 {
  preview_hash: string; tong_so_qa: number; tac_dong_qa_ai: TacDongQaAiD8[];
  thong_ke: Record<NhanAiD8, number>;
}
export interface TacDongD8 {
  tac_dong_qa_ai?: TacDongQaAiD8[];
  preview_hash:string; phien_ban:number; qa_ids:string[]; de_xuat_ids:string[];
  so_lien_ket:number; so_lien_ket_d7:number; so_trich_dan:number; trang_scan:number[];
  cau_hoi: Record<string,string>;
}
type DoiChieuD8 = {cu:string|null; moi:string|null};
export interface SoSanhD8 {
  trang:(DoiChieuD8 & {so_trang:number})[]; doan:(DoiChieuD8 & {thu_tu:number})[];
}
export interface DotD8 {
  id:string; stt:number; phien_ban_id:string; dot_truoc_id:string|null; hoan_tac_id:string|null;
  nguoi_thuc_hien:string; nguoi_thuc_hien_id:string; ly_do:string; tao_luc:string; preview_hash:string;
}
export interface NhatKyD8 {
  id:string; phien_ban_id:string; nguoi_thuc_hien_id:string; hanh_dong:string; chi_tiet:string; tao_luc:string;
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
