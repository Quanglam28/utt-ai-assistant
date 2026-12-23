import axios from 'axios';
import type { ThongKeQA, DongQA, TaoQA, NoiDungQA, ChiTietQA, LichSuQA, NguonQA, XacNhanQA } from '../kieu_du_lieu/mo_hinh';
import {
  TinNhanDto,
  TaiLieuDto,
  PhanHoiXemTruocTaiLieuDto,
  DoiTuongDto,
  ChuDeDto,
  ThongKeDoiTuongDto,
  PhanHoiDangNhapDto,
  TrangThaiCanBoDto,
  PhanHoiTaoPhienLiveChatDto,
  PhanHoiChiTietPhienLiveChatDto,
  TinNhanLiveChatDto,
  PhienLiveChatDto,
  TicketHoTroDto,
  PhanHoiTongQuanLiveChatDto,
} from '../kieu_du_lieu/mo_hinh';

const dia_chi_api = (import.meta.env.VITE_API_URL || 'http://localhost:8000').trim().replace(/\/+$/, '');

export const KHOA_JWT_CAN_BO = 'utt_can_bo_auth_v1';

export function docPhienCanBo(): PhanHoiDangNhapDto | null {
  try {
    const raw =
      localStorage.getItem(KHOA_JWT_CAN_BO) ?? sessionStorage.getItem(KHOA_JWT_CAN_BO);
    return raw ? (JSON.parse(raw) as PhanHoiDangNhapDto) : null;
  } catch {
    return null;
  }
}

export function luuPhienCanBo(data: PhanHoiDangNhapDto, ghiNho: boolean = true): void {
  try {
    const serialized = JSON.stringify(data);
    if (ghiNho) {
      localStorage.setItem(KHOA_JWT_CAN_BO, serialized);
      sessionStorage.removeItem(KHOA_JWT_CAN_BO);
    } else {
      sessionStorage.setItem(KHOA_JWT_CAN_BO, serialized);
      localStorage.removeItem(KHOA_JWT_CAN_BO);
    }
  } catch {
    // Bỏ qua lỗi storage
  }
}

export function xoaPhienCanBo(): void {
  try {
    localStorage.removeItem(KHOA_JWT_CAN_BO);
    sessionStorage.removeItem(KHOA_JWT_CAN_BO);
  } catch {
    // Bỏ qua lỗi storage
  }
}

export function chuanHoaDuongDanNguonApi(value: string, apiBaseInput?: string): string {
  if (/[\s\\\u0000-\u001f]/.test(value)) return '';
  try {
    const origin =
      typeof window !== 'undefined' && window.location?.origin
        ? window.location.origin
        : 'http://localhost';
    const url = new URL(value, origin);
    const isAllowedApi =
      (value.startsWith('/api/v1/d8/cong-khai/') && url.pathname.startsWith('/api/v1/d8/cong-khai/')) ||
      (value.startsWith('/api/v1/tai-lieu/') && url.pathname.startsWith('/api/v1/tai-lieu/'));
    if (isAllowedApi) {
      const rel = url.pathname + url.search + url.hash;
      const envBase = (import.meta.env.VITE_API_URL || '').trim();
      // Bo qua tham so thu 2 neu la ten thuoc tinh HTML do react-markdown truyen vao (vd: 'href').
      const candidate =
        typeof apiBaseInput === 'string' && (apiBaseInput === '' || /^https?:\/\//i.test(apiBaseInput.trim()))
          ? apiBaseInput.trim()
          : envBase;
      const base = candidate.replace(/\/+$/, '');
      if (base && /^https?:\/\//i.test(base)) {
        const parsedBase = new URL(base);
        if (!parsedBase.username && !parsedBase.password) {
          return `${base}${rel}`;
        }
      }
      return rel;
    }
    if (/^https?:\/\//i.test(value) && !url.username && !url.password) return url.href;
  } catch {
    return '';
  }
  return '';
}

const khach_hang_http = axios.create({
  baseURL: `${dia_chi_api}/api/v1`,
  timeout: 25000,
  headers: {
    'Content-Type': 'application/json',
  },
});

khach_hang_http.interceptors.request.use((config) => {
  try {
    const hasAuth = Boolean(config.headers?.Authorization);
    const hasLiveChatToken = Boolean(config.headers?.['X-LiveChat-Token']);
    if (!hasAuth && !hasLiveChatToken) {
      const parsed = docPhienCanBo();
      if (parsed?.ma_truy_cap) {
        config.headers = config.headers || {};
        config.headers.Authorization = `Bearer ${parsed.ma_truy_cap}`;
      }
    }
  } catch {
    // Bỏ qua lỗi đọc localStorage
  }
  return config;
});

khach_hang_http.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401) {
      xoaPhienCanBo();
    }
    return Promise.reject(error);
  }
);

const qa = '/de-xuat-qa';
const http = khach_hang_http;
import type { DotD8, NhapD8, NhatKyD8, PdfD8, PhamViD8, SoSanhD8, TacDongD8, TaiLieuD8, TrichXuatD8 } from '../kieu_du_lieu/mo_hinh';

import type { CauHinhOcrD8, HieuDinhTrangOcrD8, TienDoOcrD8 } from '../kieu_du_lieu/mo_hinh';
import type { CauHinhAiD8, KetQuaAiD8 } from '../kieu_du_lieu/mo_hinh';
const khoD8 = '/d8/tai-lieu';
const khoOcr = (id: string) => '/' + id + '/ocr';
async function docD8<T>(suffix: string) {
  return (await http.get<T>(khoD8 + suffix)).data;
}
async function guiD8<T = TaiLieuD8>(suffix: string, data?: unknown) {
  return (await http.post<T>(khoD8 + suffix, data, data instanceof FormData
    ? {headers:{'Content-Type':'multipart/form-data'}, timeout: 120000} : {})).data;
}
async function trangThaiD8<T>(path: string) {
  try {
    return await docD8<T>(path);
  } catch (e) {
    if (axios.isAxiosError(e) && e.response?.status === 404) return null;
    throw e;
  }
}
const trangThaiAi = () => trangThaiD8<CauHinhAiD8>('/ai/trang-thai');
export const apiD8 = {
  trangThaiAi,
  async tinhNang() {
    // FastAPI bỏ hẳn router khi tắt tính năng. Không tạo yêu cầu 404 trên trình duyệt.
    const { data } = await axios.get<{ paths: Record<string, unknown> }>(dia_chi_api + '/openapi.json', {timeout: 10000});
    const has = (name: string) => !!data.paths['/api/v1' + khoD8 + '/' + name + '/trang-thai'];
    const [ocr, ai] = await Promise.all([
      has('ocr') ? trangThaiD8<CauHinhOcrD8>('/ocr/trang-thai') : null,
      has('ai') ? trangThaiAi().catch(() => null) : null,
    ]);
    return { ocr, ai };
  },
  phanTichQa: (id: string, offset: number) =>
    guiD8<KetQuaAiD8>('/' + id + '/ai/phan-tich-qa?offset=' + offset),
  chayOcr: (id: string) => guiD8<{ tac_vu_id: string; so_trang: number[] }>(khoOcr(id) + '/chay'),
  tienDoOcr: async (id: string, signal: AbortSignal) =>
    (await http.get<TienDoOcrD8>(khoD8 + khoOcr(id) + '/tien-do', { signal })).data,
  async anhOcr(id: string, page: number, signal: AbortSignal): Promise<Blob> {
    const token = docPhienCanBo()?.ma_truy_cap;
    if (!token) throw new Error('Hãy đăng nhập lại để xem ảnh.');
    const url = http.getUri({ url: khoD8 + khoOcr(id) + '/trang/' + page + '/anh' });
    const response = await fetch(url, {
      headers: { Authorization: 'Bearer ' + token }, signal, cache: 'no-store',
    });
    if (!response.ok) throw new Error('Không thể tải ảnh trang gốc (HTTP ' + response.status + ').');
    return response.blob();
  },
  hieuDinhOcr: async (id: string, page: number, body: HieuDinhTrangOcrD8) =>
    (await http.patch<TienDoOcrD8>(khoD8 + khoOcr(id) + '/trang/' + page, body)).data,
  cauHinh: async () => (await axios.get<{d8?:boolean; dong_bang?:boolean}>(dia_chi_api + '/', {timeout:10000})).data,
  danhSach: (loc?: {q: string; chu_de: string; doi_tuong: string; chi_dang_hieu_luc: 'true'}) =>
    docD8<TaiLieuD8[]>(loc ? '/?' + new URLSearchParams(loc).toString() : '/'),
  chiTiet: (id:string) => docD8<TaiLieuD8>('/'+id),
  phienBan: (id:string) => docD8<TaiLieuD8[]>('/'+id+'/phien-ban'),
  trichXuat: (id:string) => docD8<TrichXuatD8>('/'+id+'/trich-xuat'),
  pdf: async (id:string) => (await http.get<Blob>(khoD8+'/'+id+'/pdf',{responseType:'blob'})).data,
  soSanh: (id:string) => docD8<SoSanhD8>('/'+id+'/so-sanh'),
  kiemTra(file:File, access?: NhapD8['pham_vi_truy_cap']) {
    const form = new FormData(); form.append('tep',file);
    if (access) form.append('pham_vi_truy_cap', access);
    return guiD8<PdfD8>('/kiem-tra-pdf',form);
  },
  taiLen(file:File, info:NhapD8, sha:string) {
    const form = new FormData(); form.append('tep',file); form.append('thong_tin',JSON.stringify(info));
    form.append('sha256_da_xem',sha);
    return guiD8('/tai-len',form);
  },
  sua: async (id:string, phien_ban:number, fields:PhamViD8) =>
    (await http.patch<TaiLieuD8>(khoD8+'/'+id,{...fields,phien_ban})).data,
  tacDong: (id:string) => guiD8<TacDongD8>('/'+id+'/xem-tac-dong'),
  gui: (id:string, phien_ban:number) => guiD8('/'+id+'/gui-duyet',{phien_ban}),
  xuLy: (id:string, op:'yeu-cau-sua'|'tu-choi', phien_ban:number, ly_do:string) =>
    guiD8('/'+id+'/'+op,{phien_ban,ly_do}),
  duyet: (id:string, view:TacDongD8, da_ra_soat_scan:boolean) => guiD8('/'+id+'/duyet-phat-hanh',
    {phien_ban:view.phien_ban,preview_hash:view.preview_hash,da_ra_soat_scan}),
  lichSu: () => docD8<DotD8[]>('/phat-hanh/lich-su'),
  hoanTac: (id:string,phien_ban:number,ly_do:string) => guiD8('/phat-hanh/'+id+'/hoan-tac',{phien_ban,ly_do}),
  nhatKy: (id:string) => docD8<NhatKyD8[]>('/'+id+'/nhat-ky')
};
export const qaApi = {
  thongKe: async () => (await http.get<ThongKeQA>(qa + '/thong-ke')).data,
  danhSach: async () => (await http.get<(DongQA & {cua_toi: boolean})[]>(qa + '/')).data,
  timNguon: async (q: string) => (await http.get<NguonQA[]>(qa + '/tim-nguon', {params: {q}})).data,
  chiTiet: async (id: string) => (await http.get<ChiTietQA>(qa + '/' + id)).data,
  lichSu: async (id: string) => (await http.get<LichSuQA[]>(qa + '/' + id + '/lich-su')).data,
  tao: async (v: TaoQA) => (await http.post<ChiTietQA>(qa + '/tu-live-chat', v)).data,
  sua: async (id: string, v: NoiDungQA, phien_ban: number) =>
    (await http.patch<ChiTietQA>(qa + '/' + id, {...v, phien_ban})).data,
  guiLai: (id: string, phien_ban: number) => http.post<DongQA>(qa + '/' + id + '/gui-lai', {phien_ban}),
  xuLy: (id: string, op: 'yeu-cau-sua' | 'tu-choi' | 'thu-hoi', phien_ban: number, ly_do: string) =>
    http.post<DongQA>(qa + '/' + id + '/' + op, {phien_ban, ly_do}),
  duyet: (id: string, phien_ban: number, checks: boolean[], thay_the_id: string | null) =>
    http.post<DongQA>(qa + '/' + id + '/duyet-xuat-ban', {phien_ban, thay_the_id,
      che_do: thay_the_id ? 'THAY_THE_DE_XUAT_CU' : 'MOI', da_xoa_pii: checks[0],
      da_kiem_tra_can_cu: checks[1], da_chon_pham_vi_han_dung: checks[2]}),
  baoSai: (info: XacNhanQA, khoa_phien: string) =>
    http.post<{da_ghi_nhan: boolean}>(qa + '/' + info.ma_de_xuat + '/bao-sai', {khoa_phien, ma_phan_hoi: info.ma_phan_hoi}),
};

export const dich_vu_api = {
  // Kiểm tra hệ thống
  kiemTraHeThong: async () => {
    const phan_hoi = await khach_hang_http.get('/kiem-tra');
    return phan_hoi.data;
  },

  // Kiểm tra CSDL
  kiemTraCSDL: async () => {
    const phan_hoi = await khach_hang_http.get('/kiem-tra/co-so-du-lieu');
    return phan_hoi.data;
  },

  // 1. Lấy danh sách 7 nhóm đối tượng chuẩn UTT (STEP 4.6)
  layDanhSachDoiTuong: async (): Promise<DoiTuongDto[]> => {
    const phan_hoi = await khach_hang_http.get('/doi-tuong');
    return phan_hoi.data;
  },

  // 2. Lấy danh sách 8 nhóm chủ đề tài liệu (STEP 4.6)
  layDanhSachChuDe: async (): Promise<ChuDeDto[]> => {
    const phan_hoi = await khach_hang_http.get('/chu-de');
    return phan_hoi.data;
  },

  // 3. Lấy thống kê số lượng tài liệu đã xác minh theo từng nhóm đối tượng
  layThongKeDoiTuong: async (): Promise<ThongKeDoiTuongDto[]> => {
    const phan_hoi = await khach_hang_http.get('/thong-ke/doi-tuong');
    return phan_hoi.data;
  },

  // 4. Gửi câu hỏi RAG có cá nhân hóa theo đối tượng
  guiCauHoi: async (
    cau_hoi: string,
    khoa_phien?: string,
    bao_gom_thu_nghiem: boolean = false,
    doi_tuong: string = 'KHAC',
    chu_de_uu_tien?: string
  ) => {
    const phan_hoi = await khach_hang_http.post('/cau-hoi', {
      cau_hoi,
      khoa_phien,
      bao_gom_thu_nghiem,
      doi_tuong,
      chu_de_uu_tien,
    });
    return phan_hoi.data;
  },

  // 5. Lấy danh sách tài liệu (hỗ trợ lọc theo đối tượng và chủ đề)
  layDanhSachTaiLieu: async (
    trang: number = 1,
    so_luong: number = 50,
    la_thu_nghiem?: boolean,
    ma_doi_tuong?: string,
    ma_chu_de?: string
  ) => {
    const params: any = { trang, so_luong };
    if (la_thu_nghiem !== undefined) {
      params.la_thu_nghiem = la_thu_nghiem;
    }
    if (ma_doi_tuong) {
      params.ma_doi_tuong = ma_doi_tuong;
    }
    if (ma_chu_de) {
      params.ma_chu_de = ma_chu_de;
    }
    const phan_hoi = await khach_hang_http.get('/tai-lieu', { params });
    return phan_hoi.data;
  },

  // Gửi đánh giá
  guiDanhGia: async (ma_tin_nhan: string, hai_long: boolean, ly_do?: string) => {
    const phan_hoi = await khach_hang_http.post('/danh-gia', {
      ma_tin_nhan,
      hai_long,
      ly_do,
    });
    return phan_hoi.data;
  },

  // Tải lên tệp văn bản PDF/DOCX kèm siêu dữ liệu và phân loại đối tượng/chủ đề
  taiLenTaiLieu: async (du_lieu_form: FormData) => {
    const phan_hoi = await khach_hang_http.post('/tai-lieu/tai-len', du_lieu_form, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return phan_hoi.data;
  },

  // Xem trước văn bản đã bóc tách & băm đoạn
  xemTruocTaiLieu: async (ma_tai_lieu: string): Promise<PhanHoiXemTruocTaiLieuDto> => {
    const phan_hoi = await khach_hang_http.get(`/tai-lieu/${ma_tai_lieu}/noi-dung-trich-xuat`);
    return phan_hoi.data;
  },

  // Sửa metadata tài liệu
  suaMetadataTaiLieu: async (
    ma_tai_lieu: string,
    du_lieu: {
      tieu_de?: string;
      so_hieu?: string;
      don_vi_ban_hanh?: string;
      pham_vi_ap_dung?: string;
      url_nguon?: string;
      ngay_thu_thap?: string;
      la_thu_nghiem?: boolean;
      pham_vi_truy_cap?: string;
      danh_sach_doi_tuong?: string[];
      danh_sach_chu_de?: string[];
    }
  ) => {
    const phan_hoi = await khach_hang_http.put(`/tai-lieu/${ma_tai_lieu}`, du_lieu);
    return phan_hoi.data;
  },

  // Thẩm định trạng thái hiệu lực văn bản
  capNhatHieuLuc: async (
    ma_phien_ban: string,
    trang_thai_moi: string,
    nguoi_xac_minh?: string
  ) => {
    const params: any = { trang_thai_moi };
    if (nguoi_xac_minh) {
      params.nguoi_xac_minh = nguoi_xac_minh;
    }
    const phan_hoi = await khach_hang_http.patch(
      `/tai-lieu/phien-ban/${ma_phien_ban}/hieu-luc`,
      null,
      { params }
    );
    return phan_hoi.data;
  },

  // === XÁC THỰC CÁN BỘ & LIVE CHAT ===
  dangNhapCanBo: async (ten_dang_nhap: string, mat_khau: string): Promise<PhanHoiDangNhapDto> => {
    const phan_hoi = await khach_hang_http.post('/xac-thuc/dang-nhap', {
      ten_dang_nhap,
      mat_khau,
    });
    return phan_hoi.data;
  },

  layTrangThaiCanBoLiveChat: async (): Promise<TrangThaiCanBoDto> => {
    const phan_hoi = await khach_hang_http.get('/live-chat/trang-thai-can-bo');
    return phan_hoi.data;
  },

  taoPhienLiveChat: async (du_lieu: {
    ten_nguoi_yeu_cau?: string;
    doi_tuong: string;
    chu_de_ho_tro?: string;
    phien_hoi_thoai_id?: string | null;
    lich_su_ai?: { vai_tro: string; noi_dung: string }[];
  }): Promise<PhanHoiTaoPhienLiveChatDto> => {
    const phan_hoi = await khach_hang_http.post('/live-chat/phien', du_lieu);
    return phan_hoi.data;
  },

  layChiTietPhienLiveChat: async (
    ma_phien: string,
    opts: { sessionToken?: string; jwtToken?: string }
  ): Promise<PhanHoiChiTietPhienLiveChatDto> => {
    const headers: Record<string, string> = {};
    if (opts.sessionToken) headers['X-LiveChat-Token'] = opts.sessionToken;
    if (opts.jwtToken) headers['Authorization'] = `Bearer ${opts.jwtToken}`;
    const phan_hoi = await khach_hang_http.get(`/live-chat/phien/${ma_phien}`, { headers });
    return phan_hoi.data;
  },

  guiTinNhanLiveChat: async (
    ma_phien: string,
    noi_dung: string,
    opts: { sessionToken?: string; jwtToken?: string; clientMsgId?: string }
  ): Promise<TinNhanLiveChatDto> => {
    const headers: Record<string, string> = {};
    if (opts.sessionToken) headers['X-LiveChat-Token'] = opts.sessionToken;
    if (opts.jwtToken) headers['Authorization'] = `Bearer ${opts.jwtToken}`;
    const phan_hoi = await khach_hang_http.post(
      `/live-chat/phien/${ma_phien}/tin-nhan`,
      { noi_dung, client_msg_id: opts.clientMsgId },
      { headers }
    );
    return phan_hoi.data;
  },

  dongPhienLiveChat: async (
    ma_phien: string,
    opts: { sessionToken?: string; jwtToken?: string }
  ): Promise<{ phien: PhienLiveChatDto; thong_bao: string }> => {
    const headers: Record<string, string> = {};
    if (opts.sessionToken) headers['X-LiveChat-Token'] = opts.sessionToken;
    if (opts.jwtToken) headers['Authorization'] = `Bearer ${opts.jwtToken}`;
    const phan_hoi = await khach_hang_http.post(`/live-chat/phien/${ma_phien}/dong`, {}, { headers });
    return phan_hoi.data;
  },

  guiHeartbeatCanBo: async (jwtToken: string, dang_truc_tuyen: boolean) => {
    const phan_hoi = await khach_hang_http.post(
      '/live-chat/can-bo/heartbeat',
      { dang_truc_tuyen },
      { headers: { Authorization: `Bearer ${jwtToken}` } }
    );
    return phan_hoi.data;
  },

  layTongQuanLiveChat: async (jwtToken: string): Promise<PhanHoiTongQuanLiveChatDto> => {
    const phan_hoi = await khach_hang_http.get('/live-chat/quan-tri/tong-quan', {
      headers: { Authorization: `Bearer ${jwtToken}` },
    });
    return phan_hoi.data;
  },

  layDanhSachPhienQuanTri: async (
    jwtToken: string,
    trang_thai?: string
  ): Promise<PhienLiveChatDto[]> => {
    const phan_hoi = await khach_hang_http.get('/live-chat/quan-tri/phien', {
      params: trang_thai ? { trang_thai } : undefined,
      headers: { Authorization: `Bearer ${jwtToken}` },
    });
    return phan_hoi.data;
  },

  tiepNhanPhienLiveChat: async (
    jwtToken: string,
    ma_phien: string
  ): Promise<{ phien: PhienLiveChatDto; thong_bao: string }> => {
    const phan_hoi = await khach_hang_http.post(
      `/live-chat/quan-tri/phien/${ma_phien}/tiep-nhan`,
      {},
      { headers: { Authorization: `Bearer ${jwtToken}` } }
    );
    return phan_hoi.data;
  },

  layDanhSachTicketQuanTri: async (
    jwtToken: string,
    filters?: { trang_thai?: string; tu_khoa?: string }
  ): Promise<TicketHoTroDto[]> => {
    const phan_hoi = await khach_hang_http.get('/live-chat/quan-tri/tickets', {
      params: filters,
      headers: { Authorization: `Bearer ${jwtToken}` },
    });
    return phan_hoi.data;
  },

  capNhatTicketQuanTri: async (
    jwtToken: string,
    ma_ticket: string,
    du_lieu: {
      trang_thai?: string;
      muc_do_uu_tien?: string;
      can_bo_phu_trach_id?: string;
      ghi_chu_noi_bo?: string;
    }
  ): Promise<TicketHoTroDto> => {
    const phan_hoi = await khach_hang_http.patch(`/live-chat/quan-tri/tickets/${ma_ticket}`, du_lieu, {
      headers: { Authorization: `Bearer ${jwtToken}` },
    });
    return phan_hoi.data;
  },

  taoUrlWebSocketLiveChat: (duong_dan: string): string => {
    const wsBase = dia_chi_api.replace(/^http:/i, 'ws:').replace(/^https:/i, 'wss:');
    return `${wsBase}/api/v1/live-chat${duong_dan}`;
  },
};
