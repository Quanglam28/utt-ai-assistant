import React from 'react';
import { BieuTuongCauUTT } from '../bieu_tuong/LogoUTT';

/**
 * Họa tiết đường nét cầu dây văng mờ đặc trưng UTT (dùng làm watermark cho header & sidebar).
 */
export const HoaTietCauUTT: React.FC<{ className?: string; mau?: string }> = ({
  className = 'w-48 h-14',
  mau = '#0E3B6E',
}) => (
  <svg
    className={className}
    viewBox="0 0 260 90"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    aria-hidden="true"
  >
    {/* Dầm cầu ngang */}
    <path d="M4 66 H256" stroke={mau} strokeWidth="2.5" strokeLinecap="round" />
    <path d="M4 72 H256" stroke={mau} strokeWidth="1.2" strokeLinecap="round" opacity="0.65" />
    {/* Tháp cầu trái */}
    <path d="M88 10 L78 82 M88 10 L98 82 M81 34 H95 M79 52 H97" stroke={mau} strokeWidth="2.4" strokeLinejoin="round" />
    {/* Tháp cầu phải */}
    <path d="M188 18 L180 82 M188 18 L196 82 M182 38 H194 M181 54 H195" stroke={mau} strokeWidth="2" strokeLinejoin="round" />
    {/* Dây văng tháp trái */}
    <line x1="88" y1="15" x2="18" y2="66" stroke={mau} strokeWidth="1.2" />
    <line x1="88" y1="22" x2="34" y2="66" stroke={mau} strokeWidth="1.2" />
    <line x1="88" y1="29" x2="50" y2="66" stroke={mau} strokeWidth="1.2" />
    <line x1="88" y1="36" x2="66" y2="66" stroke={mau} strokeWidth="1.2" />
    <line x1="88" y1="15" x2="156" y2="66" stroke={mau} strokeWidth="1.2" />
    <line x1="88" y1="22" x2="140" y2="66" stroke={mau} strokeWidth="1.2" />
    <line x1="88" y1="29" x2="124" y2="66" stroke={mau} strokeWidth="1.2" />
    <line x1="88" y1="36" x2="108" y2="66" stroke={mau} strokeWidth="1.2" />
    {/* Dây văng tháp phải */}
    <line x1="188" y1="22" x2="132" y2="66" stroke={mau} strokeWidth="1.1" />
    <line x1="188" y1="29" x2="148" y2="66" stroke={mau} strokeWidth="1.1" />
    <line x1="188" y1="36" x2="164" y2="66" stroke={mau} strokeWidth="1.1" />
    <line x1="188" y1="22" x2="246" y2="66" stroke={mau} strokeWidth="1.1" />
    <line x1="188" y1="29" x2="230" y2="66" stroke={mau} strokeWidth="1.1" />
    <line x1="188" y1="36" x2="214" y2="66" stroke={mau} strokeWidth="1.1" />
    {/* Nhịp vòm phụ dưới gầm */}
    <path d="M18 72 Q53 56 82 72 M95 72 Q138 52 181 72 M195 72 Q225 58 250 72" stroke={mau} strokeWidth="1.3" opacity="0.7" />
  </svg>
);

/**
 * Khối nhận diện trường UTT chuẩn cho Header Cổng Cán bộ (ô vuông cam bo góc + tên tiếng Việt/Anh).
 */
export const NhanDienTruongUTT: React.FC<{ gon?: boolean }> = ({ gon = false }) => (
  <div className="flex items-center gap-3 min-w-0 select-none">
    <div
      className={`${
        gon ? 'w-9 h-9 rounded-lg' : 'w-11 h-11 rounded-xl'
      } bg-[#F26522] flex items-center justify-center shrink-0 shadow-xs`}
    >
      <BieuTuongCauUTT className={gon ? 'w-5 h-5' : 'w-6 h-6'} mau_sac="#FFFFFF" />
    </div>
    <div className="min-w-0">
      <div
        className={`font-extrabold uppercase tracking-tight text-[#0E3B6E] leading-tight truncate ${
          gon ? 'text-xs sm:text-sm' : 'text-xs sm:text-[15px] md:text-base'
        }`}
      >
        TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GIAO THÔNG VẬN TẢI
      </div>
      <div
        className={`font-medium text-slate-500 leading-tight truncate ${
          gon ? 'text-[10.5px] sm:text-xs' : 'text-[11px] sm:text-xs mt-0.5'
        }`}
      >
        University of Transport Technology
      </div>
    </div>
  </div>
);
