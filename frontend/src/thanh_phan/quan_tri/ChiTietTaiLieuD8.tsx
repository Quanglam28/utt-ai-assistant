import React, { useEffect, useState } from 'react';
import { AlertTriangle, FileCheck2, FileText, ShieldCheck } from 'lucide-react';
import { isAxiosError } from 'axios';
import { apiD8 } from '../../dich_vu/dich_vu_api';
import type { LoaiD8, HeD8, TaiLieuD8, SoSanhD8, TacDongD8, TrichXuatD8 } from '../../kieu_du_lieu/mo_hinh';

export const types: Record<LoaiD8, string> = {
  THEM_MOI: 'Thêm tài liệu mới',
  THAY_THE_TOAN_BO: 'Thay thế toàn bộ',
  SUA_DOI_MOT_PHAN: 'Sửa đổi một phần theo khóa/hệ',
  DINH_CHINH_PDF: 'Đính chính PDF cùng số hiệu',
};
export const systems: Record<HeD8, string> = {
  TAT_CA: 'Tất cả',
  CHINH_QUY: 'Chính quy',
  TU_XA: 'Từ xa',
  VLVH: 'Vừa làm vừa học',
  LIEN_THONG: 'Liên thông',
};
export const targets: Record<string, string> = {
  TAT_CA: 'Tất cả',
  SINH_VIEN: 'Sinh viên',
  THI_SINH: 'Thí sinh',
  HOC_SINH_THPT: 'Học sinh THPT',
  PHU_HUYNH: 'Phụ huynh',
  GIANG_VIEN: 'Giảng viên',
  CAN_BO: 'Cán bộ',
  KHAC: 'Khác',
};
export const topics: Record<string, string> = {
  QUY_CHE: 'Quy chế',
  DAO_TAO: 'Đào tạo',
  HOC_PHI: 'Học phí',
  TUYEN_SINH: 'Tuyển sinh',
  HO_TRO: 'Hỗ trợ sinh viên',
  KHAC: 'Khác',
};
export const labels: Record<string, string> = {
  BAN_NHAP: 'Bản nháp',
  CHO_RA_SOAT: 'Chờ duyệt',
  YEU_CAU_CHINH_SUA: 'Yêu cầu sửa',
  TU_CHOI: 'Từ chối',
  DA_THU_HOI: 'Đã thu hồi',
  DA_XAC_MINH_HIEU_LUC: 'Đang hiệu lực',
  CHO_NGAY_HIEU_LUC: 'Chờ đến ngày hiệu lực',
  HET_HIEU_LUC: 'Hết hiệu lực',
  CHUA_XAC_MINH: 'Chưa xác minh',
  CO_MAU_THUAN: 'Có mâu thuẫn',
};
export function status(d: TaiLieuD8) {
  return d.trang_thai_hieu_luc || d.trang_thai || 'CHUA_XAC_MINH';
}
export const formatDay = (s?: string | null) =>
  s ? s.slice(0, 10).split('-').reverse().join('/') : 'Chưa ghi ngày';
export const options = (map: Record<string, string>) =>
  Object.entries(map).map(([v, l]) => (
    <option key={v} value={v}>
      {l}
    </option>
  ));
export function message(e: unknown) {
  if (!isAxiosError(e)) return e instanceof Error ? e.message : 'Không thể hoàn tất thao tác.';
  const detail = e.response?.data?.detail;
  return e.response?.status === 503
    ? 'Kho tri thức đang đóng băng. Các thao tác ghi đã bị khóa.'
    : typeof detail === 'string'
      ? detail
      : e.response?.status === 422
        ? 'Kiểm tra lại thông tin, ngày và phạm vi áp dụng.'
        : 'Không kết nối được kho tài liệu. Hãy thử lại.';
}
export function Warning({ children }: { children: React.ReactNode }) {
  return (
    <div
      role="alert"
      className="flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 p-3 text-amber-900"
    >
      <AlertTriangle size={16} className="shrink-0 mt-0.5" />
      <div>{children}</div>
    </div>
  );
}
export function Badge({ doc }: { doc: TaiLieuD8 }) {
  const code = status(doc);
  return (
    <span
      className={
        'inline-flex rounded-md px-2 py-1 text-[11px] font-semibold ' +
        (code === 'DA_XAC_MINH_HIEU_LUC'
          ? 'bg-emerald-50 text-emerald-800'
          : /CHO|SUA/.test(code)
            ? 'bg-amber-50 text-amber-900'
            : 'bg-slate-100 text-slate-600')
      }
    >
      {labels[code] || code}
    </span>
  );
}
export function Hash({ title, value }: { title: string; value: string }) {
  return (
    <div className="mt-2 text-xs text-slate-500">
      {title} <code className="block mt-1 break-all select-all">{value}</code>
    </div>
  );
}
export function Impact({ view, ocr = false }: { view: TacDongD8; ocr?: boolean }) {
  const ids = [...view.qa_ids, ...view.de_xuat_ids];
  return (
    <section className="space-y-3">
      <h3>
        <ShieldCheck size={18} />
        Xem trước tác động
      </h3>
      <div className="grid grid-cols-2 xl:grid-cols-4 gap-2">
        {[
          [view.qa_ids.length, 'QA nền D6'],
          [view.de_xuat_ids.length, 'Đề xuất D7'],
          [view.so_lien_ket + view.so_lien_ket_d7, 'Liên kết cần rà soát'],
          [view.so_trich_dan, 'Trích dẫn được giữ'],
        ].map(([n, l]) => (
          <div key={l} className="p-3 rounded-xl bg-slate-50 border border-slate-200">
            <strong className="block text-xl text-[#102A50]">{n}</strong>
            <span className="text-xs text-slate-600">{l}</span>
          </div>
        ))}
      </div>
      {ids.length > 0 ? (
        <details open>
          <summary>Câu hỏi liên quan ({ids.length})</summary>
          <ul className="max-h-48 overflow-y-auto divide-y">
            {ids.map((id) => (
              <li key={id} title={id} className="py-2">
                <b>{view.qa_ids.includes(id) ? 'D6' : 'D7'}</b> · {view.cau_hoi[id] || id}
              </li>
            ))}
          </ul>
        </details>
      ) : (
        <p>Không có câu hỏi đang dẫn phiên bản này.</p>
      )}
      {!ocr && !!view.trang_scan.length && (
        <Warning>
          Trang {view.trang_scan.join(', ')} có dưới 50 ký tự. Hãy kiểm tra PDF gốc trước khi duyệt.
        </Warning>
      )}
      <Hash title="Mã đối chiếu · preview_hash" value={view.preview_hash} />
    </section>
  );
}

export function Comparison({ id }: { id: string }) {
  const [diff, setDiff] = useState<SoSanhD8>();
  const [err, setErr] = useState('');
  const [open, setOpen] = useState(false);
  async function toggle() {
    setOpen(!open);
    if (!open && !diff)
      try {
        setErr('');
        setDiff(await apiD8.soSanh(id));
      } catch (e) {
        setErr(message(e));
      }
  }
  return (
    <section>
      <button type="button" onClick={toggle} aria-expanded={open}>
        So sánh hai phiên bản
      </button>
      {open &&
        (err ? (
          <Warning>{err}</Warning>
        ) : !diff ? (
          <p>Đang so sánh…</p>
        ) : (
          <>
            {(['trang', 'doan'] as const).map((k) => (
              <div key={k} className="mt-4 space-y-2">
                <b>
                  {k === 'trang' ? 'Trang' : 'Đoạn'} thay đổi ({diff[k].length})
                </b>
                {diff[k].map((p, i) => (
                  <div key={i} className="grid sm:grid-cols-2 gap-2">
                    {[p.cu, p.moi].map((s, n) => (
                      <div
                        key={n}
                        className={
                          'p-3 rounded-lg whitespace-pre-line ' + (n ? 'bg-emerald-50' : 'bg-rose-50')
                        }
                      >
                        <strong className="block mb-1">
                          {n ? 'Bản mới' : 'Bản cũ'} ·{' '}
                          {'so_trang' in p ? 'Trang ' + p.so_trang : 'Đoạn ' + p.thu_tu}
                        </strong>
                        {s ?? 'Không có nội dung'}
                      </div>
                    ))}
                  </div>
                ))}
              </div>
            ))}
          </>
        ))}
    </section>
  );
}

export function DocumentHeader({
  doc,
  old,
  children,
}: {
  doc: TaiLieuD8;
  old?: TaiLieuD8;
  children: React.ReactNode;
}) {
  const [err, setErr] = useState('');
  async function openPdf() {
    setErr('');
    try {
      const url = URL.createObjectURL(await apiD8.pdf(doc.id));
      const a = document.createElement('a');
      a.href = url;
      a.target = '_blank';
      a.rel = 'noopener';
      a.click();
      window.setTimeout(() => URL.revokeObjectURL(url), 120000);
    } catch (e) {
      setErr(message(e));
    }
  }
  return (
    <>
      <div className="flex flex-wrap justify-between items-center gap-2">
        <span className="font-bold text-blue-800">
          {doc.kho} · {doc.so_hieu} · v{doc.nhan_phien_ban}
        </span>
        <Badge doc={doc} />
      </div>
      <h2>{doc.tieu_de}</h2>
      <p>
        {doc.loai ? types[doc.loai] : 'Tài liệu nền'}
        {old ? ' · Bản gốc ' + old.so_hieu + ' v' + old.nhan_phien_ban : ''}
      </p>
      <div className="doc-actions">
        {children}
        {doc.kho === 'D8' && (
          <button type="button" onClick={openPdf}>
            <FileCheck2 size={15} />
            Xem PDF gốc
          </button>
        )}
      </div>
      {err && <Warning>{err}</Warning>}
      <dl className="doc-metadata">
        {Object.entries({
          'Bắt đầu áp dụng': formatDay(doc.ngay_hieu_luc),
          'Ngày ban hành': formatDay(doc.ngay_ban_hanh),
          Khóa:
            doc.khoa_tu || doc.khoa_den
              ? [doc.khoa_tu ? 'Từ K' + doc.khoa_tu : '', doc.khoa_den ? 'đến K' + doc.khoa_den : ''].join(
                  ' ',
                )
              : doc.kho === 'D6'
                ? 'Theo văn bản'
                : 'Tất cả',
          'Hệ đào tạo': doc.he_dao_tao ? systems[doc.he_dao_tao] : 'Theo văn bản',
          'Chủ đề':
            (doc.chu_de ? [doc.chu_de] : doc.chu_de_d6 || []).map((x) => topics[x] || x).join(', ') ||
            'Chưa phân loại',
          'Đối tượng':
            (doc.doi_tuong ? [doc.doi_tuong] : doc.doi_tuong_d6 || [])
              .map((x) => targets[x] || x)
              .join(', ') || 'Theo văn bản',
          'Quyền truy cập':
            doc.pham_vi_truy_cap === 'CONG_KHAI'
              ? 'Công khai'
              : doc.pham_vi_truy_cap === 'NOI_BO_CAN_BO'
                ? 'Nội bộ cán bộ'
                : 'Nội bộ giảng viên',
          'Đơn vị ban hành': doc.don_vi_ban_hanh || 'Theo văn bản',
        }).map(([k, v]) => (
          <div key={k}>
            <dt>{k}</dt>
            <dd>{v}</dd>
          </div>
        ))}
      </dl>
      {doc.dieu_khoan && (
        <p>
          <b>Sửa đổi</b> · {doc.dieu_khoan}
        </p>
      )}
    </>
  );
}

export function Extract({ doc }: { doc: TaiLieuD8 }) {
  const [data, setData] = useState<TrichXuatD8>();
  const [err, setErr] = useState('');
  useEffect(() => {
    let live = true;
    apiD8
      .trichXuat(doc.id)
      .then((x) => {
        if (live) setData(x);
      })
      .catch((e) => {
        if (live) setErr(message(e));
      });
    return () => {
      live = false;
    };
  }, [doc.id, doc.phien_ban]);
  return (
    <section className="space-y-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3>
          <FileText size={17} />
          Nội dung trích xuất
        </h3>
      </div>
      {err && <Warning>{err}</Warning>}
      {data && (
        <>
          <details>
            <summary>Trang đã đọc ({data.trang.length})</summary>
            {data.trang.map((t) => (
              <p key={t.so_trang}>
                <b>Trang {t.so_trang}</b> {t.canh_bao_scan && ' · Cần rà soát'}
                <br />
                {t.van_ban_hieu_dinh ?? (t.van_ban_tho || 'Không có văn bản')}
              </p>
            ))}
          </details>
          <details>
            <summary>Đoạn trích ({data.doan.length})</summary>
            {data.doan.map((t) => (
              <p key={t.id}>
                <b>
                  Đoạn {t.thu_tu} · Trang {t.so_trang}
                </b>
                <br />
                {t.noi_dung}
              </p>
            ))}
          </details>
        </>
      )}
      {doc.sha256 && <Hash title="SHA-256" value={doc.sha256} />}
    </section>
  );
}
