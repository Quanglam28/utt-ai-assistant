"""
Unit Test cho FAISS Adapter (BoMayTimKiemVectorFAISS) — không tải model thật, không xóa cache cũ.
Kiểm thử:
1. Phân giải đường dẫn HF_HUB_CACHE -> HF_HOME/hub -> mặc định.
2. Cache thiếu/hỏng (0-byte modules.json, thiếu trọng số) -> trả về [] và faiss_active=False.
3. Ngoại lệ khi nạp SentenceTransformer -> bắt an toàn, faiss_active=False, tim_kiem() trả [].
4. Model giả lập (mock) -> tạo IndexFlatIP, faiss_active=True, tim_kiem() trả kết quả đúng thứ tự.
"""

import os
import sys
import tempfile
import unittest
from unittest.mock import patch
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from ung_dung.tim_kiem.tim_kiem_vector import BoMayTimKiemVectorFAISS


class _MockEmbeddingModel:
    def encode(self, texts, convert_to_numpy=True, show_progress_bar=False):
        vecs = []
        for t in texts:
            low = t.lower()
            if "học bổng" in low:
                vecs.append([1.0, 0.0, 0.0, 0.0])
            elif "tốt nghiệp" in low:
                vecs.append([0.0, 1.0, 0.0, 0.0])
            else:
                vecs.append([0.0, 0.0, 1.0, 0.0])
        return np.array(vecs, dtype=np.float32)


class TestFaissAdapterSafety(unittest.TestCase):
    def test_cache_path_resolution(self):
        with patch.dict(os.environ, {"HF_HUB_CACHE": "D:\\custom_hub", "HF_HOME": "D:\\ignored_home"}, clear=False):
            self.assertEqual(BoMayTimKiemVectorFAISS._xac_dinh_thu_muc_hub_cache(), "D:\\custom_hub")

        with patch.dict(os.environ, {"HF_HUB_CACHE": "", "HF_HOME": "D:\\hf_home"}, clear=False):
            self.assertEqual(
                BoMayTimKiemVectorFAISS._xac_dinh_thu_muc_hub_cache(),
                os.path.join("D:\\hf_home", "hub"),
            )

    def test_missing_or_corrupted_cache_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch.dict(os.environ, {"HF_HUB_CACHE": tmpdir, "HF_HOME": ""}, clear=False):
                vec = BoMayTimKiemVectorFAISS()
                self.assertFalse(vec.kiem_tra_trang_thai_cache())
                self.assertEqual(vec.trang_thai_cache, "CHUA_TAI_CACHE")
                vec.cap_nhat_chi_muc([{"noi_dung": "Quy chế 1710", "so_hieu": "1710"}])
                self.assertFalse(vec.faiss_active)
                res = vec.tim_kiem("Quy chế 1710")
                self.assertIsInstance(res, list)
                self.assertEqual(res, [])

            # Cache có thư mục nhưng modules.json 0 byte
            model_dir = os.path.join(tmpdir, "models--sentence-transformers--paraphrase-multilingual-MiniLM-L12-v2", "snapshots", "abc")
            os.makedirs(model_dir, exist_ok=True)
            with open(os.path.join(model_dir, "modules.json"), "w", encoding="utf-8") as f:
                f.write("")
            with patch.dict(os.environ, {"HF_HUB_CACHE": tmpdir, "HF_HOME": ""}, clear=False):
                vec2 = BoMayTimKiemVectorFAISS()
                self.assertFalse(vec2.kiem_tra_trang_thai_cache())
                self.assertEqual(vec2.trang_thai_cache, "CACHE_LOI_HOAC_THIEU_TRONG_SO")
                self.assertEqual(vec2.tim_kiem("test"), [])

    def test_model_load_exception_handled_safely(self):
        vec = BoMayTimKiemVectorFAISS()
        with patch.object(vec, "kiem_tra_trang_thai_cache", return_value=True):
            with patch("ung_dung.tim_kiem.tim_kiem_vector.SentenceTransformer", side_effect=RuntimeError("corrupt weights")):
                vec.cap_nhat_chi_muc([{"noi_dung": "Điều 11 QĐ 1710", "so_hieu": "1710"}])
                self.assertFalse(vec.faiss_active)
                self.assertEqual(vec.trang_thai_cache, "LOI_KHOI_TAO_MO_HINH")
                self.assertEqual(vec.tim_kiem("cảnh báo"), [])

    def test_mock_model_sets_faiss_active_and_searches(self):
        vec = BoMayTimKiemVectorFAISS()
        vec.mo_hinh = _MockEmbeddingModel()
        docs = [
            {"noi_dung": "Điều kiện xét học bổng khuyến khích học tập", "so_hieu": "1672"},
            {"noi_dung": "Điều kiện công nhận tốt nghiệp đại học", "so_hieu": "1710"},
        ]
        vec.cap_nhat_chi_muc(docs)
        self.assertTrue(vec.faiss_active)
        self.assertEqual(vec.chieu_vector, 4)
        res = vec.tim_kiem("học bổng", top_k=2)
        self.assertIsInstance(res, list)
        self.assertGreater(len(res), 0)
        self.assertEqual(res[0]["so_hieu"], "1672")
        self.assertIn("diem_vector", res[0])

        # Nếu mo_hinh bị mất sau khi tạo index -> tim_kiem vẫn trả [] (không bao giờ None)
        vec.mo_hinh = None
        with patch.object(vec, "kiem_tra_trang_thai_cache", return_value=False):
            res_after = vec.tim_kiem("học bổng")
            self.assertIsInstance(res_after, list)
            self.assertEqual(res_after, [])

    def test_runtime_query_error_disables_broken_index_and_returns_empty(self):
        vec = BoMayTimKiemVectorFAISS()
        vec.mo_hinh = _MockEmbeddingModel()
        docs = [{"noi_dung": "Điều kiện xét học bổng", "so_hieu": "1672"}]
        vec.cap_nhat_chi_muc(docs)
        self.assertTrue(vec.faiss_active)

        # Mô phỏng lỗi runtime khi encode câu truy vấn
        with patch.object(vec.mo_hinh, "encode", side_effect=RuntimeError("CUDA/CPU OOM")):
            res = vec.tim_kiem("học bổng")
            self.assertIsInstance(res, list)
            self.assertEqual(res, [])
            self.assertFalse(vec.faiss_active)
            self.assertIsNone(vec.chi_muc_faiss)
            self.assertEqual(vec.trang_thai_cache, "LOI_TRUY_VAN_FAISS")
            self.assertIn("RuntimeError", vec.ly_do_fallback)

        # Gọi lại lần nữa không sử dụng lại chỉ mục hỏng
        self.assertEqual(vec.tim_kiem("học bổng"), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
