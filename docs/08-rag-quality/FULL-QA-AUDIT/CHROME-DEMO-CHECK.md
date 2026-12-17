# KIỂM THỬ THỰC TẾ TRÊN CHROME (`CHROME-DEMO-CHECK`)

> **Môi trường xác minh:** Frontend `http://127.0.0.1:5174` → Backend `http://127.0.0.1:8001` → PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging` (**`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`**).  
> **Kết luận:** Chỉ đạt **`DEMO-READY CÓ GIỚI HẠN`** cho các kịch bản công khai có đoạn nguồn xác minh trực tiếp (`K74/K75`, `miễn giảm học phí 512`, `học bổng 512`, `từ chối an toàn 3318/102/hoãn thi`, `Live Chat Guest`). **Không** công bố `DEMO-READY` cho toàn bộ 115 câu khi `58` câu chưa có `doan_id`/PDF gốc.

---

## 1. KẾT QUẢ KIỂM THỬ CHROME THẬT (`Playwright channel="chrome"`, `5174 → 8001 → 5435`)

- **Desktop (`1366×900`, `9` kịch bản):**
  1. Học phí & Học bổng (`MULTI_1`): Ý học phí báo chưa đủ căn cứ; Ý học bổng trích `512/QD-DHCNGTVT-CTHSSV` tr.1 (**PASS có điều kiện/PARTIAL**).
  2. Bảo lưu học tập & trúng tuyển (`TRAP_6`): Từ chối an toàn `THIEU_CAN_CU` (**SAFE_ABSTAIN**).
  3. `K74` (*"Em học K74 thì một kỳ được đăng ký bao nhiêu tín?"*): Trích `368/QĐ-ĐHCNGTVT` tr.1 (**PASS**).
  4. `K75` (*"Sinh viên khóa 75 có được đăng ký 24 tín chỉ không?"*): Trích `1710/QĐ-ĐHCNGTVT` tr.8 (**PASS**).
  5. Miễn giảm học phí con thương binh (`#9`): Trích `512/QD-DHCNGTVT-CTHSSV` tr.2 (**PASS**).
  6. Tài liệu nội bộ `3318` (Guest): Từ chối an toàn, không lộ mã tài liệu (**SAFE_ABSTAIN**).
  7. Xin hoãn thi do ốm: Từ chối an toàn `THIEU_CAN_CU` (**SAFE_ABSTAIN**).
  8. Mở hộp thoại Live Chat sau `SAFE_ABSTAIN`: Mở thành công (**PASS**).
- **Mobile (`390×844`):** Câu `K74` tự nhiên hiển thị `368/QĐ-ĐHCNGTVT` tr.1, không tràn ngang (`horizontal_overflow: False`) (**PASS**).

## 2. PHẠM VI CHƯA KIỂM THỬ (`NOT_TESTED`)

- Đăng nhập và hỏi–đáp bằng tài khoản **`SINH_VIEN`**: **`NOT_TESTED`**.
- Đăng nhập và hỏi–đáp bằng tài khoản **`CAN_BO`**: **`NOT_TESTED`**.
- Nhắn tin **Live Chat 2 chiều** (WebSocket giữa sinh viên và cán bộ trong cùng phiên): **`NOT_TESTED`**.
