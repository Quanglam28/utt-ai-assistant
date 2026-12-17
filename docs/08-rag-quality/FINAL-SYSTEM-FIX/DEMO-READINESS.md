# DEMO-READINESS

## Kết luận tổng thể: **DEMO-READY CÓ ĐIỀU KIỆN (STAGING `5174 → 8001 → 5435`)**

### Những gì đã đạt và đã kiểm chứng
- **0 `OFF_TOPIC_FAIL`** và **0 `SECURITY_FAIL`** trên toàn bộ **440** lượt kiểm thử API Staging (`8001`).
- **261 `VERIFIED_PASS`**, **126 `VALID_ABSTAIN`**, **1 `PARTIAL`**.
- **7/7 luồng lỗi trọng điểm** trên trình duyệt **Google Chrome thật** đều đạt trên cả `http://127.0.0.1:5174` và `http://localhost:5173`, Mobile `390×844` không tràn ngang, `0` lỗi JS console, nút `Gặp cán bộ tư vấn` hoạt động.
- Ràng buộc an toàn được giữ nguyên: `115 CON_HIEU_LUC / 35 CHO_RA_SOAT` trên `5435`, không sửa `kho_hoi_dap.json`, không bật LLM/Gemini/FAISS.

### Điều kiện khi trình diễn demo
1. **Sử dụng đúng địa chỉ Staging `http://127.0.0.1:5174`** (gọi backend `8001` → PostgreSQL `5435`) để phản ánh đúng kho `115/35` đã kiểm toán.
2. **Các câu hỏi thuộc nhóm chưa có đoạn nguồn xác minh hoặc thuộc `35 CHO_RA_SOAT`** sẽ trả về từ chối an toàn `THIEU_CAN_CU` kèm nút **Gặp cán bộ tư vấn** — đây là hành vi đúng thiết kế chống bịa đặt.
3. **Các mục `NOT_TESTED`**: Đăng nhập `SINH_VIEN`/`CAN_BO` và Live Chat 2 chiều thực tế chưa được kiểm thử trong đợt này.
