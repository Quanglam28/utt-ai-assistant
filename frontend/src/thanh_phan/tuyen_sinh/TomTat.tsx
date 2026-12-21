import type { Diem, GoiY, PhuongThuc } from '../../dich_vu/tuyen_sinh';
import './TuyenSinh.css';

export const so = (v: number) => Number(v).toLocaleString('vi-VN', { minimumFractionDigits: 1, maximumFractionDigits: 2 });
export const ten = (pt: PhuongThuc) => ({
  HOC_BA: 'Xét học bạ THPT', HSA: 'Đánh giá năng lực HSA', TSA: 'Đánh giá tư duy TSA',
  SPT: 'Đánh giá năng lực SPT', XET_KET_HOP: 'Xét tuyển kết hợp',
} as Record<string, string>)[pt.ma] || pt.ten;

export function TongDiem({ data, max }: { data: Diem; max: number }) {
  return <>
    <div className="ts-total">
      <span>Điểm gốc<strong>{so(data.diem_goc)}</strong></span>
      <span>Ưu tiên<strong>+{so(data.diem_uu_tien)}</strong></span>
      <span>Tổng điểm<strong>{so(data.tong_diem)}<small> / {max}</small></strong></span>
    </div>
    {data.diem_quy_doi_thpt != null && max > 0 &&
      <p>Quy đổi THPT · <b>{so(data.diem_quy_doi_thpt)} / 30</b></p>}
  </>;
}

const labels = { KHA_NANG_CAO: 'Khả năng cao', CAN_NHAC: 'Cân nhắc', THAM_KHAO: 'Tham khảo' };
export function DoiChieu({ items, staff = false, sent = false }: { items: GoiY[]; staff?: boolean; sent?: boolean }) {
  if (!items.length) return <p className="ts-note">Kho dữ liệu chưa có bảng điểm chuẩn riêng phù hợp cho phương thức này. Điểm chỉ để tham khảo. {staff ? 'Cần đối chiếu trực tiếp trước khi tư vấn.' : sent ? 'Hồ sơ đã được chuyển đến cán bộ tuyển sinh UTT để đối chiếu.' : 'Hãy gửi hồ sơ để cán bộ tuyển sinh UTT đối chiếu trực tiếp.'}</p>;
  return <ul className="ts-matches">{items.map(item => <li key={item.ma_nganh}>
    <span className={'ts-pill ' + item.muc}>{labels[item.muc]}</span>
    <b>{item.ten_nganh} · {item.ma_nganh}</b>
    <p>Điểm chuẩn {item.nam} · {so(item.diem_chuan)} ({item.chenh_lech > 0 ? '+' : ''}{so(item.chenh_lech)})</p>
    <small>Nguồn {item.nguon.so_hieu}{item.nguon.trang ? ' · Trang ' + item.nguon.trang : ''}</small>
  </li>)}</ul>;
}
