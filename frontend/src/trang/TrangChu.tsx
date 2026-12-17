import React, { useEffect, useState } from 'react';
import { dich_vu_api } from '../dich_vu/dich_vu_api';
import { ThanhDieuHuongTren } from '../thanh_phan/giao_dien_moi/ThanhDieuHuongTren';
import { DauTrangUTT } from '../thanh_phan/giao_dien_moi/DauTrangUTT';
import { BieuNguTrangChu } from '../thanh_phan/giao_dien_moi/BieuNguTrangChu';
import { HopThoaiTroLyAo } from '../thanh_phan/tro_ly_ao/HopThoaiTroLyAo';
import { KhoiTinTuc } from '../thanh_phan/giao_dien_moi/KhoiTinTuc';
import { KhoiThongBao } from '../thanh_phan/giao_dien_moi/KhoiThongBao';
import { KhoiTuyenSinh } from '../thanh_phan/giao_dien_moi/KhoiTuyenSinh';
import { ChanTrang } from '../thanh_phan/giao_dien_moi/ChanTrang';
import { QuanLyTaiLieu } from './QuanLyTaiLieu';
import { ShieldCheck, Database, Server, Cpu, Lock } from 'lucide-react';

export const TrangChu: React.FC = () => {
  const [trang_thai_he_thong, setTrangThaiHeThong] = useState<string>('Đang kiểm tra...');
  const [trang_thai_csdl, setTrangThaiCSDL] = useState<string>('Đang kiểm tra...');
  const [csdl_ket_noi_tot, setCsdlKetNoiTot] = useState<boolean>(false);
  const [backend_ket_noi_tot, setBackendKetNoiTot] = useState<boolean>(false);
  const [tab_hien_tai, setTabHienTai] = useState<'trang_chu' | 'quan_ly_tai_lieu'>('trang_chu');

  useEffect(() => {
    dich_vu_api
      .kiemTraHeThong()
      .then((data) => {
        setBackendKetNoiTot(data.trang_thai === 'SAN_SANG');
        setTrangThaiHeThong(data.trang_thai === 'SAN_SANG' ? 'Sẵn sàng hoạt động' : data.trang_thai);
      })
      .catch(() => {
        setBackendKetNoiTot(false);
        setTrangThaiHeThong('Chưa kết nối Backend');
      });

    dich_vu_api
      .kiemTraCSDL()
      .then((data) => {
        setCsdlKetNoiTot(data.ket_noi_csdl);
        setTrangThaiCSDL(data.ket_noi_csdl ? 'PostgreSQL 16 Kết nối tốt' : 'Chưa kết nối CSDL');
      })
      .catch(() => {
        setCsdlKetNoiTot(false);
        setTrangThaiCSDL('Chưa kết nối CSDL');
      });
  }, []);

  return (
    <div className="min-h-screen bg-[#F8FAFC] flex flex-col font-sans text-slate-800 antialiased selection:bg-orange-100 selection:text-[#E8560D]">
      
      {/* 1. TOPBAR CAM ĐẬM (Cao 36px) */}
      <ThanhDieuHuongTren />

      {/* 2. HEADER TRẮNG HOÀN TOÀN (Cao 94px) */}
      <DauTrangUTT veTrangChu={() => setTabHienTai('trang_chu')} />

      {/* 3. NỘI DUNG CHÍNH THEO TAB */}
      {tab_hien_tai === 'trang_chu' ? (
        <main className="flex-1 flex flex-col w-full relative">
          
          {/* HERO BANNER (Cao 448px, Navy + Tòa nhà UTT + Typography + Thanh 5 Lĩnh vực) */}
          <BieuNguTrangChu />

          {/* CHATBOT NỔI GÓC TRÊN BÊN PHẢI (Chuẩn 100% ảnh mới: top-152px, right-26px, w-400px) */}
          <HopThoaiTroLyAo mac_dinh_mo={true} />

          {/* BA KHỐI NỘI DUNG PHÍA DƯỚI (Nằm sát ngay dưới banner, nền trắng, viền nhẹ, bóng nhẹ chuẩn ảnh mẫu) */}
          <section className="w-full bg-[#F8FAFC] pt-5 pb-8 sm:pt-6 sm:pb-10 px-4 sm:px-6 md:px-10">
            <div className="max-w-[1648px] mx-auto">
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 sm:gap-6 items-stretch">
                <KhoiTinTuc />
                <KhoiThongBao />
                <KhoiTuyenSinh />
              </div>
            </div>
          </section>

          {/* KHỐI TRẠNG THÁI KỸ THUẬT & KIẾN TRÚC RAG HYBRID */}
          <section className="bg-white border-t border-slate-200 py-6 px-4 sm:px-6 md:px-10">
            <div className="max-w-[1648px] mx-auto flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <div className="inline-flex items-center gap-1.5 text-xs font-bold text-[#E8560D] uppercase tracking-wider mb-1">
                  <ShieldCheck className="w-4 h-4 text-emerald-500" />
                  Đề tài 04: Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT
                </div>
                <p className="text-xs text-slate-500">
                  Hệ thống Hybrid Search BM25 + FAISS (Multilingual-E5-Small), trích dẫn văn bản và số trang đối chiếu.
                </p>
              </div>

              {/* Badges trạng thái */}
              <div className="flex flex-wrap items-center gap-2">
                <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-50 text-xs font-semibold text-slate-700 border border-slate-200">
                  <Server className={`w-3.5 h-3.5 ${backend_ket_noi_tot ? 'text-emerald-500' : 'text-rose-500'}`} />
                  <span>FastAPI: {trang_thai_he_thong}</span>
                </div>
                <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-50 text-xs font-semibold text-slate-700 border border-slate-200">
                  <Database className={`w-3.5 h-3.5 ${csdl_ket_noi_tot ? 'text-emerald-500' : 'text-amber-500'}`} />
                  <span>{trang_thai_csdl}</span>
                </div>
                <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-50 text-xs font-semibold text-slate-700 border border-slate-200">
                  <Cpu className="w-3.5 h-3.5 text-[#E8560D]" />
                  <span>BM25 + FAISS RAG</span>
                </div>
              </div>
            </div>
          </section>

        </main>
      ) : (
        <main className="flex-1 max-w-[1648px] mx-auto px-4 sm:px-6 md:px-10 py-8 w-full space-y-6">
          {/* Thông báo phân quyền JWT/RBAC */}
          <div className="p-4 rounded-2xl bg-emerald-50 border border-emerald-300 text-emerald-900 text-xs sm:text-sm flex items-start gap-3 shadow-sm">
            <Lock className="w-5 h-5 text-emerald-700 shrink-0 mt-0.5" />
            <div className="space-y-1">
              <div className="font-bold flex flex-wrap items-center gap-2">
                <span>Kho Văn bản Quy chế UTT (Phân quyền Backend JWT/RBAC)</span>
                <span className="px-2 py-0.5 rounded text-[10px] font-extrabold bg-emerald-200 text-emerald-900">
                  DENY-BY-DEFAULT
                </span>
              </div>
              <p className="text-emerald-800 leading-relaxed">
                Khách và Sinh viên chỉ xem được các tài liệu <strong>CÔNG KHAI đã xác minh</strong>. Tài liệu nội bộ hoặc chưa xác minh yêu cầu đăng nhập tài khoản Cán bộ/Kiểm duyệt có thẩm quyền tại{' '}
                <a href="/can-bo" className="underline font-bold hover:text-emerald-950">
                  Cổng Cán bộ (/can-bo)
                </a>
                .
              </p>
            </div>
          </div>

          {/* Khối quản lý tài liệu STEP 4 giữ nguyên vẹn 100% */}
          <QuanLyTaiLieu />

          {/* Vẫn giữ nút bấm mở Chatbot nổi ở góc dưới */}
          <HopThoaiTroLyAo mac_dinh_mo={false} />
        </main>
      )}

      {/* 4. CHÂN TRANG PHONG CÁCH UTT */}
      <ChanTrang setTabHienTai={setTabHienTai} />
    </div>
  );
};
