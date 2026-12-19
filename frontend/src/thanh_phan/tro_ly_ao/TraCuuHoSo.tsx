import React, { useEffect, useState } from 'react';
import { ArrowLeft, CheckCircle2, Clock, Headset, MessageSquareText, Search } from 'lucide-react';
import {
  CauHinh,
  TraCuuHoSo as TraCuuHoSoDto,
  TrangThai,
  loiTuyenSinh,
  trangThai,
  tuyenSinh,
} from '../../dich_vu/tuyen_sinh';
import { TongDiem, ten } from '../tuyen_sinh/TomTat';

interface Props {
  config: CauHinh;
  initialCode?: string;
  initialPhone?: string;
  back: () => void;
  onLiveChat?: () => void;
}

const formatTime = (iso: string) => {
  try {
    return new Date(iso).toLocaleString('vi-VN', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  } catch {
    return iso;
  }
};

function stepIndex(st: TrangThai): number {
  if (st === 'MOI_GUI') return 0;
  if (st === 'DANG_RA_SOAT') return 1;
  return 2;
}

export function TraCuuHoSo({ config, initialCode = '', initialPhone = '', back, onLiveChat }: Props) {
  const [code, setCode] = useState(initialCode);
  const [phone, setPhone] = useState(initialPhone);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<TraCuuHoSoDto | null>(null);

  async function runLookup(targetCode: string, targetPhone: string) {
    const clean = targetCode.trim().toUpperCase();
    if (!clean) {
      setError('Vui lòng nhập mã hồ sơ (ví dụ: HS-UTT-2026-RSNS).');
      return;
    }
    setError('');
    setBusy(true);
    try {
      const data = await tuyenSinh.traCuu(clean, targetPhone);
      setResult(data);
    } catch (e) {
      setResult(null);
      setError(loiTuyenSinh(e));
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    if (initialCode.trim()) {
      setCode(initialCode.trim().toUpperCase());
      void runLookup(initialCode, initialPhone);
    }
  }, [initialCode]);

  const onSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    void runLookup(code, phone);
  };

  const pt = result ? config.phuong_thuc.find((p) => p.ma === result.phuong_thuc) : undefined;
  const activeStep = result ? stepIndex(result.trang_thai) : -1;
  const timelineLabels = [
    'Đã gửi hồ sơ',
    'Cán bộ đang rà soát',
    result?.trang_thai === 'CAN_BO_SUNG'
      ? 'Cần bổ sung'
      : result?.trang_thai === 'DU_DIEU_KIEN_SO_BO'
      ? 'Đủ điều kiện sơ bộ'
      : 'Kết quả / Đã tư vấn',
  ];

  return (
    <section className="ts ts-wizard">
      <div className="ts-step">
        <div className="ts-row">
          <button type="button" className="ts-back" onClick={back}>
            <ArrowLeft size={15} /> Trò chuyện
          </button>
          <b>Tra cứu tiến trình hồ sơ</b>
        </div>
      </div>

      <div className="ts-scroll">
        <div className="ts-stack">
          <form className="ts-stack" onSubmit={onSubmit}>
            <label>
              Mã hồ sơ tuyển sinh *
              <input
                type="text"
                placeholder="VD: HS-UTT-2026-RSNS"
                maxLength={40}
                value={code}
                onChange={(e) => {
                  setCode(e.target.value.toUpperCase());
                  if (error) setError('');
                }}
              />
            </label>
            <label>
              Số điện thoại (tùy chọn — nhập để xem chi tiết điểm)
              <input
                type="tel"
                placeholder="Nhập SĐT đã đăng ký hồ sơ"
                maxLength={30}
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
              />
            </label>
            <button type="submit" className="ts-primary" disabled={busy || !code.trim()}>
              <Search size={15} /> {busy ? 'Đang tra cứu…' : 'Tra cứu hồ sơ'}
            </button>
          </form>

          {error && (
            <div role="alert" className="ts-error">
              {error}
            </div>
          )}

          {result && (
            <div className="ts-stack ts-lookup-card">
              <div className="ts-row">
                <strong>{result.ma_ho_so}</strong>
                <span className={'ts-pill ' + result.trang_thai}>{result.nhan_trang_thai}</span>
              </div>

              <ol className="ts-timeline" aria-label="Tiến trình xét hồ sơ">
                {timelineLabels.map((lbl, idx) => {
                  const done = idx <= activeStep;
                  return (
                    <li key={lbl} className={done ? 'done' : ''}>
                      <span className="ts-dot">
                        {done ? <CheckCircle2 size={14} /> : <Clock size={14} />}
                      </span>
                      <span>{lbl}</span>
                    </li>
                  );
                })}
              </ol>

              {result.ghi_chu_can_bo && (
                <div className="ts-staff-note">
                  <div className="ts-row" style={{ justifyContent: 'flex-start', gap: 6 }}>
                    <MessageSquareText size={15} />
                    <b>Phản hồi từ cán bộ tuyển sinh</b>
                  </div>
                  <p>{result.ghi_chu_can_bo}</p>
                </div>
              )}

              <div className="ts-review">
                {result.da_xac_thuc_sdt && result.ho_ten_che && (
                  <div>
                    <span>Thí sinh</span>
                    <b>{result.ho_ten_che}</b>
                  </div>
                )}
                <div>
                  <span>Phương thức</span>
                  <b>
                    {pt ? ten(pt) : result.phuong_thuc}
                    {result.da_xac_thuc_sdt && result.to_hop_mon ? ` · ${result.to_hop_mon}` : ''}
                  </b>
                </div>
                <div>
                  <span>Nhóm ngành</span>
                  <b>{result.nhom_nganh_quan_tam || 'Chưa chọn'}</b>
                </div>
                <div>
                  <span>Cập nhật gần nhất</span>
                  <b>{formatTime(result.cap_nhat_luc)}</b>
                </div>
                {result.da_xac_thuc_sdt && (
                  <div>
                    <span>Ảnh minh chứng</span>
                    <b>{result.co_anh_minh_chung ? 'Đã đính kèm' : 'Không có'}</b>
                  </div>
                )}
              </div>

              {result.da_xac_thuc_sdt &&
              result.tong_diem !== undefined &&
              result.diem_goc !== undefined &&
              result.diem_uu_tien !== undefined ? (
                <TongDiem
                  data={{
                    diem_goc: result.diem_goc,
                    diem_uu_tien: result.diem_uu_tien,
                    tong_diem: result.tong_diem,
                  }}
                  max={result.thang_diem || pt?.thang_diem || 30}
                />
              ) : (
                <p className="ts-note">
                  Nhập đúng số điện thoại đã đăng ký và bấm <b>Tra cứu hồ sơ</b> để xem chi tiết điểm đã nộp.
                </p>
              )}

              {result.lich_su.length > 0 && (
                <div>
                  <h3 style={{ marginBottom: 6 }}>Lịch sử xử lý</h3>
                  <ol className="ts-history">
                    {result.lich_su.map((h, idx) => (
                      <li key={idx}>
                        <span className={'ts-pill ' + h.trang_thai_moi}>
                          {h.trang_thai_cu ? `${trangThai[h.trang_thai_cu]} → ` : ''}
                          {trangThai[h.trang_thai_moi] || h.trang_thai_moi}
                        </span>
                        <small>{formatTime(h.thoi_gian)}</small>
                        {h.ghi_chu && <p>{h.ghi_chu}</p>}
                      </li>
                    ))}
                  </ol>
                </div>
              )}

              {onLiveChat && (
                <button type="button" className="ts-outline" onClick={onLiveChat}>
                  <Headset size={15} /> Gặp cán bộ tư vấn (Live Chat)
                </button>
              )}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
