import React from 'react';
import { BieuTuongCauUTT } from '../bieu_tuong/LogoUTT';

interface PropsNutMoChatbox {
  onMo: () => void;
}

/**
 * Nút mở Chatbox UTT - Phong cách Modern Minimal:
 * Màu cam #F56600 đồng bộ nhận diện, bo góc mềm, không animation gây mất tập trung.
 */
export const NutMoChatbox: React.FC<PropsNutMoChatbox> = ({ onMo }) => {
  return (
    <div className="fixed bottom-6 right-6 z-50 select-none">
      <button
        onClick={onMo}
        className="flex items-center gap-2.5 px-4 py-2.5 bg-[#F56600] hover:bg-[#E05C00] text-white rounded-2xl shadow-lg shadow-orange-950/15 border border-white/30 transition-all hover:scale-105 active:scale-95 cursor-pointer group"
        title="Mở Tư vấn tuyển sinh UTT"
        aria-label="Mở Tư vấn tuyển sinh UTT"
      >
        <div className="w-8 h-8 rounded-full bg-white flex items-center justify-center p-1.5 shadow-xs shrink-0">
          <BieuTuongCauUTT className="w-5 h-5 text-[#F56600]" mau_sac="#F56600" />
        </div>
        <div className="text-left pr-1">
          <div className="text-[10px] text-white/90 leading-tight">Trò chuyện cùng</div>
          <div className="font-bold text-xs leading-tight tracking-wide">
            Tư vấn tuyển sinh UTT
          </div>
        </div>
      </button>
    </div>
  );
};
