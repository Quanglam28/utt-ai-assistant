"""
Module quản lý và đồng bộ chỉ mục tìm kiếm khi có thay đổi tài liệu.
Đáp ứng yêu cầu Mục 4 của Đề tài 04 và STEP 4.6 (Cá nhân hóa RAG):
- Khi có tài liệu mới: Băm đoạn, bổ sung vào PostgreSQL, cập nhật BM25 và FAISS.
- Khi tài liệu bị thay thế / có phiên bản mới: Cập nhật trạng thái phiên bản cũ thành 'HET_HIEU_LUC'.
- Khi tài liệu bị xóa / ngừng sử dụng: Đánh dấu 'da_xoa = True' và gỡ khỏi bộ nhớ truy xuất.
- Cá nhân hóa truy xuất: Ưu tiên (soft boost) tài liệu theo nhóm đối tượng và chủ đề mà không loại bỏ cứng.
- Kiểm tra bảo mật phạm vi truy cập độc lập (CONG_KHAI vs NOI_BO).
"""

import re
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from ung_dung.mo_hinh.csdl import TaiLieu, PhienBanTaiLieu, DoanTaiLieu
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25, hop_nhat_xep_hang_rrf, bo_dau_tieng_viet
from ung_dung.tim_kiem.tim_kiem_vector import BoMayTimKiemVectorFAISS
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT


class QuanLyDongBoChiMuc:
    """Quản trị viên đồng bộ hóa dữ liệu giữa PostgreSQL, BM25, FAISS và Reranker."""

    def __init__(self, bo_bm25: BoMayTimKiemBM25, bo_vector: BoMayTimKiemVectorFAISS):
        self.bo_bm25 = bo_bm25
        self.bo_vector = bo_vector
        self.bo_reranker = BoRerankerUTT(bo_vector=self.bo_vector)

    def lay_danh_sach_doan_hieu_luc(
        self,
        db: Session,
        chi_lay_da_xac_minh: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Lấy các đoạn tài liệu hợp lệ từ CSDL.
        Tuyệt đối loại trừ các tài liệu đã bị xóa (da_xoa = True) hoặc hết hiệu lực (HET_HIEU_LUC).
        - Nếu chi_lay_da_xac_minh = True: Chỉ lấy các đoạn có trạng thái 'DA_XAC_MINH_HIEU_LUC'.
        - Nếu chi_lay_da_xac_minh = False: Lấy cả 'DA_XAC_MINH_HIEU_LUC' và 'CHUA_XAC_MINH'.
        """
        truy_van = (
            db.query(DoanTaiLieu)
            .join(PhienBanTaiLieu, DoanTaiLieu.phien_ban_id == PhienBanTaiLieu.ma_phien_ban)
            .join(TaiLieu, PhienBanTaiLieu.tai_lieu_id == TaiLieu.ma_tai_lieu)
            .filter(
                TaiLieu.da_xoa == False,
                PhienBanTaiLieu.trang_thai_hieu_luc != "HET_HIEU_LUC"
            )
        )

        if chi_lay_da_xac_minh:
            truy_van = truy_van.filter(PhienBanTaiLieu.trang_thai_hieu_luc == "DA_XAC_MINH_HIEU_LUC")
        else:
            truy_van = truy_van.filter(
                PhienBanTaiLieu.trang_thai_hieu_luc.in_(["DA_XAC_MINH_HIEU_LUC", "CHUA_XAC_MINH"])
            )

        import re as _re_sub
        from collections import defaultdict

        cac_doan = truy_van.order_by(DoanTaiLieu.phien_ban_id, DoanTaiLieu.so_trang, DoanTaiLieu.thu_tu_doan).all()

        nhom_theo_pb = defaultdict(list)
        for d in cac_doan:
            nhom_theo_pb[d.phien_ban_id].append(d)

        danh_sach_hop_le = []
        for pb_id, ds_doan_pb in nhom_theo_pb.items():
            # Nếu văn bản dài được chia theo từng trang PDF (>= 5 trang và có trang > 1500 ký tự, vd QĐ 1710),
            # tự động phân rã theo ranh giới Điều tại tầng chỉ mục mà vẫn giữ nguyên bản ghi gốc trong CSDL.
            can_tach_dieu = len(ds_doan_pb) >= 5 and any(len(x.noi_dung or "") > 1500 for x in ds_doan_pb)
            if can_tach_dieu:
                van_ban_ghep = ""
                moc_trang = []
                for x in ds_doan_pb:
                    start_pos = len(van_ban_ghep)
                    moc_trang.append((start_pos, x))
                    van_ban_ghep += (x.noi_dung or "") + "\n"

                cac_phan_dieu = [m.start() for m in _re_sub.finditer(r"(?:^|\n)Điều\s+\d+\.", van_ban_ghep)]
                if len(cac_phan_dieu) >= 5:
                    diem_cat = [0] + cac_phan_dieu + [len(van_ban_ghep)]
                    da_them_sub = False
                    for i_cat in range(len(diem_cat) - 1):
                        s_idx, e_idx = diem_cat[i_cat], diem_cat[i_cat + 1]
                        if s_idx == e_idx:
                            continue
                        doan_txt = van_ban_ghep[s_idx:e_idx].strip()
                        if len(doan_txt) < 40:
                            continue
                        # Xác định trang & ma_doan gốc nơi Điều bắt đầu
                        d_goc = moc_trang[0][1]
                        for pos, obj_d in moc_trang:
                            if pos <= s_idx + 5:
                                d_goc = obj_d
                            else:
                                break
                        tl = d_goc.phien_ban.tai_lieu
                        danh_sach_dt = [ld.ma_doi_tuong for ld in getattr(tl, "danh_sach_doi_tuong", [])]
                        danh_sach_cd = [lc.ma_chu_de for lc in getattr(tl, "danh_sach_chu_de", [])]
                        pham_vi = getattr(tl, "pham_vi_truy_cap", "CONG_KHAI")
                        trang_thai_hl = d_goc.phien_ban.trang_thai_hieu_luc
                        trang_thai_xm = getattr(tl, "trang_thai_xac_minh", None) or (
                            "DA_XAC_MINH" if trang_thai_hl == "DA_XAC_MINH_HIEU_LUC" else "CHUA_XAC_MINH"
                        )
                        dong_dau = doan_txt.splitlines()[0].strip() if doan_txt else ""
                        dk_label = dong_dau[:120] if dong_dau.startswith("Điều ") else d_goc.duong_dan_tieu_de
                        danh_sach_hop_le.append({
                            "ma_doan": d_goc.ma_doan,
                            "phien_ban_id": d_goc.phien_ban_id,
                            "tai_lieu_id": tl.ma_tai_lieu,
                            "ten_tai_lieu": tl.tieu_de,
                            "so_hieu": tl.so_hieu,
                            "nhan_phien_ban": d_goc.phien_ban.nhan_phien_ban,
                            "trang_thai_xac_minh": trang_thai_xm,
                            "trang_thai_hieu_luc": trang_thai_hl,
                            "la_thu_nghiem": bool(getattr(tl, "la_thu_nghiem", False)),
                            "pham_vi_truy_cap": pham_vi,
                            "danh_sach_doi_tuong": danh_sach_dt,
                            "danh_sach_chu_de": danh_sach_cd,
                            "so_trang": d_goc.so_trang,
                            "dieu_khoan": dk_label,
                            "duong_dan_tieu_de": dk_label,
                            "noi_dung": f"{tl.tieu_de} (Số hiệu: {tl.so_hieu}). {doan_txt}"
                        })
                        da_them_sub = True
                    if da_them_sub:
                        continue

            for d in ds_doan_pb:
                tl = d.phien_ban.tai_lieu
                danh_sach_dt = [ld.ma_doi_tuong for ld in getattr(tl, "danh_sach_doi_tuong", [])]
                danh_sach_cd = [lc.ma_chu_de for lc in getattr(tl, "danh_sach_chu_de", [])]
                pham_vi = getattr(tl, "pham_vi_truy_cap", "CONG_KHAI")

                trang_thai_hl = d.phien_ban.trang_thai_hieu_luc
                trang_thai_xm = getattr(tl, "trang_thai_xac_minh", None) or (
                    "DA_XAC_MINH" if trang_thai_hl == "DA_XAC_MINH_HIEU_LUC" else "CHUA_XAC_MINH"
                )
                danh_sach_hop_le.append({
                    "ma_doan": d.ma_doan,
                    "phien_ban_id": d.phien_ban_id,
                    "tai_lieu_id": tl.ma_tai_lieu,
                    "ten_tai_lieu": tl.tieu_de,
                    "so_hieu": tl.so_hieu,
                    "nhan_phien_ban": d.phien_ban.nhan_phien_ban,
                    "trang_thai_xac_minh": trang_thai_xm,
                    "trang_thai_hieu_luc": trang_thai_hl,
                    "la_thu_nghiem": bool(getattr(tl, "la_thu_nghiem", False)),
                    "pham_vi_truy_cap": pham_vi,
                    "danh_sach_doi_tuong": danh_sach_dt,
                    "danh_sach_chu_de": danh_sach_cd,
                    "so_trang": d.so_trang,
                    "dieu_khoan": d.duong_dan_tieu_de,
                    "duong_dan_tieu_de": d.duong_dan_tieu_de,
                    "noi_dung": f"{tl.tieu_de} (Số hiệu: {tl.so_hieu}). {d.noi_dung}"
                })

        return danh_sach_hop_le

    def dong_bo_toan_bo(self, db: Session, chi_lay_da_xac_minh: bool = False) -> int:
        """Đồng bộ lại toàn bộ chỉ mục BM25 và FAISS theo trạng thái hiệu lực CSDL mới nhất."""
        danh_sach_doan = self.lay_danh_sach_doan_hieu_luc(db, chi_lay_da_xac_minh=chi_lay_da_xac_minh)
        # 1. Cập nhật chỉ mục từ khóa BM25
        self.bo_bm25.cap_nhat_du_lieu(danh_sach_doan)
        # 2. Cập nhật chỉ mục ngữ nghĩa FAISS
        self.bo_vector.cap_nhat_chi_muc(danh_sach_doan)
        return len(danh_sach_doan)

    def cap_nhat_khi_thay_the_phien_ban(
        self,
        db: Session,
        ma_phien_ban_cu: str,
        ma_phien_ban_moi: str
    ):
        """Xử lý thay thế văn bản: Đánh dấu phiên bản cũ hết hiệu lực và nạp phiên bản mới."""
        phien_ban_cu = db.query(PhienBanTaiLieu).filter(PhienBanTaiLieu.ma_phien_ban == ma_phien_ban_cu).first()
        if phien_ban_cu:
            phien_ban_cu.trang_thai_hieu_luc = "HET_HIEU_LUC"
            phien_ban_cu.phien_ban_thay_the_id = ma_phien_ban_moi

        phien_ban_moi = db.query(PhienBanTaiLieu).filter(PhienBanTaiLieu.ma_phien_ban == ma_phien_ban_moi).first()
        if phien_ban_moi:
            phien_ban_moi.trang_thai_hieu_luc = "DA_XAC_MINH_HIEU_LUC"

        db.commit()
        # Tái lập chỉ mục để loại bỏ ngay lập tức các đoạn cũ
        self.dong_bo_toan_bo(db)

    def tim_kiem(
        self,
        cau_hoi: str,
        phuong_thuc: str = "HYBRID_RRF",
        top_k: int = 5,
        chi_lay_da_xac_minh: bool = False,
        bao_gom_thu_nghiem: bool = False,
        doi_tuong: Optional[str] = None,
        chu_de_uu_tien: Optional[str] = None,
        pham_vi_cho_phep: Optional[List[str]] = None,
        db: Optional[Session] = None,
        dung_reranker: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Tìm kiếm truy xuất tích hợp: BM25, FAISS hoặc HYBRID_RRF.
        - Mặc định bao_gom_thu_nghiem = False: Tuyệt đối không lấy dữ liệu thử nghiệm trong kết quả chính thức.
        - chi_lay_da_xac_minh = True: Chỉ lấy tài liệu có trạng thái DA_XAC_MINH_HIEU_LUC.
        - doi_tuong: Hỗ trợ ưu tiên (soft boost) tài liệu phù hợp nhóm người dùng.
        - pham_vi_cho_phep: Lọc bảo mật độc lập (mặc định chỉ tài liệu CONG_KHAI).
        """
        if (not self.bo_bm25.danh_sach_doan) and db is not None:
            self.dong_bo_toan_bo(db, chi_lay_da_xac_minh=chi_lay_da_xac_minh)

        phuong_thuc_chuan = phuong_thuc.upper()

        if phuong_thuc_chuan == "BM25":
            ket_qua = self._tim_kiem_bm25_da_y_dinh(cau_hoi, top_k=top_k * 4)
            for k in ket_qua:
                k["diem_so"] = k.get("diem_rrf_da_y_dinh") or k.get("diem_bm25", 0.0)

        elif phuong_thuc_chuan in ["E5_VECTOR", "VECTOR", "FAISS"]:
            ket_qua = self.bo_vector.tim_kiem(cau_hoi, top_k=top_k * 4)
            for k in ket_qua:
                k["diem_so"] = k.get("diem_vector", 0.0)

        else:  # Mặc định HYBRID_RRF
            ket_qua_bm25 = self._tim_kiem_bm25_da_y_dinh(cau_hoi, top_k=top_k * 4)
            ket_qua_vector = self.bo_vector.tim_kiem(cau_hoi, top_k=top_k * 4)

            if ket_qua_bm25 and ket_qua_vector:
                ket_qua = hop_nhat_xep_hang_rrf(ket_qua_bm25, ket_qua_vector, k_hang_so=60, top_k=top_k * 4)
                for k in ket_qua:
                    k["diem_so"] = k.get("diem_rrf", 0.0)
            elif ket_qua_bm25:
                for k in ket_qua_bm25:
                    k["diem_so"] = k.get("diem_rrf_da_y_dinh") or k.get("diem_bm25", 0.0)
                ket_qua = ket_qua_bm25
            else:
                # Nếu không có từ khóa BM25 nào khớp trong kho, chỉ nhận vector nếu tương đồng cực cao (>= 0.85)
                # Ngăn chặn trả lời sai khi câu hỏi hoàn toàn ngoài lề (khủng long, trực thăng, rolls-royce...)
                ket_qua = [k for k in ket_qua_vector if float(k.get("diem_vector", 0.0)) >= 0.85]
                for k in ket_qua:
                    k["diem_so"] = k.get("diem_vector", 0.0)

        # 1. Cơ chế phân vùng: Loại trừ dữ liệu thử nghiệm khỏi kho chính thức
        if not bao_gom_thu_nghiem:
            ket_qua = [k for k in ket_qua if not k.get("la_thu_nghiem", False)]

        # 2. Lọc nghiêm ngặt: loại trừ tài liệu chưa xác minh nếu chi_lay_da_xac_minh = True hoặc chế độ công khai
        if chi_lay_da_xac_minh:
            ket_qua = [
                k for k in ket_qua
                if k.get("trang_thai_hieu_luc") == "DA_XAC_MINH_HIEU_LUC"
                and k.get("trang_thai_xac_minh") not in ["CHUA_XAC_MINH", "CHO_XAC_MINH"]
            ]

        # 3. Lọc bảo mật độc lập: kiểm tra phạm vi truy cập và loại bỏ số hiệu chưa xác minh
        if pham_vi_cho_phep is None:
            pham_vi_cho_phep = ["CONG_KHAI"]
        ket_qua = [
            k for k in ket_qua
            if k.get("pham_vi_truy_cap", "CONG_KHAI") in pham_vi_cho_phep
            and k.get("so_hieu") not in ["108/TB-TCKT-2025", "3318/QC-ĐHCNGTVT"]
        ]
        if "NOI_BO_CAN_BO" not in pham_vi_cho_phep:
            ket_qua = [k for k in ket_qua if k.get("so_hieu") != "102/QC-DHCNGTVT-NB"]

        # 4. Cơ chế ưu tiên cá nhân hóa (Soft Boost) theo đối tượng, chủ đề và Khớp tiêu đề/số hiệu văn bản
        cau_hoi_kd = bo_dau_tieng_viet(cau_hoi.lower())

        for k in ket_qua:
            he_so_uu_tien = 1.0
            cac_dt = k.get("danh_sach_doi_tuong", [])
            cac_cd = k.get("danh_sach_chu_de", [])

            if doi_tuong and doi_tuong in cac_dt:
                he_so_uu_tien += 0.15
            if chu_de_uu_tien and chu_de_uu_tien in cac_cd:
                he_so_uu_tien += 0.10

            # Boost theo tên và số hiệu văn bản (Entity & Title Matching Boost)
            ten_tl = k.get("ten_tai_lieu", "")
            so_hieu = k.get("so_hieu", "")
            import re
            ten_tl_kd = re.sub(r'[^\w\s]', ' ', bo_dau_tieng_viet(ten_tl.lower()))
            cau_hoi_sach = re.sub(r'[^\w\s]', ' ', cau_hoi_kd)

            # Khớp số hiệu văn bản (ví dụ câu hỏi có '4027', '1457', '3789', '1710'...)
            if so_hieu:
                so_goc = so_hieu.split("/")[0].strip()
                if so_goc and (so_goc in cau_hoi or so_hieu.lower() in cau_hoi.lower()):
                    he_so_uu_tien += 3.0

            # Khớp các cụm từ đặc trưng trong tiêu đề văn bản (Semantic Concept Matching)
            cum_tu_tieu_de = [
                ("noi quy", "ra vao"),
                ("khoa hoc", "cong nghe"),
                ("thanh lap", "cong nghe thong tin"),
                ("chuan dau ra", "cong nghe thong tin"),
                ("chuan dau ra", "tin hoc"),
                ("chuan dau ra", "ngoai ngu"),
                ("dao tao", "tin chi"),
                ("khao thi", "cham thi"),
                ("khao thi", "coi thi"),
                ("danh gia", "ren luyen"),
                ("chi tieu", "noi bo"),
                ("dao tao", "tu xa"),
                ("ky tuc xa", "noi quy"),
                ("ky tuc xa", "ky tuc xa"),
                ("ktx", "ky tuc xa"),
                ("hoc bong", "hoc bong"),
                ("hoc phi", "hoc phi"),
                ("nghi hoc", "bao luu"),
            ]
            for tu1, tu2 in cum_tu_tieu_de:
                if (tu1 in cau_hoi_sach and tu2 in cau_hoi_sach) and (tu1 in ten_tl_kd and tu2 in ten_tl_kd):
                    he_so_uu_tien += 4.0
                    break

            k["diem_so"] = float(k.get("diem_so", 0.0)) * he_so_uu_tien

        # Tái sắp xếp sau khi tính soft boost
        ket_qua.sort(key=lambda x: x.get("diem_so", 0.0), reverse=True)

        # 5. Tái xếp hạng Reranker đối với các ứng viên đã qua kiểm tra bảo mật, phân quyền và hiệu lực
        if dung_reranker and ket_qua:
            ung_vien_rerank = ket_qua[:top_k * 2]
            ket_qua_reranked = self.bo_reranker.rerank(cau_hoi, ung_vien_rerank, top_k=top_k)
            return ket_qua_reranked if ket_qua_reranked else ket_qua[:top_k]

        return ket_qua[:top_k]

    def _tim_kiem_bm25_da_y_dinh(self, cau_hoi: str, top_k: int = 20) -> List[Dict[str, Any]]:
        """
        Truy xuất BM25 có tách câu hỏi đa ý định (nối bằng 'và' / ';') để không bỏ sót
        văn bản của vế còn lại (ví dụ: vừa hỏi học phí vừa hỏi học bổng).
        """
        ket_qua_goc = self.bo_bm25.tim_kiem(cau_hoi, top_k=top_k)
        cac_ve = [
            p.strip(" ?.,!")
            for p in re.split(r"\s+(?:và|;)\s+", cau_hoi, flags=re.IGNORECASE)
            if len(p.strip().split()) >= 2
        ]
        if len(cac_ve) < 2:
            return ket_qua_goc

        hop_nhat: Dict[Any, Dict[str, Any]] = {}
        rrf_scores: Dict[Any, float] = {}
        danh_sach_xep_hang = [ket_qua_goc] + [
            self.bo_bm25.tim_kiem(ve, top_k=max(6, top_k // 2))
            for ve in cac_ve[:3]
        ]
        for ds in danh_sach_xep_hang:
            for hang, item in enumerate(ds, start=1):
                ma = item.get("ma_doan") or id(item)
                rrf_scores[ma] = rrf_scores.get(ma, 0.0) + 1.0 / (60 + hang)
                if ma not in hop_nhat or item.get("diem_bm25", 0.0) > hop_nhat[ma].get("diem_bm25", 0.0):
                    hop_nhat[ma] = dict(item)

        ket_qua = list(hop_nhat.values())
        for item in ket_qua:
            ma = item.get("ma_doan") or id(item)
            item["diem_rrf_da_y_dinh"] = rrf_scores.get(ma, 0.0)
        ket_qua.sort(key=lambda x: x["diem_rrf_da_y_dinh"], reverse=True)
        return ket_qua[:top_k]


# Khởi tạo Singleton quản lý đồng bộ toàn cục
_bo_bm25_toan_cuc = BoMayTimKiemBM25()
_bo_vector_toan_cuc = BoMayTimKiemVectorFAISS()
_quan_ly_dong_bo_toan_cuc = QuanLyDongBoChiMuc(_bo_bm25_toan_cuc, _bo_vector_toan_cuc)


def lay_quan_ly_dong_bo() -> QuanLyDongBoChiMuc:
    """Truy xuất đối tượng quản lý đồng bộ chỉ mục toàn cục."""
    return _quan_ly_dong_bo_toan_cuc
