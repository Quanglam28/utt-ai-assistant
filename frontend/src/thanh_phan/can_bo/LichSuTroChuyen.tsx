import React, { useState, useEffect, useMemo, useRef, useCallback } from 'react';
import ReactMarkdown from 'react-markdown';
import {
  ArrowLeft,
  Bot,
  CheckCircle2,
  Headset,
  Loader2,
  MessageSquareOff,
  Search,
  User,
  UserCheck,
  X,
  RefreshCw,
  Edit3,
} from 'lucide-react';
import { dich_vu_api, chuanHoaDuongDanNguonApi } from '../../dich_vu/dich_vu_api';
import type {
  PhienLiveChatDto,
  TicketHoTroDto,
  TinNhanLiveChatDto,
} from '../../kieu_du_lieu/mo_hinh';

export type TabTrangThaiLichSu = 'CHO_XU_LY' | 'DANG_XU_LY' | 'DA_GIAI_QUYET';

export type MaNhomYeuCau = 'HOC_VU' | 'TUYEN_SINH' | 'KHAC';

interface NhomCauHinh {
  ma: MaNhomYeuCau;
  ten: string;
}

const DANH_SACH_NHOM: NhomCauHinh[] = [
  { ma: 'HOC_VU', ten: 'Học vụ & Đào tạo' },
  { ma: 'TUYEN_SINH', ten: 'Tuyển sinh & Nhập học' },
  { ma: 'KHAC', ten: 'Hỗ trợ chung & Khác' },
];

const NHAN_DOI_TUONG: Record<string, string> = {
  HOC_SINH_THPT: 'Học sinh THPT',
  THI_SINH: 'Thí sinh',
  SINH_VIEN: 'Sinh viên',
  PHU_HUYNH: 'Phụ huynh',
  GIANG_VIEN: 'Giảng viên',
  CAN_BO: 'Cán bộ',
  KHAC: 'Sinh viên / Khách',
};

const TIEU_DE_MAC_DINH = new Set([
  'yêu cầu hỗ trợ trực tiếp từ chatbot utt',
  'yêu cầu tư vấn trực tiếp',
]);

export function mapTrangThaiTicketSangTab(trangThai?: string | null): TabTrangThaiLichSu {
  if (trangThai === 'DANG_XU_LY') return 'DANG_XU_LY';
  if (trangThai === 'DA_GIAI_QUYET' || trangThai === 'DA_DONG') return 'DA_GIAI_QUYET';
  return 'CHO_XU_LY';
}

export function nhanTrangThaiTab(tab: TabTrangThaiLichSu): string {
  if (tab === 'DANG_XU_LY') return 'Đang xử lý';
  if (tab === 'DA_GIAI_QUYET') return 'Đã giải quyết';
  return 'Chờ xử lý';
}

export function formatGioNgayVN(iso?: string | null): string {
  if (!iso) return '—';
  try {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return '—';
    const parts = new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Asia/Ho_Chi_Minh',
      hour: '2-digit',
      minute: '2-digit',
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hourCycle: 'h23',
    }).formatToParts(d);
    const get = (t: string) => parts.find((p) => p.type === t)?.value || '00';
    return `${get('hour')}:${get('minute')} ${get('day')}/${get('month')}/${get('year')}`;
  } catch {
    return '—';
  }
}

export function formatGioVN(iso?: string | null): string {
  if (!iso) return '--:--';
  try {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return '--:--';
    const parts = new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Asia/Ho_Chi_Minh',
      hour: '2-digit',
      minute: '2-digit',
      hourCycle: 'h23',
    }).formatToParts(d);
    const get = (t: string) => parts.find((p) => p.type === t)?.value || '00';
    return `${get('hour')}:${get('minute')}`;
  } catch {
    return '--:--';
  }
}

function layMaNguoiDungTuJwt(token: string): string | undefined {
  try {
    const parts = token.split('.');
    if (parts.length < 2) return undefined;
    const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
    const padded = base64 + '='.repeat((4 - (base64.length % 4)) % 4);
    const binary = atob(padded);
    const jsonStr =
      typeof TextDecoder !== 'undefined'
        ? new TextDecoder('utf-8').decode(
            Uint8Array.from(binary, (ch) => ch.charCodeAt(0))
          )
        : binary;
    const payload = JSON.parse(jsonStr) as { ma_nguoi_dung?: unknown };
    return typeof payload.ma_nguoi_dung === 'string' ? payload.ma_nguoi_dung : undefined;
  } catch {
    return undefined;
  }
}

function trichXuatEmail(text?: string | null): string | null {
  if (!text) return null;
  const match = text.match(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i);
  return match ? match[0] : null;
}

function trichXuatDoiTuongTuMoTa(moTa?: string | null): string | null {
  if (!moTa) return null;
  const m = moTa.match(/Đối tượng:\s*([A-Z_]+)/i);
  return m ? m[1].toUpperCase() : null;
}

function trichXuatTenTuMoTa(moTa?: string | null): string | null {
  if (!moTa) return null;
  const m = moTa.match(/Yêu cầu hỗ trợ từ\s+(.+?)\s*\(Đối tượng:/i);
  return m ? m[1].trim() : null;
}

function phanLoaiNhomYeuCau(
  ticket: TicketHoTroDto,
  phien?: PhienLiveChatDto | null
): NhomCauHinh {
  const doiTuong = (phien?.doi_tuong || trichXuatDoiTuongTuMoTa(ticket.mo_ta) || '').toUpperCase();
  const vanBan = `${ticket.tieu_de || ''} ${ticket.mo_ta || ''} ${phien?.chu_de_ho_tro || ''}`.toLowerCase();

  const tuKhoaTuyenSinh = [
    'tuyển sinh',
    'nhập học',
    'xét tuyển',
    'nguyện vọng',
    'điểm chuẩn',
    'học bạ',
    'tổ hợp',
    'trúng tuyển',
    'thí sinh',
    'hồ sơ tuyển sinh',
  ];
  if (
    tuKhoaTuyenSinh.some((kw) => vanBan.includes(kw)) ||
    ['THI_SINH', 'HOC_SINH_THPT', 'PHU_HUYNH'].includes(doiTuong)
  ) {
    return DANH_SACH_NHOM[1];
  }

  const tuKhoaHocVu = [
    'học vụ',
    'đào tạo',
    'tín chỉ',
    'học phần',
    'bảo lưu',
    'điểm f',
    'gpa',
    'học phí',
    'học bổng',
    'lịch thi',
    'tốt nghiệp',
    'đăng ký học',
    'thời khóa biểu',
  ];
  if (tuKhoaHocVu.some((kw) => vanBan.includes(kw)) || doiTuong === 'SINH_VIEN') {
    return DANH_SACH_NHOM[0];
  }

  return DANH_SACH_NHOM[2];
}

function layThongTinLienHe(ticket: TicketHoTroDto, phien?: PhienLiveChatDto | null): string {
  const email = trichXuatEmail(ticket.mo_ta) || trichXuatEmail(ticket.tieu_de);
  if (email) return email;

  const ten = phien?.ten_nguoi_yeu_cau || trichXuatTenTuMoTa(ticket.mo_ta);
  const doiTuong = (phien?.doi_tuong || trichXuatDoiTuongTuMoTa(ticket.mo_ta) || '').toUpperCase();
  const nhanDT = doiTuong ? NHAN_DOI_TUONG[doiTuong] || doiTuong : '';

  if (ten && nhanDT) {
    const tenLower = ten.toLowerCase();
    const dtLower = nhanDT.toLowerCase();
    if (doiTuong === 'KHAC' || tenLower.includes(dtLower) || dtLower.includes(tenLower)) {
      return ten;
    }
    return `${ten} · ${nhanDT}`;
  }
  return ten || nhanDT || ticket.ma_ticket_hien_thi;
}

function maNganTicket(ticket: TicketHoTroDto): string {
  const clean = (ticket.ma_ticket || '').replace(/-/g, '');
  if (clean.length >= 8) return `#${clean.slice(0, 8)}`;
  return `#${ticket.ma_ticket_hien_thi}`;
}

interface CheckboxNhomProps {
  checked: boolean;
  indeterminate: boolean;
  disabled: boolean;
  onChange: () => void;
  ariaLabel: string;
}

const CheckboxNhom: React.FC<CheckboxNhomProps> = ({
  checked,
  indeterminate,
  disabled,
  onChange,
  ariaLabel,
}) => {
  const ref = useRef<HTMLInputElement>(null);
  useEffect(() => {
    if (ref.current) {
      ref.current.indeterminate = indeterminate;
    }
  }, [indeterminate]);

  return (
    <input
      ref={ref}
      type="checkbox"
      checked={checked}
      disabled={disabled}
      onChange={onChange}
      aria-label={ariaLabel}
      className="w-4 h-4 rounded border-slate-300 text-[#0E3B6E] focus:ring-[#0E3B6E] disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
    />
  );
};

interface Props {
  jwtToken: string;
  tenCanBoHienTai: string;
  danhSachTicket: TicketHoTroDto[];
  danhSachPhien: PhienLiveChatDto[];
  tabTrangThai: TabTrangThaiLichSu;
  onDoiTabTrangThai: (tab: TabTrangThaiLichSu) => void;
  ticketDangXem: TicketHoTroDto | null;
  onChonTicket: (ticket: TicketHoTroDto | null) => void;
  onCapNhatThanhCong: (updated: TicketHoTroDto) => Promise<void> | void;
  onReloadDanhSach: () => Promise<void> | void;
  rev?: number;
}

export const LichSuTroChuyen: React.FC<Props> = ({
  jwtToken,
  tenCanBoHienTai,
  danhSachTicket,
  danhSachPhien,
  tabTrangThai,
  onDoiTabTrangThai,
  ticketDangXem,
  onChonTicket,
  onCapNhatThanhCong,
  onReloadDanhSach,
  rev = 0,
}) => {
  const [tuKhoa, setTuKhoa] = useState('');
  const [daChonIds, setDaChonIds] = useState<string[]>([]);
  const [dangXuLyHangLoat, setDangXuLyHangLoat] = useState(false);
  const [thongBaoDanhSach, setThongBaoDanhSach] = useState<{
    loai: 'ok' | 'loi';
    noiDung: string;
  } | null>(null);

  // State màn hình chi tiết
  const [chiTietPhien, setChiTietPhien] = useState<PhienLiveChatDto | null>(null);
  const [lichSuTinNhan, setLichSuTinNhan] = useState<TinNhanLiveChatDto[]>([]);
  const [dangTaiChiTiet, setDangTaiChiTiet] = useState(false);
  const [loiTaiChiTiet, setLoiTaiChiTiet] = useState<string | null>(null);

  const [noiDungPhanHoi, setNoiDungPhanHoi] = useState('');
  const [dangLuuPhanHoi, setDangLuuPhanHoi] = useState(false);
  const [choSuaDaGiaiQuyet, setChoSuaDaGiaiQuyet] = useState(false);
  const [thongBaoChiTiet, setThongBaoChiTiet] = useState<{
    loai: 'ok' | 'loi';
    noiDung: string;
  } | null>(null);

  const currentUserId = useMemo(() => layMaNguoiDungTuJwt(jwtToken), [jwtToken]);

  const phienTheoId = useMemo(() => {
    const map = new Map<string, PhienLiveChatDto>();
    for (const p of danhSachPhien) {
      map.set(p.ma_phien_ho_tro, p);
    }
    return map;
  }, [danhSachPhien]);

  const phienTheoIdRef = useRef(phienTheoId);
  phienTheoIdRef.current = phienTheoId;
  const reqSeqRef = useRef(0);

  // Xóa chọn checkbox & thông báo danh sách khi đổi tab trạng thái hoặc mở chi tiết
  useEffect(() => {
    setDaChonIds([]);
    setThongBaoDanhSach(null);
  }, [tabTrangThai, ticketDangXem?.ma_ticket]);

  // Đồng bộ dữ liệu mới nhất cho ticket đang xem khi danh sách reload
  const ticketHienTai = useMemo(() => {
    if (!ticketDangXem) return null;
    return (
      danhSachTicket.find((t) => t.ma_ticket === ticketDangXem.ma_ticket) || ticketDangXem
    );
  }, [danhSachTicket, ticketDangXem]);

  const taiChiTietHoiThoai = useCallback(
    async (ticket: TicketHoTroDto, giuThongBao: boolean = false) => {
      const seq = ++reqSeqRef.current;
      if (!giuThongBao) setThongBaoChiTiet(null);
      setLoiTaiChiTiet(null);
      setChiTietPhien(
        ticket.phien_ho_tro_id
          ? phienTheoIdRef.current.get(ticket.phien_ho_tro_id) || null
          : null
      );
      setLichSuTinNhan([]);

      if (!ticket.phien_ho_tro_id || !jwtToken) {
        setDangTaiChiTiet(false);
        return;
      }

      setDangTaiChiTiet(true);
      try {
        const res = await dich_vu_api.layChiTietPhienLiveChat(ticket.phien_ho_tro_id, {
          jwtToken,
        });
        if (seq !== reqSeqRef.current) return;
        setChiTietPhien(res.phien);
        setLichSuTinNhan(res.tin_nhan || []);
      } catch (err: any) {
        if (seq !== reqSeqRef.current) return;
        const detail = err?.response?.data?.detail;
        setLoiTaiChiTiet(
          typeof detail === 'string'
            ? detail
            : 'Không thể tải lịch sử hội thoại của phiên này.'
        );
      } finally {
        if (seq === reqSeqRef.current) {
          setDangTaiChiTiet(false);
        }
      }
    },
    [jwtToken]
  );

  const ticketDangXemId = ticketDangXem?.ma_ticket;
  const ticketDangXemRef = useRef(ticketDangXem);
  ticketDangXemRef.current = ticketDangXem;

  useEffect(() => {
    const tk = ticketDangXemRef.current;
    if (!ticketDangXemId || !tk) return;
    setNoiDungPhanHoi(tk.ghi_chu_noi_bo || '');
    setChoSuaDaGiaiQuyet(false);
    taiChiTietHoiThoai(tk, false);
  }, [ticketDangXemId, taiChiTietHoiThoai]);

  // Khi người dùng bấm nút Làm mới trên thanh header trong lúc đang mở chi tiết
  const prevRevRef = useRef(rev);
  useEffect(() => {
    if (rev === prevRevRef.current) return;
    prevRevRef.current = rev;
    const tk = ticketDangXemRef.current;
    if (ticketDangXemId && tk) {
      taiChiTietHoiThoai(tk, true);
    }
  }, [rev, ticketDangXemId, taiChiTietHoiThoai]);

  // Đếm số lượng theo 3 tab trạng thái (luôn tính trên toàn bộ danh sách để badge chuẩn xác)
  const demTheoTab = useMemo(() => {
    const counts: Record<TabTrangThaiLichSu, number> = {
      CHO_XU_LY: 0,
      DANG_XU_LY: 0,
      DA_GIAI_QUYET: 0,
    };
    for (const t of danhSachTicket) {
      counts[mapTrangThaiTicketSangTab(t.trang_thai)] += 1;
    }
    return counts;
  }, [danhSachTicket]);

  // Lọc theo tab hiện tại + ô tìm kiếm nhỏ gọn
  const danhSachLoc = useMemo(() => {
    const kw = tuKhoa.trim().toLowerCase();
    return danhSachTicket
      .filter((t) => mapTrangThaiTicketSangTab(t.trang_thai) === tabTrangThai)
      .filter((t) => {
        if (!kw) return true;
        const phien = t.phien_ho_tro_id ? phienTheoId.get(t.phien_ho_tro_id) : undefined;
        const nhom = phanLoaiNhomYeuCau(t, phien);
        const lienHe = layThongTinLienHe(t, phien);
        const target = [
          t.ma_ticket,
          t.ma_ticket_hien_thi,
          t.tieu_de,
          t.mo_ta,
          t.ten_can_bo_phu_trach,
          lienHe,
          nhom.ten,
        ]
          .filter(Boolean)
          .join(' ')
          .toLowerCase();
        return target.includes(kw);
      })
      .sort((a, b) => {
        const timeA =
          tabTrangThai === 'DA_GIAI_QUYET'
            ? Date.parse(a.thoi_gian_cap_nhat)
            : Date.parse(a.thoi_gian_tao);
        const timeB =
          tabTrangThai === 'DA_GIAI_QUYET'
            ? Date.parse(b.thoi_gian_cap_nhat)
            : Date.parse(b.thoi_gian_tao);
        return timeB - timeA;
      });
  }, [danhSachTicket, tabTrangThai, tuKhoa, phienTheoId]);

  // Loại bỏ các ID đã chọn không còn hiển thị trong danh sách lọc hiện tại (khi tìm kiếm hoặc WS cập nhật)
  useEffect(() => {
    setDaChonIds((prev) => {
      if (prev.length === 0) return prev;
      const visibleIds = new Set(danhSachLoc.map((t) => t.ma_ticket));
      const next = prev.filter((id) => visibleIds.has(id));
      return next.length === prev.length ? prev : next;
    });
  }, [danhSachLoc]);

  // Gom nhóm thành các card xếp dọc
  const danhSachTheoNhom = useMemo(() => {
    const map = new Map<MaNhomYeuCau, TicketHoTroDto[]>();
    for (const nhom of DANH_SACH_NHOM) {
      map.set(nhom.ma, []);
    }
    for (const t of danhSachLoc) {
      const phien = t.phien_ho_tro_id ? phienTheoId.get(t.phien_ho_tro_id) : undefined;
      const nhom = phanLoaiNhomYeuCau(t, phien);
      map.get(nhom.ma)?.push(t);
    }
    return DANH_SACH_NHOM.map((nhom) => ({
      nhom,
      items: map.get(nhom.ma) || [],
    }));
  }, [danhSachLoc, phienTheoId]);

  const toggleChonMot = (id: string) => {
    setDaChonIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const toggleChonNhom = (ids: string[]) => {
    if (ids.length === 0) return;
    setDaChonIds((prev) => {
      const daChonHet = ids.every((id) => prev.includes(id));
      if (daChonHet) {
        return prev.filter((id) => !ids.includes(id));
      }
      const next = new Set(prev);
      for (const id of ids) next.add(id);
      return Array.from(next);
    });
  };

  const xuLyHanhDongHangLoat = async (trangThaiMoi: 'DANG_XU_LY' | 'DA_GIAI_QUYET') => {
    if (!jwtToken || daChonIds.length === 0 || dangXuLyHangLoat) return;
    const idsCanXuLy = [...daChonIds];
    setDangXuLyHangLoat(true);
    setThongBaoDanhSach(null);
    try {
      const ketQua = await Promise.allSettled(
        idsCanXuLy.map((id) => {
          const ticket = danhSachTicket.find((t) => t.ma_ticket === id);
          const payload: { trang_thai: string; can_bo_phu_trach_id?: string } = {
            trang_thai: trangThaiMoi,
          };
          if (!ticket?.can_bo_phu_trach_id && currentUserId) {
            payload.can_bo_phu_trach_id = currentUserId;
          }
          return dich_vu_api.capNhatTicketQuanTri(jwtToken, id, payload);
        })
      );

      const idThanhCong = new Set<string>();
      const loiChiTiet: string[] = [];
      ketQua.forEach((res, idx) => {
        if (res.status === 'fulfilled') {
          idThanhCong.add(idsCanXuLy[idx]);
        } else {
          const detail = res.reason?.response?.data?.detail;
          if (typeof detail === 'string' && !loiChiTiet.includes(detail)) {
            loiChiTiet.push(detail);
          }
        }
      });

      const soThanhCong = idThanhCong.size;
      const soLoi = idsCanXuLy.length - soThanhCong;

      setDaChonIds((prev) => prev.filter((id) => !idThanhCong.has(id)));
      await onReloadDanhSach();

      const nhanHanhDong =
        trangThaiMoi === 'DANG_XU_LY' ? 'chuyển sang Đang xử lý' : 'đánh dấu Đã giải quyết';

      if (soLoi === 0) {
        setThongBaoDanhSach({
          loai: 'ok',
          noiDung: `Đã ${nhanHanhDong} thành công ${soThanhCong} mục.`,
        });
      } else if (soThanhCong > 0) {
        setThongBaoDanhSach({
          loai: 'loi',
          noiDung: `Đã ${nhanHanhDong} ${soThanhCong}/${idsCanXuLy.length} mục; ${soLoi} mục thất bại${
            loiChiTiet.length > 0 ? `: ${loiChiTiet[0]}` : '.'
          }`,
        });
      } else {
        setThongBaoDanhSach({
          loai: 'loi',
          noiDung:
            loiChiTiet[0] ||
            `Không thể ${nhanHanhDong} ${soLoi} mục đã chọn. Vui lòng thử lại.`,
        });
      }
    } finally {
      setDangXuLyHangLoat(false);
    }
  };

  const xuLyCapNhatTrongChiTiet = async (
    trangThaiMoi?: 'DANG_XU_LY' | 'DA_GIAI_QUYET'
  ) => {
    if (!jwtToken || !ticketHienTai || dangLuuPhanHoi) return;
    setDangLuuPhanHoi(true);
    setThongBaoChiTiet(null);
    try {
      const payload: {
        trang_thai?: string;
        can_bo_phu_trach_id?: string;
        ghi_chu_noi_bo?: string;
      } = {
        ghi_chu_noi_bo: noiDungPhanHoi.trim(),
      };
      if (trangThaiMoi) {
        payload.trang_thai = trangThaiMoi;
      }
      if (!ticketHienTai.can_bo_phu_trach_id && currentUserId) {
        payload.can_bo_phu_trach_id = currentUserId;
      }

      const updated = await dich_vu_api.capNhatTicketQuanTri(
        jwtToken,
        ticketHienTai.ma_ticket,
        payload
      );
      await onCapNhatThanhCong(updated);
      onChonTicket(updated);
      setNoiDungPhanHoi(updated.ghi_chu_noi_bo || '');
      setChoSuaDaGiaiQuyet(false);

      if (trangThaiMoi === 'DANG_XU_LY') {
        setThongBaoChiTiet({
          loai: 'ok',
          noiDung: `Đã nhận xử lý yêu cầu (Cán bộ phụ trách: ${
            updated.ten_can_bo_phu_trach || tenCanBoHienTai
          }).`,
        });
      } else if (trangThaiMoi === 'DA_GIAI_QUYET') {
        setThongBaoChiTiet({
          loai: 'ok',
          noiDung: 'Đã lưu phản hồi giải đáp và đóng yêu cầu thành công.',
        });
      } else {
        setThongBaoChiTiet({
          loai: 'ok',
          noiDung: 'Đã cập nhật nội dung phản hồi giải đáp.',
        });
      }
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      setThongBaoChiTiet({
        loai: 'loi',
        noiDung:
          typeof detail === 'string'
            ? detail
            : 'Không thể cập nhật yêu cầu. Vui lòng thử lại.',
      });
    } finally {
      setDangLuuPhanHoi(false);
    }
  };

  // =========================================================================
  // MÀN HÌNH CHI TIẾT CUỘC TRÒ CHUYỆN (MẪU 4)
  // =========================================================================
  if (ticketHienTai) {
    const phienLienKet =
      chiTietPhien ||
      (ticketHienTai.phien_ho_tro_id
        ? phienTheoId.get(ticketHienTai.phien_ho_tro_id) || null
        : null);
    const nhom = phanLoaiNhomYeuCau(ticketHienTai, phienLienKet);
    const tabCuaTicket = mapTrangThaiTicketSangTab(ticketHienTai.trang_thai);
    const lienHe = layThongTinLienHe(ticketHienTai, phienLienKet);

    const tinNguoiDungDauTien = lichSuTinNhan.find(
      (m) => m.nguoi_gui_loai === 'NGUOI_DUNG' && m.noi_dung?.trim()
    );
    const tieuDeLaMacDinh = TIEU_DE_MAC_DINH.has(
      (ticketHienTai.tieu_de || '').trim().toLowerCase()
    );
    const noiDungCauHoiChinh =
      tieuDeLaMacDinh && tinNguoiDungDauTien
        ? tinNguoiDungDauTien.noi_dung
        : ticketHienTai.tieu_de || ticketHienTai.mo_ta || 'Không có nội dung câu hỏi';

    const coHoiThoai = lichSuTinNhan.length > 0;
    const daGiaiQuyet = tabCuaTicket === 'DA_GIAI_QUYET';

    return (
      <div className="p-4 sm:px-6 sm:pb-6 sm:pt-3 space-y-4 max-w-[1600px] w-full mx-auto">
        {/* THANH TRÊN CÙNG: QUAY LẠI + 3 PILL BADGE */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={() => onChonTicket(null)}
            className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-white border border-[#CBD5E1] hover:border-[#0E3B6E] text-[#0E3B6E] text-xs font-semibold shadow-sm transition-colors cursor-pointer"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Quay lại danh sách</span>
          </button>

          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center px-3 py-1 rounded-full bg-[#EFF6FF] text-[#1E40AF] border border-blue-100 text-xs font-semibold tabular-nums">
              {maNganTicket(ticketHienTai)}
            </span>
            <span className="inline-flex items-center px-3 py-1 rounded-full bg-[#EFF6FF] text-[#1E40AF] border border-blue-100 text-xs font-semibold">
              {nhom.ten}
            </span>
            <span className="inline-flex items-center px-3 py-1 rounded-full bg-[#EFF6FF] text-[#1E40AF] border border-blue-100 text-xs font-semibold">
              {nhanTrangThaiTab(tabCuaTicket)}
            </span>
          </div>
        </div>

        {/* BỐ CỤC 2 CỘT (~60% TRÁI / ~40% PHẢI, RESPONSIVE 1 CỘT MOBILE) */}
        <div className="grid grid-cols-1 lg:grid-cols-[minmax(0,60%)_minmax(0,40%)] gap-5 items-start">
          {/* CỘT TRÁI — CARD LỊCH SỬ HỘI THOẠI */}
          <section className="bg-white rounded-[12px] border border-[#E2E8F0] shadow-sm flex flex-col overflow-hidden">
            <div className="px-5 py-4 border-b border-[#E2E8F0] flex items-center justify-between gap-3">
              <div>
                <h2 className="text-sm font-bold text-[#0E3B6E]">Lịch sử hội thoại</h2>
                {phienLienKet && (
                  <p className="text-[11px] text-slate-500 mt-0.5">
                    Phiên {phienLienKet.ma_hien_thi} · {lichSuTinNhan.length} lượt tin nhắn
                  </p>
                )}
              </div>
              {ticketHienTai.phien_ho_tro_id && (
                <button
                  type="button"
                  onClick={() => taiChiTietHoiThoai(ticketHienTai)}
                  disabled={dangTaiChiTiet}
                  className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border border-[#E2E8F0] hover:border-[#0E3B6E] text-slate-600 hover:text-[#0E3B6E] text-[11px] font-semibold transition-colors cursor-pointer disabled:opacity-50"
                >
                  <RefreshCw className={`w-3 h-3 ${dangTaiChiTiet ? 'animate-spin' : ''}`} />
                  <span>Tải lại</span>
                </button>
              )}
            </div>

            <div className="h-[520px] sm:h-[580px] overflow-y-auto p-4 sm:p-5 space-y-4 bg-white">
              {dangTaiChiTiet ? (
                <div className="h-full flex flex-col items-center justify-center text-slate-400 gap-2.5">
                  <Loader2 className="w-6 h-6 animate-spin text-[#0E3B6E]" />
                  <span className="text-xs font-medium">Đang tải lịch sử hội thoại...</span>
                </div>
              ) : loiTaiChiTiet ? (
                <div className="h-full flex flex-col items-center justify-center text-center p-6 space-y-3">
                  <div className="w-11 h-11 rounded-full bg-rose-50 text-rose-600 flex items-center justify-center">
                    <MessageSquareOff className="w-5 h-5" />
                  </div>
                  <p className="text-xs font-semibold text-rose-700 max-w-sm">{loiTaiChiTiet}</p>
                  <button
                    type="button"
                    onClick={() => taiChiTietHoiThoai(ticketHienTai)}
                    className="px-3.5 py-1.5 rounded-lg bg-[#0E3B6E] text-white text-xs font-semibold cursor-pointer"
                  >
                    Thử lại
                  </button>
                </div>
              ) : !ticketHienTai.phien_ho_tro_id || !coHoiThoai ? (
                <div className="h-full flex flex-col items-center justify-center text-center p-6 space-y-4">
                  <div className="w-12 h-12 rounded-full bg-slate-100 text-slate-400 flex items-center justify-center">
                    <MessageSquareOff className="w-6 h-6" />
                  </div>
                  <div className="space-y-1 max-w-md">
                    <p className="text-sm font-bold text-[#0E3B6E]">
                      Chưa có lịch sử hội thoại đính kèm
                    </p>
                    <p className="text-xs text-slate-500">
                      Yêu cầu này được tạo độc lập hoặc chưa phát sinh lượt trao đổi tin nhắn.
                    </p>
                  </div>
                  <div className="w-full max-w-md text-left rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] p-4 space-y-1.5">
                    <div className="text-[10.5px] font-bold uppercase tracking-wider text-slate-500">
                      Nội dung yêu cầu gốc
                    </div>
                    <div className="text-xs font-semibold text-[#0E3B6E]">
                      {ticketHienTai.tieu_de}
                    </div>
                    {ticketHienTai.mo_ta && (
                      <p className="text-xs text-slate-600 whitespace-pre-line leading-relaxed">
                        {ticketHienTai.mo_ta}
                      </p>
                    )}
                  </div>
                </div>
              ) : (
                lichSuTinNhan.map((msg) => {
                  if (msg.nguoi_gui_loai === 'HE_THONG') {
                    return (
                      <div key={msg.ma_tin_nhan} className="flex justify-center">
                        <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-100 border border-slate-200/80 text-slate-600 text-[11px] font-medium text-center max-w-[90%]">
                          <span>{msg.noi_dung}</span>
                          <span className="text-slate-400 tabular-nums shrink-0">
                            · {formatGioVN(msg.thoi_gian_gui)}
                          </span>
                        </span>
                      </div>
                    );
                  }

                  const laNguoiDung = msg.nguoi_gui_loai === 'NGUOI_DUNG';
                  const laAI = msg.nguoi_gui_loai === 'TRO_LY_AI';

                  if (laNguoiDung) {
                    const nhanVaiTro =
                      msg.ten_nguoi_gui ||
                      phienLienKet?.ten_nguoi_yeu_cau ||
                      'Sinh viên / Thí sinh';
                    return (
                      <div
                        key={msg.ma_tin_nhan}
                        className="flex justify-end items-start gap-2.5"
                      >
                        <div className="max-w-[82%] flex flex-col items-end">
                          <div className="text-[11px] text-slate-500 mb-1 flex items-center gap-1.5">
                            <span className="font-semibold text-slate-600">{nhanVaiTro}</span>
                            <span className="tabular-nums text-slate-400">
                              {formatGioVN(msg.thoi_gian_gui)}
                            </span>
                          </div>
                          <div className="rounded-2xl rounded-tr-sm bg-[#0E3B6E] text-white px-4 py-2.5 text-xs sm:text-[13px] leading-relaxed shadow-sm whitespace-pre-line break-words">
                            {msg.noi_dung}
                          </div>
                        </div>
                        <div
                          className="w-8 h-8 rounded-full bg-[#EFF6FF] border border-blue-200 text-[#0E3B6E] flex items-center justify-center shrink-0 mt-4"
                          aria-hidden="true"
                        >
                          <User className="w-4 h-4" />
                        </div>
                      </div>
                    );
                  }

                  const tenHienThiTrai = laAI
                    ? 'AI Trợ lý UTT'
                    : msg.ten_nguoi_gui || 'Cán bộ Tư vấn UTT';

                  return (
                    <div
                      key={msg.ma_tin_nhan}
                      className="flex justify-start items-start gap-2.5"
                    >
                      <div
                        className={`w-8 h-8 rounded-full border flex items-center justify-center shrink-0 mt-4 ${
                          laAI
                            ? 'bg-[#EFF6FF] border-blue-200 text-[#0E3B6E]'
                            : 'bg-orange-50 border-orange-200 text-[#F26522]'
                        }`}
                        aria-hidden="true"
                      >
                        {laAI ? <Bot className="w-4 h-4" /> : <Headset className="w-4 h-4" />}
                      </div>
                      <div className="max-w-[82%] flex flex-col items-start">
                        <div className="text-[11px] text-slate-500 mb-1 flex items-center gap-1.5">
                          <span className="font-semibold text-[#0E3B6E]">
                            {tenHienThiTrai}
                          </span>
                          {!laAI && (
                            <span className="px-1.5 py-0.5 rounded bg-orange-50 text-[#F26522] text-[10px] font-bold">
                              Cán bộ
                            </span>
                          )}
                          <span className="tabular-nums text-slate-400">
                            {formatGioVN(msg.thoi_gian_gui)}
                          </span>
                        </div>
                        <div className="rounded-2xl rounded-tl-sm bg-[#F8FAFC] border border-[#E2E8F0] text-slate-800 px-4 py-2.5 text-xs sm:text-[13px] leading-relaxed break-words space-y-1.5 [&_strong]:font-bold [&_strong]:text-[#0E3B6E] [&_em]:italic [&_ul]:list-disc [&_ul]:pl-4 [&_ol]:list-decimal [&_ol]:pl-4 [&_li]:my-0.5 [&_p]:leading-relaxed">
                          <ReactMarkdown
                            skipHtml
                            urlTransform={(url) => chuanHoaDuongDanNguonApi(url)}
                            components={{
                              a: ({ href, children }) =>
                                href ? (
                                  <a
                                    className="text-blue-700 underline underline-offset-2 hover:text-blue-900"
                                    href={href}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                  >
                                    {children}
                                  </a>
                                ) : (
                                  <>{children}</>
                                ),
                            }}
                          >
                            {msg.noi_dung}
                          </ReactMarkdown>
                        </div>
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </section>

          {/* CỘT PHẢI — CARD THÔNG TIN YÊU CẦU & PHẢN HỒI GIẢI ĐÁP */}
          <aside className="bg-white rounded-[12px] border border-[#E2E8F0] shadow-sm divide-y divide-[#E2E8F0] overflow-hidden">
            {/* PHẦN TRÊN: THÔNG TIN YÊU CẦU */}
            <div className="p-5 space-y-4">
              <h2 className="text-sm font-bold text-[#0E3B6E]">Thông tin yêu cầu</h2>

              <div>
                <div className="text-[10.5px] font-bold uppercase tracking-wider text-slate-500 mb-1.5">
                  NỘI DUNG CÂU HỎI
                </div>
                <div className="rounded-lg bg-[#F8FAFC] border border-[#E2E8F0] p-3.5 text-xs sm:text-[13px] text-slate-800 leading-relaxed whitespace-pre-line break-words">
                  {noiDungCauHoiChinh}
                </div>
              </div>

              <dl className="divide-y divide-slate-100 text-xs">
                <div className="py-2.5 flex items-center justify-between gap-3">
                  <dt className="text-slate-500 font-medium shrink-0">Loại yêu cầu</dt>
                  <dd className="text-right">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full bg-[#EFF6FF] text-[#1E40AF] text-[11px] font-semibold">
                      {nhom.ten}
                    </span>
                  </dd>
                </div>

                <div className="py-2.5 flex items-center justify-between gap-3">
                  <dt className="text-slate-500 font-medium shrink-0">
                    Thông tin liên hệ / Email
                  </dt>
                  <dd className="text-right text-slate-700 font-medium break-all">
                    {lienHe}
                  </dd>
                </div>

                <div className="py-2.5 flex items-center justify-between gap-3">
                  <dt className="text-slate-500 font-medium shrink-0">Cán bộ phụ trách</dt>
                  <dd className="text-right font-bold text-[#0E3B6E]">
                    {ticketHienTai.ten_can_bo_phu_trach || 'Chưa phân công'}
                  </dd>
                </div>

                <div className="py-2.5 flex items-center justify-between gap-3">
                  <dt className="text-slate-500 font-medium shrink-0">Thời gian tạo</dt>
                  <dd className="text-right text-slate-700 font-medium tabular-nums">
                    {formatGioNgayVN(ticketHienTai.thoi_gian_tao)}
                  </dd>
                </div>

                {daGiaiQuyet && (
                  <div className="py-2.5 flex items-center justify-between gap-3">
                    <dt className="text-slate-500 font-medium shrink-0">
                      Thời gian hoàn thành
                    </dt>
                    <dd className="text-right text-emerald-700 font-semibold tabular-nums">
                      {formatGioNgayVN(ticketHienTai.thoi_gian_cap_nhat)}
                    </dd>
                  </div>
                )}
              </dl>
            </div>

            {/* PHẦN DƯỚI: PHẢN HỒI GIẢI ĐÁP */}
            <div className="p-5 space-y-3.5">
              <div className="flex items-center justify-between gap-2">
                <h2 className="text-sm font-bold text-[#0E3B6E]">Phản hồi giải đáp</h2>
                {daGiaiQuyet && !choSuaDaGiaiQuyet && (
                  <button
                    type="button"
                    onClick={() => {
                      setNoiDungPhanHoi(ticketHienTai.ghi_chu_noi_bo || '');
                      setThongBaoChiTiet(null);
                      setChoSuaDaGiaiQuyet(true);
                    }}
                    className="inline-flex items-center gap-1 text-[11px] font-semibold text-slate-500 hover:text-[#0E3B6E] cursor-pointer"
                  >
                    <Edit3 className="w-3 h-3" />
                    <span>Cập nhật ghi chú</span>
                  </button>
                )}
              </div>

              {thongBaoChiTiet && (
                <div
                  className={`p-3 rounded-lg text-xs font-medium border ${
                    thongBaoChiTiet.loai === 'ok'
                      ? 'bg-emerald-50 border-emerald-200 text-emerald-700'
                      : 'bg-rose-50 border-rose-200 text-rose-700'
                  }`}
                >
                  {thongBaoChiTiet.noiDung}
                </div>
              )}

              {daGiaiQuyet && !choSuaDaGiaiQuyet ? (
                <div className="space-y-3">
                  <div className="rounded-lg bg-[#F8FAFC] border border-[#E2E8F0] p-3.5 text-xs sm:text-[13px] text-slate-700 leading-relaxed whitespace-pre-line min-h-[104px]">
                    {ticketHienTai.ghi_chu_noi_bo?.trim() ? (
                      ticketHienTai.ghi_chu_noi_bo
                    ) : (
                      <span className="italic text-slate-400">
                        Chưa có nội dung phản hồi ghi nhận.
                      </span>
                    )}
                  </div>
                  <div className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs font-semibold w-full justify-center">
                    <CheckCircle2 className="w-4 h-4" />
                    <span>Yêu cầu đã được hoàn tất và đóng</span>
                  </div>
                </div>
              ) : (
                <>
                  <textarea
                    rows={5}
                    value={noiDungPhanHoi}
                    onChange={(e) => setNoiDungPhanHoi(e.target.value)}
                    placeholder="Nhập nội dung tư vấn/hướng dẫn giải quyết..."
                    disabled={dangLuuPhanHoi}
                    className="w-full p-3.5 text-xs sm:text-[13px] text-slate-800 rounded-lg border border-[#CBD5E1] bg-white focus:outline-none focus:border-[#0E3B6E] focus:ring-2 focus:ring-[#0E3B6E]/10 placeholder:text-slate-400 resize-y"
                  />

                  <div className="space-y-2.5">
                    {tabCuaTicket === 'CHO_XU_LY' && (
                      <button
                        type="button"
                        disabled={dangLuuPhanHoi}
                        onClick={() => xuLyCapNhatTrongChiTiet('DANG_XU_LY')}
                        className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg border border-[#0E3B6E] bg-white hover:bg-[#EFF6FF] text-[#0E3B6E] text-xs font-bold transition-colors cursor-pointer disabled:opacity-50"
                      >
                        <UserCheck className="w-4 h-4" />
                        <span>Nhận xử lý yêu cầu</span>
                      </button>
                    )}

                    {daGiaiQuyet ? (
                      <div className="flex items-center gap-2">
                        <button
                          type="button"
                          disabled={dangLuuPhanHoi}
                          onClick={() => {
                            setNoiDungPhanHoi(ticketHienTai.ghi_chu_noi_bo || '');
                            setChoSuaDaGiaiQuyet(false);
                          }}
                          className="px-4 py-2.5 rounded-lg border border-[#CBD5E1] bg-white hover:bg-slate-50 text-slate-700 text-xs font-semibold cursor-pointer"
                        >
                          Hủy
                        </button>
                        <button
                          type="button"
                          disabled={dangLuuPhanHoi}
                          onClick={() => xuLyCapNhatTrongChiTiet()}
                          className="flex-1 inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-[#0E3B6E] hover:bg-[#144A8A] text-white text-xs font-bold transition-colors cursor-pointer disabled:opacity-50"
                        >
                          {dangLuuPhanHoi && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                          <span>Lưu cập nhật ghi chú</span>
                        </button>
                      </div>
                    ) : (
                      <button
                        type="button"
                        disabled={dangLuuPhanHoi}
                        onClick={() => xuLyCapNhatTrongChiTiet('DA_GIAI_QUYET')}
                        className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-[#10B981] hover:bg-[#059669] text-white text-xs sm:text-[13px] font-bold shadow-sm transition-colors cursor-pointer disabled:opacity-50"
                      >
                        {dangLuuPhanHoi ? (
                          <Loader2 className="w-4 h-4 animate-spin" />
                        ) : (
                          <CheckCircle2 className="w-4 h-4" />
                        )}
                        <span>Hoàn tất &amp; Đóng yêu cầu</span>
                      </button>
                    )}
                  </div>
                </>
              )}
            </div>
          </aside>
        </div>
      </div>
    );
  }

  // =========================================================================
  // MÀN HÌNH DANH SÁCH LỊCH SỬ TRÒ CHUYỆN (MẪU 1–3)
  // =========================================================================
  const coCheckbox = tabTrangThai !== 'DA_GIAI_QUYET';

  const danhSachTab: { id: TabTrangThaiLichSu; nhan: string; so: number }[] = [
    { id: 'CHO_XU_LY', nhan: 'Chờ xử lý', so: demTheoTab.CHO_XU_LY },
    { id: 'DANG_XU_LY', nhan: 'Đang xử lý', so: demTheoTab.DANG_XU_LY },
    { id: 'DA_GIAI_QUYET', nhan: 'Đã giải quyết', so: demTheoTab.DA_GIAI_QUYET },
  ];

  return (
    <div className="p-4 sm:px-6 sm:pb-6 sm:pt-3 space-y-5 max-w-[1600px] w-full mx-auto">
      {/* HÀNG 3 TAB GẠCH CHÂN #0E3B6E + Ô TÌM KIẾM GỌN GÓC PHẢI */}
      <div className="border-b border-[#CBD5E1] flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-1 sm:gap-2 overflow-x-auto" role="tablist">
          {danhSachTab.map((t) => {
            const active = tabTrangThai === t.id;
            return (
              <button
                key={t.id}
                type="button"
                role="tab"
                aria-selected={active}
                onClick={() => onDoiTabTrangThai(t.id)}
                className={`relative px-3.5 py-2.5 text-xs sm:text-[13px] inline-flex items-center gap-2 whitespace-nowrap border-b-2 -mb-[1px] transition-colors cursor-pointer ${
                  active
                    ? 'border-[#0E3B6E] text-[#0E3B6E] font-bold'
                    : 'border-transparent text-slate-500 hover:text-[#0E3B6E] font-medium'
                }`}
              >
                <span>{t.nhan}</span>
                <span
                  className={`min-w-[22px] h-[20px] px-1.5 rounded-full inline-flex items-center justify-center text-[11px] font-bold tabular-nums ${
                    active
                      ? 'bg-[#EFF6FF] text-[#1E40AF]'
                      : 'bg-slate-200/80 text-slate-600'
                  }`}
                >
                  {t.so}
                </span>
              </button>
            );
          })}
        </div>

        {/* Ô tìm kiếm nhỏ gọn ở góc phải hàng tab */}
        <div className="relative w-full sm:w-64 pb-2 sm:pb-1.5">
          <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-2.5 pointer-events-none" />
          <input
            type="text"
            value={tuKhoa}
            onChange={(e) => setTuKhoa(e.target.value)}
            placeholder="Tìm nội dung, người gửi, mã..."
            className="w-full pl-8 pr-7 py-1.5 text-xs rounded-lg bg-white border border-[#CBD5E1] focus:outline-none focus:border-[#0E3B6E] placeholder:text-slate-400"
          />
          {tuKhoa && (
            <button
              type="button"
              onClick={() => setTuKhoa('')}
              aria-label="Xóa từ khóa tìm kiếm"
              className="absolute right-2 top-2 text-slate-400 hover:text-slate-600 cursor-pointer"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      </div>

      {/* THÔNG BÁO KẾT QUẢ / LỖI HÀNH ĐỘNG HÀNG LOẠT */}
      {thongBaoDanhSach && (
        <div
          role={thongBaoDanhSach.loai === 'loi' ? 'alert' : 'status'}
          className={`px-4 py-2.5 rounded-xl text-xs font-medium border flex items-center justify-between gap-3 ${
            thongBaoDanhSach.loai === 'ok'
              ? 'bg-emerald-50 border-emerald-200 text-emerald-700'
              : 'bg-rose-50 border-rose-200 text-rose-700'
          }`}
        >
          <span>{thongBaoDanhSach.noiDung}</span>
          <button
            type="button"
            onClick={() => setThongBaoDanhSach(null)}
            className="font-bold hover:underline cursor-pointer shrink-0"
          >
            Đóng
          </button>
        </div>
      )}

      {/* THANH HÀNH ĐỘNG HÀNG LOẠT (CHỈ HIỆN KHI CÓ >= 1 DÒNG ĐƯỢC TICK) */}
      {coCheckbox && daChonIds.length > 0 && (
        <div className="bg-[#EFF6FF] border border-blue-200 rounded-xl px-4 py-2.5 flex flex-wrap items-center justify-between gap-3 shadow-sm">
          <div className="flex items-center gap-3 text-xs">
            <span className="font-bold text-[#0E3B6E]">
              Đã chọn <span className="tabular-nums">{daChonIds.length}</span> mục
            </span>
            <button
              type="button"
              onClick={() => setDaChonIds([])}
              className="text-slate-500 hover:text-[#0E3B6E] underline underline-offset-2 cursor-pointer"
            >
              Bỏ chọn
            </button>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {tabTrangThai === 'CHO_XU_LY' && (
              <button
                type="button"
                disabled={dangXuLyHangLoat}
                onClick={() => xuLyHanhDongHangLoat('DANG_XU_LY')}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#0E3B6E] hover:bg-[#144A8A] text-white text-xs font-semibold transition-colors cursor-pointer disabled:opacity-50"
              >
                {dangXuLyHangLoat && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                <span>Nhận xử lý ({daChonIds.length})</span>
              </button>
            )}
            <button
              type="button"
              disabled={dangXuLyHangLoat}
              onClick={() => xuLyHanhDongHangLoat('DA_GIAI_QUYET')}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#10B981] hover:bg-[#059669] text-white text-xs font-semibold transition-colors cursor-pointer disabled:opacity-50"
            >
              {dangXuLyHangLoat && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
              <span>Đánh dấu đã giải quyết ({daChonIds.length})</span>
            </button>
          </div>
        </div>
      )}

      {/* CÁC THẺ (CARD) PHÂN NHÓM XẾP DỌC */}
      <div className="space-y-4">
        {danhSachTheoNhom.map(({ nhom, items }) => {
          const itemIds = items.map((i) => i.ma_ticket);
          const soDaChonTrongNhom = itemIds.filter((id) => daChonIds.includes(id)).length;
          const chonHetNhom = items.length > 0 && soDaChonTrongNhom === items.length;
          const chonMotPhanNhom =
            soDaChonTrongNhom > 0 && soDaChonTrongNhom < items.length;

          return (
            <section
              key={nhom.ma}
              className="bg-white rounded-[12px] border border-[#E2E8F0] shadow-sm overflow-hidden"
            >
              {/* HEADER CARD */}
              <div className="px-5 py-3.5 flex items-center justify-between gap-3 border-b border-[#E2E8F0]">
                <div className="flex items-center gap-3 min-w-0">
                  {coCheckbox && (
                    <CheckboxNhom
                      checked={chonHetNhom}
                      indeterminate={chonMotPhanNhom}
                      disabled={items.length === 0}
                      onChange={() => toggleChonNhom(itemIds)}
                      ariaLabel={`Chọn tất cả nhóm ${nhom.ten}`}
                    />
                  )}
                  <h2 className="text-sm font-bold text-[#0E3B6E] truncate">{nhom.ten}</h2>
                  <span className="min-w-[24px] h-[22px] px-2 rounded-full bg-[#EFF6FF] text-[#1E40AF] inline-flex items-center justify-center text-[11px] font-bold tabular-nums shrink-0">
                    {items.length}
                  </span>
                </div>
              </div>

              {/* NỘI DUNG BẢNG HOẶC EMPTY STATE */}
              {items.length === 0 ? (
                <div className="py-9 px-4 text-center text-xs text-slate-400">
                  Không có mục nào thuộc nhóm {nhom.ten}
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="bg-[#F8FAFC] border-b border-[#E2E8F0] text-[11px] font-bold uppercase tracking-wider text-slate-500">
                        {coCheckbox && <th className="w-11 pl-5 pr-2 py-2.5" />}
                        <th className={`${coCheckbox ? 'px-3' : 'pl-5 pr-3'} py-2.5`}>
                          NỘI DUNG TÓM TẮT
                        </th>
                        {tabTrangThai !== 'CHO_XU_LY' && (
                          <th className="px-4 py-2.5 whitespace-nowrap sm:w-52">
                            CÁN BỘ PHỤ TRÁCH
                          </th>
                        )}
                        <th className="pl-3 sm:pl-4 pr-4 sm:pr-5 py-2.5 text-right whitespace-nowrap sm:w-44">
                          {tabTrangThai === 'DA_GIAI_QUYET'
                            ? 'THỜI GIAN HOÀN THÀNH'
                            : 'THỜI GIAN GỬI'}
                        </th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 text-xs">
                      {items.map((ticket) => {
                        const phien = ticket.phien_ho_tro_id
                          ? phienTheoId.get(ticket.phien_ho_tro_id)
                          : undefined;
                        const lienHe = layThongTinLienHe(ticket, phien);
                        const daChon = daChonIds.includes(ticket.ma_ticket);
                        const mocThoiGian =
                          tabTrangThai === 'DA_GIAI_QUYET'
                            ? ticket.thoi_gian_cap_nhat
                            : ticket.thoi_gian_tao;

                        return (
                          <tr
                            key={ticket.ma_ticket}
                            tabIndex={0}
                            onClick={() => onChonTicket(ticket)}
                            onKeyDown={(e) => {
                              if (
                                (e.key === 'Enter' || e.key === ' ') &&
                                (e.target as HTMLElement)?.tagName !== 'INPUT'
                              ) {
                                e.preventDefault();
                                onChonTicket(ticket);
                              }
                            }}
                            className={`transition-colors cursor-pointer focus:outline-none focus-visible:bg-[#EFF6FF]/80 ${
                              daChon ? 'bg-[#EFF6FF]/60' : 'hover:bg-[#F8FAFC]'
                            }`}
                          >
                            {coCheckbox && (
                              <td
                                className="pl-5 pr-2 py-3.5 align-middle"
                                onClick={(e) => e.stopPropagation()}
                              >
                                <input
                                  type="checkbox"
                                  checked={daChon}
                                  onChange={() => toggleChonMot(ticket.ma_ticket)}
                                  aria-label={`Chọn yêu cầu ${ticket.ma_ticket_hien_thi}`}
                                  className="w-4 h-4 rounded border-slate-300 text-[#0E3B6E] focus:ring-[#0E3B6E] cursor-pointer"
                                />
                              </td>
                            )}
                            <td
                              className={`${coCheckbox ? 'px-3' : 'pl-5 pr-3'} py-3.5 align-middle`}
                            >
                              <div className="font-semibold text-[#0E3B6E] text-[13px] leading-snug line-clamp-1">
                                {ticket.tieu_de}
                              </div>
                              <div className="text-[11.5px] text-slate-500 mt-0.5 line-clamp-1">
                                {lienHe}
                                {ticket.ma_ticket_hien_thi &&
                                  !lienHe.includes(ticket.ma_ticket_hien_thi) && (
                                    <span className="text-slate-400">
                                      {' '}
                                      · {ticket.ma_ticket_hien_thi}
                                    </span>
                                  )}
                              </div>
                            </td>
                            {tabTrangThai !== 'CHO_XU_LY' && (
                              <td className="px-4 py-3.5 align-middle whitespace-nowrap">
                                <span
                                  className={
                                    ticket.ten_can_bo_phu_trach
                                      ? 'font-semibold text-[#0E3B6E]'
                                      : 'text-slate-400 italic'
                                  }
                                >
                                  {ticket.ten_can_bo_phu_trach || 'Chưa phân công'}
                                </span>
                              </td>
                            )}
                            <td className="pl-3 sm:pl-4 pr-4 sm:pr-5 py-3.5 align-middle text-right whitespace-nowrap text-slate-600 tabular-nums">
                              {formatGioNgayVN(mocThoiGian)}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          );
        })}
      </div>
    </div>
  );
};
