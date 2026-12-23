import React, { useState } from 'react';
import {
  User,
  Lock,
  Eye,
  EyeOff,
  Shield,
  ShieldCheck,
  ExternalLink,
  AlertCircle,
  Loader2,
  MessageSquareMore,
  Ticket,
  BookOpen,
  X,
  Info,
} from 'lucide-react';
import { BieuTuongCauUTT } from '../bieu_tuong/LogoUTT';
import { HoaTietCauUTT, NhanDienTruongUTT } from './HoaTietCauUTT';

interface Props {
  tenDangNhap: string;
  setTenDangNhap: (value: string) => void;
  matKhau: string;
  setMatKhau: (value: string) => void;
  ghiNho: boolean;
  setGhiNho: (value: boolean) => void;
  dangDangNhap: boolean;
  loiDangNhap: string | null;
  onSubmit: (e: React.FormEvent) => void;
}

export const TrangDangNhapCanBo: React.FC<Props> = ({
  tenDangNhap,
  setTenDangNhap,
  matKhau,
  setMatKhau,
  ghiNho,
  setGhiNho,
  dangDangNhap,
  loiDangNhap,
  onSubmit,
}) => {
  const [hienMatKhau, setHienMatKhau] = useState(false);
  const [moQuenMatKhau, setMoQuenMatKhau] = useState(false);

  return (
    <div className="min-h-screen bg-[#F1F5F9] flex flex-col font-sans text-[#0E3B6E]">
      {/* 1. TOP STRIP NAVY + VIỀN CAM */}
      <div className="h-3 bg-[#0E3B6E] border-b-[2px] border-[#F26522] shrink-0" />

      {/* 2. HEADER TRẮNG ĐỒNG BỘ THƯƠNG HIỆU UTT */}
      <header className="relative bg-white border-b-[3px] border-[#F26522] shadow-2xs overflow-hidden shrink-0">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 h-[74px] flex items-center justify-between gap-4 relative z-10">
          <NhanDienTruongUTT />
          <div className="hidden md:flex items-center pointer-events-none select-none opacity-15">
            <HoaTietCauUTT className="w-56 h-16" mau="#0E3B6E" />
          </div>
        </div>
      </header>

      {/* 3. CARD ĐĂNG NHẬP CĂN GIỮA 2 CỘT (~56% / ~44%) */}
      <main className="flex-1 flex items-center justify-center px-4 py-8 sm:py-12">
        <div className="w-full max-w-[960px] bg-white rounded-[14px] shadow-[0_14px_38px_rgba(14,59,110,0.12)] border border-[#E2E8F0] overflow-hidden grid grid-cols-1 md:grid-cols-[56%_44%]">
          {/* CỘT TRÁI: ẢNH TÒA NHÀ UTT + DẢI CHÉO CAM-NAVY + 3 THẺ KÍNH MỜ */}
          <div className="relative min-h-[320px] md:min-h-[470px] bg-[#0E3B6E] overflow-hidden flex flex-col justify-center p-7 sm:p-9 lg:p-10">
            {/* Ảnh khuôn viên/tòa nhà UTT thực tế trong repo */}
            <img
              src="/hinh_anh/chatbox/toa_nha_utt_goc.jpg"
              alt="Khuôn viên Trường Đại học Công nghệ Giao thông vận tải"
              className="absolute inset-0 w-full h-full object-cover object-center scale-[1.02]"
            />

            {/* Lớp phủ gradient Navy từ trái sang phải để chữ luôn sắc nét */}
            <div
              className="absolute inset-0"
              style={{
                background:
                  'linear-gradient(96deg, rgba(14,59,110,0.95) 0%, rgba(14,59,110,0.84) 44%, rgba(14,59,110,0.34) 76%, rgba(14,59,110,0.12) 100%)',
              }}
            />

            {/* Dải chéo trang trí trên-trái (Navy đậm + Cam UTT) */}
            <svg
              className="absolute top-0 left-0 w-64 h-28 pointer-events-none"
              viewBox="0 0 260 110"
              preserveAspectRatio="none"
              aria-hidden="true"
            >
              <polygon points="0,0 165,0 60,110 0,110" fill="#0E3B6E" opacity="0.88" />
              <polygon points="150,0 202,0 97,110 45,110" fill="#F26522" opacity="0.92" />
            </svg>

            {/* Dải chéo trang trí dưới-phải (Cam UTT + Navy đậm) */}
            <svg
              className="absolute bottom-0 right-0 w-52 h-36 pointer-events-none"
              viewBox="0 0 210 140"
              preserveAspectRatio="none"
              aria-hidden="true"
            >
              <polygon points="118,140 210,48 210,78 148,140" fill="#F26522" opacity="0.95" />
              <polygon points="148,140 210,78 210,140" fill="#0E3B6E" opacity="0.96" />
            </svg>

            {/* Nội dung cột trái */}
            <div className="relative z-10 max-w-[330px]">
              <div className="w-12 h-12 rounded-xl bg-[#F26522] flex items-center justify-center shadow-md mb-5">
                <BieuTuongCauUTT className="w-7 h-7" mau_sac="#FFFFFF" />
              </div>

              <h1 className="text-2xl sm:text-[26px] font-extrabold text-white tracking-tight leading-snug drop-shadow-xs">
                Cổng Cán bộ Tư vấn UTT
              </h1>
              <p className="text-xs sm:text-sm text-blue-100/95 mt-2 leading-relaxed">
                Đăng nhập điều hành Live Chat, Ticket &amp; Kho tri thức
              </p>

              {/* 3 thẻ ngang hiệu ứng kính mờ */}
              <div className="mt-6 space-y-2.5 max-w-[270px]">
                {[
                  { icon: MessageSquareMore, nhan: 'Live Chat' },
                  { icon: Ticket, nhan: 'Ticket' },
                  { icon: BookOpen, nhan: 'Kho tri thức' },
                ].map((item) => {
                  const Icon = item.icon;
                  return (
                    <div
                      key={item.nhan}
                      className="flex items-center gap-3 px-4 py-2.5 rounded-lg bg-[#0E3B6E]/50 backdrop-blur-md border border-white/30 border-l-[3px] border-l-[#F26522] text-white text-sm font-semibold shadow-xs"
                    >
                      <Icon className="w-4 h-4 text-white/95 shrink-0" />
                      <span>{item.nhan}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          {/* CỘT PHẢI: HEADER NAVY + FORM ĐĂNG NHẬP */}
          <div className="flex flex-col bg-white">
            {/* Thanh tiêu đề form */}
            <div className="bg-[#0E3B6E] border-b-[3px] border-[#F26522] px-6 sm:px-7 py-4 flex items-center gap-2.5 text-white">
              <Shield className="w-5 h-5 text-white shrink-0" />
              <h2 className="text-base font-bold tracking-tight">Đăng nhập hệ thống</h2>
            </div>

            {/* Form nền trắng */}
            <form onSubmit={onSubmit} className="flex-1 p-6 sm:p-7 flex flex-col justify-center space-y-4">
              {loiDangNhap && (
                <div
                  role="alert"
                  className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-start gap-2"
                >
                  <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
                  <span>{loiDangNhap}</span>
                </div>
              )}

              <div>
                <label
                  htmlFor="utt-staff-username"
                  className="block text-xs font-bold text-[#0E3B6E] mb-1.5"
                >
                  Tên đăng nhập cán bộ
                </label>
                <div className="relative">
                  <User className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input
                    id="utt-staff-username"
                    type="text"
                    value={tenDangNhap}
                    onChange={(e) => setTenDangNhap(e.target.value)}
                    placeholder="Nhập tên đăng nhập..."
                    autoComplete="username"
                    required
                    className="w-full pl-10 pr-3.5 py-2.5 text-sm rounded-lg border border-slate-300 bg-white text-[#0E3B6E] placeholder:text-slate-400 focus:outline-none focus:border-[#F26522] focus:ring-2 focus:ring-[#F26522]/20 transition-colors"
                  />
                </div>
              </div>

              <div>
                <label
                  htmlFor="utt-staff-password"
                  className="block text-xs font-bold text-[#0E3B6E] mb-1.5"
                >
                  Mật khẩu
                </label>
                <div className="relative">
                  <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input
                    id="utt-staff-password"
                    type={hienMatKhau ? 'text' : 'password'}
                    value={matKhau}
                    onChange={(e) => setMatKhau(e.target.value)}
                    placeholder="Nhập mật khẩu..."
                    autoComplete="current-password"
                    required
                    className="w-full pl-10 pr-10 py-2.5 text-sm rounded-lg border border-slate-300 bg-white text-[#0E3B6E] placeholder:text-slate-400 focus:outline-none focus:border-[#F26522] focus:ring-2 focus:ring-[#F26522]/20 transition-colors"
                  />
                  <button
                    type="button"
                    onClick={() => setHienMatKhau((prev) => !prev)}
                    aria-label={hienMatKhau ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
                    className="absolute right-2.5 top-1/2 -translate-y-1/2 p-1 rounded text-slate-400 hover:text-[#0E3B6E] transition-colors cursor-pointer"
                  >
                    {hienMatKhau ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
              </div>

              {/* Hàng tùy chọn: Ghi nhớ đăng nhập & Quên mật khẩu */}
              <div className="flex items-center justify-between gap-2 pt-0.5 text-xs">
                <label className="inline-flex items-center gap-2 text-slate-600 cursor-pointer select-none">
                  <input
                    type="checkbox"
                    checked={ghiNho}
                    onChange={(e) => setGhiNho(e.target.checked)}
                    className="w-4 h-4 rounded border-slate-300 accent-[#F26522] cursor-pointer"
                  />
                  <span className="font-medium">Ghi nhớ đăng nhập</span>
                </label>

                <button
                  type="button"
                  onClick={() => setMoQuenMatKhau(true)}
                  className="font-semibold text-[#0E3B6E] hover:text-[#F26522] hover:underline transition-colors cursor-pointer"
                >
                  Quên mật khẩu?
                </button>
              </div>

              {/* Nút chính cam UTT */}
              <button
                type="submit"
                disabled={dangDangNhap}
                className="w-full py-2.5 px-4 rounded-lg bg-[#F26522] hover:bg-[#DC5617] disabled:opacity-60 text-white font-bold text-sm shadow-xs transition-colors flex items-center justify-center gap-2 cursor-pointer mt-1"
              >
                {dangDangNhap ? (
                  <Loader2 className="w-4 h-4 animate-spin" />
                ) : (
                  <ShieldCheck className="w-4 h-4" />
                )}
                <span>{dangDangNhap ? 'Đang xác thực...' : 'Đăng nhập hệ thống'}</span>
              </button>

              {/* Nút phụ quay lại trang sinh viên */}
              <a
                href="/"
                className="w-full py-2.5 px-4 rounded-lg border border-slate-300 hover:border-[#0E3B6E] bg-white hover:bg-slate-50 text-[#0E3B6E] font-semibold text-sm transition-colors flex items-center justify-center gap-2"
              >
                <ExternalLink className="w-4 h-4 text-[#0E3B6E]" />
                <span>Quay lại Cổng Tư vấn Sinh viên</span>
              </a>
            </form>
          </div>
        </div>
      </main>

      {/* 4. FOOTER ĐÁY NAVY + VIỀN CAM */}
      <footer className="bg-[#0E3B6E] border-t-[3px] border-[#F26522] py-3 px-4 text-center text-white text-xs font-bold uppercase tracking-wider shrink-0">
        TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GIAO THÔNG VẬN TẢI
      </footer>

      {/* MODAL GỌN HƯỚNG DẪN QUÊN MẬT KHẨU */}
      {moQuenMatKhau && (
        <div
          className="fixed inset-0 bg-slate-900/45 z-50 flex items-center justify-center p-4"
          onClick={() => setMoQuenMatKhau(false)}
        >
          <div
            className="w-full max-w-sm bg-white rounded-xl border border-[#E2E8F0] shadow-xl overflow-hidden"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="bg-[#0E3B6E] px-5 py-3.5 text-white flex items-center justify-between border-b-2 border-[#F26522]">
              <div className="flex items-center gap-2 text-sm font-bold">
                <Info className="w-4 h-4 text-[#F26522]" />
                <span>Hỗ trợ cấp lại mật khẩu</span>
              </div>
              <button
                type="button"
                onClick={() => setMoQuenMatKhau(false)}
                aria-label="Đóng thông báo"
                className="p-1 rounded hover:bg-white/10 text-white/80 hover:text-white cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="p-5 space-y-3 text-xs text-slate-600 leading-relaxed">
              <p>
                Tài khoản Cán bộ Tư vấn UTT được quản lý tập trung theo phân quyền nội bộ (RBAC).
              </p>
              <p>
                Nếu quên mật khẩu hoặc bị khóa phiên, vui lòng liên hệ trực tiếp{' '}
                <strong className="text-[#0E3B6E]">Quản trị viên hệ thống UTT AI Assistant</strong>{' '}
                hoặc bộ phận phụ trách công nghệ thông tin của đơn vị để được xác minh và cấp lại mật khẩu an toàn.
              </p>
              <div className="pt-2 flex justify-end">
                <button
                  type="button"
                  onClick={() => setMoQuenMatKhau(false)}
                  className="px-4 py-2 rounded-lg bg-[#0E3B6E] hover:bg-[#144A8A] text-white font-semibold cursor-pointer"
                >
                  Đã hiểu
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
