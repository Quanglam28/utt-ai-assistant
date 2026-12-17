/**
 * Kiểu dữ liệu Banner cho Hero Slider UTT AI Assistant
 * Tuân thủ yêu cầu STEP 4.5: dữ liệu bám sát nội dung và URL chính thức từ website UTT
 */

export interface DongTieuDeBanner {
  dong_1: string;
  dong_2: string;
  dong_3: string;
  nhan_noi_bat?: string; // Chữ màu cam nổi bật như "(UTT)", "GTA", v.v.
}

export interface BannerDto {
  id: string;
  tieu_de: string;
  dong_tieu_de: DongTieuDeBanner;
  mo_ta: string;
  anh_nen: string;
  nut_chinh_text: string;
  nut_chinh_link: string;
  loai_noi_dung: 'gioi_thieu' | 'tuyen_sinh' | 'hop_tac' | 'nghien_cuu' | 'du_an' | 'thong_bao';
  ten_loai_noi_dung: string;
  url_nguon: string;
}
