import React from 'react';
import { GraduationCap, ArrowRight } from 'lucide-react';

export const KhoiTuyenSinh: React.FC = () => {
  return (
    <div className="bg-white rounded-2xl p-4 sm:p-5 border border-slate-200/80 shadow-sm flex flex-col justify-between">
      <div className="space-y-3.5">
        
        {/* Header Khối Tuyển sinh */}
        <div className="flex items-center justify-between pb-2 border-b border-slate-100">
          <div className="flex items-center gap-2 text-[#E8560D] font-extrabold text-sm sm:text-base tracking-tight">
            <GraduationCap className="w-5 h-5 text-[#E8560D]" />
            <span>Tuyển sinh 2026</span>
          </div>
        </div>

        {/* Nội dung: Chữ tuyển sinh bên trái + Ảnh sinh viên laptop bên phải (Chuẩn ảnh mẫu mới) */}
        <div className="flex items-center justify-between gap-3 pt-1">
          <div className="space-y-2 flex-1">
            <div className="leading-tight uppercase font-black">
              <span className="text-[#E8560D] text-sm sm:text-base block">TUYỂN SINH</span>
              <span className="text-slate-900 text-xs sm:text-sm block">ĐẠI HỌC CHÍNH QUY</span>
              <span className="text-2xl sm:text-3xl text-[#E8560D] block font-black">2026</span>
            </div>

            <a
              href="https://tuyensinh.utt.edu.vn"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-[#E8560D] text-white hover:bg-[#C2410C] text-[11px] font-bold transition-all shadow-sm cursor-pointer"
            >
              <span>Xem thông tin chi tiết</span>
              <ArrowRight className="w-3 h-3" />
            </a>
          </div>

          {/* Ảnh sinh viên UTT cầm laptop mỉm cười */}
          <div className="w-36 sm:w-44 h-32 rounded-xl overflow-hidden shrink-0 border border-slate-100 shadow-sm">
            <img
              src="/hinh_anh/sinh_vien_tuyen_sinh_2026.jpg"
              alt="Sinh viên tuyển sinh UTT 2026"
              className="w-full h-full object-cover hover:scale-105 transition-transform duration-300"
            />
          </div>
        </div>

      </div>
    </div>
  );
};
