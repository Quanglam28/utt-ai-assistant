import React from 'react';
import { MapPin, Phone, Globe, AlertTriangle, ExternalLink } from 'lucide-react';
import { LogoUTT } from '../bieu_tuong/LogoUTT';

export const ChanTrang: React.FC<{ setTabHienTai?: (tab: 'trang_chu' | 'quan_ly_tai_lieu') => void }> = () => {
  return (
    <footer className="bg-white border-t border-slate-200 text-slate-600 text-xs pt-10 pb-8 mt-6">
      <div className="max-w-[1648px] mx-auto px-4 sm:px-6 md:px-10 space-y-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
          
          {/* Cột 1: Thông tin trường UTT */}
          <div className="space-y-3 lg:col-span-1">
            <LogoUTT kich_thuoc="nho" />
            <p className="text-slate-500 text-xs leading-relaxed">
              Trường Đại học Công nghệ Giao thông vận tải là trường đại học công lập trực thuộc Bộ Giao thông vận tải.
            </p>
            <div className="pt-1 text-[11px] text-slate-500">
              <p className="font-bold text-[#E8560D]">ĐỀ TÀI 04 - UTT AI ASSISTANT</p>
              <p>Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên</p>
            </div>
          </div>

          {/* Cột 2: Cơ sở đào tạo chính thức */}
          <div className="space-y-3 lg:col-span-2">
            <h4 className="font-bold text-slate-900 text-sm uppercase tracking-wider border-b border-slate-200 pb-2">
              Cơ sở đào tạo Trường ĐH Công nghệ GTVT
            </h4>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div className="space-y-1 p-3 rounded-xl bg-slate-50 border border-slate-200">
                <div className="font-bold text-[#E8560D] flex items-center gap-1.5">
                  <MapPin className="w-3.5 h-3.5 shrink-0" />
                  Cơ sở chính (Hà Nội):
                </div>
                <p className="text-slate-600 text-[11px]">
                  Số 54 Phố Triều Khúc, P. Thanh Xuân Nam, Q. Thanh Xuân, TP. Hà Nội
                </p>
                <p className="text-slate-500 text-[11px] flex items-center gap-1">
                  <Phone className="w-3 h-3 text-slate-400" /> (024) 3854 4264
                </p>
              </div>

              <div className="space-y-1 p-3 rounded-xl bg-slate-50 border border-slate-200">
                <div className="font-bold text-[#E8560D] flex items-center gap-1.5">
                  <MapPin className="w-3.5 h-3.5 shrink-0" />
                  Cơ sở Vĩnh Phúc:
                </div>
                <p className="text-slate-600 text-[11px]">
                  Phường Đồng Tâm, TP. Vĩnh Yên, Tỉnh Vĩnh Phúc
                </p>
                <p className="text-slate-500 text-[11px] flex items-center gap-1">
                  <Phone className="w-3 h-3 text-slate-400" /> (0211) 3867 405
                </p>
              </div>

              <div className="space-y-1 p-3 rounded-xl bg-slate-50 border border-slate-200 sm:col-span-2">
                <div className="font-bold text-[#E8560D] flex items-center gap-1.5">
                  <MapPin className="w-3.5 h-3.5 shrink-0" />
                  Cơ sở Thái Nguyên:
                </div>
                <p className="text-slate-600 text-[11px]">
                  Phường Tân Thịnh, TP. Thái Nguyên, Tỉnh Thái Nguyên • ĐT: (0280) 3855 659
                </p>
              </div>
            </div>
          </div>

          {/* Cột 3: Liên kết nhanh */}
          <div className="space-y-3">
            <h4 className="font-bold text-slate-900 text-sm uppercase tracking-wider border-b border-slate-200 pb-2">
              Liên kết & Hệ thống
            </h4>
            <ul className="space-y-2.5 text-xs">
              <li>
                <a
                  href="https://utt.edu.vn"
                  target="_blank"
                  rel="noreferrer"
                  className="group flex items-center justify-between gap-2 px-3 py-2.5 rounded-xl bg-slate-50 border border-slate-200 hover:border-[#F26522] hover:bg-orange-50/40 text-slate-700 hover:text-[#F26522] font-medium transition-colors"
                >
                  <span className="flex items-center gap-2 min-w-0">
                    <Globe className="w-4 h-4 text-[#F26522] shrink-0" />
                    <span className="truncate">Cổng thông tin UTT (utt.edu.vn)</span>
                  </span>
                  <ExternalLink className="w-3.5 h-3.5 text-slate-400 group-hover:text-[#F26522] shrink-0" />
                </a>
              </li>
              <li>
                <a
                  href="https://tuyensinh.utt.edu.vn"
                  target="_blank"
                  rel="noreferrer"
                  className="group flex items-center justify-between gap-2 px-3 py-2.5 rounded-xl bg-slate-50 border border-slate-200 hover:border-[#F26522] hover:bg-orange-50/40 text-slate-700 hover:text-[#F26522] font-medium transition-colors"
                >
                  <span className="flex items-center gap-2 min-w-0">
                    <Globe className="w-4 h-4 text-[#F26522] shrink-0" />
                    <span className="truncate">Cổng tuyển sinh UTT</span>
                  </span>
                  <ExternalLink className="w-3.5 h-3.5 text-slate-400 group-hover:text-[#F26522] shrink-0" />
                </a>
              </li>
            </ul>
          </div>
        </div>

        {/* Dòng Disclaimer Minh bạch về đồ án */}
        <div className="pt-6 border-t border-slate-200 flex flex-col md:flex-row items-center justify-between gap-4 text-[11px] text-slate-500">
          <div className="flex items-center gap-2 text-center md:text-left">
            <AlertTriangle className="w-4 h-4 text-amber-500 shrink-0" />
            <span>
              <strong>Khuyến cáo:</strong> Website này là sản phẩm đồ án nghiên cứu khoa học / đồ án tốt nghiệp
              "UTT AI Assistant". Website không mạo danh cổng thông tin chính thức của Trường Đại học Công nghệ Giao thông vận tải.
            </span>
          </div>
          <div className="shrink-0 text-slate-400">
            © 2026 UTT AI Assistant • Đề tài 04
          </div>
        </div>
      </div>
    </footer>
  );
};
