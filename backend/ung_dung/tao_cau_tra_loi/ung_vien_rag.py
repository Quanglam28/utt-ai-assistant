"""
Mô-đun chuẩn hóa Cấu trúc Ứng viên RAG Thống nhất (Unified Candidate Schema)
và kiểm định quyền truy cập / nguồn trích dẫn xác thực.

Đáp ứng các yêu cầu kiến trúc:
- Thống nhất ứng viên từ Q&A (QA_EXACT / QA_FUZZY) và tài liệu (DOCUMENT_CHUNK).
- Tuyệt đối không dùng nội dung câu trả lời Q&A làm đoạn trích dẫn bằng chứng nguồn.
- Không tự tạo số hiệu, số trang hay điều khoản mặc định khi metadata thiếu.
- Áp dụng bộ lọc bảo mật & xác minh nhất quán (pham_vi_truy_cap, la_thu_nghiem,
  trang_thai_xac_minh, trang_thai_hieu_luc) tại cả truy xuất và trước khi xuất đáp án.
"""

from typing import Any, Dict, List, Optional


from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import (
    SO_HIEU_CO_TEP_GOC_XAC_MINH,
    da_co_tep_goc_xac_minh,
)

TRANG_THAI_XAC_MINH_HOP_LE = {"DA_XAC_MINH", "DA_XAC_MINH_HIEU_LUC"}
TRANG_THAI_HIEU_LUC_HOP_LE = {"CON_HIEU_LUC", "DA_XAC_MINH_HIEU_LUC"}

# Các văn bản/số hiệu trong kho hiện tại đã bị chứng minh sai lệch, lỗi thời so với văn bản chính thức UTT
# hoặc thuộc nhóm CHUA_XAC_NHAN_SO_HIEU chứa số liệu/quy định xung đột chưa có tệp gốc xác thực (tep_tai_lieu=0).
# Lưu ý: KHÔNG chặn các văn bản có nguồn cổng thông tin chính thức độc lập đối chiếu khớp nội dung (1441, 1453, 1457, 3827).
SO_HIEU_BI_CHAN_MAC_DINH = {
    "108/TB-TCKT-2025",
    "128/HD-TCKT-2024",
    "3318/QC-ĐHCNGTVT",
    "456/TB-DHCNGTVT-TCKT",
    "102/QC-DHCNGTVT-NB",
    # Mâu thuẫn trực tiếp / lỗi thời so với văn bản chính thức UTT (a16360, a16387, a16089, 4030/QĐ, 2754/QĐ, 4648/QĐ, 6868/QĐ, 2678/QĐ, 1545/QĐ, 4027/QĐ, footer utt.edu.vn)
    "312/TB-HĐTS-2025",
    "512/QD-DHCNGTVT-CTHSSV",
    "368/QĐ-ĐHCNGTVT",
    "1892/QĐ-ĐHCNGTVT-ĐT",
    "845/QĐ-ĐHCNGTVT-VP",
    "782/HD-ĐT-2024",
    # 1545 is validated against the G15 version and chunk contract below.
    "4027/QĐ-ĐHCNGTVT",   # Đoạn DB hiện tại tự thêm 'nhận thẻ khách' & giờ 08h00-17h00 không có trong a6616.html
    "1439/QĐ-ĐHCNGTVT",   # Địa chỉ P. Tân Thịnh đã lỗi thời so với Số 999 Phú Thái, P. Phan Đình Phùng
    "01/GT-DHCNGTVT",     # Ghi sai 'Sắc lệnh số 54' và địa chỉ Vĩnh Phúc / P. Tân Thịnh cũ
    # CHUA_XAC_NHAN_SO_HIEU / PDF scan chưa OCR có xung đột số liệu nội bộ, tạm cách ly cho tới khi nạp văn bản gốc
    "689/QD-DHCNGTVT-KHCN",
    "2104/QC-ĐHCNGTVT-TCCB",
    "215/QD-DHCNGTVT-KTX",
    "1672/QĐ-ĐHCNGTVT-KTĐBCL",
    "921/TB-CTHSSV-2024",
    "542/TB-CTHSSV-2024",
    "12/QC-HĐT-2023",
    "3789/QĐ-ĐHCNGTVT",
    # Các đoạn tóm tắt tổng hợp trong DB chưa đính kèm văn bản gốc xác thực (tep_tai_lieu=0) hoặc lệch địa chỉ/chi tiết cổng thông tin
    "01/DA-DHCNGTVT-2025",
    "1441/QĐ-ĐHCNGTVT",
    "1453/QĐ-ĐHCNGTVT",
    "1457/QĐ-ĐHCNGTVT",
    "3827/QĐ-ĐHCNGTVT",
}

# Các đoạn của 01/DA-DHCNGTVT-2025 bị mâu thuẫn với a16089.html / a16360.html (giữ lại đoạn tổ hợp môn da7c01c1 khớp a16089)
MA_DOAN_BI_CHAN_MAC_DINH = {
    "e3fed36d-a841-42f7-8b0c-3c0b4250c343",  # Ghi điểm sàn 15.00 và mã GTP trái a16360.html / a16089.html
    "609d547a-db22-41cd-a449-4724dacec5d2",  # Ghi xét học bạ riêng năm lớp 12 trái a16089.html (cả 3 năm 10, 11, 12)
    "6dd1accb-3d37-4a59-83ab-fb184a7bea5c",  # Liệt kê ngành Kỹ thuật phần mềm không có trong danh mục TS 2025
}


def chuan_hoa_ung_vien_qa(qa_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Chuẩn hóa bản ghi Q&A thành cấu trúc ứng viên RAG thống nhất."""
    diem_khop = float(qa_dict.get("diem_khop") or 0.0)
    source_type = "QA_EXACT" if diem_khop >= 0.98 else "QA_FUZZY"
    nguon_thuc_te = (qa_dict.get("noi_dung_nguon_thuc_te") or "").strip()
    chunk_id = qa_dict.get("doan_id") or qa_dict.get("chunk_id")

    return {
        "source_type": source_type,
        "qa_id": qa_dict.get("ma_qa") or qa_dict.get("qa_id"),
        "document_id": qa_dict.get("tai_lieu_id") or qa_dict.get("document_id"),
        "chunk_id": chunk_id,
        "ma_doan": chunk_id,
        "doan_id": chunk_id,
        "danh_sach_doan_nguon": qa_dict.get("danh_sach_doan_nguon") or [],
        "cau_hoi_qa_goc": qa_dict.get("cau_hoi"),
        "noi_dung_tra_loi_ung_vien": (qa_dict.get("cau_tra_loi") or "").strip(),
        # Tuyệt đối chỉ lấy nội dung từ đoạn văn bản nguồn thực tế, không lấy cau_tra_loi
        "noi_dung_nguon_thuc_te": nguon_thuc_te,
        "noi_dung": nguon_thuc_te if nguon_thuc_te else (qa_dict.get("cau_tra_loi") or "").strip(),
        "so_hieu": qa_dict.get("so_hieu"),
        "ten_tai_lieu": qa_dict.get("ten_van_ban"),
        "nhan_phien_ban": qa_dict.get("nhan_phien_ban"),
        "so_trang": qa_dict.get("so_trang"),
        "dieu_khoan": qa_dict.get("dieu_khoan"),
        "trang_thai_xac_minh": qa_dict.get("trang_thai_xac_minh") or "DA_XAC_MINH",
        "trang_thai_hieu_luc": qa_dict.get("trang_thai_hieu_luc") or "CON_HIEU_LUC",
        "pham_vi_truy_cap": qa_dict.get("pham_vi_truy_cap") or "CONG_KHAI",
        "la_thu_nghiem": bool(qa_dict.get("la_thu_nghiem", False)),
        "phien_ban_id": qa_dict.get("phien_ban_id"),
        "co_tep_goc_xac_minh": qa_dict.get("co_tep_goc_xac_minh"),
        "nguon_xac_minh_tep_goc": qa_dict.get("nguon_xac_minh_tep_goc"),
        "ly_do_xac_minh_tep_goc": qa_dict.get("ly_do_xac_minh_tep_goc"),
        "diem_truy_xuat": round(diem_khop, 4),
        "diem_rerank": round(diem_khop, 4),
        "diem_so": round(diem_khop, 4),
    }


def chuan_hoa_ung_vien_doan(doan: Dict[str, Any]) -> Dict[str, Any]:
    """Chuẩn hóa đoạn văn bản BM25/Hybrid thành cấu trúc ứng viên RAG thống nhất."""
    noi_dung_goc = (doan.get("noi_dung") or "").strip()
    chunk_id = doan.get("ma_doan") or doan.get("chunk_id")
    diem_truy_xuat = float(
        doan.get("diem_rerank")
        or doan.get("diem_rrf")
        or doan.get("diem_so")
        or doan.get("diem_bm25")
        or 0.0
    )
    hieu_luc = doan.get("trang_thai_hieu_luc") or "DA_XAC_MINH_HIEU_LUC"
    xac_minh = doan.get("trang_thai_xac_minh") or (
        "DA_XAC_MINH" if hieu_luc == "DA_XAC_MINH_HIEU_LUC" else "CHUA_XAC_MINH"
    )

    return {
        "source_type": "DOCUMENT_CHUNK",
        "qa_id": None,
        "document_id": doan.get("tai_lieu_id") or doan.get("document_id"),
        "chunk_id": chunk_id,
        "ma_doan": chunk_id,
        "doan_id": chunk_id,
        "sub_chunk_id": doan.get("sub_chunk_id"),
        "clause_key": doan.get("clause_key"),
        "so_dieu": doan.get("so_dieu"),
        "nhan_khoan": doan.get("nhan_khoan"),
        "danh_sach_trang_nguon": doan.get("danh_sach_trang_nguon") or [],
        "danh_sach_doan_nguon": doan.get("danh_sach_doan_nguon") or [],
        "la_dieu_khoan_lien_trang": bool(doan.get("la_dieu_khoan_lien_trang", False)),
        "cau_hoi_qa_goc": None,
        "noi_dung_tra_loi_ung_vien": noi_dung_goc,
        "noi_dung_nguon_thuc_te": noi_dung_goc,
        "noi_dung": noi_dung_goc,
        "so_hieu": doan.get("so_hieu"),
        "ten_tai_lieu": doan.get("ten_tai_lieu"),
        "nhan_phien_ban": doan.get("nhan_phien_ban"),
        "so_trang": doan.get("so_trang"),
        "dieu_khoan": doan.get("dieu_khoan") or doan.get("duong_dan_tieu_de"),
        "trang_thai_xac_minh": xac_minh,
        "trang_thai_hieu_luc": hieu_luc,
        "pham_vi_truy_cap": doan.get("pham_vi_truy_cap") or "CONG_KHAI",
        "la_thu_nghiem": bool(doan.get("la_thu_nghiem", False)),
        "phien_ban_id": doan.get("phien_ban_id"),
        "co_tep_goc_xac_minh": doan.get("co_tep_goc_xac_minh"),
        "nguon_xac_minh_tep_goc": doan.get("nguon_xac_minh_tep_goc"),
        "ly_do_xac_minh_tep_goc": doan.get("ly_do_xac_minh_tep_goc"),
        "diem_truy_xuat": round(diem_truy_xuat, 4),
        "diem_rerank": float(doan.get("diem_rerank") or diem_truy_xuat),
        "diem_so": float(doan.get("diem_so") or diem_truy_xuat),
        "diem_rrf": float(doan.get("diem_rrf") or diem_truy_xuat),
        "diem_bm25": float(doan.get("diem_bm25") or 0.0),
        "diem_vector": float(doan.get("diem_vector") or 0.0),
    }


def ung_vien_hop_le_bao_mat(
    ung_vien: Dict[str, Any],
    pham_vi_cho_phep: Optional[List[str]] = None,
) -> bool:
    """Kiểm tra nhất quán quyền truy cập, trạng thái xác minh, hiệu lực và thử nghiệm."""
    if pham_vi_cho_phep is None:
        pham_vi_cho_phep = ["CONG_KHAI"]

    if bool(ung_vien.get("la_thu_nghiem", False)):
        return False

    pham_vi = ung_vien.get("pham_vi_truy_cap") or "CONG_KHAI"
    if pham_vi not in pham_vi_cho_phep:
        return False

    xac_minh = ung_vien.get("trang_thai_xac_minh")
    if xac_minh not in TRANG_THAI_XAC_MINH_HOP_LE:
        return False

    hieu_luc = ung_vien.get("trang_thai_hieu_luc")
    if hieu_luc not in TRANG_THAI_HIEU_LUC_HOP_LE:
        return False

    so_hieu = ung_vien.get("so_hieu")
    from ung_dung.tien_ich import guard_1545 as tx
    if str(ung_vien.get("phien_ban_id")) == tx.OLD or str(ung_vien.get("ma_doan")) == tx.SUMMARY:
        return False
    if so_hieu == tx.NUMBER or str(ung_vien.get("document_id")) == tx.DOC:
        proof = ung_vien.get("_g15_rows")
        if not proof or not tx.verify_rows(*proof):
            return False
        if (so_hieu != tx.NUMBER or str(ung_vien.get("document_id")) != tx.DOC
                or str(ung_vien.get("phien_ban_id")) != tx.PB
                or str(ung_vien.get("chunk_id")) not in {str(x["ma_doan"]) for x in proof[0]}):
            return False
    if so_hieu in SO_HIEU_BI_CHAN_MAC_DINH:
        return False
    chunk_id_str = str(ung_vien.get("chunk_id") or ung_vien.get("ma_doan") or ung_vien.get("doan_id") or "")
    if chunk_id_str and chunk_id_str in MA_DOAN_BI_CHAN_MAC_DINH:
        return False
    if "NOI_BO_CAN_BO" not in pham_vi_cho_phep and so_hieu == "102/QC-DHCNGTVT-NB":
        return False

    return True


def loc_bao_mat_va_xac_minh(
    danh_sach_ung_vien: List[Dict[str, Any]],
    pham_vi_cho_phep: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    """Lọc danh sách ứng viên theo bộ quy tắc bảo mật và xác minh thống nhất."""
    return [uv for uv in danh_sach_ung_vien if ung_vien_hop_le_bao_mat(uv, pham_vi_cho_phep)]


def xay_dung_trich_dan_tu_ung_vien(
    ung_vien: Dict[str, Any],
    thu_tu_uu_tien: int = 1,
) -> Optional[Dict[str, Any]]:
    """
    Tạo bản ghi trích dẫn từ ứng viên đã kiểm định.
    - Tuyệt đối không dùng cau_tra_loi Q&A làm doan_trich_yeu.
    - Không bịa số hiệu, số trang hay điều khoản mặc định khi thiếu metadata.
    - Không gán điểm tin cậy cố định 0.98; giữ điểm kỹ thuật không hiệu chuẩn.
    """
    so_hieu = ung_vien.get("so_hieu")
    ten_tai_lieu = ung_vien.get("ten_tai_lieu")
    if not so_hieu or not ten_tai_lieu:
        return None

    noi_dung_nguon = (ung_vien.get("noi_dung_nguon_thuc_te") or "").strip()
    chunk_id = ung_vien.get("chunk_id") or ung_vien.get("ma_doan")

    # Tuyệt đối không tạo trích dẫn cho nguồn chỉ có metadata (thiếu chunk_id hoặc thiếu nội dung đoạn gốc)
    if not chunk_id or not noi_dung_nguon:
        return None

    doan_trich_yeu = noi_dung_nguon[:220] + ("..." if len(noi_dung_nguon) > 220 else "")
    diem_ky_thuat = float(ung_vien.get("diem_truy_xuat") or 0.0)
    da_xm_tep, _ = da_co_tep_goc_xac_minh(ung_vien)
    nhan_xm = (
        "Nguồn văn bản gốc đã đối chiếu"
        if da_xm_tep
        else "Đoạn trích đối chiếu (chưa đính kèm PDF gốc)"
    )

    return {
        "ma_doan": chunk_id,
        "chunk_id": chunk_id,
        "ten_tai_lieu": ten_tai_lieu,
        "so_hieu_tai_lieu": so_hieu,
        "nhan_phien_ban": ung_vien.get("nhan_phien_ban"),
        "so_trang": ung_vien.get("so_trang"),
        "dieu_khoan": ung_vien.get("dieu_khoan"),
        "doan_trich_yeu": doan_trich_yeu,
        "diem_tin_cay": round(diem_ky_thuat, 4),
        "diem_ky_thuat_khong_hieu_chuan": True,
        "thu_tu_uu_tien": thu_tu_uu_tien,
        "da_xac_minh_tep_goc": da_xm_tep,
        "nhan_xac_minh_nguon": nhan_xm,
    }


def mo_rong_trich_dan_lien_trang(
    ung_vien: Dict[str, Any],
    danh_sach_hien_tai: List[Dict[str, Any]],
    da_thay_keys: set,
) -> None:
    """
    Khi một điều khoản được nối liên trang trong bộ nhớ (la_dieu_khoan_lien_trang=True),
    xuất đầy đủ trích dẫn cho từng trang PDF gốc đã đóng góp văn bản vào điều khoản đó
    (giữ nguyên 100% UUID ma_doan gốc để thỏa mãn khóa ngoại bảng trich_dan_tin_nhan).
    """
    ds_nguon = ung_vien.get("danh_sach_doan_nguon") or []
    if ung_vien.get("la_dieu_khoan_lien_trang") and len(ds_nguon) >= 2:
        for ng_item in ds_nguon:
            md_ng = ng_item.get("ma_doan")
            st_ng = ng_item.get("so_trang")
            key = (ung_vien.get("so_hieu"), st_ng, str(md_ng or ""))
            if not md_ng or key in da_thay_keys:
                continue
            uv_page = dict(ung_vien)
            uv_page["ma_doan"] = md_ng
            uv_page["chunk_id"] = md_ng
            uv_page["so_trang"] = st_ng
            if "co_tep_goc_xac_minh" in ng_item:
                uv_page["co_tep_goc_xac_minh"] = ng_item.get("co_tep_goc_xac_minh")
            if "nguon_xac_minh_tep_goc" in ng_item:
                uv_page["nguon_xac_minh_tep_goc"] = ng_item.get("nguon_xac_minh_tep_goc")
            if "ly_do_xac_minh_tep_goc" in ng_item:
                uv_page["ly_do_xac_minh_tep_goc"] = ng_item.get("ly_do_xac_minh_tep_goc")
            if "phien_ban_id" in ng_item:
                uv_page["phien_ban_id"] = ng_item.get("phien_ban_id")
            if (ng_item.get("noi_dung") or "").strip():
                uv_page["noi_dung_nguon_thuc_te"] = ng_item["noi_dung"].strip()
            td_p = xay_dung_trich_dan_tu_ung_vien(
                uv_page, thu_tu_uu_tien=len(danh_sach_hien_tai) + 1
            )
            if td_p:
                da_thay_keys.add(key)
                danh_sach_hien_tai.append(td_p)
        return

    key_single = (
        ung_vien.get("so_hieu"),
        ung_vien.get("so_trang"),
        str(ung_vien.get("ma_doan") or ung_vien.get("chunk_id") or ""),
    )
    if key_single in da_thay_keys:
        return
    td_s = xay_dung_trich_dan_tu_ung_vien(
        ung_vien, thu_tu_uu_tien=len(danh_sach_hien_tai) + 1
    )
    if td_s:
        da_thay_keys.add(key_single)
        danh_sach_hien_tai.append(td_s)
