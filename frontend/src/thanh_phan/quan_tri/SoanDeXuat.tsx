import { useState } from 'react';
import { qaApi } from '../../dich_vu/dich_vu_api';
import type { NoiDungQA, NguonQA, TinNhanLiveChatDto } from '../../kieu_du_lieu/mo_hinh';

export const input = 'block w-full mt-1 rounded-lg border border-slate-300 p-2 bg-white text-slate-900 font-normal disabled:bg-slate-50';
export const btn = 'rounded-lg px-3 py-2 border border-slate-300 font-semibold hover:border-orange-500 disabled:opacity-40 disabled:cursor-not-allowed';
export const main = btn + ' bg-[#102A50] text-white';
export const loi = (e: any) => typeof e.response?.data?.detail === 'string' ? e.response.data.detail :
  e.response?.status === 422 ? 'Kiểm tra câu hỏi, câu trả lời, khóa và hạn dùng.' : 'Không thể kết nối. Vui lòng tải lại.';

function anDanh(s: string) {
  return s.normalize('NFKC')
    .replace(/[\w.+-]+\s*@\s*[\w.-]+\.[a-z]{2,}/gi, '[email]')
    .replace(/\b\d{2}[a-z]{1,8}\d{3,10}\b|(?:mssv|msv|mã sinh viên)\s*[:#-]?\s*\d{6,12}/gi, '[MSSV]')
    .replace(/(?<!\d)\d(?:[ .-]*\d){11}(?!\d)/g, '[CCCD]')
    .replace(/(?<!\d)(?:\+?84|0)[ .()-]*[235789](?:[ .()-]*\d){8,9}(?!\d)/g, '[SĐT]')
    .replace(/(?:[Ee]m tên là|[Hh]ọ tên|[Tt]ên em là|[Tt]ôi tên là|[Hh]ọ và tên)\s*:?\s*(?:\p{Lu}[\p{L}]+[ \t]*){1,6}/gu, '[họ tên] ');
}

function localTime(iso: string | null) {
  if (!iso) return '';
  const t = new Date(iso);
  return new Date(t.getTime() - t.getTimezoneOffset()*60000).toISOString().slice(0,16);
}

const khoaNhanh = ['K73', 'K74', 'K75', 'K76'];
const tuK76 = Array.from({length: 24}, (_, i) => 'K' + (76 + i));
export const khoaHopLe = (khoa: string) => /^(K\d{2})?$/.test(khoa);

function ChonKhoa({v, onChange}: {v: NoiDungQA; onChange: (khoa: string) => void}) {
  const {khoa} = v.pham_vi_ap_dung;
  const [mode, setMode] = useState(() => !khoa || khoaNhanh.includes(khoa) ? khoa :
    tuK76.includes(khoa) ? 'K76+' : 'khac');
  const mentioned = [...new Set(
    (v.cau_hoi_chuan + '\n' + v.cau_tra_loi_chuan).toUpperCase().match(/\bK\d{2}\b/g) ?? []
  )];
  const mismatch = mentioned.some(code => code !== khoa);
  const valid = khoaHopLe(khoa);
  function select(next: string) {
    setMode(next);
    // Không thể lưu cả khoảng khóa. Chờ chọn một mã hợp lệ trước khi gửi.
    onChange(next === 'khac' || next === 'K76+' ? 'K' : next);
  }
  return <div className="min-w-0 space-y-2">
    <label className="block">Khóa
      <select className={input} value={mode} onChange={e => select(e.target.value)}>
        <option value="">Tất cả</option>
        {khoaNhanh.map(code => <option key={code}>{code}</option>)}
        <option value="K76+">K76+</option>
        <option value="khac">Khác (nhập tay)</option>
      </select>
    </label>
    {mode === 'K76+' && <>
      <select aria-label="Khóa cụ thể từ K76" className={input} value={khoa} onChange={e => onChange(e.target.value)}>
        <option value="K" disabled>Chọn một khóa từ K76</option>
        {tuK76.map(code => <option key={code}>{code}</option>)}
      </select>
      <p className="text-xs font-normal text-slate-600">Mỗi phiếu chỉ áp dụng cho một khóa cụ thể hoặc tất cả.</p>
    </>}
    {mode === 'khac' && <label className="block text-xs">Mã khóa
      <input className={input} value={khoa} placeholder="Ví dụ K72" aria-invalid={!valid}
        onChange={e => onChange('K' + e.target.value.trim().toUpperCase().replace(/^K/, ''))}/>
      {!valid && <span className="text-amber-800">Nhập chữ K và hai chữ số.</span>}
    </label>}
    {mismatch && <p role="status" className="rounded-lg border border-amber-300 bg-amber-50 p-2 text-xs leading-relaxed text-amber-900">
      Nội dung nhắc đến <b>{mentioned.join(', ')}</b>. {valid
        ? <>Phạm vi đang chọn là <b>{khoa || 'Tất cả'}</b>. Hãy kiểm tra lại khóa áp dụng.</>
        : 'Hãy chọn mã khóa phù hợp.'}
    </p>}
  </div>;
}

export function Soan({v, set, locked}: {v: NoiDungQA; set: (n: NoiDungQA) => void; locked?: boolean}) {
  const [term, search] = useState('');
  const [results, show] = useState<NguonQA[]>([]);
  const [msg, notice] = useState('');
  const scope = v.pham_vi_ap_dung;
  const update = (changes: Partial<NoiDungQA>) => set({...v,...changes});
  async function find() {
    try {
      const rows = await qaApi.timNguon(term);
      show(rows);
      notice(rows.length ? 'Chọn đoạn liên quan. Hệ thống kiểm tra lại tệp PDF khi duyệt.' : 'Không có đoạn phù hợp.');
    } catch (e) { notice(loi(e)); }
  }
  return <fieldset disabled={locked} className="min-w-0 space-y-3 text-sm font-medium">
    <label className="block">Câu hỏi dùng chung
      <textarea className={input} value={v.cau_hoi_chuan} maxLength={500} onChange={e=>update({cau_hoi_chuan:e.target.value})}/>
    </label>
    <label className="block">Câu trả lời
      <textarea className={input} rows={4} maxLength={2000} value={v.cau_tra_loi_chuan} onChange={e=>update({cau_tra_loi_chuan:e.target.value})}/>
    </label>
    {!locked && <div className="text-xs">
      <button className={btn} onClick={()=>update({cau_hoi_chuan:anDanh(v.cau_hoi_chuan),cau_tra_loi_chuan:anDanh(v.cau_tra_loi_chuan)})}>
        Gợi ý ẩn tên / MSSV / SĐT
      </button>
      <p className="mt-1 text-slate-500">Hãy đọc lại và xóa mọi chi tiết có thể nhận ra người hỏi.</p>
    </div>}
    <div className="grid gap-3 sm:grid-cols-2">
      <label>Loại kiến thức<select className={input} value={v.loai_kien_thuc}
        onChange={e=>update({loai_kien_thuc:e.target.value as NoiDungQA['loai_kien_thuc']})}>
        <option value="HUONG_DAN_NGHIEP_VU">Hướng dẫn nghiệp vụ</option><option value="QUY_CHE">Quy chế</option>
      </select></label>
      <label>Đối tượng<select className={input} value={v.doi_tuong} onChange={e=>update({doi_tuong:e.target.value})}>
        <option value="SINH_VIEN">Sinh viên</option><option value="THI_SINH">Thí sinh</option>
        <option value="HOC_SINH_THPT">Học sinh THPT</option><option value="GIANG_VIEN">Giảng viên</option>
        <option value="PHU_HUYNH">Phụ huynh</option><option value="KHAC">Khác</option>
      </select></label>
      <ChonKhoa v={v} onChange={khoa=>update({pham_vi_ap_dung:{...scope,khoa}})}/>
      <label>Hệ học<select className={input} value={scope.he} onChange={e=>update({pham_vi_ap_dung:{...scope,he:e.target.value}})}>
        <option value="TAT_CA">Tất cả</option><option value="CHINH_QUY">Chính quy</option>
        <option value="TU_XA">Từ xa</option><option value="VUA_LAM_VUA_HOC">Vừa làm vừa học</option>
      </select></label>
    </div>
    <label className="block">Hạn áp dụng {v.loai_kien_thuc === 'HUONG_DAN_NGHIEP_VU' && '(bắt buộc để duyệt)'}
      <input type="datetime-local" className={input} value={localTime(v.ngay_het_han)}
        onChange={e=>update({ngay_het_han:e.target.value ? new Date(e.target.value).toISOString() : null})}/>
    </label>
    {!locked && <section className="space-y-2">
      <label>Đoạn nguồn {v.loai_kien_thuc === 'QUY_CHE' ? '(bắt buộc)' : '(tùy chọn)'}
        <input className={input} placeholder="Số hiệu văn bản, điều khoản hoặc từ khóa" value={term} onChange={e=>search(e.target.value)}/>
      </label>
      <button className={btn} disabled={term.trim().length<2} onClick={find}>Tìm nguồn</button>
      <p role="status" className="text-xs">{msg}</p>
      <div className="max-h-48 overflow-y-auto">{results.map(r=>
        <button key={r.doan_id} disabled={v.doan_ids.includes(r.doan_id)||v.doan_ids.length>=8}
          className="block w-full p-2 border-t border-slate-200 text-left text-xs hover:bg-slate-50 disabled:opacity-50"
          onClick={()=>update({doan_ids:[...v.doan_ids,r.doan_id]})}>
          <b>+ {r.so_hieu} · {r.dieu_khoan} · tr. {r.so_trang}</b><p>{r.noi_dung}</p>
        </button>)}</div>
      {v.doan_ids.map((id,i)=><button key={id} className={btn+' text-xs mr-2'} onClick={()=>update({doan_ids:v.doan_ids.filter(x=>x!==id)})}>
        Bỏ nguồn {i+1} · {id.slice(0,8)} ×</button>)}
    </section>}
  </fieldset>;
}

export function LuuDeXuat({tin, hoi, dong, xong}: {
  tin: TinNhanLiveChatDto; hoi: TinNhanLiveChatDto[]; dong: ()=>void; xong: ()=>void
}) {
  const [question, choose] = useState(hoi[0]);
  const [v,set] = useState<NoiDungQA>({cau_hoi_chuan:question?.noi_dung || '', cau_tra_loi_chuan:tin.noi_dung,
    loai_kien_thuc:'HUONG_DAN_NGHIEP_VU', doi_tuong:'SINH_VIEN', pham_vi_ap_dung:{khoa:'',he:'TAT_CA'}, ngay_het_han:null, doan_ids:[]});
  const [err,fail] = useState('');
  const [busy,wait] = useState(false);
  async function submit() {
    wait(true);
    try {
      await qaApi.tao({...v, phien_ho_tro_id:tin.phien_ho_tro_id, tin_nhan_hoi_id:question.ma_tin_nhan, tin_nhan_tra_loi_id:tin.ma_tin_nhan});
      xong();
    } catch(e) { fail(loi(e)); wait(false); }
  }
  return <div className="fixed inset-0 z-[100] grid place-items-center bg-slate-950/55 p-3">
    <section role="dialog" aria-modal="true" aria-label="Lưu đề xuất" className="w-full max-w-2xl max-h-[92vh] overflow-auto rounded-2xl bg-white text-sm text-[#102A50]">
      <div className="sticky top-0 bg-white border-b border-slate-200 px-5 py-4 flex items-center justify-between">
        <h3 className="font-bold text-lg">Lưu vào kho chờ duyệt</h3><button disabled={busy} onClick={dong}>Đóng ×</button>
      </div>
      <div className="p-5 space-y-4">
        {question ? <>
          <label className="block">Tin nhắn gốc
            <select className={input} value={question.ma_tin_nhan} onChange={e=>{
              const q = hoi[e.target.selectedIndex]; choose(q); set({...v,cau_hoi_chuan:q.noi_dung});
            }}>{hoi.map(q=><option key={q.ma_tin_nhan} value={q.ma_tin_nhan}>{q.noi_dung.slice(0,110)}</option>)}</select>
          </label>
          <Soan v={v} set={set} locked={busy}/>
          {err && <p role="alert" className="text-red-700">{err}</p>}
          <button className={main} disabled={busy||!khoaHopLe(v.pham_vi_ap_dung.khoa)||!v.cau_hoi_chuan.trim()||!v.cau_tra_loi_chuan.trim()} onClick={submit}>Gửi chờ rà soát</button>
        </> : <p>Trước tin trả lời này chưa có câu hỏi của người học trong phiên.</p>}
      </div>
    </section>
  </div>;
}
