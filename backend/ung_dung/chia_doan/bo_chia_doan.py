"""
Module phân đoạn (Chunking) văn bản quy chế tiếng Việt.
Hỗ trợ cả 2 chiến lược bắt buộc của Đề tài 04:
1. Phân đoạn độ dài cố định kèm độ chồng lấn (Fixed-size Chunking with Overlapping).
2. Phân đoạn theo cấu trúc ranh giới quy phạm học vụ (Semantic Boundary Điều/Khoản).
Bảo toàn nghiêm ngặt metadata: mã tài liệu, nhãn phiên bản, số trang và tiêu đề mục.
"""

import re
from typing import List, Dict, Any


class ChiaDoanTaiLieu:
    """Lớp xử lý băm đoạn văn bản quy chế cho pipeline RAG."""

    @staticmethod
    def chia_doan_co_dinh(
        danh_sach_trang: List[Dict[str, Any]],
        kich_thuoc_doan: int = 500,
        do_chong_lan: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Chiến lược 1: Chia đoạn theo độ dài ký tự cố định kèm độ chồng lấn (Overlapping).
        Bảo toàn số trang xuất xứ của từng đoạn.
        """
        cac_doan = []
        thu_tu = 1

        for muc_trang in danh_sach_trang:
            so_trang = muc_trang.get("so_trang")
            van_ban = muc_trang.get("van_ban", "")
            if not van_ban:
                continue

            vi_tri_dau = 0
            do_dai = len(van_ban)

            while vi_tri_dau < do_dai:
                vi_tri_cuoi = min(vi_tri_dau + kich_thuoc_doan, do_dai)
                noi_dung_doan = van_ban[vi_tri_dau:vi_tri_cuoi].strip()

                if noi_dung_doan:
                    cac_doan.append({
                        "thu_tu_doan": thu_tu,
                        "noi_dung": noi_dung_doan,
                        "so_trang": so_trang,
                        "duong_dan_tieu_de": f"Trang {so_trang}",
                        "so_luong_token": len(noi_dung_doan.split())
                    })
                    thu_tu += 1

                if vi_tri_cuoi >= do_dai:
                    break
                vi_tri_dau += (kich_thuoc_doan - do_chong_lan)

        return cac_doan

    @staticmethod
    def chia_doan_theo_dieu_khoan(
        danh_sach_trang: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Chiến lược 2: Chia đoạn theo cấu trúc văn bản quy phạm học vụ (Điều X, Khoản Y, Mục Z).
        Rất phù hợp với quy chế đào tạo tín chỉ UTT.
        """
        cac_doan = []
        thu_tu = 1
        mau_dieu = re.compile(r"(Điều\s+\d+[\.:\s]+[^\n\.]+)", re.IGNORECASE)

        for muc_trang in danh_sach_trang:
            so_trang = muc_trang.get("so_trang")
            van_ban = muc_trang.get("van_ban", "").strip()
            if not van_ban:
                continue

            vi_tri_khop = [m.start() for m in mau_dieu.finditer(van_ban)]
            if not vi_tri_khop:
                # Nếu trang không chứa từ khóa "Điều X", lấy trọn vẹn trang
                cac_doan.append({
                    "thu_tu_doan": thu_tu,
                    "noi_dung": van_ban,
                    "so_trang": so_trang,
                    "duong_dan_tieu_de": f"Nội dung Trang {so_trang}",
                    "so_luong_token": len(van_ban.split())
                })
                thu_tu += 1
                continue

            # Thêm vị trí cuối cùng của văn bản
            cac_diem_cat = vi_tri_khop + [len(van_ban)]
            
            # Nếu phần đầu trang trước Điều đầu tiên có nội dung dẫn nhập
            if cac_diem_cat[0] > 0:
                phan_dau = van_ban[:cac_diem_cat[0]].strip()
                if phan_dau:
                    cac_doan.append({
                        "thu_tu_doan": thu_tu,
                        "noi_dung": phan_dau,
                        "so_trang": so_trang,
                        "duong_dan_tieu_de": f"Trang {so_trang} (Phần đầu)",
                        "so_luong_token": len(phan_dau.split())
                    })
                    thu_tu += 1

            for idx in range(len(vi_tri_khop)):
                start = cac_diem_cat[idx]
                end = cac_diem_cat[idx + 1]
                noi_dung_dieu = van_ban[start:end].strip()
                
                # Tìm tiêu đề của Điều
                khop_tieu_de = mau_dieu.match(noi_dung_dieu)
                tieu_de_dieu = khop_tieu_de.group(0).strip() if khop_tieu_de else f"Điều (Trang {so_trang})"

                if noi_dung_dieu:
                    cac_doan.append({
                        "thu_tu_doan": thu_tu,
                        "noi_dung": noi_dung_dieu,
                        "so_trang": so_trang,
                        "duong_dan_tieu_de": tieu_de_dieu,
                        "so_luong_token": len(noi_dung_dieu.split())
                    })
                    thu_tu += 1

        return cac_doan
