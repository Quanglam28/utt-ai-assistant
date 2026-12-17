import React from 'react';

export const LogoUTT: React.FC<{ kich_thuoc?: 'nho' | 'vua' | 'lon'; chu_trang?: boolean }> = ({ 
  kich_thuoc = 'vua',
  chu_trang = false 
}) => {
  const chieu_cao_logo = kich_thuoc === 'nho' ? 'h-8' : kich_thuoc === 'lon' ? 'h-14' : 'h-11';
  
  return (
    <div className="flex items-center gap-2.5 select-none">
      {/* Biểu tượng cầu vòm UTT */}
      <svg 
        className={`${chieu_cao_logo} w-auto shrink-0`} 
        viewBox="0 0 100 80" 
        fill="none" 
        xmlns="http://www.w3.org/2000/svg"
      >
        {/* Nhịp cầu vòm cam đặc trưng của UTT */}
        <path d="M10 70 L25 70 L25 35 Q50 15 75 35 L75 70 L90 70 L90 25 Q50 0 10 25 Z" fill="#F36F21" />
        <path d="M25 45 Q50 30 75 45 L75 55 Q50 40 25 55 Z" fill="#F36F21" />
        {/* Thanh dầm cầu ngang */}
        <rect x="5" y="65" width="90" height="7" rx="3" fill="#F36F21" />
        {/* Cáp treo cầu dây văng */}
        <line x1="35" y1="26" x2="35" y2="65" stroke="#F36F21" strokeWidth="2.5" />
        <line x1="50" y1="20" x2="50" y2="65" stroke="#F36F21" strokeWidth="3" />
        <line x1="65" y1="26" x2="65" y2="65" stroke="#F36F21" strokeWidth="2.5" />
      </svg>

      {/* Tên trường tiếng Việt & tiếng Anh */}
      <div className="flex flex-col justify-center">
        <span className={`font-black tracking-tight leading-tight uppercase ${
          kich_thuoc === 'nho' ? 'text-xs' : kich_thuoc === 'lon' ? 'text-base md:text-lg' : 'text-xs md:text-sm'
        } ${chu_trang ? 'text-white' : 'text-[#D9560E]'}`}>
          TRƯỜNG ĐẠI HỌC
        </span>
        <span className={`font-black tracking-tight leading-tight uppercase ${
          kich_thuoc === 'nho' ? 'text-xs' : kich_thuoc === 'lon' ? 'text-base md:text-lg' : 'text-xs md:text-sm'
        } ${chu_trang ? 'text-white' : 'text-[#D9560E]'}`}>
          CÔNG NGHỆ GIAO THÔNG VẬN TẢI
        </span>
        <span className={`font-semibold tracking-wider uppercase text-[8px] md:text-[9.5px] ${
          chu_trang ? 'text-slate-200' : 'text-slate-600'
        }`}>
          UNIVERSITY OF TRANSPORT TECHNOLOGY
        </span>
      </div>
    </div>
  );
};

export const CoVietNam: React.FC<{ className?: string }> = ({ className = 'w-6 h-4' }) => (
  <svg className={`${className} rounded shadow-sm shrink-0`} viewBox="0 0 30 20">
    <rect width="30" height="20" fill="#DA251D" />
    <polygon points="15,4 16.5,8.8 21.5,8.8 17.5,11.8 19,16.5 15,13.5 11,16.5 12.5,11.8 8.5,8.8 13.5,8.8" fill="#FFFF00" />
  </svg>
);

export const CoVuongQuocAnh: React.FC<{ className?: string }> = ({ className = 'w-6 h-4' }) => (
  <svg className={`${className} rounded shadow-sm shrink-0`} viewBox="0 0 60 30">
    <clipPath id="s">
      <path d="M0,0 v30 h60 v-30 z" />
    </clipPath>
    <clipPath id="t">
      <path d="M30,15 h30 v15 z v15 h-30 z h-30 v-15 z v-15 h30 z" />
    </clipPath>
    <g clipPath="url(#s)">
      <path d="M0,0 v30 h60 v-30 z" fill="#012169" />
      <path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" strokeWidth="6" />
      <path d="M0,0 L60,30 M60,0 L0,30" clipPath="url(#t)" stroke="#C8102E" strokeWidth="4" />
      <path d="M30,0 v30 M0,15 h60" stroke="#fff" strokeWidth="10" />
      <path d="M30,0 v30 M0,15 h60" stroke="#C8102E" strokeWidth="6" />
    </g>
  </svg>
);

export const BieuTuongCauUTT: React.FC<{ className?: string; mau_sac?: string }> = ({ 
  className = 'w-6 h-6', 
  mau_sac = 'currentColor' 
}) => (
  <svg 
    className={`${className} shrink-0`} 
    viewBox="0 0 100 80" 
    fill="none" 
    xmlns="http://www.w3.org/2000/svg"
  >
    {/* Nhịp cầu vòm cam đặc trưng của UTT */}
    <path d="M10 70 L25 70 L25 35 Q50 15 75 35 L75 70 L90 70 L90 25 Q50 0 10 25 Z" fill={mau_sac} />
    <path d="M25 45 Q50 30 75 45 L75 55 Q50 40 25 55 Z" fill={mau_sac} />
    {/* Thanh dầm cầu ngang */}
    <rect x="5" y="65" width="90" height="7" rx="3" fill={mau_sac} />
    {/* Cáp treo cầu dây văng */}
    <line x1="35" y1="26" x2="35" y2="65" stroke={mau_sac} strokeWidth="2.5" />
    <line x1="50" y1="20" x2="50" y2="65" stroke={mau_sac} strokeWidth="3" />
    <line x1="65" y1="26" x2="65" y2="65" stroke={mau_sac} strokeWidth="2.5" />
  </svg>
);
