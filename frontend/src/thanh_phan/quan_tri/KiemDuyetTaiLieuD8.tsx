import { useEffect, useRef, useState } from 'react';
import { isAxiosError } from 'axios';
import { PhanTichQaAiD8, type AiD8 } from './PhanTichQaAiD8';
import { Check, History, Layers, RefreshCw, Undo2 } from 'lucide-react';
import { apiD8 } from '../../dich_vu/dich_vu_api';
import { SoiOcrTaiLieuD8, useOcrD8 } from './SoiOcrTaiLieuD8';
import type { CauHinhOcrD8 } from '../../kieu_du_lieu/mo_hinh';
import type { TaiLieuD8, TacDongD8, DotD8, NhatKyD8 } from '../../kieu_du_lieu/mo_hinh';
import {
  Badge,
  formatDay,
  types,
  Impact,
  Comparison,
  Extract,
  Warning,
  DocumentHeader,
  status,
  message,
} from './ChiTietTaiLieuD8';

interface Props {
  docs: TaiLieuD8[];
  frozen: boolean;
  admin: boolean;
  lock: () => void;
  done: (text: string, id?: string) => void;
}
const time = (x: string) => new Date(x).toLocaleString('vi-VN');
export function Review({
  ai,
  ocrConfig,
  doc,
  due,
  docs,
  frozen,
  lock,
  admin,
  review,
  update,
  edit,
  done,
}: Props & {
  ai: AiD8 | null;
  doc: TaiLieuD8;
  due: boolean;
  review: boolean;
  update?: () => void;
  edit: (version?: number) => void;
  ocrConfig: CauHinhOcrD8 | null;
}) {
  const [view, setView] = useState<TacDongD8>();
  const [checked, check] = useState(false);
  const [reason, setReason] = useState('');
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const [logs, setLogs] = useState<NhatKyD8[]>();
  const [versions, setVersions] = useState<TaiLieuD8[]>();
  const seq = useRef(0);
  const author = doc.cua_toi;
  const old = docs.find((d) => d.id === doc.cu);
  const pending = doc.trang_thai === 'CHO_RA_SOAT';
  const editable = doc.trang_thai === 'BAN_NHAP' || doc.trang_thai === 'YEU_CAU_CHINH_SUA';
  const ocr = useOcrD8(doc.kho === 'D8' ? doc.id : undefined, ocrConfig, () => {
    seq.current++;
    setView(undefined);
    setBusy(false);
    check(false);
  });
  const version = ocr.data?.phien_ban ?? doc.phien_ban;
  const blocked = ocr.busy || ocr.dirty;
  function report(e: unknown) {
    if (isAxiosError(e) && e.response?.status === 503) lock();
    if (isAxiosError(e) && e.response?.status === 409) {
      setView(undefined);
      check(false);
      setErr(
        '409 · ' +
          message(e) +
          ' Có thể người khác đã xử lý phiếu. Hãy tải lại Preview hoặc làm mới danh sách.',
      );
    } else setErr(message(e));
  }
  async function reload() {
    const rev = ++seq.current;
    setView(undefined);
    check(false);
    setErr('');
    setBusy(true);
    try {
      const result = await apiD8.tacDong(doc.id);
      if (seq.current === rev) setView(result);
    } catch (e) {
      if (seq.current === rev) report(e);
    } finally {
      if (seq.current === rev) setBusy(false);
    }
  }
  useEffect(() => {
    if (due && doc.kho === 'D8' && !frozen) reload();
    return () => {
      seq.current++;
    };
  }, [doc.id, doc.phien_ban, frozen, due]);
  async function run(fn: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    setErr('');
    try {
      await fn();
    } catch (e) {
      report(e);
    } finally {
      setBusy(false);
    }
  }
  function resolve(op: 'yeu-cau-sua' | 'tu-choi') {
    run(async () => {
      await apiD8.xuLy(doc.id, op, doc.phien_ban!, reason.trim());
      done(op === 'yeu-cau-sua' ? 'Đã gửi yêu cầu chỉnh sửa.' : 'Đã từ chối bản nháp.');
    });
  }
  return (
    <div className="min-w-0 space-y-3">
      <section className="doc-header">
        <DocumentHeader doc={doc} old={old}>
          {update && (
            <button className="primary" disabled={frozen || busy} onClick={update}>
              <RefreshCw size={14} />
              Cập nhật / Thay thế
            </button>
          )}
          <button
            disabled={busy}
            onClick={() =>
              run(async () => setVersions(versions ? undefined : await apiD8.phienBan(doc.id)))
            }
          >
            <Layers size={15} />
            Các phiên bản
          </button>
          {admin && doc.kho === 'D8' && (
            <button
              disabled={busy}
              onClick={() => run(async () => setLogs(logs ? undefined : await apiD8.nhatKy(doc.id)))}
            >
              <History size={14} />
              Nhật ký
            </button>
          )}
          {editable && author && (
            <button onClick={() => edit(version)} disabled={busy || frozen || blocked}>
              Sửa nháp
            </button>
          )}
        </DocumentHeader>
        {versions?.map((d) => (
          <p key={d.id}>
            {d.kho} · {d.so_hieu} · v{d.nhan_phien_ban} <Badge doc={d} />
          </p>
        ))}
        {logs?.map((l) => (
          <p key={l.id}>
            {time(l.tao_luc)} · {l.hanh_dong} {l.chi_tiet}
          </p>
        ))}
      </section>
      {doc.kho === 'D8' && (
        <>
          <SoiOcrTaiLieuD8
            doc={doc}
            ocr={ocr}
            frozen={frozen || busy}
            editable={editable && !!author}
            hasPreview={!!view}
          />
          <Extract doc={{ ...doc, phien_ban: version }} />
        </>
      )}
      {doc.cu && <Comparison key={version} id={doc.id} />}
      {due && doc.kho === 'D8' && (
        <>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <strong>{busy ? 'Đang kiểm tra…' : 'Đối chiếu trước khi duyệt'}</strong>
            <button disabled={busy || frozen || blocked} onClick={reload}>
              <RefreshCw size={14} />
              Tải lại Preview
            </button>
          </div>
          {view && !blocked && (
            <Impact view={view} ocr={!!ocrConfig}>
              {ai && <PhanTichQaAiD8 key={view.preview_hash} doc={doc} view={view} ai={ai} frozen={frozen} />}
            </Impact>
          )}
          {!view && frozen && ai && <section><PhanTichQaAiD8 doc={doc} ai={ai} frozen /></section>}
          {pending && author && (
            <Warning>Bạn là người tạo tài liệu. Cần một người khác kiểm duyệt và phát hành.</Warning>
          )}
          {editable && author && (
            <button
              className="primary"
              disabled={!view || frozen || busy || blocked}
              onClick={() =>
                run(async () => {
                  await apiD8.gui(doc.id, view!.phien_ban);
                  done('Đã gửi kiểm duyệt.', doc.id);
                })
              }
            >
              Gửi kiểm duyệt
            </button>
          )}
          {pending && !author && review && (
            <section className="space-y-3">
              <h3>Quyết định kiểm duyệt</h3>
              {!ocrConfig && !!view?.trang_scan.length && (
                <label>
                  <input type="checkbox" checked={checked} onChange={(e) => check(e.target.checked)} /> Tôi
                  đã rà soát các trang scan trên PDF gốc
                </label>
              )}
              <button
                className="primary w-full"
                disabled={
                  busy ||
                  frozen ||
                  !view ||
                  blocked ||
                  !!ocr.pending.length ||
                  (!ocrConfig && !!view.trang_scan.length && !checked)
                }
                onClick={() =>
                  run(async () => {
                    const d = await apiD8.duyet(doc.id, view!, checked);
                    done(
                      status(d) === 'CHO_NGAY_HIEU_LUC'
                        ? 'Đã duyệt. Bắt đầu áp dụng ngày ' + formatDay(d.ngay_hieu_luc)
                        : 'Đã phát hành ' + d.so_hieu + ' thành công.',
                      d.id,
                    );
                  })
                }
              >
                <Check size={16} />
                Duyệt & Phát hành
              </button>
              <label>
                Lý do khi yêu cầu sửa hoặc từ chối
                <textarea
                  rows={2}
                  maxLength={500}
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  placeholder="Nêu rõ phần cần điều chỉnh…"
                />
              </label>
              <div className="flex gap-2 flex-wrap">
                <button disabled={busy || frozen || !reason.trim()} onClick={() => resolve('yeu-cau-sua')}>
                  Yêu cầu sửa
                </button>
                <button
                  className="danger"
                  disabled={busy || frozen || !reason.trim()}
                  onClick={() => resolve('tu-choi')}
                >
                  Từ chối
                </button>
              </div>
            </section>
          )}
        </>
      )}
      {!due && doc.kho === 'D8' && doc.trang_thai === 'DA_PHAT_HANH' && ai && (
        view ? <Impact view={view} ocr={!!ocrConfig}>
          <PhanTichQaAiD8 key={view.preview_hash} doc={doc} view={view} ai={ai} frozen={frozen} />
        </Impact> : <button type="button" disabled={busy || frozen} onClick={reload}>Xem tác động QA</button>
      )}
      {err && <Warning>{err}</Warning>}
    </div>
  );
}

export function Releases({ events, docs, frozen, admin, done, lock }: Props & { events: DotD8[] }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [item, select] = useState<DotD8>();
  const [reason, setReason] = useState('');
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const target = docs.find((d) => d.id === item?.phien_ban_id);
  const deps = docs.filter((d) => target && d.cu === target.id && d.dot_id && !d.hoan_tac_id);
  async function undo() {
    if (!item || !target?.phien_ban || !reason.trim() || frozen || busy || deps.length) return;
    setBusy(true);
    try {
      await apiD8.hoanTac(item.id, target.phien_ban, reason.trim());
      dialog.current?.close();
      done('Đã hoàn tác đợt #' + item.stt + '. Lịch sử được giữ nguyên.');
    } catch (e) {
      if (isAxiosError(e) && e.response?.status === 503) lock();
      setErr(message(e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="space-y-3">
      {!events.length && <section>Chưa có đợt phát hành.</section>}
      {events.map((r) => {
        const d = docs.find((x) => x.id === r.phien_ban_id);
        if (!d) return null;
        return (
          <section key={r.id} className="flex flex-wrap justify-between items-center gap-4">
            <div className="min-w-0 space-y-1">
              <h3>
                #{r.stt} · {d.so_hieu} · v{d.nhan_phien_ban}
              </h3>
              <p>
                {r.hoan_tac_id
                  ? 'Hoàn tác đợt #' + events.find((x) => x.id === r.hoan_tac_id)?.stt
                  : types[d.loai!]}{' '}
                · {time(r.tao_luc)} · {r.nguoi_thuc_hien}
              </p>
              <p>{r.ly_do}</p>
              <code className="text-xs text-slate-500 break-all">{r.id}</code>
            </div>
            <div className="flex flex-wrap gap-3 items-center">
              {r.hoan_tac_id ? <b>Đã hoàn tác</b> : <Badge doc={d} />}
              {admin && !r.hoan_tac_id && !d.hoan_tac_id && (
                <button
                  disabled={frozen}
                  onClick={() => {
                    select(r);
                    setReason('');
                    setErr('');
                    dialog.current?.showModal();
                  }}
                >
                  <Undo2 size={14} />
                  Hoàn tác
                </button>
              )}
            </div>
          </section>
        );
      })}
      <dialog
        ref={dialog}
        className="rounded-2xl p-5 space-y-4 w-[min(94vw,480px)] text-[#102A50] backdrop:bg-slate-900/50"
      >
        <h2>
          Hoàn tác đợt #{item?.stt} · {target?.so_hieu}
        </h2>
        {deps.length ? (
          <Warning>
            Còn đợt phụ thuộc. Hãy hoàn tác{' '}
            {deps.map((d) => d.so_hieu + ' v' + d.nhan_phien_ban).join(', ')} trước.
          </Warning>
        ) : (
          <p>Hệ thống sẽ khôi phục quy tắc áp dụng trước đợt này và tạo thêm một dòng lịch sử.</p>
        )}
        <label>
          Lý do hoàn tác
          <textarea
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            required
            maxLength={500}
            rows={3}
          />
        </label>
        {err && <Warning>{err}</Warning>}
        <div className="flex flex-wrap justify-end gap-2">
          <button disabled={busy} onClick={() => dialog.current?.close()}>
            Hủy
          </button>
          <button
            className="danger"
            disabled={busy || frozen || !reason.trim() || !!deps.length}
            onClick={undo}
          >
            Xác nhận hoàn tác
          </button>
        </div>
      </dialog>
    </div>
  );
}
