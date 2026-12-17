"""
Module kiểm soát hạn mức sử dụng (Rate Limiter & Quota Tracker) cho Google Gemini API Free Tier.
Hỗ trợ điều phối an toàn đa tiến trình / đa worker / đa container (Multi-Worker Safe):
- Khóa liên tiến trình (Inter-Process Lock) bao quanh toàn bộ thao tác [Đọc -> Kiểm tra -> Giữ chỗ -> Ghi].
- Giới hạn 15 RPM (Requests Per Minute) và 1500 RPD (Requests Per Day) trên toàn bộ các worker.
- Giới hạn 1,000,000 TPM (Tokens Per Minute).
- Theo dõi hạn mức và số liệu riêng biệt cho từng model (gemini-3.8-flash, gemini-3.5-flash-lite).
- Khi không chiếm được khóa hoặc tệp trạng thái hỏng, lập tức từ chối gọi LLM và fallback về Template.
- Xử lý khóa ngắt 60s khi gặp HTTP 429, ngăn chặn vòng lặp retry vô tận.
- Tuyệt đối không lưu trữ hay ghi log thông tin cá nhân (PII) và API Key.
"""

import os
import time
import json
from collections import deque
from typing import Dict, Any, Tuple, Optional
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh


class KhoaLienTienTrinh:
    """Khóa liên tiến trình đa nền tảng (Windows msvcrt / Linux fcntl)."""

    def __init__(self, duong_dan_khoa: str, timeout_giay: float = 2.5):
        self.duong_dan_khoa = duong_dan_khoa
        self.timeout_giay = timeout_giay
        self.file_handle = None

    def __enter__(self):
        os.makedirs(os.path.dirname(self.duong_dan_khoa), exist_ok=True)
        self.file_handle = open(self.duong_dan_khoa, "a+")
        bat_dau = time.time()
        while True:
            try:
                if os.name == 'nt':
                    import msvcrt
                    self.file_handle.seek(0)
                    msvcrt.locking(self.file_handle.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(self.file_handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                return self
            except (IOError, OSError):
                if time.time() - bat_dau >= self.timeout_giay:
                    try:
                        self.file_handle.close()
                    except Exception:
                        pass
                    raise TimeoutError(f"Không thể chiếm khóa liên tiến trình sau {self.timeout_giay}s")
                time.sleep(0.01)

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.file_handle:
            try:
                if os.name == 'nt':
                    import msvcrt
                    self.file_handle.seek(0)
                    msvcrt.locking(self.file_handle.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(self.file_handle.fileno(), fcntl.LOCK_UN)
            except Exception:
                pass
            finally:
                try:
                    self.file_handle.close()
                except Exception:
                    pass


class BoKiemSoatHanMuc:
    """Lớp Singleton quản lý rate limit và thống kê dung lượng Gemini API Free Tier đa tiến trình."""
    
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(BoKiemSoatHanMuc, cls).__new__(cls)
            cls._instance._khoi_tao()
        return cls._instance

    def _khoi_tao(self):
        """Khởi tạo các bộ đếm thời gian thực và lịch sử."""
        self.cai_dat = lay_cau_hinh()
        
        # Cấu hình hạn mức (Free Tier)
        self.rpm_toi_da = getattr(self.cai_dat, "GIOI_HAN_RPM_GEMINI", 15)
        self.rpd_toi_da = getattr(self.cai_dat, "GIOI_HAN_RPD_GEMINI", 1500)
        self.tpm_toi_da = getattr(self.cai_dat, "GIOI_HAN_TOKEN_PHUT", 1000000)
        
        # Đường dẫn tệp đồng bộ đa worker trong volume chung
        thu_muc_du_lieu = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "du_lieu")
        if not os.path.exists(thu_muc_du_lieu):
            thu_muc_du_lieu = "/ung_dung/du_lieu" if os.path.exists("/ung_dung/du_lieu") else "."
        self.duong_dan_tep_shared = os.path.join(thu_muc_du_lieu, "han_muc_gemini_shared.json")
        self.duong_dan_khoa = self.duong_dan_tep_shared + ".lock"
        
        # Bộ nhớ cục bộ
        self._cac_request_1_phut = deque()
        self._cac_token_1_phut = deque()
        self._cac_request_1_ngay = deque()
        
        # Thống kê tổng hợp & theo từng model
        self.tong_so_yeu_cau: int = 0
        self.so_yeu_cau_thanh_cong: int = 0
        self.so_yeu_cau_that_bai: int = 0
        self.tong_token_dau_vao: int = 0
        self.tong_token_dau_ra: int = 0
        self.so_lan_vuot_han_muc: int = 0
        self.so_lan_gap_loi_429: int = 0
        self.thoi_diem_bi_khoa_429: float = 0.0
        self.thoi_gian_cho_429_giay: float = 60.0
        
        self.thong_ke_theo_model: Dict[str, Dict[str, int]] = {}

    def _doc_tep_shared_co_kiem_tra(self, bay_gio: float) -> Tuple[list, list, list, float, dict]:
        """
        Đọc trạng thái từ tệp chia sẻ.
        Nếu tệp bị hỏng (JSONDecodeError hoặc sai schema) -> Raise ValueError để kích hoạt fallback.
        """
        if not os.path.exists(self.duong_dan_tep_shared):
            return [], [], [], 0.0, {}

        with open(self.duong_dan_tep_shared, "r", encoding="utf-8") as f:
            noi_dung = f.read().strip()
            if not noi_dung:
                return [], [], [], 0.0, {}
            try:
                du_lieu = json.loads(noi_dung)
                if not isinstance(du_lieu, dict):
                    raise ValueError("Dữ liệu tệp hạn mức không đúng định dạng dictionary")
            except Exception as e_json:
                raise ValueError(f"Tệp trạng thái hạn mức bị hỏng (JSONDecodeError): {e_json}")

        # Lọc cửa sổ 1 phút và 1 ngày
        ts_1p = [t for t in du_lieu.get("requests_1m", []) if isinstance(t, (int, float)) and bay_gio - t < 60.0]
        tokens_1p = [item for item in du_lieu.get("tokens_1m", []) if isinstance(item, list) and len(item) == 2 and bay_gio - item[0] < 60.0]
        ts_1d = [t for t in du_lieu.get("requests_1d", []) if isinstance(t, (int, float)) and bay_gio - t < 86400.0]
        khoa_429 = float(du_lieu.get("thoi_diem_khoa_429", 0.0))
        thong_ke_m = du_lieu.get("thong_ke_theo_model", {})

        return ts_1p, tokens_1p, ts_1d, khoa_429, thong_ke_m

    def _ghi_tep_shared_truc_tiep(
        self,
        requests_1m: list,
        tokens_1m: list,
        requests_1d: list,
        khoa_429: float,
        thong_ke_m: dict
    ):
        """Ghi trạng thái vào tệp chia sẻ khi đang nắm giữ khóa liên tiến trình."""
        os.makedirs(os.path.dirname(self.duong_dan_tep_shared), exist_ok=True)
        du_lieu = {
            "requests_1m": requests_1m,
            "tokens_1m": tokens_1m,
            "requests_1d": requests_1d,
            "thoi_diem_khoa_429": khoa_429,
            "tong_so_yeu_cau": self.tong_so_yeu_cau,
            "so_yeu_cau_thanh_cong": self.so_yeu_cau_thanh_cong,
            "so_yeu_cau_that_bai": self.so_yeu_cau_that_bai,
            "thong_ke_theo_model": thong_ke_m
        }
        with open(self.duong_dan_tep_shared, "w", encoding="utf-8") as f:
            json.dump(du_lieu, f)

    def kiem_tra_han_muc(self, ten_mo_hinh: str = "gemini-3.8-flash", so_token_uoc_tinh: int = 500) -> Tuple[bool, str]:
        """
        Kiểm tra và giữ chỗ (atomic check-and-reserve) trong phạm vi Khóa liên tiến trình.
        Bảo đảm an toàn tuyệt đối khi nhiều worker gửi request đồng thời:
        - Nếu không chiếm được khóa -> Từ chối gọi LLM, fallback Template.
        - Nếu tệp trạng thái hỏng -> Từ chối gọi LLM, fallback Template.
        - Nếu đạt giới hạn 15 RPM / 1500 RPD -> Từ chối gọi LLM, fallback Template.
        """
        bay_gio = time.time()

        try:
            with KhoaLienTienTrinh(self.duong_dan_khoa, timeout_giay=2.0):
                # 1. Đọc tệp trạng thái
                try:
                    ts_1p, tokens_1p, ts_1d, khoa_429, thong_ke_m = self._doc_tep_shared_co_kiem_tra(bay_gio)
                except ValueError as e_hong:
                    self.so_lan_vuot_han_muc += 1
                    return False, f"Trạng thái hạn mức bị lỗi ({e_hong}), tự động fallback Template"

                # 2. Kiểm tra khóa tạm thời do lỗi HTTP 429
                if khoa_429 > 0:
                    thoi_gian_da_qua = bay_gio - khoa_429
                    if thoi_gian_da_qua < self.thoi_gian_cho_429_giay:
                        con_lai = int(self.thoi_gian_cho_429_giay - thoi_gian_da_qua)
                        self.so_lan_vuot_han_muc += 1
                        return False, f"Đang tạm dừng bảo vệ Free Tier sau lỗi HTTP 429 (thử lại sau {con_lai}s)"
                    else:
                        khoa_429 = 0.0

                # 3. Kiểm tra trần Request Per Minute (RPM) toàn hệ thống
                if len(ts_1p) >= self.rpm_toi_da:
                    self.so_lan_vuot_han_muc += 1
                    return False, f"Vượt quá giới hạn {self.rpm_toi_da} request/phút của Gemini Free Tier"

                # 4. Kiểm tra trần Request Per Day (RPD) toàn hệ thống
                if len(ts_1d) >= self.rpd_toi_da:
                    self.so_lan_vuot_han_muc += 1
                    return False, f"Vượt quá giới hạn {self.rpd_toi_da} request/ngày của Gemini Free Tier"

                # 5. Kiểm tra trần Tokens Per Minute (TPM)
                token_hien_tai = sum(item[1] for item in tokens_1p)
                if token_hien_tai + so_token_uoc_tinh > self.tpm_toi_da:
                    self.so_lan_vuot_han_muc += 1
                    return False, f"Vượt quá giới hạn {self.tpm_toi_da} tokens/phút của Gemini Free Tier"

                # 6. Giữ chỗ hợp lệ (Atomic Reserve slot ngay trong khóa)
                ts_1p.append(bay_gio)
                ts_1d.append(bay_gio)
                tokens_1p.append([bay_gio, so_token_uoc_tinh])
                self.tong_so_yeu_cau += 1

                # Cập nhật bộ nhớ cục bộ
                self._cac_request_1_phut = deque(ts_1p)
                self._cac_request_1_ngay = deque(ts_1d)
                self.thoi_diem_bi_khoa_429 = khoa_429

                # Ghi lại tệp dùng chung trước khi nhả khóa
                self._ghi_tep_shared_truc_tiep(ts_1p, tokens_1p, ts_1d, khoa_429, thong_ke_m)
                return True, "HỢP_LỆ"

        except TimeoutError as e_timeout:
            self.so_lan_vuot_han_muc += 1
            return False, f"Không thể chiếm khóa liên tiến trình ({e_timeout}), tự động fallback Template"
        except Exception as e_chung:
            self.so_lan_vuot_han_muc += 1
            return False, f"Lỗi kiểm soát hạn mức đa tiến trình ({e_chung}), tự động fallback Template"

    def ghi_nhan_yeu_cau(
        self,
        ten_mo_hinh: str,
        so_token_vao: int,
        so_token_ra: int,
        thanh_cong: bool,
        ma_loi: str = ""
    ):
        """Cập nhật kết quả thực thi và số token thực tế trong phạm vi Khóa liên tiến trình."""
        bay_gio = time.time()
        try:
            with KhoaLienTienTrinh(self.duong_dan_khoa, timeout_giay=2.0):
                try:
                    ts_1p, tokens_1p, ts_1d, khoa_429, thong_ke_m = self._doc_tep_shared_co_kiem_tra(bay_gio)
                except Exception:
                    ts_1p, tokens_1p, ts_1d, khoa_429, thong_ke_m = list(self._cac_request_1_phut), [], list(self._cac_request_1_ngay), self.thoi_diem_bi_khoa_429, self.thong_ke_theo_model

                self.tong_token_dau_vao += so_token_vao
                self.tong_token_dau_ra += so_token_ra

                if ten_mo_hinh not in thong_ke_m:
                    thong_ke_m[ten_mo_hinh] = {
                        "tong_request": 0,
                        "thanh_cong": 0,
                        "that_bai": 0,
                        "token_vao": 0,
                        "token_ra": 0
                    }

                m_stat = thong_ke_m[ten_mo_hinh]
                m_stat["tong_request"] = m_stat.get("tong_request", 0) + 1
                m_stat["token_vao"] = m_stat.get("token_vao", 0) + so_token_vao
                m_stat["token_ra"] = m_stat.get("token_ra", 0) + so_token_ra

                if thanh_cong:
                    self.so_yeu_cau_thanh_cong += 1
                    m_stat["thanh_cong"] = m_stat.get("thanh_cong", 0) + 1
                else:
                    self.so_yeu_cau_that_bai += 1
                    m_stat["that_bai"] = m_stat.get("that_bai", 0) + 1
                    str_loi = str(ma_loi).upper()
                    if "429" in str_loi or "RESOURCE_EXHAUSTED" in str_loi:
                        khoa_429 = bay_gio
                        self.so_lan_gap_loi_429 += 1

                self.thoi_diem_bi_khoa_429 = khoa_429
                self.thong_ke_theo_model = thong_ke_m
                self._ghi_tep_shared_truc_tiep(ts_1p, tokens_1p, ts_1d, khoa_429, thong_ke_m)

        except Exception as e:
            # Fallback ghi nhận bộ nhớ cục bộ nếu không thể thao tác file
            if thanh_cong:
                self.so_yeu_cau_thanh_cong += 1
            else:
                self.so_yeu_cau_that_bai += 1

    def ghi_nhan_loi_429(self):
        """Khóa ngắt khẩn cấp 60s khi phát hiện HTTP 429."""
        bay_gio = time.time()
        self.so_lan_gap_loi_429 += 1
        self.thoi_diem_bi_khoa_429 = bay_gio
        try:
            with KhoaLienTienTrinh(self.duong_dan_khoa, timeout_giay=1.0):
                try:
                    ts_1p, tokens_1p, ts_1d, _, thong_ke_m = self._doc_tep_shared_co_kiem_tra(bay_gio)
                except Exception:
                    ts_1p, tokens_1p, ts_1d, thong_ke_m = [], [], [], {}
                self._ghi_tep_shared_truc_tiep(ts_1p, tokens_1p, ts_1d, bay_gio, thong_ke_m)
        except Exception:
            pass

    def lay_thong_ke(self, ten_mo_hinh: Optional[str] = None) -> Dict[str, Any]:
        """Lấy báo cáo tình trạng sử dụng và an toàn Free Tier (toàn cục hoặc theo model)."""
        bay_gio = time.time()
        try:
            with KhoaLienTienTrinh(self.duong_dan_khoa, timeout_giay=1.0):
                ts_1p, _, ts_1d, khoa_429, thong_ke_m = self._doc_tep_shared_co_kiem_tra(bay_gio)
                rpm_hien_tai = len(ts_1p)
                rpd_hien_tai = len(ts_1d)
                thoi_diem_khoa = khoa_429
                if thong_ke_m:
                    self.thong_ke_theo_model = thong_ke_m
        except Exception:
            rpm_hien_tai = len(self._cac_request_1_phut)
            rpd_hien_tai = len(self._cac_request_1_ngay)
            thoi_diem_khoa = self.thoi_diem_bi_khoa_429

        trang_thai = "HOAT_DONG"
        if thoi_diem_khoa > 0 and (bay_gio - thoi_diem_khoa < self.thoi_gian_cho_429_giay):
            trang_thai = "TAM_DUNG_429"
        elif rpm_hien_tai >= self.rpm_toi_da:
            trang_thai = "VUOT_RPM"
        elif rpd_hien_tai >= self.rpd_toi_da:
            trang_thai = "VUOT_RPD"

        ket_qua = {
            "trang_thai": trang_thai,
            "rpm_hien_tai": rpm_hien_tai,
            "rpm_toi_da": self.rpm_toi_da,
            "rpd_hien_tai": rpd_hien_tai,
            "rpd_toi_da": self.rpd_toi_da,
            "tong_so_yeu_cau": self.tong_so_yeu_cau,
            "so_yeu_cau_thanh_cong": self.so_yeu_cau_thanh_cong,
            "so_yeu_cau_that_bai": self.so_yeu_cau_that_bai,
            "tong_token_dau_vao": self.tong_token_dau_vao,
            "tong_token_dau_ra": self.tong_token_dau_ra,
            "so_lan_vuot_han_muc": self.so_lan_vuot_han_muc,
            "so_lan_gap_loi_429": self.so_lan_gap_loi_429,
            "thong_ke_theo_model": self.thong_ke_theo_model
        }

        if ten_mo_hinh and ten_mo_hinh in self.thong_ke_theo_model:
            ket_qua["chi_tiet_model"] = self.thong_ke_theo_model[ten_mo_hinh]

        return ket_qua

    def dat_lai_thong_ke(self):
        """Khôi phục trạng thái ban đầu (phục vụ kiểm thử)."""
        self._cac_request_1_phut.clear()
        self._cac_token_1_phut.clear()
        self._cac_request_1_ngay.clear()
        self.tong_so_yeu_cau = 0
        self.so_yeu_cau_thanh_cong = 0
        self.so_yeu_cau_that_bai = 0
        self.tong_token_dau_vao = 0
        self.tong_token_dau_ra = 0
        self.so_lan_vuot_han_muc = 0
        self.so_lan_gap_loi_429 = 0
        self.thoi_diem_bi_khoa_429 = 0.0
        self.thong_ke_theo_model.clear()
        for p in [self.duong_dan_tep_shared, self.duong_dan_khoa]:
            if os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass


def lay_bo_kiem_soat_han_muc() -> BoKiemSoatHanMuc:
    return BoKiemSoatHanMuc()
