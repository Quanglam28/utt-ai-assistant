# KẾ HOẠCH TRANSACTION CẬP NHẬT DỮ LIỆU CHỜ PHÊ DUYỆT (STAGING 5435)

> **Trạng thái:** **CHƯA THỰC THI** — Toàn bộ các lệnh SQL dưới đây chỉ là kế hoạch chờ phê duyệt. Cơ sở dữ liệu staging `127.0.0.1:5435/utt_ai_assistant_staging` hiện vẫn giữ nguyên **`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`**, `150` Q&A gốc trong `du_lieu/kho_hoi_dap.json` không đổi, `5433` và production không đổi.

---

## 1. TRANSACTION T1 – CẬP NHẬT CÓ ĐIỀU KIỆN `#27` VÀ `#43` (CHỈ KHI PHÊ DUYỆT SỬA CÂU TRẢ LỜI)

Vì thẩm định từng phát biểu (`QA27-QA43-CLAIM-BY-CLAIM.md`) xác nhận cả `#27` và `#43` chỉ được đoạn nguồn hiện có hỗ trợ **một phần**, **KHÔNG** gắn `doan_id` nếu giữ nguyên câu trả lời cũ. Chỉ thực thi nếu bạn phê duyệt đồng thời sửa câu trả lời cho khớp 100% đoạn nguồn:

1. **Bản ghi `#27` (`2fb6f1a7-30e2-45a8-b187-b3136d4e3eea`):**
   - **Trước:** `hoi_dap_nguon.doan_id = NULL`; `cau_tra_loi` nêu thêm `Khoa học dữ liệu, An toàn thông tin, Kỹ thuật phần mềm`.
   - **Sau (dự kiến):** `hoi_dap_nguon.doan_id = '945eb30f-8f41-45a0-8f38-9bca1f23f5d7'` (`1457/QĐ-ĐHCNGTVT`, tr.1); `cau_tra_loi` sửa về đúng nội dung Điều 2 (`Công nghệ thông tin, Hệ thống thông tin, Mạng máy tính`; nghiên cứu/chuyển giao `AI, ITS, Big Data`).
   - **Precondition SQL:** `SELECT trang_thai_hieu_luc FROM kho_hoi_dap WHERE ma_qa = '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea'` (`= 'CON_HIEU_LUC'`) AND `SELECT trang_thai_hieu_luc FROM phien_ban_tai_lieu pb JOIN doan_tai_lieu d ON d.phien_ban_id=pb.ma_phien_ban WHERE d.ma_doan='945eb30f-8f41-45a0-8f38-9bca1f23f5d7'` (`= 'DA_XAC_MINH_HIEU_LUC'`).
   - **Backup & Rollback:** Xuất JSON trước sửa + lưu `UPDATE hoi_dap_nguon SET doan_id = NULL WHERE qa_id = '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea';` và khôi phục `cau_tra_loi` cũ.
   - **Kiểm thử sau đổi:** `TEST1`, `TEST2`, `TEST3` của `#27` phải đạt `PASS` với `ma_doan=945eb30f...` và `0` phát biểu ngoài nguồn.

2. **Bản ghi `#43` (`4fc57707-8e52-4c07-b0a8-ee24deab9039`):**
   - **Trước:** `hoi_dap_nguon.doan_id = NULL`; `cau_tra_loi` nêu thêm `quản lý kết quả học tập, xét cảnh báo học vụ`.
   - **Sau (dự kiến):** `hoi_dap_nguon.doan_id = 'b573ef3f-e9e1-4bbb-b462-caa8275d5ddc'` (`1441/QĐ-ĐHCNGTVT`, tr.1); `cau_tra_loi` sửa bỏ 2 cụm chưa có trong `b573ef3f`.
   - **Precondition SQL & Rollback:** Tương tự `#27` với `ma_qa = '4fc57707-8e52-4c07-b0a8-ee24deab9039'` và `doan_id = 'b573ef3f-e9e1-4bbb-b462-caa8275d5ddc'`.
   - **Kiểm thử sau đổi:** `TEST1`, `TEST2`, `TEST3` của `#43` đạt `PASS` với `ma_doan=b573ef3f...`.

---

## 2. TRANSACTION T2 – TẠM NGỪNG CÁC CÂU NHÓM C THIẾU NGUỒN / THIẾU PDF GỐC (CHỜ DUYỆT DANH SÁCH CỤ THỂ)

- **Phạm vi đề xuất:** Tối đa `14` Q&A trong [14-QA-EVIDENCE-DECISIONS.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/14-QA-EVIDENCE-DECISIONS.csv) có số liệu nhưng thiếu đoạn chứng minh (`doan_id = NULL`, không có PDF gốc trên đĩa), và `27` Q&A trong [27-QA-PDF-AVAILABILITY.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/27-QA-PDF-AVAILABILITY.csv) nếu không bổ sung được PDF gốc.
- **Giá trị trước → sau (chỉ cho các ID được bạn duyệt cụ thể):** `trang_thai_hieu_luc`: `'CON_HIEU_LUC'` → `'CHO_RA_SOAT'`.
- **Precondition SQL:** `SELECT count(*) FROM kho_hoi_dap WHERE ma_qa IN (...) AND trang_thai_hieu_luc = 'CON_HIEU_LUC'` phải khớp đúng số ID được phê duyệt.
- **Backup & Rollback:** Snapshot đầy đủ các dòng bị chạm trước `BEGIN; ... COMMIT;` kèm script `UPDATE kho_hoi_dap SET trang_thai_hieu_luc = 'CON_HIEU_LUC' WHERE ma_qa IN (...);`.
- **Kiểm thử sau đổi:**
  - Chạy lại hồi quy ngữ nghĩa toàn bộ tập mới: `0` lượt `UNSUPPORTED_ANSWER` do câu thiếu `doan_id`, `0` rò rỉ Q&A vừa chuyển `CHO_RA_SOAT`, `0` suy đoán số liệu.
