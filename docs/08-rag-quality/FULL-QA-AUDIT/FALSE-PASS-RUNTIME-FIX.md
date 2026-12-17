# BÁO CÁO SỬA LỖI LOGIC RUNTIME & KIỂM THỬ HỒI QUY (`442` LƯỢT)

> **Môi trường kiểm thử:** Frontend `127.0.0.1:5174` → Backend `127.0.0.1:8001` → PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging` (**`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`**); `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`.  
> **Kết luận nghiệm thu:** **CHƯA ĐỀ XUẤT `DEMO-READY`** — vẫn còn `6` lượt `FAIL` ở `ACTIVE_115`, `120` lượt `UNSUPPORTED_ANSWER` do dữ liệu thiếu PDF/chunk, và `DIEM_SAN_CNTT_2025` / `DIEM_SAN_XD_2025` rơi sang `01/DA-DHCNGTVT-2025` khi `312` bị chặn.

---

## 1. SỬA LOGIC RUNTIME TRONG [phan_dinh_khoa.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py)

1. **Chặn `01/GT-DHCNGTVT` cho câu hỏi học phí (`Rule 5`):** Khi hỏi `"hoc phi"` mà không hỏi `"mien giam"` / `"hoc bong"` / `"vien chuc"`, chặn thêm `01/GT` (tài liệu giới thiệu chung cơ sở vật chất) cùng với `512`, `2104`, `1710`, `368`.
2. **Chặn Điều 11 *Cảnh báo học tập* cho câu hỏi bảo lưu (`Rule 4`):** Khi hỏi `"bao luu"` / `"nghi hoc tam thoi"` (không hỏi `"canh bao"`), loại đoạn có `"canh bao hoc tap"` nếu không có `"thu tuc bao luu"`.
3. **Chặn suy diễn điểm sàn/điểm chuẩn riêng của ngành từ ngưỡng chung (`Rule 8`):** Khi hỏi `"diem san"` / `"diem chuan"` của một `"nganh "` cụ thể (không hỏi `"khoi nganh"` / `"cac nganh"`), loại đoạn chỉ chứa `"khoi nganh"`, `"15.00"` / `"15,00"`, `"tat ca cac nganh"`.

---

## 2. KẾT QUẢ BÀI TEST TÁI HIỆN & HỒI QUY (`442` LƯỢT TRONG [REGRESSION-VERIFIED-AFTER.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/REGRESSION-VERIFIED-AFTER.json))

- **Bài test tái hiện (`test_repro_task1_p4.py`):**
  - `MULTI_2_HP_BANK` (*"Học phí và cách thanh toán qua ngân hàng?"*): **PASS** → `THIEU_CAN_CU` (`cits=[]`, không còn trích `01/GT`).
  - `TRAP_6_BAO_LUU` (*"Bảo lưu kết quả học tập của sinh viên và bảo lưu kết quả trúng tuyển?"*): **PASS** → `THIEU_CAN_CU` (`cits=[]`, không còn trích `1710` Điều 11/Điều 22).
  - `DIEM_SAN_CNTT_2025` & `DIEM_SAN_XD_2025`: không còn trả `15.00` hay `18.00–21.00` từ `312`, nhưng rơi sang đoạn `01/DA-DHCNGTVT-2025` (vẫn cần siết thêm ở vòng tiếp theo để trả `THIEU_CAN_CU` khi `01/DA` không có điểm sàn riêng của ngành).
- **Tổng hợp `442` lượt hồi quy:** **`PASS: 202`**, **`SAFE_ABSTAIN: 114`**, **`UNSUPPORTED_ANSWER: 120`**, **`FAIL: 6`**, **`SECURITY_FAIL: 0`**.
- **Chrome thật (`5174 → 8001 → 5435`):** `9` ca Desktop + `1` ca Mobile (`390×844`, `horizontal_overflow: False`) đã chạy thực tế. Các luồng đăng nhập `SINH_VIEN`, `CAN_BO` và Live Chat 2 chiều trên cụm `5435`: **`NOT_TESTED`**.
