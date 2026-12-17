import React from 'react';
import { Calendar, Network, Laptop, Users } from 'lucide-react';
import { CoVietNam, CoVuongQuocAnh } from '../bieu_tuong/LogoUTT';

export const ThanhDieuHuongTren: React.FC = () => {
  return (
    <div className="w-full h-[36px] bg-[#E8560D] text-white select-none relative z-30">
      <div className="max-w-[1648px] mx-auto h-full px-6 sm:px-10 md:px-12 flex items-center justify-between text-xs font-medium tracking-wide">
        
        {/* Bên trái: Lịch tuần, Sơ đồ website, E-Office, Giảng viên/Viên chức (KHÔNG CÒN NÚT STEP 4 CHEN VÀO) */}
        <div className="flex items-center gap-5 sm:gap-7">
          <a
            href="https://utt.edu.vn/lich-tuan"
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-1.5 hover:text-orange-200 transition-colors"
          >
            <Calendar className="w-3.5 h-3.5 text-white" />
            <span>Lịch tuần</span>
          </a>
          <a
            href="https://utt.edu.vn/so-do-website"
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-1.5 hover:text-orange-200 transition-colors"
          >
            <Network className="w-3.5 h-3.5 text-white" />
            <span>Sơ đồ website</span>
          </a>
          <a
            href="https://eoffice.utt.edu.vn"
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-1.5 hover:text-orange-200 transition-colors"
          >
            <Laptop className="w-3.5 h-3.5 text-white" />
            <span>E-Office</span>
          </a>
          <a
            href="https://utt.edu.vn/can-bo-giang-vien"
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-1.5 hover:text-orange-200 transition-colors"
          >
            <Users className="w-3.5 h-3.5 text-white" />
            <span>Giảng viên/Viên chức</span>
          </a>
        </div>

        {/* Bên phải: Biểu tượng cờ Việt Nam và Anh */}
        <div className="flex items-center gap-2.5">
          <button className="hover:opacity-85 transition-opacity cursor-pointer" title="Tiếng Việt">
            <CoVietNam className="w-5 h-3.5 shadow-sm" />
          </button>
          <button className="hover:opacity-85 transition-opacity cursor-pointer" title="English">
            <CoVuongQuocAnh className="w-5 h-3.5 shadow-sm" />
          </button>
        </div>
      </div>
    </div>
  );
};
