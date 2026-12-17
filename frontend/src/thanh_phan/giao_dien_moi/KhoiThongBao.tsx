import React from 'react';
import { Bell, ArrowRight, ChevronRight } from 'lucide-react';

export const KhoiThongBao: React.FC = () => {
  const danh_sach_thong_bao = [
    {
      ngay: '12/11',
      noi_dung: 'Về việc tham gia BHYT năm 2027 bắt buộc đối với sinh viên khóa 74-76',
      url: 'https://utt.edu.vn/thong-bao'
    },
    {
      ngay: '10/11',
      noi_dung: 'Thông báo về việc góp ý dự thảo Thông tư quy định tiêu chuẩn, điều kiện xây dựng, biên soạn, chỉnh sửa...',
      url: 'https://utt.edu.vn/thong-bao'
    },
    {
      ngay: '05/11',
      noi_dung: 'Kế hoạch tổ chức Lễ kỷ niệm Ngày Nhà giáo Việt Nam 20/11',
      url: 'https://utt.edu.vn/thong-bao'
    }
  ];

  return (
    <div className="bg-white rounded-2xl p-4 sm:p-5 border border-slate-200/80 shadow-sm flex flex-col justify-between">
      <div className="space-y-3.5">
        
        {/* Header Khối Thông báo */}
        <div className="flex items-center justify-between pb-2 border-b border-slate-100">
          <div className="flex items-center gap-2 text-[#E8560D] font-extrabold text-sm sm:text-base tracking-tight">
            <Bell className="w-4 h-4 text-[#E8560D]" />
            <span>Thông báo</span>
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
          {danh_sach_thong_bao.map((tb, idx) => (
            <a
              key={idx}
              href={tb.url}
              target="_blank"
              rel="noreferrer"
              className="flex items-center gap-3 group hover:bg-orange-50/50 p-1.5 rounded-xl transition-colors cursor-pointer"
            >
              <div className="w-12 h-10 rounded-xl bg-[#E8560D] text-white flex items-center justify-center font-bold text-xs shrink-0 shadow-sm">
                {tb.ngay}
              </div>
              <p className="flex-1 text-xs font-semibold text-slate-800 group-hover:text-[#E8560D] line-clamp-2 leading-tight transition-colors">
                {tb.noi_dung}
              </p>
              <ChevronRight className="w-4 h-4 text-slate-400 group-hover:text-[#E8560D] shrink-0" />
            </a>
          ))}
        </div>

      </div>
    </div>
  );
};
