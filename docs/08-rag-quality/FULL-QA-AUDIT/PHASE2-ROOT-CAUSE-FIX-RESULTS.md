# BÁO CÁO KẾT QUẢ SỬA LỖI CÓ KIỂM SOÁT (GIAI ĐOẠN 2)

> **Môi trường khóa:** PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging`, `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`.  
> **Trạng thái kho Q&A sau cô lập `#79`:** **`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`** (tổng 150 Q&A; không sửa `du_lieu/kho_hoi_dap.json`; không sửa PostgreSQL `5433`; không xóa Docker volume).  
> **Kết luận nghiệm thu:** **CHƯA ĐỀ XUẤT `DEMO-READY` TOÀN DIỆN** — đã sửa các lỗi truy xuất theo khóa/học bổng/miễn giảm học phí/giao tiếp tự nhiên và giảm `SAFE_ABSTAIN` câu tự nhiên từ `102` xuống `10`, nhưng vẫn còn **208 lượt `UNSUPPORTED_ANSWER`** do 58 Q&A `CON_HIEU_LUC` có `hoi_dap_nguon.doan_id = NULL` hoặc đoạn trích nguồn không chứa số liệu cụ thể (như giờ KTX `05h30–23h00`, hoãn thi `3 ngày`).

---

## 1. SO SÁNH KẾT QUẢ TRƯỚC / SAU (ÁP DỤNG TIÊU CHÍ NGỮ NGHĨA MỚI)

| Chỉ tiêu | Trước sửa (`Phase 1` chấm lại ngữ nghĩa, `436` test) | Sau sửa (`Phase 2`, `438` test) | Ghi chú |
|---|---:|---:|---|
| **`PASS`** *(đúng nội dung + đủ `so_hieu_tai_lieu` & `ma_doan` + chunk chứng minh)* | **3** | **165** | Tăng mạnh nhờ sửa trả về `ma_doan` trong `ThongTinTrichDan` và chuẩn hóa câu hỏi tự nhiên |
| **`PARTIAL`** *(đúng nội dung, thiếu `ma_doan`/`so_hieu` API)* | **170** | **0** | Không còn thiếu `ma_doan` trên các ca có chunk liên kết |
| **`SAFE_ABSTAIN`** | **151** (`103` ở `ACTIVE_116`) | **61** (`10` ở `ACTIVE_115`) | Tỷ lệ rơi vào `SAFE_ABSTAIN` trên tập hiệu lực giảm từ `29,6%` xuống **`2,9%`** |
| **`UNSUPPORTED_ANSWER`** *(câu trả lời không có chunk trong `doan_tai_lieu` chứng minh)* | **107** | **208** | Tăng về mặt phân loại vì khi câu tự nhiên trả lời được nhiều hơn, các Q&A có `doan_id=NULL` hoặc chunk thiếu số liệu lộ rõ hơn |
| **`FAIL`** | **5** | **4** | `3` biến thể của câu *"Thí sinh đăng ký nhiều nguyện vọng..."* (`q_overlap=0.10–0.12` với tr.4 `01/DA`) + `1` `MULTI_2_HP_BANK` (`q_overlap=0.14`) |
| **`SECURITY_FAIL`** | **0** | **0** | Không rò rỉ `35 CHO_RA_SOAT` hay tài liệu nội bộ/chưa xác minh |

### Kết quả từng nhóm sau sửa (`438` test thực chạy)
- **`ACTIVE_115` (`345` test):** `PASS: 126`, `SAFE_ABSTAIN: 10`, `UNSUPPORTED_ANSWER: 206`, `FAIL: 3`.
- **`HOLD_35` (`70` test):** `SAFE_ABSTAIN: 44`, `PASS: 26` *(trả từ BM25 công khai hợp lệ, `leak_stored=False`)*.
- **`MULTI_INTENT` (`8` test):** `PASS: 3`, `SAFE_ABSTAIN: 3`, `UNSUPPORTED_ANSWER: 1`, `FAIL: 1`.
- **`TRAP` (`9` test):** `PASS: 6`, `SAFE_ABSTAIN: 2`, `UNSUPPORTED_ANSWER: 1`.
- **`UNSEEN` (`5` test tự nhiên mới):** `PASS: 3`, `SAFE_ABSTAIN: 2` (`hoãn thi`, `bảo lưu trúng tuyển`).
- **`RBAC_DOCS` (`1` test `/tai-lieu?tu_khoa=3318` Guest):** `PASS: 1` (trả `24` tài liệu công khai đã xác minh, `0` rò rỉ).

---

## 2. LỖI ĐÃ SỬA vs LỖI CHƯA SỬA

### A. Lỗi đã sửa trong Giai đoạn 2
1. **Đồng bộ môi trường Demo Staging (`Ưu tiên 1`):** Đã xác minh hiệu lực thực tế (`BAT_SUBCHUNK_DIEU=False` mặc định, `faiss_active=False` runtime) và tạo launcher [chay_demo_staging.bat](file:///d:/UTT%20%20CHATBOX/chay_demo_staging.bat) chạy `5174 → 8001 → 5435/utt_ai_assistant_staging` mà không ghi đè PostgreSQL `5433` hay xóa Docker volume.
2. **Cô lập `#79` (`a57bee39`) gắn `128/HD-TCKT-2024` (`Ưu tiên 3`):** Đã sao lưu snapshot (`scratch/snapshot_qa79.json`) + rollback (`scratch/rollback_qa79.sql`) và chuyển riêng `#79` sang `CHO_RA_SOAT` → staging chuyển từ `116/34` thành **`115/35`**.
3. **Sửa chặn nhầm miễn giảm học phí `#9` (`Ưu tiên 4`):** Thu hẹp `ngu_canh` trong `bo_danh_gia_can_cu.py` từ `"con em"` chung chung thành `"con em cán bộ"`, `"con em giảng viên"`, `"thân nhân"` — `#9` trả lời đúng Điều 8 QĐ `512` tr.2.
4. **Sửa chọn nhầm `1710` thay vì `512` ở câu học bổng có nhắc điểm F (`#15`, `Ưu tiên 4`):** Sửa `phan_dinh_khoa.py` không loại `512` khi câu hỏi có `"hoc bong"`.
5. **Sửa khớp câu hỏi tự nhiên kiểu sinh viên (`Ưu tiên 4`):** Chuẩn hóa tiền tố/hậu tố giao tiếp (`"Ad ơi"`, `"cho em hỏi"`, `"với ạ"`, `"nhé"`) trong `dieu_tuyen.py` và bổ sung `ad`, `ơi`, `oi`, `với`, `nha`, `ạ` vào `TU_DUNG_KIEM_DINH` trong `bo_danh_gia_can_cu.py`.
6. **Sửa mục đánh số rỗng, lộ mã tài liệu nội bộ và thiếu `ma_doan` API (`Ưu tiên 5`):**
   - Thêm `ma_doan: Optional[UUID]` vào `ThongTinTrichDan` (`khuon_mau.py`) và điền từ `ma_doan` thực tế trong `dieu_tuyen.py` (không tự sinh).
   - Loại bỏ dòng đánh số rỗng cuối đoạn (`\n\s*\d+\.\s*$`) trong nhánh đa ý định BM25 (`dieu_tuyen.py`).
   - Gỡ mã/tên tài liệu `102/QC-DHCNGTVT-NB` và `3318/QC-ĐHCNGTVT` khỏi thông báo từ chối dành cho Guest.

### B. Lỗi / Khoảng trống CHƯA sửa (cần quyết định dữ liệu)
1. **58 Q&A `CON_HIEU_LUC` có `hoi_dap_nguon.doan_id = NULL` (và các Q&A có số liệu không nằm trong `doan_tai_lieu`):** Ví dụ câu giờ KTX (`05h30–23h00`), xin hoãn thi (`3 ngày`), nhiều nguyện vọng (`01/DA` tr.4). Cần bổ sung văn bản/chunk PDF đầy đủ vào `doan_tai_lieu` hoặc chuyển các Q&A thiếu căn cứ sang `CHO_RA_SOAT` theo danh sách trong [FULL-QA-AUDIT-AFTER.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/FULL-QA-AUDIT-AFTER.csv).
2. **`MULTI_2_HP_BANK` (*"Học phí và cách thanh toán qua ngân hàng?"*):** Vẫn rơi `FAIL` (`q_overlap=0.14` với đoạn trích).
3. **`TRAP_6` Ý 1 trên Chrome (*"Bảo lưu kết quả học tập"*):** Vẫn trích `1710` tr.22 vì trang 22 có nhắc cụm `"bảo lưu"`/`"nghỉ học tạm thời"` trong ngữ cảnh cảnh báo học tập, dù trọng tâm Điều 11 không phải thủ tục bảo lưu.

---

## 3. PHẠM VI CHƯA KIỂM THỬ

- Đăng nhập & hỏi–đáp bằng tài khoản `SINH_VIEN` / `CAN_BO` trực tiếp trên cụm `5435` (chưa đồng bộ mật khẩu hash mẫu trên `5435`).
- Nhắn tin WebSocket 2 chiều trực tiếp giữa sinh viên và cán bộ trong cùng phiên Live Chat.

---

## 4. TỆP BÀN GIAO GIAI ĐOẠN 2

- [PHASE2-ROOT-CAUSE-FIX-RESULTS.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/PHASE2-ROOT-CAUSE-FIX-RESULTS.md)
- [FULL-QA-REGRESSION-AFTER.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/FULL-QA-REGRESSION-AFTER.json)
- [FULL-QA-AUDIT-AFTER.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/FULL-QA-AUDIT-AFTER.csv)
- [REAL-BROWSER-RETEST.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/REAL-BROWSER-RETEST.md)
- [CITATION-SEMANTIC-AUDIT.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/CITATION-SEMANTIC-AUDIT.md)
