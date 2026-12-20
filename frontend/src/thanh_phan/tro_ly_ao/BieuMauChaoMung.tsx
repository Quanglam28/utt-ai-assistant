import React, { useState } from 'react';
import { User, Phone, Users, Mail, Send, ChevronDown, Check, GraduationCap } from 'lucide-react';
import { BieuTuongCauUTT } from '../bieu_tuong/LogoUTT';

export interface ThongTinNguoiDung {
  ho_va_ten: string;
  so_dien_thoai: string;
  doi_tuong: string;
  email: string;
}

interface PropsBieuMauChaoMung {
  thong_tin_cu?: ThongTinNguoiDung;
  doi_tuong_cu?: string;
  onHoanThanh: (thong_tin: ThongTinNguoiDung) => void;
  onCheDoKhach: (doi_tuong?: string) => void;
}

/**
 * Biểu mẫu Chào mừng & Thu thập thông tin tư vấn tuyển sinh UTT
 * Thiết kế chuẩn 100% theo ảnh mẫu:
 * 1. Banner trên: Logo UTT, tiêu đề nghệ thuật "Tư vấn tuyển sinh" + "Đại học UTT", ảnh tòa nhà UTT bên phải
 * 2. Khung form trắng bo góc: Họ và tên*, Số điện thoại*, Bạn là?*, Email, Checkbox điều khoản, nút TRẢI NGHIỆM NGAY
 * 3. Họa tiết chân trang: Đường lượn sóng mềm mại kết hợp biểu tượng Tàu cao tốc & Cầu dây văng
 */
export const BieuMauChaoMung: React.FC<PropsBieuMauChaoMung> = ({
  thong_tin_cu,
  doi_tuong_cu,
  onHoanThanh,
  onCheDoKhach,
}) => {
  const [ho_va_ten, setHoVaTen] = useState(
    thong_tin_cu?.ho_va_ten && thong_tin_cu.ho_va_ten !== 'Bạn' ? thong_tin_cu.ho_va_ten : ''
  );
  const [so_dien_thoai, setSoDienThoai] = useState(thong_tin_cu?.so_dien_thoai || '');
  const [doi_tuong, setDoiTuong] = useState(thong_tin_cu?.doi_tuong || doi_tuong_cu || 'SINH_VIEN');
  const [email, setEmail] = useState(thong_tin_cu?.email || '');
  const [dong_y_dieu_khoan, setDongYDieuKhoan] = useState(Boolean(thong_tin_cu));
  const [thong_bao_loi, setThongBaoLoi] = useState<string | null>(null);

  // 7 Nhóm đối tượng chuẩn hóa phục vụ RAG cá nhân hóa
  const danh_sach_doi_tuong = [
    { ma: 'HOC_SINH_THPT', ten: 'Học sinh THPT' },
    { ma: 'THI_SINH', ten: 'Thí sinh' },
    { ma: 'SINH_VIEN', ten: 'Sinh viên UTT' },
    { ma: 'PHU_HUYNH', ten: 'Phụ huynh' },
    { ma: 'GIANG_VIEN', ten: 'Giảng viên' },
    { ma: 'CAN_BO', ten: 'Cán bộ nhà trường' },
    { ma: 'KHAC', ten: 'Khách / Đối tượng khác' },
  ];

  const xu_ly_gui = (e: React.FormEvent) => {
    e.preventDefault();

    const ten_sach = ho_va_ten.normalize('NFC').trim();
    if (ten_sach) {
      const so_chu_cai = (ten_sach.match(/\p{L}/gu) || []).length;
      if (so_chu_cai < 2) {
        setThongBaoLoi('Họ và tên cần có tối thiểu 2 ký tự chữ cái (hoặc bạn có thể để trống).');
        return;
      }
    }

    if (so_dien_thoai.trim()) {
      const sdt_chuan = so_dien_thoai.replace(/\s+/g, '');
      if (!/(84|0[3|5|7|8|9])+([0-9]{8})\b/.test(sdt_chuan) && sdt_chuan.length < 9) {
        setThongBaoLoi('Số điện thoại chưa đúng định dạng. Vui lòng kiểm tra lại.');
        return;
      }
    }

    if (!doi_tuong) {
      setThongBaoLoi('Vui lòng chọn đối tượng (Bạn là?).');
      return;
    }

    if (!dong_y_dieu_khoan) {
      setThongBaoLoi('Vui lòng tích chọn đồng ý điều khoản xử lý thông tin cá nhân.');
      return;
    }

    setThongBaoLoi(null);
    onHoanThanh({
      ho_va_ten: ten_sach,
      so_dien_thoai: so_dien_thoai.trim(),
      doi_tuong,
      email: email.trim(),
    });
  };

  return (
    <div className="relative w-full flex-1 flex flex-col justify-between overflow-y-auto bg-gradient-to-b from-[#FFFDF9] via-[#FFF8F0] to-[#FFF3E4] select-none text-xs">
      {/* ============================================================ */}
      {/* 1. KHỐI BANNER TRÊN (Tiêu đề + Tòa nhà UTT theo đúng ảnh mẫu) */}
      {/* ============================================================ */}
      <div className="relative w-full pt-3.5 pb-2 px-4 sm:px-5 shrink-0 overflow-hidden">
        {/* Ảnh tòa nhà UTT ở góc phải trên với đường cong mở dần */}
        <div className="absolute top-0 right-0 w-[58%] h-36 pointer-events-none select-none overflow-hidden">
          <img
            src="/hinh_anh/chatbox/toa_nha_utt_goc.jpg"
            alt="Đại học Công nghệ Giao thông vận tải"
            className="w-full h-full object-cover object-left opacity-90"
          />
          {/* Lớp phủ chuyển màu mượt mà sang nền sáng */}
          <div className="absolute inset-0 bg-gradient-to-r from-[#FFFDF9] via-[#FFFDF9]/60 to-transparent w-2/5" />
          <div className="absolute inset-0 bg-gradient-to-t from-[#FFF8F0] via-transparent to-transparent h-full" />
        </div>

        {/* Nội dung thương hiệu và Tiêu đề */}
        <div className="relative z-10 max-w-[70%] text-left">
          {/* Logo UTT + Tên trường chuẩn */}
          <div className="flex items-center gap-1.5 mb-2">
            <div className="w-5 h-5 shrink-0 flex items-center justify-center">
              <BieuTuongCauUTT className="w-4 h-4 text-[#F56600]" mau_sac="#F56600" />
            </div>
            <div className="flex flex-col">
              <span className="font-bold text-[8px] sm:text-[8.5px] uppercase tracking-tight text-[#102A50] leading-tight">
                TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GIAO THÔNG VẬN TẢI
              </span>
              <span className="text-[6px] sm:text-[6.5px] uppercase tracking-wider text-slate-500 font-medium leading-none">
                UNIVERSITY OF TRANSPORT TECHNOLOGY
              </span>
            </div>
          </div>

          {/* Dòng chữ nghệ thuật Tư vấn tuyển sinh */}
          <div className="flex items-center gap-1.5">
            <span
              className="text-base sm:text-lg font-bold italic text-[#C2410C]"
              style={{ fontFamily: "'Dancing Script', cursive, serif" }}
            >
              Tư vấn tuyển sinh
            </span>
            <div className="w-4 h-4 rounded-full bg-orange-100 flex items-center justify-center text-[#EA580C] shrink-0">
              <GraduationCap className="w-2.5 h-2.5 fill-[#EA580C]" />
            </div>
          </div>

          {/* Dòng chữ lớn Đại học UTT */}
          <h1 className="text-2xl sm:text-[26px] font-black text-[#C2410C] tracking-tight leading-tight mt-0.5">
            Đại học UTT
          </h1>
        </div>
      </div>

      {/* ============================================================ */}
      {/* 2. KHỐI BIỂU MẪU NHẬP LIỆU (Thẻ trắng bo góc nổi bật)           */}
      {/* ============================================================ */}
      <div className="relative z-10 px-3.5 sm:px-4 py-1 flex-1 flex flex-col justify-center">
        <form
          onSubmit={xu_ly_gui}
          className="w-full bg-white/95 backdrop-blur-xs rounded-2xl p-4 sm:p-4.5 shadow-sm border border-orange-100/80 space-y-2.5 text-left"
        >
          {/* Thông báo lỗi nếu có */}
          {thong_bao_loi && (
            <div className="p-2 rounded-lg bg-rose-50 border border-rose-200 text-rose-700 text-[11px] font-medium">
              ⚠️ {thong_bao_loi}
            </div>
          )}

          {/* 1. Họ và tên * */}
          <div className="space-y-1">
            <label className="flex items-center gap-1.5 text-xs font-bold text-[#102A50]">
              <div className="w-4 h-4 rounded-full bg-orange-50 flex items-center justify-center text-[#F56600]">
                <User className="w-3 h-3 text-[#F56600]" />
              </div>
              <span>Họ và tên</span>
              <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              value={ho_va_ten}
              onChange={(e) => {
                setHoVaTen(e.target.value);
                if (thong_bao_loi) setThongBaoLoi(null);
              }}
              placeholder="Nhập Họ và tên của bạn"
              className="w-full h-10 px-3.5 text-xs bg-white text-slate-800 border border-slate-200 rounded-xl focus:outline-none focus:border-[#F56600] focus:ring-1 focus:ring-[#F56600] transition-colors placeholder:text-slate-400"
            />
          </div>

          {/* 2. Số điện thoại * */}
          <div className="space-y-1">
            <label className="flex items-center gap-1.5 text-xs font-bold text-[#102A50]">
              <div className="w-4 h-4 rounded-full bg-orange-50 flex items-center justify-center text-[#F56600]">
                <Phone className="w-3 h-3 text-[#F56600]" />
              </div>
              <span>Số điện thoại</span>
              <span className="text-red-500">*</span>
            </label>
            <input
              type="tel"
              value={so_dien_thoai}
              onChange={(e) => {
                setSoDienThoai(e.target.value);
                if (thong_bao_loi) setThongBaoLoi(null);
              }}
              placeholder="Nhập số điện thoại của bạn"
              className="w-full h-10 px-3.5 text-xs bg-white text-slate-800 border border-slate-200 rounded-xl focus:outline-none focus:border-[#F56600] focus:ring-1 focus:ring-[#F56600] transition-colors placeholder:text-slate-400"
            />
          </div>

          {/* 3. Bạn là? * (7 Nhóm đối tượng cá nhân hóa) */}
          <div className="space-y-1">
            <label className="flex items-center gap-1.5 text-xs font-bold text-[#102A50]">
              <div className="w-4 h-4 rounded-full bg-orange-50 flex items-center justify-center text-[#F56600]">
                <Users className="w-3 h-3 text-[#F56600]" />
              </div>
              <span>Bạn là?</span>
              <span className="text-red-500">*</span>
            </label>
            <div className="relative">
              <select
                value={doi_tuong}
                onChange={(e) => {
                  setDoiTuong(e.target.value);
                  if (thong_bao_loi) setThongBaoLoi(null);
                }}
                className="w-full h-10 appearance-none px-3.5 pr-8 text-xs bg-white text-slate-800 font-medium border border-slate-200 rounded-xl focus:outline-none focus:border-[#F56600] focus:ring-1 focus:ring-[#F56600] transition-colors cursor-pointer"
              >
                {danh_sach_doi_tuong.map((dt) => (
                  <option key={dt.ma} value={dt.ma}>
                    {dt.ten}
                  </option>
                ))}
              </select>
              <ChevronDown className="w-4 h-4 text-slate-400 absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none" />
            </div>
          </div>

          {/* 4. Email (Không có dấu sao bắt buộc theo ảnh mẫu) */}
          <div className="space-y-1">
            <label className="flex items-center gap-1.5 text-xs font-bold text-[#102A50]">
              <div className="w-4 h-4 rounded-full bg-orange-50 flex items-center justify-center text-[#F56600]">
                <Mail className="w-3 h-3 text-[#F56600]" />
              </div>
              <span>Email</span>
            </label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Nhập Email của bạn"
              className="w-full h-10 px-3.5 text-xs bg-white text-slate-800 border border-slate-200 rounded-xl focus:outline-none focus:border-[#F56600] focus:ring-1 focus:ring-[#F56600] transition-colors placeholder:text-slate-400"
            />
          </div>

          {/* 5. Checkbox Điều khoản dữ liệu cá nhân */}
          <div className="flex items-start gap-2 pt-0.5">
            <button
              type="button"
              onClick={() => setDongYDieuKhoan(!dong_y_dieu_khoan)}
              className={`w-4 h-4 mt-0.5 rounded border flex items-center justify-center shrink-0 transition-colors cursor-pointer ${
                dong_y_dieu_khoan
                  ? 'bg-[#F56600] border-[#F56600] text-white'
                  : 'bg-white border-slate-300'
              }`}
              aria-label="Đồng ý quy định bảo vệ dữ liệu cá nhân"
            >
              {dong_y_dieu_khoan && <Check className="w-3 h-3 stroke-[3]" />}
            </button>
            <p className="text-[10px] sm:text-[10.5px] italic text-slate-500 leading-snug">
              *Đồng ý để dữ liệu cá nhân của Anh/Chị được thu thập trên trang này, được xử lý và lưu trữ bởi Trường Đại học Công nghệ Giao thông vận tải (UTT) cho mục đích tư vấn tuyển sinh và theo điều kiện đã được công bố tại Quy định bảo vệ dữ liệu cá nhân của UTT.
            </p>
          </div>

          {/* 6. Nút TRẢI NGHIỆM NGAY (Cam rực rỡ, icon máy bay giấy) */}
          <div className="pt-1.5 space-y-1.5">
            <button
              type="submit"
              className="w-full h-11 sm:h-12 rounded-xl bg-gradient-to-r from-[#F56600] to-[#E05C00] hover:from-[#E05C00] hover:to-[#CC5200] text-white font-bold text-xs sm:text-sm tracking-wider uppercase flex items-center justify-center gap-2 shadow-md shadow-orange-500/25 active:scale-[0.99] transition-all cursor-pointer"
            >
              <Send className="w-4 h-4 fill-white text-white stroke-[2.5] -rotate-45" />
              <span>TRẢI NGHIỆM NGAY</span>
            </button>

            {/* Chế độ Khách (tùy chọn linh hoạt) */}
            <div className="text-center">
              <button
                type="button"
                onClick={() => onCheDoKhach('KHAC')}
                className="text-[11px] text-slate-500 hover:text-[#F56600] font-medium underline underline-offset-2 transition-colors cursor-pointer"
              >
                Hoặc tiếp tục với tư cách Khách ➔
              </button>
            </div>
          </div>
        </form>
      </div>

      {/* ============================================================ */}
      {/* 3. KHỐI HỌA TIẾT CHÂN TRANG: TÀU CAO TỐC & CẦU DÂY VĂNG UTT    */}
      {/* ============================================================ */}
      <div className="relative w-full h-16 sm:h-20 shrink-0 pointer-events-none select-none overflow-hidden mt-1">
        <svg
          viewBox="0 0 420 80"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          className="w-full h-full object-cover"
          preserveAspectRatio="none"
        >
          <defs>
            {/* Gradient dải sóng nền màu cam hổ phách */}
            <linearGradient id="waveGrad1" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#FDBA74" stopOpacity="0.35" />
              <stop offset="100%" stopColor="#F56600" stopOpacity="0.15" />
            </linearGradient>
            <linearGradient id="waveGrad2" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#FB923C" stopOpacity="0.45" />
              <stop offset="100%" stopColor="#FED7AA" stopOpacity="0.2" />
            </linearGradient>
            <linearGradient id="trainGrad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#F56600" stopOpacity="0.6" />
              <stop offset="100%" stopColor="#FB923C" stopOpacity="0.4" />
            </linearGradient>
          </defs>

          {/* Dải sóng mềm uốn lượn dưới chân */}
          <path
            d="M0 55 C120 30, 260 75, 420 35 L420 80 L0 80 Z"
            fill="url(#waveGrad1)"
          />
          <path
            d="M0 65 C140 45, 290 80, 420 50 L420 80 L0 80 Z"
            fill="url(#waveGrad2)"
          />

          {/* Đường sắt trên cao / Viaduct */}
          <path
            d="M-20 62 C100 52, 220 58, 440 68"
            stroke="#F56600"
            strokeWidth="2"
            strokeOpacity="0.4"
          />
          <path
            d="M-20 66 C100 56, 220 62, 440 72"
            stroke="#F56600"
            strokeWidth="1.2"
            strokeOpacity="0.3"
          />

          {/* Tàu cao tốc / Metro (Bên trái) */}
          <g transform="translate(15, 30) scale(0.65)">
            {/* Thân tàu dạng khí động học */}
            <path
              d="M190 28 L50 28 C30 28, 12 36, 0 45 L35 48 C45 49, 175 49, 190 49 Z"
              fill="#FFFFFF"
              stroke="#F56600"
              strokeWidth="1.8"
            />
            {/* Dải sơn cam nhận diện UTT */}
            <path
              d="M190 38 L45 38 C32 38, 20 42, 10 46 L30 47 L190 47 Z"
              fill="#F56600"
              opacity="0.85"
            />
            {/* Cửa sổ khoang khách */}
            <rect x="65" y="31" width="16" height="5" rx="1.5" fill="#102A50" opacity="0.75" />
            <rect x="86" y="31" width="16" height="5" rx="1.5" fill="#102A50" opacity="0.75" />
            <rect x="107" y="31" width="16" height="5" rx="1.5" fill="#102A50" opacity="0.75" />
            <rect x="128" y="31" width="16" height="5" rx="1.5" fill="#102A50" opacity="0.75" />
            <rect x="149" y="31" width="16" height="5" rx="1.5" fill="#102A50" opacity="0.75" />
            <rect x="170" y="31" width="16" height="5" rx="1.5" fill="#102A50" opacity="0.75" />
            {/* Kính chắn gió buồng lái vát chéo */}
            <path
              d="M48 31 L32 31 C22 35, 15 40, 10 44 L40 44 C46 44, 48 35, 48 31 Z"
              fill="#102A50"
              opacity="0.85"
            />
            {/* Đèn pha phía trước */}
            <circle cx="8" cy="45" r="2" fill="#F56600" />
          </g>

          {/* Cầu dây văng hiện đại (Bên phải) */}
          <g transform="translate(280, 10) scale(0.65)">
            {/* Trụ tháp cầu chữ A / H */}
            <path
              d="M75 5 L68 85 M75 5 L82 85"
              stroke="#EA580C"
              strokeWidth="2.5"
              strokeOpacity="0.5"
            />
            {/* Các sợi dây văng tỏa về hai phía */}
            <line x1="75" y1="15" x2="10" y2="78" stroke="#F56600" strokeWidth="1" strokeOpacity="0.35" />
            <line x1="75" y1="25" x2="25" y2="78" stroke="#F56600" strokeWidth="1" strokeOpacity="0.35" />
            <line x1="75" y1="35" x2="40" y2="78" stroke="#F56600" strokeWidth="1" strokeOpacity="0.35" />
            <line x1="75" y1="45" x2="55" y2="78" stroke="#F56600" strokeWidth="1" strokeOpacity="0.35" />

            <line x1="75" y1="15" x2="140" y2="78" stroke="#F56600" strokeWidth="1" strokeOpacity="0.35" />
            <line x1="75" y1="25" x2="125" y2="78" stroke="#F56600" strokeWidth="1" strokeOpacity="0.35" />
            <line x1="75" y1="35" x2="110" y2="78" stroke="#F56600" strokeWidth="1" strokeOpacity="0.35" />
            <line x1="75" y1="45" x2="95" y2="78" stroke="#F56600" strokeWidth="1" strokeOpacity="0.35" />

            {/* Dầm mặt cầu */}
            <line x1="0" y1="78" x2="150" y2="78" stroke="#C2410C" strokeWidth="2.5" strokeOpacity="0.4" />
          </g>
        </svg>
      </div>
    </div>
  );
};
