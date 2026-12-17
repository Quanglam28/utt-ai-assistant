"""
Module xử lý trích xuất văn bản từ tệp PDF và DOCX tiếng Việt.
Hỗ trợ đếm trang cho PDF và đánh chỉ số vị trí cho DOCX.
"""

import os
import hashlib
from typing import List, Dict, Any, Tuple
from pypdf import PdfReader
from docx import Document


class XuLyTepTaiLieu:
    """Lớp xử lý giải mã, trích xuất text và metadata từ tệp tài liệu văn bản."""

    @staticmethod
    def tinh_ma_bam_sha256(duong_dan_tep: str) -> str:
        """Tính mã băm SHA256 để chống trùng lặp tệp."""
        hasher = hashlib.sha256()
        with open(duong_dan_tep, "rb") as f:
            for khoi in iter(lambda: f.read(65536), b""):
                hasher.update(khoi)
        return hasher.hexdigest()

    @staticmethod
    def trich_xuat_pdf(duong_dan_tep: str) -> List[Dict[str, Any]]:
        """
        Trích xuất văn bản thô từ tệp PDF kèm theo số trang vật lý chính xác.
        Trả về danh sách: [{"so_trang": 1, "van_ban": "...", "canh_bao_scan": False}]
        """
        if not os.path.exists(duong_dan_tep):
            raise FileNotFoundError(f"Không tìm thấy tệp PDF tại: {duong_dan_tep}")

        ket_qua = []
        doc_pdf = PdfReader(duong_dan_tep)
        tong_so_trang = len(doc_pdf.pages)

        for chi_so_trang, trang in enumerate(doc_pdf.pages):
            so_trang_thuc = chi_so_trang + 1
            van_ban = trang.extract_text() or ""
            van_ban_chuan_hoa = van_ban.strip()

            # Kiểm tra nếu trang có độ dài text quá ngắn nghi là tệp scan ảnh
            canh_bao_scan = len(van_ban_chuan_hoa) < 50

            ket_qua.append({
                "so_trang": so_trang_thuc,
                "van_ban": van_ban_chuan_hoa,
                "canh_bao_scan": canh_bao_scan
            })

        return ket_qua

    @staticmethod
    def trich_xuat_docx(duong_dan_tep: str) -> List[Dict[str, Any]]:
        """
        Trích xuất văn bản từ tệp Word (.docx).
        Vì DOCX không có số trang vật lý cố định, sử dụng chỉ số đoạn văn bản và mục (section).
        """
        if not os.path.exists(duong_dan_tep):
            raise FileNotFoundError(f"Không tìm thấy tệp DOCX tại: {duong_dan_tep}")

        tai_lieu_word = Document(duong_dan_tep)
        cac_doan_van = []
        van_ban_tam = []
        uoc_luong_trang = 1
        so_ky_tu_hien_tai = 0

        for p in tai_lieu_word.paragraphs:
            text = p.text.strip()
            if not text:
                continue
            van_ban_tam.append(text)
            so_ky_tu_hien_tai += len(text)

            # Ước lượng khoảng 2500 ký tự tương đương 1 trang A4 chuẩn
            if so_ky_tu_hien_tai >= 2500:
                cac_doan_van.append({
                    "so_trang": uoc_luong_trang,
                    "van_ban": "\n".join(van_ban_tam),
                    "canh_bao_scan": False
                })
                van_ban_tam = []
                so_ky_tu_hien_tai = 0
                uoc_luong_trang += 1

        if van_ban_tam:
            cac_doan_van.append({
                "so_trang": uoc_luong_trang,
                "van_ban": "\n".join(van_ban_tam),
                "canh_bao_scan": False
            })

        return cac_doan_van
