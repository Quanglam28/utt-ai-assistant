import React, { useState, useRef, useEffect, useMemo } from 'react';
import ReactMarkdown from 'react-markdown';
import { qaApi } from '../../dich_vu/dich_vu_api';
import type { XacNhanQA } from '../../kieu_du_lieu/mo_hinh';

function safeSourceUrl(value: string) {
  if (/[\s\\\u0000-\u001f]/.test(value)) return '';
  try {
    const url = new URL(value, window.location.origin);
    if (value.startsWith('/api/v1/d8/cong-khai/') && url.pathname.startsWith('/api/v1/d8/cong-khai/')) {
      return url.pathname + url.search + url.hash;
    }
    if (/^https?:\/\//i.test(value) && !url.username && !url.password) return url.href;
  } catch { return ''; }
  return '';
}

function TraLoiGon({ text }: { text: string }) {
  return <div className="space-y-2 leading-relaxed [overflow-wrap:anywhere] [&_ul]:list-disc [&_ul]:pl-5 [&_ol]:list-decimal [&_ol]:pl-5 [&_li]:my-1 [&_em]:text-slate-600">
    <ReactMarkdown skipHtml urlTransform={safeSourceUrl}
      allowedElements={['p', 'strong', 'em', 'ul', 'ol', 'li', 'br', 'a']} unwrapDisallowed
      components={{
        a: ({href, children}) => href ? (
          <a className="text-blue-700 underline underline-offset-2 hover:text-blue-900" href={href}
             target="_blank" rel="noopener noreferrer">{children}</a>
        ) : <>{children}</>,
        p: ({children}) => <p className={typeof children === 'string' && children.startsWith('Nguồn:') ? 'text-xs text-slate-500' : ''}>{children}</p>
      }}>{text}</ReactMarkdown>
  </div>;
}

function NguonCanBo({info, phien}: {info: XacNhanQA; phien?: string}) {
  const [state, setState] = useState<'ready'|'busy'|'done'|'failed'>('ready');
  const date = (iso: string) => new Date(iso).toLocaleDateString('vi-VN', {day:'2-digit', month:'2-digit', year:'numeric'});
  async function report() {
    if (!phien) return;
    setState('busy');
    try {
      await qaApi.baoSai(info, phien);
      setState('done');
    } catch (e: any) { setState(e.response?.status === 409 ? 'done' : 'failed'); }
  }
  return <aside className="mt-3 rounded-lg border-l-4 border-teal-600 bg-teal-50 p-3 text-xs text-teal-950" aria-live="polite">
    Theo phản hồi đã xác nhận của Cán bộ <b>{info.ten_nguoi_duyet}</b> ngày {date(info.thoi_diem_xuat_ban)}.
    {info.ngay_het_han && <div>Áp dụng đến {new Date(info.ngay_het_han).toLocaleString('vi-VN')}</div>}
    {state === 'done' ? <p className="mt-2 font-semibold">Đã ghi nhận phản hồi của bạn.</p> :
      phien && <button type="button" className="mt-2 block underline" disabled={state === 'busy'} onClick={report}>
        Thông tin này đã cũ / chưa đúng
      </button>}
    {state === 'failed' && <p>Chưa gửi được. Hãy thử lại hoặc liên hệ cán bộ.</p>}
  </aside>;
}
import {
  Send,
  Loader2,
  ThumbsUp,
  ThumbsDown,
  Copy,
  Check,
  AlertTriangle,
  GraduationCap,
  BookOpen,
  Gift,
  FileCheck,
  ClipboardList,
  HeartHandshake,
  ArrowLeft,
  Users,
  Briefcase,
  ChevronDown,
  Building2,
  FileText,
  BadgePercent,
  Calendar,
  School,
  Sparkles,
  Headset,
  PhoneOff,
  Bot,
  UserCheck,
  Wifi,
  WifiOff,
  Ticket,
  Search
} from 'lucide-react';
import { dich_vu_api } from '../../dich_vu/dich_vu_api';
import {
  TinNhanDto,
  PhienLiveChatDto,
  TinNhanLiveChatDto,
  TicketHoTroDto,
  TrangThaiCanBoDto,
} from '../../kieu_du_lieu/mo_hinh';
import { DanhSachNguonTrichDan } from './DanhSachNguon';
import { BieuTuongCauUTT } from '../bieu_tuong/LogoUTT';

const KHOA_LUU_LIVE_CHAT = 'utt_live_chat_session_v1';

import type { ThongTinNguoiDung } from './BieuMauChaoMung';
const ChaoTuyenSinh = React.lazy(() => import('./XetTuyenThu').then(m => ({default: m.ChaoTuyenSinh})));
const XetTuyenThu = React.lazy(() => import('./XetTuyenThu').then(m => ({default: m.XetTuyenThu})));
const TraCuuHoSo = React.lazy(() => import('./TraCuuHoSo').then(m => ({default: m.TraCuuHoSo})));
import { useTuyenSinh } from '../../dich_vu/tuyen_sinh';

interface PropsManHinhTroChuyen {
  lienHe?: ThongTinNguoiDung;
  ten_nguoi_dung?: string;
  doi_tuong_hien_tai?: string;
  onDoiDoiTuong?: (doi_tuong_moi: string) => void;
  onQuayLaiBieuMau?: () => void;
}

// Danh mục 7 nhóm đối tượng
const DANH_MUC_DOI_TUONG = [
  { ma: 'HOC_SINH_THPT', ten: 'Học sinh THPT', icon: School },
  { ma: 'THI_SINH', ten: 'Thí sinh', icon: BookOpen },
  { ma: 'SINH_VIEN', ten: 'Sinh viên UTT', icon: GraduationCap },
  { ma: 'PHU_HUYNH', ten: 'Phụ huynh', icon: HeartHandshake },
  { ma: 'GIANG_VIEN', ten: 'Giảng viên', icon: Briefcase },
  { ma: 'CAN_BO', ten: 'Cán bộ nhà trường', icon: Building2 },
  { ma: 'KHAC', ten: 'Khách vãng lai', icon: Users },
];

// Nhóm vai trò tuyển sinh được hiển thị màn chào mừng & Xét tuyển thử
const VAI_TRO_TUYEN_SINH = new Set(['HOC_SINH_THPT', 'THI_SINH']);
const la_vai_tro_tuyen_sinh = (ma?: string) => Boolean(ma && VAI_TRO_TUYEN_SINH.has(ma));

export const ManHinhTroChuyen: React.FC<PropsManHinhTroChuyen> = ({
  lienHe,
  ten_nguoi_dung = '',
  doi_tuong_hien_tai = 'SINH_VIEN',
  onDoiDoiTuong,
  onQuayLaiBieuMau,
}) => {
  const [doi_tuong, setDoiTuong] = useState<string>(doi_tuong_hien_tai);
  const [mo_menu_doi_tuong, setMoMenuDoiTuong] = useState<boolean>(false);

  // Sinh lời chào ban đầu theo từng nhóm đối tượng (Mục I & Mục VII)
  const lay_loi_chao = (dt: string, ten?: string) => {
    const xungho = ten ? ` ${ten}` : '';
    switch (dt) {
      case 'HOC_SINH_THPT':
        return `Xin chào${xungho}! Tôi là Trợ lý AI UTT. Rất vui được đồng hành cùng em khám phá các ngành đào tạo, tổ hợp môn xét tuyển, cơ hội học bổng và môi trường năng động tại UTT. Em đang quan tâm đến ngành học nào?`;
      case 'THI_SINH':
        return `Xin chào thí sinh${xungho}! Tôi là Trợ lý Tuyển sinh UTT. Tôi có thể hỗ trợ bạn tra cứu chỉ tiêu 2026, điểm chuẩn các năm, phương thức xét tuyển và hướng dẫn làm hồ sơ nhập học. Bạn cần hỗ trợ thông tin gì?`;
      case 'PHU_HUYNH':
        return `Kính chào Quý phụ huynh${xungho}! Tôi là Trợ lý thông tin UTT. Tôi sẵn sàng cung cấp thông tin chi tiết về học phí, học bổng hỗ trợ, chỗ ở Ký túc xá và cơ hội việc làm của sinh viên sau khi tốt nghiệp. Quý phụ huynh cần tra cứu thông tin nào?`;
      case 'GIANG_VIEN':
        return `Kính chào Quý Thầy/Cô${xungho}! Tôi là Trợ lý quy chế UTT, hỗ trợ tra cứu nhanh quy định đào tạo theo tín chỉ, quy chế khảo thí, giờ chuẩn giảng dạy và các văn bản hướng dẫn chuyên môn của Nhà trường.`;
      case 'CAN_BO':
        return `Kính chào Quý Cán bộ${xungho}! Tôi là Trợ lý hành chính UTT, hỗ trợ tra cứu quy trình học vụ, văn bản quản trị và chính sách liên quan đến công tác quản lý sinh viên trong phạm vi dữ liệu được cấp quyền.`;
      case 'SINH_VIEN':
      default:
        return `Xin chào${xungho}! Tôi là Trợ lý AI UTT. Tôi có thể hỗ trợ bạn tra cứu quy chế đào tạo tín chỉ, đăng ký học phần, điểm GPA/CPA, học phí, điểm rèn luyện và điều kiện tốt nghiệp. Bạn cần trợ giúp nội dung nào?`;
    }
  };

  const [danh_sach_tin_nhan, setDanhSachTinNhan] = useState<TinNhanDto[]>([
    {
      ma_tin_nhan: 'chao_mung',
      vai_tro: 'tro_ly',
      noi_dung: lay_loi_chao(doi_tuong, ten_nguoi_dung),
      thoi_gian_tao: new Date().toISOString(),
    },
  ]);

  const [noi_dung_nhap, setNoiDungNhap] = useState<string>('');
  const [dang_tai, setDangTai] = useState<boolean>(false);
  const [khoa_phien, setKhoaPhien] = useState<string | undefined>();
  const [da_sao_chep, setDaSaoChep] = useState<string | null>(null);

  // === TRẠNG THÁI LIVE CHAT CÁN BỘ TƯ VẤN ===
  const [che_do_live_chat, setCheDoLiveChat] = useState<boolean>(false);
  const [phien_live_chat, setPhienLiveChat] = useState<PhienLiveChatDto | null>(null);
  const [session_token_live_chat, setSessionTokenLiveChat] = useState<string>('');
  const [tin_nhan_live_chat, setTinNhanLiveChat] = useState<TinNhanLiveChatDto[]>([]);
  const [ticket_live_chat, setTicketLiveChat] = useState<TicketHoTroDto | null>(null);
  const [trang_thai_can_bo, setTrangThaiCanBo] = useState<TrangThaiCanBoDto | null>(null);
  const [dang_tao_live_chat, setDangTaoLiveChat] = useState<boolean>(false);
  const [dang_gui_live_chat, setDangGuiLiveChat] = useState<boolean>(false);
  const [loi_live_chat, setLoiLiveChat] = useState<string | null>(null);
  const [ws_ket_noi, setWsKetNoi] = useState<boolean>(false);

  const phan_cuoi_ref = useRef<HTMLDivElement>(null);
  const o_nhap_ref = useRef<HTMLInputElement>(null);
  const ws_ref = useRef<WebSocket | null>(null);

  useEffect(() => {
    phan_cuoi_ref.current?.scrollIntoView({ behavior: 'smooth' });
  }, [danh_sach_tin_nhan, tin_nhan_live_chat, dang_tai, che_do_live_chat]);

  // Kiểm tra trạng thái cán bộ & khôi phục phiên Live Chat từ localStorage nếu có
  useEffect(() => {
    dich_vu_api
      .layTrangThaiCanBoLiveChat()
      .then((res) => setTrangThaiCanBo(res))
      .catch(() => {});

    try {
      const savedRaw = localStorage.getItem(KHOA_LUU_LIVE_CHAT);
      if (!savedRaw) return;
      const saved = JSON.parse(savedRaw) as { ma_phien?: string; session_token?: string };
      if (!saved.ma_phien || !saved.session_token) return;

      dich_vu_api
        .layChiTietPhienLiveChat(saved.ma_phien, { sessionToken: saved.session_token })
        .then((chi_tiet) => {
          setPhienLiveChat(chi_tiet.phien);
          setSessionTokenLiveChat(saved.session_token!);
          setTinNhanLiveChat(chi_tiet.tin_nhan);
          setTicketLiveChat(chi_tiet.ticket || null);
          setCheDoLiveChat(true);
        })
        .catch(() => {
          localStorage.removeItem(KHOA_LUU_LIVE_CHAT);
        });
    } catch {
      localStorage.removeItem(KHOA_LUU_LIVE_CHAT);
    }
  }, []);

  // Kết nối WebSocket realtime khi đang ở chế độ Live Chat
  useEffect(() => {
    if (!che_do_live_chat || !phien_live_chat || !session_token_live_chat) {
      return;
    }

    let da_huy = false;
    let timer_ket_noi_lai: number | null = null;
    let timer_poll_du_phong: number | null = null;
    let lan_thu = 0;

    const dong_bo_chi_tiet = async () => {
      try {
        const ct = await dich_vu_api.layChiTietPhienLiveChat(phien_live_chat.ma_phien_ho_tro, {
          sessionToken: session_token_live_chat,
        });
        if (!da_huy) {
          setPhienLiveChat(ct.phien);
          setTinNhanLiveChat(ct.tin_nhan);
          if (ct.ticket) setTicketLiveChat(ct.ticket);
        }
      } catch {
        // Bỏ qua lỗi tạm thời khi đồng bộ dự phòng
      }
    };

    const ket_noi_ws = () => {
      if (da_huy) return;
      const wsUrl = dich_vu_api.taoUrlWebSocketLiveChat(
        `/ws/phien/${phien_live_chat.ma_phien_ho_tro}`
      );
      const ws = new WebSocket(wsUrl);
      ws_ref.current = ws;

      ws.onopen = () => {
        if (da_huy) {
          ws.close();
          return;
        }
        ws.send(JSON.stringify({ loai: 'AUTH', token: session_token_live_chat }));
      };

      ws.onmessage = (su_kien) => {
        try {
          const payload = JSON.parse(su_kien.data);
          if (payload.loai_su_kien === 'AUTH_OK') {
            lan_thu = 0;
            setWsKetNoi(true);
            dong_bo_chi_tiet();
            return;
          }
          if (payload.loai_su_kien === 'TIN_NHAN_MOI' && payload.tin_nhan) {
            const tin_moi = payload.tin_nhan as TinNhanLiveChatDto;
            setTinNhanLiveChat((truoc) => {
              const da_co = truoc.some(
                (t) =>
                  t.ma_tin_nhan === tin_moi.ma_tin_nhan ||
                  (tin_moi.client_msg_id && t.client_msg_id === tin_moi.client_msg_id)
              );
              return da_co ? truoc : [...truoc, tin_moi];
            });
          } else if (
            (payload.loai_su_kien === 'TIEP_NHAN_PHIEN' ||
              payload.loai_su_kien === 'PHIEN_DUOC_TIEP_NHAN' ||
              payload.loai_su_kien === 'DONG_PHIEN' ||
              payload.loai_su_kien === 'PHIEN_DA_DONG') &&
            payload.phien
          ) {
            setPhienLiveChat(payload.phien as PhienLiveChatDto);
            dong_bo_chi_tiet();
          }
        } catch {
          // Bỏ qua khung dữ liệu không hợp lệ
        }
      };

      ws.onclose = () => {
        if (da_huy) return;
        setWsKetNoi(false);
        if (phien_live_chat.trang_thai !== 'DA_KET_THUC') {
          lan_thu += 1;
          const cho_ms = Math.min(10000, 2000 * lan_thu);
          timer_ket_noi_lai = window.setTimeout(ket_noi_ws, cho_ms);
        }
      };

      ws.onerror = () => {
        ws.close();
      };
    };

    ket_noi_ws();

    // Polling dự phòng nhẹ khi WS chưa kết nối được
    timer_poll_du_phong = window.setInterval(() => {
      if (!ws_ref.current || ws_ref.current.readyState !== WebSocket.OPEN) {
        dong_bo_chi_tiet();
      }
    }, 8000);

    return () => {
      da_huy = true;
      if (timer_ket_noi_lai) window.clearTimeout(timer_ket_noi_lai);
      if (timer_poll_du_phong) window.clearInterval(timer_poll_du_phong);
      if (ws_ref.current) {
        ws_ref.current.close();
        ws_ref.current = null;
      }
      setWsKetNoi(false);
    };
  }, [che_do_live_chat, phien_live_chat?.ma_phien_ho_tro, session_token_live_chat]);

  // Khi thay đổi đối tượng từ ngoài hoặc từ menu
  useEffect(() => {
    if (doi_tuong_hien_tai && doi_tuong_hien_tai !== doi_tuong) {
      const tu_khong_ts_sang_ts = !la_vai_tro_tuyen_sinh(doi_tuong) && la_vai_tro_tuyen_sinh(doi_tuong_hien_tai);
      setDoiTuong(doi_tuong_hien_tai);
      if (tu_khong_ts_sang_ts && !che_do_live_chat) {
        setView('welcome');
      }
    }
  }, [doi_tuong_hien_tai]);

  // Bộ 6 câu hỏi gợi ý chuẩn nghiệp vụ theo 7 nhóm đối tượng (Mục II & Mục VII)
  const danh_sach_goi_y = useMemo(() => {
    switch (doi_tuong) {
      case 'HOC_SINH_THPT':
        return [
          { ten: 'Ngành đào tạo', icon: GraduationCap, cau_hoi: 'Trường UTT có những ngành đào tạo nào nổi bật?' },
          { ten: 'Phương thức xét tuyển', icon: BookOpen, cau_hoi: 'Các phương thức xét tuyển đại học của UTT năm 2026?' },
          { ten: 'Tổ hợp môn xét tuyển', icon: ClipboardList, cau_hoi: 'Tổ hợp môn xét tuyển vào các ngành công nghệ và kinh tế của UTT?' },
          { ten: 'Định hướng nghề nghiệp', icon: Briefcase, cau_hoi: 'Cơ hội việc làm và định hướng nghề nghiệp sau khi tốt nghiệp UTT?' },
          { ten: 'Môi trường & CLB', icon: HeartHandshake, cau_hoi: 'Môi trường học tập và các hoạt động câu lạc bộ sinh viên tại UTT?' },
          { ten: 'Địa chỉ các cơ sở', icon: Building2, cau_hoi: 'Địa chỉ và quy mô các cơ sở đào tạo của trường UTT ở Hà Nội, Vĩnh Phúc, Thái Nguyên?' },
        ];
      case 'THI_SINH':
        return [
          { ten: 'Chỉ tiêu tuyển sinh', icon: FileCheck, cau_hoi: 'Chỉ tiêu tuyển sinh đại học chính quy UTT năm 2026?' },
          { ten: 'Điểm chuẩn các năm', icon: ClipboardList, cau_hoi: 'Thông tin điểm chuẩn trúng tuyển các ngành của UTT các năm gần đây?' },
          { ten: 'Điều kiện xét tuyển', icon: BookOpen, cau_hoi: 'Điều kiện và quy trình xét tuyển học bạ hoặc điểm thi tốt nghiệp THPT vào UTT?' },
          { ten: 'Hồ sơ đăng ký', icon: FileText, cau_hoi: 'Hồ sơ đăng ký xét tuyển đại học gồm những giấy tờ gì và nộp ở đâu?' },
          { ten: 'Thời gian nhập học', icon: Calendar, cau_hoi: 'Mốc thời gian nộp hồ sơ và thời gian nhập học đợt 1 năm 2026?' },
          { ten: 'Học phí năm đầu', icon: Gift, cau_hoi: 'Quy định mức học phí năm học đầu tiên cho tân sinh viên UTT?' },
        ];
      case 'PHU_HUYNH':
        return [
          { ten: 'Mức học phí', icon: Gift, cau_hoi: 'Mức học phí và lộ trình thu học phí từng học kỳ tại UTT?' },
          { ten: 'Học bổng & Miễn giảm', icon: BadgePercent, cau_hoi: 'Chính sách miễn giảm học phí và học bổng khuyến khích học tập tại UTT?' },
          { ten: 'Ký túc xá', icon: Building2, cau_hoi: 'Điều kiện đăng ký và chi phí ở Ký túc xá UTT cho sinh viên xa nhà?' },
          { ten: 'Môi trường đào tạo', icon: School, cau_hoi: 'Môi trường rèn luyện đạo đức và kỷ luật sinh viên tại UTT ra sao?' },
          { ten: 'Cơ hội việc làm', icon: Briefcase, cau_hoi: 'Tỷ lệ sinh viên có việc làm sau khi tốt nghiệp trường UTT là bao nhiêu?' },
          { ten: 'Thông tin liên hệ', icon: HeartHandshake, cau_hoi: 'Kênh liên lạc chính thức giữa Nhà trường và gia đình sinh viên?' },
        ];
      case 'GIANG_VIEN':
        return [
          { ten: 'Quy chế đào tạo', icon: FileCheck, cau_hoi: 'Điều kiện xét cảnh báo học tập và xét tốt nghiệp theo quy chế đào tạo UTT?' },
          { ten: 'Quy chế khảo thí', icon: ClipboardList, cau_hoi: 'Quy chế chấm thi, đánh giá học phần và thời hạn nộp bảng điểm của giảng viên?' },
          { ten: 'Định mức giờ giảng', icon: Briefcase, cau_hoi: 'Quy định về khối lượng giảng dạy và định mức giờ chuẩn của giảng viên UTT?' },
          { ten: 'Nghiên cứu khoa học', icon: Sparkles, cau_hoi: 'Quy định đăng ký và nghiệm thu đề tài Nghiên cứu khoa học các cấp tại UTT?' },
          { ten: 'Hỗ trợ bài báo', icon: BookOpen, cau_hoi: 'Chính sách khen thưởng và hỗ trợ công bố bài báo khoa học quốc tế Scopus/WoS tại UTT?' },
          { ten: 'Hợp tác quốc tế', icon: HeartHandshake, cau_hoi: 'Các chương trình hợp tác quốc tế và trao đổi học thuật dành cho giảng viên UTT?' },
        ];
      case 'CAN_BO':
        return [
          { ten: 'Thủ tục học vụ', icon: FileCheck, cau_hoi: 'Quy trình giải quyết thủ tục học vụ một cửa cho sinh viên UTT?' },
          { ten: 'Quy trình cấp văn bằng', icon: FileText, cau_hoi: 'Quy định về cấp phát văn bằng, chứng chỉ và bản sao bảng điểm tốt nghiệp?' },
          { ten: 'Văn bản quản lý', icon: Building2, cau_hoi: 'Quy trình thẩm định tính pháp lý và ban hành văn bản quản lý nội bộ UTT?' },
          { ten: 'Bảo mật dữ liệu', icon: Briefcase, cau_hoi: 'Quy định về bảo vệ bí mật thông tin và dữ liệu cá nhân sinh viên tại UTT?' },
          { ten: 'Chi tiêu nội bộ', icon: Gift, cau_hoi: 'Quy định thanh quyết toán kinh phí hoạt động và quy chế chi tiêu nội bộ UTT?' },
          { ten: 'Kỷ luật người học', icon: AlertTriangle, cau_hoi: 'Quy định xử lý kỷ luật đối với sinh viên vi phạm quy chế học vụ UTT?' },
        ];
      case 'KHAC':
        return [
          { ten: 'Lịch sử truyền thống', icon: School, cau_hoi: 'Giới thiệu lịch sử hình thành và phát triển của Trường ĐH Công nghệ GTVT?' },
          { ten: 'Địa chỉ các cơ sở', icon: Building2, cau_hoi: 'Địa chỉ và thông tin liên hệ các cơ sở đào tạo của trường UTT?' },
          { ten: 'Cơ cấu tổ chức', icon: Users, cau_hoi: 'Cơ cấu tổ chức và ban giám hiệu Trường ĐH Công nghệ Giao thông vận tải?' },
          { ten: 'Hợp tác doanh nghiệp', icon: HeartHandshake, cau_hoi: 'Các đối tác doanh nghiệp lớn hợp tác đào tạo và tuyển dụng với UTT?' },
          { ten: 'Sau đại học', icon: GraduationCap, cau_hoi: 'Các chương trình đào tạo Thạc sĩ và Tiến sĩ tại trường UTT?' },
          { ten: 'Tin tức & Hoạt động', icon: BookOpen, cau_hoi: 'Các hoạt động nổi bật và sự kiện hợp tác gần đây của UTT?' },
        ];
      case 'SINH_VIEN':
      default:
        return [
          { ten: 'Đăng ký học phần', icon: ClipboardList, cau_hoi: 'Quy định và thủ tục đăng ký học phần tín chỉ cho sinh viên UTT?' },
          { ten: 'Quy chế đào tạo', icon: FileCheck, cau_hoi: 'Điều kiện xét cảnh báo học tập và xét tốt nghiệp theo quy chế đào tạo UTT?' },
          { ten: 'Học phí & học bổng', icon: Gift, cau_hoi: 'Quy định mức học phí và chính sách học bổng khuyến khích của UTT?' },
          { ten: 'Học lại & cải thiện', icon: BookOpen, cau_hoi: 'Quy định về việc học lại, học cải thiện điểm và hủy học phần tại UTT?' },
          { ten: 'Điểm rèn luyện', icon: HeartHandshake, cau_hoi: 'Quy định đánh giá điểm rèn luyện và quyền lợi của sinh viên UTT?' },
          { ten: 'Dịch vụ sinh viên', icon: Building2, cau_hoi: 'Các dịch vụ sinh viên, chế độ chính sách và ký túc xá tại UTT?' },
        ];
    }
  }, [doi_tuong]);

  // Xử lý gửi câu hỏi với tham số cá nhân hóa đối tượng (hoặc gửi tin Live Chat)
  const xu_ly_gui_cau_hoi = async (cau_hoi_nhan?: string) => {
    const cau_hoi = (cau_hoi_nhan || noi_dung_nhap).trim();
    if (!cau_hoi || dang_tai) return;

    // Nếu đang ở chế độ Live Chat: chỉ gửi tới Cán bộ tư vấn, KHÔNG gọi AI auto-reply
    if (che_do_live_chat && phien_live_chat && session_token_live_chat) {
      if (phien_live_chat.trang_thai === 'DA_KET_THUC' || dang_gui_live_chat) return;
      setNoiDungNhap('');
      setLoiLiveChat(null);
      setDangGuiLiveChat(true);
      const clientMsgId = `cli_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
      try {
        const tin_da_gui = await dich_vu_api.guiTinNhanLiveChat(phien_live_chat.ma_phien_ho_tro, cau_hoi, {
          sessionToken: session_token_live_chat,
          clientMsgId,
        });
        setTinNhanLiveChat((truoc) => {
          const da_co = truoc.some(
            (t) =>
              t.ma_tin_nhan === tin_da_gui.ma_tin_nhan ||
              (tin_da_gui.client_msg_id && t.client_msg_id === tin_da_gui.client_msg_id)
          );
          return da_co ? truoc : [...truoc, tin_da_gui];
        });
      } catch (err: any) {
        const thong_bao =
          err?.response?.data?.detail || 'Không thể gửi tin nhắn tới cán bộ tư vấn lúc này.';
        setLoiLiveChat(typeof thong_bao === 'string' ? thong_bao : 'Lỗi gửi tin nhắn Live Chat.');
      } finally {
        setDangGuiLiveChat(false);
        setTimeout(() => o_nhap_ref.current?.focus(), 80);
      }
      return;
    }

    setNoiDungNhap('');

    // Tin nhắn người dùng
    const tin_nhan_nguoi_dung: TinNhanDto = {
      ma_tin_nhan: `user_${Date.now()}`,
      vai_tro: 'nguoi_dung',
      doi_tuong_nguoi_dung: doi_tuong,
      noi_dung: cau_hoi,
      thoi_gian_tao: new Date().toISOString(),
    };
    setDanhSachTinNhan((truoc) => [...truoc, tin_nhan_nguoi_dung]);
    setDangTai(true);

    try {
      const phan_hoi = await dich_vu_api.guiCauHoi(cau_hoi, khoa_phien, false, doi_tuong);
      if (phan_hoi.khoa_phien) {
        setKhoaPhien(phan_hoi.khoa_phien);
      }

      const tin_nhan_tro_ly: TinNhanDto = {
        ma_tin_nhan: phan_hoi.ma_tin_nhan,
        vai_tro: 'tro_ly',
        noi_dung: phan_hoi.noi_dung_cau_tra_loi,
        nguon_sinh_tra_loi: phan_hoi.nguon_sinh_tra_loi,
        chat_nguon_gon: phan_hoi.chat_nguon_gon,
        loai_nguon_tra_loi: phan_hoi.loai_nguon_tra_loi,
        phien_ban_d8_id: phan_hoi.phien_ban_d8_id,
        sha256_d8: phan_hoi.sha256_d8,
        thong_tin_xac_nhan_can_bo: phan_hoi.thong_tin_xac_nhan_can_bo,
        khoa_phien: phan_hoi.thong_tin_xac_nhan_can_bo ? phan_hoi.khoa_phien : undefined,
        co_trang_thai: phan_hoi.co_trang_thai,
        danh_sach_trich_dan: phan_hoi.danh_sach_trich_dan,
        thoi_gian_xu_ly_ms: phan_hoi.thoi_gian_xu_ly_ms,
        thoi_gian_tao: phan_hoi.thoi_gian_tao,
      };

      setDanhSachTinNhan((truoc) => [...truoc, tin_nhan_tro_ly]);
    } catch (err: any) {
      const la_timeout = err?.code === 'ECONNABORTED';
      const detail = err?.response?.data?.detail;
      const tin_nhan_loi: TinNhanDto = {
        ma_tin_nhan: `loi_${Date.now()}`,
        vai_tro: 'tro_ly',
        noi_dung: la_timeout
          ? 'Yêu cầu xử lý quá thời gian chờ. Vui lòng thử lại hoặc kết nối Cán bộ tư vấn qua Live Chat.'
          : typeof detail === 'string'
          ? detail
          : 'Không thể kết nối đến máy chủ AI lúc này. Vui lòng kiểm tra kết nối mạng và thử lại sau ít phút.',
        co_trang_thai: 'LOI_DICH_VU',
        thoi_gian_tao: new Date().toISOString(),
      };
      setDanhSachTinNhan((truoc) => [...truoc, tin_nhan_loi]);
    } finally {
      setDangTai(false);
      setTimeout(() => o_nhap_ref.current?.focus(), 100);
    }
  };

  const xu_ly_chuyen_doi_tuong = (ma_moi: string) => {
    const tu_khong_ts_sang_ts = !la_vai_tro_tuyen_sinh(doi_tuong) && la_vai_tro_tuyen_sinh(ma_moi);
    setDoiTuong(ma_moi);
    setMoMenuDoiTuong(false);
    if (onDoiDoiTuong) {
      onDoiDoiTuong(ma_moi);
    }
    if (tu_khong_ts_sang_ts && !che_do_live_chat) {
      setView('welcome');
    }

    // Bổ sung tin nhắn thông báo chuyển đổi vai trò
    const thong_tin_dt = DANH_MUC_DOI_TUONG.find((d) => d.ma === ma_moi);
    const tin_nhan_chuyen: TinNhanDto = {
      ma_tin_nhan: `chuyen_${Date.now()}`,
      vai_tro: 'tro_ly',
      noi_dung: `🔄 Đã chuyển vai trò tư vấn sang nhóm: **${thong_tin_dt?.ten || ma_moi}**.\n${lay_loi_chao(ma_moi, ten_nguoi_dung)}`,
      thoi_gian_tao: new Date().toISOString(),
    };
    setDanhSachTinNhan((truoc) => [...truoc, tin_nhan_chuyen]);
  };

  const sao_chep_tin_nhan = (ma: string, noi_dung: string) => {
    navigator.clipboard.writeText(noi_dung).then(() => {
      setDaSaoChep(ma);
      setTimeout(() => setDaSaoChep(null), 2000);
    });
  };

  const danh_gia = async (ma_tin_nhan: string, hai_long: boolean) => {
    try {
      await dich_vu_api.guiDanhGia(ma_tin_nhan, hai_long);
      alert(hai_long ? 'Cảm ơn bạn đã đánh giá hữu ích!' : 'Cảm ơn phản hồi đóng góp!');
    } catch {
      alert('Không thể gửi đánh giá lúc này.');
    }
  };

  // Bắt đầu yêu cầu Live Chat gặp cán bộ tư vấn
  const xu_ly_bat_dau_live_chat = async () => {
    if (dang_tao_live_chat) return;
    setDangTaoLiveChat(true);
    setLoiLiveChat(null);
    try {
      const lich_su_ai = danh_sach_tin_nhan
        .filter((m) => m.ma_tin_nhan !== 'chao_mung')
        .slice(-6)
        .map((m) => ({ vai_tro: m.vai_tro, noi_dung: m.noi_dung }));

      const la_uuid =
        typeof khoa_phien === 'string' &&
        /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(khoa_phien);

      const res = await dich_vu_api.taoPhienLiveChat({
        ten_nguoi_yeu_cau: ten_nguoi_dung || 'Sinh viên / Khách UTT',
        doi_tuong,
        chu_de_ho_tro: 'Yêu cầu hỗ trợ trực tiếp từ chatbot UTT',
        phien_hoi_thoai_id: la_uuid ? khoa_phien : null,
        lich_su_ai,
      });

      localStorage.setItem(
        KHOA_LUU_LIVE_CHAT,
        JSON.stringify({ ma_phien: res.phien.ma_phien_ho_tro, session_token: res.session_token })
      );
      setPhienLiveChat(res.phien);
      setSessionTokenLiveChat(res.session_token);
      setTicketLiveChat(res.ticket || null);
      setTrangThaiCanBo({
        so_can_bo_online: res.so_can_bo_online,
        co_can_bo_truc_tuyen: res.co_can_bo_truc_tuyen,
        thong_bao: res.co_can_bo_truc_tuyen
          ? `Có ${res.so_can_bo_online} cán bộ đang trực tuyến`
          : 'Hiện chưa có cán bộ trực tuyến',
      });

      const chi_tiet = await dich_vu_api.layChiTietPhienLiveChat(res.phien.ma_phien_ho_tro, {
        sessionToken: res.session_token,
      });
      setTinNhanLiveChat(chi_tiet.tin_nhan);
      setCheDoLiveChat(true);
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      setLoiLiveChat(
        typeof detail === 'string'
          ? detail
          : 'Không thể kết nối tới bộ phận cán bộ tư vấn lúc này.'
      );
    } finally {
      setDangTaoLiveChat(false);
    }
  };

  // Kết thúc phiên Live Chat
  const xu_ly_ket_thuc_live_chat = async () => {
    if (!phien_live_chat || !session_token_live_chat) return;
    try {
      const res = await dich_vu_api.dongPhienLiveChat(phien_live_chat.ma_phien_ho_tro, {
        sessionToken: session_token_live_chat,
      });
      setPhienLiveChat(res.phien);
    } catch {
      setLoiLiveChat('Không thể đóng phiên lúc này.');
    }
  };

  // Quay lại chế độ Trợ lý AI UTT (xóa phiên đã kết thúc khỏi localStorage để bắt đầu lại sạch sẽ)
  const xu_ly_quay_lai_ai_chat = () => {
    if (phien_live_chat?.trang_thai === 'DA_KET_THUC') {
      localStorage.removeItem(KHOA_LUU_LIVE_CHAT);
      setPhienLiveChat(null);
      setSessionTokenLiveChat('');
      setTinNhanLiveChat([]);
      setTicketLiveChat(null);
    }
    setCheDoLiveChat(false);
    setLoiLiveChat(null);
  };

  const thong_tin_hien_tai = DANH_MUC_DOI_TUONG.find((d) => d.ma === doi_tuong) || DANH_MUC_DOI_TUONG[2];
  const IconHienTai = thong_tin_hien_tai.icon;
  const la_tuyen_sinh = la_vai_tro_tuyen_sinh(doi_tuong);
  const ts = useTuyenSinh(la_tuyen_sinh && !che_do_live_chat);
  const [view, setView] = useState<'welcome' | 'chat' | 'wizard' | 'lookup'>(
    la_vai_tro_tuyen_sinh(doi_tuong_hien_tai) ? 'welcome' : 'chat'
  );
  const [lookupCode, setLookupCode] = useState<string>('');
  useEffect(() => {
    if (!la_tuyen_sinh || che_do_live_chat) setView('chat');
  }, [la_tuyen_sinh, che_do_live_chat]);
  const chat = () => setView('chat');
  const wizard = () => setView('wizard');
  const openLookup = (code?: string) => {
    if (typeof code === 'string') setLookupCode(code);
    setView('lookup');
  };

  return (
    <>
    <React.Suspense fallback={<p className="m-auto text-sm">Đang tải…</p>}>
    {ts === undefined && view === 'welcome' && <p className="m-auto text-sm">Đang tải…</p>}
    {ts && view === 'welcome' && <ChaoTuyenSinh chat={chat} start={wizard} lookup={() => openLookup('')}/>}
    {ts && view === 'lookup' && (
      <div className="ts-host">
        <TraCuuHoSo
          config={ts}
          initialCode={lookupCode}
          initialPhone={lienHe?.so_dien_thoai || ''}
          back={chat}
          onLiveChat={() => {
            chat();
            void xu_ly_bat_dau_live_chat();
          }}
        />
      </div>
    )}
    {ts && <div className={view === 'wizard' ? 'ts-host' : 'hidden'}>
      <XetTuyenThu config={ts} info={lienHe} session={khoa_phien} back={chat} waiting={dang_tai}
        onLookup={c => openLookup(c)}
        ask={q => { chat(); void xu_ly_gui_cau_hoi(q); }}/>
    </div>}
    </React.Suspense>
    <div style={ts !== null && view !== 'chat' ? {display:'none'} : undefined} className="flex-1 flex flex-col justify-between overflow-hidden bg-[#FFF8F1] select-none text-xs">
      
      {/* THANH ĐIỀU HƯỚNG PHỤ & BỘ CHỌN ĐỐI TƯỢNG CÁ NHÂN HÓA TRỰC TIẾP (Mục VII) */}
      <div className="px-3.5 py-2 bg-white/95 border-b border-[#E2E8F0] flex items-center justify-between text-[11px] shrink-0 relative z-20">
        {onQuayLaiBieuMau ? (
          <button
            onClick={onQuayLaiBieuMau}
            className="inline-flex items-center gap-1 text-[#102A50] hover:text-[#F56600] font-medium transition-colors cursor-pointer"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Đổi thông tin</span>
          </button>
        ) : (
          <span className="font-semibold text-[#102A50]">UTT AI Assistant</span>
        )}

        {/* Nút chuyển đổi đối tượng người dùng linh hoạt */}
        <div className="relative">
          <button
            onClick={() => setMoMenuDoiTuong(!mo_menu_doi_tuong)}
            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-orange-50 border border-orange-200 text-[#F56600] hover:bg-orange-100 font-medium transition-colors cursor-pointer shadow-2xs"
            title="Nhấn để đổi nhóm đối tượng tư vấn"
          >
            <IconHienTai className="w-3.5 h-3.5" />
            <span className="font-bold">{thong_tin_hien_tai.ten}</span>
            <ChevronDown className="w-3 h-3" />
          </button>

          {/* Dropdown danh sách 7 nhóm đối tượng */}
          {mo_menu_doi_tuong && (
            <div className="absolute right-0 mt-1.5 w-48 bg-white rounded-xl shadow-lg border border-[#E2E8F0] py-1.5 z-30 animate-in fade-in zoom-in-95 duration-100">
              <div className="px-3 py-1 text-[10px] font-bold text-slate-400 uppercase tracking-wider border-b border-slate-100">
                Chọn vai trò tư vấn:
              </div>
              {DANH_MUC_DOI_TUONG.map((dt) => {
                const Icon = dt.icon;
                const dang_chon = dt.ma === doi_tuong;
                return (
                  <button
                    key={dt.ma}
                    onClick={() => xu_ly_chuyen_doi_tuong(dt.ma)}
                    className={`w-full px-3 py-1.5 text-left flex items-center gap-2 hover:bg-orange-50 transition-colors cursor-pointer text-xs ${
                      dang_chon ? 'text-[#F56600] font-bold bg-orange-50/60' : 'text-slate-700'
                    }`}
                  >
                    <Icon className="w-3.5 h-3.5" />
                    <span>{dt.ten}</span>
                    {dang_chon && <Check className="w-3 h-3 ml-auto text-[#F56600]" />}
                  </button>
                );
              })}
            </div>
          )}
        </div>
      </div>

      {/* THANH TRẠNG THÁI LIVE CHAT HOẶC NÚT GẶP CÁN BỘ TƯ VẤN */}
      {che_do_live_chat && phien_live_chat ? (
        <div className="px-3.5 py-2 bg-[#102A50] text-white flex items-center justify-between gap-2 shrink-0">
          <div className="min-w-0">
            <div className="flex items-center gap-1.5">
              <span
                className={`w-2 h-2 rounded-full shrink-0 ${
                  phien_live_chat.trang_thai === 'DANG_TU_VAN'
                    ? 'bg-emerald-400 animate-pulse'
                    : phien_live_chat.trang_thai === 'CHO_TIEP_NHAN'
                    ? 'bg-amber-400 animate-pulse'
                    : 'bg-slate-400'
                }`}
              />
              <span className="font-bold text-[11px] truncate">
                {phien_live_chat.trang_thai === 'CHO_TIEP_NHAN' && 'Đang chờ cán bộ tiếp nhận'}
                {phien_live_chat.trang_thai === 'DANG_TU_VAN' &&
                  `Đang tư vấn trực tiếp${phien_live_chat.ten_can_bo_phu_trach ? ` • ${phien_live_chat.ten_can_bo_phu_trach}` : ''}`}
                {phien_live_chat.trang_thai === 'DA_KET_THUC' && 'Cuộc trò chuyện đã kết thúc'}
              </span>
              {ws_ket_noi ? (
                <span title="Kết nối thời gian thực đang bật">
                  <Wifi className="w-3 h-3 text-emerald-300 shrink-0" />
                </span>
              ) : (
                <span title="Đang dùng đồng bộ dự phòng">
                  <WifiOff className="w-3 h-3 text-amber-300 shrink-0" />
                </span>
              )}
            </div>
            <div className="flex items-center gap-2 text-[10px] text-slate-300 mt-0.5">
              {ticket_live_chat && (
                <span className="inline-flex items-center gap-1 text-orange-200 font-medium">
                  <Ticket className="w-2.5 h-2.5" />
                  {ticket_live_chat.ma_ticket_hien_thi}
                </span>
              )}
              {phien_live_chat.trang_thai === 'CHO_TIEP_NHAN' &&
                trang_thai_can_bo &&
                !trang_thai_can_bo.co_can_bo_truc_tuyen && (
                  <span className="text-amber-200 truncate">
                    Hiện chưa có cán bộ trực tuyến (đã tạo ticket)
                  </span>
                )}
            </div>
          </div>

          <div className="flex items-center gap-1.5 shrink-0">
            {phien_live_chat.trang_thai !== 'DA_KET_THUC' ? (
              <button
                type="button"
                onClick={xu_ly_ket_thuc_live_chat}
                className="inline-flex items-center gap-1 px-2 py-1 rounded-lg bg-rose-500/90 hover:bg-rose-600 text-white text-[10px] font-semibold transition-colors cursor-pointer"
                title="Kết thúc phiên tư vấn"
              >
                <PhoneOff className="w-3 h-3" />
                <span>Kết thúc</span>
              </button>
            ) : (
              <button
                type="button"
                onClick={xu_ly_quay_lai_ai_chat}
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-[#F56600] hover:bg-[#E05C00] text-white text-[10px] font-semibold transition-colors cursor-pointer"
              >
                <Bot className="w-3 h-3" />
                <span>Quay lại AI Chat</span>
              </button>
            )}
          </div>
        </div>
      ) : (
        <div className="px-3.5 py-1.5 bg-orange-50/80 border-b border-orange-100 flex items-center justify-between gap-2 shrink-0">
          <div className="flex items-center gap-1.5 text-[10.5px] text-slate-600 min-w-0">
            <span
              className={`w-2 h-2 rounded-full shrink-0 ${
                trang_thai_can_bo?.co_can_bo_truc_tuyen ? 'bg-emerald-500' : 'bg-slate-400'
              }`}
            />
            <span className="truncate">
              {trang_thai_can_bo?.co_can_bo_truc_tuyen
                ? `${trang_thai_can_bo.so_can_bo_online} cán bộ UTT đang trực tuyến`
                : 'Cần hỗ trợ hồ sơ hoặc tình huống đặc biệt?'}
            </span>
          </div>
          <button
            type="button"
            onClick={xu_ly_bat_dau_live_chat}
            disabled={dang_tao_live_chat}
            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-[#102A50] hover:bg-[#1A3B6E] disabled:opacity-60 text-white text-[10.5px] font-semibold transition-colors cursor-pointer shrink-0 shadow-2xs"
          >
            {dang_tao_live_chat ? (
              <Loader2 className="w-3 h-3 animate-spin" />
            ) : (
              <Headset className="w-3 h-3" />
            )}
            <span>Gặp cán bộ tư vấn</span>
          </button>
        </div>
      )}

      {loi_live_chat && (
        <div className="px-3.5 py-1.5 bg-rose-50 border-b border-rose-200 text-rose-700 text-[11px] flex items-center justify-between gap-2">
          <span>{loi_live_chat}</span>
          <button
            type="button"
            onClick={() => setLoiLiveChat(null)}
            className="font-bold hover:underline cursor-pointer"
          >
            Đóng
          </button>
        </div>
      )}

      {/* 1. KHU VỰC DANH SÁCH TIN NHẮN (Cuộn mượt) */}
      {ts && (
        <div className="ts-strip-bar">
          <button type="button" className="ts-strip" onClick={wizard}>
            <GraduationCap size={15}/> Xét tuyển thử
          </button>
          <button type="button" className="ts-strip" onClick={() => openLookup('')}>
            <Search size={14}/> Tra cứu hồ sơ
          </button>
        </div>
      )}
      <div className="flex-1 overflow-y-auto p-4 space-y-3.5">
        {che_do_live_chat ? (
          <>
            {tin_nhan_live_chat.map((msg) => {
              if (msg.nguoi_gui_loai === 'HE_THONG') {
                return (
                  <div key={msg.ma_tin_nhan} className="flex justify-center">
                    <div className="px-3 py-1 rounded-full bg-slate-200/80 text-slate-700 text-[10.5px] font-medium text-center max-w-[90%]">
                      {msg.noi_dung}
                    </div>
                  </div>
                );
              }

              const la_nguoi_dung = msg.nguoi_gui_loai === 'NGUOI_DUNG';
              const la_can_bo = msg.nguoi_gui_loai === 'CAN_BO';

              return (
                <div
                  key={msg.ma_tin_nhan}
                  className={`flex items-start gap-2.5 ${la_nguoi_dung ? 'justify-end' : 'justify-start'}`}
                >
                  {!la_nguoi_dung && (
                    <div
                      className={`w-7 h-7 rounded-full flex items-center justify-center text-white shadow-xs shrink-0 mt-0.5 ${
                        la_can_bo ? 'bg-[#102A50]' : 'bg-[#F56600]'
                      }`}
                    >
                      {la_can_bo ? (
                        <UserCheck className="w-3.5 h-3.5" />
                      ) : (
                        <Bot className="w-3.5 h-3.5" />
                      )}
                    </div>
                  )}

                  <div
                    className={`max-w-[85%] rounded-2xl p-3 text-xs leading-relaxed shadow-xs text-left ${
                      la_nguoi_dung
                        ? 'bg-[#F56600] text-white rounded-tr-xs'
                        : la_can_bo
                        ? 'bg-white text-[#102A50] border-2 border-[#102A50]/20 rounded-tl-xs'
                        : 'bg-slate-100 text-slate-700 border border-slate-200 rounded-tl-xs'
                    }`}
                  >
                    {!la_nguoi_dung && (
                      <div className="text-[10px] font-bold uppercase tracking-wider mb-1 text-[#102A50]/70">
                        {la_can_bo
                          ? msg.ten_nguoi_gui || 'Cán bộ tư vấn UTT'
                          : 'UTT AI Assistant (Lịch sử trước chuyển tiếp)'}
                      </div>
                    )}
                    <p className="whitespace-pre-line">{msg.noi_dung}</p>
                    <div
                      className={`text-[9.5px] mt-1 ${
                        la_nguoi_dung ? 'text-orange-100 text-right' : 'text-slate-400'
                      }`}
                    >
                      {new Date(msg.thoi_gian_gui).toLocaleTimeString('vi-VN', {
                        hour: '2-digit',
                        minute: '2-digit',
                      })}
                    </div>
                  </div>
                </div>
              );
            })}
          </>
        ) : (
          danh_sach_tin_nhan.map((msg) => {
          const la_tro_ly = msg.vai_tro === 'tro_ly';
          const la_tra_cuu_ho_so = msg.nguon_sinh_tra_loi === 'TRA_CUU_HO_SO';
          const la_tu_van_tuyen_sinh = msg.nguon_sinh_tra_loi === 'TU_VAN_TUYEN_SINH';
          const la_thieu_can_cu =
            msg.co_trang_thai === 'THIEU_CAN_CU' && !la_tra_cuu_ho_so && !la_tu_van_tuyen_sinh;
          const la_loi_dich_vu = msg.co_trang_thai === 'LOI_DICH_VU';

          return (
            <div
              key={msg.ma_tin_nhan}
              className={`flex items-start gap-2.5 ${la_tro_ly ? 'justify-start' : 'justify-end'}`}
            >
              {la_tro_ly && (
                <div className="w-7 h-7 rounded-full bg-[#F56600] flex items-center justify-center p-1 text-white shadow-xs shrink-0 mt-0.5">
                  <BieuTuongCauUTT className="w-4 h-4 text-white" mau_sac="#FFFFFF" />
                </div>
              )}

              <div
                className={`max-w-[85%] rounded-2xl p-3 text-xs leading-relaxed transition-all shadow-xs text-left select-text ${
                  la_tro_ly
                    ? 'bg-white text-[#102A50] border border-[#E2E8F0] rounded-tl-xs'
                    : 'bg-[#F56600] text-white rounded-tr-xs'
                }`}
              >
                {/* Cảnh báo LOI_DICH_VU */}
                {la_loi_dich_vu && (
                  <div className="mb-2 p-2 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-[11px] font-medium flex items-center gap-1.5">
                    <AlertTriangle className="w-3.5 h-3.5 text-rose-600 shrink-0" />
                    <span>Không thể kết nối máy chủ hoặc quá thời gian xử lý.</span>
                  </div>
                )}

                {/* Cảnh báo THIEU_CAN_CU */}
                {la_thieu_can_cu && (
                  <div className="mb-2 p-2 rounded-lg bg-amber-50 border border-amber-200 text-amber-800 text-[11px] font-medium flex items-center gap-1.5">
                    <AlertTriangle className="w-3.5 h-3.5 text-amber-600 shrink-0" />
                    <span>Chưa có căn cứ xác minh chính thức trong cơ sở dữ liệu.</span>
                  </div>
                )}

                {/* Nội dung câu trả lời (hỗ trợ Markdown sạch) */}
                {la_tro_ly && msg.chat_nguon_gon ? (
                  <>
                    <TraLoiGon text={msg.noi_dung} />
                    {msg.thong_tin_xac_nhan_can_bo && <NguonCanBo info={msg.thong_tin_xac_nhan_can_bo} phien={msg.khoa_phien} />}
                  </>
                ) : la_tro_ly && msg.loai_nguon_tra_loi === 'CAN_BO_XAC_NHAN' && msg.thong_tin_xac_nhan_can_bo ? (
                  <>
                    <p className="whitespace-pre-line break-words">{msg.noi_dung}</p>
                    <NguonCanBo info={msg.thong_tin_xac_nhan_can_bo} phien={msg.khoa_phien} />
                  </>
                ) : la_tro_ly ? (
                  <div className="space-y-1.5 break-words [&_strong]:font-bold [&_em]:italic [&_ul]:list-disc [&_ul]:pl-4 [&_ol]:list-decimal [&_ol]:pl-4 [&_p]:leading-relaxed">
                    <ReactMarkdown>{msg.noi_dung}</ReactMarkdown>
                  </div>
                ) : (
                  <p className="whitespace-pre-line break-words">{msg.noi_dung}</p>
                )}

                {/* Nút mở nhanh Live Chat khi thiếu căn cứ hoặc tư vấn tuyển sinh mềm */}
                {(la_thieu_can_cu || la_tu_van_tuyen_sinh) && (
                  <div className="mt-2.5 flex flex-wrap items-center gap-2">
                    <button
                      type="button"
                      onClick={xu_ly_bat_dau_live_chat}
                      disabled={dang_tao_live_chat}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#102A50] hover:bg-[#1A3B6E] disabled:opacity-60 text-white text-[11px] font-semibold transition-colors cursor-pointer"
                    >
                      {dang_tao_live_chat ? (
                        <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      ) : (
                        <Headset className="w-3.5 h-3.5" />
                      )}
                      <span>Liên hệ Cán bộ tư vấn (Live Chat)</span>
                    </button>
                  </div>
                )}

                {/* Nút mở nhanh màn hình Tra cứu hồ sơ sau khi nhắn mã HS-UTT-... */}
                {la_tra_cuu_ho_so && ts && (
                  <div className="mt-2.5">
                    <button
                      type="button"
                      onClick={() => {
                        const m = msg.noi_dung.match(/\bHS-UTT-\d{4}-[A-Z0-9]{4,8}\b/i);
                        openLookup(m ? m[0].toUpperCase() : '');
                      }}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-orange-50 hover:bg-orange-100 border border-orange-200 text-[#C2410C] text-[11px] font-semibold transition-colors cursor-pointer"
                    >
                      <Search className="w-3.5 h-3.5" />
                      <span>Tra cứu hồ sơ (nhập SĐT xem điểm)</span>
                    </button>
                  </div>
                )}

                {/* Danh sách nguồn trích dẫn nếu có */}
                {la_tro_ly && !msg.chat_nguon_gon && msg.loai_nguon_tra_loi !== 'CAN_BO_XAC_NHAN' && msg.danh_sach_trich_dan && msg.danh_sach_trich_dan.length > 0 && (
                  <div className="min-w-0 [overflow-wrap:anywhere]">
                    {msg.phien_ban_d8_id && msg.sha256_d8 && msg.danh_sach_trich_dan.every(t => t.da_xac_minh_tep_goc && t.ma_doan) &&
                      <details className="mt-2 text-xs text-emerald-800">
                        <summary className="cursor-pointer font-semibold">PDF gốc D8 đã xác minh</summary>
                        <div className="mt-1 font-mono break-all">SHA-256 · {msg.sha256_d8}</div>
                      </details>}
                    <DanhSachNguonTrichDan danh_sach_trich_dan={msg.danh_sach_trich_dan} />
                  </div>
                )}

                {/* Thanh công cụ phụ (Sao chép, Like/Dislike) cho tin nhắn AI */}
                {la_tro_ly && msg.ma_tin_nhan !== 'chao_mung' && (
                  <div className="mt-2 pt-2 border-t border-[#E2E8F0] flex items-center justify-between text-[10.5px] text-slate-500">
                    <button
                      onClick={() => sao_chep_tin_nhan(msg.ma_tin_nhan, msg.noi_dung)}
                      className="flex items-center gap-1 hover:text-[#F56600] transition-colors cursor-pointer"
                    >
                      {da_sao_chep === msg.ma_tin_nhan ? (
                        <>
                          <Check className="w-3 h-3 text-emerald-600" />
                          <span className="text-emerald-600 font-bold">Đã chép</span>
                        </>
                      ) : (
                        <>
                          <Copy className="w-3 h-3" />
                          <span>Sao chép</span>
                        </>
                      )}
                    </button>

                    <div className="flex items-center gap-2">
                      <button
                        onClick={() => danh_gia(msg.ma_tin_nhan, true)}
                        className="p-1 rounded hover:bg-slate-100 text-slate-500 hover:text-emerald-600 transition-colors cursor-pointer"
                        title="Hữu ích"
                      >
                        <ThumbsUp className="w-3 h-3" />
                      </button>
                      <button
                        onClick={() => danh_gia(msg.ma_tin_nhan, false)}
                        className="p-1 rounded hover:bg-slate-100 text-slate-500 hover:text-rose-600 transition-colors cursor-pointer"
                        title="Chưa đúng"
                      >
                        <ThumbsDown className="w-3 h-3" />
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </div>
          );
        })
        )}

        {/* Trạng thái đang tải */}
        {dang_tai && !che_do_live_chat && (
          <div className="flex items-center gap-2 text-slate-500 text-xs italic p-2">
            <Loader2 className="w-4 h-4 animate-spin text-[#F56600]" />
            <span>Trợ lý AI đang tra cứu quy chế & cá nhân hóa câu trả lời...</span>
          </div>
        )}

        {/* 6 CÂU HỎI GỢI Ý RIÊNG CHO TỪNG NHÓM ĐỐI TƯỢNG (Mục II & Mục VII) */}
        {!che_do_live_chat && danh_sach_tin_nhan.length <= 2 && (
          <div className="space-y-2 pt-1 text-left">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold text-[#102A50] uppercase tracking-wider">
                Gợi ý cho {thong_tin_hien_tai.ten}:
              </span>
              <span className="text-[10px] text-slate-400">Nhấn để hỏi AI ngay</span>
            </div>
            <div className="grid grid-cols-2 gap-2">
              {danh_sach_goi_y.map((item, idx) => {
                const Icon = item.icon;
                return (
                  <button
                    key={idx}
                    onClick={() => xu_ly_gui_cau_hoi(item.cau_hoi)}
                    className="p-2 rounded-xl border border-[#E2E8F0] bg-white hover:border-[#F56600] text-[#102A50] hover:text-[#F56600] text-[11px] font-medium flex items-center gap-2 transition-colors shadow-2xs group cursor-pointer text-left"
                  >
                    <div className="w-5 h-5 rounded-md bg-orange-50 text-[#F56600] flex items-center justify-center shrink-0">
                      <Icon className="w-3 h-3" />
                    </div>
                    <span className="line-clamp-1">{item.ten}</span>
                  </button>
                );
              })}
            </div>
          </div>
        )}

        <div ref={phan_cuoi_ref} />
      </div>

      {/* 2. Ô NHẬP TIN NHẮN DÁN CỐ ĐỊNH Ở ĐÁY */}
      <div className="p-3 bg-white border-t border-[#E2E8F0] shrink-0 sticky bottom-0">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            xu_ly_gui_cau_hoi();
          }}
          className="flex items-center gap-2"
        >
          <input
            ref={o_nhap_ref}
            type="text"
            value={noi_dung_nhap}
            onChange={(e) => setNoiDungNhap(e.target.value)}
            placeholder={
              che_do_live_chat
                ? phien_live_chat?.trang_thai === 'DA_KET_THUC'
                  ? 'Cuộc trò chuyện đã kết thúc. Không thể gửi thêm tin nhắn.'
                  : 'Nhập tin nhắn gửi tới cán bộ tư vấn UTT...'
                : `Hỏi đáp với vai trò ${thong_tin_hien_tai.ten}...`
            }
            disabled={
              dang_tai ||
              dang_gui_live_chat ||
              (che_do_live_chat && phien_live_chat?.trang_thai === 'DA_KET_THUC')
            }
            className="flex-1 px-4 py-2 text-xs bg-[#F8FAFC] text-[#102A50] border border-[#E2E8F0] rounded-full focus:outline-none focus:border-[#F56600] focus:bg-white transition-colors placeholder:text-slate-400 disabled:bg-slate-100 disabled:cursor-not-allowed"
          />

          <button
            type="submit"
            disabled={
              !noi_dung_nhap.trim() ||
              dang_tai ||
              dang_gui_live_chat ||
              (che_do_live_chat && phien_live_chat?.trang_thai === 'DA_KET_THUC')
            }
            className="w-9 h-9 rounded-full bg-[#F56600] hover:bg-[#E05C00] disabled:opacity-40 disabled:cursor-not-allowed text-white flex items-center justify-center shadow-xs transition-colors active:scale-95 cursor-pointer shrink-0"
            title={che_do_live_chat ? 'Gửi tin nhắn' : 'Gửi câu hỏi'}
            aria-label={che_do_live_chat ? 'Gửi tin nhắn' : 'Gửi câu hỏi'}
          >
            <Send className="w-4 h-4 stroke-[2.2] -rotate-45" />
          </button>
        </form>
      </div>
    </div>
    </>
  );
};
