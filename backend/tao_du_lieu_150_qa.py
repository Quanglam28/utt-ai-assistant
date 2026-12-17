"""
Bộ sinh và nạp 150 cặp Q&A chuẩn hóa UTT cho STEP 4.8.
Bao gồm:
- 20 câu HOC_SINH_THPT
- 30 câu THI_SINH
- 50 câu SINH_VIEN
- 15 câu PHU_HUYNH
- 15 câu GIANG_VIEN
- 10 câu CAN_BO
- 10 câu KHAC
Tổng: 150 câu hỏi - đáp án.
"""

import sys
import os
import json
import csv
import uuid
from datetime import datetime

# Đảm bảo import được backend
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ung_dung.co_so_du_lieu.ket_noi import dong_co_csdl, PhienLamViecCSDL
from ung_dung.mo_hinh.csdl import (
    KhoHoiDap, BienTheCauHoi, HoiDapNguon, HoiDapDoiTuong, HoiDapChuDe,
    LichSuCapNhatHoiDap, TaiLieu, PhienBanTaiLieu, DoanTaiLieu
)

print("Đang khởi tạo danh sách 150 câu hỏi - đáp án UTT...")
