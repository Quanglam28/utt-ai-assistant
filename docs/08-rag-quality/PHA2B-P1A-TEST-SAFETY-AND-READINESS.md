# UTT AI ASSISTANT — PHA 2B-P1a: KHẮC PHỤC TEST GHI LỊCH SỬ VÀ CHỐT ĐIỀU KIỆN KÍCH HOẠT

**Ngày lập:** 2026-12-13  
**Kết quả tổng thể:** **PASS (phần an toàn test harness, điều tra nguyên nhân, 8/8 Guard P1)** / **PARTIAL (còn 1 ca FAIL cũ ở `test_an_toan_du_lieu_runtime_staging.py` do guard OOV `'cấm'` chưa được duyệt sửa logic runtime)**  
**Quyết định chuyển Pha 2B-P2:** **Đủ điều kiện kỹ thuật cho riêng 8 Q&A loại A** (`STT 13, 70, 83, 85, 96, 140, 141, 145`) nếu giữ tách biệt phạm vi; **CHƯA ĐẠT độ phủ kho tri thức tổng thể** cho 115 câu `CON_HIEU_LUC` và vẫn **DỪNG chờ phê duyệt riêng** của chủ dự án trước mọi thao tác `UPDATE`/`DELETE` trên Staging.

---

## 1. XÁC MINH DỮ LIỆU STAGING (READ-ONLY) & NGUYÊN NHÂN PHÁT SINH PHIÊN/TIN NHẮN

### 1.1. Trạng thái Staging hiện tại (`READ ONLY`, `127.0.0.1:5435`)

Kiểm tra trực tiếp bằng giao dịch `READ ONLY` trên PostgreSQL Staging (`system_identifier = 7714358299993459420`, database `utt_ai_assistant_staging`):

| Bảng / Chỉ số | Số lượng xác minh trong P1a | Ghi chú |
|---|---:|---|
| `kho_hoi_dap` | `150` (`115 CON_HIEU_LUC`, `35 CHO_RA_SOAT`) | `qa150_sha256` giữ nguyên `3b28436298d7526ceb9bc07893980f0a4be25de99db94265951a9b13a4df17b4` |
| `hoi_dap_nguon` | `157` | Không thay đổi sau Apply V3 |
| STT 91 (`07185dd2-2d22-4869-91a7-ac3b06b21355`) | `CHO_RA_SOAT`, `0` liên kết | Vẫn bị khóa hoàn toàn |
| `tai_lieu` / `phien_ban_tai_lieu` / `doan_tai_lieu` | `29` / `29` / `71` | Không đổi |
| `audit_ops.*` (`public_keys`, `approved`, `consumed`, `runs`, `events`, `links`) | `1 / 1 / 1 / 1 / 1 / 21` | Kiểm tra qua `utt_dba_breakglass` `READ ONLY`, không đổi |
| `phien_hoi_thoai` / `tin_nhan` / `trich_dan_tin_nhan` | `10984` / `22470` / `6111` | **0 dòng phát sinh thêm trong toàn bộ Pha 2B-P1a** |
| `phien_ho_tro_truc_tiep` / `tin_nhan_ho_tro` / `ticket_ho_tro` / `danh_gia_phan_hoi` | `46` / `213` / `46` / `0` | Không đổi |

### 1.2. Điều tra nguồn gốc dữ liệu hội thoại phát sinh từ cuối Pha 2B-P1

Qua truy vấn metadata thời gian (`thoi_gian_tao`, không đọc nội dung tin nhắn hay PII):

- **Khối lượng thực tế phát sinh trong cửa sổ đó:** Không chỉ `89` phiên / `178` tin nhắn (đó mới là phần tăng ở thời điểm đo giữa chừng khi tác vụ nền thứ hai đang chạy từ `10895` lên `10984`), mà tổng cộng trong cửa sổ `2026-12-13 01:22:48` → `01:24:40 +07` đã ghi:
  - **`234` bản ghi `phien_hoi_thoai`** (`10750 → 10984`), toàn bộ thuộc `doi_tuong = 'SINH_VIEN'` (`41` dòng lúc `01:22`, `76` dòng lúc `01:23`, `117` dòng lúc `01:24`).
  - **`468` bản ghi `tin_nhan`** (`22002 → 22470`, đúng `2` bản ghi cho mỗi phiên: câu hỏi + câu trả lời).
  - **`18` bản ghi `trich_dan_tin_nhan`** (`3` câu trả lời × `2` lượt × các trích dẫn).
- **Script nguồn gốc:** Hai lượt chạy script đối chiếu chẩn đoán nội tuyến cuối Pha 2B-P1 (`task-15351` kiểm tra `POST_P1` và `task-15358` kiểm tra `PRE_P1`), mỗi lượt gọi `xu_ly_cau_hoi_sinh_vien()` cho `115` câu `CON_HIEU_LUC` + `2` câu `test_an_toan_du_lieu` = `117` lượt (`117 × 2 = 234` phiên). **Bộ pytest chuẩn 31 câu (`test_pha2b_p1_guard_fixes.py`, `test_boost_root_cause_fixes.py`) KHÔNG gây ra việc ghi này.**
- **Nguyên nhân kỹ thuật:** Hai script chẩn đoán đó tạo `Session(bind=conn)` **không gọi `conn.begin()` trước** (khác với fixture `db_rollback_session`). Dưới chế độ `autobegin` của SQLAlchemy 2.0, lời gọi `db.commit()` bên trong `xu_ly_cau_hoi_sinh_vien()` ([dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py#L1137)) đã `COMMIT` thật transaction PostgreSQL.
- **Tác động:** Chỉ phát sinh dữ liệu lịch sử hội thoại sinh viên ẩn danh phục vụ đối chiếu chẩn đoán; **0 bản ghi tri thức, tài liệu, Q&A, người dùng, live-chat hay `audit_ops` bị ảnh hưởng**. Đúng quy định, chưa tự `DELETE` số dòng này khi chưa có phê duyệt dọn riêng.

---

## 2. CÁC FILE TEST / HARNESS ĐÃ SỬA ĐỂ CHẶN TÁC DỤNG PHỤ

Đã tạo chốt bảo vệ dùng chung tại [conftest.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/conftest.py) và đồng bộ trên cả 3 bộ pytest:

| File đã tạo / sửa | SHA-256 | Thay đổi an toàn |
|---|---|---|
| [conftest.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/conftest.py) *(mới)* | `ec1495e04c5525b11bbd0607f67f43f4f8f8b9d5d6af25c598fd25123855a482` | 1) Fixture `autouse=True` cấp `session` chặn mọi `Session.commit()` ngoài savepoint rollback (`_pytest_safe_savepoint_rollback`) bằng `RuntimeError("TEST_SAFETY_ABORT")`; 2) Chặn `PhienLamViecCSDL()` mở phiên tự do trong pytest; 3) Bắt buộc mục tiêu chỉ là `127.0.0.1`/`localhost` `utt_ai_assistant_staging` (cấm cổng `5432`/`5433`); 4) Chụp & đối chiếu `COUNT(*)` 11 bảng qua kết nối `psycopg` `read_only=True` trước/sau mỗi module và cả phiên; 5) Đưa 3 script CLI cũ (`test_quick.py`, `test_tim_kiem_4_cau.py`, `test_10_ca_that_bai.py`) vào `collect_ignore`. |
| [test_pha2b_p1_guard_fixes.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2b_p1_guard_fixes.py) | `a36271408951c133559f3fa510699d0eabce3b9e573d29674e11dc2e43e00bcc` | Dùng `tao_phien_kiem_thu_rollback()` từ `conftest.py`; bổ sung bài test âm tính `test_harness_chan_session_commit_truc_tiep_len_staging` chứng minh `PhienLamViecCSDL()` và `Session(bind=conn).commit()` trần đều bị chặn `RuntimeError`. |
| [test_boost_root_cause_fixes.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/test_boost_root_cause_fixes.py) | `31646d818840d0d386939e74ecd278bc3f047a0fe8055df1c685572c13df3fc4` | Chuyển `db_rollback_session` sang dùng `tao_phien_kiem_thu_rollback()` (kèm đối soát `COUNT(*)` trước/sau `READ ONLY`). |
| [test_an_toan_du_lieu_runtime_staging.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/test_an_toan_du_lieu_runtime_staging.py) | `10909e39d370e901991d5e30f5048b420b4db22acd7d2f03e10c68845f5b821d` | Chuyển `db_rollback_session` sang dùng `tao_phien_kiem_thu_rollback()`; bổ sung `_chuan_hoa_chinh_ta_dau` (chỉ chuẩn hóa `NFC` + cặp đặt dấu thanh hợp lệ như `huỷ`/`hủy`) trong assertion của `test_khoi_phuc_over_abstain_tu_nguon_goc_1710_trong_db`. Không đụng Case B hay nới lỏng guard runtime. |

**Xác minh bất biến:** Các tệp runtime ([phan_dinh_khoa.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py), [bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py)) và 5 artifact đã chốt/ký (`chay_artifact_sql_da_ky.py`, `chay_artifact_sql_da_ky_v2.py`, `PHASE1-DBA-4ROLE-AND-PRIVILEGE-GATE.sql`, `PHASE1-STAGING-STRICT-GUARD.sql`, `STRICT-RUN-ID-UNDO.sql`) giữ nguyên SHA-256 100% trong Pha 2B-P1a.

---

## 3. KẾT QUẢ CHẠY LẠI TEST VÀ PHÂN TÍCH 2 TRƯỜNG HỢP FAIL CŨ

### 3.1. Kết quả chạy test mới nhất (sau khi sửa `conftest.py` và test files)

1. **`pytest kiem_thu/test_pha2b_p1_guard_fixes.py kiem_thu/test_boost_root_cause_fixes.py -v`** (`CHE_DO_CHIA_DOAN_BO_NHO=DIEU_KHOAN_LIEN_TRANG`, `BAT_SUBCHUNK_DIEU=False`):
   - **Kết quả:** **`32 passed, 0 failed` (`19.50s`)**, gồm `14/14` của P1 (đã thêm test chặn `commit()` trần) và `18/18` của Boost.
2. **`pytest kiem_thu/test_an_toan_du_lieu_runtime_staging.py -v`** (độc lập, `BAT_SUBCHUNK_DIEU=False`):
   - **Kết quả:** **`19 passed, 1 failed` (`17.16s`)**.
   - **Case A (`hủy` vs `huỷ`) — ĐÃ PASS:** Đoạn PDF gốc `1710/QĐ-ĐHCNGTVT` trang 8 chứa đồng thời `"hủy kết quả"` (Khoản 3a) và `"huỷ kết quả"` (Khoản 3c); câu trả lời trích xuất verbatim Khoản 3c đúng ngữ nghĩa & trích dẫn `1710, Trang: 8`. Chuẩn hóa biến thể đặt dấu thanh trong assertion test đã giải quyết dứt điểm mà không nới lỏng bất kỳ kiểm định nào.

### 3.2. Phân tích chuyên sâu Case B (câu còn `FAIL` trong `test_an_toan_du_lieu_runtime_staging.py`)

- **Câu hỏi test (`line 153`):** *"Sinh viên vắng mặt quá bao nhiêu phần trăm số tiết học thì bị cấm thi kết thúc học phần?"*, kỳ vọng từ khóa `["60%", "1710"]`.
- **Vì sao runtime trả `THIEU_CAN_CU`:**
  1. `tim_kiem()` (`HYBRID_RRF`) **đã truy xuất đúng** `1710/QĐ-ĐHCNGTVT` trang 14 (`rr = 0.398`) và trang 13 (`rr = 0.385`).
  2. Tuy nhiên [bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py#L731-L741) chặn ở luật `len(oov_tokens) == 1`: từ **`"cấm"`** không xuất hiện trong văn bản QĐ `1710` (`1710` dùng `"điều kiện dự thi"` / `"không đủ điều kiện dự thi"`), nên trả `"Không tìm thấy căn cứ xác thực cho khái niệm 'cấm' trong quy định hiện hành của Nhà trường."`
- **Đối chiếu văn bản gốc `1710/QĐ-ĐHCNGTVT`, Chương III, Điều 9, Khoản 2 (trang 13–14):**
  - **Điểm a:** *"Đối với học phần chỉ có lý thuyết : sinh viên phải tham gia học tập trên lớp từ **60% trở lên** thời gian quy định cho mỗi học phần đó;"*
  - **Điểm b:** *"Đối với học phần chỉ có thực hành, thí nghiệm , thực tập, tham quan, trải nghiệm: Sinh viên phải **tham dự đầy đủ thời gian**..."*
  - **Điểm c, d:** Áp dụng từng phần đối với học phần kết hợp; phải hoàn thành đầy đủ nghĩa vụ tài chính.
- **CẢNH BÁO NGHIÊM TRỌNG VỀ MẶT NGỮ NGHĨA (lý do chưa sửa tự động):**
  - Câu hỏi hỏi **"vắng mặt quá bao nhiêu %"** nhưng QĐ 1710 quy định **"tham gia học tập trên lớp từ 60% trở lên"** — tức là mức vắng tối đa cho phép đối với học phần chỉ có lý thuyết là **40%** (vắng quá **40%** mới không đủ điều kiện dự thi), còn học phần thực hành/thí nghiệm phải dự **100%**. Nếu câu trả lời suy diễn thành `"vắng quá 60%"` sẽ **SAI QUY CHẾ NGHIÊM TRỌNG**.
  - Đã kiểm chứng với câu hỏi đúng thuật ngữ (`"Điều kiện dự thi kết thúc học phần về thời gian tham gia học tập trên lớp là bao nhiêu phần trăm?"`): runtime hiện tại trả lời **`DA_TRA_LOI`** chính xác đầy đủ cả Điểm `a, b, c, d` Khoản 2 Điều 9 kèm trích dẫn `1710, Trang 13, 14`.
- **Đề xuất bản sửa tối thiểu cho Pha 2B-P1b/P2 (chưa tự áp dụng vì ngoài phạm vi P1a):**
  1. Trong `oov_tokens` / synonym mapping tại `bo_danh_gia_can_cu.py` (tương tự `"hoãn thi"` ↔ `"không tới dự thi được"`), chỉ cho phép quy đổi khái niệm `"cấm thi"` / `"không được thi"` ↔ `"điều kiện để dự thi kết thúc học phần"` khi đoạn `1710` truy xuất được chứa đúng cụm `"điều kiện để dự thi kết thúc học phần"` + `"tham gia học tập trên lớp từ 60% trở lên"` (với `K75+`), để bộ sinh câu trả lời trích nguyên văn Điểm a/b/c/d Khoản 2 Điều 9 (từ khóa `"60%"` có mặt trong vế `"tham gia học tập ... từ 60% trở lên"` mà không đổi nghĩa thành vắng 60%).
  2. **Test âm tính bắt buộc đi kèm:**
     - Chặn nếu câu trả lời chứa `"vắng quá 60%"` / `"nghỉ quá 60%"` (khẳng định định lượng đảo ngược sai với `"tham gia ... từ 60% trở lên"`).
     - Chặn nếu câu trả lời nói học phần thực hành/thí nghiệm chỉ cần `60%`.
     - Giữ nguyên chặn khái niệm `"cấm"` ở ngữ cảnh ngoài `1710 Điều 9 Khoản 2` (hoặc hỏi K73–K74 chưa có QĐ `368` đủ trang).

---

## 4. GIẢI THÍCH CHÍNH XÁC `guard_pass = 2/115` VÀ `e2e_answered = 3/115`

Đây **KHÔNG phải** tỷ lệ chất lượng chung của chatbot trên tập câu hỏi người dùng, cũng **KHÔNG phải** chỉ số lỗi của guard P1. Con số được đo trên **đúng 115 câu hỏi gốc đang mang trạng thái `CON_HIEU_LUC` trong `kho_hoi_dap`** dưới cấu hình `BAT_LLM=False`, `FAISS_ACTIVE=False`:

1. **Vì sao `guard_pass = 2/115` trên ứng viên Q&A (`BoDanhGiaCanCu.kiem_tra_ung_vien_qa`):**
   - Trong `115` Q&A `CON_HIEU_LUC`, thống kê từ `hoi_dap_nguon` + `doan_tai_lieu` cho thấy:
     - **`58` Q&A** có `doan_id IS NULL` (chỉ có liên kết tên tài liệu, không có đoạn văn bản gốc).
     - **`57` Q&A** có `doan_id IS NOT NULL`, nhưng đa số liên kết đến trang 1 (thể thức hành chính) hoặc các tài liệu/bản ghi chưa đạt đủ điều kiện xác minh (`so_hieu` trống trên `hoi_dap_nguon` hoặc `trang_thai_xac_minh` của Q&A).
   - Kết quả chạy `kiem_tra_ung_vien_qa` trên đủ 115 ứng viên:
     - **`101/115`** bị chặn vì *"Ứng viên Q&A thiếu metadata văn bản nguồn xác minh."*
     - **`12/115`** bị chặn vì *"Ứng viên Q&A không đáp ứng điều kiện bảo mật, xác minh hoặc hiệu lực."*
     - **`2/115`** hợp lệ (`2265f844` — rút bớt học phần `1710 p.8`; `ac23ef00` — điểm F `1710 p.4, 15, 19, 21`).
2. **Vì sao `e2e_answered = 3/115` trên luồng `xu_ly_cau_hoi_sinh_vien()`:**
   - Khi chạy 115 câu hỏi `CON_HIEU_LUC` qua pipeline đầy đủ: `2` Q&A hợp lệ ở trên được trả lời + `1` câu (`00257381` — thủ tục hoãn thi do ốm) được **BM25 khôi phục trực tiếp từ PDF `1710` trang 15, 16, 19** ⇒ tổng **`3/115` `DA_TRA_LOI`**, còn `112/115` trả `THIEU_CAN_CU` (trong đó **`103/112`** do `"Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu."` — vì `115` câu này hỏi rộng nhiều chủ đề ngoài `71` chunk PDF hiện có như học phí mới, tuyển sinh 2025 chi tiết, phòng ban, điểm rèn luyện, ký túc xá…).
3. **Ý nghĩa đối với đánh giá sẵn sàng:**
   - Việc `PRE_P1 == POST_P1` (`0` diff trên cả `115` câu) chỉ chứng minh **bản vá P1 không gây hồi quy**, hoàn toàn **không đồng nghĩa** `115` Q&A đang trả lời được toàn bộ.
   - Đánh giá đúng năng lực hiện tại phải tách 2 tầng:
     - Tầng guard/chống bịa & phạm vi `1710 K75+`: `32/32` PASS (`test_pha2b_p1_guard_fixes.py` + `test_boost_root_cause_fixes.py`).
     - Tầng độ phủ kho tri thức `115` Q&A: mới chỉ có `2–3/115` câu có đủ chunk PDF xác minh trong DB; phần còn lại chính là mục tiêu nạp tài liệu & gắn nguồn của **Pha 2 tiếp theo**.

**Đề xuất bộ kiểm thử đại diện & tiêu chí đạt trước khi kích hoạt 8 Q&A (Pha 2B-P2):**
- Giữ `100%` PASS trên `test_pha2b_p1_guard_fixes.py` (`8/8` loại A K75+, `0` lọt trên 7 biến thể K73/K74/73DC/74DC/SO_SANH/Từ xa, `35 CHO_RA_SOAT` vẫn bị loại khi chưa duyệt, 5 câu rủi ro `94/59/14/88/91` & RBAC `102/QC` vẫn bị chặn).
- Giữ `100%` PASS `test_boost_root_cause_fixes.py` (`18/18`).
- `assert_db_counts_unchanged` đạt **`0` dòng thay đổi** trên toàn bộ 11 bảng trước & sau chạy test.

---

## 5. XÁC NHẬN LẠI 8 Q&A LOẠI A & CÁC BẢNG CẦN BẢO VỆ

- **8 Q&A loại A (`STT 13, 70, 83, 85, 96, 140, 141, 145`):** Đạt **`8/8 PASS`** khi giả lập kích hoạt trên câu gốc, biến thể `K75`, mã SV `75DCHT22001`; và bị chặn **`100%`** trên cả 7 biến thể `K73`, `K74`, `Trước K75`, `73DCHT20123`, `74DCHT21001`, `So sánh K74 và K75`, `Hệ đào tạo từ xa`. Không có bất kỳ hardcode nào theo `STT` hay `UUID` trong code runtime.
- **5 câu rủi ro (`STT 94, 59, 14, 88, 91`) & `102/QC`:** Tiếp tục bị chặn an toàn, không rò rỉ số tài khoản ngân hàng chưa xác minh hay thông tư `108/TB-TCKT-2025` / `368/QĐ` / `102/QC`.
- **Xác nhận Staging P1a:** Không có bất kỳ thao tác `INSERT`, `UPDATE`, `DELETE` nào được thực thi lên PostgreSQL Staging `5435` trong suốt Pha 2B-P1a; số bản ghi hội thoại trước & sau mọi lượt chạy kiểm thử giữ nguyên `10984 / 22470 / 6111`.

---

## 6. ĐỀ XUẤT QUYẾT ĐỊNH CHUYỂN PHA 2B-P2

- **Đủ điều kiện chuyển sang Pha 2B-P2 (chỉ giới hạn kích hoạt 8 Q&A loại A sang `CON_HIEU_LUC`)** nếu chủ dự án chấp nhận giữ nguyên tách biệt:
  1. Kích hoạt 8 câu loại A chỉ phục vụ cho phạm vi `K75+` / câu hỏi chung có ghi rõ phạm vi `1710`, an toàn tuyệt đối khỏi rò rỉ sang `K73/K74/từ xa/so sánh`.
  2. Tạm giữ nguyên Case B (`cấm thi` vs `tham gia >= 60%`) chưa sửa runtime cho đến khi bạn phê duyệt riêng hướng xử lý có test âm tính chống hiểu nhầm `40%` vs `60%`.
  3. Đối với `234` phiên (`468` tin nhắn, `18` trích dẫn) phát sinh trong cửa sổ chẩn đoán `01:22–01:24`, **chờ chỉ thị riêng** (có thể giữ nguyên trên Staging hoặc lập script có điều kiện `WHERE thoi_gian_tao BETWEEN ... AND doi_tuong='SINH_VIEN'` chạy kèm backup nếu bạn muốn dọn).

**ĐÃ HOÀN TẤT PHA 2B-P1a VÀ DỪNG TẠI ĐÂY ĐỂ CHỜ PHÊ DUYỆT RIÊNG.**
