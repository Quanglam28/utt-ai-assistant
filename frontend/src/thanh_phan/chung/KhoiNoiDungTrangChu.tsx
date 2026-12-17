import React from 'react';
import { 
  Newspaper, 
  Bell, 
  GraduationCap, 
  ArrowRight, 
  Calendar, 
  ChevronRight
} from 'lucide-react';

export const KhoiNoiDungTrangChu: React.FC = () => {
  return (
    <section className="w-full bg-[#F8FAFC] py-8 sm:py-10 px-4 sm:px-6 md:px-10">
      <div className="max-w-[1534px] mx-auto space-y-4">
        
        {/* LƯỚI 3 KHỐI NỘI DUNG NGANG CHUẨN ẢNH MẪU */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-12 gap-5 sm:gap-6">
          
          {/* 1. KHỐI CỘT 1: TIN TỨC - SỰ KIỆN (LG:COL-SPAN-4) */}
          <div className="lg:col-span-4 bg-white rounded-3xl p-4 sm:p-5 border border-slate-200/80 shadow-[0_4px_20px_rgba(0,0,0,0.03)] flex flex-col justify-between">
            <div className="space-y-3.5">
              
              {/* Header Khối 1 */}
              <div className="flex items-center justify-between pb-2 border-b border-slate-100">
                <div className="flex items-center gap-2 text-[#E8560D] font-extrabold text-sm sm:text-base tracking-tight uppercase">
                  <Newspaper className="w-5 h-5 text-[#E8560D]" />
                  <span>TIN TỨC - SỰ KIỆN</span>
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

              {/* Nội dung tin tức nổi bật có ảnh lễ ký kết */}
              <div className="flex flex-col sm:flex-row gap-3.5 pt-1">
                <div className="w-full sm:w-44 h-32 sm:h-28 rounded-2xl overflow-hidden shrink-0 border border-slate-100 shadow-sm">
                  <img 
                    src="/hinh_anh/anh_tin_tuc_ky_ket.jpg" 
                    alt="Lễ ký kết hợp tác UTT" 
                    className="w-full h-full object-cover hover:scale-105 transition-transform duration-300"
                  />
                </div>
                <div className="flex flex-col justify-between space-y-2">
                  <a 
                    href="https://utt.edu.vn/tin-tuc-su-kien"
                    target="_blank"
                    rel="noreferrer"
                    className="font-bold text-xs sm:text-sm text-slate-800 hover:text-[#E8560D] leading-snug line-clamp-3 transition-colors"
                  >
                    UTT ký kết hợp tác với Tổng công ty Đường sắt Việt Nam về đào tạo nguồn nhân lực chất lượng cao
                  </a>
                  <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
                    <Calendar className="w-3.5 h-3.5" />
                    <span>12/11/2025</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* 2. KHỐI CỘT 2: THÔNG BÁO (LG:COL-SPAN-4) */}
          <div className="lg:col-span-4 bg-white rounded-3xl p-4 sm:p-5 border border-slate-200/80 shadow-[0_4px_20px_rgba(0,0,0,0.03)] flex flex-col justify-between">
            <div className="space-y-3.5">
              
              {/* Header Khối 2 */}
              <div className="flex items-center justify-between pb-2 border-b border-slate-100">
                <div className="flex items-center gap-2 text-[#E8560D] font-extrabold text-sm sm:text-base tracking-tight uppercase">
                  <Bell className="w-5 h-5 text-[#E8560D]" />
                  <span>THÔNG BÁO</span>
                </div>
                <a 
                  href="https://utt.edu.vn/thong-bao" 
                  target="_blank" 
                  rel="noreferrer"
                  className="text-xs text-slate-500 hover:text-[#E8560D] font-medium flex items-center gap-1 transition-colors"
                >
                  <span>Xem tất cả</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </a>
              </div>

              {/* Danh sách 3 thông báo có ô ngày cam đặc trưng */}
              <div className="space-y-2.5 pt-1">
                
                {/* Mục 1: 12/11 */}
                <a 
                  href="https://utt.edu.vn/thong-bao"
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center gap-3 group hover:bg-orange-50/50 p-1.5 rounded-2xl transition-colors"
                >
                  <div className="w-12 h-10 rounded-xl bg-[#E8560D] text-white flex items-center justify-center font-bold text-xs shrink-0 shadow-sm">
                    12/11
                  </div>
                  <p className="flex-1 text-xs font-semibold text-slate-800 group-hover:text-[#E8560D] line-clamp-2 leading-tight transition-colors">
                    Về việc tham gia BHYT năm 2027 bắt buộc đối với sinh viên khóa 74-76
                  </p>
                  <ChevronRight className="w-4 h-4 text-slate-400 group-hover:text-[#E8560D] shrink-0" />
                </a>

                {/* Mục 2: 10/11 */}
                <a 
                  href="https://utt.edu.vn/thong-bao"
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center gap-3 group hover:bg-orange-50/50 p-1.5 rounded-2xl transition-colors"
                >
                  <div className="w-12 h-10 rounded-xl bg-[#E8560D] text-white flex items-center justify-center font-bold text-xs shrink-0 shadow-sm">
                    10/11
                  </div>
                  <p className="flex-1 text-xs font-semibold text-slate-800 group-hover:text-[#E8560D] line-clamp-2 leading-tight transition-colors">
                    Thông báo về việc góp ý dự thảo Thông tư quy định tiêu chuẩn, điều kiện xây dựng, biên soạn, chỉnh sửa...
                  </p>
                  <ChevronRight className="w-4 h-4 text-slate-400 group-hover:text-[#E8560D] shrink-0" />
                </a>

                {/* Mục 3: 05/11 */}
                <a 
                  href="https://utt.edu.vn/thong-bao"
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center gap-3 group hover:bg-orange-50/50 p-1.5 rounded-2xl transition-colors"
                >
                  <div className="w-12 h-10 rounded-xl bg-[#E8560D] text-white flex items-center justify-center font-bold text-xs shrink-0 shadow-sm">
                    05/11
                  </div>
                  <p className="flex-1 text-xs font-semibold text-slate-800 group-hover:text-[#E8560D] line-clamp-2 leading-tight transition-colors">
                    Kế hoạch tổ chức Lễ kỷ niệm Ngày Nhà giáo Việt Nam 20/11
                  </p>
                  <ChevronRight className="w-4 h-4 text-slate-400 group-hover:text-[#E8560D] shrink-0" />
                </a>
              </div>
            </div>
          </div>

          {/* 3. KHỐI CỘT 3: TUYỂN SINH 2026 (LG:COL-SPAN-4) */}
          <div className="lg:col-span-4 bg-white rounded-3xl p-4 sm:p-5 border border-slate-200/80 shadow-[0_4px_20px_rgba(0,0,0,0.03)] flex flex-col justify-between">
            <div className="space-y-3.5">
              
              {/* Header Khối 3 */}
              <div className="flex items-center justify-between pb-2 border-b border-slate-100">
                <div className="flex items-center gap-2 text-[#E8560D] font-extrabold text-sm sm:text-base tracking-tight uppercase">
                  <GraduationCap className="w-5 h-5 text-[#E8560D]" />
                  <span>TUYỂN SINH 2026</span>
                </div>
              </div>

              {/* Nội dung Tuyển sinh 2026 có ảnh tòa nhà UTT */}
              <div className="flex items-center justify-between gap-3 pt-1">
                <div className="space-y-2 flex-1">
                  <div className="text-[#E8560D] font-black text-base sm:text-lg leading-tight uppercase">
                    TUYỂN SINH<br />
                    ĐẠI HỌC CHÍNH QUY<br />
                    <span className="text-xl sm:text-2xl">2026</span>
                  </div>

                  <a 
                    href="https://tuyensinh.utt.edu.vn" 
                    target="_blank" 
                    rel="noreferrer"
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full border border-[#E8560D] text-[#E8560D] hover:bg-[#E8560D] hover:text-white text-[11px] font-bold transition-all shadow-sm"
                  >
                    <span>Xem thông tin chi tiết</span>
                    <ArrowRight className="w-3 h-3" />
                  </a>
                </div>

                <div className="w-32 sm:w-36 h-28 rounded-2xl overflow-hidden shrink-0 border border-slate-100 shadow-sm">
                  <img 
                    src="/hinh_anh/anh_tuyen_sinh_utt.jpg" 
                    alt="Tòa nhà ĐH Công nghệ GTVT" 
                    className="w-full h-full object-cover hover:scale-105 transition-transform duration-300"
                  />
                </div>
              </div>
            </div>
          </div>

        </div>

      </div>
    </section>
  );
};
