import { useEffect, useRef, useState } from 'react';
import { ChevronLeft, ChevronRight, Search, X, ZoomIn } from 'lucide-react';
import { CauHinh, ChiTiet, DanhSach, loiTuyenSinh, trangThai, TrangThai, tuyenSinh } from '../dich_vu/tuyen_sinh';
import { DoiChieu, so, ten, TongDiem } from './tuyen_sinh/TomTat';

const statuses = Object.keys(trangThai) as TrangThai[];
const date = (s: string) => new Date(s).toLocaleString('vi-VN', {
  timeZone: 'Asia/Ho_Chi_Minh', hour: '2-digit', minute: '2-digit', day: '2-digit', month: '2-digit', year: 'numeric',
});
const size = 8;
interface Props { config: CauHinh; token: string; rev: number }

function AnhMinhChung({ id, token }: {id: number; token: string}) {
  const [url, setUrl] = useState('');
  const [error, setError] = useState(false);
  const modal = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    let url = '';
    const ctrl = new AbortController();
    tuyenSinh.anh(token, id, ctrl.signal).then(blob => {
      if (!ctrl.signal.aborted) { url = URL.createObjectURL(blob); setUrl(url); }
    }).catch(() => { if (!ctrl.signal.aborted) setError(true); });
    return () => { ctrl.abort(); if (url) URL.revokeObjectURL(url); };
  }, [id, token]);
  if (!url) return <p>{error ? 'Chưa tải được ảnh minh chứng.' : 'Đang tải minh chứng…'}</p>;
  return <>
    <button className="ts-thumb" onClick={() => modal.current?.showModal()}>
      <img alt="Bảng điểm" src={url}/><ZoomIn size={16}/> Xem ảnh minh chứng
    </button>
    <dialog ref={modal} className="ts-modal" aria-label="Ảnh minh chứng" onClick={() => modal.current?.close()}>
      <button aria-label="Đóng ảnh"><X/></button>
      <img alt="Ảnh minh chứng phóng to" src={url}/>
    </dialog>
  </>;
}

function XuLy({ token, config, rev, id, saved }: Props & { id: number; saved: () => void }) {
  const [item, setItem] = useState<ChiTiet>();
  const [status, setStatus] = useState<TrangThai>('MOI_GUI');
  const [note, setNote] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);
  useEffect(() => {
    const ctrl = new AbortController();
    setError(''); setDone(false); setItem(undefined);
    tuyenSinh.xem(token, id, ctrl.signal).then(v => {
      if (ctrl.signal.aborted) return;
      setItem(v); setStatus(v.trang_thai); setNote(v.ghi_chu_can_bo || '');
    }).catch(e => { if (!ctrl.signal.aborted) setError(loiTuyenSinh(e)); });
    return () => ctrl.abort();
  }, [token, id, rev]);

  async function save() {
    setBusy(true); setDone(false); setError('');
    try {
      const v = await tuyenSinh.luu(token, id, status, note.trim());
      setItem(v); setNote(v.ghi_chu_can_bo || ''); setDone(true); saved();
    } catch (e) { setError(loiTuyenSinh(e)); }
    finally { setBusy(false); }
  }
  if (!item) return <p role="status">{error || 'Đang tải hồ sơ…'}</p>;
  const pt = config.phuong_thuc.find(p => p.ma === item.phuong_thuc);
  return <div className="ts-stack">
    <div className="ts-row">
      <div><small>{item.ma_ho_so} · {date(item.tao_luc)}</small><h2>{item.ho_ten}</h2></div>
      <span className={'ts-pill ' + item.trang_thai}>{trangThai[item.trang_thai]}</span>
    </div>
    <div>
      <p>{item.so_dien_thoai}{item.email && ' · ' + item.email}</p>
      <strong>{pt ? ten(pt) : item.phuong_thuc}{item.to_hop_mon && ' · ' + item.to_hop_mon}</strong>
      <p>Nhóm ngành · {item.nhom_nganh_quan_tam || 'Chưa chọn'}</p>
      <p>Ưu tiên · {item.khu_vuc_uu_tien} · {item.doi_tuong_uu_tien === 'KHONG' ? 'Không ưu tiên đối tượng' : item.doi_tuong_uu_tien}</p>
    </div>
    <div className="ts-grades">{Object.entries(item.bang_diem_json).map(([key,v]) =>
      <span key={key}>{config.mon_hoc[key] || key} <b>{Array.isArray(v) ? v.map(so).join(' / ') : so(v)}</b></span>)}</div>
    <TongDiem data={item} max={pt?.thang_diem || 30}/>
    <DoiChieu staff items={item.ket_qua_goi_y_json}/>
    {item.co_anh_minh_chung && <AnhMinhChung id={id} token={token}/>}
    <fieldset disabled={busy} className="ts-stack">
      <div className="ts-row">
        <h3>Xử lý hồ sơ</h3>
        <select aria-label="Trạng thái mới" value={status} onChange={e => {setStatus(e.target.value as TrangThai); setDone(false);}}>
          {statuses.map(k => <option key={k} value={k}>{trangThai[k]}</option>)}
        </select>
      </div>
      <textarea aria-label="Ghi chú cán bộ" rows={2} value={note} maxLength={4000} placeholder="Ghi chú cán bộ…"
        onChange={e => { setNote(e.target.value); setDone(false); }}/>
      <div className="ts-row">
        <span role="status">{done ? 'Đã lưu cập nhật' : error}</span>
        <button className="ts-primary" onClick={save} disabled={busy || (item.trang_thai === status && (item.ghi_chu_can_bo || '') === note)}>
          {busy ? 'Đang lưu…' : 'Lưu cập nhật'}
        </button>
      </div>
    </fieldset>
    <h3>Lịch sử xử lý</h3>
    <ol className="ts-history">{[...item.lich_su].reverse().map(h => <li key={h.id}>
      <b>{h.trang_thai_cu && trangThai[h.trang_thai_cu] + ' → '}{trangThai[h.trang_thai_moi]}</b>
      <small>{date(h.thoi_gian)} · {h.nguoi_thuc_hien === 'THI_SINH' ? 'Thí sinh' : h.nguoi_thuc_hien}</small>
      {h.ghi_chu && <p>{h.ghi_chu}</p>}
    </li>)}</ol>
  </div>;
}

export function QuanLyHoSoTuyenSinh(props: Props) {
  const [filter, setFilter] = useState({trang: 1, trang_thai: '', phuong_thuc: '', tu_khoa: ''});
  const [term, setTerm] = useState('');
  const [list, setList] = useState<DanhSach>();
  const [selected, select] = useState<number>();
  const [error, setError] = useState('');
  const [refresh, setRefresh] = useState(0);
  const panel = useRef<HTMLElement>(null);
  const change = (patch: Partial<typeof filter>) => setFilter(f => ({...f, trang: 1, ...patch}));
  useEffect(() => {
    if (term.trim() === filter.tu_khoa) return;
    const t = setTimeout(() => change({tu_khoa: term.trim()}), 300);
    return () => clearTimeout(t);
  }, [term, filter.tu_khoa]);
  useEffect(() => {
    const ctrl = new AbortController();
    const params = Object.fromEntries(Object.entries(filter).filter(([,v]) => v !== ''));
    setError('');
    tuyenSinh.danhSach(props.token, {...params, kich_thuoc: size}, ctrl.signal).then(data => {
      if (ctrl.signal.aborted) return;
      if (!data.danh_sach.length && filter.trang > 1) { change({trang: filter.trang - 1}); return; }
      setList(data);
      select(id => data.danh_sach.some(row => row.id === id) ? id : data.danh_sach[0]?.id);
    }).catch(e => { if (!ctrl.signal.aborted) setError(loiTuyenSinh(e)); });
    return () => ctrl.abort();
  }, [props.token, props.rev, filter, refresh]);
  const pages = Math.max(1, Math.ceil((list?.tong || 0) / size));
  return <div className="ts ts-staff">
    <div className="ts-stats">
      {(['', ...statuses] as const).map(k => <button key={k} className={k}
        aria-pressed={filter.trang_thai === k} onClick={() => change({trang_thai: k})}>
        {k ? trangThai[k] : 'Tổng'}
        <strong>{list ? k ? list.thong_ke[k] : Object.values(list.thong_ke).reduce((a,b) => a+b, 0) : '–'}</strong>
      </button>)}
    </div>
    <div className="ts-filter">
      <label><Search size={16}/><input type="search" placeholder="Tìm mã hồ sơ, họ tên, SĐT" aria-label="Tìm hồ sơ" value={term} onChange={e => setTerm(e.target.value)}/></label>
      <select aria-label="Lọc trạng thái" value={filter.trang_thai} onChange={e => change({trang_thai: e.target.value})}>
        <option value="">Mọi trạng thái</option>
        {statuses.map(k => <option key={k} value={k}>{trangThai[k]}</option>)}
      </select>
      <select aria-label="Lọc phương thức" value={filter.phuong_thuc} onChange={e => change({phuong_thuc: e.target.value})}>
        <option value="">Mọi phương thức</option>
        {props.config.phuong_thuc.map(p => <option key={p.ma} value={p.ma}>{ten(p)}</option>)}
      </select>
    </div>
    {error ? <p role="alert" className="ts-error">{error}</p> : !list?.tong ?
      <p>{list ? 'Không có hồ sơ phù hợp.' : 'Đang tải danh sách…'}</p> :
      <div className="ts-columns">
        <section className="ts-list">
          <h3>Danh sách hồ sơ · {list.tong}</h3>
          {list.danh_sach.map(row => {
            const pt = props.config.phuong_thuc.find(p => p.ma === row.phuong_thuc);
            return <button key={row.id} aria-pressed={row.id === selected} onClick={() => {
              select(row.id);
              if (window.matchMedia('(max-width: 1023px)').matches) panel.current?.scrollIntoView({behavior: 'smooth'});
            }}>
              <span className="ts-row"><b>{row.ma_ho_so}</b><span className={'ts-pill ' + row.trang_thai}>{trangThai[row.trang_thai]}</span></span>
              <strong>{row.ho_ten}</strong> · {row.so_dien_thoai}
              <span>{pt ? ten(pt) : row.phuong_thuc} · <b>{so(row.tong_diem)} điểm</b></span>
              {row.nhom_nganh_quan_tam && <span>{row.nhom_nganh_quan_tam}</span>}
              <small>{date(row.tao_luc)}</small>
            </button>;
          })}
          <div className="ts-row">
            <button aria-label="Trang trước" disabled={filter.trang === 1} onClick={() => change({trang: filter.trang - 1})}><ChevronLeft size={18}/></button>
            Trang {filter.trang} / {pages}
            <button aria-label="Trang sau" disabled={filter.trang >= pages} onClick={() => change({trang: filter.trang + 1})}><ChevronRight size={18}/></button>
          </div>
        </section>
        <section className="ts-detail" ref={panel}>
          {selected && <XuLy key={selected} {...props} id={selected} saved={() => setRefresh(n => n+1)}/>}
        </section>
      </div>}
  </div>;
}
