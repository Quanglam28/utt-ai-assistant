import React, { useState } from 'react';
import { 
  Calendar, 
  Network, 
  Laptop, 
  ChevronDown, 
  Menu, 
  X, 
  FolderOpen
} from 'lucide-react';
import { CoVietNam, CoVuongQuocAnh } from '../bieu_tuong/LogoUTT';

interface Props {
  tab_hien_tai: 'trang_chu' | 'quan_ly_tai_lieu';
  setTabHienTai: (tab: 'trang_chu' | 'quan_ly_tai_lieu') => void;
}

export const ThanhDieuHuongHaiTang: React.FC<Props> = ({ tab_hien_tai, setTabHienTai }) => {
  const [mo_menu_mobile, setMoMenuMobile] = useState<boolean>(false);
  const [menu_con_hover, setMenuConHover] = useState<string | null>(null);

  const danh_sach_menu = [
    {
      ten: 'Giới thiệu',
      url: 'https://utt.edu.vn/gioi-thieu',
      cac_muc_con: [
        { ten: 'Tổng quan UTT', url: 'https://utt.edu.vn/gioi-thieu' },
        { ten: 'Cơ cấu tổ chức', url: 'https://utt.edu.vn/co-cau-to-chuc' },
        { ten: 'Sứ mạng & Tầm nhìn', url: 'https://utt.edu.vn/su-mang-tam-nhin' }
      ]
    },
    {
      ten: 'Tin tức',
      url: 'https://utt.edu.vn/tin-tuc-su-kien',
      cac_muc_con: [
        { ten: 'Tin hoạt động UTT', url: 'https://utt.edu.vn/tin-tuc-su-kien' },
        { ten: 'Thông báo học vụ', url: 'https://utt.edu.vn/thong-bao' }
      ]
    },
    {
      ten: 'Tuyển sinh',
      url: 'https://tuyensinh.utt.edu.vn',
      cac_muc_con: [
        { ten: 'Tuyển sinh Đại học chính quy', url: 'https://tuyensinh.utt.edu.vn' },
        { ten: 'Tuyển sinh Sau đại học', url: 'https://utt.edu.vn/dao-tao-sau-dai-hoc' }
      ]
    },
    {
      ten: 'Đào tạo',
      url: 'https://utt.edu.vn/dao-tao',
      cac_muc_con: [
        { ten: 'Chương trình đào tạo', url: 'https://utt.edu.vn/chuong-trinh-dao-tao' },
        { ten: 'Quy chế & Biểu mẫu đào tạo', url: 'https://utt.edu.vn/van-ban-quy-dinh' }
      ]
    },
    {
      ten: 'Khoa học',
      url: 'https://utt.edu.vn/khoa-hoc-cong-nghe',
      cac_muc_con: [
        { ten: 'Đề tài & Dự án KHCN', url: 'https://utt.edu.vn/khoa-hoc-cong-nghe' },
        { ten: 'Tạp chí GTVT', url: 'https://tapchigtvt.vn' }
      ]
    },
    {
      ten: 'Hợp tác',
      url: 'https://utt.edu.vn/hop-tac-doi-ngoai',
      cac_muc_con: [
        { ten: 'Hợp tác doanh nghiệp', url: 'https://utt.edu.vn/hop-tac-doi-ngoai' },
        { ten: 'Hợp tác quốc tế', url: 'https://utt.edu.vn/hop-tac-quoc-te' }
      ]
    },
    {
      ten: 'Thư viện',
      url: 'http://lib.utt.edu.vn',
      cac_muc_con: []
    }
  ];

  return (
    <header className="w-full relative z-30 select-none bg-white">
      {/* 1. TẦNG 1: THANH CAM ĐẬM TRÊN CÙNG (Chiều cao 44px) */}
      <div className="w-full h-[44px] bg-[#F36F21] text-white">
        <div className="max-w-[1534px] mx-auto h-full px-4 sm:px-6 md:px-10 flex items-center justify-between text-xs sm:text-[13px] font-medium tracking-wide">
          
          {/* Bên trái: Lịch tuần, Sơ đồ website, E-Office, Nút STEP 4 */}
          <div className="flex items-center gap-5 sm:gap-6">
            <a 
              href="https://utt.edu.vn/lich-tuan" 
              target="_blank" 
              rel="noreferrer"
              className="flex items-center gap-1.5 hover:text-orange-100 transition-colors"
            >
              <Calendar className="w-4 h-4 text-white" />
              <span>Lịch tuần</span>
            </a>
            <a 
              href="https://utt.edu.vn/so-do-website" 
              target="_blank" 
              rel="noreferrer"
              className="flex items-center gap-1.5 hover:text-orange-100 transition-colors"
            >
              <Network className="w-4 h-4 text-white" />
              <span>Sơ đồ website</span>
            </a>
            <a 
              href="https://eoffice.utt.edu.vn" 
              target="_blank" 
              rel="noreferrer"
              className="flex items-center gap-1.5 hover:text-orange-100 transition-colors"
            >
              <Laptop className="w-4 h-4 text-white" />
              <span>E-Office</span>
            </a>

            {/* Nút vào quản lý tài liệu STEP 4 */}
            <button
              onClick={() => setTabHienTai(tab_hien_tai === 'quan_ly_tai_lieu' ? 'trang_chu' : 'quan_ly_tai_lieu')}
              className="hidden md:flex items-center gap-1.5 px-3 py-0.5 rounded-full bg-white/20 hover:bg-white text-white hover:text-[#F36F21] text-[11px] font-bold transition-all border border-white/40 cursor-pointer shadow-sm"
              title="Quản lý tài liệu và thẩm định quy chế học vụ (STEP 4)"
            >
              <FolderOpen className="w-3.5 h-3.5" />
              <span>{tab_hien_tai === 'quan_ly_tai_lieu' ? 'Về Trang Chủ' : 'Quản lý tài liệu (STEP 4)'}</span>
            </button>
          </div>

          {/* Bên phải: Biểu tượng ngôn ngữ Việt / Anh */}
          <div className="flex items-center gap-2.5">
            <button className="hover:opacity-85 transition-opacity" title="Tiếng Việt">
              <CoVietNam className="w-6 h-4 shadow-sm" />
            </button>
            <button className="hover:opacity-85 transition-opacity" title="English">
              <CoVuongQuocAnh className="w-6 h-4 shadow-sm" />
            </button>
          </div>
        </div>
      </div>

      {/* 2. TẦNG 2: HEADER TRẮNG HOÀN TOÀN (Chiều cao 100px - 105px) */}
      <div className="w-full h-[85px] sm:h-[105px] bg-white border-b border-slate-200/90 shadow-sm relative">
        <div className="max-w-[1534px] mx-auto h-full px-4 sm:px-6 md:px-10 flex items-center justify-between">
          
          {/* Bên trái: Logo UTT và Tên trường */}
          <div 
            className="flex items-center gap-3 cursor-pointer shrink-0" 
            onClick={() => setTabHienTai('trang_chu')}
          >
            <img 
              src="/hinh_anh/logo_utt_header.png" 
              alt="Logo Trường Đại học Công nghệ Giao thông vận tải" 
              className="h-[52px] sm:h-[66px] md:h-[74px] w-auto object-contain"
            />
          </div>

          {/* Menu ngang bên phải logo - gọn gàng ở nửa trái, KHÔNG BỊ CHATBOT CHE */}
          <nav className="hidden lg:flex items-center gap-3.5 xl:gap-5 text-[#334155] font-semibold text-[13px] xl:text-[13.5px] whitespace-nowrap ml-6 xl:ml-10 mr-auto">
            {danh_sach_menu.map((menu) => (
              <div 
                key={menu.ten} 
                className="relative py-4 group"
                onMouseEnter={() => setMenuConHover(menu.ten)}
                onMouseLeave={() => setMenuConHover(null)}
              >
                <a 
                  href={menu.url}
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center gap-1 hover:text-[#F36F21] transition-colors"
                >
                  <span>{menu.ten}</span>
                  {menu.cac_muc_con.length > 0 && (
                    <ChevronDown className="w-3 h-3 text-slate-400 group-hover:text-[#F36F21] group-hover:rotate-180 transition-all" />
                  )}
                </a>

                {/* Dropdown Menu con */}
                {menu.cac_muc_con.length > 0 && menu_con_hover === menu.ten && (
                  <div className="absolute top-full left-0 w-56 bg-white border border-slate-200 rounded-xl shadow-xl py-2 z-50 animate-fadeIn">
                    {menu.cac_muc_con.map((con) => (
                      <a
                        key={con.ten}
                        href={con.url}
                        target="_blank"
                        rel="noreferrer"
                        className="block px-4 py-2 text-xs text-slate-700 hover:bg-orange-50 hover:text-[#F36F21] transition-colors"
                      >
                        {con.ten}
                      </a>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </nav>

          {/* Nút mở Menu Mobile */}
          <div className="lg:hidden flex items-center gap-2">
            <button
              onClick={() => setTabHienTai(tab_hien_tai === 'quan_ly_tai_lieu' ? 'trang_chu' : 'quan_ly_tai_lieu')}
              className="p-2 rounded-xl bg-orange-50 text-[#F36F21] text-xs font-bold"
            >
              <FolderOpen className="w-4 h-4" />
            </button>
            <button 
              onClick={() => setMoMenuMobile(!mo_menu_mobile)}
              className="p-2 rounded-xl text-slate-700 hover:bg-slate-100"
            >
              {mo_menu_mobile ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>

        {/* Ngăn kéo Menu Mobile */}
        {mo_menu_mobile && (
          <div className="lg:hidden bg-white border-b border-slate-200 px-6 py-4 space-y-3 shadow-lg">
            {danh_sach_menu.map((menu) => (
              <a
                key={menu.ten}
                href={menu.url}
                target="_blank"
                rel="noreferrer"
                className="block text-sm font-semibold text-slate-700 hover:text-[#F36F21] py-1 border-b border-slate-100"
              >
                {menu.ten}
              </a>
            ))}
          </div>
        )}
      </div>
    </header>
  );
};
