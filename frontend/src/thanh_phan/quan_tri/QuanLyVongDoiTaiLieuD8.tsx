import { useEffect, useState } from 'react';
import { BookOpenCheck, Clock3, Archive, History, Plus, Search, FileText } from 'lucide-react';
import { apiD8 } from '../../dich_vu/dich_vu_api';
import type { TaiLieuD8, DotD8 } from '../../kieu_du_lieu/mo_hinh';
import {
  Badge,
  formatDay,
  systems,
  targets,
  topics,
  options,
  Warning,
  status,
  message,
} from './ChiTietTaiLieuD8';
import { WizardTaiLieuD8 } from './WizardTaiLieuD8';
import { Review, Releases } from './KiemDuyetTaiLieuD8';
import './KhoTaiLieuD8.css';

const tabs = ['Đang hiệu lực', 'Chờ duyệt', 'Hết hiệu lực / Thu hồi', 'Lịch sử phát hành'];
const icons = [BookOpenCheck, Clock3, Archive, History];
const group = (doc: TaiLieuD8) =>
  ['DA_XAC_MINH_HIEU_LUC', 'CHO_NGAY_HIEU_LUC'].includes(status(doc))
    ? 0
    : ['HET_HIEU_LUC', 'DA_THU_HOI', 'TU_CHOI'].includes(status(doc))
      ? 2
      : 1;
const blank = { q: '', year: '', system: '', target: '', topic: '' };
const normalize = (v: string) =>
  v
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/g, 'd');

export default function QuanLyVongDoiTaiLieuD8({
  rev,
  roles,
  frozen,
}: {
  rev: number;
  roles: string[];
  frozen: boolean;
}) {
  const [docs, setDocs] = useState<TaiLieuD8[]>([]);
  const [events, setEvents] = useState<DotD8[]>([]);
  const [filters, filter] = useState(blank);
  const [selected, select] = useState('');
  const [tab, setTab] = useState(0);
  const [draft, wizard] = useState<{ edit?: TaiLieuD8; initial?: TaiLieuD8 }>();
  const [error, fail] = useState('');
  const [notice, notify] = useState('');
  const [reload, refresh] = useState(0);
  const [loading, load] = useState(true);
  const [locked, freeze] = useState(frozen);
  const admin = roles.includes('QUAN_TRI_VIEN');
  const review = admin || roles.includes('KIEM_DUYET_TAI_LIEU');
  useEffect(() => {
    freeze(frozen);
  }, [frozen, rev]);
  useEffect(() => {
    let live = true;
    load(true);
    fail('');
    Promise.all([apiD8.danhSach(), apiD8.lichSu()])
      .then(([data, e]) => {
        if (!live) return;
        setDocs(data.sort((a, b) => (b.tao_luc || '').localeCompare(a.tao_luc || '')));
        setEvents(e);
        if (selected) {
          const d = data.find((x) => x.id === selected);
          if (d && tab !== 3) setTab(group(d));
        }
      })
      .catch((e) => {
        if (live) fail(message(e));
      })
      .finally(() => {
        if (live) load(false);
      });
    return () => {
      live = false;
    };
  }, [reload, rev]);
  function done(text: string, id?: string) {
    wizard(undefined);
    notify(text);
    filter(blank);
    select(id || '');
    refresh((x) => x + 1);
  }
  const items = docs.filter((d) => {
    if (group(d) !== tab || !normalize(d.so_hieu + ' ' + d.tieu_de).includes(normalize(filters.q.trim())))
      return false;
    const yr = parseInt(filters.year.slice(1));
    if (yr && ((filters.year !== 'K76+' && (d.khoa_tu || 0) > yr) || (d.khoa_den || 99) < yr)) return false;
    if (filters.system && d.he_dao_tao && d.he_dao_tao !== 'TAT_CA' && d.he_dao_tao !== filters.system)
      return false;
    if (
      filters.target &&
      (d.doi_tuong_d6?.length
        ? !d.doi_tuong_d6.includes(filters.target)
        : d.doi_tuong && d.doi_tuong !== 'TAT_CA' && d.doi_tuong !== filters.target)
    )
      return false;
    return !filters.topic || d.chu_de === filters.topic || !!d.chu_de_d6?.includes(filters.topic);
  });
  const chosen = items.find((d) => d.id === selected) || items[0];
  const ctl = (k: keyof typeof blank) => ({
    value: filters[k],
    onChange: (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
      filter((prev) => ({ ...prev, [k]: e.target.value })),
  });
  const props = { docs, admin, done, frozen: locked, lock: () => freeze(true) };
  const numbers = new Map(docs.map((d) => [d.id, d.so_hieu]));
  function relationships(d: TaiLieuD8) {
    const original = d.cu && numbers.get(d.cu);
    const successor = d.phien_ban_thay_the_id && numbers.get(d.phien_ban_thay_the_id);
    const labels = [
      original && d.loai === 'THAY_THE_TOAN_BO' && 'Thay thế cho ' + original,
      original && d.loai === 'SUA_DOI_MOT_PHAN' && 'Sửa đổi một phần ' + original,
      original && d.loai === 'DINH_CHINH_PDF' && 'Đính chính ' + original,
      successor && 'Bị thay bởi ' + successor,
      status(d) === 'CHO_NGAY_HIEU_LUC' && 'Chờ hiệu lực từ ' + formatDay(d.ngay_hieu_luc),
    ];
    return labels.map((label) => label && <span className="relation" key={label}>{label}</span>);
  }
  return (
    <div className="d8 mx-auto max-w-[1520px] space-y-4 p-3 sm:p-5 lg:p-6">
      {locked && (
        <Warning>
          Kho tri thức đang đóng băng. Bạn có thể xem tài liệu. Tải lên, duyệt và hoàn tác đang bị khóa.
        </Warning>
      )}
      {error && <Warning>{error}</Warning>}
      {draft ? (
        <WizardTaiLieuD8
          docs={docs}
          {...draft}
          frozen={locked}
          close={(id, sent) => done(sent ? 'Đã gửi kiểm duyệt.' : id ? 'Đã lưu bản nháp.' : '', id)}
        />
      ) : (
        <>
          <div className="flex flex-wrap justify-between items-center gap-3">
            <div>
              <h2>Quản lý văn bản</h2>
              <p className="mt-1">
                {docs.filter((d) => d.kho === 'D6').length} phiên bản nền D6 ·{' '}
                {docs.filter((d) => d.kho === 'D8').length} phiên bản D8
              </p>
            </div>
            <button className="primary" disabled={locked || loading || !!error} onClick={() => wizard({})}>
              <Plus size={16} />
              Tải tài liệu mới
            </button>
          </div>
          <nav
            className="grid grid-cols-2 lg:flex gap-1 p-1 bg-slate-200/70 rounded-xl"
            aria-label="Trạng thái tài liệu"
          >
            {tabs.map((label, i) => {
              const Icon = icons[i];
              return (
                <button
                  key={i}
                  aria-pressed={tab === i}
                  onClick={() => {
                    setTab(i);
                    select('');
                    filter(blank);
                    notify('');
                    refresh((n) => n + 1);
                  }}
                >
                  <Icon size={16} />
                  {label}
                  {i === 1 && (
                    <span className="rounded-full bg-orange-100 text-orange-900 px-2 py-0.5">
                      {docs.filter((d) => d.trang_thai === 'CHO_RA_SOAT').length}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>
          {notice && (
            <div
              role="status"
              className="rounded-xl border border-emerald-200 bg-emerald-50 text-emerald-800 font-medium p-3"
            >
              {notice}
            </div>
          )}
          {loading ? (
            <p>Đang cập nhật danh sách…</p>
          ) : error ? null : tab === 3 ? (
            <Releases {...props} events={events} />
          ) : (
            <>
              <div className="grid grid-cols-2 lg:grid-cols-[2fr_1fr_1fr_1fr_1fr] gap-2">
                <label className="col-span-2 lg:col-span-1">
                  Tìm văn bản
                  <div className="relative">
                    <Search size={15} className="absolute left-3 top-4 text-slate-400" />
                    <input
                      type="search"
                      style={{ paddingLeft: '2rem' }}
                      placeholder="Số hiệu hoặc tiêu đề…"
                      {...ctl('q')}
                    />
                  </div>
                </label>
                <label>
                  Khóa
                  <select {...ctl('year')}>
                    <option value="">Tất cả</option>
                    {['K73', 'K74', 'K75', 'K76', 'K76+'].map((k) => (
                      <option key={k}>{k}</option>
                    ))}
                  </select>
                </label>
                <label>
                  Hệ đào tạo
                  <select {...ctl('system')}>
                    <option value="">Tất cả</option>
                    {options(systems).slice(1)}
                  </select>
                </label>
                <label>
                  Đối tượng
                  <select {...ctl('target')}>
                    <option value="">Tất cả</option>
                    {options(targets).slice(1)}
                  </select>
                </label>
                <label>
                  Chủ đề
                  <select {...ctl('topic')}>
                    <option value="">Tất cả</option>
                    {options(topics)}
                  </select>
                </label>
              </div>
              {!chosen ? (
                <section className="text-center py-10">
                  <FileText className="mx-auto text-slate-400 mb-2" />
                  <h3 className="justify-center">Chưa có tài liệu phù hợp</h3>
                  <p className="my-2">Hãy chọn tab khác hoặc thay đổi bộ lọc.</p>
                  <button onClick={() => filter(blank)}>Xóa bộ lọc</button>
                </section>
              ) : (
                <div className="grid gap-4 lg:grid-cols-[minmax(0,35fr)_minmax(0,65fr)] items-start">
                  <div className="space-y-2 lg:sticky lg:top-3 max-h-[38vh] lg:max-h-[75vh] overflow-y-auto pr-1">
                    {items.map((d) => (
                      <div key={d.id} className="doc-row" data-selected={chosen.id === d.id}>
                        <button
                          className="doc"
                          aria-current={chosen.id === d.id}
                          onClick={() => {
                            select(d.id);
                            notify('');
                          }}
                        >
                          <div className="flex flex-wrap items-center gap-2 justify-between">
                            <strong>{d.so_hieu}</strong>
                            <Badge doc={d} />
                          </div>
                          <div className="text-sm mt-2 font-semibold">{d.tieu_de}</div>
                          {relationships(d)}
                          <div className="mt-2 text-xs font-normal text-slate-600">
                            <b>{d.kho}</b> · v{d.nhan_phien_ban} · {formatDay(d.ngay_hieu_luc)}
                            {d.cua_toi ? ' · Của tôi' : ''}
                          </div>
                        </button>
                        {tab === 0 && status(d) === 'DA_XAC_MINH_HIEU_LUC' && !locked && (
                          <button className="quick" onClick={() => wizard({ initial: d })}>
                            Cập nhật / Thay thế
                          </button>
                        )}
                      </div>
                    ))}
                  </div>
                  <Review
                    key={chosen.id}
                    {...props}
                    doc={chosen}
                    due={tab === 1}
                    review={review}
                    edit={() => wizard({edit:chosen})}
                  />
                </div>
              )}
            </>
          )}
        </>
      )}
    </div>
  );
}
