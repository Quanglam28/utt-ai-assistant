import { useEffect, useState } from 'react';
import { ArrowLeft, ArrowRight, Check, UploadCloud, X } from 'lucide-react';
import { apiD8 } from '../../dich_vu/dich_vu_api';
import { PhanTichQaAiD8, unavailable, type AiD8 } from './PhanTichQaAiD8';
import { SoiOcrTaiLieuD8, useOcrD8 } from './SoiOcrTaiLieuD8';
import type { CauHinhOcrD8 } from '../../kieu_du_lieu/mo_hinh';
import type { TaiLieuD8, NhapD8, PhamViD8, PdfD8, LoaiD8, TacDongD8 } from '../../kieu_du_lieu/mo_hinh';
import {
  types,
  systems,
  targets,
  topics,
  options,
  Warning,
  Hash,
  Impact,
  Comparison,
  message,
} from './ChiTietTaiLieuD8';

const today = () => new Date().toLocaleDateString('sv-SE', { timeZone: 'Asia/Ho_Chi_Minh' });
const rights = {
  CONG_KHAI: 'Công khai',
  NOI_BO_CAN_BO: 'Nội bộ cán bộ',
  NOI_BO_GIANG_VIEN: 'Nội bộ giảng viên',
};
const hints: Record<LoaiD8, string> = {
  THEM_MOI: 'Tạo văn bản có số hiệu mới.',
  THAY_THE_TOAN_BO: 'Ngừng dùng bản cũ từ ngày áp dụng.',
  SUA_DOI_MOT_PHAN: 'Giữ bản cũ ngoài phạm vi sửa đổi.',
  DINH_CHINH_PDF: 'Giữ số hiệu và lưu thêm phiên bản PDF.',
};
type Update = Exclude<LoaiD8, 'THEM_MOI'>;

type Original = Pick<TaiLieuD8, 'id' | 'kho' | 'nhan_phien_ban' | 'so_hieu' | 'tieu_de' |
  'don_vi_ban_hanh' | 'chu_de' | 'doi_tuong' | 'pham_vi_truy_cap'>;

function inherit(d: Original, loai: Update) {
  const fix = loai === 'DINH_CHINH_PDF';
  return {
    loai,
    phien_ban_cu_id: d.id,
    so_hieu: fix ? d.so_hieu : '',
    tieu_de: fix ? d.tieu_de : '',
    don_vi_ban_hanh: d.don_vi_ban_hanh || '',
    chu_de: d.chu_de || 'QUY_CHE',
    doi_tuong: d.doi_tuong || 'TAT_CA',
    pham_vi_truy_cap: d.pham_vi_truy_cap || 'CONG_KHAI',
  };
}

function categories(docs: TaiLieuD8[], key: 'chu_de' | 'doi_tuong', labels: Record<string, string>) {
  const map = { ...labels };
  for (const d of docs) {
    for (const code of (key === 'chu_de' ? d.chu_de_d6 : d.doi_tuong_d6) || []) map[code] ??= code;
    const value = d[key];
    if (value) map[value] ??= value;
  }
  return options(map);
}

type Props = {
  ai: AiD8 | null;
  ocrConfig: CauHinhOcrD8 | null;
  initial?: TaiLieuD8;
  docs: TaiLieuD8[];
  edit?: TaiLieuD8;
  close: (id?: string, sent?: boolean) => void;
  frozen: boolean;
};
export function WizardTaiLieuD8({ docs, edit, initial, close, frozen, ocrConfig, ai }: Props) {
  const [step, setStep] = useState(edit ? 3 : 1);
  const [file, setFile] = useState<File>();
  const [pdf, setPdf] = useState<PdfD8>();
  const [localPdf, setLocalPdf] = useState<PdfD8>();
  const [access, setAccess] = useState<NhapD8['pham_vi_truy_cap'] | ''>('');
  const [ranking, setRanking] = useState(false);
  const [view, setView] = useState<TacDongD8>();
  const [draft, setDraft] = useState<TaiLieuD8>();
  const ocr = useOcrD8(draft?.id, ocrConfig, () => setView(undefined));
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const [v, set] = useState<NhapD8>({
    loai: edit?.loai || 'THEM_MOI',
    so_hieu: edit?.so_hieu || '',
    tieu_de: edit?.tieu_de || '',
    don_vi_ban_hanh: edit?.don_vi_ban_hanh || 'Trường Đại học Công nghệ GTVT',
    ngay_ban_hanh: edit?.ngay_ban_hanh || today(),
    ngay_hieu_luc: edit?.ngay_hieu_luc || today(),
    pham_vi_truy_cap: edit?.pham_vi_truy_cap || 'CONG_KHAI',
    phien_ban_cu_id: edit?.cu || null,
    doi_tuong: edit?.doi_tuong || 'TAT_CA',
    chu_de: edit?.chu_de || 'QUY_CHE',
    he_dao_tao: edit?.he_dao_tao || 'TAT_CA',
    khoa_tu: edit?.khoa_tu ?? null,
    khoa_den: edit?.khoa_den ?? null,
    dieu_khoan: edit?.dieu_khoan || null,
    ...(initial && inherit(initial, 'THAY_THE_TOAN_BO')),
  });
  const [selected, select] = useState<Original | undefined>(initial);
  const old = selected || docs.find((d) => d.id === v.phien_ban_cu_id);
  const [filters, filter] = useState({ q: '', chu_de: '', doi_tuong: '' });
  const [results, show] = useState<TaiLieuD8[]>();
  const [searchError, report] = useState('');
  const searching = step === 2 && v.loai !== 'THEM_MOI';
  useEffect(() => {
    if (!searching) return;
    let live = true;
    show(undefined);
    report('');
    const timer = window.setTimeout(async () => {
      try {
        const rows = await apiD8.danhSach({ ...filters, chi_dang_hieu_luc: 'true' });
        if (live) show(rows);
      } catch (e) {
        if (live) report(message(e));
      }
    }, 250);
    return () => {
      live = false;
      clearTimeout(timer);
    };
  }, [searching, filters]);
  const topicOptions = categories(docs, 'chu_de', topics);
  const targetOptions = categories(docs, 'doi_tuong', targets);
  function choose(d: Original, kind: Update) {
    select(d);
    const fields = inherit(d, kind);
    if (fields.pham_vi_truy_cap === 'CONG_KHAI' && access) fields.pham_vi_truy_cap = access;
    patch(fields);
    if (step === 1) go(2);
  }
  function changeType(kind: LoaiD8) {
    if (kind === 'THEM_MOI') select(undefined);
    patch({
      loai: kind, phien_ban_cu_id: null, so_hieu: '', tieu_de: '',
      khoa_tu: null, khoa_den: null, he_dao_tao: 'TAT_CA', dieu_khoan: null,
      doi_tuong: 'TAT_CA', chu_de: 'QUY_CHE', pham_vi_truy_cap: 'CONG_KHAI',
      don_vi_ban_hanh: 'Trường Đại học Công nghệ GTVT',
      ...(old && kind !== 'THEM_MOI' && inherit(old, kind)),
      ...(access && (kind === 'THEM_MOI' || !old || old.pham_vi_truy_cap === 'CONG_KHAI') && { pham_vi_truy_cap: access }),
    });
  }
  const fix = v.loai === 'DINH_CHINH_PDF';
  const limited = v.loai === 'SUA_DOI_MOT_PHAN' || v.loai === 'THEM_MOI';
  const patch = (p: Partial<NhapD8>) => set((prev) => ({ ...prev, ...p }));
  const field = (key: keyof NhapD8) => ({
    value: v[key] ?? '',
    onChange: (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
      patch({ [key]: e.target.value }),
  });
  function go(n: number) {
    setStep(n);
    setErr('');
    document.getElementById('d8-wizard')?.scrollIntoView({ block: 'start' });
  }
  async function run(fn: () => Promise<void>) {
    if (busy || frozen) return;
    setErr('');
    setBusy(true);
    try {
      await fn();
    } catch (e) {
      setErr(message(e));
    } finally {
      setBusy(false);
    }
  }
  async function inspect(f?: File) {
    setFile(f);
    setPdf(undefined);
    setLocalPdf(undefined);
    setAccess('');
    if (!f) return;
    await run(async () => {
      const result = await apiD8.kiemTra(f);
      setLocalPdf(result);
      setPdf(result);
    });
  }
  const restricted = old && old.pham_vi_truy_cap !== 'CONG_KHAI';
  const scope = restricted ? old.pham_vi_truy_cap : access;
  const canRank = ai && scope && (!ai.config.la_dich_vu_ngoai || scope === 'CONG_KHAI');
  async function rerank() {
    if (!file || !scope || !ai || !canRank) return;
    await run(async () => {
      setRanking(true);
      try {
        setPdf(await apiD8.kiemTra(file, scope));
      } finally {
        setRanking(false);
        ai.refresh();
      }
    });
  }
  async function next() {
    if (searching && !old) throw new Error('Hãy chọn văn bản cũ đang hiệu lực.');
    if (step < 3) return go(step + 1);
    if (step === 4 && draft) {
      if (ocr.busy || ocr.dirty) return;
      if (view) {
        await apiD8.gui(draft.id, view.phien_ban);
        close(draft.id, true);
      } else setView(await apiD8.tacDong(draft.id));
      return;
    }
    if (v.khoa_tu && v.khoa_den && v.khoa_tu > v.khoa_den)
      throw new Error('Khóa bắt đầu phải nhỏ hơn hoặc bằng khóa kết thúc.');
    const { tieu_de, don_vi_ban_hanh, ngay_hieu_luc, doi_tuong, he_dao_tao, khoa_tu, khoa_den, dieu_khoan } =
      v;
    const fields: PhamViD8 = {
      tieu_de,
      don_vi_ban_hanh,
      ngay_hieu_luc,
      doi_tuong,
      he_dao_tao,
      khoa_tu,
      khoa_den,
      dieu_khoan,
    };
    const d =
      draft ||
      (edit ? await apiD8.sua(edit.id, edit.phien_ban!, fields) : await apiD8.taiLen(file!, v, pdf!.sha256));
    setDraft(d);
    go(4);
    setView(await apiD8.tacDong(d.id));
  }
  return (
    <form
      id="d8-wizard"
      className={'mx-auto space-y-4 ' + (step === 4 && ocr.pages.length ? 'max-w-6xl' : 'max-w-4xl')}
      onSubmit={(e) => {
        e.preventDefault();
        run(next);
      }}
    >
      <div className="flex items-center justify-between gap-3">
        <h2>{edit ? 'Chỉnh sửa bản nháp' : 'Tải tài liệu mới'}</h2>
        <button type="button" disabled={busy} onClick={() => close(draft?.id)}>
          <X size={15} />
          {draft ? 'Đóng và giữ nháp' : 'Đóng'}
        </button>
      </div>
      <ol className="grid grid-cols-2 md:grid-cols-4 gap-2">
        {['Kiểm tra PDF', 'Loại cập nhật', 'Phạm vi áp dụng', 'Xem tác động'].map((t, i) => (
          <li
            key={t}
            className={
              'flex items-center gap-2 p-2 rounded-xl font-semibold ' +
              (step === i + 1 ? 'bg-[#102A50] text-white' : 'bg-white border border-slate-200 text-slate-600')
            }
          >
            <span
              className={
                'grid place-items-center w-6 h-6 rounded-full ' +
                (step > i + 1
                  ? 'bg-emerald-100 text-emerald-800'
                  : step === i + 1
                    ? 'bg-orange-600'
                    : 'bg-slate-100')
              }
            >
              {step > i + 1 ? <Check size={14} /> : i + 1}
            </span>
            {t}
          </li>
        ))}
      </ol>
      {old && step <= 2 && (
        <div className="picked" role="status">
          <b>Đã chọn · {old.so_hieu} · v{old.nhan_phien_ban}</b> — {old.tieu_de}
          <p>{old.don_vi_ban_hanh} · {topics[v.chu_de] || v.chu_de} · {targets[v.doi_tuong] || v.doi_tuong} · {rights[v.pham_vi_truy_cap]}</p>
        </div>
      )}
      <fieldset className="space-y-3 min-w-0" disabled={busy || frozen}>
        {step === 1 && (
          <section className="space-y-4">
            <label className="rounded-xl p-6 text-center bg-blue-50/50 border border-dashed border-blue-300 cursor-pointer">
              <UploadCloud className="mx-auto text-blue-700 mb-2" size={32} />
              Chọn tệp PDF để kiểm tra
              <input
                type="file"
                accept=".pdf,application/pdf"
                required={!pdf}
                className="file:rounded-md file:border-0 file:py-2 file:px-3 file:mr-2 file:text-blue-800 file:bg-blue-100"
                onChange={(e) => inspect(e.target.files?.[0])}
              />
              <span className="font-normal text-slate-600">
                Tối đa 32 MB. Tệp được đọc trong vùng cách ly trước khi tạo bản nháp.
              </span>
            </label>
            {pdf && (
              <>
                <div className="ai-toolbar">
                  <strong>{pdf.trang.length} trang · {pdf.tong_so_doan} đoạn · {Math.ceil(pdf.kich_thuoc_bytes / 1024)} KB</strong>
                  {ai && <div className="ai-access">
                    <label>Quyền truy cập
                      <select value={scope || ''} disabled={!!restricted} onChange={e => {
                        const value = e.target.value as NhapD8['pham_vi_truy_cap'];
                        setAccess(value);
                        patch({ pham_vi_truy_cap: value });
                        setPdf(localPdf);
                      }}>
                        <option disabled value="">Chưa xác nhận</option>
                        {options(rights)}
                      </select>
                    </label>
                    {canRank && <button type="button" onClick={rerank} disabled={!ai.config.san_sang}
                      title={unavailable(ai.config) || 'Xếp lại các gợi ý bằng ' + ai.config.model}>
                      {ranking ? 'Đang xếp hạng…' : 'Làm mới gợi ý'}
                    </button>}
                  </div>}
                </div>
                <div className="space-y-2">
                  <div className="ai-toolbar">
                    <h3>Gợi ý văn bản cũ tự động</h3>
                    {ai && <span className="ai-source" role="status"
                      title={unavailable(ai.config) || (scope && !canRank ? 'Tài liệu nội bộ không gửi ra API AI bên ngoài'
                        : canRank && pdf === localPdf ? 'Bấm Làm mới gợi ý để xếp hạng bằng AI.' : pdf.ghi_chu_ai)}>
                      {pdf.nguon_xep_hang === 'AI_RERANK' && canRank
                        ? 'Xếp hạng AI · ' + (pdf.model_ai || ai.config.model)
                        : 'Xếp hạng nội bộ (BM25)'}
                    </span>}
                  </div>
                  {!pdf.goi_y.length && <p>Chưa có gợi ý phù hợp. Bạn có thể tìm thủ công ở bước 2.</p>}
                  {pdf.goi_y.map((d) => (
                    <div key={d.id} className="candidate">
                      <div>
                        <span className="relation">{d.cach_khop === 'SO_HIEU' ? 'Khớp số hiệu trong PDF' : 'Cùng chủ đề'}</span>
                        <b>{d.so_hieu} · {d.nguon} · v{d.nhan_phien_ban}</b>
                        <div>{d.tieu_de}</div>
                        <p className={ai && d.ly_do_ai ? 'ai-short' : ''} title={ai ? d.ly_do_ai : undefined}>
                          {(ai && d.ly_do_ai) || d.ly_do_goi_y}
                        </p>
                        <strong>{types[d.tinh_huong_goi_y]}</strong>
                      </div>
                      <button type="button" onClick={() => choose({ ...d, kho: d.nguon }, d.tinh_huong_goi_y)}>
                        Chọn văn bản này
                      </button>
                    </div>
                  ))}
                </div>
                <Hash title="SHA-256" value={pdf.sha256} />
                {pdf.trang.some((t) => t.canh_bao_scan) && (
                  <Warning>
                    Trang{' '}
                    {pdf.trang
                      .filter((t) => t.canh_bao_scan)
                      .map((t) => t.so_trang)
                      .join(', ')}{' '}
                    có dưới 50 ký tự. {ocrConfig ? 'Lưu nháp ở bước 3 để chạy OCR và soát từng trang.' : 'Người duyệt cần đối chiếu bản scan.'}
                  </Warning>
                )}
                <div className="max-h-72 overflow-auto">
                  {pdf.trang.map((t) => (
                    <details key={t.so_trang} open={t.so_trang === 1}>
                      <summary>Trang {t.so_trang}</summary>
                      <p>{t.van_ban || 'Không đọc được chữ'}</p>
                    </details>
                  ))}
                </div>
              </>
            )}
          </section>
        )}
        {step === 2 && (
          <section className="space-y-4">
            <h3>Văn bản này thay đổi điều gì?</h3>
            <div className="grid sm:grid-cols-2 gap-3">
              {(Object.keys(types) as LoaiD8[]).map((k) => (
                <label
                  key={k}
                  className={
                    'cursor-pointer border p-4 rounded-xl ' +
                    (v.loai === k ? 'bg-blue-50 border-blue-500' : 'border-slate-200')
                  }
                >
                  <input
                    type="radio"
                    name="type"
                    checked={v.loai === k}
                    onChange={() => changeType(k)}
                  />{' '}
                  {types[k]}
                  <span className="block font-normal mt-1 text-slate-600">{hints[k]}</span>
                </label>
              ))}
            </div>
            {v.loai !== 'THEM_MOI' && (
              <div className="space-y-3">
                <h3>Tìm văn bản cũ</h3>
                <p>Chỉ hiển thị văn bản đang hiệu lực. Chọn một dòng để kế thừa thông tin phân loại.</p>
                <div className="grid gap-3 sm:grid-cols-[2fr_1fr_1fr]">
                  <label>Số hiệu hoặc tiêu đề
                    <input type="search" value={filters.q} placeholder="Ví dụ 1710 hoặc học phí"
                      onKeyDown={(e) => { if (e.key === 'Enter') e.preventDefault(); }}
                      onChange={(e) => filter({ ...filters, q: e.target.value })} />
                  </label>
                  <label>Chủ đề
                    <select value={filters.chu_de} onChange={(e) => filter({ ...filters, chu_de: e.target.value })}>
                      <option value="">Mọi chủ đề</option>{topicOptions}
                    </select>
                  </label>
                  <label>Đối tượng
                    <select value={filters.doi_tuong} onChange={(e) => filter({ ...filters, doi_tuong: e.target.value })}>
                      <option value="">Mọi nhóm</option>{targetOptions}
                    </select>
                  </label>
                </div>
                <p role="status">{searchError || (results ? results.length + ' văn bản phù hợp' : 'Đang tìm…')}</p>
                <div className="space-y-2 max-h-72 overflow-y-auto p-1">
                  {results?.map((d) => (
                    <button key={d.id} type="button" className="doc" aria-current={d.id === old?.id}
                      onClick={() => v.loai !== 'THEM_MOI' && choose(d, v.loai)}>
                      <b>{d.so_hieu} · {d.kho} · v{d.nhan_phien_ban}</b>
                      <p>{d.tieu_de}</p>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </section>
        )}
        {step === 3 && (
          <section className="space-y-4">
            <h3>{types[v.loai]}</h3>
            {old && (
              <p>
                Bản gốc · {old.so_hieu} · v{old.nhan_phien_ban}
              </p>
            )}
            <div className="grid gap-4 sm:grid-cols-2">
              <label>
                Số hiệu
                <input required maxLength={100} readOnly={fix || !!edit} {...field('so_hieu')} />
              </label>
              <label>
                Nhãn phiên bản
                <input readOnly value={edit?.nhan_phien_ban ?? (fix ? 'Tự tăng khi lưu nháp' : '1')} />
              </label>
              <label className="sm:col-span-2">
                Tiêu đề
                <input required maxLength={255} {...field('tieu_de')} />
              </label>
              <label>
                Đơn vị ban hành
                <input required maxLength={150} {...field('don_vi_ban_hanh')} />
              </label>
              <label>
                Chủ đề
                <select disabled={!!edit} {...field('chu_de')}>
                  {topicOptions}
                </select>
              </label>
              <label>
                Ngày ban hành
                <input type="date" required readOnly={!!edit} {...field('ngay_ban_hanh')} />
              </label>
              <label>
                Ngày hiệu lực
                <input type="date" required {...field('ngay_hieu_luc')} />
              </label>
              <label>
                Quyền truy cập
                <select disabled={!!edit || !!restricted} value={v.pham_vi_truy_cap} onChange={e => {
                  const value = e.target.value as NhapD8['pham_vi_truy_cap'];
                  patch({ pham_vi_truy_cap: value });
                  setAccess(value);
                  setPdf(localPdf);
                }}>
                  {options(rights)}
                </select>
              </label>
              <label>
                Đối tượng<select disabled={!limited && old?.kho === 'D8' && old.doi_tuong !== 'TAT_CA'} {...field('doi_tuong')}>{targetOptions}</select>
              </label>
              {limited && (
                <>
                  <label>
                    Hệ đào tạo<select {...field('he_dao_tao')}>{options(systems)}</select>
                  </label>
                  <div className="grid grid-cols-2 gap-2">
                    {(['khoa_tu', 'khoa_den'] as const).map((k, i) => (
                      <label key={k}>
                        {i ? 'Đến khóa' : 'Từ khóa'}
                        <input
                          type="number"
                          min={1}
                          max={99}
                          placeholder={i ? 'Không giới hạn' : 'Ví dụ 76'}
                          value={v[k] ?? ''}
                          onChange={(e) => patch({ [k]: e.target.value ? Number(e.target.value) : null })}
                        />
                      </label>
                    ))}
                  </div>
                  {v.loai === 'SUA_DOI_MOT_PHAN' && (
                    <label className="sm:col-span-2">
                      Điều khoản sửa đổi
                      <input required placeholder="Ví dụ Điều 12" {...field('dieu_khoan')} />
                    </label>
                  )}
                </>
              )}
            </div>
          </section>
        )}
        {step === 4 && draft && (
          <>
            <section>
              <h3>
                {draft.so_hieu} · v{draft.nhan_phien_ban}
              </h3>
              <p>{draft.tieu_de}</p>
            </section>
            <SoiOcrTaiLieuD8 doc={draft} ocr={ocr} frozen={frozen} editable hasPreview={!!view} />
            {view && !ocr.dirty && !ocr.busy ? (
              <Impact view={view} ocr={!!ocrConfig}>
                {ai && <PhanTichQaAiD8 key={view.preview_hash} doc={draft} view={view} ai={ai} frozen={frozen} />}
              </Impact>
            ) : (
              <button type="button" disabled={ocr.busy || ocr.dirty} onClick={() => run(next)}>
                Tải lại Preview
              </button>
            )}
            {draft.cu && <Comparison key={ocr.data?.phien_ban} id={draft.id} />}
          </>
        )}
      </fieldset>
      {err && <Warning>{err}</Warning>}
      <div className="flex justify-between items-center gap-2">
        {step > 1 && step < 4 && !edit ? (
          <button type="button" disabled={busy} onClick={() => go(step - 1)}>
            <ArrowLeft size={15} />
            Quay lại
          </button>
        ) : (
          <span />
        )}
        <button
          className="primary"
          disabled={busy || frozen || (step === 1 && !pdf) || (searching && !old) || (step === 4 && (!view || ocr.busy || ocr.dirty))}
        >
          {busy
            ? 'Đang xử lý…'
            : step === 4
              ? 'Gửi kiểm duyệt'
              : step === 3
                ? 'Lưu nháp và xem tác động'
                : 'Tiếp tục'}
          <ArrowRight size={15} />
        </button>
      </div>
    </form>
  );
}
