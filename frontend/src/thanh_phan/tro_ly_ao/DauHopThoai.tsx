import React from 'react';
import { Maximize2, Minimize2, X, RefreshCw } from 'lucide-react';
import { BieuTuongCauUTT } from '../bieu_tuong/LogoUTT';

interface PropsDauHopThoai {
  phong_to: boolean;
  onPhongTo: () => void;
  onDong: () => void;
  onLamMoi?: () => void;
  dang_o_tro_chuyen?: boolean;
}

/**
 * Header Chatbox UTT AI Assistant - Modern Minimal
 * Nền cam phẳng #F56600, bo góc trên 20px,
 * Logo tròn vòm cầu trắng, typography tinh tế, các nút điều khiển tối giản.
 */
export const DauHopThoai: React.FC<PropsDauHopThoai> = ({
  phong_to,
  onPhongTo,
  onDong,
  onLamMoi,
  dang_o_tro_chuyen = false,
}) => {
  return (
    <div className="w-full h-14 bg-gradient-to-r from-[#F56600] to-[#E65100] text-white px-3.5 sm:px-4 rounded-t-[20px] flex items-center justify-between shadow-xs shrink-0 select-none relative z-20">
      {/* Khối Logo tròn vòm cầu và Tiêu đề */}
      <div className="flex items-center gap-2.5">
        <div className="w-8 h-8 rounded-full bg-white flex items-center justify-center p-1.5 shadow-xs shrink-0">
          <BieuTuongCauUTT className="w-5 h-5 text-[#F56600]" mau_sac="#F56600" />
        </div>
        <div className="flex flex-col text-left">
          <span className="text-[11px] text-white/90 font-normal leading-tight">
            Trò chuyện cùng
          </span>
          <span className="font-bold text-[14.5px] leading-tight text-white tracking-tight">
            Tư vấn tuyển sinh UTT
          </span>
        </div>
      </div>

      {/* Các nút điều khiển bên phải (nền mờ nhẹ bo góc tròn như ảnh mẫu) */}
      <div className="flex items-center gap-1.5">
        {dang_o_tro_chuyen && onLamMoi && (
          <button
            onClick={onLamMoi}
            className="w-7 h-7 rounded-lg bg-white/20 hover:bg-white/30 flex items-center justify-center text-white transition-colors cursor-pointer"
            title="Làm mới cuộc trò chuyện"
            aria-label="Làm mới cuộc trò chuyện"
          >
            <RefreshCw className="w-3.5 h-3.5" />
          </button>
        )}

        {/* Nút phóng to / thu nhỏ */}
        <button
          onClick={onPhongTo}
          className="w-7 h-7 rounded-lg bg-white/20 hover:bg-white/30 flex items-center justify-center text-white transition-colors cursor-pointer"
          title={phong_to ? 'Thu nhỏ cửa sổ' : 'Phóng to cửa sổ'}
          aria-label={phong_to ? 'Thu nhỏ cửa sổ' : 'Phóng to cửa sổ'}
        >
          {phong_to ? <Minimize2 className="w-3.5 h-3.5" /> : <Maximize2 className="w-3.5 h-3.5" />}
        </button>

        {/* Nút đóng */}
        <button
          onClick={onDong}
          className="w-7 h-7 rounded-lg bg-white/20 hover:bg-white/30 flex items-center justify-center text-white transition-colors cursor-pointer"
          title="Đóng Chatbox"
          aria-label="Đóng Chatbox"
        >
          <X className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
};
