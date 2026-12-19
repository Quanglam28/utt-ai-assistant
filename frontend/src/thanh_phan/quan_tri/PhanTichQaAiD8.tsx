import { useState } from 'react';
import { ChevronDown, LoaderCircle, Sparkles } from 'lucide-react';
import { isAxiosError } from 'axios';
import { apiD8 } from '../../dich_vu/dich_vu_api';
import type { CauHinhAiD8, NhanAiD8, TacDongD8, TaiLieuD8 } from '../../kieu_du_lieu/mo_hinh';

export type AiD8 = { config: CauHinhAiD8; refresh: () => void };
const labels: Record<NhanAiD8, string> = {
  MAU_THUAN_TRUC_TIEP: 'Mâu thuẫn trực tiếp',
  CAN_BO_SUNG_PHAM_VI: 'Cần bổ sung phạm vi',
  KHONG_DOI_RO_RANG: 'Chưa đổi rõ',
};
const priority = Object.keys(labels) as NhanAiD8[];

export function unavailable(config: CauHinhAiD8) {
  if (config.san_sang) return '';
  if (config.ghi_chu_ai) return config.ghi_chu_ai;
  if (config.han_muc?.trang_thai === 'TAM_DUNG_429') return 'Đang chờ hạn mức AI được cấp lại.';
  return 'AI tạm hết hạn mức. Vui lòng thử lại sau.';
}

type Props = { doc: TaiLieuD8; view?: TacDongD8; ai: AiD8; frozen: boolean };

export function PhanTichQaAiD8({ doc, view, ai, frozen }: Props) {
  const [rows, setRows] = useState(view?.tac_dong_qa_ai || []);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState('');
  const ids = view ? [...view.qa_ids, ...view.de_xuat_ids] : [];
  const byId = new Map(rows.map(row => [row.qa_id || row.de_xuat_id, row]));
  const rank = (id: string) => {
    const row = byId.get(id);
    return row ? priority.indexOf(row.nhan_ai) : priority.length;
  };
  const next = ids.findIndex(id => !byId.has(id));
  const summary = priority.map(label => {
    const count = rows.filter(row => row.nhan_ai === label).length;
    return count ? count + ' ' + labels[label].toLowerCase() : '';
  }).filter(Boolean).join(' · ');
  const disabled = frozen ? 'Kho tri thức đang đóng băng.'
    : doc.trang_thai === 'DA_PHAT_HANH' ? 'Tài liệu đã phát hành.'
    : ai.config.la_dich_vu_ngoai && doc.pham_vi_truy_cap !== 'CONG_KHAI'
      ? 'Tài liệu nội bộ không gửi ra API AI bên ngoài'
    : !ids.length ? 'Không có QA bị tác động.'
    : unavailable(ai.config);

  async function analyze() {
    if (!view || busy || disabled) return;
    setBusy(true);
    setNotice('');
    try {
      // Mỗi lần bấm chỉ xử lý một lô. Không thay Preview hay trạng thái duyệt.
      const result = await apiD8.phanTichQa(doc.id, Math.max(0, next));
      if (result.preview_hash !== view.preview_hash) {
        setNotice('Tác động đã thay đổi. Hãy tải lại Preview.');
        return;
      }
      for (const row of result.tac_dong_qa_ai) byId.set(row.qa_id || row.de_xuat_id, row);
      setRows(Array.from(byId.values()));
    } catch (e) {
      const response = isAxiosError(e) ? e.response : undefined;
      setNotice(response?.status === 409 ? 'Tác động đã thay đổi. Hãy tải lại Preview.'
        : typeof response?.data?.detail === 'string' ? response.data.detail
        : 'Chưa phân tích được. Bạn vẫn có thể rà soát thủ công.');
    } finally {
      setBusy(false);
      ai.refresh();
    }
  }

  return (
    <div className="ai-qa">
      <div className="ai-toolbar">
        <h3>QA bị tác động{ids.length > 0 && ' (' + ids.length + ')'}</h3>
        <button type="button" className="primary" disabled={busy || !!disabled} onClick={analyze} aria-busy={busy}>
          {busy ? <LoaderCircle size={15} className="animate-spin" /> : <Sparkles size={15} />}
          {busy ? 'Đang phân tích…' : !rows.length ? 'Phân tích QA bằng AI'
            : next >= 0 ? 'Phân tích tiếp bằng AI' : 'Phân tích lại bằng AI'}
        </button>
      </div>
      <div role="status" className="ai-info">
        {(disabled || notice) && <p>{disabled || notice}</p>}
        {summary && <><strong>{summary}</strong><p>AI chỉ gợi ý — cán bộ tự rà soát và xác nhận</p></>}
      </div>
      <ul>
        {ids.slice().sort((a, b) => rank(a) - rank(b)).map(id => {
          const row = byId.get(id);
          return (
            <li key={id}>
              <div className="ai-question">
                <b>{view?.cau_hoi[id] || id}</b>
                {row && <span className="ai-label" data-label={row.nhan_ai}>{labels[row.nhan_ai]}</span>}
              </div>
              {row ? <>
                <p className="ai-reason" title={row.ly_do_ai}>{row.ly_do_ai}</p>
                <details key={row.phan_tich_ai_luc}>
                  <summary>Xem trích dẫn đối chiếu (Trang {row.so_trang_doi_chieu_ai}) <ChevronDown size={14} /></summary>
                  <blockquote>{row.trich_dan_doan_moi_ai}</blockquote>
                </details>
              </> : <small>{view?.qa_ids.includes(id) ? 'QA nền D6' : 'Đề xuất D7'}</small>}
            </li>
          );
        })}
      </ul>
    </div>
  );
}
