# PHÁN QUYẾT CỔNG PHÁT HÀNH CUỐI CÙNG — TÁCH BIỆT GATE SQL PHA 1 VÀ GATE RAG PRODUCTION

- **Dự án:** UTT AI Assistant — Final Phase 1 Release Blocker Resolution (Mục 5 & Mục 6)
- **Ngày ban hành báo cáo:** `2026-12-08`
- **Trạng thái thực thi trên Staging thật (`127.0.0.1:5435`):** **CHƯA CHẠY SQL PHA 1 — CHƯA TỰ PHÊ DUYỆT (`0` DML, `0` DDL, `0` thay đổi role trên Staging thật, JSON/CSV gốc, Docker `5433` và Production `5432`)**.

---

## 1. TỔNG HỢP PHÁN QUYẾT HAI CỔNG PHÁT HÀNH ĐỘC LẬP (`DUAL-GATE VERDICT`)

Theo nguyên tắc kỹ thuật không đánh đồng việc gắn liên kết nguồn dữ liệu ở tầng CSDL với mức độ sẵn sàng trả lời toàn diện của trợ lý AI ở môi trường Production, quyết định phát hành được tách bạch thành **2 cổng đánh giá hoàn toàn độc lập**:

| Cổng đánh giá (`Release Gate`) | Phạm vi kiểm định | Phán quyết kỹ thuật | Ý nghĩa vận hành thực tế |
| :--- | :--- | :---: | :--- |
| **GATE A — Cổng Phát hành SQL Pha 1** (`Phase 1 SQL Source-Linking Gate`) | Gắn đúng `21` liên kết nguồn `1710/QĐ-ĐHCNGTVT` cho `8` UUID `CHO_RA_SOAT`; bảo toàn bất biến `150` Q&A (`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`); khóa cứng `STT 91` (`0` liên kết); phân tách 4 role + khóa SQL tùy ý ngoài trình ký; sổ cái bất biến `audit_ops`; hoàn tác `STRICT-RUN-ID-UNDO.sql` V2; đóng băng 8 API Admin (`HTTP 503`, `0` tệp mồ côi). | **`CONDITIONAL GO`** *(Sẵn sàng kỹ thuật 100%; chỉ chờ DBA tách 4 role & Người phê duyệt ký Manifest RSA-2048 ngoại tuyến)* | Cho phép triển khai an toàn, có kiểm toán và có khả năng hoàn tác tức thời việc gắn `21` liên kết nguồn Pha 1 trên Staging `5435` mà không làm thay đổi trạng thái bất kỳ Q&A nào và không làm gián đoạn FastAPI. |
| **GATE B — Cổng Sẵn sàng Chatbot RAG Production** (`RAG Production Readiness Gate`) | Chất lượng trả lời thực tế của toàn bộ pipeline hỏi đáp đối với người dùng cuối trên tập đánh giá độc lập `35` câu mới hoàn toàn (`NEW_HELD_01..35`, đóng băng mã nguồn, không tinh chỉnh ép PASS) và độ phủ văn bản gốc toàn trường. | **`NO-GO / HOLD FOR PHASE 2`** *(Chưa công bố chatbot sẵn sàng Production toàn diện)* | Hệ thống đảm bảo tính an toàn cao (`0` bịa đặt / sai sự thật, `0` sai khóa/năm, `0` trích dẫn giả trên `370/370` truy vấn), **nhưng chưa đủ độ phủ văn bản chính thức (`1/29` PDF toàn văn) và còn tồn tại lỗi thu hồi/điều khoản trên tập `35` câu độc lập**; bắt buộc hoàn tất Pha 2 trước khi mở Production rộng rãi. |

---

## 2. CHI TIẾT ĐÁNH GIÁ GATE A — CỔNG PHÁT HÀNH SQL PHA 1 (`PHASE 1 SQL GATE`)

### 2.1. Bảng kiểm 7 tiêu chí kỹ thuật bắt buộc của Pha 1 SQL

| STT | Hạng mục kiểm định Gate A | Bằng chứng thực nghiệm trên cụm PG 16 cô lập (`5438`) | Kết quả |
| :-: | :--- | :--- | :---: |
| `A1` | **Đúng `21` liên kết nguồn & `8` UUID mục tiêu** | `public.hoi_dap_nguon` tăng đúng `136 -> 157` (`+21`), khớp mã băm `qa8_sha256 = 02178b97...` và `pairs21_sha256 = c478d7f3...`; bản ghi bị chặn `STT 91` (`07185dd2-...`) giữ nguyên `CHO_RA_SOAT` với `0` liên kết. | **ĐẠT (`PASS`)** |
| `A2` | **Bất biến tuyệt đối `150` Q&A (`115/35`)** | So sánh đủ `150/150` UUID trước/sau Apply V3 và Undo V2: `115 CON_HIEU_LUC / 35 CHO_RA_SOAT`, `0` dòng đổi trạng thái, `0` dòng đổi nội dung/thời gian cập nhật, SHA-256 toàn bảng giữ nguyên `cd39c50b...b7a20245d`, cưỡng bức bởi PL/pgSQL `ASSERT` + `CONSTRAINT TRIGGER`. | **ĐẠT (`PASS`)** |
| `A3` | **Đặc quyền tối thiểu & Chặn SQL tùy ý** | `utt_migrator` có `0` quyền ghi trên `kho_hoi_dap`, `0` quyền `UPDATE/TRUNCATE` trên `hoi_dap_nguon`; cả `8/8` kịch bản tấn công SQL tùy ý ngoài trình chạy (kể cả chiếm `approval_id` đang chờ để đốt vé hoặc chèn 1 dòng thay vì 21 dòng) đều bị chặn với `0` thay đổi được commit. | **ĐẠT (`PASS`)** |
| `A4` | **Toàn vẹn Artifact đã ký & Zero-TOCTOU** | Chữ ký RSA-2048 chuẩn X.509/PEM trên `.manifest.json` được xác minh khớp bằng cả [chay_artifact_sql_da_ky.py](file:///d:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_da_ky.py) lẫn `openssl dgst -sha256 -verify`; sửa `1 byte` sau khi ký bị chặn ở mã thoát `2` trước khi mở kết nối `psql`. | **ĐẠT (`PASS`)** |
| `A5` | **Tính bất biến của sổ cái `audit_ops`** | `14` `ENABLE ALWAYS TRIGGER` chặn `UPDATE/DELETE/TRUNCATE` trên cả 7 bảng sổ cái thuộc `utt_audit_owner`; chỉ lưu mã băm SHA-256, `0` lưu khóa hay chữ ký thô. | **ĐẠT (`PASS`)** |
| `A6` | **Hoàn tác chính xác theo `run_id` (`Undo V2`)** | [STRICT-RUN-ID-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STRICT-RUN-ID-UNDO.sql) bắt buộc truyền `run_id` tường minh, xóa đúng `21` liên kết của đợt chạy, khôi phục tập `136` liên kết gốc khớp bit-for-bit (`sha256 = e9f6957a...6657807bc`) và bảo toàn lịch sử kiểm toán append-only. | **ĐẠT (`PASS`)** |
| `A7` | **Đóng băng 8 API ghi Admin CMS dưới `utt_app_runtime`** | Cả `8/8` API Admin trả `HTTP 503` kèm thông báo bảo trì rõ ràng ở cả 2 chế độ (cờ cấu hình và kiểm tra quyền DB chỉ-đọc), chặn upload trước khi chạm đĩa (`0` tệp mồ côi), `0` lỗi `42501 -> HTTP 500`, giữ `0` quyền ghi trên `utt_app_runtime`. | **ĐẠT (`PASS`)** |

### 2.2. Bộ SHA-256 chuẩn bắt buộc đối chiếu trước khi con người ký duyệt chạy Staging `5435`

Khi Quản trị viên CSDL (DBA) và Người phê duyệt thực hiện triển khai trên Staging `5435`, bắt buộc kiểm tra `Get-FileHash -Algorithm SHA256` khớp chính xác 100% với 4 mã băm đã qua kiểm thử sau:

- [chay_artifact_sql_da_ky.py](file:///d:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_da_ky.py) (`21.536 bytes`): `57ddf72cc29bcdbaa5c044bfe7d9d67eb3582e16b95007a15893ca8432060102`
- [PHASE1-DBA-4ROLE-AND-PRIVILEGE-GATE.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-DBA-4ROLE-AND-PRIVILEGE-GATE.sql) (`37.281 bytes`): `e00cc9bcac46434c259ca35c72ca728dd7895bb06f7d152cbf7266d00c186f44`
- [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) (`39.500 bytes`): `d07f79b4a3055e1fc76d55fced794e36caacdae2c849d4d804181f70a1b63918`
- [STRICT-RUN-ID-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STRICT-RUN-ID-UNDO.sql) (`32.793 bytes`): `66df3928f79e8414b8c82a509cd4dcb737988a26f992343d8e0b1d33c6761bff`

---

## 3. CHI TIẾT ĐÁNH GIÁ GATE B — CỔNG SẴN SÀNG CHATBOT RAG PRODUCTION (`RAG GATE`)

### 3.1. Kết quả giữ nguyên trung thực trên tập đánh giá độc lập `35` câu mới (`NEW_HELD_01..35`)

Tập `35` câu hỏi mới hoàn toàn trong [HELD-OUT-REGRESSION-BEFORE-AFTER.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/HELD-OUT-REGRESSION-BEFORE-AFTER.csv) được giữ nguyên làm **tập đánh giá độc lập** (tuyệt đối không chỉnh sửa mã nguồn RAG để ép tăng tỷ lệ PASS):

| Nhãn đánh giá độc lập (đối chiếu PDF gốc `1710/QĐ-ĐHCNGTVT`) | Số lượng / `35` | Tỷ lệ | Danh sách mã câu & Ghi chú kỹ thuật |
| :--- | :-: | :-: | :--- |
| **`Đúng đủ`** (`EXACT_PASS`) | `10` | `28,57%` | `NEW_HELD_03, 06, 08, 10, 11, 18, 19, 23, 24, 27` |
| **`Từ chối hợp lệ`** (`VALID_REFUSAL`) | `8` | `22,86%` | `NEW_HELD_28..35` (`8/8 = 100%` các câu ngoài phạm vi kho văn bản hiện có: `K73`, `K74`, `K71`, hệ từ xa `K75`, ủy quyền thi hộ, KTX, phúc khảo, tài khoản ngân hàng `108/TB`) |
| **`Đúng một phần`** (`PARTIAL`) | **`6`** | `17,14%` | `NEW_HELD_01, 04, 09, 12, 17, 22` *(trích đúng văn bản và đúng ý chính nhưng thiếu vế phụ nằm ở điều/khoản khác trong câu hỏi ghép nhiều ý)* |
| **`Từ chối nhầm`** (`FALSE_ABSTAIN`) | **`8`** | `22,86%` | `NEW_HELD_05, 07, 13, 14, 16, 20, 21, 25` *(từ chối bảo thủ do bộ lọc từ khóa tuyển sinh/miễn giảm chặn lây sang `Điều 20.5, 21.2, 22.2a` hoặc hậu kiểm đa ý khắt khe)* |
| **`Sai điều khoản`** (`WRONG_CLAUSE`) | **`3`** | `8,57%` | `NEW_HELD_02` *(hỏi trần đánh giá trực tuyến `50%` ở `Điều 9.6` bị mẫu công thức điểm bắt trước)*, `NEW_HELD_15` *(hỏi ngưỡng `ĐKT < 2,0` trích sang `F < 4,0`)*, `NEW_HELD_26` *(hỏi điều kiện xóa tên chương trình thứ hai ở `Điều 18.5` bị mẫu `Điều 18.1–18.2` bắt trước)* |
| **`Sai sự thật`** (`FACTUAL_HALLUCINATION`) | **`0`** | **`0,00%`** | `0` ca bịa con số hay quy định ngoài nguồn |
| **`Sai phạm vi khóa/năm`** (`WRONG_COHORT_YEAR`) | **`0`** | **`0,00%`** | `0` ca áp nhầm quy chế `K75+` cho `K71–K74` hoặc hệ từ xa |
| **`Trích dẫn không chứng minh đáp án`** (`UNSUPPORTED_CITATION`) | **`0`** | **`0,00%`** | `0` ca gắn trích dẫn giả |

### 3.2. Lý do Gate B giữ trạng thái `NO-GO / HOLD FOR PHASE 2` và Điều kiện mở khóa ở Pha 2

Việc hoàn tất gắn `21` liên kết nguồn ở Gate A chỉ giải quyết tính chính danh của liên kết nguồn dữ liệu cho `8` bản ghi `CHO_RA_SOAT` thuộc QĐ `1710/QĐ-ĐHCNGTVT`, **không đồng nghĩa chatbot đã sẵn sàng phục vụ Production toàn diện**, bởi 3 hạng mục bắt buộc của Pha 2 vẫn đang ở phía trước:

1. **Bổ sung kho văn bản PDF chính thức đã xác minh (`Corpus Coverage`):** Hiện mới có `1/29` văn bản có PDF gốc toàn văn (`1710/QĐ-ĐHCNGTVT`); cần phê duyệt nạp các văn bản chính thức còn thiếu (quy chế `K73–K74`, hệ đào tạo từ xa, đề án tuyển sinh, học phí, học bổng KKHT, chuẩn đầu ra ngoại ngữ/tin học, nội quy KTX) để giải quyết gốc rễ nhóm câu hỏi đang phải từ chối hợp lệ (`277/335` câu baseline).
2. **Hoàn thiện phê duyệt nội dung `55` đáp án Q&A (`35 CHO_RA_SOAT` + các bản ghi cần hiệu đính):** Chỉ chuyển trạng thái từ `CHO_RA_SOAT` sang `CON_HIEU_LUC` sau khi từng đáp án và văn bản gốc tương ứng được Hội đồng chuyên môn duyệt riêng ở Pha 2.
3. **Khắc phục có kiểm soát `8 FALSE_ABSTAIN`, `3 WRONG_CLAUSE` và `6 PARTIAL` của bộ máy RAG:** Thực hiện ở chu kỳ phát triển RAG tiếp theo với một **tập kiểm thử độc lập mới khác** (tuyệt đối không tinh chỉnh trực tiếp lên `35` câu `NEW_HELD_01..35` để bảo toàn giá trị đo lường khách quan của benchmark này).

---

## 4. XÁC NHẬN TUÂN THỦ RANH GIỚI AN TOÀN TRƯỚC KHI DỪNG

- **Staging thật `127.0.0.1:5435/utt_ai_assistant_staging`:** `0` kết nối ghi, `0` chạy SQL Pha 1, `0` sửa role/quyền.
- **Tệp dữ liệu gốc (`du_lieu/kho_hoi_dap.json`, `du_lieu/kho_hoi_dap.csv`, `du_lieu/danh_muc_tai_lieu.json`):** Giữ nguyên 100% mã băm SHA-256 gốc; `0` tệp mồ côi phát sinh trong `du_lieu/`.
- **Cụm PostgreSQL 16 cô lập (`5438`):** Đã dừng và thu dọn sạch toàn bộ thư mục tạm trên ổ `D:`.
