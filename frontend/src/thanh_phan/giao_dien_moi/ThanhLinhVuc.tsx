import React from 'react';
import { GraduationCap, FlaskConical, Handshake, Bus, Leaf } from 'lucide-react';

export const ThanhLinhVuc: React.FC = () => {
  const danh_sach_linh_vuc = [
    { ten: 'Đào tạo', icon: GraduationCap, url: 'https://utt.edu.vn/dao-tao' },
    { ten: 'Nghiên cứu khoa học', icon: FlaskConical, url: 'https://utt.edu.vn/khoa-hoc-cong-nghe' },
    { ten: 'Hợp tác quốc tế', icon: Handshake, url: 'https://utt.edu.vn/hop-tac-quoc-te' },
    { ten: 'Giao thông thông minh', icon: Bus, url: 'https://utt.edu.vn' },
    { ten: 'Phát triển bền vững', icon: Leaf, url: 'https://utt.edu.vn' },
  ];

  return (
    <div className="w-full max-w-[760px] mx-auto bg-white/95 backdrop-blur-sm rounded-xl shadow-md border border-[#E2E8F0] px-4 sm:px-6 py-2.5 flex items-center justify-between gap-3 sm:gap-6 select-none relative z-10">
      {danh_sach_linh_vuc.map((item) => {
        const Icon = item.icon;
        return (
          <a
            key={item.ten}
            href={item.url}
            target="_blank"
            rel="noreferrer"
            className="flex flex-col items-center gap-1 group text-[#102A50] hover:text-[#F56600] transition-colors cursor-pointer flex-1"
          >
            <div className="w-7 h-7 sm:w-8 sm:h-8 rounded-full flex items-center justify-center text-[#F56600] group-hover:scale-105 transition-transform">
              <Icon className="w-4 h-4 sm:w-5 sm:h-5 stroke-[2]" />
            </div>
            <span className="text-[11px] sm:text-xs font-semibold whitespace-nowrap text-center leading-tight">
              {item.ten}
            </span>
          </a>
        );
      })}
    </div>
  );
};
