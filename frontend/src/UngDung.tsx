import React from 'react';
import { TrangChu } from './trang/TrangChu';
import { BangDieuKhienCanBo } from './trang/BangDieuKhienCanBo';

export const UngDung: React.FC = () => {
  const duongDan = typeof window !== 'undefined' ? window.location.pathname : '/';
  if (duongDan === '/can-bo' || duongDan.startsWith('/can-bo/')) {
    return <BangDieuKhienCanBo />;
  }
  return <TrangChu />;
};
