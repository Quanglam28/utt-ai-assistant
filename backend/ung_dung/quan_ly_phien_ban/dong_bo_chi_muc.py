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

        import os as _os_sub
        from ung_dung.chia_doan.tach_dieu_khoan_bo_nho import tach_dieu_khoan_lien_trang_trong_bo_nho
        from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import xac_minh_nhieu_phien_ban
        from ung_dung.tien_ich.phan_dinh_khoa import loai_bo_vo_2677_long_ghep

        so_hieu_theo_pb = {}
        for pb_id, ds_doan_pb in nhom_theo_pb.items():
            if ds_doan_pb:
                tl_tmp = ds_doan_pb[0].phien_ban.tai_lieu
                so_hieu_theo_pb[str(pb_id)] = getattr(tl_tmp, "so_hieu", "") or ""
        ket_qua_xac_minh_pb = xac_minh_nhieu_phien_ban(
            db, list(nhom_theo_pb.keys()), so_hieu_theo_pb=so_hieu_theo_pb
        )

        # Chế độ chia đoạn trong bộ nhớ:
        # - "DIEU_KHOAN_LIEN_TRANG" (mặc định): nối điều khoản liên trang + tách Điều/Khoản/Mục trong RAM
        # - "DIEU": chỉ tách cấp Điều trong RAM (phục vụ thực nghiệm đối chứng)
        # - "TRANG": giữ nguyên 30 trang vật lý gốc từ PostgreSQL (baseline cũ)
        che_do_chia = _os_sub.environ.get("CHE_DO_CHIA_DOAN_BO_NHO", "DIEU_KHOAN_LIEN_TRANG").strip().upper()
        if _os_sub.environ.get("BAT_TACH_DIEU_KHOAN_BO_NHO", "True").strip().lower() == "false":
            che_do_chia = "TRANG"

        from ung_dung.tien_ich import guard_1545 as tx
        branch = BoMayTimKiemBM25()
        danh_sach_hop_le = []
        for pb_id, ds_doan_pb in nhom_theo_pb.items():
            ds_trang_chuan: List[Dict[str, Any]] = []
            for d in ds_doan_pb:
                tl = d.phien_ban.tai_lieu
                danh_sach_dt = [ld.ma_doi_tuong for ld in getattr(tl, "danh_sach_doi_tuong", [])]
                danh_sach_cd = [lc.ma_chu_de for lc in getattr(tl, "danh_sach_chu_de", [])]
                pham_vi = getattr(tl, "pham_vi_truy_cap", "CONG_KHAI")
                trang_thai_hl = d.phien_ban.trang_thai_hieu_luc
                trang_thai_xm = getattr(tl, "trang_thai_xac_minh", None) or (
                    "DA_XAC_MINH" if trang_thai_hl == "DA_XAC_MINH_HIEU_LUC" else "CHUA_XAC_MINH"
                )
                noi_dung_goc = d.noi_dung or ""
                if "2754" in (getattr(tl, "so_hieu", "") or ""):
                    noi_dung_goc = loai_bo_vo_2677_long_ghep(noi_dung_goc)
                ds_trang_chuan.append({
                    "ma_doan": d.ma_doan,
                    "phien_ban_id": d.phien_ban_id,
                    "tai_lieu_id": tl.ma_tai_lieu,
                    "ten_tai_lieu": tl.tieu_de,
                    "so_hieu": tl.so_hieu,
                    "nhan_phien_ban": d.phien_ban.nhan_phien_ban,
                    "trang_thai_xac_minh": trang_thai_xm,
                    "trang_thai_hieu_luc": trang_thai_hl,
                    "la_thu_nghiem": bool(getattr(tl, "la_thu_nghiem", False)),
                    "co_tep_goc_xac_minh": bool(ket_qua_xac_minh_pb.get(str(d.phien_ban_id), {}).get("hop_le", False)),
                    "nguon_xac_minh_tep_goc": ket_qua_xac_minh_pb.get(str(d.phien_ban_id), {}).get("nguon_xac_minh", "NONE"),
                    "ly_do_xac_minh_tep_goc": ket_qua_xac_minh_pb.get(str(d.phien_ban_id), {}).get("ly_do", "KHONG_CO_BAN_GHI_TEP_TAI_LIEU"),
                    "pham_vi_truy_cap": pham_vi,
                    "danh_sach_doi_tuong": danh_sach_dt,
                    "danh_sach_chu_de": danh_sach_cd,
                    "so_trang": d.so_trang,
                    "thu_tu_doan": d.thu_tu_doan,
                    "dieu_khoan": d.duong_dan_tieu_de,
                    "duong_dan_tieu_de": d.duong_dan_tieu_de,
                    "raw_page_text": noi_dung_goc,
                    "noi_dung": f"{tl.tieu_de} (Số hiệu: {tl.so_hieu}). {noi_dung_goc}"
                })

            if (str(pb_id) in (tx.PB, tx.OLD) or str(tl.ma_tai_lieu) == tx.DOC
                    or tl.so_hieu == tx.NUMBER or any(str(x["ma_doan"]) == tx.SUMMARY for x in ds_trang_chuan)):
                if tx.verify_rows(ds_trang_chuan, ket_qua_xac_minh_pb.get(tx.PB, {})):
                    branch.cap_nhat_du_lieu(ds_trang_chuan)
                continue
            # Already segmented documents preserve their validated boundaries.
            # được giữ nguyên ranh giới chunk đã kiểm định, không chạy lại bộ nối trang thô để tránh mất đoạn mở đầu hoặc điều khoản tiếp nối.
            da_chia_san_dieu_khoan = len({x.get("so_trang") for x in ds_trang_chuan}) < len(ds_trang_chuan)

            if che_do_chia == "DIEU_KHOAN_LIEN_TRANG" and len(ds_trang_chuan) >= 5 and not da_chia_san_dieu_khoan:
                danh_sach_hop_le.extend(tach_dieu_khoan_lien_trang_trong_bo_nho(ds_trang_chuan))
            elif che_do_chia == "DIEU" and len(ds_trang_chuan) >= 5 and not da_chia_san_dieu_khoan:
                van_ban_ghep = ""
                moc_trang = []
                for x in ds_trang_chuan:
                    st_pos = len(van_ban_ghep)
                    van_ban_ghep += (x.get("raw_page_text") or "") + "\n"
                    moc_trang.append((st_pos, len(van_ban_ghep), x))
                cac_phan_dieu = [m.start() for m in _re_sub.finditer(r"(?:^|\n)Điều\s+\d+\.", van_ban_ghep)]
                if len(cac_phan_dieu) >= 5:
                    diem_cat = [0] + cac_phan_dieu + [len(van_ban_ghep)]
                    for i_cat in range(len(diem_cat) - 1):
                        s_idx, e_idx = diem_cat[i_cat], diem_cat[i_cat + 1]
                        doan_txt = van_ban_ghep[s_idx:e_idx].strip()
                        if len(doan_txt) < 40:
                            continue
                        d_goc = moc_trang[0][2]
                        best_ov = -1
                        ds_tr_dieu = []
                        ds_ng_dieu = []
                        for p_s, p_e, obj_d in moc_trang:
                            ov = min(e_idx, p_e) - max(s_idx, p_s)
                            if ov > 0:
                                if obj_d.get("so_trang") not in ds_tr_dieu:
                                    ds_tr_dieu.append(obj_d.get("so_trang"))
                                ds_ng_dieu.append({
                                    "ma_doan": obj_d.get("ma_doan"),
                                    "so_trang": obj_d.get("so_trang"),
                                    "noi_dung": obj_d.get("raw_page_text", ""),
                                })
                                if ov > best_ov:
                                    best_ov = ov
                                    d_goc = obj_d
                        ban_sao = dict(d_goc)
                        ban_sao.pop("raw_page_text", None)
                        dong_dau = doan_txt.splitlines()[0].strip()
                        dk_label = dong_dau[:120] if dong_dau.startswith("Điều ") else ban_sao.get("duong_dan_tieu_de")
                        ban_sao["sub_chunk_id"] = f"{ban_sao['ma_doan']}::dieu_{i_cat}"
                        ban_sao["clause_key"] = f"dieu_{i_cat}"
                        ban_sao["dieu_khoan"] = dk_label
                        ban_sao["duong_dan_tieu_de"] = dk_label
                        ban_sao["danh_sach_trang_nguon"] = ds_tr_dieu
                        ban_sao["danh_sach_doan_nguon"] = ds_ng_dieu
                        ban_sao["la_dieu_khoan_lien_trang"] = len(ds_tr_dieu) >= 2
                        ban_sao["noi_dung"] = f"{ban_sao['ten_tai_lieu']} (Số hiệu: {ban_sao['so_hieu']}). {doan_txt}"
                        danh_sach_hop_le.append(ban_sao)
                else:
                    for x in ds_trang_chuan:
                        x.pop("raw_page_text", None)
                        danh_sach_hop_le.append(x)
            else:
                for x in ds_trang_chuan:
                    x.pop("raw_page_text", None)
                    danh_sach_hop_le.append(x)

        self.bm25_1545 = branch
        return danh_sach_hop_le

    def dong_bo_toan_bo(self, db: Session, chi_lay_da_xac_minh: bool = False) -> int:
        """Đồng bộ lại toàn bộ chỉ mục BM25 và FAISS theo trạng thái hiệu lực CSDL mới nhất."""
        from ung_dung.tao_cau_tra_loi.ung_vien_rag import SO_HIEU_BI_CHAN_MAC_DINH, MA_DOAN_BI_CHAN_MAC_DINH
        danh_sach_doan_raw = self.lay_danh_sach_doan_hieu_luc(db, chi_lay_da_xac_minh=chi_lay_da_xac_minh)
        danh_sach_doan = [
            d for d in danh_sach_doan_raw
            if d.get("so_hieu") not in SO_HIEU_BI_CHAN_MAC_DINH
            and str(d.get("ma_doan") or "") not in MA_DOAN_BI_CHAN_MAC_DINH
        ]
        # 1. Cập nhật chỉ mục từ khóa BM25
        self.bo_bm25.cap_nhat_du_lieu(danh_sach_doan)
        # 2. Cập nhật chỉ mục ngữ nghĩa FAISS
        self.bo_vector.cap_nhat_chi_muc(danh_sach_doan)
        return len(danh_sach_doan) + len(self.bm25_1545.danh_sach_doan)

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

        # 3. Lọc bảo mật độc lập: kiểm tra phạm vi truy cập và loại bỏ số hiệu/đoạn chưa xác minh văn bản gốc ngay từ tầng truy xuất
        from ung_dung.tao_cau_tra_loi.ung_vien_rag import SO_HIEU_BI_CHAN_MAC_DINH, MA_DOAN_BI_CHAN_MAC_DINH
        if pham_vi_cho_phep is None:
            pham_vi_cho_phep = ["CONG_KHAI"]
        ket_qua = [
            k for k in ket_qua
            if k.get("pham_vi_truy_cap", "CONG_KHAI") in pham_vi_cho_phep
            and k.get("so_hieu") not in SO_HIEU_BI_CHAN_MAC_DINH
            and str(k.get("ma_doan") or "") not in MA_DOAN_BI_CHAN_MAC_DINH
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
                ("phuc khao", "khao thi"),
                ("danh gia", "ren luyen"),
                ("diem ren luyen", "ren luyen"),
                ("chi tieu", "noi bo"),
                ("dao tao", "tu xa"),
                ("ky tuc xa", "noi quy"),
                ("ky tuc xa", "ky tuc xa"),
                ("ktx", "ky tuc xa"),
                ("hoc bong", "hoc bong"),
                ("hoc phi", "hoc phi"),
                ("nghi hoc", "bao luu"),
                ("hoi dong truong", "hoi dong truong"),
                ("dia chi", "co so"),
                ("tru so", "co so"),
                ("co so dao tao", "co so dao tao"),
                ("doi tac", "tong quan"),
                ("kinh te van tai", "kinh te van tai"),
                ("cong nghe thong tin", "cong nghe thong tin"),
                ("thai nguyen", "thai nguyen"),
                ("mot cua", "mot cua"),
                ("gio chuan", "gio chuan"),
                ("boi duong", "vien chuc"),
                ("tuyen sinh", "tuyen sinh"),
                ("diem san", "tuyen sinh"),
            ]
            for tu1, tu2 in cum_tu_tieu_de:
                if (tu1 in cau_hoi_sach and tu2 in cau_hoi_sach) and (tu1 in ten_tl_kd and tu2 in ten_tl_kd):
                    he_so_uu_tien += 4.0
                    break

            from ung_dung.tien_ich.phan_dinh_khoa import la_phan_mo_dau_hanh_chinh
            if la_phan_mo_dau_hanh_chinh(bo_dau_tieng_viet((k.get("noi_dung") or "").lower())):
                he_so_uu_tien *= 0.20

            k["diem_so"] = float(k.get("diem_so", 0.0)) * he_so_uu_tien

        # Tái sắp xếp sau khi tính soft boost
        ket_qua.sort(key=lambda x: x.get("diem_so", 0.0), reverse=True)

        # 5. Tái xếp hạng Reranker đối với các ứng viên đã qua kiểm tra bảo mật, phân quyền và hiệu lực
        if dung_reranker and ket_qua:
            ung_vien_rerank = ket_qua[:max(top_k * 3, 18)]
            dt_rerank = doi_tuong if ("NOI_BO_CAN_BO" in pham_vi_cho_phep) else "CONG_KHAI"
            da_xep_hang = self.bo_reranker.rerank(cau_hoi, ung_vien_rerank, top_k=top_k, doi_tuong=dt_rerank)
            import os as _os_post
            if _os_post.environ.get("CHE_DO_CHIA_DOAN_BO_NHO", "DIEU_KHOAN_LIEN_TRANG").strip().upper() == "DIEU_KHOAN_LIEN_TRANG" and _os_post.environ.get("BAT_TACH_DIEU_KHOAN_BO_NHO", "True").strip().lower() != "false":
                from ung_dung.chia_doan.tach_dieu_khoan_bo_nho import bo_sung_du_cac_y_sau_truy_xuat
                from ung_dung.tien_ich.phan_dinh_khoa import loc_doan_theo_khoa
                da_bo_sung = bo_sung_du_cac_y_sau_truy_xuat(
                    cau_hoi_kd,
                    da_xep_hang,
                    self.bo_bm25.danh_sach_doan,
                    top_k=top_k,
                )
                da_bo_sung = loc_doan_theo_khoa(da_bo_sung, cau_hoi)
                da_bo_sung = [
                    k for k in da_bo_sung
                    if k.get("pham_vi_truy_cap", "CONG_KHAI") in pham_vi_cho_phep
                    and k.get("so_hieu") not in SO_HIEU_BI_CHAN_MAC_DINH
                    and str(k.get("ma_doan") or "") not in MA_DOAN_BI_CHAN_MAC_DINH
                ]
                return da_bo_sung[:top_k]
            return da_xep_hang

        return ket_qua[:top_k]

    def _tim_kiem_bm25_da_y_dinh(self, cau_hoi: str, top_k: int = 20) -> List[Dict[str, Any]]:
        """
        Truy xuất BM25 có tách câu hỏi đa ý định (nối bằng 'và' / ';') để không bỏ sót
        văn bản của vế còn lại (ví dụ: vừa hỏi học phí vừa hỏi học bổng).
        """
        from ung_dung.tien_ich.phan_dinh_khoa import tach_y_dinh_thong_minh
        ket_qua_goc = self.bo_bm25.tim_kiem(cau_hoi, top_k=top_k)
        cac_ve = tach_y_dinh_thong_minh(cau_hoi)
        if len(cac_ve) < 2:
            return ket_qua_goc

        hop_nhat: Dict[Any, Dict[str, Any]] = {}
        rrf_scores: Dict[Any, float] = {}
        danh_sach_xep_hang = [(2.5, ket_qua_goc)] + [
            (1.0, self.bo_bm25.tim_kiem(ve, top_k=max(6, top_k // 2)))
            for ve in cac_ve[:3]
        ]
        for trong_so, ds in danh_sach_xep_hang:
            for hang, item in enumerate(ds, start=1):
                ma = item.get("sub_chunk_id") or item.get("ma_doan") or id(item)
                rrf_scores[ma] = rrf_scores.get(ma, 0.0) + trong_so / (60 + hang)
                if ma not in hop_nhat or item.get("diem_bm25", 0.0) > hop_nhat[ma].get("diem_bm25", 0.0):
                    hop_nhat[ma] = dict(item)

        ket_qua = list(hop_nhat.values())
        for item in ket_qua:
            ma = item.get("sub_chunk_id") or item.get("ma_doan") or id(item)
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
