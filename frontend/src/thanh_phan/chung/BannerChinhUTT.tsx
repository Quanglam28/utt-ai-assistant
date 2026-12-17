import React, { useState } from 'react';
import { ArrowRight, Train, Milestone, Cpu } from 'lucide-react';

export const BannerChinhUTT: React.FC = () => {
  const [slide_hien_tai, setSlideHienTai] = useState<number>(0);

  return (
    <section className="relative w-full h-[450px] sm:h-[480px] md:h-[500px] overflow-hidden select-none bg-[#F36F21]">
      {/* 1. ẢNH NỀN MINH HỌA SẠCH 100% (Sinh viên + Tàu cao tốc UTT + Nền cam uốn lượn, KHÔNG FORM, KHÔNG CHỮ) */}
      <img
        src="/hinh_anh/banner_chinh_utt.jpg"
        alt="Nền minh họa sinh viên và giao thông UTT"
        className="w-full h-full object-cover object-left md:object-center"
      />

      {/* 2. CÁC THÀNH PHẦN GIAO DIỆN DỰNG 100% BẰNG REACT + CSS/TAILWIND THẬT */}
      <div className="absolute inset-0 max-w-[1534px] mx-auto px-4 sm:px-6 md:px-10 flex flex-col justify-between py-8 md:py-10">
        
        {/* NỬA TRÊN BÊN TRÁI: TYPOGRAPHY CHỮ LỚN VÀ NÚT CTA */}
        <div className="space-y-4 sm:space-y-5 max-w-xl text-left">
          
          {/* Chữ in hoa lớn 3 dòng bằng HTML thật */}
          <div className="space-y-0.5 sm:space-y-1">
            <h2 className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-black text-white tracking-tight leading-[0.95] drop-shadow-md">
              KIẾN TẠO
            </h2>
            <h2 className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-black text-white tracking-tight leading-[0.95] drop-shadow-md">
              TƯƠNG LAI
            </h2>
            <h2 className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-black text-white tracking-tight leading-[0.95] drop-shadow-md">
              GIAO THÔNG
            </h2>
          </div>

          {/* Nút KHÁM PHÁ NGÀNH HỌC dạng pill viền trắng bo tròn thật */}
          <div className="pt-1 sm:pt-2">
            <a
              href="https://tuyensinh.utt.edu.vn"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-2.5 px-6 sm:px-7 py-2.5 sm:py-3 rounded-full bg-[#EA580C] hover:bg-[#C2410C] text-white font-extrabold text-xs sm:text-sm tracking-wider uppercase border-2 border-white shadow-xl transition-all transform hover:scale-105 cursor-pointer"
            >
              <span>KHÁM PHÁ NGÀNH HỌC</span>
              <ArrowRight className="w-4 h-4 stroke-[2.5]" />
            </a>
          </div>
        </div>

        {/* NỬA DƯỚI BÊN TRÁI: 3 TRỤ CỘT ĐÀO TẠO MŨI NHỌN */}
        <div className="space-y-4">
          <div className="grid grid-cols-3 gap-3 sm:gap-6 max-w-md pt-2">
            
            {/* 1. Đường sắt hiện đại */}
            <a
              href="https://utt.edu.vn/khoa-cong-trinh"
              target="_blank"
              rel="noreferrer"
              className="flex flex-col items-start gap-1 group text-white hover:text-orange-200 transition-colors cursor-pointer"
            >
              <div className="w-9 h-9 sm:w-11 sm:h-11 rounded-xl bg-white/20 backdrop-blur-md flex items-center justify-center border border-white/40 group-hover:bg-white/30 transition-all shadow">
                <Train className="w-5 h-5 sm:w-6 sm:h-6 text-white" />
              </div>
              <span className="text-[10px] sm:text-xs font-bold leading-tight drop-shadow">
                Đường sắt<br />hiện đại
              </span>
            </a>

            {/* 2. Hạ tầng giao thông */}
            <a
              href="https://utt.edu.vn/khoa-cong-trinh"
              target="_blank"
              rel="noreferrer"
              className="flex flex-col items-start gap-1 group text-white hover:text-orange-200 transition-colors cursor-pointer"
            >
              <div className="w-9 h-9 sm:w-11 sm:h-11 rounded-xl bg-white/20 backdrop-blur-md flex items-center justify-center border border-white/40 group-hover:bg-white/30 transition-all shadow">
                <Milestone className="w-5 h-5 sm:w-6 sm:h-6 text-white" />
              </div>
              <span className="text-[10px] sm:text-xs font-bold leading-tight drop-shadow">
                Hạ tầng<br />giao thông
              </span>
            </a>

            {/* 3. Công nghệ vận tải thông minh */}
            <a
              href="https://utt.edu.vn/khoa-cntt"
              target="_blank"
              rel="noreferrer"
              className="flex flex-col items-start gap-1 group text-white hover:text-orange-200 transition-colors cursor-pointer"
            >
              <div className="w-9 h-9 sm:w-11 sm:h-11 rounded-xl bg-white/20 backdrop-blur-md flex items-center justify-center border border-white/40 group-hover:bg-white/30 transition-all shadow">
                <Cpu className="w-5 h-5 sm:w-6 sm:h-6 text-white" />
              </div>
              <span className="text-[10px] sm:text-xs font-bold leading-tight drop-shadow">
                Công nghệ<br />vận tải thông minh
              </span>
            </a>
          </div>

          {/* 3 Chấm Slider Dots ở chính giữa đáy banner */}
          <div className="flex items-center justify-center gap-2 pt-2">
            <button
              onClick={() => setSlideHienTai(0)}
              className={`transition-all rounded-full ${
                slide_hien_tai === 0 
                  ? 'w-7 h-2.5 bg-[#E8560D] border-2 border-white shadow' 
                  : 'w-2.5 h-2.5 bg-white/60 hover:bg-white'
              }`}
              title="Slide 1"
            />
            <button
              onClick={() => setSlideHienTai(1)}
              className={`transition-all rounded-full ${
                slide_hien_tai === 1 
                  ? 'w-7 h-2.5 bg-[#E8560D] border-2 border-white shadow' 
                  : 'w-2.5 h-2.5 bg-white/60 hover:bg-white'
              }`}
              title="Slide 2"
            />
            <button
              onClick={() => setSlideHienTai(2)}
              className={`transition-all rounded-full ${
                slide_hien_tai === 2 
                  ? 'w-7 h-2.5 bg-[#E8560D] border-2 border-white shadow' 
                  : 'w-2.5 h-2.5 bg-white/60 hover:bg-white'
              }`}
              title="Slide 3"
            />
          </div>
        </div>
      </div>
    </section>
  );
};
