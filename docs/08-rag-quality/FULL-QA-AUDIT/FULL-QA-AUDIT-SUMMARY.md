# TỔNG HỢP KIỂM TOÁN TOÀN DIỆN CHẤT LƯỢNG CHATBOT (GIAI ĐOẠN 1)

> **Kết luận trung thực về chất lượng staging:** **CHƯA ĐẠT MỨC ĐỘ TIN CẬY TOÀN DIỆN (NOT YET DEMO-READY FOR UNRESTRICTED QUERIES)** — dù không bị lộ nội dung `CHO_RA_SOAT` hay tài liệu nội bộ `102/3318`, hệ thống còn tỷ lệ rơi vào `SAFE_ABSTAIN` rất cao khi sinh viên hỏi tự nhiên (`50%`), thiếu citation chuẩn (`so_hieu_van_ban=None`), còn lỗi lệch chủ đề + mục đánh số rỗng ở nhánh BM25 (`TRAP_6`), và bản Docker đang chạy (`localhost:5173`) chưa đồng bộ với staging `5435`.

---

## 1. SỐ LIỆU KIỂM TOÁN THỰC TẾ ĐÃ CHẠY

- **Tổng số Q&A đã kiểm toán từ PostgreSQL staging (`127.0.0.1:5435/utt_ai_assistant_staging`):** **150 / 150** (`116 CON_HIEU_LUC`, `34 CHO_RA_SOAT`). Xem chi tiết từng dòng tại [FULL-150-QA-AUDIT.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/FULL-150-QA-AUDIT.csv).
- **Tổng số bài kiểm thử API thực sự đã chạy:** **436** bài ([FULL-QA-REGRESSION-RESULTS.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/FULL-QA-REGRESSION-RESULTS.json)).
- **Tổng số ca kiểm thử Chrome thật (Playwright):** **10** ca (1 ca trên Docker `5173`, 8 ca Desktop Staging `5174`, 1 ca Mobile Staging `5174` + kiểm tra `/can-bo`). Xem [REAL-BROWSER-AUDIT.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/REAL-BROWSER-AUDIT.md).

### Bảng tổng hợp kết quả 436 bài kiểm thử API trên Staging (`8001` → `5435`)

| Nhóm kiểm thử | Số test đã chạy | `PASS` | `PARTIAL` | `SAFE_ABSTAIN` | `FAIL` | `SECURITY_FAIL` |
|---|---:|---:|---:|---:|---:|---:|
| **`ACTIVE_116`** (116 câu × 3 biến thể: gốc, diễn đạt lại, kiểu sinh viên) | 348 | 21 | 224 *(thiếu `so_hieu_van_ban`/`ma_doan` hoặc `0` chunk)* | 102 | 1 *(#15 kiểu SV lấy nhầm `1710` thay vì `512`)* | 0 |
| **`HOLD_34`** (34 câu `CHO_RA_SOAT` × 2 biến thể: gốc, viết lại) | 68 | 25 *(trả từ BM25 công khai, `leak_stored=False`)* | 0 | 43 | 0 | 0 |
| **`MULTI_INTENT`** (8 câu hỏi nhiều ý) | 8 | 3 | 2 *(trả đúng ý có căn cứ, báo thiếu ý còn lại)* | 3 | 0 | 0 |
| **`TRAP`** (9 tình huống bẫy lệch chủ đề & RBAC) | 9 | 6 | 0 | 2 | 1 *(`TRAP_6` bảo lưu lệch Điều 11/22 + mục `2.` rỗng)* | 0 |
| **`RBAC_DOCS`** (kiểm tra `/tai-lieu?tu_khoa=3318` Guest/SV/Cán bộ) | 3 | 3 | 0 | 0 | 0 | 0 |
| **TỔNG API STAGING** | **436** | **58** | **226** | **150** | **2** | **0** |

### Chi tiết `ACTIVE_116` theo từng dạng câu hỏi
- **`TEST1_ORIGINAL` (116 câu):** `114` câu trả lời được (`DA_TRA_LOI`), `2` câu `SAFE_ABSTAIN` (`#9` miễn giảm học phí con thương binh bị chặn nhầm bởi từ khóa `"học phí"`; `#79` nộp học phí qua ngân hàng gắn nguồn `128/HD-TCKT-2024` chưa xác minh).
- **`TEST2_PARAPHRASE` (116 câu):** `74` câu trả lời được, **`42` câu (`36,2%`) rơi vào `SAFE_ABSTAIN`**.
- **`TEST3_STUDENT` (116 câu):** `57` câu trả lời được, **`58` câu (`50,0%`) rơi vào `SAFE_ABSTAIN`**, `1` câu `FAIL` (`#15` lệch sang `1710`).

---

## 2. KIỂM TRA 34 CÂU `CHO_RA_SOAT` & 58 CÂU `NO_LINKED_CHUNK`

- **34/34 câu `CHO_RA_SOAT`:** Không có bất kỳ câu nào bị rò rỉ từ `kho_hoi_dap` (`leak_stored = False` trên cả 68 lượt thử gốc và viết lại). 25 lượt trả lời `DA_TRA_LOI` đều đi qua nhánh BM25 từ văn bản công khai đã xác minh (`1710`, `368`, `512`).
- **59/116 câu `CON_HIEU_LUC` có cảnh báo tĩnh:** `58` câu chưa gắn dòng nào trong `hoi_dap_nguon` (`NO_LINKED_CHUNK`), và `1` câu (`#79`) đang gắn tài liệu `128/HD-TCKT-2024` (`CHUA_XAC_MINH`).

---

## 3. PHẠM VI CHƯA ĐƯỢC KIỂM THỬ ĐẦY ĐỦ

1. **Hỏi–đáp với JWT `SINH_VIEN` và `CAN_BO` trên cụm `5435`:** Tài khoản mẫu trên `5435` trả `401` với các mật khẩu test hiện tại (`Tokens ready: sv=False, cb=False`), nên luồng chat có xác thực RBAC `CAN_BO` (truy cập tài liệu nội bộ `102`/`3318`) chưa được kiểm thử API trực tiếp trên `5435`.
2. **Độ trễ & gửi/nhận WebSocket Live Chat 2 chiều** giữa sinh viên (`5173`) và cán bộ (`/can-bo`) khi đã đăng nhập cùng phiên chưa được chạy E2E tự động trong lượt này (mới kiểm tra nút mở Live Chat và form đăng nhập `/can-bo`).
3. **116 câu trên Chrome thật:** Chỉ kiểm tra 10 luồng đại diện trên Chrome thật (theo đúng nguyên tắc không tuyên bố kiểm tra 150 câu trên Chrome khi thực tế kiểm tra tập con); toàn bộ 436 lượt đã chạy qua API thực tế.

---

## 4. ĐỀ XUẤT TIẾP THEO

Giai đoạn 1 đã hoàn tất theo đúng phạm vi **chỉ đọc & ghi nhận bằng chứng**. Xin ý kiến phê duyệt của bạn đối với [ROOT-CAUSE-AND-FIX-PLAN.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/ROOT-CAUSE-AND-FIX-PLAN.md) trước khi chuyển sang **Giai đoạn 2**.
