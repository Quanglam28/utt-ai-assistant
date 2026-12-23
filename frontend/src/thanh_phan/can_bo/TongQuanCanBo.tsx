import React, { useMemo, useState } from 'react';
import {
  Clock,
  MessageSquareMore,
  CheckCircle2,
  Ticket,
  Users,
  CornerUpLeft,
  ChevronRight,
  GraduationCap,
  BookOpen,
  ShieldCheck,
  User,
} from 'lucide-react';
import type {
  PhanHoiTongQuanLiveChatDto,
  PhienLiveChatDto,
  TicketHoTroDto,
  ThongKeQA,
} from '../../kieu_du_lieu/mo_hinh';

export type TrangThaiWS = 'ket_noi' | 'dang_ket_noi' | 'ngat_ket_noi';

interface Props {
  tongQuan: PhanHoiTongQuanLiveChatDto | null;
  tatCaPhien: PhienLiveChatDto[];
  tatCaTicket: TicketHoTroDto[];
  dangTai: boolean;
  wsTrangThai: TrangThaiWS;
  coHoSoTuyenSinh: boolean;
  qa?: ThongKeQA;
  onMoPhienLiveChat: (phien: PhienLiveChatDto) => void;
  onChuyenTab: (
    tab: 'tong_quan' | 'live_chat' | 'tickets' | 'ho_so' | 'tai_lieu' | 'cho_ra_soat_qa',
    locTicket?: string
  ) => void;
}

interface DiemThoiGian {
  nhan: string;
  cho: number;
  dang: number;
  xong: number;
}

const formatNgayVN = (iso: string): string => {
  try {
    return new Intl.DateTimeFormat('vi-VN', {
      timeZone: 'Asia/Ho_Chi_Minh',
      day: '2-digit',
      month: '2-digit',
    }).format(new Date(iso));
  } catch {
    return '--/--';
  }
};

const formatGioVN = (iso: string): string => {
  try {
    return new Intl.DateTimeFormat('vi-VN', {
      timeZone: 'Asia/Ho_Chi_Minh',
      hour: '2-digit',
      minute: '2-digit',
    }).format(new Date(iso));
  } catch {
    return '--:--';
  }
};

const formatKeyNgayVN = (iso: string): string => {
  try {
    const parts = new Intl.DateTimeFormat('en-CA', {
      timeZone: 'Asia/Ho_Chi_Minh',
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    }).format(new Date(iso));
    return parts;
  } catch {
    return '0000-00-00';
  }
};

const formatKeyGioVN = (iso: string): { sortKey: string; nhan: string } => {
  try {
    const d = new Date(iso);
    const hour = new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Asia/Ho_Chi_Minh',
      hour: '2-digit',
      hour12: false,
    }).format(d);
    const dayKey = formatKeyNgayVN(iso);
    return { sortKey: `${dayKey}-${hour}`, nhan: `${hour}:00` };
  } catch {
    return { sortKey: '0000-00-00-00', nhan: '00:00' };
  }
};

/**
 * Dựng đường cong mượt monotone (Fritsch-Carlson) giới hạn trong [minY, maxY] để không bao giờ võng xuống dưới trục 0.
 */
function taoDuongCong(
  points: { x: number; y: number }[],
  minY: number,
  maxY: number
): string {
  if (points.length === 0) return '';
  if (points.length === 1) return `M ${points[0].x} ${points[0].y}`;

  const clamp = (v: number) => Math.max(minY, Math.min(maxY, v));
  const n = points.length;
  const d: number[] = [];
  const dx: number[] = [];
  for (let i = 0; i < n - 1; i++) {
    const h = points[i + 1].x - points[i].x || 1;
    dx.push(h);
    d.push((points[i + 1].y - points[i].y) / h);
  }

  const m: number[] = new Array(n).fill(0);
  m[0] = d[0];
  m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) {
    if (d[i - 1] * d[i] <= 0) {
      m[i] = 0;
    } else {
      m[i] = (d[i - 1] + d[i]) / 2;
    }
  }

  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) {
      m[i] = 0;
      m[i + 1] = 0;
    } else {
      const a = m[i] / d[i];
      const b = m[i + 1] / d[i];
      const s = a * a + b * b;
      if (s > 9) {
        const tau = 3 / Math.sqrt(s);
        m[i] = tau * a * d[i];
        m[i + 1] = tau * b * d[i];
      }
    }
  }

  let path = `M ${points[0].x.toFixed(1)} ${points[0].y.toFixed(1)}`;
  for (let i = 0; i < n - 1; i++) {
    const h = dx[i];
    const cp1x = points[i].x + h / 3;
    const cp1y = clamp(points[i].y + (m[i] * h) / 3);
    const cp2x = points[i + 1].x - h / 3;
    const cp2y = clamp(points[i + 1].y - (m[i + 1] * h) / 3);
    path += ` C ${cp1x.toFixed(1)} ${cp1y.toFixed(1)}, ${cp2x.toFixed(1)} ${cp2y.toFixed(1)}, ${points[i + 1].x.toFixed(1)} ${points[i + 1].y.toFixed(1)}`;
  }
  return path;
}

export const TongQuanCanBo: React.FC<Props> = ({
  tongQuan,
  tatCaPhien,
  tatCaTicket,
  dangTai,
  wsTrangThai,
  coHoSoTuyenSinh,
  qa,
  onMoPhienLiveChat,
  onChuyenTab,
}) => {
  const [diemHover, setDiemHover] = useState<number | null>(null);

  // 1. Tổng hợp chuỗi thời gian THỰC TẾ từ timestamp của các phiên Live Chat trong DB
  const { duLieuBieuDo, nhanCheDoGom } = useMemo(() => {
    if (tatCaPhien.length === 0) {
      return { duLieuBieuDo: [] as DiemThoiGian[], nhanCheDoGom: '' };
    }
    const ngaySet = new Set(tatCaPhien.map((p) => formatKeyNgayVN(p.thoi_gian_tao)));
    const gomTheoGio = ngaySet.size <= 1;

    const map = new Map<string, DiemThoiGian>();
    for (const p of tatCaPhien) {
      let sortKey: string;
      let nhan: string;
      if (gomTheoGio) {
        const g = formatKeyGioVN(p.thoi_gian_tao);
        sortKey = g.sortKey;
        nhan = g.nhan;
      } else {
        sortKey = formatKeyNgayVN(p.thoi_gian_tao);
        nhan = formatNgayVN(p.thoi_gian_tao);
      }
      const cur = map.get(sortKey) || { nhan, cho: 0, dang: 0, xong: 0 };
      if (p.trang_thai === 'CHO_TIEP_NHAN') cur.cho += 1;
      else if (p.trang_thai === 'DANG_TU_VAN') cur.dang += 1;
      else cur.xong += 1;
      map.set(sortKey, cur);
    }

    const sorted = Array.from(map.entries())
      .sort(([a], [b]) => a.localeCompare(b))
      .slice(-8)
      .map(([, val]) => val);

    return {
      duLieuBieuDo: sorted,
      nhanCheDoGom: gomTheoGio
        ? `Tổng hợp theo khung giờ thực tế (${tatCaPhien.length} phiên)`
        : `Tổng hợp theo ngày thực tế (${tatCaPhien.length} phiên)`,
    };
  }, [tatCaPhien]);

  // 2. Phân bổ trạng thái Lịch sử trò chuyện / Yêu cầu hỗ trợ THỰC TẾ
  const thongKeTicket = useMemo(() => {
    const dem = { MOI: 0, DANG_XU_LY: 0, DA_GIAI_QUYET: 0 };
    for (const t of tatCaTicket) {
      if (t.trang_thai === 'DANG_XU_LY') dem.DANG_XU_LY += 1;
      else if (t.trang_thai === 'DA_GIAI_QUYET' || t.trang_thai === 'DA_DONG')
        dem.DA_GIAI_QUYET += 1;
      else dem.MOI += 1;
    }
    const tong = tatCaTicket.length;
    const chuaGiaiQuyet =
      tongQuan?.ticket_chua_giai_quyet ?? dem.MOI + dem.DANG_XU_LY;
    const muc = [
      { ma: 'MOI', nhan: 'Chờ xử lý', so: dem.MOI, mau: '#F26522' },
      { ma: 'DANG_XU_LY', nhan: 'Đang xử lý', so: dem.DANG_XU_LY, mau: '#F59E0B' },
      { ma: 'DA_GIAI_QUYET', nhan: 'Đã giải quyết', so: dem.DA_GIAI_QUYET, mau: '#10B981' },
    ];
    return { tong, chuaGiaiQuyet, muc };
  }, [tatCaTicket, tongQuan]);

  // 3. Danh sách Live Chat ưu tiên phiên đang chờ, tối đa 5 mục
  const danhSachPhienUuTien = useMemo(() => {
    const uuTien: Record<string, number> = {
      CHO_TIEP_NHAN: 0,
      DANG_TU_VAN: 1,
      DA_KET_THUC: 2,
    };
    return [...tatCaPhien]
      .sort((a, b) => {
        const pa = uuTien[a.trang_thai] ?? 3;
        const pb = uuTien[b.trang_thai] ?? 3;
        if (pa !== pb) return pa - pb;
        return Date.parse(b.thoi_gian_tao) - Date.parse(a.thoi_gian_tao);
      })
      .slice(0, 5);
  }, [tatCaPhien]);

  const soChoLiveChat =
    tongQuan?.cho_tiep_nhan ??
    tatCaPhien.filter((p) => p.trang_thai === 'CHO_TIEP_NHAN').length;

  // Cấu hình kích thước SVG biểu đồ đường
  const W = 640;
  const H = 260;
  const padL = 36;
  const padR = 18;
  const padT = 18;
  const padB = 30;
  const innerW = W - padL - padR;
  const innerH = H - padT - padB;

  const maxY = useMemo(() => {
    let m = 1;
    for (const d of duLieuBieuDo) {
      m = Math.max(m, d.cho, d.dang, d.xong);
    }
    if (m <= 4) return 4;
    return Math.ceil(m / 2) * 2;
  }, [duLieuBieuDo]);

  const getX = (idx: number) => {
    if (duLieuBieuDo.length <= 1) return padL + innerW / 2;
    return padL + (idx / (duLieuBieuDo.length - 1)) * innerW;
  };
  const getY = (val: number) => padT + innerH - (val / maxY) * innerH;

  const pointsCho = duLieuBieuDo.map((d, i) => ({ x: getX(i), y: getY(d.cho) }));
  const pointsDang = duLieuBieuDo.map((d, i) => ({ x: getX(i), y: getY(d.dang) }));
  const pointsXong = duLieuBieuDo.map((d, i) => ({ x: getX(i), y: getY(d.xong) }));

  const pathCho = taoDuongCong(pointsCho, padT, padT + innerH);
  const pathDang = taoDuongCong(pointsDang, padT, padT + innerH);
  const pathXong = taoDuongCong(pointsXong, padT, padT + innerH);

  const areaPath = (pts: { x: number; y: number }[], linePath: string) => {
    if (pts.length < 2) return '';
    const baseY = padT + innerH;
    return `${linePath} L ${pts[pts.length - 1].x.toFixed(1)} ${baseY} L ${pts[0].x.toFixed(1)} ${baseY} Z`;
  };

  // Cấu hình SVG Donut Chart
  const donutR = 52;
  const donutC = 2 * Math.PI * donutR;
  let offsetAccum = 0;
  const donutSegments =
    thongKeTicket.tong > 0
      ? thongKeTicket.muc
          .filter((m) => m.so > 0)
          .map((m) => {
            const frac = m.so / thongKeTicket.tong;
            const len = Math.max(frac * donutC - 2.2, 2);
            const seg = {
              ...m,
              dasharray: `${len.toFixed(2)} ${(donutC - len).toFixed(2)}`,
              dashoffset: (-offsetAccum).toFixed(2),
            };
            offsetAccum += frac * donutC;
            return seg;
          })
      : [];

  const kpiCards = [
    {
      nhan: 'Chờ tiếp nhận',
      giaTri: tongQuan?.cho_tiep_nhan ?? 0,
      icon: Clock,
      barColor: '#F59E0B',
      iconBg: 'bg-amber-50 text-[#F59E0B]',
      onClick: () => onChuyenTab('live_chat'),
    },
    {
      nhan: 'Đang tư vấn',
      giaTri: tongQuan?.dang_tu_van ?? 0,
      icon: MessageSquareMore,
      barColor: '#10B981',
      iconBg: 'bg-emerald-50 text-[#10B981]',
      onClick: () => onChuyenTab('live_chat'),
    },
    {
      nhan: 'Đã kết thúc',
      giaTri: tongQuan?.da_ket_thuc ?? 0,
      icon: CheckCircle2,
      barColor: '#0E3B6E',
      iconBg: 'bg-slate-100 text-[#0E3B6E]',
      onClick: () => onChuyenTab('live_chat'),
    },
    {
      nhan: 'Chưa giải quyết',
      giaTri: tongQuan?.ticket_chua_giai_quyet ?? 0,
      icon: Ticket,
      barColor: '#F26522',
      iconBg: 'bg-orange-50 text-[#F26522]',
      onClick: () => onChuyenTab('tickets', 'MOI'),
    },
    {
      nhan: 'Cán bộ online',
      giaTri: tongQuan?.can_bo_online ?? 0,
      icon: Users,
      barColor: '#475569',
      iconBg: 'bg-slate-100 text-slate-600',
      onClick: undefined,
    },
  ];

  return (
    <div className="p-4 sm:p-6 space-y-5 max-w-[1600px] w-full mx-auto">
      {/* HEADER TRANG TỔNG QUAN + PILL WEBSOCKET THỰC TẾ */}
      <div className="flex flex-wrap items-center gap-3">
        <div>
          <h1 className="text-lg sm:text-xl font-extrabold text-[#0E3B6E] tracking-tight">
            Tổng quan Hỗ trợ Trực tuyến UTT
          </h1>
          <div className="w-14 h-[3px] bg-[#F26522] rounded-full mt-1" />
        </div>

        <span
          className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold border ${
            wsTrangThai === 'ket_noi'
              ? 'bg-emerald-50 border-emerald-200 text-emerald-700'
              : wsTrangThai === 'dang_ket_noi'
              ? 'bg-amber-50 border-amber-200 text-amber-700'
              : 'bg-slate-200/80 border-slate-300 text-slate-600'
          }`}
        >
          <span
            className={`w-2 h-2 rounded-full ${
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
              : 'Đồng bộ HTTP (WS ngắt)'}
          </span>
        </span>
      </div>

      {/* HÀNG 1: 5 THẺ KPI BẰNG NHAU */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        {kpiCards.map((card) => {
          const Icon = card.icon;
          const Tag = card.onClick ? 'button' : 'div';
          return (
            <Tag
              key={card.nhan}
              type={card.onClick ? 'button' : undefined}
              onClick={card.onClick}
              className={`bg-white rounded-[10px] border border-[#E2E8F0] shadow-xs overflow-hidden text-left transition-all ${
                card.onClick ? 'hover:shadow-md hover:border-slate-300 cursor-pointer' : ''
              }`}
            >
              <div className="h-[3px] w-full" style={{ backgroundColor: card.barColor }} />
              <div className="p-4 flex items-center gap-3.5">
                <div
                  className={`w-11 h-11 rounded-lg flex items-center justify-center shrink-0 ${card.iconBg}`}
                >
                  <Icon className="w-5 h-5" />
                </div>
                <div className="min-w-0">
                  <div className="text-2xl font-extrabold text-[#0E3B6E] leading-none tabular-nums">
                    {dangTai && !tongQuan ? '—' : card.giaTri}
                  </div>
                  <div className="text-xs font-medium text-slate-500 mt-1.5 truncate">
                    {card.nhan}
                  </div>
                </div>
              </div>
            </Tag>
          );
        })}
      </div>

      {/* HÀNG 2: GRID 2 CỘT (~68% / ~32%) */}
      <div className="grid grid-cols-1 xl:grid-cols-[minmax(0,68%)_minmax(0,32%)] gap-5">
        {/* TRÁI: CARD TỔNG QUAN (BIỂU ĐỒ ĐƯỜNG CONG TỪ DỮ LIỆU THẬT) */}
        <section className="bg-white rounded-[10px] border border-[#E2E8F0] shadow-xs p-5 flex flex-col">
          <div className="flex flex-wrap items-start justify-between gap-3 mb-3">
            <div>
              <h2 className="text-xs font-extrabold uppercase tracking-wider text-[#0E3B6E]">
                TỔNG QUAN
              </h2>
              <div className="w-8 h-[2.5px] bg-[#F26522] rounded-full mt-1" />
            </div>

            <div className="flex flex-wrap items-center gap-4 text-[11px] font-semibold text-slate-600">
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-[#F26522]" />
                Chờ tiếp nhận
              </span>
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-[#10B981]" />
                Đang tư vấn
              </span>
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-[#0E3B6E]" />
                Đã kết thúc
              </span>
            </div>
          </div>

          {duLieuBieuDo.length === 0 ? (
            <div className="flex-1 min-h-[210px] flex flex-col items-center justify-center text-center text-xs text-slate-400 bg-slate-50/70 rounded-lg border border-dashed border-slate-200 p-6">
              {dangTai ? (
                <div className="w-full max-w-md space-y-3 animate-pulse">
                  <div className="h-3 bg-slate-200 rounded w-1/3 mx-auto" />
                  <div className="h-24 bg-slate-200/70 rounded-lg" />
                </div>
              ) : (
                <>
                  <p className="font-semibold text-slate-500">
                    Chưa có dữ liệu phiên hỗ trợ theo mốc thời gian
                  </p>
                  <p className="mt-1 text-[11px] text-slate-400">
                    Biểu đồ sẽ tự động tổng hợp từ thời điểm tạo của các phiên Live Chat thực tế.
                  </p>
                </>
              )}
            </div>
          ) : (
            <div className="relative flex-1 flex flex-col justify-between">
              <svg
                viewBox={`0 0 ${W} ${H}`}
                className="w-full h-[260px] overflow-visible select-none"
                role="img"
                aria-label="Biểu đồ tổng quan phiên hỗ trợ thực tế theo thời gian"
              >
                <defs>
                  <linearGradient id="gradCho" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#F26522" stopOpacity="0.22" />
                    <stop offset="100%" stopColor="#F26522" stopOpacity="0.01" />
                  </linearGradient>
                  <linearGradient id="gradDang" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#10B981" stopOpacity="0.2" />
                    <stop offset="100%" stopColor="#10B981" stopOpacity="0.01" />
                  </linearGradient>
                  <linearGradient id="gradXong" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#0E3B6E" stopOpacity="0.18" />
                    <stop offset="100%" stopColor="#0E3B6E" stopOpacity="0.01" />
                  </linearGradient>
                </defs>

                {/* Lưới ngang mảnh */}
                {[0, 0.25, 0.5, 0.75, 1].map((ratio) => {
                  const y = padT + innerH * (1 - ratio);
                  const val = Math.round(maxY * ratio);
                  return (
                    <g key={ratio}>
                      <line
                        x1={padL}
                        y1={y}
                        x2={W - padR}
                        y2={y}
                        stroke="#E2E8F0"
                        strokeDasharray={ratio === 0 ? undefined : '3 3'}
                        strokeWidth="1"
                      />
                      <text
                        x={padL - 8}
                        y={y + 3.5}
                        textAnchor="end"
                        fill="#94A3B8"
                        fontSize="10"
                      >
                        {val}
                      </text>
                    </g>
                  );
                })}

                {/* Vùng gradient dưới đường cong */}
                {duLieuBieuDo.length >= 2 && (
                  <>
                    <path d={areaPath(pointsXong, pathXong)} fill="url(#gradXong)" />
                    <path d={areaPath(pointsDang, pathDang)} fill="url(#gradDang)" />
                    <path d={areaPath(pointsCho, pathCho)} fill="url(#gradCho)" />
                  </>
                )}

                {/* Đường cong mượt */}
                {duLieuBieuDo.length >= 2 && (
                  <>
                    <path
                      d={pathXong}
                      fill="none"
                      stroke="#0E3B6E"
                      strokeWidth="2.2"
                      strokeLinecap="round"
                    />
                    <path
                      d={pathDang}
                      fill="none"
                      stroke="#10B981"
                      strokeWidth="2.2"
                      strokeLinecap="round"
                    />
                    <path
                      d={pathCho}
                      fill="none"
                      stroke="#F26522"
                      strokeWidth="2.4"
                      strokeLinecap="round"
                    />
                  </>
                )}

                {/* Các điểm dữ liệu & nhãn trục X */}
                {duLieuBieuDo.map((d, i) => {
                  const x = getX(i);
                  const hovered = diemHover === i;
                  return (
                    <g
                      key={`${d.nhan}-${i}`}
                      onMouseEnter={() => setDiemHover(i)}
                      onMouseLeave={() => setDiemHover(null)}
                      className="cursor-pointer"
                    >
                      {hovered && (
                        <line
                          x1={x}
                          y1={padT}
                          x2={x}
                          y2={padT + innerH}
                          stroke="#CBD5E1"
                          strokeDasharray="3 3"
                          strokeWidth="1"
                        />
                      )}
                      <circle
                        cx={x}
                        cy={pointsXong[i].y}
                        r={hovered ? 4.8 : 3.4}
                        fill="#0E3B6E"
                        stroke="#FFFFFF"
                        strokeWidth="1.5"
                      >
                        <title>{`${d.nhan} · Đã kết thúc: ${d.xong}`}</title>
                      </circle>
                      <circle
                        cx={x}
                        cy={pointsDang[i].y}
                        r={hovered ? 4.8 : 3.4}
                        fill="#10B981"
                        stroke="#FFFFFF"
                        strokeWidth="1.5"
                      >
                        <title>{`${d.nhan} · Đang tư vấn: ${d.dang}`}</title>
                      </circle>
                      <circle
                        cx={x}
                        cy={pointsCho[i].y}
                        r={hovered ? 5 : 3.6}
                        fill="#F26522"
                        stroke="#FFFFFF"
                        strokeWidth="1.5"
                      >
                        <title>{`${d.nhan} · Chờ tiếp nhận: ${d.cho}`}</title>
                      </circle>
                      <text
                        x={x}
                        y={H - 8}
                        textAnchor="middle"
                        fill={hovered ? '#0E3B6E' : '#64748B'}
                        fontWeight={hovered ? '700' : '500'}
                        fontSize="10.5"
                      >
                        {d.nhan}
                      </text>
                    </g>
                  );
                })}
              </svg>

              <div className="mt-1 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
                <span>{nhanCheDoGom}</span>
                {diemHover !== null && duLieuBieuDo[diemHover] && (
                  <span className="font-semibold text-[#0E3B6E]">
                    Mốc {duLieuBieuDo[diemHover].nhan}: Chờ {duLieuBieuDo[diemHover].cho} · Đang
                    tư vấn {duLieuBieuDo[diemHover].dang} · Kết thúc {duLieuBieuDo[diemHover].xong}
                  </span>
                )}
              </div>
            </div>
          )}
        </section>

        {/* PHẢI: CARD LỊCH SỬ TRÒ CHUYỆN (DONUT CHART + 3 PROGRESS BARS ĐỒNG BỘ 3 TAB) */}
        <section className="bg-white rounded-[10px] border border-[#E2E8F0] shadow-xs p-5 flex flex-col justify-between">
          <div>
            <h2 className="text-xs font-extrabold uppercase tracking-wider text-[#0E3B6E]">
              LỊCH SỬ TRÒ CHUYỆN
            </h2>
            <div className="w-8 h-[2.5px] bg-[#F26522] rounded-full mt-1" />
          </div>

          {/* DONUT CHART */}
          <div className="my-3 flex items-center justify-center">
            <div className="relative w-36 h-36 flex items-center justify-center">
              <svg
                viewBox="0 0 132 132"
                className="w-full h-full -rotate-90"
                role="img"
                aria-label="Biểu đồ phân bổ trạng thái Lịch sử trò chuyện"
              >
                <circle
                  cx="66"
                  cy="66"
                  r={donutR}
                  fill="none"
                  stroke="#E2E8F0"
                  strokeWidth="16"
                />
                {donutSegments.map((seg) => (
                  <circle
                    key={seg.ma}
                    cx="66"
                    cy="66"
                    r={donutR}
                    fill="none"
                    stroke={seg.mau}
                    strokeWidth="16"
                    strokeDasharray={seg.dasharray}
                    strokeDashoffset={seg.dashoffset}
                    strokeLinecap="butt"
                    onClick={() => onChuyenTab('tickets', seg.ma)}
                    className="cursor-pointer hover:opacity-80 transition-opacity"
                  >
                    <title>{`${seg.nhan}: ${seg.so} (Bấm để xem)`}</title>
                  </circle>
                ))}
              </svg>
              <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center px-4">
                <span className="text-2xl font-extrabold text-[#0E3B6E] leading-none tabular-nums">
                  {thongKeTicket.chuaGiaiQuyet}
                </span>
                <span className="text-[10.5px] font-medium text-slate-500 mt-1 leading-tight">
                  Yêu cầu chưa
                  <br />
                  giải quyết
                </span>
              </div>
            </div>
          </div>

          {/* 3 THANH PROGRESS BAR PHÂN BỔ TRẠNG THÁI THỰC TẾ */}
          <div className="space-y-2.5">
            {thongKeTicket.muc.map((m) => {
              const tyLe =
                thongKeTicket.tong > 0 ? Math.round((m.so / thongKeTicket.tong) * 100) : 0;
              return (
                <button
                  key={m.ma}
                  type="button"
                  onClick={() => onChuyenTab('tickets', m.ma)}
                  className="w-full text-left group cursor-pointer"
                  title={`Xem Lịch sử trò chuyện — tab "${m.nhan}"`}
                >
                  <div className="flex items-center justify-between text-[11px] mb-1">
                    <span className="font-semibold text-slate-600 group-hover:text-[#0E3B6E] transition-colors">
                      {m.nhan}
                    </span>
                    <span className="font-bold text-[#0E3B6E] tabular-nums">
                      {m.so}{' '}
                      <span className="font-normal text-slate-400">({tyLe}%)</span>
                    </span>
                  </div>
                  <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all duration-300"
                      style={{
                        width: `${m.so > 0 ? Math.max(tyLe, 4) : 0}%`,
                        backgroundColor: m.mau,
                      }}
                    />
                  </div>
                </button>
              );
            })}
          </div>
        </section>
      </div>

      {/* HÀNG 3: GRID 2 CỘT (~68% / ~32%) */}
      <div className="grid grid-cols-1 xl:grid-cols-[minmax(0,68%)_minmax(0,32%)] gap-5">
        {/* TRÁI: CARD LIVE CHAT (TỐI ĐA 5 PHIÊN CHỜ / GẦN NHẤT) */}
        <section className="bg-white rounded-[10px] border border-[#E2E8F0] shadow-xs p-5 flex flex-col">
          <div className="flex items-center justify-between gap-2 mb-3">
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-xs font-extrabold uppercase tracking-wider text-[#0E3B6E]">
                  LIVE CHAT
                </h2>
                <span className="inline-flex items-center justify-center min-w-[22px] h-[20px] px-1.5 rounded-full bg-[#F26522] text-white text-[10.5px] font-bold tabular-nums">
                  {soChoLiveChat}
                </span>
              </div>
              <div className="w-8 h-[2.5px] bg-[#F26522] rounded-full mt-1" />
            </div>

            <button
              type="button"
              onClick={() => onChuyenTab('live_chat')}
              className="text-xs font-semibold text-[#0E3B6E] hover:text-[#F26522] transition-colors cursor-pointer"
            >
              Xem tất cả →
            </button>
          </div>

          {dangTai && tatCaPhien.length === 0 ? (
            <div className="space-y-3 animate-pulse">
              {[0, 1, 2, 3].map((idx) => (
                <div
                  key={idx}
                  className="flex items-center justify-between gap-3 p-3 rounded-lg bg-slate-50 border border-slate-100"
                >
                  <div className="flex items-center gap-3 flex-1">
                    <div className="w-9 h-9 rounded-full bg-slate-200 shrink-0" />
                    <div className="space-y-2 flex-1 max-w-md">
                      <div className="h-3 bg-slate-200 rounded w-1/3" />
                      <div className="h-2.5 bg-slate-200/80 rounded w-2/3" />
                    </div>
                  </div>
                  <div className="w-7 h-7 rounded-lg bg-slate-200" />
                </div>
              ))}
            </div>
          ) : danhSachPhienUuTien.length === 0 ? (
            <div className="flex-1 min-h-[160px] flex flex-col items-center justify-center text-center text-xs text-slate-400 bg-slate-50/70 rounded-lg border border-dashed border-slate-200 p-6">
              <MessageSquareMore className="w-8 h-8 text-slate-300 mb-2" />
              <p className="font-semibold text-slate-500">
                Hiện không có phiên Live Chat nào đang chờ tiếp nhận.
              </p>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Phiên mới từ sinh viên/thí sinh sẽ hiển thị tức thì khi Realtime WS kết nối.
              </p>
            </div>
          ) : (
            <div className="divide-y divide-slate-100">
              {danhSachPhienUuTien.map((p) => {
                const dotColor =
                  p.trang_thai === 'CHO_TIEP_NHAN'
                    ? 'bg-[#F59E0B]'
                    : p.trang_thai === 'DANG_TU_VAN'
                    ? 'bg-[#10B981]'
                    : 'bg-slate-400';
                const statusBadge =
                  p.trang_thai === 'CHO_TIEP_NHAN'
                    ? { nhan: 'Chờ tiếp nhận', cls: 'bg-amber-50 text-amber-700 border-amber-200' }
                    : p.trang_thai === 'DANG_TU_VAN'
                    ? { nhan: 'Đang tư vấn', cls: 'bg-emerald-50 text-emerald-700 border-emerald-200' }
                    : { nhan: 'Đã kết thúc', cls: 'bg-slate-100 text-slate-600 border-slate-200' };

                return (
                  <div
                    key={p.ma_phien_ho_tro}
                    className="py-2.5 px-2 -mx-2 rounded-lg hover:bg-slate-50 transition-colors flex items-center justify-between gap-3 group"
                  >
                    <button
                      type="button"
                      onClick={() => onMoPhienLiveChat(p)}
                      className="flex items-center gap-3 min-w-0 flex-1 text-left cursor-pointer"
                    >
                      <div className="relative w-9 h-9 rounded-full bg-slate-100 border border-slate-200 flex items-center justify-center text-[#0E3B6E] shrink-0">
                        <User className="w-4 h-4" />
                        <span
                          className={`absolute -bottom-0.5 -right-0.5 w-2.5 h-2.5 rounded-full border-2 border-white ${dotColor}`}
                        />
                      </div>
                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="text-xs font-bold text-[#0E3B6E] truncate">
                            {p.ten_nguoi_yeu_cau || p.ma_hien_thi}
                          </span>
                          <span
                            className={`px-2 py-0.5 rounded-full text-[10px] font-semibold border ${statusBadge.cls}`}
                          >
                            {statusBadge.nhan}
                          </span>
                          <span className="text-[10.5px] text-slate-400">
                            {formatGioVN(p.thoi_gian_tao)} · {formatNgayVN(p.thoi_gian_tao)}
                          </span>
                        </div>
                        <p className="text-xs text-slate-500 truncate mt-0.5">
                          {p.chu_de_ho_tro || `Phiên hỗ trợ ${p.ma_hien_thi} (${p.doi_tuong})`}
                        </p>
                      </div>
                    </button>

                    <button
                      type="button"
                      onClick={() => onMoPhienLiveChat(p)}
                      title="Mở phiên và trả lời ngay"
                      aria-label={`Mở phiên ${p.ten_nguoi_yeu_cau || p.ma_hien_thi}`}
                      className="p-2 rounded-lg text-slate-400 hover:text-[#F26522] hover:bg-orange-50 transition-colors shrink-0 cursor-pointer"
                    >
                      <CornerUpLeft className="w-4 h-4" />
                    </button>
                  </div>
                );
              })}
            </div>
          )}
        </section>

        {/* PHẢI: CARD TRUY CẬP NHANH (3 NÚT HÀNG DỌC) */}
        <section className="bg-white rounded-[10px] border border-[#E2E8F0] shadow-xs p-5 flex flex-col">
          <div className="mb-4">
            <h2 className="text-xs font-extrabold uppercase tracking-wider text-[#0E3B6E]">
              TRUY CẬP NHANH
            </h2>
            <div className="w-8 h-[2.5px] bg-[#F26522] rounded-full mt-1" />
          </div>

          <div className="space-y-3 flex-1 flex flex-col justify-center">
            {[
              {
                id: 'ho_so' as const,
                nhan: 'Hồ sơ tuyển sinh',
                icon: GraduationCap,
                bgIcon: 'bg-[#F26522] text-white',
                enabled: coHoSoTuyenSinh,
                badge: undefined as number | undefined,
              },
              {
                id: 'tai_lieu' as const,
                nhan: 'Kho Tài liệu',
                icon: BookOpen,
                bgIcon: 'bg-[#F59E0B] text-white',
                enabled: true,
                badge: undefined as number | undefined,
              },
              {
                id: 'cho_ra_soat_qa' as const,
                nhan: 'Chờ rà soát QA',
                icon: ShieldCheck,
                bgIcon: 'bg-[#0E3B6E] text-white',
                enabled: Boolean(qa),
                badge: qa?.cho_ra_soat,
              },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <button
                  key={item.id}
                  type="button"
                  disabled={!item.enabled}
                  onClick={() => onChuyenTab(item.id)}
                  className="w-full p-3 rounded-xl border border-[#E2E8F0] bg-white hover:border-[#F26522] hover:bg-slate-50/80 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-between gap-3 group cursor-pointer"
                >
                  <span className="flex items-center gap-3 min-w-0">
                    <span
                      className={`w-9 h-9 rounded-lg flex items-center justify-center shrink-0 shadow-2xs ${item.bgIcon}`}
                    >
                      <Icon className="w-4 h-4" />
                    </span>
                    <span className="text-xs sm:text-sm font-bold text-[#0E3B6E] truncate">
                      {item.nhan}
                    </span>
                  </span>
                  <span className="flex items-center gap-2 shrink-0">
                    {typeof item.badge === 'number' && item.badge > 0 && (
                      <span className="px-1.5 py-0.5 rounded-full bg-[#F26522] text-white text-[10px] font-bold">
                        {item.badge}
                      </span>
                    )}
                    <ChevronRight className="w-4 h-4 text-slate-400 group-hover:text-[#F26522] group-hover:translate-x-0.5 transition-all" />
                  </span>
                </button>
              );
            })}
          </div>
        </section>
      </div>
    </div>
  );
};
