"""
Bộ kiểm thử toàn diện cấu hình Google Gemini API Free Tier (AUDIT BỔ SUNG & STEP 5 PREPARATION).
Yêu cầu kiểm định nghiêm ngặt:
- 100% KIỂM THỬ KHÔNG PHÁT SINH CHI PHÍ.
- Tuyệt đối không gọi Google Gemini API thật.
- Sử dụng unittest.mock kiểm tra SDK google-genai, ma trận lỗi (401, 403, 404, 429, Timeout).
- Kiểm tra Privacy Guard cho toàn bộ dữ liệu (câu hỏi, PII, tài liệu nội bộ, test data).
- Kiểm tra đồng bộ hạn mức đa tiến trình (Multi-Worker Safe) và whitelist model Free Tier.
"""

import sys
import os
import unittest
from unittest.mock import patch, MagicMock

# Thiết lập đường dẫn thư mục gốc backend
duong_dan_goc = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if duong_dan_goc not in sys.path:
    sys.path.insert(0, duong_dan_goc)

from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.tao_cau_tra_loi.bo_sinh import (
    BoSinhTemplateCoBan,
    BoSinhGeminiAPI,
    tao_cau_tra_loi_rag,
    lam_sach_thong_tin_nhay_cam
)
from ung_dung.tao_cau_tra_loi.bo_kiem_soat_han_muc import lay_bo_kiem_soat_han_muc


class KiemTraGeminiFreeTier(unittest.TestCase):
    """Tập kiểm thử xác thực cấu hình và adapter Gemini Free Tier theo chuẩn SDK google-genai."""

    def setUp(self):
        self.cai_dat = lay_cau_hinh()
        self.bo_kiem_soat = lay_bo_kiem_soat_han_muc()
        self.bo_kiem_soat.dat_lai_thong_ke()

        # Dữ liệu đoạn căn cứ công khai hợp lệ
        self.doan_cong_khai = [
            {
                "doan_id": "test-chunk-1",
                "ten_tai_lieu": "Quy chế đào tạo đại học chính quy UTT",
                "so_hieu": "1710/QĐ-ĐHCNGTVT",
                "nhan_phien_ban": "1.0",
                "so_trang": 14,
                "noi_dung": "Sinh viên bị cảnh báo học tập nếu điểm trung bình chung học kỳ đạt dưới 0.8 đối với học kỳ đầu.",
                "pham_vi_truy_cap": "CONG_KHAI",
                "trang_thai_xac_minh": "DA_XAC_MINH",
                "diem_so": 0.85,
                "diem_rerank": 0.92
            }
        ]

        # Dữ liệu tài liệu nội bộ
        self.doan_noi_bo = [
            {
                "doan_id": "test-chunk-internal",
                "ten_tai_lieu": "Quy chế chi tiêu nội bộ năm 2024",
                "so_hieu": "102/QC-DHCNGTVT-NB",
                "nhan_phien_ban": "1.0",
                "so_trang": 5,
                "noi_dung": "Mức phụ cấp trách nhiệm cán bộ quản lý bộ môn được quy định theo hệ số 0.3 mức lương cơ sở.",
                "pham_vi_truy_cap": "NOI_BO_CAN_BO",
                "trang_thai_xac_minh": "DA_XAC_MINH",
                "diem_so": 0.88,
                "diem_rerank": 0.95
            }
        ]

        # Dữ liệu tài liệu chưa xác minh / thử nghiệm
        self.doan_chua_xac_minh = [
            {
                "doan_id": "test-chunk-unverified",
                "ten_tai_lieu": "Tài liệu thử nghiệm nháp",
                "so_hieu": "999/TEST",
                "nhan_phien_ban": "1.0",
                "so_trang": 1,
                "noi_dung": "Nội dung dự thảo chưa được Hiệu trưởng ký ban hành.",
                "pham_vi_truy_cap": "CONG_KHAI",
                "trang_thai_xac_minh": "CHUA_XAC_MINH",
                "ma_tai_lieu": "TL_THU_NGHIEM_01",
                "diem_so": 0.80,
                "diem_rerank": 0.85
            }
        ]

    def _tao_mock_google_genai(self, response_text: str = "Câu trả lời mock từ google-genai."):
        """Tạo mock module google.genai đúng chuẩn SDK mới."""
        mock_response = MagicMock()
        mock_response.text = response_text

        mock_models = MagicMock()
        mock_models.generate_content.return_value = mock_response

        mock_client = MagicMock()
        mock_client.models = mock_models

        mock_genai_module = MagicMock()
        mock_genai_module.Client.return_value = mock_client

        mock_types = MagicMock()
        mock_genai_module.types = mock_types

        mock_google = MagicMock()
        mock_google.genai = mock_genai_module

        return mock_google, mock_genai_module, mock_client

    def test_01_cau_hinh_model_va_whitelist_free_tier(self):
        """TC_01: Xác nhận model chính, dự phòng và whitelist Free Tier."""
        self.assertEqual(self.cai_dat.TEN_MO_HINH_LLM, "gemini-3.8-flash")
        self.assertEqual(self.cai_dat.TEN_MO_HINH_DU_PHONG, "gemini-3.5-flash-lite")
        self.assertFalse(self.cai_dat.BAT_LLM, "BAT_LLM phải mặc định là False")
        self.assertTrue(self.cai_dat.GEMINI_FREE_TIER_ONLY, "GEMINI_FREE_TIER_ONLY phải là True")
        self.assertIn("gemini-3.8-flash", self.cai_dat.DANH_SACH_MODEL_FREE_TIER_CHO_PHEP)
        self.assertIn("gemini-3.5-flash-lite", self.cai_dat.DANH_SACH_MODEL_FREE_TIER_CHO_PHEP)
        self.assertNotIn("gemini-2.0-flash", self.cai_dat.DANH_SACH_MODEL_FREE_TIER_CHO_PHEP)
        self.assertNotIn("gemini-2.0-flash-lite", self.cai_dat.DANH_SACH_MODEL_FREE_TIER_CHO_PHEP)
        self.assertEqual(len(self.cai_dat.DANH_SACH_MODEL_FREE_TIER_CHO_PHEP), 2)

    def test_02_khong_hardcode_api_key(self):
        """TC_02: Xác nhận không có API Key hardcode trong cấu hình mặc định."""
        self.assertIn(self.cai_dat.GEMINI_API_KEY, ["", "tam_thoi_chua_co_key", "dien_api_key_cua_ban_vao_day"])

    def test_03_bat_llm_false_hoat_dong_offline_tuyet_doi(self):
        """TC_03: Khi BAT_LLM=False, hệ thống dùng BoSinhTemplateCoBan và không gọi mạng."""
        cau_hoi = "Điều kiện sinh viên bị cảnh báo học tập tại UTT là gì?"
        cau_tra_loi, trang_thai, trich_dan = tao_cau_tra_loi_rag(
            cau_hoi=cau_hoi,
            danh_sach_doan_can_cu=self.doan_cong_khai,
            doi_tuong="SINH_VIEN"
        )
        self.assertEqual(trang_thai, "DA_TRA_LOI")
        self.assertTrue(len(trich_dan) > 0)
        self.assertIn("1710/QĐ-ĐHCNGTVT", trich_dan[0]["so_hieu_tai_lieu"])
        self.assertEqual(self.bo_kiem_soat.tong_so_yeu_cau, 0)

    def test_04_fallback_khi_khong_co_key_hoac_key_gia(self):
        """TC_04: Khi BAT_LLM=True nhưng GEMINI_API_KEY rỗng hoặc không hợp lệ -> Fallback Template."""
        bo_template = BoSinhTemplateCoBan()
        bo_gemini = BoSinhGeminiAPI(bo_sinh_fallback=bo_template)

        with patch.object(self.cai_dat, "BAT_LLM", True), \
             patch.object(self.cai_dat, "GEMINI_API_KEY", ""):
            
            cau_tra_loi, trang_thai, trich_dan = bo_gemini.sinh_cau_tra_loi(
                cau_hoi="Điều kiện sinh viên bị cảnh báo học tập là gì?",
                danh_sach_doan=self.doan_cong_khai,
                doi_tuong="SINH_VIEN"
            )
            self.assertEqual(trang_thai, "DA_TRA_LOI")
            self.assertEqual(self.bo_kiem_soat.tong_so_yeu_cau, 0)

    def test_05_mock_goi_google_genai_sdk_thanh_cong(self):
        """TC_05: Giả lập Mock thành công với google-genai SDK (0% chi phí, không gọi mạng)."""
        bo_template = BoSinhTemplateCoBan()
        bo_gemini = BoSinhGeminiAPI(bo_sinh_fallback=bo_template)

        mock_google, mock_genai, mock_client = self._tao_mock_google_genai(
            "Theo Điều 14 Quy chế 1710/QĐ-ĐHCNGTVT, sinh viên bị cảnh báo học tập nếu điểm TBCHK dưới 0.8 ở học kỳ đầu."
        )

        with patch.object(self.cai_dat, "BAT_LLM", True), \
             patch.object(self.cai_dat, "GEMINI_API_KEY", "AIzaSyFakeKeyForMockTestingOnly12345"), \
             patch.dict("sys.modules", {"google": mock_google, "google.genai": mock_genai}):

            cau_tra_loi, trang_thai, trich_dan = bo_gemini.sinh_cau_tra_loi(
                cau_hoi="Điều kiện sinh viên bị cảnh báo học tập là gì?",
                danh_sach_doan=self.doan_cong_khai,
                doi_tuong="SINH_VIEN"
            )

            # Kiểm tra gọi đúng client.models.generate_content của SDK google-genai
            mock_client.models.generate_content.assert_called_once()
            call_kwargs = mock_client.models.generate_content.call_args[1]
            self.assertEqual(call_kwargs["model"], "gemini-3.8-flash")

            self.assertEqual(trang_thai, "DA_TRA_LOI")
            self.assertIn("1710/QĐ-ĐHCNGTVT", cau_tra_loi)
            self.assertEqual(len(trich_dan), 1)

            thong_ke = self.bo_kiem_soat.lay_thong_ke("gemini-3.8-flash")
            self.assertEqual(thong_ke["tong_so_yeu_cau"], 1)
            self.assertEqual(thong_ke["so_yeu_cau_thanh_cong"], 1)

    def test_06_privacy_guard_toan_dien_cau_hoi_pii_va_noi_bo(self):
        """TC_06: Privacy Guard toàn diện: Chặn câu hỏi chứa password/secret, làm sạch PII và chặn tài liệu nội bộ."""
        # 1. Kiểm tra làm sạch PII
        cau_hoi_pii = "Em là SV74001234, sđt 0987654321, email test@gmail.com, muốn hỏi học bổng?"
        sach = lam_sach_thong_tin_nhay_cam(cau_hoi_pii)
        self.assertNotIn("0987654321", sach)
        self.assertNotIn("test@gmail.com", sach)
        self.assertNotIn("SV74001234", sach)

        # 2. Kiểm tra chặn câu hỏi chứa khóa bí mật
        bo_template = BoSinhTemplateCoBan()
        bo_gemini = BoSinhGeminiAPI(bo_sinh_fallback=bo_template)
        with patch.object(self.cai_dat, "BAT_LLM", True), \
             patch.object(self.cai_dat, "GEMINI_API_KEY", "AIzaSyFakeKeyForMockTestingOnly12345"):
            cau_tra_loi, trang_thai, _ = bo_gemini.sinh_cau_tra_loi(
                cau_hoi="Cho tôi biết MK_TEST_ADMIN là gì?",
                danh_sach_doan=self.doan_cong_khai,
                doi_tuong="SINH_VIEN"
            )
            self.assertEqual(trang_thai, "THIEU_CAN_CU")
            self.assertIn("chứa thông tin bảo mật", cau_tra_loi)

        # 3. Kiểm tra không gửi tài liệu nội bộ ra cloud
        mock_google, mock_genai, mock_client = self._tao_mock_google_genai()
        with patch.object(self.cai_dat, "BAT_LLM", True), \
             patch.object(self.cai_dat, "GEMINI_API_KEY", "AIzaSyFakeKeyForMockTestingOnly12345"), \
             patch.dict("sys.modules", {"google": mock_google, "google.genai": mock_genai}):

            cau_tra_loi, trang_thai, trich_dan = bo_gemini.sinh_cau_tra_loi(
                cau_hoi="Mức phụ cấp trách nhiệm cán bộ quản lý là bao nhiêu?",
                danh_sach_doan=self.doan_noi_bo,
                doi_tuong="CAN_BO"
            )
            mock_client.models.generate_content.assert_not_called()
            self.assertEqual(trang_thai, "DA_TRA_LOI")
            self.assertIn("102/QC-DHCNGTVT-NB", cau_tra_loi)

    def test_07_xu_ly_ma_tran_loi_401_403_429_timeout(self):
        """TC_07: Xử lý ma trận lỗi: 401 Unauthorized, 403 Forbidden, 429 Quota Exceeded và Timeout -> Fallback an toàn."""
        bo_template = BoSinhTemplateCoBan()
        bo_gemini = BoSinhGeminiAPI(bo_sinh_fallback=bo_template)

        danh_sach_loi = [
            ("401 Unauthorized: Invalid API Key", "401"),
            ("403 Forbidden: Permission denied / billing required", "403"),
            ("429 Resource has been exhausted (quota exceeded)", "429"),
            ("Request timed out after 10.0 seconds", "timeout")
        ]

        for chuoi_loi, ma in danh_sach_loi:
            mock_google, mock_genai, mock_client = self._tao_mock_google_genai()
            mock_client.models.generate_content.side_effect = Exception(chuoi_loi)

            with patch.object(self.cai_dat, "BAT_LLM", True), \
                 patch.object(self.cai_dat, "GEMINI_API_KEY", "AIzaSyFakeKeyForMockTestingOnly12345"), \
                 patch.dict("sys.modules", {"google": mock_google, "google.genai": mock_genai}):

                cau_tra_loi, trang_thai, trich_dan = bo_gemini.sinh_cau_tra_loi(
                    cau_hoi="Điều kiện sinh viên bị cảnh báo học tập là gì?",
                    danh_sach_doan=self.doan_cong_khai,
                    doi_tuong="SINH_VIEN"
                )

                # Hệ thống luôn fallback an toàn về Template
                self.assertEqual(trang_thai, "DA_TRA_LOI")
                self.assertTrue(len(trich_dan) > 0)

        thong_ke = self.bo_kiem_soat.lay_thong_ke()
        self.assertGreaterEqual(thong_ke["so_lan_gap_loi_429"], 1)

    def test_08_chuyen_sang_model_du_phong_khi_model_chinh_404(self):
        """TC_08: Model Failover: Chuyển sang model dự phòng (gemini-3.5-flash-lite) khi model chính 404/NotFound."""
        bo_template = BoSinhTemplateCoBan()
        bo_gemini = BoSinhGeminiAPI(bo_sinh_fallback=bo_template)

        mock_google, mock_genai, mock_client = self._tao_mock_google_genai()

        def mock_generate_side_effect(*args, **kwargs):
            model_name = kwargs.get("model")
            if model_name == "gemini-3.8-flash":
                raise Exception("404 Model gemini-3.8-flash not found or is not supported.")
            elif model_name == "gemini-3.5-flash-lite":
                res = MagicMock()
                res.text = "Phản hồi từ model dự phòng gemini-3.5-flash-lite."
                return res
            raise ValueError(f"Model không xác định {model_name}")

        mock_client.models.generate_content.side_effect = mock_generate_side_effect

        with patch.object(self.cai_dat, "BAT_LLM", True), \
             patch.object(self.cai_dat, "GEMINI_API_KEY", "AIzaSyFakeKeyForMockTestingOnly12345"), \
             patch.dict("sys.modules", {"google": mock_google, "google.genai": mock_genai}):

            cau_tra_loi, trang_thai, trich_dan = bo_gemini.sinh_cau_tra_loi(
                cau_hoi="Điều kiện sinh viên bị cảnh báo học tập là gì?",
                danh_sach_doan=self.doan_cong_khai,
                doi_tuong="SINH_VIEN"
            )

            self.assertEqual(trang_thai, "DA_TRA_LOI")
            self.assertIn("gemini-3.5-flash-lite", cau_tra_loi)

    def test_09_kiem_soat_han_muc_rpm_va_dong_bo_multi_worker(self):
        """TC_09: Bộ kiểm soát hạn mức chặn request thứ 16 (15 RPM) và đồng bộ trạng thái qua tệp chung."""
        bo_ks = self.bo_kiem_soat
        for _ in range(15):
            cho_phep, _ = bo_ks.kiem_tra_han_muc(ten_mo_hinh="gemini-3.8-flash", so_token_uoc_tinh=100)
            self.assertTrue(cho_phep)
            bo_ks.ghi_nhan_yeu_cau(ten_mo_hinh="gemini-3.8-flash", so_token_vao=100, so_token_ra=50, thanh_cong=True)

        cho_phep, ly_do = bo_ks.kiem_tra_han_muc(ten_mo_hinh="gemini-3.8-flash", so_token_uoc_tinh=100)
        self.assertFalse(cho_phep)
        self.assertIn("Vượt quá giới hạn 15 request/phút", ly_do)

    def test_10_chan_model_nam_ngoai_whitelist_free_tier(self):
        """TC_10: Từ chối gọi model nằm ngoài whitelist Free Tier (gemini-2.0-flash, gemini-1.5-pro, v.v.)."""
        bo_template = BoSinhTemplateCoBan()
        bo_gemini = BoSinhGeminiAPI(bo_sinh_fallback=bo_template)

        mock_google, mock_genai, mock_client = self._tao_mock_google_genai()

        cac_model_bi_loai = ["gemini-2.0-flash", "gemini-2.0-flash-lite", "gemini-1.5-pro", "gemini-ultra"]
        for m_loai in cac_model_bi_loai:
            with patch.object(self.cai_dat, "BAT_LLM", True), \
                 patch.object(self.cai_dat, "GEMINI_API_KEY", "AIzaSyFakeKeyForMockTestingOnly12345"), \
                 patch.object(self.cai_dat, "TEN_MO_HINH_LLM", m_loai), \
                 patch.dict("sys.modules", {"google": mock_google, "google.genai": mock_genai}):

                cau_tra_loi, trang_thai, _ = bo_gemini.sinh_cau_tra_loi(
                    cau_hoi="Điều kiện sinh viên bị cảnh báo học tập là gì?",
                    danh_sach_doan=self.doan_cong_khai,
                    doi_tuong="SINH_VIEN"
                )

                # Các model này tuyệt đối không được phép gọi
                mock_client.models.generate_content.assert_not_called()
                self.assertEqual(trang_thai, "DA_TRA_LOI")  # Fallback về Template an toàn

    def test_11_race_condition_da_tien_trinh_dong_thoi(self):
        """TC_11: Kiểm thử 25 worker gửi request đồng thời - Khóa liên tiến trình bảo đảm đúng 15 RPM, không vượt trần."""
        from concurrent.futures import ThreadPoolExecutor

        self.bo_kiem_soat.dat_lai_thong_ke()
        ket_qua_cac_worker = []

        def worker_gui_request(worker_id):
            cho_phep, ly_do = self.bo_kiem_soat.kiem_tra_han_muc(
                ten_mo_hinh="gemini-3.8-flash",
                so_token_uoc_tinh=100
            )
            return cho_phep, ly_do

        with ThreadPoolExecutor(max_workers=10) as executor:
            cac_future = [executor.submit(worker_gui_request, i) for i in range(25)]
            for f in cac_future:
                ket_qua_cac_worker.append(f.result())

        so_cho_phep = sum(1 for cp, _ in ket_qua_cac_worker if cp is True)
        so_tu_choi = sum(1 for cp, _ in ket_qua_cac_worker if cp is False)

        # Phải cho phép tối đa đúng 15 request (RPM=15), 10 request còn lại phải bị từ chối
        self.assertEqual(so_cho_phep, 15, f"Chỉ được phép 15 request lọt qua, thực tế: {so_cho_phep}")
        self.assertEqual(so_tu_choi, 10, f"Phải từ chối đúng 10 request, thực tế: {so_tu_choi}")

    def test_12_tep_trang_thai_bi_hong_tu_dong_fallback(self):
        """TC_12: Khi tệp trạng thái shared bị hỏng (corrupted JSON) -> Tự động từ chối gọi LLM và fallback Template."""
        bo_template = BoSinhTemplateCoBan()
        bo_gemini = BoSinhGeminiAPI(bo_sinh_fallback=bo_template)

        # Cố ý ghi nội dung rác hỏng vào tệp trạng thái shared
        os.makedirs(os.path.dirname(self.bo_kiem_soat.duong_dan_tep_shared), exist_ok=True)
        with open(self.bo_kiem_soat.duong_dan_tep_shared, "w", encoding="utf-8") as f:
            f.write("CORRUPTED_JSON_{{{not valid json content!!!")

        mock_google, mock_genai, mock_client = self._tao_mock_google_genai()

        with patch.object(self.cai_dat, "BAT_LLM", True), \
             patch.object(self.cai_dat, "GEMINI_API_KEY", "AIzaSyFakeKeyForMockTestingOnly12345"), \
             patch.dict("sys.modules", {"google": mock_google, "google.genai": mock_genai}):

            cau_tra_loi, trang_thai, trich_dan = bo_gemini.sinh_cau_tra_loi(
                cau_hoi="Điều kiện sinh viên bị cảnh báo học tập là gì?",
                danh_sach_doan=self.doan_cong_khai,
                doi_tuong="SINH_VIEN"
            )

            # Phải từ chối gọi API và fallback về Template
            mock_client.models.generate_content.assert_not_called()
            self.assertEqual(trang_thai, "DA_TRA_LOI")
            self.assertTrue(len(trich_dan) > 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
