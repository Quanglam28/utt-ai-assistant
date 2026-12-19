import React, { useState } from 'react';
import { DauHopThoai } from './DauHopThoai';
import { BieuNguChatbox } from './BieuNguChatbox';
import { BieuMauChaoMung, ThongTinNguoiDung } from './BieuMauChaoMung';
import { ManHinhTroChuyen } from './ManHinhTroChuyen';
import { NutMoChatbox } from './NutMoChatbox';

interface PropsHopThoai {
  mac_dinh_mo?: boolean;
}

export const HopThoaiTroLyAo: React.FC<PropsHopThoai> = ({ mac_dinh_mo = true }) => {
  const [mo_hop_thoai, setMoHopThoai] = useState<boolean>(mac_dinh_mo);
  const [phong_to, setPhongTo] = useState<boolean>(false);
  const [man_hinh, setManHinh] = useState<'chao_mung' | 'tro_chuyen'>(() => {
    try {
      return localStorage.getItem('utt_live_chat_session_v1') ? 'tro_chuyen' : 'chao_mung';
    } catch {
      return 'chao_mung';
    }
  });
  const [lienHe, setLienHe] = useState<ThongTinNguoiDung>();
  const [ten_nguoi_dung, setTenNguoiDung] = useState<string>('');
  const [doi_tuong, setDoiTuong] = useState<string>('SINH_VIEN');

  // Xử lý khi người dùng hoàn thành biểu mẫu chào mừng
  const xu_ly_hoan_thanh_bieu_mau = (thong_tin: ThongTinNguoiDung) => {
    setLienHe(thong_tin);
    setTenNguoiDung(thong_tin.ho_va_ten);
    setDoiTuong(thong_tin.doi_tuong || 'SINH_VIEN');
    setKhoaLamMoi((k) => k + 1);
    setManHinh('tro_chuyen');
  };

  // Xử lý khi người dùng chọn chế độ khách (bỏ qua biểu mẫu)
  const xu_ly_che_do_khach = (doi_tuong_khach?: string) => {
    setLienHe(undefined);
    setTenNguoiDung('');
    setDoiTuong(doi_tuong_khach || 'KHAC');
    setManHinh('tro_chuyen');
  };

  const [khoa_lam_moi, setKhoaLamMoi] = useState<number>(0);

  // Làm mới hội thoại
  const xu_ly_lam_moi = () => {
    setManHinh('tro_chuyen');
    setKhoaLamMoi((k) => k + 1);
  };

  // Quay lại biểu mẫu chào mừng
  const xu_ly_quay_lai_bieu_mau = () => {
    setManHinh('chao_mung');
  };

  // Thay đổi đối tượng người dùng trực tiếp trong phiên hội thoại (Mục VII)
  const xu_ly_doi_doi_tuong = (doi_tuong_moi: string) => {
    setDoiTuong(doi_tuong_moi);
  };

  return (
    <>
      {/* 1. NÚT NỔI Ở GÓC PHẢI DƯỚI KHI CHATBOX ĐÓNG */}
      {!mo_hop_thoai && <NutMoChatbox onMo={() => setMoHopThoai(true)} />}

      {/* 2. CỬA SỔ CHATBOX NỔI (MODERN MINIMAL) */}
      {mo_hop_thoai && (
        <div
          className={`fixed z-50 transition-all duration-200 bg-white rounded-[20px] shadow-2xl shadow-orange-950/20 border border-[#E2E8F0] flex flex-col overflow-hidden ${
            phong_to
              ? 'inset-3 sm:inset-6 md:inset-10 w-auto h-auto max-h-none'
              : 'bottom-4 sm:bottom-6 right-3 sm:right-6 w-[calc(100vw-24px)] sm:w-[410px] md:w-[420px] h-[610px] max-h-[calc(100vh-60px)]'
          }`}
          role="dialog"
          aria-label="Cửa sổ Tư vấn tuyển sinh UTT"
        >
          {/* A. HEADER CAM PHẲNG #F56600 (Bo góc trên 20px) */}
          <DauHopThoai
            phong_to={phong_to}
            onPhongTo={() => setPhongTo(!phong_to)}
            onDong={() => setMoHopThoai(false)}
            onLamMoi={xu_ly_lam_moi}
            dang_o_tro_chuyen={man_hinh === 'tro_chuyen'}
          />

          {/* B. THÂN CHATBOX: CHUYỂN ĐỔI GIỮA CHÀO MỪNG VÀ HỘI THOẠI */}
          {man_hinh === 'chao_mung' ? (
            <BieuMauChaoMung
              thong_tin_cu={lienHe}
              doi_tuong_cu={doi_tuong}
              onHoanThanh={xu_ly_hoan_thanh_bieu_mau}
              onCheDoKhach={xu_ly_che_do_khach}
            />
          ) : (
            /* Màn hình hỏi đáp RAG với Trợ lý AI UTT có Cá nhân hóa theo đối tượng */
            <ManHinhTroChuyen
              key={khoa_lam_moi}
              lienHe={lienHe}
              ten_nguoi_dung={ten_nguoi_dung}
              doi_tuong_hien_tai={doi_tuong}
              onDoiDoiTuong={xu_ly_doi_doi_tuong}
              onQuayLaiBieuMau={xu_ly_quay_lai_bieu_mau}
            />
          )}
        </div>
      )}
    </>
  );
};
