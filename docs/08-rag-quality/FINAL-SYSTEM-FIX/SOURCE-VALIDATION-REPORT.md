# SOURCE-VALIDATION-REPORT

## 1. Trạng thái dữ liệu PostgreSQL Staging (`127.0.0.1:5435/utt_ai_assistant_staging`)
- `CON_HIEU_LUC`: **115** Q&A (giữ nguyên theo quyết định, không tự động kích hoạt thêm)
- `CHO_RA_SOAT`: **35** Q&A
- Tổng số tài liệu trong `tai_lieu`: **29**
- Tổng số đoạn văn bản trong `doan_tai_lieu`: **71**
- Số bản ghi `tep_tai_lieu`: **0**

## 2. Đối chiếu cổng 8000 (Docker `5433`) và cổng 8001 (Staging `5435`)
- Giao diện `http://127.0.0.1:5174` kết nối Backend `127.0.0.1:8001` (`utt_ai_assistant_staging`, `5435`), chạy với `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`.
- Giao diện `http://localhost:5173` kết nối Backend `localhost:8000` (`utt_ai_assistant`, `5433`).
- Kiểm tra endpoint `/api/v1/tai-lieu`: cổng `8001` trả `24` tài liệu; cổng `8000` trả `25` tài liệu.
- Lưu ý khi đối chiếu chéo 12 câu biên trên cổng `8000`: script đánh giá đối chiếu UUID `ma_doan` với `doan_tai_lieu` của `5435`, nên các câu `8000` trích `1710/QĐ-ĐHCNGTVT` (có UUID khác giữa `5433` và `5435`) bị bộ kiểm định script đánh dấu `UNSUPPORTED_ANSWER` dù thực tế `8000` vẫn trả trích dẫn `1710`. Các câu `512` và `689` trên `8000` đều đạt `VERIFIED_PASS`.
