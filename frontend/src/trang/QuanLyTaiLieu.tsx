import React, { useState, useEffect } from 'react';
import { apiD8, dich_vu_api, chuanHoaDuongDanNguonApi, docPhienCanBo } from '../dich_vu/dich_vu_api';
import {
  TaiLieuDto,
  PhanHoiXemTruocTaiLieuDto,
  DoiTuongDto,
  ChuDeDto,
  ThongKeDoiTuongDto
} from '../kieu_du_lieu/mo_hinh';
import { 
  FileText, 
  Upload, 
  CheckCircle, 
  AlertTriangle, 
  Clock, 
  ShieldCheck, 
  FileUp, 
  Layers, 
  RotateCcw,
  Eye,
  Edit,
  X,
  ExternalLink,
  Filter,
  Check,
  AlertCircle,
  Users,
  Tag,
  Lock,
  Globe
} from 'lucide-react';

const VongDoi = React.lazy(() => import('../thanh_phan/quan_tri/QuanLyVongDoiTaiLieuD8'));
export const QuanLyTaiLieu = ({rev=0, roles=[]}: {rev?:number; roles?:string[]}) => {
  const [mode,setMode] = useState<{d8?:boolean; dong_bang?:boolean}>();
  useEffect(() => {
    let active = true;
    apiD8.cauHinh().then(m => { if (active) setMode(m); }).catch(() => {
      if (active) setMode(prev => prev?.d8 ? {...prev,dong_bang:true} : {});
    });
    return () => {active=false;};
  },[rev]);
  const wait = <p className="p-6 text-sm">Đang mở kho tài liệu…</p>;
  if (!mode) return wait;
  if (!mode.d8) return <KhoD6 key={rev} />;
  return <React.Suspense fallback={wait}><VongDoi roles={roles} rev={rev} frozen={!!mode.dong_bang}/></React.Suspense>;
};

const KhoD6: React.FC = () => {
  const co_quyen_quan_tri = (() => {
    try {
      const parsed = docPhienCanBo() as (ReturnType<typeof docPhienCanBo> & { nguoi_dung?: { danh_sach_vai_tro?: string[] } }) | null;
      if (!parsed) return false;
      const roles: string[] = parsed?.danh_sach_vai_tro || parsed?.nguoi_dung?.danh_sach_vai_tro || [];
      return Boolean(
        parsed?.ma_truy_cap &&
          roles.some((r) => ['QUAN_TRI_VIEN', 'CAN_BO_DAO_TAO', 'KIEM_DUYET_TAI_LIEU'].includes(r))
      );
    } catch {
      return false;
    }
  })();

  const [danh_sach, setDanhSach] = useState<TaiLieuDto[]>([]);
  const [dang_tai, setDangTai] = useState<boolean>(false);
  const [thong_bao, setThongBao] = useState<{ loai: 'thanh_cong' | 'loi'; noi_dung: string } | null>(null);

  // Tab lọc kho dữ liệu
  const [tab_hien_tai, setTabHienTai] = useState<'chinh_thuc' | 'thu_nghiem' | 'tat_ca'>('chinh_thuc');

  // Danh mục đối tượng & chủ đề từ hệ thống (STEP 4.6)
  const [danh_sach_doi_tuong, setDanhSachDoiTuong] = useState<DoiTuongDto[]>([]);
  const [danh_sach_chu_de, setDanhSachChuDe] = useState<ChuDeDto[]>([]);
  const [thong_ke_doi_tuong, setThongKeDoiTuong] = useState<ThongKeDoiTuongDto[]>([]);

  // Bộ lọc theo đối tượng & chủ đề
  const [loc_doi_tuong, setLocDoiTuong] = useState<string>('');
  const [loc_chu_de, setLocChuDe] = useState<string>('');

  // Form nạp tài liệu
  const [tep_chon, setTepChon] = useState<File | null>(null);
  const [tieu_de, setTieuDe] = useState<string>('');
  const [so_hieu, setSoHieu] = useState<string>('');
  const [don_vi_ban_hanh, setDonViBanHanh] = useState<string>('Hiệu trưởng Trường ĐH Công nghệ GTVT');
  const [pham_vi_ap_dung, setPhamViApDung] = useState<string>('Toàn trường');
  const [url_nguon, setUrlNguon] = useState<string>('');
  const [ngay_thu_thap, setNgayThuThap] = useState<string>(new Date().toISOString().split('T')[0]);
  const [la_thu_nghiem, setLaThuNghiem] = useState<boolean>(false);
  const [pham_vi_truy_cap, setPhamViTruyCap] = useState<string>('CONG_KHAI');
  const [cac_doi_tuong_chon, setCacDoiTuongChon] = useState<string[]>(['SINH_VIEN']);
  const [cac_chu_de_chon, setCacChuDeChon] = useState<string[]>(['QUY_CHE']);
  const [nhan_phien_ban, setNhanPhienBan] = useState<string>('1.0');
  const [ngay_ban_hanh, setNgayBanHanh] = useState<string>(new Date().toISOString().split('T')[0]);
  const [ngay_hieu_luc, setNgayHieuLuc] = useState<string>(new Date().toISOString().split('T')[0]);
  const [chien_luoc_chunking, setChienLuocChunking] = useState<string>('THEO_DIEU_KHOAN');
  const [dang_gui_tep, setDangGuiTep] = useState<boolean>(false);

  // Modal Xem trước trích xuất
  const [xem_truoc, setXemTruoc] = useState<PhanHoiXemTruocTaiLieuDto | null>(null);
  const [dang_tai_xem_truoc, setDangTaiXemTruoc] = useState<boolean>(false);
  const [tab_xem_truoc, setTabXemTruoc] = useState<'trang' | 'doan'>('trang');

  // Modal Sửa metadata
  const [sua_tai_lieu, setSuaTaiLieu] = useState<TaiLieuDto | null>(null);
  const [sua_tieu_de, setSuaTieuDe] = useState<string>('');
  const [sua_so_hieu, setSuaSoHieu] = useState<string>('');
  const [sua_don_vi, setSuaDonVi] = useState<string>('');
  const [sua_pham_vi, setSuaPhamVi] = useState<string>('');
  const [sua_url_nguon, setSuaUrlNguon] = useState<string>('');
  const [sua_pham_vi_truy_cap, setSuaPhamViTruyCap] = useState<string>('CONG_KHAI');
  const [sua_doi_tuong_chon, setSuaDoiTuongChon] = useState<string[]>([]);
  const [sua_chu_de_chon, setSuaChuDeChon] = useState<string[]>([]);
  const [dang_luu_sua, setDangLuuSua] = useState<boolean>(false);

  // Modal Xác minh hiệu lực dành cho Quản trị viên
  const [xac_minh_tai_lieu, setXacMinhTaiLieu] = useState<{ ma_phien_ban: string; so_hieu: string; tieu_de: string; trang_thai_hien_tai?: string } | null>(null);
  const [trang_thai_chon, setTrangThaiChon] = useState<string>('DA_XAC_MINH_HIEU_LUC');
  const [ten_nguoi_xac_minh, setTenNguoiXacMinh] = useState<string>('Ban Pháp chế & Thanh tra UTT');
  const [dang_cap_nhat_hl, setDangCapNhatHl] = useState<boolean>(false);

  const tai_thong_ke_va_danh_muc = async () => {
    try {
      const [dtRes, cdRes, tkRes] = await Promise.all([
        dich_vu_api.layDanhSachDoiTuong(),
        dich_vu_api.layDanhSachChuDe(),
        dich_vu_api.layThongKeDoiTuong(),
      ]);
      setDanhSachDoiTuong(dtRes || []);
      setDanhSachChuDe(cdRes || []);
      setThongKeDoiTuong(tkRes || []);
    } catch (err) {
      console.error('Lỗi tải danh mục và thống kê:', err);
    }
  };

  const tai_danh_sach = async () => {
    setDangTai(true);
    try {
      let filter_thu_nghiem: boolean | undefined = undefined;
      if (tab_hien_tai === 'chinh_thuc') filter_thu_nghiem = false;
      else if (tab_hien_tai === 'thu_nghiem') filter_thu_nghiem = true;

      const data = await dich_vu_api.layDanhSachTaiLieu(
        1,
        100,
        filter_thu_nghiem,
        loc_doi_tuong || undefined,
        loc_chu_de || undefined
      );
      setDanhSach(data.danh_sach || []);
    } catch (err: any) {
      console.error(err);
    } finally {
      setDangTai(false);
    }
  };

  useEffect(() => {
    tai_thong_ke_va_danh_muc();
  }, []);

  useEffect(() => {
    tai_danh_sach();
  }, [tab_hien_tai, loc_doi_tuong, loc_chu_de]);

  const toggle_doi_tuong = (ma: string) => {
    setCacDoiTuongChon((truoc) =>
      truoc.includes(ma) ? truoc.filter((x) => x !== ma) : [...truoc, ma]
    );
  };

  const toggle_chu_de = (ma: string) => {
    setCacChuDeChon((truoc) =>
      truoc.includes(ma) ? truoc.filter((x) => x !== ma) : [...truoc, ma]
    );
  };

  const xu_ly_tai_len = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!tep_chon || !tieu_de.trim() || !so_hieu.trim()) {
      setThongBao({ loai: 'loi', noi_dung: 'Vui lòng chọn tệp và điền đầy đủ tiêu đề, số hiệu.' });
      return;
    }

    setDangGuiTep(true);
    setThongBao(null);

    const formData = new FormData();
    formData.append('tep', tep_chon);
    formData.append('tieu_de', tieu_de);
    formData.append('so_hieu', so_hieu);
    formData.append('don_vi_ban_hanh', don_vi_ban_hanh);
    formData.append('pham_vi_ap_dung', pham_vi_ap_dung);
    if (url_nguon.trim()) formData.append('url_nguon', url_nguon.trim());
    if (ngay_thu_thap) formData.append('ngay_thu_thap', ngay_thu_thap);
    formData.append('la_thu_nghiem', String(la_thu_nghiem));
    formData.append('pham_vi_truy_cap', pham_vi_truy_cap);
    formData.append('danh_sach_doi_tuong', JSON.stringify(cac_doi_tuong_chon));
    formData.append('danh_sach_chu_de', JSON.stringify(cac_chu_de_chon));
    formData.append('nhan_phien_ban', nhan_phien_ban);
    formData.append('ngay_ban_hanh', ngay_ban_hanh);
    formData.append('ngay_hieu_luc', ngay_hieu_luc);
    formData.append('chien_luoc_chunking', chien_luoc_chunking);

    try {
      const kq = await dich_vu_api.taiLenTaiLieu(formData);
      setThongBao({ loai: 'thanh_cong', noi_dung: kq.thong_bao });
      // Reset form
      setTepChon(null);
      setTieuDe('');
      setSoHieu('');
      setUrlNguon('');
      tai_danh_sach();
      tai_thong_ke_va_danh_muc();
    } catch (err: any) {
      const chi_tiet = err.response?.data?.detail || 'Lỗi không xác định khi tải lên tệp.';
      setThongBao({ loai: 'loi', noi_dung: chi_tiet });
    } finally {
      setDangGuiTep(false);
    }
  };

  // Xử lý xem trước nội dung trích xuất
  const mo_xem_truoc = async (tl: TaiLieuDto) => {
    setDangTaiXemTruoc(true);
    try {
      const res = await dich_vu_api.xemTruocTaiLieu(tl.ma_tai_lieu);
      setXemTruoc(res);
      setTabXemTruoc('trang');
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      const st = err?.response?.status;
      setThongBao({
        loai: 'loi',
        noi_dung:
          st === 403 || st === 401
            ? typeof detail === 'string'
              ? detail
              : 'Bạn không có quyền truy cập nội dung tài liệu này.'
            : 'Không thể tải nội dung xem trước của tài liệu này.',
      });
    } finally {
      setDangTaiXemTruoc(false);
    }
  };

  // Xử lý mở modal sửa metadata
  const mo_sua_metadata = (tl: TaiLieuDto) => {
    setSuaTaiLieu(tl);
    setSuaTieuDe(tl.tieu_de);
    setSuaSoHieu(tl.so_hieu);
    setSuaDonVi(tl.don_vi_ban_hanh);
    setSuaPhamVi(tl.pham_vi_ap_dung || '');
    setSuaUrlNguon(tl.url_nguon || '');
    setSuaPhamViTruyCap(tl.pham_vi_truy_cap || 'CONG_KHAI');
    setSuaDoiTuongChon(tl.danh_sach_doi_tuong || []);
    setSuaChuDeChon(tl.danh_sach_chu_de || []);
  };

  // Lưu sửa metadata
  const xu_ly_luu_metadata = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!sua_tai_lieu) return;
    setDangLuuSua(true);
    try {
      await dich_vu_api.suaMetadataTaiLieu(sua_tai_lieu.ma_tai_lieu, {
        tieu_de: sua_tieu_de,
        so_hieu: sua_so_hieu,
        don_vi_ban_hanh: sua_don_vi,
        pham_vi_ap_dung: sua_pham_vi,
        url_nguon: sua_url_nguon,
        pham_vi_truy_cap: sua_pham_vi_truy_cap,
        danh_sach_doi_tuong: sua_doi_tuong_chon,
        danh_sach_chu_de: sua_chu_de_chon,
      });
      setThongBao({ loai: 'thanh_cong', noi_dung: `Đã cập nhật siêu dữ liệu và phân loại cho số hiệu ${sua_so_hieu}!` });
      setSuaTaiLieu(null);
      tai_danh_sach();
      tai_thong_ke_va_danh_muc();
    } catch (err: any) {
      setThongBao({ loai: 'loi', noi_dung: err.response?.data?.detail || 'Lỗi khi cập nhật siêu dữ liệu.' });
    } finally {
      setDangLuuSua(false);
    }
  };

  // Xử lý xác minh hiệu lực nhanh
  const xu_ly_xac_minh_hieu_luc = async () => {
    if (!xac_minh_tai_lieu) return;
    setDangCapNhatHl(true);
    try {
      await dich_vu_api.capNhatHieuLuc(
        xac_minh_tai_lieu.ma_phien_ban,
        trang_thai_chon,
        ten_nguoi_xac_minh
      );
      setThongBao({ 
        loai: 'thanh_cong', 
        noi_dung: `Đã cập nhật trạng thái văn bản [${xac_minh_tai_lieu.so_hieu}] sang "${trang_thai_chon}" và đồng bộ lại chỉ mục!` 
      });
      setXacMinhTaiLieu(null);
      tai_danh_sach();
      tai_thong_ke_va_danh_muc();
    } catch (err: any) {
      setThongBao({ loai: 'loi', noi_dung: err.response?.data?.detail || 'Lỗi khi cập nhật hiệu lực.' });
    } finally {
      setDangCapNhatHl(false);
    }
  };

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 space-y-6 text-left">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-100 pb-4">
        <div>
          <h3 className="text-xl font-bold text-utt-xanh_dam flex items-center gap-2">
            <FileText className="w-5 h-5 text-utt-cam" />
            Quản Lý & Phân Loại Tài Liệu RAG Theo Đối Tượng (STEP 4.6)
          </h3>
          <p className="text-xs text-slate-500 mt-1">
            Quy trình nạp PDF/DOCX, phân loại 7 nhóm đối tượng & 8 nhóm chủ đề, bảo toàn số trang, thẩm định hiệu lực
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => {
              tai_danh_sach();
              tai_thong_ke_va_danh_muc();
            }}
            disabled={dang_tai}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200 rounded-lg transition-colors cursor-pointer"
          >
            <RotateCcw className={`w-3.5 h-3.5 ${dang_tai ? 'animate-spin' : ''}`} />
            Làm mới
          </button>
        </div>
      </div>

      {/* BANNER THỐNG KÊ TÀI LIỆU ĐÃ XÁC MINH THEO TỪNG NHÓM ĐỐI TƯỢNG (Mục VIII) */}
      <div className="space-y-2">
        <div className="flex items-center justify-between text-xs font-bold text-slate-700">
          <span className="flex items-center gap-1.5">
            <Users className="w-4 h-4 text-utt-cam" />
            Thống kê tài liệu đã thẩm định theo 7 nhóm đối tượng:
          </span>
          <span className="text-[11px] text-slate-400 font-normal">Cập nhật thời gian thực</span>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2.5">
          {thong_ke_doi_tuong.map((tk) => {
            const co_canh_bao = tk.canh_bao_thieu_du_lieu;
            return (
              <div
                key={tk.ma_doi_tuong}
                onClick={() => setLocDoiTuong(loc_doi_tuong === tk.ma_doi_tuong ? '' : tk.ma_doi_tuong)}
                className={`p-2.5 rounded-xl border transition-all cursor-pointer ${
                  loc_doi_tuong === tk.ma_doi_tuong
                    ? 'border-[#F56600] bg-orange-50 shadow-sm'
                    : co_canh_bao
                    ? 'border-amber-200 bg-amber-50/50 hover:bg-amber-50'
                    : 'border-slate-200 bg-slate-50 hover:bg-slate-100/70'
                }`}
                title="Nhấn để lọc theo nhóm đối tượng này"
              >
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-bold text-[#102A50] line-clamp-1">{tk.ten_doi_tuong}</span>
                  {co_canh_bao && <AlertTriangle className="w-3.5 h-3.5 text-amber-500 shrink-0" />}
                </div>
                <div className="mt-1 flex items-baseline gap-1">
                  <span className="text-base font-black text-[#F56600]">{tk.so_luong_da_xac_minh}</span>
                  <span className="text-[10px] text-slate-400 font-medium">/ {tk.so_luong_tai_lieu} tài liệu</span>
                </div>
                {co_canh_bao ? (
                  <div className="text-[9.5px] font-semibold text-amber-700 mt-1 flex items-center gap-0.5">
                    <span>⚠️ Chưa có TL xác minh</span>
                  </div>
                ) : (
                  <div className="text-[9.5px] text-emerald-700 font-medium mt-1 flex items-center gap-0.5">
                    <Check className="w-2.5 h-2.5" />
                    <span>Đủ điều kiện phục vụ</span>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Thông báo kết quả */}
      {thong_bao && (
        <div
          className={`p-4 rounded-xl text-xs flex items-center justify-between gap-2 border ${
            thong_bao.loai === 'thanh_cong'
              ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
              : 'bg-rose-50 text-rose-800 border-rose-200'
          }`}
        >
          <div className="flex items-center gap-2">
            {thong_bao.loai === 'thanh_cong' ? (
              <CheckCircle className="w-4 h-4 shrink-0 text-emerald-600" />
            ) : (
              <AlertTriangle className="w-4 h-4 shrink-0 text-rose-600" />
            )}
            <span>{thong_bao.noi_dung}</span>
          </div>
          <button onClick={() => setThongBao(null)} className="text-slate-400 hover:text-slate-600 cursor-pointer">
            <X className="w-3.5 h-3.5" />
          </button>
        </div>
      )}

      {/* Biểu mẫu Tải lên & Nạp Văn bản UTT Mới (chỉ hiển thị cho Cán bộ/Quản trị viên đã xác thực) */}
      {co_quyen_quan_tri && (
      <form onSubmit={xu_ly_tai_len} className="p-5 rounded-xl bg-slate-50 border border-slate-200/80 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-200/60 pb-2">
          <div className="flex items-center gap-2 font-bold text-sm text-slate-800">
            <FileUp className="w-4 h-4 text-utt-cam" />
            <span>Biểu Mẫu Nạp Tài Liệu & Gán Phân Loại Đối Tượng</span>
          </div>
          <div className="flex items-center gap-4">
            <label className="flex items-center gap-1.5 text-xs font-semibold cursor-pointer select-none">
              <input
                type="checkbox"
                checked={la_thu_nghiem}
                onChange={(e) => setLaThuNghiem(e.target.checked)}
                className="rounded border-slate-300 text-amber-600 focus:ring-amber-500 w-3.5 h-3.5"
              />
              <span className={la_thu_nghiem ? 'text-amber-700 font-bold' : 'text-slate-600'}>
                Đánh dấu là Dữ liệu thử nghiệm (Giả lập)
              </span>
            </label>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
          <div>
            <label className="block font-semibold text-slate-700 mb-1">Tệp văn bản (.pdf hoặc .docx) *</label>
            <input
              type="file"
              accept=".pdf,.docx"
              onChange={(e) => setTepChon(e.target.files ? e.target.files[0] : null)}
              className="w-full text-xs text-slate-500 file:mr-2 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-utt-xanh_dam file:text-white hover:file:bg-utt-xanh_nhat cursor-pointer"
            />
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Số hiệu văn bản *</label>
            <input
              type="text"
              value={so_hieu}
              onChange={(e) => setSoHieu(e.target.value)}
              placeholder="Ví dụ: 202/QĐ-ĐHCNGTVT-2024"
              className="w-full p-2 bg-white rounded-lg border border-slate-300 focus:ring-2 focus:ring-utt-xanh_nhat outline-none"
            />
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Tiêu đề văn bản quy chế *</label>
            <input
              type="text"
              value={tieu_de}
              onChange={(e) => setTieuDe(e.target.value)}
              placeholder="Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ..."
              className="w-full p-2 bg-white rounded-lg border border-slate-300 focus:ring-2 focus:ring-utt-xanh_nhat outline-none"
            />
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Đơn vị ban hành</label>
            <input
              type="text"
              value={don_vi_ban_hanh}
              onChange={(e) => setDonViBanHanh(e.target.value)}
              className="w-full p-2 bg-white rounded-lg border border-slate-300 focus:ring-2 focus:ring-utt-xanh_nhat outline-none"
            />
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Phạm vi truy cập (Bảo mật - Mục IX)</label>
            <select
              value={pham_vi_truy_cap}
              onChange={(e) => setPhamViTruyCap(e.target.value)}
              className="w-full p-2 bg-white rounded-lg border border-slate-300 focus:ring-2 focus:ring-utt-xanh_nhat outline-none"
            >
              <option value="CONG_KHAI">🌐 Công khai (Mọi người dùng/Khách)</option>
              <option value="NOI_BO_CAN_BO">🔒 Nội bộ cán bộ nhà trường</option>
              <option value="NOI_BO_GIANG_VIEN">🔒 Nội bộ giảng viên</option>
            </select>
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">URL nguồn chính thức UTT</label>
            <input
              type="url"
              value={url_nguon}
              onChange={(e) => setUrlNguon(e.target.value)}
              placeholder="https://utt.edu.vn/vn/..."
              className="w-full p-2 bg-white rounded-lg border border-slate-300 focus:ring-2 focus:ring-utt-xanh_nhat outline-none"
            />
          </div>
        </div>

        {/* Khối chọn một hoặc nhiều Đối tượng người dùng & Chủ đề (Mục VIII) */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs pt-1 border-t border-slate-200/60">
          {/* Đối tượng */}
          <div>
            <label className="block font-bold text-slate-700 mb-1.5 flex items-center gap-1.5">
              <Users className="w-3.5 h-3.5 text-[#F56600]" />
              <span>Đối tượng áp dụng (chọn một hoặc nhiều nhóm):</span>
            </label>
            <div className="flex flex-wrap gap-1.5">
              {danh_sach_doi_tuong.map((dt) => {
                const da_chon = cac_doi_tuong_chon.includes(dt.ma_doi_tuong);
                return (
                  <button
                    type="button"
                    key={dt.ma_doi_tuong}
                    onClick={() => toggle_doi_tuong(dt.ma_doi_tuong)}
                    className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold border transition-all cursor-pointer ${
                      da_chon
                        ? 'bg-[#F56600] text-white border-[#F56600]'
                        : 'bg-white text-slate-600 border-slate-300 hover:border-[#F56600]'
                    }`}
                  >
                    {dt.ten_doi_tuong}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Chủ đề */}
          <div>
            <label className="block font-bold text-slate-700 mb-1.5 flex items-center gap-1.5">
              <Tag className="w-3.5 h-3.5 text-utt-xanh_dam" />
              <span>Chủ đề tài liệu (chọn một hoặc nhiều nhóm):</span>
            </label>
            <div className="flex flex-wrap gap-1.5">
              {danh_sach_chu_de.map((cd) => {
                const da_chon = cac_chu_de_chon.includes(cd.ma_chu_de);
                return (
                  <button
                    type="button"
                    key={cd.ma_chu_de}
                    onClick={() => toggle_chu_de(cd.ma_chu_de)}
                    className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold border transition-all cursor-pointer ${
                      da_chon
                        ? 'bg-utt-xanh_dam text-white border-utt-xanh_dam'
                        : 'bg-white text-slate-600 border-slate-300 hover:border-utt-xanh_dam'
                    }`}
                  >
                    {cd.ten_chu_de}
                  </button>
                );
              })}
            </div>
          </div>
        </div>

        <div className="flex items-center justify-between pt-2">
          <p className="text-[11px] text-slate-500 italic">
            * Mọi tệp nạp vào hệ thống đều có trạng thái ban đầu là "CHƯA XÁC MINH" để chờ thẩm định theo quy chuẩn UTT.
          </p>
          <button
            type="submit"
            disabled={dang_gui_tep}
            className="inline-flex items-center gap-2 px-5 py-2.5 bg-utt-xanh_dam hover:bg-utt-xanh_nhat disabled:bg-slate-300 text-white rounded-xl text-xs font-bold transition-all shadow cursor-pointer"
          >
            <Upload className={`w-4 h-4 ${dang_gui_tep ? 'animate-bounce' : ''}`} />
            {dang_gui_tep ? 'Đang trích xuất & nạp CSDL...' : 'Bắt đầu Nạp Văn Bản vào Hệ Thống'}
          </button>
        </div>
      </form>
      )}

      {/* BỘ LỌC TAB, ĐỐI TƯỢNG, CHỦ ĐỀ & BẢNG TÀI LIỆU (Mục VIII) */}
      <div className="space-y-4">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
          {/* Tabs phân vùng */}
          <div className="flex items-center gap-1.5 p-1 bg-slate-100 rounded-xl">
            <button
              onClick={() => setTabHienTai('chinh_thuc')}
              className={`px-3 py-1.5 text-xs font-bold rounded-lg transition-all cursor-pointer ${
                tab_hien_tai === 'chinh_thuc'
                  ? 'bg-white text-utt-xanh_dam shadow-sm'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Kho UTT Chính Thức
            </button>
            <button
              onClick={() => setTabHienTai('thu_nghiem')}
              className={`px-3 py-1.5 text-xs font-bold rounded-lg transition-all cursor-pointer ${
                tab_hien_tai === 'thu_nghiem'
                  ? 'bg-amber-100 text-amber-900 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Dữ Liệu Thử Nghiệm Giả Lập
            </button>
            <button
              onClick={() => setTabHienTai('tat_ca')}
              className={`px-3 py-1.5 text-xs font-bold rounded-lg transition-all cursor-pointer ${
                tab_hien_tai === 'tat_ca'
                  ? 'bg-white text-slate-800 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Tất Cả
            </button>
          </div>

          {/* Lọc theo Đối tượng và Chủ đề */}
          <div className="flex items-center gap-2 text-xs">
            <div className="flex items-center gap-1 bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1">
              <Filter className="w-3.5 h-3.5 text-slate-400" />
              <select
                value={loc_doi_tuong}
                onChange={(e) => setLocDoiTuong(e.target.value)}
                className="bg-transparent font-medium text-slate-700 outline-none cursor-pointer"
              >
                <option value="">Lọc theo đối tượng (Tất cả)</option>
                {danh_sach_doi_tuong.map((dt) => (
                  <option key={dt.ma_doi_tuong} value={dt.ma_doi_tuong}>
                    {dt.ten_doi_tuong}
                  </option>
                ))}
              </select>
            </div>

            <div className="flex items-center gap-1 bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1">
              <Tag className="w-3.5 h-3.5 text-slate-400" />
              <select
                value={loc_chu_de}
                onChange={(e) => setLocChuDe(e.target.value)}
                className="bg-transparent font-medium text-slate-700 outline-none cursor-pointer"
              >
                <option value="">Lọc theo chủ đề (Tất cả)</option>
                {danh_sach_chu_de.map((cd) => (
                  <option key={cd.ma_chu_de} value={cd.ma_chu_de}>
                    {cd.ten_chu_de}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {/* Bảng danh sách tài liệu */}
        {dang_tai ? (
          <div className="text-center py-10 text-slate-400 text-xs">Đang tải danh sách tài liệu quy chế...</div>
        ) : danh_sach.length === 0 ? (
          <div className="text-center py-12 border-2 border-dashed border-slate-200 rounded-2xl text-slate-500 text-xs">
            Chưa có tài liệu nào phù hợp với bộ lọc hiện tại.
          </div>
        ) : (
          <div className="overflow-x-auto border border-slate-200 rounded-xl">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 text-slate-600 font-bold border-b border-slate-200">
                <tr>
                  <th className="p-3">Số hiệu</th>
                  <th className="p-3">Tiêu đề văn bản & Nguồn</th>
                  <th className="p-3">Đối tượng & Chủ đề</th>
                  <th className="p-3">Quyền truy cập</th>
                  <th className="p-3 text-center">Trang / Đoạn</th>
                  <th className="p-3">Trạng thái hiệu lực</th>
                  <th className="p-3">Người xác minh</th>
                  <th className="p-3 text-center">Thao tác</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {danh_sach.map((tl) => (
                  <tr key={tl.ma_tai_lieu} className="hover:bg-slate-50/70 transition-colors">
                    <td className="p-3 font-bold text-utt-xanh_dam whitespace-nowrap">
                      {tl.so_hieu}
                      {tl.la_thu_nghiem && (
                        <span className="block text-[9.5px] font-semibold text-amber-700 bg-amber-50 px-1 rounded w-max mt-0.5">
                          Giả lập
                        </span>
                      )}
                    </td>
                    <td className="p-3 font-medium text-slate-800 max-w-xs">
                      <div>{tl.tieu_de}</div>
                      {tl.url_nguon && chuanHoaDuongDanNguonApi(tl.url_nguon) && (
                        <a
                          href={chuanHoaDuongDanNguonApi(tl.url_nguon)}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 text-[10px] text-sky-600 hover:underline mt-0.5"
                        >
                          <ExternalLink className="w-2.5 h-2.5" />
                          Nguồn văn bản
                        </a>
                      )}
                    </td>
                    {/* Cột Đối tượng & Chủ đề (Mục VIII) */}
                    <td className="p-3 max-w-[180px]">
                      <div className="flex flex-wrap gap-1">
                        {tl.danh_sach_doi_tuong && tl.danh_sach_doi_tuong.length > 0 ? (
                          tl.danh_sach_doi_tuong.slice(0, 2).map((dt) => (
                            <span key={dt} className="px-1.5 py-0.5 rounded text-[9.5px] bg-orange-50 text-[#F56600] font-semibold border border-orange-100">
                              {dt}
                            </span>
                          ))
                        ) : (
                          <span className="text-[10px] text-slate-400 italic">Chưa gán</span>
                        )}
                        {tl.danh_sach_doi_tuong && tl.danh_sach_doi_tuong.length > 2 && (
                          <span className="text-[9.5px] text-slate-500 font-semibold">+{tl.danh_sach_doi_tuong.length - 2}</span>
                        )}
                      </div>
                    </td>
                    {/* Cột Quyền truy cập (Mục IX) */}
                    <td className="p-3 whitespace-nowrap">
                      {tl.pham_vi_truy_cap === 'CONG_KHAI' ? (
                        <span className="inline-flex items-center gap-1 text-[10.5px] text-emerald-700 font-medium">
                          <Globe className="w-3 h-3 text-emerald-600" />
                          Công khai
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-[10.5px] text-rose-700 font-semibold bg-rose-50 px-1.5 py-0.5 rounded">
                          <Lock className="w-3 h-3 text-rose-600" />
                          {tl.pham_vi_truy_cap === 'NOI_BO_CAN_BO' ? 'Nội bộ cán bộ' : 'Nội bộ GV'}
                        </span>
                      )}
                    </td>
                    <td className="p-3 text-center font-bold text-slate-700 whitespace-nowrap">
                      {tl.tong_so_trang ?? '-'}/{tl.tong_so_doan ?? '-'}
                    </td>
                    <td className="p-3 whitespace-nowrap">
                      <span
                        className={`inline-flex items-center px-2 py-0.5 rounded text-[10px] font-semibold ${
                          tl.trang_thai_hieu_luc === 'DA_XAC_MINH_HIEU_LUC'
                            ? 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                            : tl.trang_thai_hieu_luc === 'HET_HIEU_LUC'
                            ? 'bg-rose-100 text-rose-800 border border-rose-200'
                            : tl.trang_thai_hieu_luc === 'CO_MAU_THUAN'
                            ? 'bg-amber-100 text-amber-800 border border-amber-200'
                            : 'bg-slate-100 text-slate-700 border border-slate-200'
                        }`}
                      >
                        {tl.trang_thai_hieu_luc === 'DA_XAC_MINH_HIEU_LUC'
                          ? 'Đã xác minh'
                          : tl.trang_thai_hieu_luc === 'HET_HIEU_LUC'
                          ? 'Hết hiệu lực'
                          : tl.trang_thai_hieu_luc === 'CO_MAU_THUAN'
                          ? 'Có mâu thuẫn'
                          : 'Chưa xác minh'}
                      </span>
                    </td>
                    <td className="p-3 text-slate-600 text-[11px] whitespace-nowrap">
                      {tl.nguoi_xac_minh || <span className="text-slate-400 italic">Chưa thẩm định</span>}
                    </td>
                    <td className="p-3 text-center whitespace-nowrap">
                      <div className="inline-flex items-center gap-1">
                        <button
                          onClick={() => mo_xem_truoc(tl)}
                          title="Xem trước văn bản đã bóc tách & đoạn băm"
                          className="p-1.5 text-slate-600 hover:text-utt-xanh_dam hover:bg-slate-100 rounded-lg transition-colors cursor-pointer"
                        >
                          <Eye className="w-3.5 h-3.5" />
                        </button>
                        {co_quyen_quan_tri && (
                          <button
                            onClick={() => mo_sua_metadata(tl)}
                            title="Sửa siêu dữ liệu và phân loại"
                            className="p-1.5 text-slate-600 hover:text-amber-600 hover:bg-amber-50 rounded-lg transition-colors cursor-pointer"
                          >
                            <Edit className="w-3.5 h-3.5" />
                          </button>
                        )}
                        {co_quyen_quan_tri && tl.ma_phien_ban_moi_nhat && (
                          <button
                            onClick={() => {
                              setXacMinhTaiLieu({
                                ma_phien_ban: tl.ma_phien_ban_moi_nhat!,
                                so_hieu: tl.so_hieu,
                                tieu_de: tl.tieu_de,
                                trang_thai_hien_tai: tl.trang_thai_hieu_luc
                              });
                              setTrangThaiChon(tl.trang_thai_hieu_luc === 'DA_XAC_MINH_HIEU_LUC' ? 'HET_HIEU_LUC' : 'DA_XAC_MINH_HIEU_LUC');
                            }}
                            title="Thẩm định & xác minh hiệu lực"
                            className="p-1.5 text-slate-600 hover:text-emerald-700 hover:bg-emerald-50 rounded-lg transition-colors cursor-pointer"
                          >
                            <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* MODAL 1: XEM TRƯỚC VĂN BẢN TRÍCH XUẤT */}
      {xem_truoc && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-xl border border-slate-200 w-full max-w-4xl max-h-[85vh] flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-150">
            <div className="p-4 border-b border-slate-100 flex items-center justify-between bg-slate-50">
              <div className="space-y-0.5">
                <div className="flex items-center gap-2">
                  <span className="font-bold text-sm text-utt-xanh_dam">[{xem_truoc.so_hieu}]</span>
                  <span className="text-xs text-slate-700 font-semibold">{xem_truoc.tieu_de}</span>
                </div>
                <div className="text-[11px] text-slate-500">
                  Phiên bản {xem_truoc.nhan_phien_ban} • Tổng số: {xem_truoc.tong_so_trang} trang ({xem_truoc.tong_so_doan} đoạn băm)
                </div>
              </div>
              <button
                onClick={() => setXemTruoc(null)}
                className="p-1.5 text-slate-400 hover:text-slate-600 rounded-lg cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="px-4 border-b border-slate-100 flex items-center gap-4 bg-white text-xs">
              <button
                onClick={() => setTabXemTruoc('trang')}
                className={`py-2.5 font-bold border-b-2 transition-all cursor-pointer ${
                  tab_xem_truoc === 'trang'
                    ? 'border-utt-xanh_dam text-utt-xanh_dam'
                    : 'border-transparent text-slate-500 hover:text-slate-800'
                }`}
              >
                Văn bản gốc theo trang ({xem_truoc.danh_sach_trang.length})
              </button>
              <button
                onClick={() => setTabXemTruoc('doan')}
                className={`py-2.5 font-bold border-b-2 transition-all cursor-pointer ${
                  tab_xem_truoc === 'doan'
                    ? 'border-utt-xanh_dam text-utt-xanh_dam'
                    : 'border-transparent text-slate-500 hover:text-slate-800'
                }`}
              >
                Các đoạn RAG đã băm ({xem_truoc.danh_sach_doan.length})
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-3 text-xs bg-slate-50/50">
              {tab_xem_truoc === 'trang' ? (
                xem_truoc.danh_sach_trang.map((trg) => (
                  <div key={trg.ma_trang} className="p-3 bg-white rounded-xl border border-slate-200/80 shadow-2xs space-y-1.5">
                    <div className="flex items-center justify-between text-slate-500 font-semibold text-[11px]">
                      <span>Trang {trg.so_trang} ({trg.do_dai_ky_tu} ký tự)</span>
                      {trg.canh_bao_scan && (
                        <span className="text-amber-600 flex items-center gap-1 font-bold">
                          <AlertTriangle className="w-3 h-3" /> Cảnh báo dạng Scan
                        </span>
                      )}
                    </div>
                    <p className="text-slate-700 whitespace-pre-wrap font-mono text-[11px] leading-relaxed bg-slate-50 p-2.5 rounded-lg border border-slate-100">
                      {trg.van_ban_trich_yeu}
                    </p>
                  </div>
                ))
              ) : (
                xem_truoc.danh_sach_doan.map((dn) => (
                  <div key={dn.ma_doan} className="p-3 bg-white rounded-xl border border-slate-200/80 shadow-2xs space-y-1.5">
                    <div className="flex items-center justify-between text-slate-500 font-semibold text-[11px]">
                      <span className="text-utt-cam font-bold">Đoạn #{dn.thu_tu_doan}</span>
                      <span>Trang {dn.so_trang || 'Chung'} • ~{dn.so_luong_token} tokens</span>
                    </div>
                    {dn.duong_dan_tieu_de && (
                      <div className="text-[10px] text-slate-500 font-medium italic">
                        {dn.duong_dan_tieu_de}
                      </div>
                    )}
                    <p className="text-slate-800 whitespace-pre-wrap leading-relaxed bg-slate-50 p-2.5 rounded-lg border border-slate-100">
                      {dn.noi_dung}
                    </p>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {/* MODAL 2: SỬA METADATA & PHÂN LOẠI ĐỐI TƯỢNG (Mục VIII) */}
      {sua_tai_lieu && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <form
            onSubmit={xu_ly_luu_metadata}
            className="bg-white rounded-2xl shadow-xl border border-slate-200 w-full max-w-xl flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-150"
          >
            <div className="p-4 border-b border-slate-100 flex items-center justify-between bg-slate-50">
              <div className="font-bold text-sm text-slate-800 flex items-center gap-2">
                <Edit className="w-4 h-4 text-utt-cam" />
                <span>Chỉnh Sửa Siêu Dữ Liệu & Phân Loại Đối Tượng</span>
              </div>
              <button
                type="button"
                onClick={() => setSuaTaiLieu(null)}
                className="p-1.5 text-slate-400 hover:text-slate-600 rounded-lg cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="p-5 space-y-3.5 text-xs max-h-[70vh] overflow-y-auto">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Số hiệu văn bản</label>
                <input
                  type="text"
                  value={sua_so_hieu}
                  onChange={(e) => setSuaSoHieu(e.target.value)}
                  className="w-full p-2 bg-white rounded-lg border border-slate-300 focus:ring-2 focus:ring-utt-xanh_nhat outline-none"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Tiêu đề văn bản</label>
                <textarea
                  rows={2}
                  value={sua_tieu_de}
                  onChange={(e) => setSuaTieuDe(e.target.value)}
                  className="w-full p-2 bg-white rounded-lg border border-slate-300 focus:ring-2 focus:ring-utt-xanh_nhat outline-none"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Phạm vi truy cập (Bảo mật)</label>
                <select
                  value={sua_pham_vi_truy_cap}
                  onChange={(e) => setSuaPhamViTruyCap(e.target.value)}
                  className="w-full p-2 bg-white rounded-lg border border-slate-300 focus:ring-2 focus:ring-utt-xanh_nhat outline-none"
                >
                  <option value="CONG_KHAI">🌐 Công khai (Mọi người dùng/Khách)</option>
                  <option value="NOI_BO_CAN_BO">🔒 Nội bộ cán bộ nhà trường</option>
                  <option value="NOI_BO_GIANG_VIEN">🔒 Nội bộ giảng viên</option>
                </select>
              </div>

              {/* Sửa đối tượng */}
              <div>
                <label className="block font-semibold text-slate-700 mb-1.5">Nhóm đối tượng áp dụng:</label>
                <div className="flex flex-wrap gap-1.5">
                  {danh_sach_doi_tuong.map((dt) => {
                    const da_chon = sua_doi_tuong_chon.includes(dt.ma_doi_tuong);
                    return (
                      <button
                        type="button"
                        key={dt.ma_doi_tuong}
                        onClick={() =>
                          setSuaDoiTuongChon((truoc) =>
                            truoc.includes(dt.ma_doi_tuong)
                              ? truoc.filter((x) => x !== dt.ma_doi_tuong)
                              : [...truoc, dt.ma_doi_tuong]
                          )
                        }
                        className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold border transition-all cursor-pointer ${
                          da_chon
                            ? 'bg-[#F56600] text-white border-[#F56600]'
                            : 'bg-white text-slate-600 border-slate-300 hover:border-[#F56600]'
                        }`}
                      >
                        {dt.ten_doi_tuong}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Sửa chủ đề */}
              <div>
                <label className="block font-semibold text-slate-700 mb-1.5">Nhóm chủ đề áp dụng:</label>
                <div className="flex flex-wrap gap-1.5">
                  {danh_sach_chu_de.map((cd) => {
                    const da_chon = sua_chu_de_chon.includes(cd.ma_chu_de);
                    return (
                      <button
                        type="button"
                        key={cd.ma_chu_de}
                        onClick={() =>
                          setSuaChuDeChon((truoc) =>
                            truoc.includes(cd.ma_chu_de)
                              ? truoc.filter((x) => x !== cd.ma_chu_de)
                              : [...truoc, cd.ma_chu_de]
                          )
                        }
                        className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold border transition-all cursor-pointer ${
                          da_chon
                            ? 'bg-utt-xanh_dam text-white border-utt-xanh_dam'
                            : 'bg-white text-slate-600 border-slate-300 hover:border-utt-xanh_dam'
                        }`}
                      >
                        {cd.ten_chu_de}
                      </button>
                    );
                  })}
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">URL nguồn tài liệu chính thức</label>
                <input
                  type="url"
                  value={sua_url_nguon}
                  onChange={(e) => setSuaUrlNguon(e.target.value)}
                  className="w-full p-2 bg-white rounded-lg border border-slate-300 focus:ring-2 focus:ring-utt-xanh_nhat outline-none"
                />
              </div>
            </div>

            <div className="p-4 border-t border-slate-100 flex items-center justify-end gap-2 bg-slate-50">
              <button
                type="button"
                onClick={() => setSuaTaiLieu(null)}
                className="px-4 py-2 text-slate-600 hover:bg-slate-200 rounded-lg text-xs font-semibold cursor-pointer"
              >
                Hủy
              </button>
              <button
                type="submit"
                disabled={dang_luu_sua}
                className="px-5 py-2 bg-utt-xanh_dam hover:bg-utt-xanh_nhat text-white rounded-lg text-xs font-bold transition-all shadow cursor-pointer"
              >
                {dang_luu_sua ? 'Đang lưu...' : 'Lưu Thay Đổi'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* MODAL 3: XÁC MINH TRẠNG THÁI HIỆU LỰC (QUẢN TRỊ VIÊN) */}
      {xac_minh_tai_lieu && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-xl border border-slate-200 w-full max-w-md overflow-hidden animate-in fade-in zoom-in-95 duration-150">
            <div className="p-4 border-b border-slate-100 flex items-center justify-between bg-slate-50">
              <div className="font-bold text-sm text-slate-800 flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-emerald-600" />
                <span>Thẩm Định Hiệu Lực Nghiệp Vụ</span>
              </div>
              <button
                onClick={() => setXacMinhTaiLieu(null)}
                className="p-1.5 text-slate-400 hover:text-slate-600 rounded-lg cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="p-5 space-y-4 text-xs">
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200/80">
                <div className="font-bold text-utt-xanh_dam">[{xac_minh_tai_lieu.so_hieu}]</div>
                <div className="text-slate-600 mt-0.5 line-clamp-2">{xac_minh_tai_lieu.tieu_de}</div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Trạng thái thẩm định mới *</label>
                <select
                  value={trang_thai_chon}
                  onChange={(e) => setTrangThaiChon(e.target.value)}
                  className="w-full p-2 bg-white rounded-lg border border-slate-300 focus:ring-2 focus:ring-emerald-500 outline-none font-semibold cursor-pointer"
                >
                  <option value="DA_XAC_MINH_HIEU_LUC">✅ ĐÃ XÁC MINH HIỆU LỰC (Được phép phục vụ RAG)</option>
                  <option value="HET_HIEU_LUC">❌ HẾT HIỆU LỰC (Tự động gỡ khỏi chỉ mục truy xuất)</option>
                  <option value="CO_MAU_THUAN">⚠️ CÓ MÂU THUẪN (Cần rà soát thêm)</option>
                  <option value="CHUA_XAC_MINH">⏳ CHƯA XÁC MINH (Chờ thẩm định)</option>
                </select>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Cán bộ / Đơn vị thẩm định</label>
                <input
                  type="text"
                  value={ten_nguoi_xac_minh}
                  onChange={(e) => setTenNguoiXacMinh(e.target.value)}
                  placeholder="Ví dụ: Phòng Đào tạo UTT..."
                  className="w-full p-2 bg-white rounded-lg border border-slate-300 focus:ring-2 focus:ring-emerald-500 outline-none"
                />
              </div>
            </div>

            <div className="p-4 border-t border-slate-100 flex items-center justify-end gap-2 bg-slate-50">
              <button
                onClick={() => setXacMinhTaiLieu(null)}
                className="px-4 py-2 text-slate-600 hover:bg-slate-200 rounded-lg text-xs font-semibold cursor-pointer"
              >
                Hủy
              </button>
              <button
                onClick={xu_ly_xac_minh_hieu_luc}
                disabled={dang_cap_nhat_hl}
                className="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-bold transition-all shadow cursor-pointer"
              >
                {dang_cap_nhat_hl ? 'Đang cập nhật...' : 'Xác Nhận & Đồng Bộ Chỉ Mục'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
