import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  GraduationCap,
  LayoutDashboard,
  MessageSquareMore,
  Ticket,
  BookOpen,
  LogOut,
  Send,
  Search,
  RefreshCw,
  ExternalLink,
  ShieldCheck,
  UserCheck,
  PhoneOff,
  Bot,
  Menu,
  X,
  User,
} from 'lucide-react';
import {
  dich_vu_api,
  qaApi,
  docPhienCanBo,
  luuPhienCanBo,
  xoaPhienCanBo,
} from '../dich_vu/dich_vu_api';
import type { ThongKeQA } from '../kieu_du_lieu/mo_hinh';
import {
  PhanHoiDangNhapDto,
  PhanHoiTongQuanLiveChatDto,
  PhienLiveChatDto,
  TinNhanLiveChatDto,
  TicketHoTroDto,
} from '../kieu_du_lieu/mo_hinh';
import { QuanLyTaiLieu } from './QuanLyTaiLieu';
import { HoaTietCauUTT, NhanDienTruongUTT } from '../thanh_phan/can_bo/HoaTietCauUTT';
import { TrangDangNhapCanBo } from '../thanh_phan/can_bo/TrangDangNhapCanBo';
import { TongQuanCanBo, type TrangThaiWS } from '../thanh_phan/can_bo/TongQuanCanBo';

const QuanLyChoRaSoatQA = React.lazy(() =>
  import('../thanh_phan/quan_tri/QuanLyChoRaSoatQA').then((m) => ({
    default: m.QuanLyChoRaSoatQA,
  }))
);
const LuuDeXuat = React.lazy(() =>
  import('../thanh_phan/quan_tri/SoanDeXuat').then((m) => ({ default: m.LuuDeXuat }))
);

import { useTuyenSinh } from '../dich_vu/tuyen_sinh';
const QuanLyHoSoTuyenSinh = React.lazy(() =>
  import('../thanh_phan/QuanLyHoSoTuyenSinh').then((m) => ({
    default: m.QuanLyHoSoTuyenSinh,
  }))
);

type TabQuanTri =
  | 'ho_so'
  | 'tong_quan'
  | 'live_chat'
  | 'tickets'
  | 'tai_lieu'
  | 'cho_ra_soat_qa';

const NHAN_TRANG_THAI_PHIEN: Record<string, { nhan: string; mau: string }> = {
  CHO_TIEP_NHAN: { nhan: 'Chờ tiếp nhận', mau: 'bg-amber-50 text-amber-700 border-amber-200' },
  DANG_TU_VAN: { nhan: 'Đang tư vấn', mau: 'bg-emerald-50 text-emerald-700 border-emerald-200' },
  DA_KET_THUC: { nhan: 'Đã kết thúc', mau: 'bg-slate-100 text-slate-600 border-slate-200' },
};

const NHAN_TRANG_THAI_TICKET: Record<string, { nhan: string; mau: string }> = {
  MOI: { nhan: 'Mới', mau: 'bg-orange-50 text-[#F26522]' },
  DANG_XU_LY: { nhan: 'Đang xử lý', mau: 'bg-amber-50 text-amber-700' },
  DA_GIAI_QUYET: { nhan: 'Đã giải quyết', mau: 'bg-emerald-50 text-emerald-700' },
  DA_DONG: { nhan: 'Đã đóng', mau: 'bg-slate-100 text-slate-600' },
};

export const BangDieuKhienCanBo: React.FC = () => {
  const [auth, setAuth] = useState<PhanHoiDangNhapDto | null>(() => docPhienCanBo());

  // Form đăng nhập
  const [tenDangNhap, setTenDangNhap] = useState('');
  const [matKhau, setMatKhau] = useState('');
  const [ghiNhoDangNhap, setGhiNhoDangNhap] = useState(true);
  const [dangDangNhap, setDangDangNhap] = useState(false);
  const [loiDangNhap, setLoiDangNhap] = useState<string | null>(null);

  // Điều hướng & trạng thái bảng điều khiển (mặc định vào 'tong_quan' sau khi đăng nhập)
  const [tab, setTab] = useState<TabQuanTri>('tong_quan');
  const [moMenuMobile, setMoMenuMobile] = useState<boolean>(false);
  const [tongQuan, setTongQuan] = useState<PhanHoiTongQuanLiveChatDto | null>(null);
  const [tatCaPhienTongQuan, setTatCaPhienTongQuan] = useState<PhienLiveChatDto[]>([]);
  const [tatCaTicketTongQuan, setTatCaTicketTongQuan] = useState<TicketHoTroDto[]>([]);
  const [dangTaiTongQuan, setDangTaiTongQuan] = useState<boolean>(false);
  const [dangLamMoi, setDangLamMoi] = useState<boolean>(false);

  const [danhSachPhien, setDanhSachPhien] = useState<PhienLiveChatDto[]>([]);
  const [locTrangThaiPhien, setLocTrangThaiPhien] = useState<string>('TAT_CA');
  const [phienDangChon, setPhienDangChon] = useState<PhienLiveChatDto | null>(null);
  const [tinNhanPhien, setTinNhanPhien] = useState<TinNhanLiveChatDto[]>([]);
  const [noiDungGui, setNoiDungGui] = useState('');
  const [dangGuiTin, setDangGuiTin] = useState(false);

  // Tickets
  const [danhSachTicket, setDanhSachTicket] = useState<TicketHoTroDto[]>([]);
  const [locTrangThaiTicket, setLocTrangThaiTicket] = useState<string>('');
  const [tuKhoaTicket, setTuKhoaTicket] = useState<string>('');
  const [ticketDangSua, setTicketDangSua] = useState<TicketHoTroDto | null>(null);
  const [ghiChuTicket, setGhiChuTicket] = useState<string>('');

  const [thongBaoLoi, setThongBaoLoi] = useState<string | null>(null);
  const [wsTrangThai, setWsTrangThai] = useState<TrangThaiWS>('dang_ket_noi');

  const wsQuanTriRef = useRef<WebSocket | null>(null);
  const wsPhienRef = useRef<WebSocket | null>(null);
  const cuoiTinRef = useRef<HTMLDivElement>(null);

  const chiDuyet =
    auth?.danh_sach_vai_tro?.includes('KIEM_DUYET_QA') &&
    !auth.danh_sach_vai_tro.some((role) =>
      ['QUAN_TRI_VIEN', 'CAN_BO', 'CAN_BO_DAO_TAO'].includes(role)
    );
  const jwtToken = chiDuyet ? '' : auth?.ma_truy_cap || '';
  const ts = useTuyenSinh(!!jwtToken);
  const [qa, setQA] = useState<ThongKeQA>();
  const [luu, setLuu] = useState<{ tin: TinNhanLiveChatDto; hoi: TinNhanLiveChatDto[] }>();
  const [reload, setReload] = useState(0);
  const refreshQA = () => setReload((n) => n + 1);

  useEffect(() => {
    if (!auth) return;
    let active = true;
    if (chiDuyet) setTab('cho_ra_soat_qa');
    const load = () =>
      qaApi
        .thongKe()
        .then((v) => {
          if (active && (v.tao || v.duyet)) setQA(v);
        })
        .catch(() => {
          if (active) setQA(undefined);
        });
    load();
    const timer = qa && window.setInterval(load, 60000);
    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, [auth, reload, !!qa, chiDuyet]);

  const xuLyDangXuat = useCallback(() => {
    if (jwtToken) {
      dich_vu_api.guiHeartbeatCanBo(jwtToken, false).catch(() => {});
    }
    xoaPhienCanBo();
    setAuth(null);
    setQA(undefined);
    setLuu(undefined);
    setTongQuan(null);
    setTatCaPhienTongQuan([]);
    setTatCaTicketTongQuan([]);
    setDanhSachPhien([]);
    setDanhSachTicket([]);
    setTab('tong_quan');
    setPhienDangChon(null);
    setTinNhanPhien([]);
  }, [jwtToken]);

  const taiDuLieuTongQuan = useCallback(async () => {
    if (!jwtToken) return;
    setDangTaiTongQuan(true);
    try {
      const [tq, allPhien, allTicket] = await Promise.all([
        dich_vu_api.layTongQuanLiveChat(jwtToken),
        dich_vu_api.layDanhSachPhienQuanTri(jwtToken),
        dich_vu_api.layDanhSachTicketQuanTri(jwtToken),
      ]);
      setTongQuan(tq);
      setTatCaPhienTongQuan(allPhien);
      setTatCaTicketTongQuan(allTicket);
    } catch (err: any) {
      if (err?.response?.status === 401 || err?.response?.status === 403) {
        xuLyDangXuat();
      }
    } finally {
      setDangTaiTongQuan(false);
    }
  }, [jwtToken, xuLyDangXuat]);

  const taiDanhSachPhien = useCallback(async () => {
    if (!jwtToken) return;
    try {
      const ds = await dich_vu_api.layDanhSachPhienQuanTri(
        jwtToken,
        locTrangThaiPhien === 'TAT_CA' ? undefined : locTrangThaiPhien
      );
      setDanhSachPhien(ds);
    } catch {
      // Bỏ qua lỗi mạng tạm thời
    }
  }, [jwtToken, locTrangThaiPhien]);

  const taiDanhSachTicket = useCallback(async () => {
    if (!jwtToken) return;
    try {
      const ds = await dich_vu_api.layDanhSachTicketQuanTri(jwtToken, {
        trang_thai: locTrangThaiTicket || undefined,
        tu_khoa: tuKhoaTicket.trim() || undefined,
      });
      setDanhSachTicket(ds);
    } catch {
      // Bỏ qua lỗi mạng tạm thời
    }
  }, [jwtToken, locTrangThaiTicket, tuKhoaTicket]);

  const moChiTietPhien = useCallback(
    async (phien: PhienLiveChatDto) => {
      if (!jwtToken) return;
      try {
        const ct = await dich_vu_api.layChiTietPhienLiveChat(phien.ma_phien_ho_tro, { jwtToken });
        setPhienDangChon(ct.phien);
        setTinNhanPhien(ct.tin_nhan);
      } catch {
        setThongBaoLoi('Không thể tải chi tiết phiên trò chuyện.');
      }
    },
    [jwtToken]
  );

  // Heartbeat cán bộ online + tải dữ liệu ban đầu
  useEffect(() => {
    if (!jwtToken) return;

    dich_vu_api.guiHeartbeatCanBo(jwtToken, true).catch(() => {});
    taiDuLieuTongQuan();
    taiDanhSachPhien();
    taiDanhSachTicket();

    const timerHeartbeat = window.setInterval(() => {
      dich_vu_api.guiHeartbeatCanBo(jwtToken, true).catch(() => {});
    }, 20000);

    return () => {
      window.clearInterval(timerHeartbeat);
      dich_vu_api.guiHeartbeatCanBo(jwtToken, false).catch(() => {});
    };
  }, [jwtToken, taiDuLieuTongQuan, taiDanhSachPhien, taiDanhSachTicket]);

  // WebSocket kênh quản trị để nhận phiên mới / tin mới theo thời gian thực
  useEffect(() => {
    if (!jwtToken) return;
    let da_huy = false;
    let timer_reconnect: number | null = null;

    const ket_noi = () => {
      if (da_huy) return;
      setWsTrangThai('dang_ket_noi');
      const wsUrl = dich_vu_api.taoUrlWebSocketLiveChat('/ws/quan-tri');
      const ws = new WebSocket(wsUrl);
      wsQuanTriRef.current = ws;

      ws.onopen = () => {
        if (da_huy) {
          ws.close();
          return;
        }
        ws.send(JSON.stringify({ loai: 'AUTH', token: jwtToken }));
      };

      ws.onmessage = (ev) => {
        try {
          const d = JSON.parse(ev.data);
          if (d.loai_su_kien === 'AUTH_OK') {
            if (!da_huy) setWsTrangThai('ket_noi');
            return;
          }
        } catch {
          // Bỏ qua
        }
        taiDuLieuTongQuan();
        taiDanhSachPhien();
        taiDanhSachTicket();
      };

      ws.onclose = () => {
        if (da_huy) return;
        setWsTrangThai('ngat_ket_noi');
        timer_reconnect = window.setTimeout(ket_noi, 4000);
      };

      ws.onerror = () => ws.close();
    };

    ket_noi();

    return () => {
      da_huy = true;
      if (timer_reconnect) window.clearTimeout(timer_reconnect);
      if (wsQuanTriRef.current) {
        wsQuanTriRef.current.close();
        wsQuanTriRef.current = null;
      }
      setWsTrangThai('ngat_ket_noi');
    };
  }, [jwtToken, taiDuLieuTongQuan, taiDanhSachPhien, taiDanhSachTicket]);

  // WebSocket cho phiên đang mở bên phải
  useEffect(() => {
    if (!jwtToken || !phienDangChon) return;
    let da_huy = false;
    const wsUrl = dich_vu_api.taoUrlWebSocketLiveChat(`/ws/phien/${phienDangChon.ma_phien_ho_tro}`);
    const ws = new WebSocket(wsUrl);
    wsPhienRef.current = ws;

    ws.onopen = () => {
      if (!da_huy) {
        ws.send(JSON.stringify({ loai: 'AUTH', token: jwtToken }));
      }
    };

    ws.onmessage = (ev) => {
      if (da_huy) return;
      try {
        const data = JSON.parse(ev.data);
        if (data.loai_su_kien === 'TIN_NHAN_MOI' && data.tin_nhan) {
          const tin = data.tin_nhan as TinNhanLiveChatDto;
          setTinNhanPhien((prev) => {
            const exists = prev.some(
              (m) =>
                m.ma_tin_nhan === tin.ma_tin_nhan ||
                (tin.client_msg_id && m.client_msg_id === tin.client_msg_id)
            );
            return exists ? prev : [...prev, tin];
          });
        } else if (data.phien) {
          setPhienDangChon(data.phien as PhienLiveChatDto);
        }
      } catch {
        // Bỏ qua
      }
    };

    return () => {
      da_huy = true;
      ws.close();
      wsPhienRef.current = null;
    };
  }, [jwtToken, phienDangChon?.ma_phien_ho_tro]);

  useEffect(() => {
    cuoiTinRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [tinNhanPhien]);

  const xuLyDangNhap = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!tenDangNhap.trim() || !matKhau) return;
    setDangDangNhap(true);
    setLoiDangNhap(null);
    try {
      const res = await dich_vu_api.dangNhapCanBo(tenDangNhap.trim(), matKhau);
      luuPhienCanBo(res, ghiNhoDangNhap);
      setAuth(res);
      setMatKhau('');
      setTab('tong_quan');
      if (window.location.pathname === '/can-bo/login') {
        window.history.replaceState({}, '', '/can-bo');
      }
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      setLoiDangNhap(
        typeof detail === 'string'
          ? detail
          : 'Đăng nhập thất bại. Vui lòng kiểm tra lại tài khoản.'
      );
    } finally {
      setDangDangNhap(false);
    }
  };

  const xuLyTiepNhanPhien = async (ma_phien: string) => {
    if (!jwtToken) return;
    setThongBaoLoi(null);
    try {
      const res = await dich_vu_api.tiepNhanPhienLiveChat(jwtToken, ma_phien);
      setPhienDangChon(res.phien);
      await moChiTietPhien(res.phien);
      taiDanhSachPhien();
      taiDuLieuTongQuan();
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      setThongBaoLoi(
        typeof detail === 'string'
          ? detail
          : 'Phiên đã được cán bộ khác tiếp nhận hoặc đã đóng.'
      );
      taiDanhSachPhien();
    }
  };

  const xuLyDongPhien = async (ma_phien: string) => {
    if (!jwtToken) return;
    try {
      const res = await dich_vu_api.dongPhienLiveChat(ma_phien, { jwtToken });
      setPhienDangChon(res.phien);
      taiDanhSachPhien();
      taiDuLieuTongQuan();
    } catch {
      setThongBaoLoi('Không thể kết thúc phiên lúc này.');
    }
  };

  const xuLyGuiTinCanBo = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!jwtToken || !phienDangChon || !noiDungGui.trim() || dangGuiTin) return;
    const noiDung = noiDungGui.trim();
    setNoiDungGui('');
    setDangGuiTin(true);
    const clientMsgId = `cb_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`;
    try {
      const tin = await dich_vu_api.guiTinNhanLiveChat(phienDangChon.ma_phien_ho_tro, noiDung, {
        jwtToken,
        clientMsgId,
      });
      setTinNhanPhien((prev) => {
        const exists = prev.some(
          (m) =>
            m.ma_tin_nhan === tin.ma_tin_nhan ||
            (tin.client_msg_id && m.client_msg_id === tin.client_msg_id)
        );
        return exists ? prev : [...prev, tin];
      });
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      setThongBaoLoi(typeof detail === 'string' ? detail : 'Không thể gửi tin nhắn.');
    } finally {
      setDangGuiTin(false);
    }
  };

  const xuLyCapNhatTicket = async (
    ma_ticket: string,
    du_lieu: { trang_thai?: string; muc_do_uu_tien?: string; ghi_chu_noi_bo?: string }
  ) => {
    if (!jwtToken) return;
    try {
      const updated = await dich_vu_api.capNhatTicketQuanTri(jwtToken, ma_ticket, du_lieu);
      setDanhSachTicket((prev) => prev.map((t) => (t.ma_ticket === ma_ticket ? updated : t)));
      if (ticketDangSua?.ma_ticket === ma_ticket) {
        setTicketDangSua(null);
      }
      taiDuLieuTongQuan();
    } catch {
      setThongBaoLoi('Không thể cập nhật ticket.');
    }
  };

  const xuLyLamMoiToanBo = async () => {
    setDangLamMoi(true);
    try {
      if (tab === 'tai_lieu' || tab === 'ho_so') {
        setReload((n) => n + 1);
      } else if (tab === 'cho_ra_soat_qa') {
        refreshQA();
      }
      await Promise.all([taiDuLieuTongQuan(), taiDanhSachPhien(), taiDanhSachTicket()]);
    } finally {
      window.setTimeout(() => setDangLamMoi(false), 260);
    }
  };

  // === MÀN HÌNH ĐĂNG NHẬP CÁN BỘ UTT (THEO MOCKUP 1) ===
  if (!auth) {
    return (
      <TrangDangNhapCanBo
        tenDangNhap={tenDangNhap}
        setTenDangNhap={setTenDangNhap}
        matKhau={matKhau}
        setMatKhau={setMatKhau}
        ghiNho={ghiNhoDangNhap}
        setGhiNho={setGhiNhoDangNhap}
        dangDangNhap={dangDangNhap}
        loiDangNhap={loiDangNhap}
        onSubmit={xuLyDangNhap}
      />
    );
  }

  const soChoTiepNhan =
    tongQuan?.cho_tiep_nhan ??
    tatCaPhienTongQuan.filter((p) => p.trang_thai === 'CHO_TIEP_NHAN').length;

  const danhMucMenu = [
    { id: 'tong_quan' as TabQuanTri, ten: 'Tổng quan', icon: LayoutDashboard },
    {
      id: 'live_chat' as TabQuanTri,
      ten: 'Live Chat',
      icon: MessageSquareMore,
      badge: soChoTiepNhan,
    },
    { id: 'tickets' as TabQuanTri, ten: 'Quản lý Tickets', icon: Ticket },
    ...(ts ? [{ id: 'ho_so' as TabQuanTri, ten: 'Hồ sơ tuyển sinh', icon: GraduationCap }] : []),
    { id: 'tai_lieu' as TabQuanTri, ten: 'Kho Tài liệu', icon: BookOpen },
    ...(qa
      ? [
          {
            id: 'cho_ra_soat_qa' as TabQuanTri,
            ten: 'Chờ rà soát QA',
            icon: ShieldCheck,
            badge: qa.cho_ra_soat,
          },
        ]
      : []),
  ].filter((item) => !chiDuyet || item.id === 'cho_ra_soat_qa');

  return (
    <div className="min-h-screen bg-[#F1F5F9] flex flex-col text-[#0E3B6E] font-sans">
      {/* 1. TOP STRIP NAVY MẢNH SÁT MÉP TRÊN */}
      <div className="h-2 bg-[#0E3B6E] shrink-0" />

      {/* 2. TOP HEADER BAR TRẮNG (LOGO TRƯỜNG + LÀM MỚI + XIN CHÀO CÁN BỘ) */}
      <header className="bg-white border-b-2 border-[#F26522] px-3 sm:px-6 h-16 flex items-center justify-between gap-3 shrink-0 z-30 shadow-2xs">
        <div className="flex items-center gap-2.5 min-w-0">
          <button
            type="button"
            onClick={() => setMoMenuMobile((prev) => !prev)}
            className="p-2 rounded-lg border border-slate-200 text-[#0E3B6E] hover:border-[#F26522] md:hidden cursor-pointer shrink-0"
            aria-label="Mở menu điều hành"
          >
            {moMenuMobile ? <X className="w-4 h-4" /> : <Menu className="w-4 h-4" />}
          </button>
          <NhanDienTruongUTT gon />
        </div>

        <div className="flex items-center gap-2.5 sm:gap-3 shrink-0">
          <button
            type="button"
            onClick={xuLyLamMoiToanBo}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#CBD5E1] bg-white hover:border-[#F26522] hover:text-[#F26522] text-slate-700 text-xs font-semibold transition-colors cursor-pointer"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${dangLamMoi ? 'animate-spin text-[#F26522]' : ''}`} />
            <span className="whitespace-nowrap">Làm mới</span>
          </button>

          <div className="hidden sm:inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-100 border border-[#E2E8F0] text-xs text-slate-600">
            <span className="w-5 h-5 rounded-full bg-slate-200 text-[#0E3B6E] flex items-center justify-center shrink-0">
              <User className="w-3 h-3" />
            </span>
            <span className="whitespace-nowrap">
              Xin chào, <strong className="text-[#0E3B6E]">{auth.ho_va_ten}</strong>
            </span>
          </div>
        </div>
      </header>

      {/* 3. KHUNG THÂN CHÍNH: SIDEBAR NAVY TRÁI + NỘI DUNG #F1F5F9 */}
      <div className="flex-1 flex min-h-0 relative">
        {/* NỀN MỜ MOBILE KHI MỞ SIDEBAR */}
        {moMenuMobile && (
          <div
            className="fixed inset-0 bg-slate-900/45 z-30 md:hidden"
            onClick={() => setMoMenuMobile(false)}
          />
        )}

        {/* SIDEBAR TRÁI (#0E3B6E, ~240px) */}
        <aside
          className={`fixed inset-y-0 left-0 z-40 w-[240px] bg-[#0E3B6E] text-white flex flex-col justify-between shrink-0 overflow-hidden transform transition-transform duration-200 md:static md:translate-x-0 ${
            moMenuMobile ? 'translate-x-0' : '-translate-x-full'
          }`}
        >
          {/* Họa tiết watermark cây cầu mờ phía dưới nền sidebar */}
          <div className="pointer-events-none select-none absolute bottom-28 -left-4 right-0 opacity-[0.11]">
            <HoaTietCauUTT className="w-64 h-24" mau="#FFFFFF" />
          </div>

          <div className="relative z-10 flex-1 flex flex-col min-h-0 overflow-y-auto">
            {/* Brand trên cùng sidebar */}
            <div className="px-5 py-4 border-b border-white/10">
              <div className="flex items-center justify-between gap-2">
                <div className="min-w-0">
                  <div className="font-extrabold text-sm uppercase tracking-wide text-white truncate">
                    UTT AI ASSISTANT
                  </div>
                  <div className="text-[11px] text-blue-200/80 truncate mt-0.5">
                    Điều hành Tư vấn Trực tuyến
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => setMoMenuMobile(false)}
                  aria-label="Đóng menu"
                  className="p-1 rounded-lg text-blue-200 hover:text-white hover:bg-white/10 md:hidden cursor-pointer"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>

            {/* Nhóm DANH MỤC ĐIỀU HÀNH */}
            <div className="px-3 py-4">
              <div className="px-2.5 mb-2.5 text-[10px] font-bold uppercase tracking-wider text-blue-200/65">
                DANH MỤC ĐIỀU HÀNH
              </div>
              <nav className="space-y-1">
                {danhMucMenu.map((item) => {
                  const Icon = item.icon;
                  const active = tab === item.id;
                  return (
                    <button
                      key={item.id}
                      type="button"
                      onClick={() => {
                        setTab(item.id);
                        setMoMenuMobile(false);
                      }}
                      className={`w-full px-3 py-2.5 rounded-lg flex items-center justify-between text-xs transition-colors cursor-pointer ${
                        active
                          ? 'bg-[#F26522] text-white font-bold shadow-xs'
                          : 'text-blue-100/90 hover:bg-white/10 hover:text-white font-medium'
                      }`}
                    >
                      <span className="flex items-center gap-2.5 min-w-0">
                        <Icon className="w-4 h-4 shrink-0" />
                        <span className="truncate">{item.ten}</span>
                      </span>
                      {typeof item.badge === 'number' && item.badge > 0 && (
                        <span
                          className={`min-w-[20px] h-[20px] px-1.5 rounded-full inline-flex items-center justify-center text-[10px] font-bold tabular-nums ${
                            active
                              ? 'bg-white text-[#F26522]'
                              : 'bg-[#F26522] text-white'
                          }`}
                        >
                          {item.badge}
                        </span>
                      )}
                    </button>
                  );
                })}
              </nav>
            </div>
          </div>

          {/* Đáy sidebar: Cổng Tư vấn Sinh viên + Khối tài khoản cán bộ */}
          <div className="relative z-10 p-3 border-t border-white/10 bg-[#0B315C]/75 space-y-2.5">
            <a
              href="/"
              className="w-full px-3 py-2 rounded-lg border border-white/25 hover:border-white/55 hover:bg-white/10 text-xs font-medium text-white flex items-center justify-center gap-2 transition-colors"
            >
              <ExternalLink className="w-3.5 h-3.5" />
              <span>Cổng Tư vấn Sinh viên</span>
            </a>

            <div className="flex items-center justify-between gap-2 px-2 py-2 rounded-lg bg-white/5 border border-white/10">
              <div className="flex items-center gap-2.5 min-w-0">
                <div className="w-8 h-8 rounded-full bg-white/15 border border-white/25 flex items-center justify-center text-white shrink-0">
                  <User className="w-4 h-4" />
                </div>
                <div className="min-w-0">
                  <div className="text-xs font-bold text-white truncate">{auth.ho_va_ten}</div>
                  <div className="flex items-center gap-1.5 text-[10.5px] text-emerald-300 font-medium">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                    <span>Cán bộ trực tuyến</span>
                  </div>
                </div>
              </div>
              <button
                type="button"
                onClick={xuLyDangXuat}
                className="p-1.5 rounded-lg text-blue-200 hover:text-white hover:bg-rose-500/80 transition-colors cursor-pointer shrink-0"
                title="Đăng xuất"
                aria-label="Đăng xuất"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          </div>
        </aside>

        {/* NỘI DUNG CHÍNH (#F1F5F9) */}
        <main className="flex-1 flex flex-col min-w-0 bg-[#F1F5F9]">
          {thongBaoLoi && (
            <div className="mx-4 sm:mx-6 mt-4 p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center justify-between gap-3">
              <span>{thongBaoLoi}</span>
              <button
                type="button"
                onClick={() => setThongBaoLoi(null)}
                className="font-bold hover:underline cursor-pointer shrink-0"
              >
                Đóng
              </button>
            </div>
          )}

          {/* SUB-HEADER CHO CÁC TAB CON (GIỮ ĐỒNG BỘ PHONG CÁCH & TRẠNG THÁI WS) */}
          {tab !== 'tong_quan' && (
            <div className="px-4 sm:px-6 pt-4 pb-1 flex flex-wrap items-center justify-between gap-2">
              <div>
                <h1 className="text-base sm:text-lg font-extrabold text-[#0E3B6E] tracking-tight">
                  {tab === 'live_chat' && 'Live Chat Hỗ trợ Người học & Thí sinh'}
                  {tab === 'tickets' && 'Quản lý Ticket Hỗ trợ'}
                  {tab === 'ho_so' && 'Hồ sơ tuyển sinh'}
                  {tab === 'tai_lieu' && 'Kho Tài liệu & Văn bản Pháp quy UTT'}
                  {tab === 'cho_ra_soat_qa' && 'Chờ rà soát QA'}
                </h1>
                <div className="w-12 h-[3px] bg-[#F26522] rounded-full mt-1" />
              </div>

              <span
                className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-semibold border ${
                  wsTrangThai === 'ket_noi'
                    ? 'bg-emerald-50 border-emerald-200 text-emerald-700'
                    : wsTrangThai === 'dang_ket_noi'
                    ? 'bg-amber-50 border-amber-200 text-amber-700'
                    : 'bg-slate-200/80 border-slate-300 text-slate-600'
                }`}
              >
                <span
                  className={`w-1.5 h-1.5 rounded-full ${
                    wsTrangThai === 'ket_noi'
                      ? 'bg-emerald-500 animate-pulse'
                      : wsTrangThai === 'dang_ket_noi'
                      ? 'bg-amber-500 animate-pulse'
                      : 'bg-slate-400'
                  }`}
                />
                <span>
                  {wsTrangThai === 'ket_noi'
                    ? 'Realtime WS đang bật'
                    : wsTrangThai === 'dang_ket_noi'
                    ? 'Đang kết nối lại WS...'
                    : 'Đồng bộ HTTP'}
                </span>
              </span>
            </div>
          )}

          {/* TAB 1: TỔNG QUAN (DASHBOARD MOCKUP 2) */}
          {tab === 'tong_quan' && (
            <TongQuanCanBo
              tongQuan={tongQuan}
              tatCaPhien={tatCaPhienTongQuan}
              tatCaTicket={tatCaTicketTongQuan}
              dangTai={dangTaiTongQuan}
              wsTrangThai={wsTrangThai}
              coHoSoTuyenSinh={Boolean(ts)}
              qa={qa}
              onMoPhienLiveChat={(phien) => {
                setLocTrangThaiPhien('TAT_CA');
                setTab('live_chat');
                moChiTietPhien(phien);
              }}
              onChuyenTab={(tabMoi, locTicket) => {
                if (tabMoi === 'tickets' && typeof locTicket === 'string') {
                  setLocTrangThaiTicket(locTicket);
                }
                setTab(tabMoi);
              }}
            />
          )}

          {/* TAB 2: LIVE CHAT */}
          {tab === 'live_chat' && (
            <div className="flex-1 flex flex-col md:flex-row overflow-hidden p-4 sm:px-6 gap-4 min-h-[540px]">
              {/* DANH SÁCH PHIÊN BÊN TRÁI */}
              <div className="w-full md:w-80 max-h-64 md:max-h-[calc(100vh-200px)] bg-white rounded-xl border border-[#E2E8F0] shadow-xs flex flex-col overflow-hidden shrink-0">
                <div className="p-3.5 border-b border-[#E2E8F0] space-y-2.5">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-xs text-[#0E3B6E]">
                      Hội thoại hỗ trợ ({danhSachPhien.length})
                    </span>
                  </div>
                  <div className="flex flex-wrap gap-1">
                    {[
                      { ma: 'TAT_CA', ten: 'Tất cả' },
                      { ma: 'CHO_TIEP_NHAN', ten: 'Chờ nhận' },
                      { ma: 'DANG_TU_VAN', ten: 'Đang chat' },
                      { ma: 'DA_KET_THUC', ten: 'Đã đóng' },
                    ].map((f) => (
                      <button
                        key={f.ma}
                        type="button"
                        onClick={() => setLocTrangThaiPhien(f.ma)}
                        className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold transition-colors cursor-pointer ${
                          locTrangThaiPhien === f.ma
                            ? 'bg-[#F26522] text-white'
                            : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                        }`}
                      >
                        {f.ten}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="flex-1 overflow-y-auto divide-y divide-slate-100">
                  {danhSachPhien.length === 0 ? (
                    <div className="p-8 text-center text-xs text-slate-400">
                      Chưa có phiên hỗ trợ nào trong mục này.
                    </div>
                  ) : (
                    danhSachPhien.map((p) => {
                      const dangChon = phienDangChon?.ma_phien_ho_tro === p.ma_phien_ho_tro;
                      const tt =
                        NHAN_TRANG_THAI_PHIEN[p.trang_thai] || NHAN_TRANG_THAI_PHIEN.CHO_TIEP_NHAN;
                      return (
                        <button
                          key={p.ma_phien_ho_tro}
                          type="button"
                          onClick={() => moChiTietPhien(p)}
                          className={`w-full p-3 text-left transition-colors cursor-pointer ${
                            dangChon
                              ? 'bg-orange-50/80 border-l-4 border-[#F26522]'
                              : 'hover:bg-slate-50'
                          }`}
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="font-bold text-xs text-[#0E3B6E] truncate flex items-center gap-1.5">
                              {p.trang_thai === 'CHO_TIEP_NHAN' && (
                                <span className="w-2 h-2 rounded-full bg-[#F26522] shrink-0" />
                              )}
                              {p.ten_nguoi_yeu_cau || p.ma_hien_thi}
                            </span>
                            <span
                              className={`px-2 py-0.5 rounded-full text-[10px] font-semibold border ${tt.mau}`}
                            >
                              {tt.nhan}
                            </span>
                          </div>
                          <div className="text-[11px] text-slate-500 mt-1 truncate">
                            {p.chu_de_ho_tro || p.ma_hien_thi}
                          </div>
                          <div className="text-[10px] text-slate-400 mt-1 flex items-center justify-between">
                            <span>{p.doi_tuong}</span>
                            <span>
                              {new Date(p.thoi_gian_tao).toLocaleTimeString('vi-VN', {
                                hour: '2-digit',
                                minute: '2-digit',
                              })}
                            </span>
                          </div>
                        </button>
                      );
                    })
                  )}
                </div>
              </div>

              {/* KHUNG CHAT BÊN PHẢI */}
              <div className="flex-1 md:max-h-[calc(100vh-200px)] bg-white rounded-xl border border-[#E2E8F0] shadow-xs flex flex-col overflow-hidden">
                {phienDangChon ? (
                  <>
                    <div className="px-4 py-3 border-b border-[#E2E8F0] flex flex-wrap items-center justify-between gap-3">
                      <div>
                        <div className="font-bold text-sm text-[#0E3B6E]">
                          {phienDangChon.ten_nguoi_yeu_cau}{' '}
                          <span className="text-xs font-normal text-slate-500">
                            ({phienDangChon.doi_tuong})
                          </span>
                        </div>
                        <div className="text-xs text-slate-500">
                          {phienDangChon.trang_thai === 'CHO_TIEP_NHAN' &&
                            'Đang chờ cán bộ tiếp nhận'}
                          {phienDangChon.trang_thai === 'DANG_TU_VAN' &&
                            `Đang tư vấn bởi ${phienDangChon.ten_can_bo_phu_trach || auth.ho_va_ten}`}
                          {phienDangChon.trang_thai === 'DA_KET_THUC' &&
                            'Cuộc trò chuyện đã kết thúc'}
                        </div>
                      </div>

                      <div className="flex items-center gap-2">
                        {phienDangChon.trang_thai === 'CHO_TIEP_NHAN' && (
                          <button
                            type="button"
                            onClick={() => xuLyTiepNhanPhien(phienDangChon.ma_phien_ho_tro)}
                            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-[#F26522] hover:bg-[#DC5617] text-white text-xs font-bold cursor-pointer transition-colors"
                          >
                            <UserCheck className="w-3.5 h-3.5" />
                            <span>Tiếp nhận tư vấn</span>
                          </button>
                        )}
                        {phienDangChon.trang_thai !== 'DA_KET_THUC' && (
                          <button
                            type="button"
                            onClick={() => xuLyDongPhien(phienDangChon.ma_phien_ho_tro)}
                            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold cursor-pointer transition-colors"
                          >
                            <PhoneOff className="w-3.5 h-3.5" />
                            <span>Đóng phiên</span>
                          </button>
                        )}
                      </div>
                    </div>

                    <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-[#F8FAFC]">
                      {tinNhanPhien.map((msg) => {
                        if (msg.nguoi_gui_loai === 'HE_THONG') {
                          return (
                            <div key={msg.ma_tin_nhan} className="flex justify-center">
                              <span className="px-3 py-1 rounded-full bg-slate-200 text-slate-700 text-[11px] font-medium">
                                {msg.noi_dung}
                              </span>
                            </div>
                          );
                        }
                        const laCanBo = msg.nguoi_gui_loai === 'CAN_BO';
                        const laAI = msg.nguoi_gui_loai === 'TRO_LY_AI';
                        return (
                          <div
                            key={msg.ma_tin_nhan}
                            className={`flex ${laCanBo ? 'justify-end' : 'justify-start'}`}
                          >
                            <div
                              className={`max-w-[75%] rounded-2xl px-3.5 py-2.5 text-xs shadow-xs ${
                                laCanBo
                                  ? 'bg-[#0E3B6E] text-white rounded-tr-xs'
                                  : laAI
                                  ? 'bg-slate-100 text-slate-700 border border-[#E2E8F0] rounded-tl-xs'
                                  : 'bg-white text-[#0E3B6E] border border-[#E2E8F0] rounded-tl-xs'
                              }`}
                            >
                              {!laCanBo && (
                                <div className="text-[10px] font-bold mb-1 text-slate-500 flex items-center gap-1">
                                  {laAI && <Bot className="w-3 h-3 text-[#F26522]" />}
                                  <span>
                                    {laAI
                                      ? 'UTT AI Assistant (Lịch sử trước chuyển tiếp)'
                                      : msg.ten_nguoi_gui || phienDangChon.ten_nguoi_yeu_cau}
                                  </span>
                                </div>
                              )}
                              <p className="whitespace-pre-line leading-relaxed">{msg.noi_dung}</p>
                              {laCanBo && qa?.tao && (
                                <button
                                  type="button"
                                  className="mt-2 text-xs font-semibold text-orange-200 hover:underline cursor-pointer"
                                  onClick={() =>
                                    setLuu({
                                      tin: msg,
                                      hoi: tinNhanPhien
                                        .slice(0, tinNhanPhien.indexOf(msg))
                                        .filter(
                                          (t) =>
                                            t.nguoi_gui_loai === 'NGUOI_DUNG' &&
                                            t.phien_ho_tro_id === msg.phien_ho_tro_id
                                        )
                                        .reverse(),
                                    })
                                  }
                                >
                                  + Lưu vào kho chờ duyệt
                                </button>
                              )}
                              <div
                                className={`text-[10px] mt-1 ${
                                  laCanBo ? 'text-blue-200 text-right' : 'text-slate-400'
                                }`}
                              >
                                {new Date(msg.thoi_gian_gui).toLocaleTimeString('vi-VN', {
                                  hour: '2-digit',
                                  minute: '2-digit',
                                })}
                              </div>
                            </div>
                          </div>
                        );
                      })}
                      <div ref={cuoiTinRef} />
                    </div>

                    <form
                      onSubmit={xuLyGuiTinCanBo}
                      className="p-3 border-t border-[#E2E8F0] bg-white flex items-center gap-2"
                    >
                      <input
                        type="text"
                        value={noiDungGui}
                        onChange={(e) => setNoiDungGui(e.target.value)}
                        disabled={phienDangChon.trang_thai !== 'DANG_TU_VAN' || dangGuiTin}
                        placeholder={
                          phienDangChon.trang_thai === 'CHO_TIEP_NHAN'
                            ? 'Nhấn "Tiếp nhận tư vấn" trước khi trả lời...'
                            : phienDangChon.trang_thai === 'DA_KET_THUC'
                            ? 'Cuộc trò chuyện đã kết thúc. Không thể gửi thêm tin nhắn.'
                            : 'Nhập nội dung trả lời sinh viên...'
                        }
                        className="flex-1 px-4 py-2 text-xs rounded-full bg-slate-50 border border-[#E2E8F0] focus:outline-none focus:border-[#F26522] disabled:bg-slate-100"
                      />
                      <button
                        type="submit"
                        disabled={
                          phienDangChon.trang_thai !== 'DANG_TU_VAN' ||
                          !noiDungGui.trim() ||
                          dangGuiTin
                        }
                        className="w-9 h-9 rounded-full bg-[#F26522] hover:bg-[#DC5617] disabled:opacity-40 text-white flex items-center justify-center cursor-pointer transition-colors"
                      >
                        <Send className="w-4 h-4" />
                      </button>
                    </form>
                  </>
                ) : (
                  <div className="flex-1 flex flex-col items-center justify-center text-slate-400 text-xs p-8">
                    <MessageSquareMore className="w-10 h-10 mb-2 text-slate-300" />
                    <p>Chọn một phiên hỗ trợ ở danh sách bên trái để xem lịch sử và tư vấn.</p>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* TAB 3: QUẢN LÝ TICKETS */}
          {tab === 'tickets' && (
            <div className="p-4 sm:p-6 space-y-4">
              <div className="bg-white p-4 rounded-xl border border-[#E2E8F0] shadow-xs flex flex-wrap items-center gap-3">
                <div className="relative flex-1 min-w-[220px]">
                  <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
                  <input
                    type="text"
                    value={tuKhoaTicket}
                    onChange={(e) => setTuKhoaTicket(e.target.value)}
                    placeholder="Tìm theo mã ticket, tiêu đề, mô tả..."
                    className="w-full pl-9 pr-3 py-2 text-xs rounded-lg border border-[#E2E8F0] focus:outline-none focus:border-[#F26522]"
                  />
                </div>
                <select
                  value={locTrangThaiTicket}
                  onChange={(e) => setLocTrangThaiTicket(e.target.value)}
                  className="px-3 py-2 text-xs rounded-lg border border-[#E2E8F0] bg-white focus:outline-none focus:border-[#F26522]"
                >
                  <option value="">Tất cả trạng thái</option>
                  <option value="MOI">Mới</option>
                  <option value="DANG_XU_LY">Đang xử lý</option>
                  <option value="DA_GIAI_QUYET">Đã giải quyết</option>
                  <option value="DA_DONG">Đã đóng</option>
                </select>
                <button
                  type="button"
                  onClick={taiDanhSachTicket}
                  className="px-4 py-2 rounded-lg bg-[#0E3B6E] hover:bg-[#144A8A] text-white text-xs font-semibold cursor-pointer transition-colors"
                >
                  Lọc
                </button>
              </div>

              <div className="bg-white rounded-xl border border-[#E2E8F0] shadow-xs overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-50 border-b border-[#E2E8F0] text-[#0E3B6E]">
                    <tr>
                      <th className="p-3 font-bold">Mã Ticket</th>
                      <th className="p-3 font-bold">Tiêu đề &amp; Đối tượng</th>
                      <th className="p-3 font-bold">Mức độ</th>
                      <th className="p-3 font-bold">Trạng thái</th>
                      <th className="p-3 font-bold">Cán bộ phụ trách</th>
                      <th className="p-3 font-bold">Thao tác</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {danhSachTicket.map((t) => {
                      const tt = NHAN_TRANG_THAI_TICKET[t.trang_thai] || NHAN_TRANG_THAI_TICKET.MOI;
                      return (
                        <tr key={t.ma_ticket} className="hover:bg-slate-50">
                          <td className="p-3 font-bold text-[#F26522] whitespace-nowrap">
                            {t.ma_ticket_hien_thi}
                          </td>
                          <td className="p-3">
                            <div className="font-semibold text-[#0E3B6E]">{t.tieu_de}</div>
                            <div className="text-[11px] text-slate-500 line-clamp-1">{t.mo_ta}</div>
                          </td>
                          <td className="p-3">
                            <select
                              value={t.muc_do_uu_tien}
                              onChange={(e) =>
                                xuLyCapNhatTicket(t.ma_ticket, { muc_do_uu_tien: e.target.value })
                              }
                              className="px-2 py-1 rounded-lg border border-[#E2E8F0] text-[11px] bg-white"
                            >
                              <option value="THAP">Thấp</option>
                              <option value="TRUNG_BINH">Trung bình</option>
                              <option value="CAO">Cao</option>
                            </select>
                          </td>
                          <td className="p-3">
                            <select
                              value={t.trang_thai}
                              onChange={(e) =>
                                xuLyCapNhatTicket(t.ma_ticket, { trang_thai: e.target.value })
                              }
                              className={`px-2 py-1 rounded-lg text-[11px] font-semibold border border-[#E2E8F0] ${tt.mau}`}
                            >
                              <option value="MOI">Mới</option>
                              <option value="DANG_XU_LY">Đang xử lý</option>
                              <option value="DA_GIAI_QUYET">Đã giải quyết</option>
                              <option value="DA_DONG">Đã đóng</option>
                            </select>
                          </td>
                          <td className="p-3 text-slate-600">
                            {t.ten_can_bo_phu_trach || 'Chưa phân công'}
                          </td>
                          <td className="p-3">
                            <button
                              type="button"
                              onClick={() => {
                                setTicketDangSua(t);
                                setGhiChuTicket(t.ghi_chu_noi_bo || '');
                              }}
                              className="px-2.5 py-1 rounded-lg border border-[#E2E8F0] hover:border-[#F26522] hover:text-[#F26522] text-[11px] font-semibold cursor-pointer transition-colors"
                            >
                              Ghi chú
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                    {danhSachTicket.length === 0 && (
                      <tr>
                        <td colSpan={6} className="p-8 text-center text-slate-400">
                          Không có ticket nào phù hợp bộ lọc.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>

              {ticketDangSua && (
                <div className="fixed inset-0 bg-slate-900/40 flex items-center justify-center p-4 z-50">
                  <div className="bg-white rounded-xl border border-[#E2E8F0] max-w-md w-full p-5 space-y-3 shadow-xl">
                    <div className="font-bold text-sm text-[#0E3B6E]">
                      Ghi chú nội bộ — {ticketDangSua.ma_ticket_hien_thi}
                    </div>
                    <textarea
                      rows={4}
                      value={ghiChuTicket}
                      onChange={(e) => setGhiChuTicket(e.target.value)}
                      placeholder="Nhập ghi chú xử lý nội bộ..."
                      className="w-full p-3 text-xs rounded-lg border border-[#E2E8F0] focus:outline-none focus:border-[#F26522]"
                    />
                    <div className="flex justify-end gap-2">
                      <button
                        type="button"
                        onClick={() => setTicketDangSua(null)}
                        className="px-3 py-1.5 rounded-lg border border-[#E2E8F0] text-xs cursor-pointer"
                      >
                        Hủy
                      </button>
                      <button
                        type="button"
                        onClick={() =>
                          xuLyCapNhatTicket(ticketDangSua.ma_ticket, {
                            ghi_chu_noi_bo: ghiChuTicket,
                          })
                        }
                        className="px-4 py-1.5 rounded-lg bg-[#F26522] hover:bg-[#DC5617] text-white text-xs font-bold cursor-pointer"
                      >
                        Lưu ghi chú
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* TAB 4: HỒ SƠ TUYỂN SINH */}
          {tab === 'ho_so' && ts && (
            <div className="p-2 sm:p-4">
              <React.Suspense fallback={<p className="p-5 text-xs text-slate-500">Đang tải hồ sơ…</p>}>
                <QuanLyHoSoTuyenSinh config={ts} token={jwtToken} rev={reload} />
              </React.Suspense>
            </div>
          )}

          {/* TAB 5: KHO TÀI LIỆU */}
          {tab === 'tai_lieu' && (
            <div className="flex-1 overflow-y-auto p-2 sm:p-4">
              <QuanLyTaiLieu rev={reload} roles={auth.danh_sach_vai_tro} />
            </div>
          )}

          {/* TAB 6: CHỜ RÀ SOÁT QA & MODAL LƯU ĐỀ XUẤT */}
          <React.Suspense fallback={<p className="p-4 text-xs text-slate-500">Đang mở đề xuất…</p>}>
            {luu && qa?.tao && (
              <LuuDeXuat
                {...luu}
                dong={() => setLuu(undefined)}
                xong={() => {
                  setLuu(undefined);
                  refreshQA();
                  setTab('cho_ra_soat_qa');
                }}
              />
            )}
            {tab === 'cho_ra_soat_qa' &&
              (qa ? (
                <div className="flex-1 flex flex-col min-h-0 p-2 sm:p-4">
                  <QuanLyChoRaSoatQA
                    quyen={qa}
                    refresh={refreshQA}
                    rev={reload}
                    admin={auth.danh_sach_vai_tro.includes('QUAN_TRI_VIEN')}
                  />
                </div>
              ) : (
                <p className="p-6 text-sm text-slate-600">
                  Hàng đợi chưa khả dụng. Hãy bấm Làm mới để thử lại.
                </p>
              ))}
          </React.Suspense>
        </main>
      </div>

      {/* 4. FOOTER ĐÁY NAVY + VIỀN CAM */}
      <footer className="bg-[#0E3B6E] border-t-2 border-[#F26522] py-2.5 px-4 text-center text-white text-[11px] font-bold uppercase tracking-wider shrink-0">
        TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GIAO THÔNG VẬN TẢI
      </footer>
    </div>
  );
};
