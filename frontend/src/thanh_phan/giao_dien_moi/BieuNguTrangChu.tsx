import React, { useState, useEffect, useCallback } from 'react';
import { ArrowRight, ChevronLeft, ChevronRight, ExternalLink } from 'lucide-react';
import { ThanhLinhVuc } from './ThanhLinhVuc';
import { DANH_SACH_BANNER_UTT } from '../../du_lieu_mau/du_lieu_banner';
import { BannerDto } from '../../kieu_du_lieu/banner';

export const BieuNguTrangChu: React.FC = () => {
  const danh_sach_banner: BannerDto[] = DANH_SACH_BANNER_UTT;
  const so_luong_slide = danh_sach_banner.length;

  const [slide_hien_tai, setSlideHienTai] = useState<number>(0);
  const [tam_dung_autoplay, setTamDungAutoplay] = useState<boolean>(false);

  // Chuyển slide tiếp theo
  const chuyen_slide_tiep = useCallback(() => {
    setSlideHienTai((truoc) => (truoc + 1) % so_luong_slide);
  }, [so_luong_slide]);

  // Chuyển slide trước đó
  const chuyen_slide_truoc = useCallback(() => {
    setSlideHienTai((truoc) => (truoc - 1 + so_luong_slide) % so_luong_slide);
  }, [so_luong_slide]);

  // Cơ chế Autoplay (5.5 giây / slide), tạm dừng khi rê chuột vào banner
  useEffect(() => {
    if (so_luong_slide <= 1 || tam_dung_autoplay) return;

    const timer = setInterval(() => {
      chuyen_slide_tiep();
    }, 5500);

    return () => clearInterval(timer);
  }, [so_luong_slide, tam_dung_autoplay, chuyen_slide_tiep]);

  return (
    <section
      className="relative w-full h-[448px] overflow-hidden select-none bg-[#0B254E]"
      onMouseEnter={() => setTamDungAutoplay(true)}
      onMouseLeave={() => setTamDungAutoplay(false)}
      aria-label="Hero Banner Slider UTT"
    >
      {/* 1. DANH SÁCH CÁC SLIDE BANNER (CHUYỂN MƯỢT FADE TRANSITION) */}
      {danh_sach_banner.map((banner, index) => {
        const dang_kich_hoat = index === slide_hien_tai;
        return (
          <div
            key={banner.id}
            className={`absolute inset-0 transition-opacity duration-700 ease-in-out ${
              dang_kich_hoat
                ? 'opacity-100 z-10 pointer-events-auto'
                : 'opacity-0 z-0 pointer-events-none'
            }`}
          >
            {/* Ảnh nền thực tế chuẩn 1648x448 (Nửa trái navy + Nửa phải ảnh UTT sạch 100%) */}
            <img
              src={banner.anh_nen}
              alt={banner.tieu_de}
              className="w-full h-full object-cover object-left md:object-center"
              loading={index === 0 ? 'eager' : 'lazy'}
            />

            {/* Lớp phủ Typography dựng bằng HTML/CSS thật (Không dính vào ảnh) */}
            <div className="absolute inset-0 max-w-[1648px] mx-auto flex flex-col justify-between pt-7 sm:pt-9 pb-5">
              
              {/* Nửa bên trái: Typography cách mép trái khoảng 100px (Chuẩn ảnh mẫu) */}
              <div className="space-y-3 max-w-[640px] text-left pl-6 sm:pl-16 lg:pl-24">
                
                {/* Huy hiệu loại nội dung */}
                <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/15 backdrop-blur-sm border border-white/25 text-orange-200 text-[11px] font-bold tracking-wide">
                  <span className="w-1.5 h-1.5 rounded-full bg-[#F36F21] animate-ping" />
                  <span>{banner.ten_loai_noi_dung}</span>
                </div>

                {/* Chữ trắng in đậm nghiêng Bold Italic (ĐÚNG CHUẨN 3 DÒNG) */}
                <div className="space-y-0.5 italic font-black text-white tracking-tight leading-[0.96] drop-shadow-md">
                  <h2 className="text-3xl sm:text-4xl md:text-5xl uppercase">
                    {banner.dong_tieu_de.dong_1}
                  </h2>
                  <h2 className="text-2xl sm:text-3xl md:text-[36px] lg:text-[40px] uppercase whitespace-nowrap">
                    {banner.dong_tieu_de.dong_2}
                  </h2>
                  <h2 className="text-2xl sm:text-3xl md:text-[36px] lg:text-[40px] uppercase">
                    {banner.dong_tieu_de.dong_3}{' '}
                    {banner.dong_tieu_de.nhan_noi_bat && (
                      <span className="text-[#F36F21] not-italic font-black">
                        {banner.dong_tieu_de.nhan_noi_bat}
                      </span>
                    )}
                  </h2>
                </div>

                {/* Dòng mô tả ngắn */}
                <p className="text-xs sm:text-[13px] text-slate-200/90 italic max-w-lg leading-relaxed drop-shadow line-clamp-2">
                  {banner.mo_ta}
                </p>

                {/* Nút CTA và Liên kết nguồn tham chiếu */}
                <div className="pt-1 flex items-center gap-3">
                  <a
                    href={banner.nut_chinh_link}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-2 px-6 sm:px-7 py-2.5 rounded-full bg-[#F56600] hover:bg-[#E05C00] text-white font-bold text-xs sm:text-sm tracking-wide shadow-md transition-all transform hover:scale-105 cursor-pointer"
                  >
                    <span>{banner.nut_chinh_text}</span>
                    <ArrowRight className="w-4 h-4 stroke-[2.5]" />
                  </a>

                  <a
                    href={banner.url_nguon}
                    target="_blank"
                    rel="noreferrer"
                    className="hidden sm:inline-flex items-center gap-1 text-[11px] text-slate-300 hover:text-white transition-colors underline decoration-slate-400/50 underline-offset-2"
                    title={`Nguồn chính thức: ${banner.url_nguon}`}
                  >
                    <ExternalLink className="w-3 h-3 text-orange-300" />
                    <span>Nguồn UTT</span>
                  </a>
                </div>

              </div>

            </div>
          </div>
        );
      })}

      {/* 2. CÁC NÚT ĐIỀU HƯỚNG MŨI TÊN TRÁI / PHẢI (CHUYỂN SLIDE THỦ CÔNG) */}
      {so_luong_slide > 1 && (
        <div className="absolute inset-y-0 left-0 right-0 z-20 pointer-events-none flex items-center justify-between px-2 sm:px-4">
          <button
            onClick={chuyen_slide_truoc}
            className="w-9 h-9 sm:w-10 sm:h-10 rounded-full bg-black/25 hover:bg-[#F56600] text-white/80 hover:text-white backdrop-blur-sm flex items-center justify-center transition-all duration-200 pointer-events-auto cursor-pointer shadow-md hover:scale-105 group"
            title="Slide trước"
            aria-label="Slide trước"
          >
            <ChevronLeft className="w-5 h-5 group-hover:-translate-x-0.5 transition-transform" />
          </button>
          
          <button
            onClick={chuyen_slide_tiep}
            className="w-9 h-9 sm:w-10 sm:h-10 rounded-full bg-black/25 hover:bg-[#F56600] text-white/80 hover:text-white backdrop-blur-sm flex items-center justify-center transition-all duration-200 pointer-events-auto cursor-pointer shadow-md hover:scale-105 group mr-0 lg:mr-[420px]"
            title="Slide tiếp theo"
            aria-label="Slide tiếp theo"
          >
            <ChevronRight className="w-5 h-5 group-hover:translate-x-0.5 transition-transform" />
          </button>
        </div>
      )}

      {/* 3. KHU VỰC ĐÁY BANNER: CHẤM ĐIỀU HƯỚNG VÀ THANH 5 LĨNH VỰC NỔI */}
      <div className="absolute inset-x-0 bottom-3 sm:bottom-4 z-20 flex flex-col items-center gap-2 px-4 pointer-events-auto">
        
        {/* CHỈ HIỂN THỊ CHẤM ĐIỀU HƯỚNG KHI SỐ LƯỢNG SLIDE > 1 */}
        {so_luong_slide > 1 && (
          <div className="flex items-center justify-center gap-2 mb-1">
            {danh_sach_banner.map((b, idx) => {
              const la_hien_tai = idx === slide_hien_tai;
              return (
                <button
                  key={b.id}
                  onClick={() => setSlideHienTai(idx)}
                  className={`transition-all duration-300 rounded-full cursor-pointer ${
                    la_hien_tai
                      ? 'w-7 h-2 bg-[#F56600] shadow-sm ring-2 ring-white/40'
                      : 'w-2 h-2 bg-white/60 hover:bg-white'
                  }`}
                  title={`Chuyển đến Slide ${idx + 1}: ${b.ten_loai_noi_dung}`}
                  aria-label={`Slide ${idx + 1}`}
                />
              );
            })}
          </div>
        )}

        {/* Thanh 5 Lĩnh vực nổi (Chỉ xuất hiện 1 lần duy nhất ở đáy banner) */}
        <ThanhLinhVuc />
      </div>
    </section>
  );
};
