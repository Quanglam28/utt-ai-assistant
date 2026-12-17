# NGUYÊN NHÂN GỐC `PASS` SAI, TỪ CHỐI NHẦM & KẾT QUẢ HỒI QUY CUỐI (`FINAL-FALSE-PASS-ROOT-CAUSE`)

> **Môi trường:** Frontend `127.0.0.1:5174` → Backend `127.0.0.1:8001` → PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging` (**`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`**; `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`).

---

## 1. NGUYÊN NHÂN GỐC `7` CA `PASS` SAI TRONG `170` LƯỢT `PASS` CŨ ([FINAL-170-PASS-INDEPENDENT-AUDIT.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/FINAL-170-PASS-INDEPENDENT-AUDIT.csv))

1. **Q&A `#3` (*"Những đối tượng sinh viên nào được miễn 100% học phí?"*):** `TEST2_PARAPHRASE` & `TEST3_STUDENT` trước đây bỏ qua Q&A (hoặc rơi BM25) và lấy `1710` (Điều 1 phạm vi đào tạo / ra đề chấm thi) vì Rule 5 chỉ chặn `1710` khi câu không có `"miễn giảm"`.
2. **Q&A `#11` (*"Định mức giờ chuẩn giảng dạy của giảng viên UTT..."*):** `TEST3_STUDENT` rơi sang `1710` (50 giờ học tập/1 tín chỉ sinh viên) vì Rule 1 chưa chặn `1710/368` cho đối tượng `"giảng viên"` / `"giờ chuẩn giảng dạy"`.
3. **Q&A `#16` (*"Nghĩa vụ cam kết thời gian phục vụ tại trường sau khi hoàn thành đào tạo tiến sĩ?"*):** Cả `TEST1/2/3` rơi sang `1710` (điều kiện hoàn thành chương trình đại học) vì Rule 1 chưa tách bậc `"tiến sĩ"` / `"nghiên cứu sinh"` khỏi quy chế đại học `1710/368`.

---

## 2. SỬA CHỐNG TỪ CHỐI NHẦM & BÁO CÁO PHÂN LOẠI TRUNG THỰC (`447` LƯỢT)

- **Đã sửa trong [bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py):** Bổ sung từ giao tiếp/mô tả phổ thông (`vai`, `trò`, `tiềm`, `năng`, `it`, `ad`, `ơi`, `giúp`, `hỗ`, `trợ`, `cụ`, `thể`...) vào `TU_DUNG_KIEM_DINH` và chỉ chặn OOV nhiều từ khi độ phủ từ nội dung `cw_cov < 0.45`.
- **Đã sửa trong [phan_dinh_khoa.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py):** Chặn `1710/368/512` cho câu hỏi `giảng viên` / `tiến sĩ` / `nghiên cứu sinh`; chặn `1710/368/1672` cho câu hỏi `miễn 100% học phí`.

### Kết quả trước/sau (`FINAL-REGRESSION-RECHECK.json` vs `FINAL-RUNTIME-REGRESSION.json`)
- **Trước sửa (`442` lượt):** `PASS: 170` (thực tế chỉ **`163`** sau kiểm toán độc lập 6 tiêu chí, `7` ca `FAIL`), `PARTIAL: 2`, `SAFE_ABSTAIN: 264`, `UNSUPPORTED_ANSWER: 4`, `FAIL: 2`.
- **Sau sửa (`447` lượt trong [FINAL-RUNTIME-REGRESSION.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/FINAL-RUNTIME-REGRESSION.json)):**
  - **Trả lời đúng có căn cứ (`PASS`):** **`185`** (`41,4%` — lưu ý riêng `UNSEEN_4_HB_GPA` hỏi học bổng xuất sắc nhưng trích `1710` tr.24/`368` tr.2, cần kiểm tra thêm).
  - **Trả lời đúng một phần (`PARTIAL`):** **`2`** (`0,4%` — `MULTI_1_HP_HB`, `TRAP_1_HP_HB`).
  - **Từ chối đúng (`SAFE_ABSTAIN`):** **`254`** (`56,8%` — gồm các Q&A `doan_id=NULL`, thiếu PDF gốc, hoặc ngoài phạm vi).
  - **Từ chối nhầm (trên câu đã có đoạn `doan_id` xác minh trong `ACTIVE_115`):** Ghi nhận ở `#11 TEST3_STUDENT` (câu có `"Ad ơi..."` về giờ chuẩn giảng dạy tự nhiên vẫn rơi `THIEU_CAN_CU` dù `TEST1/2` đã trả đúng `689` tr.1) và `#16 TEST1/2/3` (trong khi `UNSEEN_12_TIEN_SI_PHUC_VU` trả đúng `2104` tr.1).
  - **Trả lời sai (`FAIL`):** **`2`** (`0,4%` — 2 biến thể câu học bổng+điểm F rơi BM25 `1710` bị `TRUNCATED_MID_SENTENCE`).
  - **Chưa đủ bằng chứng (`UNSUPPORTED_ANSWER`):** **`4`** (`0,9%`).
  - **Rò rỉ bảo mật (`SECURITY_FAIL`):** **`0`**.
