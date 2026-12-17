# REMAINING-ISSUES

1. **Dữ liệu nguồn DB staging chưa cập nhật (theo quyết định giữ nguyên hiện trạng)**:
   - `5435` vẫn giữ `115 CON_HIEU_LUC / 35 CHO_RA_SOAT`, `tep_tai_lieu = 0`, và trên đĩa mới có 1 tệp PDF gốc (`du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf`).
   - Một số Q&A trong nhóm `115` có `doan_id` trỏ tới đoạn văn bản chưa khớp nội dung câu hỏi (ví dụ: câu xin hoãn thi do ốm đột xuất, giờ mở/đóng cửa KTX, rút hồ sơ nhập học) nên runtime hiện từ chối an toàn (`THIEU_CAN_CU`).
2. **1 Q&A nhóm tuyển sinh học bạ bị gắn `UNSUPPORTED_ANSWER` (3 lượt)**:
   - Câu *"Thời gian nhận hồ sơ xét tuyển sớm bằng phương thức học bạ THPT năm 2025 của UTT là khi nào?"* cần rà soát lại `kho_hoi_dap` / `hoi_dap_nguon` vì câu trả lời nhắc tới `'1 năm'` không nằm nguyên văn trong đoạn trích.
3. **Phạm vi chưa kiểm thử (`NOT_TESTED`)**:
   - Đăng nhập thực tế vai trò `SINH_VIEN` và `CAN_BO` trên giao diện cũng như luồng **Live Chat 2 chiều** (Khách ↔ Cán bộ) chưa được kiểm thử do không có mật khẩu test hợp lệ trong phiên làm việc này.
4. **Hạn chế khi tắt FAISS (`FAISS_ACTIVE=False`)**:
   - Hệ thống chạy thuần BM25 + chuẩn hóa từ vựng; các câu diễn đạt quá xa từ vựng văn bản gốc hoặc thiếu tệp nguồn đã xác minh sẽ từ chối an toàn thay vì suy đoán.
