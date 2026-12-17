import React, { useState } from 'react';
import { ChevronDown, Search, Menu, X } from 'lucide-react';

export const DauTrangUTT: React.FC<{ veTrangChu?: () => void }> = ({ veTrangChu }) => {
  const [mo_menu_mobile, setMoMenuMobile] = useState<boolean>(false);
  const [menu_hover, setMenuHover] = useState<string | null>(null);

  const danh_sach_menu = [
    { ten: 'Giới thiệu', co_dropdown: true, url: 'https://utt.edu.vn/gioi-thieu' },
    { ten: 'Tin tức', co_dropdown: false, url: 'https://utt.edu.vn/tin-tuc-su-kien' },
    { ten: 'Tuyển sinh', co_dropdown: false, url: 'https://tuyensinh.utt.edu.vn' },
    { ten: 'Đào tạo', co_dropdown: true, url: 'https://utt.edu.vn/dao-tao' },
    { ten: 'Nghiên cứu', co_dropdown: true, url: 'https://utt.edu.vn/khoa-hoc-cong-nghe' },
    { ten: 'Hợp tác', co_dropdown: true, url: 'https://utt.edu.vn/hop-tac-doi-ngoai' },
    { ten: 'Sinh viên', co_dropdown: true, url: 'https://utt.edu.vn/cong-tac-sinh-vien' },
    { ten: 'Thư viện', co_dropdown: true, url: 'http://lib.utt.edu.vn' },
  ];

  return (
    <header className="w-full h-[84px] sm:h-[94px] bg-white border-b border-slate-200/90 shadow-sm relative z-20 select-none">
      <div className="max-w-[1648px] mx-auto h-full px-6 sm:px-10 md:px-12 flex items-center justify-between">
        
        {/* Bên trái: Logo UTT và Tên trường song ngữ (Lớn, rõ nét, chuẩn ảnh mẫu) */}
        <div 
          className="flex items-center gap-3 cursor-pointer shrink-0"
          onClick={veTrangChu}
        >
          <img
            src="/hinh_anh/logo_utt_header.png"
            alt="Trường Đại học Công nghệ Giao thông vận tải"
            className="h-[60px] sm:h-[72px] md:h-[82px] w-auto object-contain"
          />
        </div>

        {/* Menu ngang bên phải logo */}
        <nav className="hidden lg:flex items-center gap-4 xl:gap-6 text-[#334155] font-semibold text-[13px] xl:text-[14px] whitespace-nowrap">
          {danh_sach_menu.map((item) => (
            <div
              key={item.ten}
              className="relative py-4 group"
              onMouseEnter={() => setMenuHover(item.ten)}
              onMouseLeave={() => setMenuHover(null)}
            >
              <a
                href={item.url}
                target="_blank"
                rel="noreferrer"
                className="flex items-center gap-1 hover:text-[#E8560D] transition-colors"
              >
                <span>{item.ten}</span>
                {item.co_dropdown && (
                  <ChevronDown className="w-3.5 h-3.5 text-slate-400 group-hover:text-[#E8560D] group-hover:rotate-180 transition-all" />
                )}
              </a>
            </div>
          ))}

          {/* Biểu tượng tìm kiếm hình tròn nền cam rất nhạt (Chuẩn ảnh mẫu) */}
          <button
            className="w-8 h-8 rounded-full bg-orange-50 text-[#E8560D] border border-orange-100 flex items-center justify-center hover:bg-orange-100 transition-colors shadow-sm cursor-pointer ml-1"
            title="Tìm kiếm thông tin"
          >
            <Search className="w-4 h-4 text-[#E8560D]" />
          </button>
        </nav>

        {/* Nút Mobile */}
        <div className="lg:hidden flex items-center gap-2">
          <button 
            onClick={() => setMoMenuMobile(!mo_menu_mobile)}
            className="p-2 rounded-xl text-slate-700 hover:bg-slate-100 cursor-pointer"
          >
            {mo_menu_mobile ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
      </div>

      {/* Drawer mobile */}
      {mo_menu_mobile && (
        <div className="lg:hidden bg-white border-b border-slate-200 px-6 py-4 space-y-2.5 shadow-lg">
          {danh_sach_menu.map((item) => (
            <a
              key={item.ten}
              href={item.url}
              target="_blank"
              rel="noreferrer"
              className="block text-sm font-semibold text-slate-700 hover:text-[#E8560D] py-1 border-b border-slate-100"
            >
              {item.ten}
            </a>
          ))}
        </div>
      )}
    </header>
  );
};
