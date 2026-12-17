import React, { useState } from 'react';
import { ThongTinTrichDanDto } from '../../kieu_du_lieu/mo_hinh';
import { BookOpen, FileText, CheckCircle2, Info, ChevronDown, ChevronUp } from 'lucide-react';

interface PropsDanhSachNguon {
  danh_sach_trich_dan: ThongTinTrichDanDto[];
}

export const DanhSachNguonTrichDan: React.FC<PropsDanhSachNguon> = ({ danh_sach_trich_dan }) => {
  const [mo_rong_ids, setMoRongIds] = useState<Record<string, boolean>>({});

  if (!danh_sach_trich_dan || danh_sach_trich_dan.length === 0) {
    return null;
  }

  const toggle_mo_rong = (key: string) => {
    setMoRongIds((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const tat_ca_xac_minh_tep_goc = danh_sach_trich_dan.every(
    (n) => Boolean(n.ma_doan) && Boolean(n.da_xac_minh_tep_goc)
  );

  return (
    <div className="mt-3 pt-3 border-t border-slate-100 text-xs text-slate-600">
      <div className="flex items-center gap-1.5 font-semibold text-utt-xanh_dam mb-2">
        <BookOpen className="w-4 h-4 text-utt-cam" />
        <span>
          {tat_ca_xac_minh_tep_goc
            ? `Căn cứ văn bản gốc đã đối chiếu (${danh_sach_trich_dan.length}):`
            : `Nguồn đoạn trích đối chiếu (${danh_sach_trich_dan.length}):`}
        </span>
      </div>

      <div className="space-y-2">
        {danh_sach_trich_dan.map((nguon, idx) => {
          const itemKey = nguon.ma_trich_dan || `${nguon.so_hieu_tai_lieu}_${nguon.so_trang ?? 'na'}_${idx}`;
          const dang_mo = Boolean(mo_rong_ids[itemKey]);
          const co_doan_thuc = Boolean(nguon.ma_doan && nguon.doan_trich_yeu);
          const da_xac_minh_goc = co_doan_thuc && Boolean(nguon.da_xac_minh_tep_goc);

          return (
            <div
              key={itemKey}
              className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 hover:border-utt-xanh_nhat transition-colors"
            >
              <div className="flex items-start justify-between gap-2 font-medium text-slate-800">
                <span className="flex items-start gap-1.5 min-w-0">
                  <FileText className="w-3.5 h-3.5 text-utt-xanh_dam shrink-0 mt-0.5" />
                  <span className="break-words">
                    {nguon.ten_tai_lieu} ({nguon.so_hieu_tai_lieu})
                  </span>
                </span>
                {da_xac_minh_goc ? (
                  <span className="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-semibold bg-emerald-100 text-emerald-800 shrink-0">
                    <CheckCircle2 className="w-3 h-3 mr-0.5" />
                    Nguồn văn bản gốc
                  </span>
                ) : co_doan_thuc ? (
                  <span className="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-semibold bg-amber-100 text-amber-800 shrink-0">
                    <Info className="w-3 h-3 mr-0.5" />
                    Đoạn trích đối chiếu
                  </span>
                ) : (
                  <span className="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-semibold bg-slate-200 text-slate-700 shrink-0">
                    <Info className="w-3 h-3 mr-0.5" />
                    Chỉ có metadata
                  </span>
                )}
              </div>

              <div className="text-slate-500 mt-1 flex flex-wrap items-center gap-x-3 gap-y-0.5">
                {nguon.nhan_phien_ban && <span>Phiên bản: {nguon.nhan_phien_ban}</span>}
                <span>
                  Vị trí: {nguon.so_trang ? `Trang ${nguon.so_trang}` : 'Không xác định được trang'}
                </span>
              </div>

              {nguon.doan_trich_yeu && (
                <div className="mt-1.5">
                  <p
                    className={`text-slate-600 italic bg-white p-2 rounded border border-slate-100 whitespace-pre-line ${
                      dang_mo ? '' : 'line-clamp-3'
                    }`}
                  >
                    "{nguon.doan_trich_yeu}"
                  </p>
                  {nguon.doan_trich_yeu.length > 140 && (
                    <button
                      type="button"
                      onClick={() => toggle_mo_rong(itemKey)}
                      className="mt-1 inline-flex items-center gap-0.5 text-[10.5px] font-semibold text-[#F56600] hover:underline cursor-pointer"
                    >
                      {dang_mo ? (
                        <>
                          <ChevronUp className="w-3 h-3" />
                          <span>Thu gọn trích đoạn</span>
                        </>
                      ) : (
                        <>
                          <ChevronDown className="w-3 h-3" />
                          <span>Xem đầy đủ trích đoạn</span>
                        </>
                      )}
                    </button>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
