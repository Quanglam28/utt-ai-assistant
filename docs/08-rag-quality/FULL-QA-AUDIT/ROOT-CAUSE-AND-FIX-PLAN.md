# NGUYÊN NHÂN GỐC & KẾ HOẠCH SỬA LỖI CÓ KIỂM SOÁT (GIAI ĐOẠN 2)

> **Trạng thái:** Chờ phê duyệt của người dùng trước khi thực hiện Giai đoạn 2. Chưa chỉnh sửa mã nguồn, dữ liệu 150 Q&A JSON, hay cơ sở dữ liệu.

---

## 1. DANH SÁCH NGUYÊN NHÂN GỐC ĐÃ XÁC MINH

### RC-1 (CRITICAL – Môi trường chạy thật lệch Staging): `docker-compose.yml` dùng DB cũ `5433` (`141/9`) và bật `FAISS_ACTIVE` / `BAT_SUBCHUNK_DIEU`
- **Biểu hiện:** Khi chạy web bằng `chay_docker.bat` (`localhost:5173` → `localhost:8000`), câu hỏi *"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"* dùng `512` trả lời cả học phí, lặp 2 lần và cụt ở mục **`4.`**.
- **Ảnh hưởng:** Toàn bộ trải nghiệm người dùng trên Docker `localhost:5173` khác hoàn toàn kết quả test trên staging `5435`.

### RC-2 (HIGH – Dữ liệu `hoi_dap_nguon` thiếu liên kết): 58/116 Q&A `CON_HIEU_LUC` có `NO_LINKED_CHUNK` + 1 Q&A (`#79 a57bee39`) trỏ nguồn chưa xác minh `128/HD-TCKT-2024`
- **Biểu hiện:** 58 câu hỏi đang hoạt động không có dòng nào trong `hoi_dap_nguon` (nên API không xuất được citation chi tiết `ma_doan`); riêng câu `#79` đang mang `CON_HIEU_LUC` nhưng lại gắn `128/HD-TCKT-2024` (`CHUA_XAC_MINH`), bị runtime chặn thành `SAFE_ABSTAIN`.
- **Ảnh hưởng:** 59/116 Q&A (50,9% tập đang hoạt động).

### RC-3 (HIGH – Độ phủ diễn đạt tự nhiên thấp): `42/116` (`36,2%`) câu diễn đạt lại và `58/116` (`50,0%`) câu kiểu sinh viên bị rơi vào `SAFE_ABSTAIN`
- **Biểu hiện:** Khi sinh viên hỏi tự nhiên (*"Ad ơi cho em hỏi..."*, *"Em là sinh viên..."*), cơ chế khớp Q&A + BM25 offline không bắt được 50% số câu đã có trong `CON_HIEU_LUC`.
- **Ảnh hưởng:** Rất lớn tới tỷ lệ trả lời thực tế của sinh viên.

### RC-4 (HIGH – Lọc từ khóa `"học phí"` chặn nhầm câu miễn giảm học phí & chọn nhầm nguồn ở câu ghép)
- **Biểu hiện:**
  - Câu `#9` (*"Con em thương binh, bệnh binh học tại UTT được hưởng chính sách miễn giảm học phí thế nào?"*) dù `CON_HIEU_LUC` vẫn bị trả `THIEU_CAN_CU` ở `TEST1_ORIGINAL`.
  - Câu `#15` (`TEST3_STUDENT`: *"Em là sinh viên, cho em hỏi có môn học bị điểm F hoặc bị kỷ luật có được..."*) bị khớp sang `1710` thay vì `512/QD-DHCNGTVT-CTHSSV`.

### RC-5 (HIGH – Truy xuất lệch chủ đề & cắt chữ/mục rỗng ở BM25 fallback): Ví dụ `TRAP_6` (*"Bảo lưu kết quả học tập của sinh viên và bảo lưu kết quả trúng tuyển"*)
- **Biểu hiện:** BM25 khớp nhầm `1710` trang 22 (*Điều 11. Cảnh báo học tập* — cắt giữa chữ `"khố i lượng đã đăng k ý"`) và `1710` trang 29 (*Điều 22. Chế độ báo cáo* — kết thúc bằng mục rỗng **`2.`**).
- **Ảnh hưởng:** Mọi câu hỏi đa ý định hoặc ngoài Q&A khớp yếu khi rơi vào BM25 fallback.

### RC-6 (MEDIUM – Lỗi chuẩn hóa API Citation & Metadata từ chối):
- **Biểu hiện:**
  - `danh_sach_trich_dan` trả `so_hieu_van_ban: None` và `ma_doan: None` ở nhiều phản hồi Q&A/BM25 (`PARTIAL` trên 224/348 lượt test `ACTIVE_116`).
  - Thông báo từ chối cho Guest vẫn nêu tên/số hiệu tài liệu nội bộ (`102/QC-DHCNGTVT-NB`, `3318/QC-ĐHCNGTVT`).

---

## 2. THỨ TỰ ƯU TIÊN SỬA Ở GIAI ĐOẠN 2 (CHỜ PHÊ DUYỆT)

1. **Ưu tiên 1 (`RC-1`):** Đồng bộ môi trường Docker (`docker-compose.yml` / DB Docker `utt_ai_assistant`) với baseline đã kiểm toán và đặt rõ `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False` nếu chạy chế độ offline an toàn.
2. **Ưu tiên 2 (`RC-2` + `RC-4`):** Chuyển `#79 a57bee39` (gắn `128/HD-TCKT-2024`) sang `CHO_RA_SOAT`; sửa logic chặn `"học phí"` để không chặn nhầm `"miễn giảm học phí"` (`#9`) và giữ ưu tiên `512` cho câu hỏi học bổng có nhắc điểm F (`#15`).
3. **Ưu tiên 3 (`RC-5`):** Nâng ngưỡng khớp chủ đề / từ khóa bắt buộc cho `"bảo lưu"` (không cho phép lấy Điều 11 / Điều 22 làm căn cứ bảo lưu) và bỏ dòng đánh số rỗng (`^\s*\d+\.\s*$`) + cắt gọn theo ranh giới câu hoàn chỉnh ở mọi nhánh BM25.
4. **Ưu tiên 4 (`RC-6`):** Điền đầy đủ `so_hieu_van_ban` và `ma_doan` trong `TrichDanDto` ở `dieu_tuyen.py`; ẩn số hiệu tài liệu `NOI_BO_CAN_BO` trong câu từ chối dành cho Guest.
5. **Ưu tiên 5 (`RC-3`):** Bổ sung biến thể câu hỏi tự nhiên (`bien_the_cau_hoi`) và chuẩn hóa tiền xử lý cụm từ giao tiếp (`"Ad ơi"`, `"cho em hỏi"`, `"với ạ"`) trước khi so khớp BM25/Q&A.
