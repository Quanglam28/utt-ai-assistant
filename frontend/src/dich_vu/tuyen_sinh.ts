import { useEffect, useState } from 'react';
import axios from 'axios';

const host = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const api = axios.create({ baseURL: host + '/api/v1', timeout: 30000 });
const thu = '/tuyen-sinh/xet-tuyen-thu';
const canBo = '/can-bo/ho-so-tuyen-sinh';
const auth = (token: string) => ({ Authorization: 'Bearer ' + token });

export interface PhuongThuc {
  ma: string; ten: string; thang_diem: number; chi_tu_van: boolean;
}
export interface CauHinh {
  phuong_thuc: PhuongThuc[];
  to_hop_mon: Record<string, string[]>;
  mon_hoc: Record<string, string>;
  khu_vuc_uu_tien: Record<string, number>;
  doi_tuong_uu_tien: Record<string, number>;
  nhom_nganh: string[];
}
export interface BangDiem {
  phuong_thuc: string;
  to_hop_mon?: string | null;
  bang_diem: Record<string, number>;
  khu_vuc_uu_tien: string;
  doi_tuong_uu_tien: string;
  nhom_nganh_quan_tam: string | null;
}
export interface Anh {
  ma_tep_tam: string;
  diem_trich_xuat: Record<string, number>;
  het_han_sau_giay: number;
}
export interface GoiY {
  ma_nganh: string; ten_nganh: string; nam: number; diem_chuan: number;
  muc: 'KHA_NANG_CAO' | 'CAN_NHAC' | 'THAM_KHAO';
  chenh_lech: number; nguon: { so_hieu: string; trang?: number };
}
export interface Diem {
  diem_goc: number; diem_uu_tien: number; tong_diem: number;
  diem_quy_doi_thpt?: number | null;
}
export interface KetQua extends Diem {
  goi_y: GoiY[]; thang_diem: number; chua_co_diem_chuan_rieng: boolean;
}
export interface LienHe {
  ho_ten: string; so_dien_thoai: string; email: string | null;
}
export const trangThai = {
  MOI_GUI: 'Mới gửi', DANG_RA_SOAT: 'Đang rà soát', DU_DIEU_KIEN_SO_BO: 'Đủ điều kiện sơ bộ',
  CAN_BO_SUNG: 'Cần bổ sung', DA_TU_VAN: 'Đã tư vấn',
};
export type TrangThai = keyof typeof trangThai;
interface Dong extends LienHe {
  id: number; ma_ho_so: string; trang_thai: TrangThai; phuong_thuc: string; tong_diem: number;
  nhom_nganh_quan_tam: string | null; tao_luc: string; co_anh_minh_chung: boolean;
}
export interface DanhSach {
  tong: number; danh_sach: Dong[]; thong_ke: Record<TrangThai, number>;
}
export interface ChiTiet extends Dong, Diem, Omit<BangDiem, 'bang_diem'> {
  bang_diem_json: Record<string, number | number[]>;
  ket_qua_goi_y_json: GoiY[]; ghi_chu_can_bo: string | null;
  lich_su: { id: number; trang_thai_cu: TrangThai | null; trang_thai_moi: TrangThai;
    ghi_chu: string | null; nguoi_thuc_hien: string; thoi_gian: string }[];
}
export interface LichSuCongKhai {
  trang_thai_cu: TrangThai | null;
  trang_thai_moi: TrangThai;
  ghi_chu: string | null;
  thoi_gian: string;
}
export interface TraCuuHoSo {
  ma_ho_so: string;
  trang_thai: TrangThai;
  nhan_trang_thai: string;
  phuong_thuc: string;
  nhom_nganh_quan_tam: string | null;
  ghi_chu_can_bo: string | null;
  tao_luc: string;
  cap_nhat_luc: string;
  lich_su: LichSuCongKhai[];
  da_xac_thuc_sdt: boolean;
  ho_ten_che?: string;
  to_hop_mon?: string | null;
  tong_diem?: number;
  diem_goc?: number;
  diem_uu_tien?: number;
  thang_diem?: number;
  co_anh_minh_chung?: boolean;
}

// Router bị loại khỏi OpenAPI khi tắt. Dùng chung yêu cầu khi React StrictMode dựng lại component.
let pending: Promise<CauHinh | null> | undefined;
async function config() {
  const path = thu + '/cau-hinh';
  const schema = await axios.get(host + '/openapi.json', { timeout: 8000 });
  if (schema.data.paths && !schema.data.paths['/api/v1' + path]) return null;
  const res = await api.get<CauHinh>(path, { validateStatus: s => s === 200 || s === 404 });
  return res.status === 200 ? res.data : null;
}
export function useTuyenSinh(enabled: boolean) {
  const [data, set] = useState<CauHinh | null>();
  useEffect(() => {
    if (!enabled) { set(null); return; }
    let active = true;
    pending ??= config().catch(() => null).finally(() => { pending = undefined; });
    pending.then(v => { if (active) set(v); });
    return () => { active = false; };
  }, [enabled]);
  return enabled ? data : null;
}

export function loiTuyenSinh(e: unknown) {
  const res = axios.isAxiosError(e) && e.response;
  if (res && typeof res.data?.detail === 'string') return res.data.detail as string;
  if (res && res.status === 422) return 'Hãy kiểm tra họ tên, số điện thoại, email và điểm đã nhập.';
  if (res && [401, 403].includes(res.status)) return 'Hãy đăng nhập lại bằng tài khoản cán bộ.';
  return 'Chưa thể kết nối. Vui lòng thử lại.';
}

export const tuyenSinh = {
  async doc(tep: File, method: string, combo?: string) {
    const form = new FormData();
    form.append('tep', tep);
    form.append('phuong_thuc', method);
    if (combo) form.append('to_hop_mon', combo);
    return (await api.post<Anh>(thu + '/ocr-bang-diem', form, { timeout: 90000 })).data;
  },
  async cham(data: BangDiem) {
    return (await api.post<KetQua>(thu + '/cham-thu', data)).data;
  },
  async gui(data: BangDiem & LienHe & { dong_y_lien_he: true; ma_tep_tam?: string; phien_chat_id?: string }) {
    return (await api.post<{ma_ho_so: string}>('/tuyen-sinh/ho-so', data)).data;
  },
  async traCuu(ma_ho_so: string, so_dien_thoai?: string) {
    const params: Record<string, string> = { ma_ho_so: ma_ho_so.trim().toUpperCase() };
    if (so_dien_thoai?.trim()) params.so_dien_thoai = so_dien_thoai.trim();
    return (await api.get<TraCuuHoSo>('/tuyen-sinh/ho-so/tra-cuu', { params })).data;
  },
  async danhSach(token: string, params: Record<string, string | number>, signal: AbortSignal) {
    return (await api.get<DanhSach>(canBo, { headers: auth(token), params, signal })).data;
  },
  async xem(token: string, id: number, signal: AbortSignal) {
    return (await api.get<ChiTiet>(canBo + '/' + id, { headers: auth(token), signal })).data;
  },
  async luu(token: string, id: number, trang_thai: TrangThai, ghi_chu_can_bo: string) {
    return (await api.patch<ChiTiet>(canBo + '/' + id, { trang_thai, ghi_chu_can_bo }, { headers: auth(token) })).data;
  },
  async anh(token: string, id: number, signal: AbortSignal) {
    const res = await fetch(api.getUri({url: canBo + '/' + id + '/minh-chung'}), {
      headers: auth(token), cache: 'no-store', signal, redirect: 'error',
    });
    if (!res.ok || !/^image\/(png|jpeg|webp)$/.test(res.headers.get('content-type') || '')) throw new Error();
    return res.blob();
  },
};
