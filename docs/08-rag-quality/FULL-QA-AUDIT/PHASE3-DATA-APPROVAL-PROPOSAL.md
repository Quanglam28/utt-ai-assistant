# ĐỀ XUẤT PHÊ DUYỆT DỮ LIỆU & TỔNG HỢP KIỂM TRA LẠI (PHASE 3 RECHECK)

> **Môi trường kiểm tra:** Frontend `127.0.0.1:5174` → Backend `127.0.0.1:8001` → PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging`.  
> **Cấu hình:** `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`.  
> **Snapshot cơ sở dữ liệu sau kiểm tra:** **`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`** (tổng `150` Q&A, giữ nguyên `du_lieu/kho_hoi_dap.json`, **chưa** thực hiện bất kỳ thao tác gắn `doan_id` hay chuyển trạng thái hàng loạt nào).

---

## 1. KẾT QUẢ THẨM ĐỊNH `17` CÂU NHÓM D

Chi tiết từng câu xem tại [PHASE3-17-CANDIDATE-SOURCE-VERIFICATION.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/PHASE3-17-CANDIDATE-SOURCE-VERIFICATION.csv):

- **Loại `A` – Nguồn ứng viên thực sự phù hợp (`2` câu):**
  1. **`STT 27`** (`2fb6f1a7...`): *"Khoa Công nghệ thông tin của UTT đào tạo những chuyên ngành nào..."* — Q&A ghi `1457/QĐ-ĐHCNGTVT`, ứng viên đúng `1457/QĐ-ĐHCNGTVT` tr.1 (`q_ov=0.90`, `a_ov=0.63`).
  2. **`STT 43`** (`4fc57707...`): *"Phòng Đào tạo của UTT có chức năng và nhiệm vụ gì..."* — Q&A ghi `1441/QĐ-ĐHCNGTVT`, ứng viên đúng `1441/QĐ-ĐHCNGTVT` tr.1 (`q_ov=1.00`, `a_ov=0.70`).
  - **Đề xuất:** Chỉ phê duyệt gắn `doan_id` cho **`2` câu này (`#27`, `#43`)**.
- **Loại `C` – Nguồn ứng viên không phù hợp (`15` câu):**
  - Tất cả `15` câu đều có ứng viên thuộc tài liệu **khác số hiệu** với tài liệu Q&A đang ghi (chủ yếu ghép nhầm vào `1710/QĐ-ĐHCNGTVT`), bao gồm `#2` (`4027` ≠ `1710`), `#7` (`782` ≠ `1710`), `#31` (`12` ≠ `1710`), `#66` (`01/DA` ≠ `1710`).
  - **Đề xuất:** **KHÔNG gắn** `doan_id` từ ứng viên lệch số hiệu.
- **Loại `B` (`0` câu), Loại `D` (`0` câu).**

---

## 2. KẾT QUẢ KIỂM TRA `41` CÂU NHÓM C

Chi tiết từng câu xem tại [PHASE3-41-MISSING-EVIDENCE-DECISIONS.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/PHASE3-41-MISSING-EVIDENCE-DECISIONS.csv):

- **`14` câu (`TAM_NGUNG_HOAC_NAP_PDF_GOC`):** Câu trả lời khẳng định số liệu/thời hạn/tỷ lệ cụ thể (ví dụ `3 ngày` hoãn thi, `22,00` điểm sàn, `0,75` ưu tiên, học phí, lệ phí) nhưng kho `doan_tai_lieu` chưa có đoạn chứng minh. Đề xuất **tạm ngừng sang `CHO_RA_SOAT`** hoặc **nạp PDF gốc đầy đủ** rồi mới mở lại.
- **`27` câu (`BO_SUNG_DOAN_PDF_GOC`):** Tài liệu gốc đã xác minh trong `tai_lieu`, nhưng `doan_tai_lieu` hiện mới chứa bản tóm tắt chung; chưa có đoạn chi tiết chứng minh trực tiếp câu trả lời. Đề xuất **bổ sung chunk trích xuất từ PDF gốc** (hoặc tạm ngừng nếu không có PDF gốc).

---

## 3. THAY ĐỔI MÃ NGUỒN TỐI THIỂU & CÁC LỖI CÒN LẠI

### A. Thay đổi mã nguồn tối thiểu đã áp dụng trên staging
- Trong [phan_dinh_khoa.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py) (`kiem_tra_chu_de_va_doi_tuong_hop_le`):
  - Chặn dùng `512`, `2104`, `1710`, `368` cho câu hỏi học phí chung (không hỏi miễn giảm / học bổng / viên chức).
  - Chặn dùng quy chế đào tạo đại học (`1710`, `368`) cho câu hỏi tuyển sinh / nguyện vọng / xét tuyển / điểm sàn / tổ hợp môn.
  - Bắt buộc neo khái niệm đặc thù (`nguyen vong`, `hoan thi`, `trung tuyen`, `uu tien + thi sinh`) phải có mặt trong đoạn nguồn BM25.

### B. Kết quả chạy lại (`440` lượt trong [PHASE3-RECHECK-REGRESSION.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/PHASE3-RECHECK-REGRESSION.json)) & các lỗi còn lại
- **`PASS` thật:** **`196`** | **`SAFE_ABSTAIN`:** **`112`** | **`UNSUPPORTED_ANSWER`:** **`126`** | **`FAIL`:** **`6`** | **`SECURITY_FAIL`:** **`0`**.
- **Đã xử lý triệt để `#61`:** Cả 4 biến thể câu `#61` đều trả `THIEU_CAN_CU` (`SAFE_ABSTAIN`), không còn trả `1710` Điều 21 đóng học phí.
- **Các lỗi còn lại:**
  1. `MULTI_2_HP_BANK` (*"Học phí và cách thanh toán qua ngân hàng?"*): sau khi chặn `512`, `2104`, `1710`, vế `"Học phí"` rơi sang `01/GT-DHCNGTVT` (tài liệu giới thiệu trường) trên test tái hiện.
  2. `6` lượt `FAIL` ở `ACTIVE_115`: `3` biến thể câu *"Tân sinh viên ngoại tỉnh có được đăng ký ở KTX..."* (`qa_ov=0.14–0.20` với `215` tr.1) và `3` biến thể câu *"Địa chỉ trụ sở chính..."* (`qa_ov=0.21` với `01/GT-DHCNGTVT` tr.1).
  3. `126` lượt `UNSUPPORTED_ANSWER`: chủ yếu từ các Q&A còn `CON_HIEU_LUC` nhưng `doan_id=NULL` hoặc thiếu số liệu trong `doan_tai_lieu`.
  4. Kiểm thử tài khoản `SINH_VIEN`/`CAN_BO` và Live Chat 2 chiều trên cụm `5435`: **`NOT_TESTED`**.

---

## 4. ĐỀ XUẤT BƯỚC TIẾP THEO CHỜ PHÊ DUYỆT

1. Phê duyệt gắn `doan_id` cho **`2` câu Nhóm D loại A** (`#27`, `#43`).
2. Phê duyệt tạm chuyển sang `CHO_RA_SOAT` đối với **`14` câu Nhóm C có số liệu chưa chứng minh** (hoặc cung cấp PDF gốc để trích đoạn hợp lệ).
3. Không tự sửa `150` Q&A gốc hay `5433` cho tới khi có chỉ đạo tiếp theo.
