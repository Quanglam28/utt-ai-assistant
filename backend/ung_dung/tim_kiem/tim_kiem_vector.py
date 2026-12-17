"""
Module tìm kiếm ngữ nghĩa Dense Retrieval sử dụng Multilingual E5 Small và FAISS IndexFlatIP.
Yêu cầu cốt lõi của Đề tài 04:
- Mô hình: intfloat/multilingual-e5-small (hoặc sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 làm fallback nhẹ)
- Tiền tố: 'passage: ' khi nhúng văn bản và 'query: ' khi nhúng câu hỏi
- Chỉ mục: FAISS chuẩn hóa cosine similarity (IndexFlatIP sau khi normalize L2)
"""

import os
from typing import List, Dict, Any, Optional
import numpy as np

try:
    import faiss
    from sentence_transformers import SentenceTransformer
    CO_THU_VIEN_AI = True
except ImportError:
    CO_THU_VIEN_AI = False


class BoMayTimKiemVectorFAISS:
    """Bộ tìm kiếm ngữ nghĩa Dense Vector Search bằng FAISS và mô hình nhúng tiếng Việt."""

    def __init__(self, ten_mo_hinh: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
        self.ten_mo_hinh = ten_mo_hinh
        self.mo_hinh: Optional[Any] = None
        self.chi_muc_faiss: Optional[Any] = None
        self.danh_sach_doan: List[Dict[str, Any]] = []
        self.chieu_vector = 384
        self.faiss_active: bool = False
        self.trang_thai_cache: str = "CHUA_KIEM_TRA"
        self.ly_do_fallback: Optional[str] = None

    @staticmethod
    def _xac_dinh_thu_muc_hub_cache() -> str:
        """Xác định thư mục Hugging Face Hub cache theo chuẩn HF_HUB_CACHE -> HF_HOME/hub -> ~/.cache/huggingface/hub."""
        hf_hub_cache = os.environ.get("HF_HUB_CACHE", "").strip()
        if hf_hub_cache:
            return hf_hub_cache
        hf_home = os.environ.get("HF_HOME", "").strip()
        if hf_home:
            return os.path.join(hf_home, "hub")
        return os.path.join(os.path.expanduser("~"), ".cache", "huggingface", "hub")

    def kiem_tra_trang_thai_cache(self) -> bool:
        """Kiểm tra tính toàn vẹn trọng số Hugging Face cục bộ trước khi nạp SentenceTransformer."""
        if os.environ.get("FAISS_ACTIVE", "").strip().lower() in ("false", "0", "no"):
            self.faiss_active = False
            self.trang_thai_cache = "TAT_BOI_CAU_HINH"
            self.ly_do_fallback = "FAISS đang bị tắt theo cấu hình FAISS_ACTIVE=False (BM25-only)."
            return False

        if not CO_THU_VIEN_AI:
            self.faiss_active = False
            self.trang_thai_cache = "THIEU_THU_VIEN_AI"
            self.ly_do_fallback = "Thiếu thư viện faiss hoặc sentence-transformers."
            return False

        hub_dir = self._xac_dinh_thu_muc_hub_cache()
        model_slug = f"models--{self.ten_mo_hinh.replace('/', '--')}"
        model_dir = os.path.join(hub_dir, model_slug)
        if not os.path.exists(model_dir):
            self.faiss_active = False
            self.trang_thai_cache = "CHUA_TAI_CACHE"
            self.ly_do_fallback = f"Không tìm thấy thư mục cache cục bộ tại {model_dir}."
            return False

        has_valid_modules = False
        has_weights = False
        for root, _, files in os.walk(model_dir):
            for fn in files:
                fp = os.path.join(root, fn)
                if fn == "modules.json" and os.path.getsize(fp) > 0:
                    has_valid_modules = True
                if fn in ("model.safetensors", "pytorch_model.bin") and os.path.getsize(fp) > 1024 * 1024:
                    has_weights = True

        if not has_valid_modules or not has_weights:
            self.faiss_active = False
            self.trang_thai_cache = "CACHE_LOI_HOAC_THIEU_TRONG_SO"
            self.ly_do_fallback = (
                f"Cache HF tại {model_dir} bị hỏng/thiếu trọng số "
                f"(valid_modules={has_valid_modules}, has_weights={has_weights}); hệ thống chạy fallback BM25-only."
            )
            return False

        self.trang_thai_cache = "SAN_SANG"
        self.ly_do_fallback = None
        return True

    def khoi_tao_mo_hinh(self):
        """Tải mô hình nhúng vào bộ nhớ khi cần thiết (Lazy Loading), kiểm tra cache và bắt ngoại lệ an toàn."""
        if self.mo_hinh is None and CO_THU_VIEN_AI:
            if not self.kiem_tra_trang_thai_cache():
                return
            try:
                self.mo_hinh = SentenceTransformer(self.ten_mo_hinh, local_files_only=True)
            except Exception as exc:
                self.mo_hinh = None
                self.faiss_active = False
                self.trang_thai_cache = "LOI_KHOI_TAO_MO_HINH"
                self.ly_do_fallback = f"Không thể nạp SentenceTransformer ({type(exc).__name__}): {exc}"

    def cap_nhat_chi_muc(self, danh_sach_doan: List[Dict[str, Any]]):
        """Tạo mới hoặc cập nhật chỉ mục FAISS từ danh sách đoạn văn bản; chỉ bật faiss_active khi thử tìm kiếm thành công."""
        self.danh_sach_doan = danh_sach_doan
        self.faiss_active = False
        if not danh_sach_doan or not CO_THU_VIEN_AI:
            self.chi_muc_faiss = None
            return

        self.khoi_tao_mo_hinh()
        if self.mo_hinh is None:
            self.chi_muc_faiss = None
            return
        try:
            cac_cau = []
            for d in danh_sach_doan:
                text = d.get("noi_dung", "").strip()
                if "e5" in self.ten_mo_hinh.lower():
                    cac_cau.append(f"passage: {text}")
                else:
                    cac_cau.append(text)

            vector_nhung = self.mo_hinh.encode(cac_cau, convert_to_numpy=True, show_progress_bar=False)
            vector_nhung = np.asarray(vector_nhung, dtype=np.float32)
            faiss.normalize_L2(vector_nhung)

            self.chieu_vector = int(vector_nhung.shape[1])
            chi_muc = faiss.IndexFlatIP(self.chieu_vector)
            chi_muc.add(vector_nhung)
            # Thử tìm kiếm xác nhận index hoạt động thực tế trước khi bật faiss_active
            diem_thu, chi_so_thu = chi_muc.search(vector_nhung[:1], 1)
            if len(chi_so_thu) > 0 and chi_so_thu[0][0] >= 0:
                self.chi_muc_faiss = chi_muc
                self.faiss_active = True
            else:
                self.chi_muc_faiss = None
                self.faiss_active = False
        except Exception as exc:
            self.chi_muc_faiss = None
            self.faiss_active = False
            self.ly_do_fallback = f"Lỗi xây dựng chỉ mục FAISS ({type(exc).__name__}): {exc}"

    def tim_kiem(self, cau_hoi: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Truy xuất Top-K đoạn tương đồng ngữ nghĩa nhất với câu hỏi. Luôn trả về List[Dict] (không bao giờ None)."""
        if self.chi_muc_faiss is None or not self.danh_sach_doan or not CO_THU_VIEN_AI or not self.faiss_active:
            return []

        if self.mo_hinh is None:
            self.khoi_tao_mo_hinh()
        if self.mo_hinh is None:
            self.chi_muc_faiss = None
            self.faiss_active = False
            return []

        try:
            cau_truy_van = f"query: {cau_hoi}" if "e5" in self.ten_mo_hinh.lower() else cau_hoi
            vector_hoi = self.mo_hinh.encode([cau_truy_van], convert_to_numpy=True)
            vector_hoi = np.asarray(vector_hoi, dtype=np.float32)
            faiss.normalize_L2(vector_hoi)

            diem_so, chi_so = self.chi_muc_faiss.search(vector_hoi, min(top_k, len(self.danh_sach_doan)))

            ket_qua: List[Dict[str, Any]] = []
            for d, idx in zip(diem_so[0], chi_so[0]):
                if 0 <= idx < len(self.danh_sach_doan):
                    muc = dict(self.danh_sach_doan[idx])
                    muc["diem_vector"] = float(d)
                    ket_qua.append(muc)
            return ket_qua
        except Exception as exc:
            self.faiss_active = False
            self.chi_muc_faiss = None
            self.trang_thai_cache = "LOI_TRUY_VAN_FAISS"
            self.ly_do_fallback = f"Lỗi truy vấn vector FAISS ({type(exc).__name__}): {str(exc)[:160]}"
            return []
