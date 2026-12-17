# BÁO CÁO ĐÁNH GIÁ SAU SỬA LỖI GỐC RỄ & QUYẾT ĐỊNH SẴN SÀNG PHÊ DUYỆT PHA 1 (`FINAL-ROOT-CAUSE-RELEASE-DECISION.md`)

**Dự án:** UTT AI Assistant  
**Phạm vi kiểm toán & khắc phục:** Toàn bộ 5 nhóm nguyên nhân gốc rễ (`Bug A`, `Bug B`, `Bug C`, `Bug D`, `Bug E`), kiểm thử đa tầng (Unit, Integration, 14 kịch bản DB Safety cô lập, 310 truy vấn RAG phân rã 9 nhãn, Live API `8001` và trình duyệt Google Chrome thật `5174`)  
**Trạng thái ghi dữ liệu lên `127.0.0.1:5435/utt_ai_assistant_staging`:** **`0` thao tác ghi (`pg_stat_user_tables` delta = `{}`), `0` schema/table mới trên Staging thật, `0` thay đổi tệp JSON/CSV dữ liệu gốc — ĐANG DỪNG CHỜ PHÊ DUYỆT CHÍNH THỨC.**

---

## 1. ĐÁNH GIÁ TRỰC DIỆN 6 CÂU HỎI HẬU KIỂM (MỤC VII)

### 1.1. Những lỗi nào đã được khắc phục TẬN GỐC?

1. **Bug A — Nguy cơ chạy nhầm CSDL / rò rỉ DDL lên môi trường sai (`A3 — Zero-DDL-First Multi-Factor Guard`):**
   - **Khắc phục tận gốc tại:** `PHASE1-DRYRUN-STRICT-GUARD.sql`, `PHASE1-STAGING-STRICT-GUARD.sql`, `PHASE1-APPEND-ONLY-AUDIT-UNDO.sql`.
   - **Bản chất khắc phục:** Tách hẳn hai tệp SQL vật lý riêng cho Dry-Run và Staging; đặt khối PL/pgSQL `$strict_db_guard$` ở **dòng thực thi đầu tiên sau `BEGIN` trước mọi lệnh `CREATE SCHEMA` / `CREATE TABLE`**. Kiểm tra đồng thời `current_database()`, `inet_server_port() = 5435`, `pg_control_system().system_identifier = 7714358299993459420`, `current_user = 'utt_ung_dung'`, biến phiên `utt.execution_target`, và (riêng bản Staging) mã vé phê duyệt `utt.approval_ticket` (`>= 12` ký tự).
   - **Bằng chứng thực nghiệm:** Kịch bản `S01..S04` (kể cả dựng một cụm PostgreSQL thứ hai bằng `initdb` mới có trùng tên DB và trùng user `utt_ung_dung`) đều bị chặn ngay Bước 0 với **`0` DDL rò rỉ (`audit_ops` = `False`)**.

2. **Bug B — Ghi đè / xóa mất lịch sử kiểm toán khi chạy lại sau Undo (`B3 — Immutable Append-Only Event-Sourced Audit Ledger`):**
   - **Khắc phục tận gốc tại:** Thiết kế 5 bảng `audit_ops.*` gắn khóa riêng `run_id UUID` cho từng lần chạy + hàm trigger `audit_ops.forbid_audit_mutation()` chặn `BEFORE UPDATE OR DELETE` và `BEFORE TRUNCATE` trên toàn bộ 5 bảng sổ cái + khóa tuần tự hóa `pg_advisory_xact_lock(17102024, 1)`.
   - **Bằng chứng thực nghiệm:** Kịch bản `S07` chứng minh mọi lệnh `DELETE / UPDATE / TRUNCATE` trên `audit_ops.*` đều bị Engine PostgreSQL bác bỏ (`IMMUTABLE_AUDIT_VIOLATION`); kịch bản `S10` chạy chu trình `Apply (run_1) -> Undo -> Apply (run_2) -> Undo (run_2)` bảo toàn nguyên vẹn **100% lịch sử của cả 2 đợt (`42` dòng `audit_created_links` phân biệt, `24` dòng `Before-Image`)**; kịch bản `S11` bảo toàn **100% liên kết có trước batch**.

3. **Bug C — Câu trả lời runtime cắt cụt giữa điều khoản, lệch khoản do mệnh đề phủ định, thiếu đồng điều khoản liên trang hoặc rớt `QA_EXACT` giả (`C3`):**
   - **Khắc phục tận gốc tại mã nguồn Backend:**
     - `bo_kiem_chung_phat_bieu.py`: Phân biệt có dấu `'tháng'` (thời gian) với `'thang'` không dấu (`'4.0 thang 10'`, `'0.0 thang 4'`), chuẩn hóa tương đương dấu thập phân `'.' <-> ','`, gỡ tiêu đề mục giao diện cố định (`1. Trả lời trực tiếp` / `2. Thông tin bổ sung liên quan` / `3. Điều kiện & Ngoại lệ`) khỏi phép tách câu phát biểu, làm sạch 16 lỗi tách âm tiết OCR của PDF `1710`.
     - `dieu_tuyen.py`: Phát đầy đủ tối đa 4 trích dẫn đoạn nguồn xác minh trong `danh_sach_doan_nguon` cho `QA_EXACT` (thay vì chỉ `nguon_list[0]`); hợp nhất nhánh đa ý định (`Multi-Intent`) gọi trực tiếp qua `tao_cau_tra_loi_rag` thay vì cắt thô `noi_dung[:850]` từ đầu trang PDF.
     - `phan_dinh_khoa.py`, `bo_tim_kiem.py`, `bo_reranker.py`, `bo_sinh.py`: Cho phép truy xuất đồng điều khoản tham chiếu chéo (`Điều 15 Khoản 2` Trang 25 <-> `Điều 2 Khoản 5` Trang 3; `Điều 11 Khoản 2` Trang 22 + `Điều 20` Trang 28; `Điều 16 Khoản 1` Trang 25–26 + `Khoản 4` Trang 26; `Điều 7 Khoản 2` Trang 8 + `Điều 10 Khoản 4` Trang 21); phạt `+12.0` điểm nhiễu khi từ khóa `'buộc thôi học'` chỉ nằm trong mệnh đề ngoại lệ phủ định ở `Điều 15`; nâng trần cắt câu đơn khoản lên `1.150` ký tự có ưu tiên ranh giới dấu chấm phẩy `';'` và gọt số trang PDF đứng đầu đoạn.

4. **Bug D — Từ chối nhầm (`FALSE_ABSTAIN`) trên 5 câu diễn đạt lại tự nhiên vốn có căn cứ trong PDF `1710` (`D3`):**
   - **Khắc phục tận gốc tại mã nguồn Backend (KHÔNG hạ ngưỡng kiểm chứng `c_cw_cov >= 0.40`):**
     - Tách riêng hư từ có dấu `'thì'` khỏi danh từ/động từ `'thi'` (thi cử / hoãn thi) tại `bo_tim_kiem.py` và `dieu_tuyen.py`, đồng thời chặn sinh biến thể không dấu `'thi'` từ `'thì'`/`'thí'` (`PARA 76`).
     - Nhận diện cụm động từ quan hệ hai âm tiết (`'ảnh hưởng'`, `'tác động'`, `'liên quan'`, `'phụ thuộc'`) tại `bo_danh_gia_can_cu.py` để không báo OOV giả trên từ đơn `'ảnh'`, trong khi vẫn giữ kiểm tra OOV chặt cho danh từ thật như `'ảnh thẻ'` (`PARA 25`).
     - Tách tên ngành minh họa khỏi mẫu số độ phủ **chỉ khi** câu hỏi hỏi quy chế học vụ chung toàn trường và **không chứa** bất kỳ vị ngữ đặc thù ngành nào như điểm sàn, điểm chuẩn, học phí, chuẩn đầu ra, miễn giảm (`PARA 85`).
     - Bảo toàn `Điều 15 Khoản 4 & Khoản 5` không bị cắt mất trước chốt kiểm tra `hoi_thu_tuc` (`PARA 109` & `PARA 140`).

### 1.2. Những điểm nào mới chỉ giảm triệu chứng hoặc còn giới hạn kiến trúc khi `BAT_LLM = False, FAISS_ACTIVE = False`?

- Trong chế độ bắt buộc hiện tại (`BAT_LLM = False`, `FAISS_ACTIVE = False` — không dùng mô hình ngôn ngữ sinh và không dùng embedding ngữ nghĩa), việc ánh xạ các cách diễn đạt đời thường hoàn toàn khác từ vựng pháp lý (ví dụ: `"văn bằng 2"` -> `"học cùng lúc hai chương trình"`, `"hoãn thi vì bị ốm"` -> `"có lý do chính đáng không tới dự thi được trước giờ thi"`, `"bị đuổi học"` -> `"bị buộc thôi học"`) đang dựa trên **tầng ánh xạ khái niệm quy chế tường minh tất định (Deterministic Regulatory Concept Mapping)**.
- Giải pháp này an toàn tuyệt đối về mặt kiểm chứng (`0` ảo giác số liệu), nhưng nếu người dùng dùng tiếng lóng ngoài từ điển quy chế (khi `FAISS_ACTIVE = False`), hệ thống sẽ nghiêng về từ chối an toàn (`THIEU_CAN_CU`) thay vì đoán mò.

### 1.3. Những trường hợp nào còn phụ thuộc vào tài liệu gốc CHƯA được phê duyệt nạp vào PostgreSQL Staging?

1. **270 / 310 truy vấn đang `Từ chối hợp lệ` (`131/150 ORIG`, `131/150 PARA`, `8/10 RBAC/Khóa`):** Phụ thuộc hoàn toàn vào việc phê duyệt nạp các tệp PDF/HTML chính thức đã tìm thấy trên đĩa vào PostgreSQL ở các pha sau (gồm `QĐ 4648/QĐ-ĐHCNGTVT` cho K73–K74, `QĐ 4030/QĐ` chuẩn đầu ra ngoại ngữ, `QĐ 2754/QĐ` miễn giảm học phí, `QĐ 2678/QĐ` học bổng KKHT, Đề án tuyển sinh `2025` bản chính thức, Thông báo điểm sàn `312/TB`, Quy chế công tác sinh viên & đánh giá điểm rèn luyện, v.v.).
2. **6 / 40 truy vấn được trả lời từ `1710/QĐ-ĐHCNGTVT` nhưng được phân loại trung thực là `Đúng một phần` (KHÔNG gộp vào PASS hoàn toàn):**
   - `ORIG 13` & `PARA 13` (*xét tốt nghiệp mấy đợt và vào tháng nào*): `Điều 14 Khoản 1` QĐ `1710` chứng minh đầy đủ *"tối thiểu 4 đợt"* và hệ thống đã trả lời rõ QĐ `1710` không ấn định tháng cố định; phần lịch tháng cụ thể từng năm thuộc Kế hoạch đào tạo năm học chưa nạp DB.
   - `ORIG 76` & `PARA 76` (*thủ tục xin hoãn thi khi bị ốm*): `Điều 9 Khoản 4c, 4d & 3.4d` QĐ `1710` chứng minh việc báo văn phòng khoa/viện trước giờ thi và điểm chữ `I`; phần biểu mẫu/thời hạn nộp minh chứng chi tiết được chính `Khoản 4d` dẫn chiếu sang *Quy định tổ chức thi kết thúc học phần* chưa nạp DB.
   - `ORIG 80` & `PARA 80` (*hồ sơ xét công nhận tốt nghiệp gồm giấy tờ gì*): `Điều 14 Khoản 2` QĐ `1710` chứng minh điều kiện công nhận tốt nghiệp và đơn gửi Phòng Khảo thí khi xét sớm/muộn; danh mục hồ sơ hành chính chi tiết theo từng đợt chưa nạp thông báo riêng vào DB.
3. **Mọi câu trả lời học vụ hiện tại từ `1710/QĐ-ĐHCNGTVT` đều ghi rõ phạm vi áp dụng từ Khóa 75 về sau (`K75+`);** các truy vấn hỏi riêng `K73` hoặc `K74` tiếp tục được chặn an toàn (`THIEU_CAN_CU`) cho tới khi `QĐ 4648/QĐ-ĐHCNGTVT` được duyệt nạp ở Pha 2.

### 1.4. Quá trình sửa có làm xuất hiện lỗi mới không và đã xử lý thế nào?

- **CÓ phát hiện trong kiểm thử trung gian và ĐÃ TRIỆT TIÊU NGAY TRƯỚC KHI ĐÓNG GÓI:**
  1. Khi nâng độ mịn bộ tách điều khoản trong `bo_sinh.py` từ `>850` xuống `>320` ký tự, bộ kiểm thử hồi quy 310 câu phân rã 9 nhãn đã lập tức phát hiện **3 ca `Trích dẫn sai` mới** trên `PARA 90` (*thưởng tốt nghiệp giỏi*), `PARA 137` (*xếp loại điểm rèn luyện*) và `PARA 142` (*điểm rèn luyện kém ra trường*) do một câu lẻ trên Trang 13 / Trang 16 của QĐ `1710` lọt qua bộ lọc chủ đề. Đã khắc phục tận gốc tại `phan_dinh_khoa.py` và `bo_kiem_chung_phat_bieu.py`, khóa cứng bằng bài test tự động trong `test_boost_root_cause_fixes.py`, và chạy lại đủ 310 câu đạt **`0` `Trích dẫn sai`**.
  2. Khi kiểm thử HTTP thật trên cổng `8001` với câu hỏi đa ý định (`Multi-Intent`), phát hiện nhánh đa ý định cũ trong `dieu_tuyen.py` cắt thô 850 ký tự đầu trang thay vì gọi `tao_cau_tra_loi_rag`. Đã hợp nhất nhánh đa ý định qua `tao_cau_tra_loi_rag`, bổ sung test tự động và xác minh lại cả trên API `8001` lẫn trình duyệt Chrome `5174`.

### 1.5. Rủi ro còn lại là gì?

- **Rủi ro dữ liệu tồn đọng trong bảng `kho_hoi_dap` trên Staging thật (do chưa được phép UPDATE dữ liệu):**
  - Bản ghi `STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`) trong DB vẫn chứa nội dung cũ sai (`14 tín chỉ / 368/QĐ`), nhưng đang bị khóa an toàn ở `CHO_RA_SOAT` với `0` liên kết nguồn (tuyệt đối không phát ra ở `QA_EXACT`/`QA_FUZZY`, trong khi nhánh BM25 hiện đã trả lời trực tiếp chính xác theo QĐ `1710` Trang `8` & `21`).
  - Trong 8 Q&A thuộc gói gắn 21 liên kết nguồn Pha 1 (`STT 13, 70, 83, 85, 96, 140, 141, 145`), cả 8 câu vẫn giữ nguyên trạng thái `CHO_RA_SOAT` (Pha 1 chỉ gắn liên kết `hoi_dap_nguon`, **không** kích hoạt `CON_HIEU_LUC`). Lưu ý minh bạch từ đợt đối soát trước: nội dung văn bản `cau_tra_loi` đang lưu sẵn trong DB của `STT 83` có 1 chi tiết cần tinh chỉnh ở Pha 3 (khi nào duyệt mở `CON_HIEU_LUC` ở Pha 3 mới cập nhật văn bản đáp án).

### 1.6. Các điều kiện bắt buộc trước khi phê duyệt ghi Pha 1 vào PostgreSQL Staging thật (`5435`)

1. Người phê duyệt xác nhận đồng ý thực thi riêng tệp [`PHASE1-STAGING-STRICT-GUARD.sql`](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) (chỉ `INSERT` 21 dòng liên kết `1710/QĐ-ĐHCNGTVT` vào `public.hoi_dap_nguon` cho 8 Q&A, giữ nguyên `115 CON_HIEU_LUC / 35 CHO_RA_SOAT`, giữ `STT 91` = `0` liên kết).
2. Chụp bản sao lưu `pg_dump -Fc` tươi ngay sát thời điểm chạy trên `127.0.0.1:5435/utt_ai_assistant_staging` và kiểm tra mã băm `SHA-256`.
3. Truyền tường minh đủ hai biến hợp đồng phiên khi gọi `psql`:
   - `SET utt.execution_target = 'STAGING_5435_APPROVED';`
   - `SET utt.approval_ticket = '<MA_PHIEU_PHE_DUYET_CHINH_THUC_>=12_KY_TU>';`
4. Sẵn sàng tệp hoàn tác tức thời [`PHASE1-APPEND-ONLY-AUDIT-UNDO.sql`](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-APPEND-ONLY-AUDIT-UNDO.sql) (thời gian hoàn tác thực tế đã đo: `~18–35 ms` phía engine SQL / `~110–195 ms` đầu-cuối qua `psql.exe`, bảo toàn 100% lịch sử `audit_ops`).

---

## 2. TRẢ LỜI TỔNG KẾT CHỐT PHIÊN (MỤC X)

1. **Những lỗi đã sửa tận gốc:**
   - **Bug A:** Chốt chặn 5–6 nhân tố `0-DDL-First` (tách riêng tệp Dry-Run vs Staging, khóa `current_database()`, `inet_server_port() = 5435`, `pg_control_system().system_identifier = 7714358299993459420`, `current_user`, hợp đồng phiên và vé phê duyệt trước mọi DDL/DML).
   - **Bug B:** Sổ cái kiểm toán `audit_ops` dạng Append-Only bất biến theo `run_id` riêng kèm PostgreSQL Trigger cấm `UPDATE / DELETE / TRUNCATE` lịch sử; Undo chỉ xóa liên kết do `run_id` tạo ra và ghi sự kiện `UNDO` nối tiếp.
   - **Bug C:** Khắc phục toàn bộ 6 ca trả lời thiếu/cắt cụt/lệch khoản (`STT 25, 71, 74, 83, 91, 109`), hợp nhất nhánh `Multi-Intent` qua bộ sinh có kiểm chứng và phát đủ đa trích dẫn cho `QA_EXACT`.
   - **Bug D:** Khôi phục toàn bộ 5/5 câu diễn đạt lại tự nhiên bị từ chối nhầm (`PARA STT 25, 76, 85, 109, 140`) bằng xử lý gốc rễ ngôn ngữ/ngữ cảnh mà **không hạ bất kỳ ngưỡng kiểm chứng nào**, đồng thời chặn triệt để 3 ca trích dẫn sai (`PARA 90, 137, 142`).
2. **Những lỗi/giới hạn vẫn còn (thuộc phạm vi dữ liệu chưa duyệt nạp):**
   - `270 / 310` câu tiếp tục `Từ chối hợp lệ` và `6 / 310` câu ở mức `Đúng một phần` (`ORIG/PARA STT 13, 76, 80`) do các văn bản gốc ngoài `1710/QĐ-ĐHCNGTVT` (`4648/QĐ`, `4030/QĐ`, `2754/QĐ`, `2678/QĐ`, `312/TB`, *Quy định tổ chức thi*, *Kế hoạch xét tốt nghiệp năm học*) chưa được phép nạp vào PostgreSQL Staging.
3. **Bằng chứng kiểm thử nằm tại đâu:**
   - Phân tích gốc rễ & phản biện `>= 3` phương án/lỗi: [`ROOT-CAUSE-ANALYSIS-AND-ALTERNATIVES.md`](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/ROOT-CAUSE-ANALYSIS-AND-ALTERNATIVES.md)
   - Kiến trúc giải pháp được chọn: [`SELECTED-SOLUTION-ARCHITECTURE.md`](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/SELECTED-SOLUTION-ARCHITECTURE.md)
   - Chi tiết sửa code, Unified Diff & lệnh Rollback: [`CODE-CHANGES-AND-DIFF.md`](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/CODE-CHANGES-AND-DIFF.md)
   - Bộ 3 kịch bản SQL an toàn: [`PHASE1-STAGING-STRICT-GUARD.sql`](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql), [`PHASE1-DRYRUN-STRICT-GUARD.sql`](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-DRYRUN-STRICT-GUARD.sql), [`PHASE1-APPEND-ONLY-AUDIT-UNDO.sql`](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-APPEND-ONLY-AUDIT-UNDO.sql)
   - Bằng chứng 14 kịch bản DB Safety cô lập + nhật ký sao lưu trước đó: [`FINAL-DRYRUN-VERIFICATION.md`](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/FINAL-DRYRUN-VERIFICATION.md)
   - Đối chiếu kết quả kiểm thử Trước – Sau toàn diện: [`TEST-RESULTS-BEFORE-AFTER.csv`](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/TEST-RESULTS-BEFORE-AFTER.csv)
   - Kết quả hồi quy từng câu trên đủ 310 truy vấn (9 nhãn): [`RAG-REGRESSION-310-RESULTS.csv`](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/RAG-REGRESSION-310-RESULTS.csv)
4. **Kết luận sẵn sàng phê duyệt Pha 1:**
   - **ĐÃ ĐỦ ĐIỀU KIỆN KỸ THUẬT VÀ AN TOÀN ĐỂ XEM XÉT PHÊ DUYỆT GHI GÓI PHA 1 (`21` liên kết `hoi_dap_nguon` của `1710/QĐ-ĐHCNGTVT`) VÀO POSTGRESQL STAGING (`127.0.0.1:5435/utt_ai_assistant_staging`).**
   - Hệ thống **ĐANG DỪNG TUYỆT ĐỐI** theo đúng nguyên tắc Mục IX & Mục X, chờ lệnh phê duyệt tường minh từ Bạn.
