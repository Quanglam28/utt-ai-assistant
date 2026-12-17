import React from 'react';
import { GraduationCap } from 'lucide-react';
import { BieuTuongCauUTT } from '../bieu_tuong/LogoUTT';

/**
 * Banner Chatbox - Phong cách Modern Minimal:
 * - Chiều cao gọn 130px (120-150px)
 * - 1 ảnh tòa nhà UTT sắc nét bên phải với gradient chuyển mượt
 * - Typography sans-serif hiện đại, bỏ font uốn lượn rườm rà
 * - Bỏ họa tiết đường cong dư thừa
 */
export const BieuNguChatbox: React.FC = () => {
  return (
    <div className="relative w-full h-[130px] overflow-hidden bg-[#FFF8F1] select-none shrink-0 border-b border-[#E2E8F0]">
      {/* 1. Ảnh tòa nhà UTT sắc nét bên phải với gradient fade nhẹ */}
      <div className="absolute top-0 right-0 w-[52%] h-full pointer-events-none">
        <img
          src="/hinh_anh/chatbox/toa_nha_utt_goc.jpg"
          alt="Tòa nhà ĐH Công nghệ Giao thông vận tải"
          className="w-full h-full object-cover object-left"
        />
        <div className="absolute inset-0 bg-gradient-to-r from-[#FFF8F1] via-[#FFF8F1]/60 to-transparent w-2/5" />
      </div>

      {/* 2. Nội dung nhận diện & Typography hiện đại bên trái */}
      <div className="relative z-10 h-full p-4 flex flex-col justify-between max-w-[62%] text-left">
        {/* Logo và tên trường */}
        <div className="flex items-center gap-1.5">
          <div className="w-5 h-5 shrink-0 flex items-center justify-center">
            <BieuTuongCauUTT className="w-4 h-4 text-[#F56600]" mau_sac="#F56600" />
          </div>
          <div className="flex flex-col">
            <span className="font-bold text-[8.5px] uppercase tracking-tight text-[#102A50] leading-tight">
              TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GIAO THÔNG VẬN TẢI
            </span>
            <span className="text-[6.5px] uppercase tracking-wider text-slate-500 font-medium">
              UNIVERSITY OF TRANSPORT TECHNOLOGY
            </span>
          </div>
        </div>

        {/* Tiêu đề Tư vấn tuyển sinh & Đại học UTT (Hiện đại, tối giản) */}
        <div className="space-y-0.5 pb-0.5">
          <div className="flex items-center gap-1.5">
            <span className="font-semibold text-xs text-[#102A50] tracking-wide">
              Tư vấn tuyển sinh
            </span>
            <span className="w-4 h-4 rounded-full bg-orange-100 flex items-center justify-center text-[#F56600]">
              <GraduationCap className="w-2.5 h-2.5" />
            </span>
          </div>
          <h2 className="text-xl font-black text-[#F56600] tracking-tight leading-tight">
            ĐẠI HỌC UTT
          </h2>
        </div>
      </div>
    </div>
  );
};
