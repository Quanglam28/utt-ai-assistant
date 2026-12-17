import React from 'react';
import { Radio, ArrowRight, Calendar } from 'lucide-react';

export const KhoiTinTuc: React.FC = () => {
  return (
    <div className="bg-white rounded-2xl p-4 sm:p-5 border border-slate-200/80 shadow-sm flex flex-col justify-between">
      <div className="space-y-3.5">
        
        {/* Header Khối Tin tức */}
        <div className="flex items-center justify-between pb-2 border-b border-slate-100">
          <div className="flex items-center gap-2 text-[#E8560D] font-extrabold text-sm sm:text-base tracking-tight">
            <Radio className="w-4 h-4 text-[#E8560D]" />
            <span>Tin tức - Sự kiện</span>
          </div>
          <a
            href="https://utt.edu.vn/tin-tuc-su-kien"
            target="_blank"
            rel="noreferrer"
            className="text-xs text-slate-500 hover:text-[#E8560D] font-medium flex items-center gap-1 transition-colors"
          >
            <span>Xem tất cả</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </a>
        </div>

        {/* Nội dung: Ảnh lễ ký kết lớn bên trái + 2 tin nhỏ bên phải (Chuẩn ảnh mẫu mới) */}
        <div className="grid grid-cols-1 sm:grid-cols-12 gap-3.5 pt-1">
          
          {/* Cột trái: Ảnh lễ ký kết lớn */}
          <div className="sm:col-span-6 rounded-xl overflow-hidden border border-slate-100 shadow-sm">
            <img
              src="/hinh_anh/anh_ky_ket_lon.jpg"
              alt="Lễ ký kết hợp tác UTT"
              className="w-full h-full object-cover hover:scale-105 transition-transform duration-300 min-h-[140px]"
            />
          </div>

          {/* Cột phải: 2 tin tức nhỏ */}
          <div className="sm:col-span-6 flex flex-col justify-between space-y-3">
            
            {/* Tin 1 */}
            <div className="flex gap-2.5 items-start group cursor-pointer">
              <img
                src="/hinh_anh/tin_nho_1.jpg"
                alt="Tin tức UTT 1"
                className="w-12 h-10 rounded-lg object-cover shrink-0 border border-slate-200"
              />
              <div className="space-y-1">
                <a
                  href="https://utt.edu.vn/tin-tuc-su-kien"
                  target="_blank"
                  rel="noreferrer"
                  className="text-[11.5px] font-bold text-slate-800 group-hover:text-[#E8560D] leading-tight line-clamp-2 transition-colors"
                >
                  UTT ký kết hợp tác với Tổng công ty Đường sắt Việt Nam...
                </a>
                <div className="flex items-center gap-1 text-[10px] text-slate-400">
                  <Calendar className="w-3 h-3" />
                  <span>12/11/2025</span>
                </div>
              </div>
            </div>

            {/* Tin 2 */}
            <div className="flex gap-2.5 items-start group cursor-pointer pt-2 border-t border-slate-100">
              <img
                src="/hinh_anh/tin_nho_2.jpg"
                alt="Tin tức UTT 2"
                className="w-12 h-10 rounded-lg object-cover shrink-0 border border-slate-200"
              />
              <div className="space-y-1">
                <a
                  href="https://utt.edu.vn/tin-tuc-su-kien"
                  target="_blank"
                  rel="noreferrer"
                  className="text-[11.5px] font-bold text-slate-800 group-hover:text-[#E8560D] leading-tight line-clamp-2 transition-colors"
                >
                  Hội thảo khoa học "Giao thông xanh và phát triển bền vững" tại UTT
                </a>
                <div className="flex items-center gap-1 text-[10px] text-slate-400">
                  <Calendar className="w-3 h-3" />
                  <span>05/11/2025</span>
                </div>
              </div>
            </div>

          </div>

        </div>

      </div>
    </div>
  );
};
