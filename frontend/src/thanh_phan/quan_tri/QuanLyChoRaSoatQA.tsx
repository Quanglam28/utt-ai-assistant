import { useEffect, useState } from 'react';
import { dich_vu_api, qaApi } from '../../dich_vu/dich_vu_api';
import type { ChiTietQA, DongQA, LichSuQA, NoiDungQA, ThongKeQA } from '../../kieu_du_lieu/mo_hinh';
import { Soan, input, btn, main, loi, khoaHopLe } from './SoanDeXuat';

type Row = DongQA & {cua_toi: boolean};
type Props = {quyen: ThongKeQA; refresh: ()=>void; rev: number; admin: boolean};
const tabs = ['Chờ rà soát','Đã xuất bản (Hiệu lực)','Lịch sử duyệt'];
const names = {
  CHO_RA_SOAT:'Chờ rà soát', YEU_CAU_CHINH_SUA:'Cần chỉnh sửa', DA_XUAT_BAN:'Đã xuất bản',
  TU_CHOI:'Từ chối', HET_HAN:'Hết hạn', DA_THU_HOI:'Đã thu hồi'
};
const actions: Record<string,string> = {
  DE_XUAT:'Tạo đề xuất', CHINH_SUA:'Sửa nội dung', GUI_LAI:'Gửi lại', YEU_CAU_SUA:'Yêu cầu sửa',
  DUYET_XUAT_BAN:'Duyệt xuất bản', TU_CHOI:'Từ chối', THU_HOI:'Thu hồi', TU_DONG_HET_HAN:'Tự động hết hạn',
  SINH_VIEN_BAO_SAI:'Sinh viên báo sai'
};
const checklist = ['Đã xóa thông tin cá nhân','Đã kiểm tra căn cứ','Đã chọn phạm vi và hạn dùng'];
const loai = {HUONG_DAN_NGHIEP_VU: 'Hướng dẫn nghiệp vụ', QUY_CHE: 'Quy chế'};
const ngay = new Intl.DateTimeFormat('vi-VN', {day:'2-digit',month:'2-digit',year:'numeric'});
const gio = new Intl.DateTimeFormat('vi-VN', {hour:'2-digit',minute:'2-digit'});

// Danh sách rút gọn không có các trường thời gian và mã tác giả của phiếu chi tiết.
function thongTin(d: ChiTietQA) {
  function date(value: unknown) {
    if (typeof value !== 'string') return;
    const time = new Date(value);
    if (Number.isFinite(time.getTime())) return time;
  }
  const created = date('thoi_gian_tao' in d && d.thoi_gian_tao);
  const updated = date('thoi_gian_cap_nhat' in d && d.thoi_gian_cap_nhat);
  const published = date('thoi_diem_xuat_ban' in d && d.thoi_diem_xuat_ban);
  const author = 'nguoi_de_xuat_id' in d && typeof d.nguoi_de_xuat_id === 'string' ? d.nguoi_de_xuat_id : '';
  return {created, updated, published, author};
}

function ThongTinPhieu({d, mine, compact=false}: {d: ChiTietQA; mine: boolean; compact?: boolean}) {
  const {created, updated, author} = thongTin(d);
  const changed = updated && (!created || updated.getTime() !== created.getTime());
  const stamp = (time: Date) => gio.format(time) + ' · ' + ngay.format(time);
  return <span className="flex flex-wrap gap-x-3 gap-y-1 text-xs font-normal text-slate-600">
    {(mine || author) && <span title={author || undefined}>Người đề xuất · {mine ? 'Bạn' : author.slice(0,8)}</span>}
    {created && !(compact && changed) && <span>Tạo lúc {stamp(created)}</span>}
    {changed && <span>Cập nhật {stamp(updated)}</span>}
  </span>;
}

function NguCanh({d}: {d: ChiTietQA}) {
  const [open, toggle] = useState(false);
  const [pair, setPair] = useState<{hoi: string; dap: string} | null>();
  useEffect(() => {
    if (!open) return;
    let active = true;
    dich_vu_api.layChiTietPhienLiveChat(d.phien_ho_tro_id, {}).then(({tin_nhan}) => {
      const find = (id: string, role: string) => tin_nhan.find(t => t.phien_ho_tro_id === d.phien_ho_tro_id &&
        t.ma_tin_nhan === id && t.nguoi_gui_loai === role)?.noi_dung;
      const hoi = find(d.tin_nhan_hoi_id, 'NGUOI_DUNG');
      const dap = find(d.tin_nhan_tra_loi_id, 'CAN_BO');
      if (active) setPair(hoi && dap ? {hoi, dap} : null);
    }).catch(() => { if (active) setPair(null); });
    return () => {active = false;};
  }, [open, d.phien_ho_tro_id, d.tin_nhan_hoi_id, d.tin_nhan_tra_loi_id]);
  return <details className="rounded-lg bg-slate-50 p-3 text-sm"
    onToggle={e => {toggle(e.currentTarget.open); if (!e.currentTarget.open) setPair(undefined);}}>
    <summary className="cursor-pointer font-semibold">Xem câu hỏi và trả lời gốc từ Live Chat</summary>
    {open && (pair ? <div className="mt-2 space-y-2 whitespace-pre-wrap break-words">
      <p><b>Người hỏi · </b>{pair.hoi}</p>
      <p><b>Cán bộ · </b>{pair.dap}</p>
    </div> : <p className="mt-2">{pair === null ? 'Không xem được cặp tin nhắn gốc.' : 'Đang tải tin nhắn…'}</p>)}
  </details>;
}

function fields(d: ChiTietQA): NoiDungQA {
  const {cau_hoi_chuan, cau_tra_loi_chuan, loai_kien_thuc, doi_tuong, pham_vi_ap_dung, ngay_het_han, doan_ids} = d;
  return {cau_hoi_chuan, cau_tra_loi_chuan, loai_kien_thuc, doi_tuong, pham_vi_ap_dung, ngay_het_han, doan_ids};
}

function BienTap({d, mine, rows, quyen, done, admin}: {
  d: ChiTietQA; mine: boolean; rows: Row[]; quyen: ThongKeQA; done: (msg: string, publishedId?: string)=>void; admin: boolean
}) {
  const [v, set] = useState(fields(d));
  const [checks, tick] = useState(checklist.map(()=>false));
  const [reason, explain] = useState('');
  const [replace, choose] = useState('');
  const [busy, wait] = useState(false);
  const [error, fail] = useState('');
  const id = d.ma_de_xuat, ver = d.phien_ban;
  const review = quyen.duyet && !mine && !quyen.dong_bang;
  const pending = d.trang_thai === 'CHO_RA_SOAT';
  const revise = d.trang_thai === 'YEU_CAU_CHINH_SUA';
  const published = d.trang_thai === 'DA_XUAT_BAN';
  const publication = published ? thongTin(d).published : new Date();
  const {khoa, he} = v.pham_vi_ap_dung;
  const heHoc: Record<string,string> = {CHINH_QUY:'Chính quy', TU_XA:'Từ xa', VUA_LAM_VUA_HOC:'Vừa làm vừa học'};
  const edit = (pending || revise) && (review || (mine && quyen.tao));
  const dirty = JSON.stringify(v) !== JSON.stringify(fields(d));
  const late = v.ngay_het_han ? Date.parse(v.ngay_het_han)<=Date.now() : v.loai_kien_thuc==='HUONG_DAN_NGHIEP_VU';
  const missing = v.loai_kien_thuc==='QUY_CHE' && !v.doan_ids.length;
  async function run(action: ()=>Promise<unknown>, msg: string, publishedId?: string) {
    wait(true); fail('');
    try { await action(); done(msg, publishedId); }
    catch(e) { fail(loi(e)); wait(false); }
  }
  function decision(op: 'yeu-cau-sua'|'tu-choi'|'thu-hoi', label: string) {
    return <button className={btn} disabled={!reason.trim() || dirty}
      onClick={()=>run(()=>qaApi.xuLy(id, op, ver, reason), 'Đã ghi nhận quyết định.')}>{label}</button>;
  }
  return <fieldset disabled={busy} className="min-w-0 space-y-4">
    <div className="space-y-2 border-b border-slate-200 pb-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <b>{names[d.trang_thai]} · Bản {ver}</b>
        <span className="rounded-md bg-blue-50 px-2 py-1 text-xs font-semibold">{loai[v.loai_kien_thuc]}</span>
      </div>
      {published ? <span className="text-xs">{d.so_lan_su_dung} lượt dùng · {d.so_lan_bao_sai} báo sai</span> :
        <ThongTinPhieu d={d} mine={mine}/>}
    </div>
    {!published && (mine || admin) && d.phien_ho_tro_id && d.tin_nhan_hoi_id && d.tin_nhan_tra_loi_id &&
      <NguCanh d={d}/>}
    {d.ly_do_xu_ly && <p className="bg-slate-50 p-3 break-words">{d.ly_do_xu_ly}</p>}
    {d.canh_bao_pii.length>0 && <p role="alert" className="bg-red-50 text-red-800 p-3 rounded-lg">
      Bản đã lưu còn thông tin cá nhân ({d.canh_bao_pii.join(', ')}). Xóa và lưu lại để kiểm tra.</p>}
    <Soan v={v} set={value=>{set(value);tick(checklist.map(()=>false));}} locked={!edit}/>
    {edit && <div className="flex flex-wrap gap-2 items-center">
      <button className={main} disabled={!dirty || !khoaHopLe(khoa)} onClick={()=>run(()=>qaApi.sua(id, v, ver), 'Đã lưu và kiểm tra lại nội dung.')}>Lưu chỉnh sửa</button>
      {dirty && <span className="text-amber-800">Cần lưu trước khi xử lý.</span>}
      {mine && revise && <button className={btn} disabled={dirty} onClick={()=>run(()=>qaApi.guiLai(id, ver), 'Đã gửi lại.')}>Gửi lại</button>}
    </div>}
    {d.nguon.map((src,i)=><details key={i} className="bg-slate-50 p-2 rounded-lg">
      <summary className="cursor-pointer">Nguồn {i+1} · {src ? [src.so_hieu,src.dieu_khoan,'tr. '+src.so_trang].join(' · ') : 'Không còn hợp lệ'}</summary>
      <p className="mt-2 whitespace-pre-line">{src?.noi_dung}</p>
    </details>)}
    {pending && <section className="space-y-2 border-t border-slate-200 pt-3">
      <b>Câu hỏi gần giống với bản đã lưu</b>
      {d.trung_lap.length===0 && <p>Chưa có câu để đối chiếu.</p>}
      {d.trung_lap.map(t=><p key={t.id} className="text-xs break-words"><b>{t.diem}% · {t.loai==='QA'?'Kho chính':'Cán bộ'}</b> · {t.q}</p>)}
    </section>}
    <section className="bg-slate-100 p-4 rounded-2xl space-y-2">
      <b className="text-xs text-slate-500">Xem trước trong khung chat</b>
      <p className="ml-auto w-fit max-w-[90%] bg-[#102A50] text-white p-3 rounded-2xl break-words">{v.cau_hoi_chuan}</p>
      <p className="w-fit max-w-[90%] bg-white p-3 rounded-2xl whitespace-pre-line break-words">{v.cau_tra_loi_chuan}</p>
      <p className="rounded-lg border-l-4 border-teal-600 bg-teal-50 p-3 text-xs leading-relaxed text-teal-950">
        Theo phản hồi đã xác nhận của Cán bộ{publication && ' ngày ' + ngay.format(publication)}
        {v.ngay_het_han && ' · Áp dụng đến ' + ngay.format(new Date(v.ngay_het_han))}
        {khoa && khoaHopLe(khoa) && ' · Khóa ' + khoa}
        {heHoc[he] && ' · ' + heHoc[he]}
      </p>
    </section>
    {mine && pending && <p>Đề xuất của bạn cần một người khác duyệt.</p>}
    {review && pending && <section className="space-y-3">
      <label className="block">Cách xuất bản
        <select value={replace} className={input} onChange={e=>choose(e.target.value)}>
          <option value="">Xuất bản mới</option>
          {rows.filter(x=>x.trang_thai==='DA_XUAT_BAN' && !x.cua_toi).map(x=>
            <option value={x.ma_de_xuat} key={x.ma_de_xuat}>Thay thế · {x.cau_hoi_chuan} ({x.ma_de_xuat.slice(0,8)})</option>)}
        </select>
      </label>
      {replace && <p className="text-amber-800">Bản cũ sẽ bị thu hồi ngay khi duyệt.</p>}
      {checklist.map((label,i)=><label key={label} className="flex items-center gap-2">
        <input type="checkbox" checked={checks[i]} disabled={dirty} onChange={()=>tick(checks.map((v,k)=>k===i?!v:v))}/>{label}
      </label>)}
      {late && <p className="text-amber-800">Cần hạn dùng trong tương lai.</p>}
      {missing && <p className="text-amber-800">Cần chọn đoạn quy chế gốc.</p>}
      {!quyen.xuat_ban && <p>Chức năng xuất bản đang tắt.</p>}
      <button className={main} disabled={!quyen.xuat_ban || dirty || late || missing || !!d.canh_bao_pii.length || !checks.every(Boolean)}
        onClick={()=>run(()=>qaApi.duyet(id, ver, checks, replace || null),
          'Đã duyệt và xuất bản. Phiếu vừa duyệt đang được chọn trong danh sách hiệu lực.', id)}>Duyệt xuất bản</button>
    </section>}
    {review && (pending || d.trang_thai==='DA_XUAT_BAN') && <section className="space-y-2 border-t border-slate-200 pt-3">
      <label className="block">Lý do khi yêu cầu sửa, từ chối hoặc thu hồi
        <textarea className={input} value={reason} maxLength={500} onChange={e=>explain(e.target.value)}/>
      </label>
      <div className="flex gap-2">{pending ? <>{decision('yeu-cau-sua','Yêu cầu sửa')}{decision('tu-choi','Từ chối')}</> : decision('thu-hoi','Thu hồi')}</div>
    </section>}
    {error && <p role="alert" className="text-red-700">{error}</p>}
  </fieldset>;
}

export function QuanLyChoRaSoatQA({quyen, refresh, rev, admin}: Props) {
  const [tab, go] = useState(0);
  const [term, search] = useState('');
  const [kind, filter] = useState('');
  const [rows, list] = useState<Row[]>([]);
  const [key, choose] = useState('');
  const [detail, show] = useState<ChiTietQA>();
  const [history, log] = useState<LichSuQA[]>([]);
  const [msg, notice] = useState('');
  const visible = rows.filter(x=>(tab===2 || (tab===1 ? x.trang_thai==='DA_XUAT_BAN' :
    ['CHO_RA_SOAT','YEU_CAU_CHINH_SUA'].includes(x.trang_thai))) &&
    (!kind || kind===x.loai_kien_thuc) && x.cau_hoi_chuan.toLowerCase().includes(term.trim().toLowerCase()));
  const row = visible.find(x=>x.ma_de_xuat===key) || visible[0];
  const id = row?.ma_de_xuat;
  function done(message: string, publishedId?: string) {
    if (publishedId) {
      // Danh sách cũ còn xếp phiếu trong hàng chờ. Đợi kết quả mới trước khi mở chi tiết.
      list([]);
      search('');
      filter('');
      choose(publishedId);
      go(1);
    }
    notice(message); show(undefined); refresh();
  }
  useEffect(()=>{
    let active = true;
    qaApi.danhSach().then(v=>{if(active) list(v);}).catch(e=>{if(active) notice(loi(e));});
    return ()=>{active=false;};
  },[rev]);
  useEffect(()=>{
    let active = true;
    show(undefined); log([]);
    if(id) {
      const load = tab===2 ? qaApi.lichSu(id).then(x=>{if(active) log(x);}) :
        qaApi.chiTiet(id).then(x=>{if(active) show(x);});
      load.catch(e=>{if(active) notice(loi(e));});
    }
    return ()=>{active=false;};
  },[id,tab,rev]);
  return <section className="min-h-0 flex-1 space-y-4 overflow-auto p-3 text-sm text-[#102A50] sm:p-5 lg:flex lg:flex-col lg:overflow-hidden">
    {quyen.dong_bang && <p role="alert" className="rounded-xl border border-amber-300 bg-amber-50 p-3 text-amber-900">
      Kho tri thức đang đóng băng. Đã khóa duyệt, yêu cầu sửa, từ chối và thu hồi.
    </p>}
    <div className="flex shrink-0 flex-wrap gap-2">
      {tabs.map((name,i)=><button aria-pressed={tab===i} className={tab===i?main:btn} key={name}
        onClick={()=>{if (tab!==i) {go(i);search('');filter('');done('');}}}>{name}</button>)}
    </div>
    {msg && <p role="status" className="rounded-lg bg-white border-l-4 border-orange-500 p-3">{msg}</p>}
    <div className="grid min-w-0 grid-cols-1 gap-4 lg:min-h-0 lg:flex-1 lg:grid-cols-[minmax(0,35fr)_minmax(0,65fr)] lg:grid-rows-[minmax(0,1fr)]">
      <aside className="flex min-h-0 min-w-0 flex-col gap-2 rounded-xl border border-slate-200 bg-white p-3">
        <input className={input} aria-label="Tìm câu hỏi" placeholder="Tìm câu hỏi…" value={term} onChange={e=>search(e.target.value)}/>
        <select className={input} aria-label="Lọc loại kiến thức" value={kind} onChange={e=>filter(e.target.value)}>
          <option value="">Tất cả loại kiến thức</option><option value="QUY_CHE">Quy chế</option>
          <option value="HUONG_DAN_NGHIEP_VU">Hướng dẫn nghiệp vụ</option>
        </select>
        <div className="min-h-0 max-h-64 space-y-2 overflow-y-auto lg:max-h-none lg:flex-1 lg:overscroll-contain">
          {visible.map(x=><button key={x.ma_de_xuat} onClick={()=>choose(x.ma_de_xuat)} aria-pressed={id===x.ma_de_xuat}
            className={'w-full space-y-1.5 rounded-lg border-l-4 p-3 text-left break-words '+(id===x.ma_de_xuat?'bg-blue-50 border-[#102A50]':'border-transparent hover:bg-slate-50')}>
            <span className="block text-xs text-slate-600">{names[x.trang_thai]} · {loai[x.loai_kien_thuc]}</span>
            <span className="block font-semibold">{x.cau_hoi_chuan}</span>
            {tab===1 && <span className="block text-xs text-slate-600">{x.so_lan_su_dung} lượt dùng · {x.so_lan_bao_sai} báo sai</span>}
            {tab===0 && (detail?.ma_de_xuat===x.ma_de_xuat
              ? <ThongTinPhieu d={detail} mine={x.cua_toi} compact/>
              : x.cua_toi && <span className="block text-xs text-slate-600">Bạn đề xuất</span>)}
          </button>)}
          {!row && <p className="p-4 text-slate-500">Chưa có đề xuất phù hợp.</p>}
        </div>
      </aside>
      {row && <article key={id} className="min-h-0 min-w-0 space-y-4 rounded-xl border border-slate-200 bg-white p-4 sm:p-5 lg:overflow-y-auto lg:overscroll-contain">
        {tab===2 ? <><h3 className="font-bold break-words">{row.cau_hoi_chuan}</h3>
          {history.map((h,i)=><div className="pl-3 border-l-2 border-teal-600 break-words" key={i}>
            <b>{actions[h.hanh_dong] || h.hanh_dong} · {names[h.trang_thai_moi]}</b>
            <p className="text-xs text-slate-500">{new Date(h.thoi_gian).toLocaleString('vi-VN')} · {h.ho_va_ten || (h.hanh_dong==='SINH_VIEN_BAO_SAI'?'Sinh viên':'Hệ thống')}</p>
            {h.ghi_chu && <p>{h.ghi_chu}</p>}
          </div>)}</> :
          detail && detail.ma_de_xuat===id && <BienTap key={id+':'+detail.phien_ban} d={detail} mine={row.cua_toi} rows={rows} quyen={quyen} done={done} admin={admin}/>}
      </article>}
    </div>
  </section>;
}
