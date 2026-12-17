# KẾT QUẢ KIỂM TOÁN & SỬA LỖI TỐI THIỂU GIAI ĐOẠN 3

> **Môi trường khóa:** PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging` (**`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`**, giữ nguyên không thay đổi hàng loạt); `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`.  
> **Kết luận nghiệm thu:** **CHƯA ĐỀ XUẤT `DEMO-READY`** — vì vẫn còn `1` `FAIL` (`MULTI_2_HP_BANK` dùng nhầm `2104`), `123` lượt `UNSUPPORTED_ANSWER` ở những câu mà `kho_hoi_dap` còn `doan_id=NULL` hoặc thiếu thông tin chi tiết trong `doan_tai_lieu`, và `58` Q&A thiếu đoạn nguồn đang chờ bạn phê duyệt xử lý dữ liệu.

---

## 1. PHÂN LOẠI 115 Q&A ĐANG HOẠT ĐỘNG (`A + B + C + D = 115`)

Chi tiết từng câu xem tại [PHASE3-115-QA-EVIDENCE-REVIEW.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/PHASE3-115-QA-EVIDENCE-REVIEW.csv):
- **Nhóm A (Đủ căn cứ – toàn văn đoạn nguồn chứng minh đầy đủ):** **`37`** Q&A
- **Nhóm B (Có nguồn nhưng chưa đủ số liệu/chi tiết):** **`20`** Q&A
- **Nhóm C (Không có căn cứ phù hợp trong `doan_tai_lieu`):** **`41`** Q&A
- **Nhóm D (Cần xác minh thủ công – chưa gắn `doan_id`, tìm thấy đoạn ứng viên):** **`17`** Q&A
- **Tổng:** `37 + 20 + 41 + 17 = 115`

---

## 2. PHÁT HIỆN `PASS` SAI & KIỂM CHỨNG TOÀN VĂN

Chi tiết xem tại [PHASE3-FALSE-PASS-AUDIT.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/PHASE3-FALSE-PASS-AUDIT.md):
- **`4` trường hợp `PASS` cũ bị đánh giá lại thành `NEEDS_REVIEW / PARTIAL`** (`STT`: `17`, `59`, `63`, `102`) vì đối chiếu toàn văn cho thấy đoạn nguồn chỉ hỗ trợ một phần (`a_ov = 0.27–0.35`).
- **Xác minh các câu bắt buộc trên toàn văn `doan_tai_lieu`:**
  - Giờ mở/đóng KTX `05h30–23h00`: **`SUPPORTED`** bởi Khoản 4 của `ma_doan = 1d74001e-cd0c-417c-95e3-7968f152adfa` (`215/QD-DHCNGTVT-KTX`, Trang 1 — bị ẩn khi chỉ xem `doan_trich_yeu`).
  - Hoãn thi do ốm `3 ngày`, điểm sàn `22,00`, điểm ưu tiên `0,75`, tuyển sinh nhiều nguyện vọng: **`UNSUPPORTED`** vì `doan_id=NULL` hoặc đoạn `01/DA` tr.2 không nhắc tới.

---

## 3. CÁC SỬA MÃ NGUỒN TỐI THIỂU & KẾT QUẢ HỒI QUY (`440` LƯỢT)

### A. Lỗi đã sửa
1. **Chốt chặn khẳng định số liệu thiếu căn cứ trong [bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py) (`kiem_tra_ung_vien_qa`):**
   - Chặn Q&A khẳng định số liệu/thời hạn cụ thể khi `src_text` rỗng (`doan_id=NULL`) hoặc số liệu không có trong `src_text`, và chặn khi độ phủ từ vựng trọng tâm của đoạn nguồn liên kết `< 0.25`.
   - **Kết quả:** Cả `3` biến thể của câu *"Thí sinh đăng ký nhiều nguyện vọng vào UTT có bị trừ điểm..."* không còn `FAIL` (từ `3 FAIL` ở `ACTIVE_115` giảm xuống **`0 FAIL`**!).
2. **Chặn dùng `512` cho câu hỏi học phí chung trong [phan_dinh_khoa.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py):**
   - Không cho dùng `512/QD-DHCNGTVT-CTHSSV` (học bổng & miễn giảm) khi hỏi `"học phí"` mà không hỏi `"miễn giảm"` / `"học bổng"`.

### B. Kết quả hồi quy (`440` lượt trong [PHASE3-REGRESSION-RESULTS.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/PHASE3-REGRESSION-RESULTS.json))

| Chỉ tiêu | Giai đoạn 2 (`438` test) | Giai đoạn 3 (`440` test) |
|---|---:|---:|
| **`PASS`** | `165` | **`210`** |
| **`SAFE_ABSTAIN`** | `61` | **`106`** *(tăng do chặn đúng các Q&A thiếu căn cứ)* |
| **`UNSUPPORTED_ANSWER`** | `208` | **`123`** *(giảm `85` lượt trả lời bừa không có căn cứ)* |
| **`FAIL`** | `4` | **`1`** *(`MULTI_2_HP_BANK`)* |
| **`SECURITY_FAIL`** | `0` | **`0`** |

### C. Lỗi CHƯA sửa
- **`MULTI_2_HP_BANK` (*"Học phí và cách thanh toán qua ngân hàng?"*):** Sau khi chặn `512`, BM25 fallback chọn nhầm `2104/QC-ĐHCNGTVT-TCCB` (quy chế đào tạo bồi dưỡng viên chức) cho vế `"Học phí"`.

---

## 4. THAY ĐỔI DỮ LIỆU ĐANG CHỜ PHÊ DUYỆT

Xem danh sách chi tiết tại [PHASE3-58-MISSING-SOURCES.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/PHASE3-58-MISSING-SOURCES.md):
- **`17` Q&A Nhóm D:** Đề xuất duyệt gắn tay `doan_id` ứng viên đã đối chiếu.
- **`41` Q&A Nhóm C:** Đề xuất phê duyệt chuyển sang `CHO_RA_SOAT` hoặc bổ sung PDF gốc vào `doan_tai_lieu`.
