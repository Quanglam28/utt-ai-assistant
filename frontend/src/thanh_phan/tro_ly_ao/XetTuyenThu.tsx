import { useRef, useState } from 'react';
import { ArrowLeft, ArrowRight, BookOpen, Brain, Calculator, Check, CircleCheck, ClipboardList,
  Copy, FileImage, GraduationCap, Layers, MessageCircle, Search, Sparkles, X } from 'lucide-react';
import type { ThongTinNguoiDung } from './BieuMauChaoMung';
import { BieuTuongCauUTT } from '../bieu_tuong/LogoUTT';
import { DoiChieu, so, ten, TongDiem } from '../tuyen_sinh/TomTat';
import { Anh, BangDiem, CauHinh, KetQua, loiTuyenSinh, tuyenSinh } from '../../dich_vu/tuyen_sinh';

const steps = ['Chọn phương thức', 'Nhập liệu', 'Xác nhận', 'Kết quả'];
const icons: Record<string, typeof BookOpen> = {
  THPT: GraduationCap, HOC_BA: BookOpen, HSA: ClipboardList, TSA: Brain, SPT: Calculator, XET_KET_HOP: Layers,
};
const hints: Record<string, string> = {
  THPT: 'Ba môn thi tốt nghiệp', HOC_BA: 'Tải ảnh để đọc điểm OCR', HSA: 'Bài thi ĐHQG Hà Nội · 150 điểm',
  TSA: 'Bài thi tư duy · 100 điểm', SPT: 'Ba môn thi · 30 điểm', XET_KET_HOP: 'Điểm đã quy về thang 30',
};
const groups = ['Công nghệ thông tin', 'Kỹ thuật xây dựng', 'Kinh tế', 'Logistics', 'Cơ khí', 'Điện tử viễn thông'];
const subjectMethods = ['THPT', 'HOC_BA', 'SPT'];

interface Props {
  config: CauHinh;
  info?: ThongTinNguoiDung;
  session?: string;
  back: () => void;
  ask: (q: string) => void;
  waiting: boolean;
  onLookup?: (code: string) => void;
}

export function ChaoTuyenSinh({
  chat,
  start,
  lookup,
}: {
  chat: () => void;
  start: () => void;
  lookup?: () => void;
}) {
  return <section className="ts ts-welcome">
    <div>
      <BieuTuongCauUTT className="mx-auto h-14 w-16" mau_sac="#ed6109" />
      <h2>Tư vấn tuyển sinh UTT</h2>
      <p>Xin chào! Tôi có thể giúp gì cho bạn?</p>
      <button className="ts-primary" onClick={chat}><MessageCircle size={17}/>Bắt đầu trò chuyện!</button>
      <article>
        <div className="ts-row"><h3>UTT · Xét tuyển thử</h3><span>MỚI</span></div>
        <p>Nhập điểm hoặc tải ảnh học bạ để tính điểm ưu tiên và gửi hồ sơ tư vấn.</p>
        <button className="ts-link" onClick={start}>Bắt đầu <ArrowRight size={16}/></button>
        <GraduationCap aria-hidden="true" size={100}/>
      </article>
      {lookup && (
        <button type="button" className="ts-outline ts-welcome-lookup" onClick={lookup}>
          <Search size={15}/> Tra cứu tiến trình hồ sơ
        </button>
      )}
    </div>
  </section>;
}

export function XetTuyenThu({ config: c, info, session, back, ask, waiting, onLookup }: Props) {
  const [step, setStep] = useState(0);
  const [method, choose] = useState('');
  const [combo, setCombo] = useState('');
  const [values, setValues] = useState<Record<string,string>>({});
  const [area, setArea] = useState('KV3');
  const [priority, setPriority] = useState('KHONG');
  const [group, setGroup] = useState('');
  const [photo, setPhoto] = useState<Anh>();
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const [result, setResult] = useState<KetQua>();
  const [name, setName] = useState(info?.ho_va_ten === 'Bạn' ? '' : info?.ho_va_ten || '');
  const [phone, setPhone] = useState(info?.so_dien_thoai || '');
  const [mail, setMail] = useState(info?.email || '');
  const [consent, setConsent] = useState(false);
  const [code, setCode] = useState('');
  const [copied, setCopied] = useState(false);
  const scroll = useRef<HTMLDivElement>(null);
  const pt = c.phuong_thuc.find(v => v.ma === method);
  const subjects = subjectMethods.includes(method);
  const keys = subjects ? c.to_hop_mon[combo] || [] : [method];
  const max = subjects ? 10 : pt?.thang_diem || 30;
  const label = (key: string) => c.mon_hoc[key] || (key === 'XET_KET_HOP' ? 'Điểm kết hợp' : key);
  const number = (k: string) => Number(values[k]?.replace(',', '.'));
  const options = Array.from(new Set([...c.nhom_nganh, ...groups]));
  const payload = (): BangDiem => ({
    phuong_thuc: method, to_hop_mon: combo || null, khu_vuc_uu_tien: area, doi_tuong_uu_tien: priority,
    nhom_nganh_quan_tam: group.trim() || null, bang_diem: Object.fromEntries(keys.map(k => [k, number(k)])),
  });

  function go(n: number) {
    setStep(n); setError('');
    if (scroll.current) scroll.current.scrollTop = 0;
  }

  async function read(file: File) {
    setError('');
    if (!/\.(jpe?g|png|webp)$/i.test(file.name) || file.size > 5 * 1024 * 1024) {
      setError('Chọn ảnh PNG, JPG, JPEG hoặc WEBP tối đa 5 MB.'); return;
    }
    setBusy('ocr');
    try {
      const img = await tuyenSinh.doc(file, method, combo);
      setPhoto(img);
      const scores = Object.entries(img.diem_trich_xuat).filter(([k]) => subjects ? k in c.mon_hoc : k === method);
      setValues(old => ({...old, ...Object.fromEntries(scores.map(([k,v]) => [k, String(v)]))}));
    } catch (e) { setError(loiTuyenSinh(e)); }
    finally { setBusy(''); }
  }

  async function next() {
    if (!step) { if (method) go(1); return; }
    if (!keys.length) { setError('Hãy chọn tổ hợp môn.'); return; }
    for (const k of keys) {
      if (!/^\d{1,3}([.,]\d{1,2})?$/.test(values[k] || '') || number(k) > max) {
        setError(label(k) + ' cần điểm từ 0 đến ' + max + ', tối đa hai chữ số thập phân.'); return;
      }
    }
    setBusy('score'); setError('');
    try {
      // Cả hai lần tính đều dùng quy tắc và bảng quy đổi của backend.
      setResult(await tuyenSinh.cham(payload()));
      go(step + 1);
    } catch (e) { setError(loiTuyenSinh(e)); }
    finally { setBusy(''); }
  }

  async function send(e: React.FormEvent) {
    e.preventDefault();
    if (busy || code || !consent) return;
    if (!/^(0|\+84)([35789]\d{8}|2\d{9})$/.test(phone.replace(/[ .-]/g, ''))) {
      setError('Vui lòng kiểm tra số điện thoại Việt Nam.'); return;
    }
    setError(''); setBusy('send');
    try {
      const saved = await tuyenSinh.gui({...payload(), ho_ten: name.trim(), so_dien_thoai: phone.trim(),
        email: mail.trim() || null, dong_y_lien_he: true, ma_tep_tam: photo?.ma_tep_tam,
        phien_chat_id: session && /^[\w-]{1,128}$/.test(session) ? session : undefined});
      setCode(saved.ma_ho_so);
      if (scroll.current) scroll.current.scrollTop = 0;
    } catch (e) { setError(loiTuyenSinh(e)); }
    finally { setBusy(''); }
  }

  function advise() {
    if (!pt || !result) return;
    // Không đưa văn bản tự do, dữ liệu liên hệ hay nội dung OCR vào hội thoại.
    const selected = options.find(g => g.toLowerCase() === group.trim().toLowerCase());
    ask('Với ' + so(result.tong_diem) + '/' + pt.thang_diem + ' điểm theo phương thức ' +
      ten(pt) + ', UTT có thể tư vấn giúp tôi ' + (selected ? 'về nhóm ngành ' + selected : 'chọn nhóm ngành phù hợp') + ' không?');
  }

  return <section className="ts ts-wizard">
    <div className="ts-step">
      <div className="ts-row">
        <button className="ts-back" onClick={back}><ArrowLeft size={15}/> Trò chuyện</button>
        <b>Bước {step + 1}/4 · {steps[step]}</b>
      </div>
      <ol>{steps.map((s,i) => <li key={s} title={s} aria-label={s} aria-current={step === i ? 'step' : undefined}
        className={i <= step ? 'done' : ''}/>)}</ol>
    </div>
    <div className="ts-scroll" ref={scroll}>
      <div className="ts-stack">
        {step === 0 && <>
          <h3>Bạn muốn xét tuyển theo cách nào?</h3>
          <div className="ts-methods">{c.phuong_thuc.map(p => {
            const Icon = icons[p.ma] || BookOpen;
            return <button key={p.ma} aria-pressed={method === p.ma} onClick={() => {
              if (p.ma !== method) { choose(p.ma); setCombo(''); setValues({}); setPhoto(undefined); }
            }}>
              <Icon size={20}/>{method === p.ma && <CircleCheck size={16}/>}
              <b>{ten(p)}</b><small>{hints[p.ma] || 'Thang điểm ' + p.thang_diem}</small>
            </button>;
          })}</div>
        </>}
        {step === 1 && pt && <fieldset disabled={!!busy} className="ts-stack">
          <h3>{ten(pt)}</h3>
          {subjects && <label>Tổ hợp môn<select value={combo} onChange={e => setCombo(e.target.value)}>
            <option value="">Chọn tổ hợp môn</option>
            {Object.entries(c.to_hop_mon).map(([k,v]) => <option key={k} value={k}>{k} · {v.map(label).join(', ')}</option>)}
          </select></label>}
          <div className="ts-upload">
            {photo ? <>
              <div className="ts-row"><b>Đã đính kèm ảnh</b><button onClick={() => {setPhoto(undefined); setError('');}}><X size={14}/> Gỡ ảnh</button></div>
              <p>{Object.entries(photo.diem_trich_xuat).map(([k,v]) => label(k) + ' ' + so(v)).join(' · ') || 'Không đọc được điểm. Bạn có thể nhập tay.'}</p>
              <small>Vui lòng kiểm tra và chỉnh lại điểm nếu ảnh mờ trước khi tiếp tục. Ảnh tạm có hiệu lực {photo.het_han_sau_giay / 60} phút.</small>
            </> : <>
              <label className="ts-link"><FileImage size={17}/>{busy === 'ocr' ? 'Đang đọc ảnh…' : 'Tải ảnh học bạ / bảng điểm'}
                <input className="sr-only" type="file" accept=".png,.jpg,.jpeg,.webp" onChange={e => {
                  const f = e.target.files?.[0]; e.target.value = ''; if (f) void read(f);
                }}/>
              </label>
              <small>OCR nội bộ · PNG, JPG, JPEG, WEBP ≤ 5 MB · Tùy chọn</small>
            </>}
          </div>
          {method === 'HOC_BA' && <p>Nhập điểm trung bình từng môn của cả ba năm lớp 10, 11 và 12.</p>}
          <div className="ts-fields">{keys.map(k => <label key={k}>{label(k)}{!subjects && ' / ' + max}
            <input inputMode="decimal" placeholder={'0 – ' + max} value={values[k] || ''} maxLength={6}
              onChange={e => setValues({...values, [k]: e.target.value})}/>
          </label>)}</div>
          <div className="ts-fields">
            <label>Khu vực ưu tiên<select value={area} onChange={e => setArea(e.target.value)}>
              {Object.keys(c.khu_vuc_uu_tien).map(k => <option key={k}>{k}</option>)}
            </select></label>
            <label>Đối tượng ưu tiên<select value={priority} onChange={e => setPriority(e.target.value)}>
              {Object.keys(c.doi_tuong_uu_tien).map(k => <option value={k} key={k}>{k === 'KHONG' ? 'Không ưu tiên' : k}</option>)}
            </select></label>
          </div>
          <label>Nhóm ngành quan tâm<input list="ts-groups" placeholder="Chọn hoặc nhập nhóm ngành" value={group}
            maxLength={150} onChange={e => setGroup(e.target.value)}/></label>
          <datalist id="ts-groups">{options.map(g => <option key={g} value={g}/>)}</datalist>
        </fieldset>}
        {step === 2 && pt && result && <>
          <h3>{ten(pt)} {combo && '· ' + combo}</h3>
          <div className="ts-review">
            {keys.map(k => <div key={k}><span>{label(k)}</span><b>{so(number(k))}</b></div>)}
            <div><span>Ưu tiên</span><b>{area} · {priority === 'KHONG' ? 'Không ưu tiên' : priority}</b></div>
            <div><span>Nhóm ngành</span><b>{group || 'Chưa chọn'}</b></div>
            <div><span>Ảnh minh chứng</span><b>{photo ? 'Đã đính kèm' : 'Không có'}</b></div>
          </div>
          <TongDiem data={result} max={pt.thang_diem}/>
          <p>Điểm ưu tiên giảm dần từ 22,5 trên thang 30. Chưa tính điểm cộng, chứng chỉ và điều kiện bổ sung.</p>
        </>}

        {step === 3 && result && pt && <>
          {code && <div className="ts-saved" role="status"><Check size={20}/> Đã gửi hồ sơ cho UTT
            <button onClick={async () => {
              try { await navigator.clipboard.writeText(code); setCopied(true); }
              catch { setError('Hãy chọn mã hồ sơ để sao chép thủ công.'); }
            }}><strong>{code}</strong><Copy size={14}/>{copied ? 'Đã chép' : 'Sao chép mã'}</button>
            {onLookup && <button type="button" className="ts-link" onClick={() => onLookup(code)}>
              <Search size={14}/> Xem tiến trình hồ sơ <ArrowRight size={14}/>
            </button>}
          </div>}
          <h3>{ten(pt)} {combo && '· ' + combo}</h3>
          <TongDiem data={result} max={pt.thang_diem}/>
          <DoiChieu sent={!!code} items={result.chua_co_diem_chuan_rieng ? [] : result.goi_y}/>
          <button className="ts-outline" onClick={advise} disabled={waiting || !!busy}>
            <Sparkles size={16}/>{waiting ? 'Đang chờ trả lời…' : 'Hỏi AI tư vấn thêm ngành này'}
          </button>
          {!code && <form className="ts-stack" onSubmit={send}>
            <h3>Gửi hồ sơ để cán bộ tuyển sinh UTT rà soát</h3>
            <label>Họ tên<input required minLength={2} maxLength={150} autoComplete="name" value={name} onChange={e => setName(e.target.value)}/></label>
            <label>Số điện thoại<input type="tel" required maxLength={30} autoComplete="tel" value={phone} onChange={e => setPhone(e.target.value)}/></label>
            <label>Email (tùy chọn)<input type="email" autoComplete="email" maxLength={150} value={mail} onChange={e => setMail(e.target.value)}/></label>
            <label className="ts-consent"><input type="checkbox" required checked={consent} onChange={e => setConsent(e.target.checked)}/>
              Tôi đồng ý để cán bộ tuyển sinh UTT liên hệ tư vấn.</label>
            <p>Đây là hồ sơ xét tuyển thử để cán bộ UTT rà soát và tư vấn chọn nguyện vọng, không thay thế đăng ký nguyện vọng chính thức trên Cổng của Bộ GD&amp;ĐT.</p>
            <button className="ts-primary" disabled={!consent || !!busy}>{busy ? 'Đang gửi…' : 'Gửi hồ sơ'}</button>
          </form>}
        </>}
      </div>
    </div>
    {error && <div role="alert" className="ts-error">{error}</div>}
    <div className="ts-actions">
      {step > 0 && !code && <button disabled={!!busy} onClick={() => go(step - 1)}>Quay lại</button>}
      {step < 3 && <button className="ts-primary" disabled={!method || !!busy} onClick={next}>
        {busy === 'score' ? 'Đang tính…' : step === 2 ? 'Xem kết quả xét tuyển thử' : 'Tiếp tục'} <ArrowRight size={15}/>
      </button>}
      {code && <button onClick={() => {
        setCode(''); setCopied(false); setPhoto(undefined); setConsent(false); go(0);
      }}>Xét tuyển lại</button>}
      {step === 3 && <button className="ts-link" onClick={back}>Về trò chuyện <ArrowRight size={15}/></button>}
    </div>
  </section>;
}
