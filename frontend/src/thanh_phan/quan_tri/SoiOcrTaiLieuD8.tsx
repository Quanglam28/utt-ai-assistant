import { useEffect, useRef, useState } from 'react';
import { CheckCheck, Minus, Plus, RotateCw, Save, ScanText, Expand, X } from 'lucide-react';
import { apiD8 } from '../../dich_vu/dich_vu_api';
import type {
  CanhBaoOcrD8,
  CauHinhOcrD8,
  TaiLieuD8,
  TienDoOcrD8,
  TrangOcrD8,
} from '../../kieu_du_lieu/mo_hinh';
import { message, Warning } from './ChiTietTaiLieuD8';

const states = {
  KHONG_CAN: 'PDF có chữ',
  CHO_OCR: 'Chờ OCR',
  DANG_OCR: 'Đang OCR',
  CAN_SOAT: 'Cần soát',
  DA_SOAT: 'Đã soát',
  LOI_OCR: 'Lỗi OCR',
};
const labels = {
  SO_HIEU: 'Số hiệu',
  SO_TIEN: 'Số tiền',
  NGAY_THANG: 'Ngày tháng',
  DIEM_TIN_CHI: 'Điểm / tín chỉ',
  MA_KHOA: 'Mã khóa',
  TIN_CAY_THAP: 'Tin cậy thấp',
};
const source = (t: TrangOcrD8) => t.van_ban_hieu_dinh ?? t.van_ban_ocr_tho ?? '';
const active = (task: TienDoOcrD8['tac_vu']) => task?.trang_thai === 'DANG_OCR' && !task.qua_han;

export function useOcrD8(id: string | undefined, config: CauHinhOcrD8 | null, invalidate: () => void) {
  const [data, setData] = useState<TienDoOcrD8>();
  const [revision, refresh] = useState(0);
  const [saving, save] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [error, report] = useState('');
  const [notice, notify] = useState('');
  const [changes, edit] = useState<Record<number, string>>({});
  const [failed, fail] = useState(false);
  useEffect(() => {
    if (!config || !id) return;
    const controller = new AbortController();
    const { signal } = controller;
    let timer: number;
    async function read(key: string) {
      try {
        const next = await apiD8.tienDoOcr(key, signal);
        if (signal.aborted) return;
        setData(next);
        setRefreshing(false);
        if (active(next.tac_vu)) timer = window.setTimeout(() => read(key), 1600);
      } catch (e) {
        if (!signal.aborted) {
          report(message(e));
          fail(true);
        }
      }
    }
    read(id);
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, [id, config, revision]);
  const pages = data?.trang.filter((t) => t.canh_bao_scan) ?? [];
  const pending = pages.filter((t) => t.trang_thai_ocr !== 'DA_SOAT').map((t) => t.so_trang);
  const dirty = pages.some((t) => changes[t.so_trang] !== undefined && changes[t.so_trang] !== source(t));
  const running = active(data?.tac_vu ?? null);
  const busy = saving || running || refreshing || (!!id && !!config && (!data || failed));
  function retry() {
    report('');
    fail(false);
    setRefreshing(true);
    refresh((n) => n + 1);
  }
  async function write(page?: TrangOcrD8, checked = false) {
    if (!data || !id || busy) return;
    save(true);
    notify('');
    report('');
    try {
      if (page) {
        const n = page.so_trang;
        setData(
          await apiD8.hieuDinhOcr(id, n, {
            phien_ban: data.phien_ban,
            van_ban_hieu_dinh: changes[n] ?? source(page),
            da_soat: checked,
          }),
        );
        edit((prev) => {
          const next = { ...prev };
          delete next[n];
          return next;
        });
        notify((checked ? 'Đã xác nhận trang ' : 'Đã lưu hiệu đính trang ') + n + '.');
      } else {
        await apiD8.chayOcr(id);
        retry();
      }
      invalidate();
    } catch (e) {
      report(message(e));
    } finally {
      save(false);
    }
  }
  return {
    data,
    config,
    pages,
    pending,
    busy,
    running,
    changes,
    dirty,
    notice,
    error,
    failed,
    retry,
    write,
    change(n: number, value: string) {
      edit((prev) => ({ ...prev, [n]: value }));
      notify('');
    },
  };
}

function PageImage({ id, page }: { id: string; page: number }) {
  const [url, setUrl] = useState('');
  const [error, report] = useState('');
  const [zoom, scale] = useState(100);
  const [angle, rotate] = useState(0);
  const [ratio, measure] = useState(1);
  useEffect(() => {
    const controller = new AbortController();
    let blobUrl = '';
    apiD8
      .anhOcr(id, page, controller.signal)
      .then((blob) => {
        if (controller.signal.aborted) return;
        blobUrl = URL.createObjectURL(blob);
        setUrl(blobUrl);
      })
      .catch((e) => {
        if (!controller.signal.aborted) report(message(e));
      });
    return () => {
      controller.abort();
      if (blobUrl) URL.revokeObjectURL(blobUrl);
    };
  }, [id, page]);
  const sideways = angle % 180 !== 0;
  return (
    <div className="ocr-original">
      <div className="ocr-toolbar">
        <strong>PDF gốc · {page}</strong>
        <div className="flex gap-1">
          <button type="button" aria-label="Thu nhỏ" disabled={zoom <= 50} onClick={() => scale(zoom - 25)}>
            <Minus size={15} />
          </button>
          <button
            type="button"
            title="Đặt lại 100%"
            onClick={() => {
              scale(100);
              rotate(0);
            }}
          >
            {zoom}%
          </button>
          <button
            type="button"
            aria-label="Phóng to"
            disabled={zoom >= 400}
            onClick={() => scale(zoom + 25)}
          >
            <Plus size={15} />
          </button>
          <button type="button" aria-label="Xoay 90°" onClick={() => rotate((angle + 90) % 360)}>
            <RotateCw size={15} />
            90°
          </button>
        </div>
      </div>
      <div className="ocr-paper" tabIndex={0} aria-label="Ảnh đối chiếu">
        {error ? (
          <Warning>{error}</Warning>
        ) : !url ? (
          'Đang tải ảnh…'
        ) : (
          <div style={{ width: zoom + '%', aspectRatio: String(sideways ? 1 / ratio : ratio) }}>
            <img
              src={url}
              alt={'PDF gốc trang ' + page}
              onLoad={(e) => measure(e.currentTarget.naturalWidth / e.currentTarget.naturalHeight)}
              onError={() => report('Không đọc được ảnh trang gốc.')}
              style={{
                width: (sideways ? ratio : 1) * 100 + '%',
                transform: 'translate(-50%, -50%) rotate(' + angle + 'deg)',
              }}
            />
          </div>
        )}
      </div>
    </div>
  );
}

type Props = {
  doc: TaiLieuD8;
  ocr: ReturnType<typeof useOcrD8>;
  frozen: boolean;
  editable: boolean;
  hasPreview: boolean;
};
export function SoiOcrTaiLieuD8({ doc, ocr, frozen, editable, hasPreview }: Props) {
  const { config, data, pages, pending, running, busy, changes } = ocr;
  const [selected, select] = useState<number>();
  const [raw, toggle] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  const editor = useRef<HTMLTextAreaElement>(null);
  const [expanded, expand] = useState(false);
  const reading = useRef<HTMLDivElement>(null);
  if (!config) return null;
  if (!data && ocr.failed)
    return (
      <Warning>
        {ocr.error}{' '}
        <button type="button" onClick={ocr.retry}>
          Tải lại tiến độ OCR
        </button>
      </Warning>
    );
  if (!data) return <p role="status">Đang kiểm tra OCR…</p>;
  if (!pages.length) return null;
  const t = pages.find((p) => p.so_trang === selected) ?? pages[0];
  const n = t.so_trang;
  const value = changes[n] ?? source(t);
  const changed = value !== source(t);
  const alerts = t.canh_bao_thuc_the;
  const low = alerts.filter((a) => a.nhan === 'TIN_CAY_THAP');
  const entities = alerts.filter((a) => a.nhan !== 'TIN_CAY_THAP');
  const scores = pages.flatMap((p) => (p.diem_tin_cay_ocr == null ? [] : [p.diem_tin_cay_ocr]));
  const mean = scores.length ? scores.reduce((a, b) => a + b, 0) / scores.length : null;
  const summary = (Object.keys(states) as TrangOcrD8['trang_thai_ocr'][])
    .flatMap((state) => {
      const count = data.trang.filter((p) => p.trang_thai_ocr === state).length;
      const label = state === 'KHONG_CAN' ? 'chữ' : states[state].replace(/^./, (c) => c.toLowerCase());
      return count ? [count + ' trang ' + label] : [];
    })
    .join(' · ');
  const mismatch = pages.find((p) => p.lech_so_hieu);
  const code = mismatch?.canh_bao_thuc_the.find((a) => a.nhan === 'SO_HIEU');
  const job = data.tac_vu;
  const canRun = job?.qua_han || pages.some((p) => ['CHO_OCR', 'LOI_OCR'].includes(p.trang_thai_ocr));
  const readonly = !editable || frozen || busy;
  function locate(a: CanhBaoOcrD8) {
    toggle(false);
    requestAnimationFrame(() => {
      const area = editor.current;
      // Đổi chỉ số ký tự Python sang đơn vị UTF-16 của textarea.
      const chars = Array.from(value);
      const offset = (i: number) => chars.slice(0, i).join('').length;
      if (area) {
        area.focus();
        area.setSelectionRange(offset(a.bat_dau), offset(a.ket_thuc));
      } else if (reading.current?.firstChild) {
        const text = reading.current.firstChild;
        const range = document.createRange();
        range.setStart(text, offset(a.bat_dau));
        range.setEnd(text, offset(a.ket_thuc));
        window.getSelection()?.removeAllRanges();
        window.getSelection()?.addRange(range);
        reading.current.scrollTop +=
          range.getBoundingClientRect().top - reading.current.getBoundingClientRect().top - 36;
      }
    });
  }
  function tag(a: CanhBaoOcrD8, i: number) {
    return (
      <button
        key={i}
        type="button"
        data-kind={a.nhan}
        disabled={changed}
        title="Chọn vị trí trong bản hiệu đính"
        onClick={() => locate(a)}
      >
        {labels[a.nhan]}{' '}
        <b>
          {a.nhan === 'TIN_CAY_THAP'
            ? 'Dòng ' +
              a.dong +
              ' · ' +
              a.diem.toLocaleString('vi-VN', { maximumFractionDigits: 1 }) +
              '/100'
            : a.gia_tri}
        </b>
      </button>
    );
  }
  const retry = (
    <>
      {ocr.failed && (
        <Warning>
          {ocr.error}{' '}
          <button type="button" onClick={ocr.retry}>
            Tải lại tiến độ OCR
          </button>
        </Warning>
      )}
    </>
  );
  return (
    <>
      <div className="ocr-strip" data-pending={!!pending.length}>
        <ScanText size={19} aria-hidden="true" />
        <div className="min-w-0" role="status">
          <strong>{pages.length} trang scan</strong>
          <span> · {summary}</span>
          {mean != null && (
            <span> · Tin cậy TB {mean.toLocaleString('vi-VN', { maximumFractionDigits: 2 })}%</span>
          )}
          {!!pending.length && (
            <p>
              Chưa thể phát hành. Cần soát trang {pending.join(', ')}.
              {doc.trang_thai === 'CHO_RA_SOAT' && ' Hãy yêu cầu người tạo chỉnh sửa.'}
            </p>
          )}
          {ocr.dirty && <p>Còn hiệu đính chưa lưu.</p>}
          {ocr.notice && !hasPreview && <p>{ocr.notice} Hãy tải lại Preview trước khi gửi.</p>}
        </div>
        <button
          type="button"
          aria-haspopup="dialog"
          onClick={() => {
            expand(true);
            toggle(false);
            dialog.current?.showModal();
          }}
        >
          <Expand size={15} />
          {editable ? 'Soi & hiệu đính OCR' : 'Xem đối chiếu OCR'}
        </button>
      </div>
      {!expanded && retry}
      <dialog ref={dialog} className="ocr" aria-label="Soi trang scan" onClose={() => expand(false)}>
        <div className="ocr-toolbar ocr-heading">
          <h3>
            <ScanText size={19} />
            Soi trang scan <span>· {doc.so_hieu}</span>
          </h3>
          <button type="button" onClick={() => dialog.current?.close()}>
            <X size={16} />
            Đóng
          </button>
        </div>
        {expanded && (
          <>
            {retry}
            {editable && (canRun || running) && (
              <div className="ocr-toolbar">
                <button
                  type="button"
                  className="primary"
                  disabled={readonly || !config.tesseract_san_sang || ocr.dirty}
                  onClick={() => ocr.write()}
                >
                  <ScanText size={16} />
                  Chạy OCR cho các trang scan
                </button>
                <p role="status">
                  {running && job
                    ? 'Đã xử lý ' + (job.so_trang_xong + job.so_trang_loi) + '/' + job.tong_so_trang
                    : job?.qua_han
                      ? 'Tác vụ đã quá hạn. Hãy chạy lại.'
                      : config.tesseract_san_sang
                        ? 'Tối đa ' + config.max_trang + ' trang mỗi lượt'
                        : 'Tesseract tiếng Việt chưa sẵn sàng.'}
                </p>
              </div>
            )}
            <div className="ocr-pages" role="group" aria-label="Các trang scan">
              {pages.map((p) => (
                <button
                  type="button"
                  key={p.so_trang}
                  aria-pressed={p === t}
                  onClick={() => {
                    select(p.so_trang);
                    toggle(false);
                  }}
                >
                  Trang {p.so_trang}
                  {changes[p.so_trang] != null && changes[p.so_trang] !== source(p) && ' *'}
                  <span data-state={p.trang_thai_ocr}>{states[p.trang_thai_ocr]}</span>
                  {p.diem_tin_cay_ocr != null && Math.round(p.diem_tin_cay_ocr) + '%'}
                </button>
              ))}
            </div>
            <div className="ocr-grid">
              <PageImage key={n} id={doc.id} page={n} />
              <div className="ocr-edit">
                {mismatch && (
                  <Warning>
                    <b>Lệch số hiệu</b> · Trang {mismatch.so_trang}
                    <br />
                    Khai báo <b>{doc.so_hieu}</b> · OCR đọc được{' '}
                    <b>{code && 'gia_tri' in code && code.gia_tri}</b>
                  </Warning>
                )}
                {t.loi_ocr && <Warning>{t.loi_ocr}</Warning>}
                {t.van_ban_ocr_tho ? (
                  <>
                    <div className="ocr-toolbar">
                      <strong>
                        Độ tin cậy ·{' '}
                        {t.diem_tin_cay_ocr?.toLocaleString('vi-VN', { maximumFractionDigits: 2 })}
                        /100
                      </strong>
                      <button type="button" aria-pressed={raw} onClick={() => toggle(!raw)}>
                        {raw ? 'Về bản hiệu đính' : 'Xem OCR thô'}
                      </button>
                    </div>
                    {!!low.length && (
                      <div className="ocr-tags" aria-label="Dòng có độ tin cậy thấp">
                        {low.map(tag)}
                      </div>
                    )}
                    {!!entities.length && (
                      <details key={n} className="ocr-entities">
                        <summary>Thực thể nhận diện ({entities.length})</summary>
                        <div className="ocr-tags">{entities.map(tag)}</div>
                      </details>
                    )}
                    {!editable ? (
                      <div className="ocr-reading">
                        <strong>
                          {raw
                            ? 'OCR thô'
                            : t.trang_thai_ocr === 'DA_SOAT'
                              ? 'Văn bản đã soát'
                              : 'Văn bản OCR'}
                        </strong>
                        <div ref={reading} tabIndex={0}>
                          {raw ? t.van_ban_ocr_tho : value}
                        </div>
                      </div>
                    ) : (
                      <label>
                        {raw ? 'OCR thô · Chỉ đọc' : 'Văn bản hiệu đính'}
                        <textarea
                          ref={editor}
                          readOnly={raw || readonly}
                          maxLength={100000}
                          rows={10}
                          value={raw ? t.van_ban_ocr_tho : value}
                          onChange={(e) => ocr.change(n, e.target.value)}
                        />
                      </label>
                    )}
                    {changed && <p>Chưa lưu. Các thẻ sẽ cập nhật sau khi lưu.</p>}
                    {editable && !raw && (
                      <div className="flex flex-wrap gap-2">
                        <button
                          type="button"
                          disabled={readonly || !changed || !value.trim()}
                          onClick={() => ocr.write(t)}
                        >
                          <Save size={15} />
                          Lưu hiệu đính
                        </button>
                        <button
                          type="button"
                          className="primary"
                          onClick={() => ocr.write(t, true)}
                          disabled={
                            readonly || !value.trim() || (!changed && t.trang_thai_ocr === 'DA_SOAT')
                          }
                        >
                          <CheckCheck size={16} />
                          Xác nhận đã soát trang này
                        </button>
                      </div>
                    )}
                  </>
                ) : (
                  <p>
                    {running ? 'Đang nhận dạng văn bản tiếng Việt…' : 'Chưa có văn bản OCR cho trang này.'}
                  </p>
                )}
                {ocr.notice && (
                  <div role="status" className="text-emerald-800">
                    {ocr.notice} {!hasPreview && 'Hãy tải lại Preview trước khi gửi.'}
                  </div>
                )}
                {!ocr.failed && ocr.error && <Warning>{ocr.error}</Warning>}
              </div>
            </div>
          </>
        )}
      </dialog>
    </>
  );
}
