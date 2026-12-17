# CỔNG PHÊ DUYỆT KỸ THUẬT PHÁT HÀNH CUỐI CÙNG — PHA 1 (`FINAL PHASE 1 RELEASE GATE`)

- **Dự án:** UTT AI Assistant
- **Đợt rà soát:** Final Release Engineering Review (Mục 1 -> Mục 5)
- **Ngày chốt báo cáo:** `2026-12-08`
- **Môi trường đích được đánh giá:** PostgreSQL 16 Staging `127.0.0.1:5435/utt_ai_assistant_staging` (`system_identifier = 7714358299993459420`) — **được giữ nguyên trạng 100% (`0` DML, `0` DDL, `0` thay đổi role/quyền trong suốt đợt rà soát)**.

---

## 1. QUYẾT ĐỊNH CỔNG PHÁT HÀNH (`RELEASE GATE VERDICT`)

| Hạng mục quyết định | Trạng thái phán quyết | Lý do kỹ thuật & Điều kiện mở khóa |
| :--- | :---: | :--- |
| **Thực thi ngay lập tức SQL lên Staging `5435` ở cấu hình hiện tại (chưa tách role)** | **`NO-GO` (CHẶN CỨNG)** | Trên `127.0.0.1:5435` hiện tại, tài khoản duy nhất `utt_ung_dung` vẫn giữ cờ `rolsuper = TRUE`, schema bất biến `audit_ops` chưa được DBA khởi tạo, và chưa có bản phê duyệt ký ngoại tuyến của Người phê duyệt. Chính bản thân `PHASE1-STAGING-STRICT-GUARD.sql` (V3) sẽ dừng ngay ở cổng kiểm định số 5 (`ABORT_PRIVILEGE_VIOLATION [EXECUTOR_IS_SUPERUSER]`). |
| **Thực thi Pha 1 sau khi DBA áp dụng tách 4 role + Người phê duyệt ký Manifest RSA-2048** | **`CONDITIONAL GO` (ĐỦ ĐIỀU KIỆN KỸ THUẬT CÓ KIỂM SOÁT)** | Mọi lỗ hổng kỹ thuật chặn cổng ở 3 trụ cột (tự tham chiếu `SCRIPT_SHA256` trong chứng chỉ, tương thích FastAPI dưới `utt_app_runtime`, và `7/7` lỗi `HELD_OUT_UNSEEN` của RAG BM25) đã được xử lý tận gốc và kiểm chứng thực nghiệm thành công trên cụm PostgreSQL 16 cô lập (`5438`) với **`0` Sai sự thật, `0` Sai phạm vi khóa/năm, `0` Trích dẫn không chứng minh đáp án trên `370/370` truy vấn**. |

---

## 2. TỔNG HỢP BẰNG CHỨNG KIỂM CHỨNG CỦA 5 TỆP BÀN GIAO

| STT | Tệp bàn giao | Phạm vi kiểm chứng | Kết quả thực nghiệm cốt lõi |
| :-: | :--- | :--- | :--- |
| **1** | `SIGNED-SQL-ARTIFACT-INTEGRITY-REVIEW.md` | Kiểm tra mã Apply V2 & Undo V1, chứng minh giới hạn PG 16, nâng cấp lên PEM RSA-2048 chuẩn X.509 + Zero-TOCTOU `stdin` Runner + `audit_ops.approved_releases` | **`8/8 PASS` (`S1-00..S1-07`)**: Sửa đúng `1 byte` sau khi ký (cả ở dòng chú thích lẫn thân SQL) bị chặn trước khi mở kết nối `psql` (`0` ghi DB); Apply V3 giữ nguyên bất biến **`150` Q&A (`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`, `0` dòng thay đổi trạng thái hay nội dung)**, chỉ gắn `136 -> 157` (`+21`) liên kết nguồn, `STT 91` giữ `CHO_RA_SOAT` với `0` liên kết, và Undo V2 khôi phục khớp tuyệt đối `100%`. |
| **2** | `FOUR-ROLE-FASTAPI-COMPATIBILITY.csv` | Đối chiếu quyền SQL thực tế & chạy FastAPI `TestClient` dưới `utt_app_runtime` sau khi khóa `utt_ung_dung` (`NOSUPERUSER NOLOGIN`) | **`39/39` phép thử hoàn tất**: `31/31` luồng runtime (Lifespan, Auth, Chat, Trích dẫn FK RI trigger, Tìm kiếm, Đánh giá phản hồi, toàn bộ 13 route Live Support HTTP/WS + `LISTEN/pg_notify` `MULTI_WORKER_PG_ACTIVE`, Admin Read/Sync RAM) đạt `PASS`; `8/8` endpoint Admin CMS ghi tri thức bị chặn tất định bởi PostgreSQL ACL (`SQLSTATE 42501`). |
| **3** | `CLAUSE-LEVEL-BM25-EXPERIMENT.md` | Phân tích nguyên nhân gốc + phản biện `>= 3` phương án cho từng lỗi trong 7 ca `UNSEEN`, thực nghiệm `TRANG` vs `DIEU` vs `DIEU_KHOAN_LIEN_TRANG` | **`18/18` `pytest` PASS**; tách `30` trang QĐ `1710` thành **`105` đơn vị Điều/Khoản/Mục** trong RAM (khâu nối **`21` điều khoản liên trang**, trung vị `560` ký tự); giải quyết **`7/7` lỗi `UNSEEN_08, 10, 11, 13, 14, 16, 17` -> `Đúng đủ`** mà không hạ bất kỳ ngưỡng kiểm chứng nào. |
| **4** | `HELD-OUT-REGRESSION-BEFORE-AFTER.csv` | Đối chiếu độc lập từng dòng theo đáp án chuẩn PDF gốc trên **`370` truy vấn** (`335` Baseline Before/After + `35` câu mới đóng băng code) theo đúng 8 nhãn bắt buộc | **`335` Baseline:** `Đúng đủ` tăng `39 -> 46` (`+7`), `Đúng một phần = 12`, `Từ chối hợp lệ = 277/277`, `0` lỗi. **`35` Câu mới đóng băng code (`SHA-256 = 19818776...`):** `R@1 = 0,7778` (`+3,71%` so với `TRANG`), giảm `52,7%` trang trích dẫn dư so với `DIEU` (`2,21` vs `4,67`), `10 Đúng đủ`, `6 Đúng một phần`, `8/8 Từ chối hợp lệ`, `3 Sai điều khoản`, `8 Từ chối nhầm`, **`0` Sai sự thật, `0` Sai phạm vi khóa/năm, `0` Trích dẫn không chứng minh đáp án**. |
| **5** | `FINAL-PHASE1-RELEASE-GATE.md` | Tổng hợp phán quyết phát hành, Runbook chuyển đổi 4 Role không gián đoạn FastAPI, danh sách rủi ro tồn đọng & quy trình thực thi có chữ ký | Đóng gói đầy đủ quy trình Cutover -> Verify -> Connection Rollback -> Superuser Lockdown cho DBA, Người phê duyệt và Người triển khai. |

---

## 3. RUNBOOK CHUYỂN ĐỔI AN TOÀN TỪ `utt_ung_dung` (`SUPERUSER`) SANG 4 ROLE ĐẶC QUYỀN TỐI THIỂU (KHÔNG LÀM HỎNG FASTAPI)

### 3.1. Kiến trúc 4 Role đích và Ranh giới Đặc quyền

| Role PostgreSQL | Quyền đăng nhập & Cờ hệ thống | Phạm vi quyền trên `public` | Phạm vi quyền trên `audit_ops` | Chủ thể sử dụng |
| :--- | :--- | :--- | :--- | :--- |
| **`utt_audit_owner`** | `NOLOGIN`, `NOSUPERUSER` (chỉ DBA `SET ROLE` khi khởi tạo/ghim release) | Không cấp quyền ghi nghiệp vụ | Chủ sở hữu toàn bộ 7 bảng sổ cái bất biến (`ENABLE ALWAYS TRIGGER`) | DBA độc lập (đăng ký khóa công khai & bản duyệt `approved_releases`) |
| **`utt_approver`** | Ngoại tuyến (giữ khóa bí mật PEM RSA-2048 ngoài máy chủ DB/App) | `0` kết nối trực tiếp vào DB | Xác thực qua chữ ký RSA-2048 chuẩn X.509/PEM trên `.manifest.json` | Lãnh đạo / Hội đồng Phê duyệt dữ liệu |
| **`utt_migrator`** | `LOGIN`, `NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS` | Chỉ **`SELECT`-only** trên `kho_hoi_dap` (**`0` `INSERT/UPDATE/DELETE/TRUNCATE`**); chỉ `SELECT, INSERT, DELETE` trên `hoi_dap_nguon` (bị khóa cứng bởi `ENABLE ALWAYS TRIGGER` + `CONSTRAINT TRIGGER` chỉ cho phép đúng giao dịch đã đăng ký trong `audit_ops.approved_releases`); `SELECT` trên bảng tra cứu nguồn | `SELECT`-only trên `approval_public_keys` & `approved_releases`; chỉ `SELECT, INSERT` (cấm `UPDATE/DELETE/TRUNCATE`, bị khóa bởi trigger giao dịch đã duyệt) trên 6 bảng nhật ký `audit_*` / `consumed_approvals` | Trình chạy triển khai `chay_artifact_sql_da_ky.py` trong cửa sổ bảo trì |
| **`utt_app_runtime`** | `LOGIN`, `NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS` | **`SELECT`-only** trên toàn bộ 19 bảng tri thức (`tai_lieu`, `phien_ban_tai_lieu`, `doan_tai_lieu`, `kho_hoi_dap`, `hoi_dap_nguon`, `nguoi_dung`, `vai_tro`...); `SELECT, INSERT, UPDATE` trên các bảng giao dịch hội thoại/phản hồi/Live Chat + `LISTEN/pg_notify` | **`0` quyền (`REVOKE ALL ON SCHEMA audit_ops`)** | Tiến trình runtime FastAPI (`URL_CSDL`) phục vụ người dùng 24/7 |

### 3.2. Xử lý 8 Endpoint Admin CMS bị chặn ghi (`SQLSTATE 42501`) và 3 lưu ý kỹ thuật trong FastAPI

Thực nghiệm trên CSDL cô lập xác nhận khi FastAPI kết nối bằng `utt_app_runtime`, toàn bộ `31/31` chức năng người dùng cuối, đăng nhập, hỏi đáp RAG, trích dẫn, đánh giá phản hồi và Live Support (HTTP + WebSocket + `LISTEN/pg_notify` đa worker) hoạt động trơn tru 100%, trong khi **8 endpoint ghi tri thức Admin CMS** (`POST /tai-lieu`, `POST /tai-lieu/tai-len`, `PUT /tai-lieu/{id}`, `PATCH /tai-lieu/phien-ban/{id}/hieu-luc`, `POST /quan-tri/hoi-dap`, `PUT /quan-tri/hoi-dap/{id}`, `DELETE /quan-tri/hoi-dap/{id}`, `POST /quan-tri/hoi-dap/{id}/bien-the`) bị chặn cứng ở tầng PostgreSQL ACL (`42501`) và trả mã bảo trì có kiểm soát (`HTTP 503`) trước khi ghi đĩa. Khi chuyển đổi Pha 1, bắt buộc áp dụng các biện pháp kiểm soát vận hành sau:

1. **Chế độ Đóng băng Ghi CMS trong Pha 1 (Read-Only Knowledge Freeze):**
   - Trong Pha 1, mọi cập nhật đối với `kho_hoi_dap` và `hoi_dap_nguon` **bắt buộc đi qua Artifact SQL đã ký RSA-2048 dưới `utt_migrator`**, tuyệt đối không cấp lại quyền ghi bảng tri thức cho `utt_app_runtime`.
   - Quản trị viên không thực hiện thao tác tải lên/sửa/xóa tài liệu hoặc Q&A trên giao diện Admin CMS trong thời gian Pha 1 đang đóng băng kho tri thức.
2. **Ba điểm kỹ thuật cần lưu ý khi thiết kế Role CMS riêng ở Pha 2 (nếu mở lại Admin CMS):**
   - `POST /api/v1/tai-lieu/tai-len` ghi tệp vật lý vào thư mục `du_lieu/` trên đĩa **trước khi** gọi `db.add(tai_lieu)` / `db.flush()`; nếu DB từ chối quyền `42501`, cần dọn tệp tạm hoặc kiểm tra cờ bảo trì trước khi ghi đĩa để tránh sinh tệp mồ côi.
   - `DELETE /api/v1/quan-tri/hoi-dap/{ma_qa}` kích hoạt cơ chế `cascade="all, delete-orphan"` phía client của SQLAlchemy nên phát sinh lệnh `DELETE` trực tiếp lên 5 bảng con (`bien_the_cau_hoi`, `hoi_dap_nguon`, `hoi_dap_doi_tuong`, `hoi_dap_chu_de`, `lich_su_cap_nhat_hoi_dap`), không chỉ dựa vào `ON DELETE CASCADE` của PostgreSQL.
   - `PUT /api/v1/tai-lieu/{ma_tai_lieu}` cần quyền `DELETE` + `INSERT` trên hai bảng liên kết `tai_lieu_doi_tuong` và `tai_lieu_chu_de`; `PATCH /api/v1/tai-lieu/phien-ban/{id}/hieu-luc` cần thêm quyền `UPDATE` trên `kho_hoi_dap` và `INSERT` trên `lich_su_cap_nhat_hoi_dap` khi hạ hiệu lực văn bản.

### 3.3. Quy trình Chuyển đổi 6 Bước (`Cutover`), Quay lui Kết nối (`Connection Rollback < 60s`) và Khóa Tài khoản `utt_ung_dung` (`Superuser Lockdown`)

1. **Bước 1 — Kiểm tra Bootstrap Superuser trước khi can thiệp (DBA):**
   - Chạy truy vấn chỉ đọc kiểm tra `oid` của `utt_ung_dung`:
     `SELECT rolname, oid, rolsuper, rolcanlogin FROM pg_roles WHERE rolname IN ('postgres', 'utt_ung_dung');`
   - *Lưu ý quan trọng từ thực nghiệm PG 16:* Nếu cụm PostgreSQL ban đầu được `initdb -U utt_ung_dung` (`oid = 10` — bootstrap superuser) và chưa có role `postgres` riêng, PostgreSQL không cho phép bỏ cờ `SUPERUSER` khỏi `oid = 10` (`DETAIL: The bootstrap user must have the SUPERUSER attribute`). Khi đó DBA phải tạo trước một tài khoản quản trị khẩn cấp độc lập (`CREATE ROLE utt_dba_breakglass SUPERUSER CREATEDB CREATEROLE LOGIN PASSWORD '...'`) rồi mới khóa đăng nhập `utt_ung_dung` ở Bước 6 (`ALTER ROLE utt_ung_dung NOLOGIN` + chặn `reject` trong `pg_hba.conf`). Nếu `postgres` đã là `oid = 10`, DBA hạ thẳng cả `NOSUPERUSER` lẫn `NOLOGIN` trên `utt_ung_dung`.
2. **Bước 2 — Sao lưu toàn phần & Khởi tạo 4 Role + Sổ cái `audit_ops` (DBA):**
   - Chụp bản sao lưu `pg_dump -Fc` của `utt_ai_assistant_staging` và kiểm tra `pg_restore --list`.
   - DBA chạy kịch bản phân quyền 4 role + tạo 7 bảng `audit_ops` (`ENABLE ALWAYS TRIGGER`), đặt mật khẩu mạnh lưu trong trình quản lý bí mật cho `utt_app_runtime` và `utt_migrator`. (Lúc này FastAPI hiện hữu vẫn chưa bị ngắt kết nối).
3. **Bước 3 — Chuyển kết nối FastAPI sang `utt_app_runtime` (Rolling Cutover):**
   - Cập nhật biến môi trường `URL_CSDL` của dịch vụ FastAPI sang tài khoản `utt_app_runtime` (giữ nguyên `BAT_LLM=False`, `FAISS_ACTIVE=False`, `CHE_DO_CHIA_DOAN_BO_NHO=DIEU_KHOAN_LIEN_TRANG`).
   - Khởi động lại tiến trình FastAPI và xác minh ngay 3 chỉ báo sức khỏe:
     - `GET /` và `GET /api/v1/he-thong/trang-thai-vector` trả HTTP `200`;
     - `GET /api/v1/ho-tro-truc-tuyen/trang-thai-he-thong` báo `pg_listener_san_sang = true` (`MULTI_WORKER_PG_ACTIVE`);
     - Gửi 1 truy vấn hỏi đáp RAG thử nghiệm trả `DA_TRA_LOI` kèm trích dẫn QĐ `1710/QĐ-ĐHCNGTVT` và `SELECT usename, count(*) FROM pg_stat_activity WHERE datname='utt_ai_assistant_staging' GROUP BY 1` chỉ còn `utt_app_runtime`.
4. **Bước 4 — Phương án Quay lui Kết nối Khẩn cấp (`Connection Rollback < 60 giây` nếu phát sinh sự cố ở Bước 3):**
   - Vì trong giai đoạn chuyển tiếp Bước 3 -> Bước 5 tài khoản `utt_ung_dung` chưa bị xóa và schema bảng `public` không hề thay đổi, nếu bất kỳ chỉ báo sức khỏe nào ở Bước 3 thất bại:
     1. Khôi phục `URL_CSDL` của FastAPI về chuỗi kết nối trước cutover và khởi động lại dịch vụ (`< 30 giây`);
     2. Thu hồi phiên kết nối treo của `utt_app_runtime` bằng `SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE usename = 'utt_app_runtime';`;
     3. Giữ nguyên schema `audit_ops` để chẩn đoán mà không làm mất dữ liệu hội thoại hay lịch sử kiểm toán.
5. **Bước 5 — Thực thi Pha 1 qua Artifact SQL đã ký chuẩn PEM RSA-2048 (Approver -> DBA -> Migrator):**
   - **Người phê duyệt (ngoại tuyến):** Kiểm tra nội dung `PHASE1-STAGING-STRICT-GUARD.sql` (V3) và chạy lệnh `python backend/cong_cu/chay_artifact_sql_da_ky.py sign ...` bằng khóa bí mật RSA-2048 cá nhân để sinh `PHASE1-STAGING-STRICT-GUARD.manifest.json` + `.manifest.sig` + câu lệnh đăng ký `dba_registration_sql` (tương thích kiểm tra độc lập bằng `openssl dgst -sha256 -verify`).
   - **DBA:** Xác minh chữ ký ngoại tuyến, sau đó dưới quyền `utt_audit_owner` ghi bản ghi phát hành vào `audit_ops.approved_releases`.
   - **Người triển khai (`utt_migrator`):** Chạy `python backend/cong_cu/chay_artifact_sql_da_ky.py verify-and-run ...` — trình chạy đọc tệp `.sql` đúng **1 lần duy nhất vào RAM**, kiểm tra chữ ký RSA-2048 + SHA-256 trước khi gọi `psql` qua `stdin` (Zero-TOCTOU), và khối PL/pgSQL trong DB đối chiếu chéo với `audit_ops.approved_releases` + khóa chống phát lại `consumed_approvals`.
   - Sau khi commit (**giữ nguyên bất biến `150` Q&A: `115 CON_HIEU_LUC / 35 CHO_RA_SOAT`**, `157 hoi_dap_nguon`, `STT 91 = CHO_RA_SOAT` với `0` liên kết), gọi `POST /api/v1/chi-muc/dong-bo` để làm mới chỉ mục RAM. (Nếu cần hoàn tác, Người phê duyệt ký bản `PHASE1_UNDO` gắn đúng `target_run_id` và thực thi `STRICT-RUN-ID-UNDO.sql` V2 theo đúng quy trình 3 bên tương tự).
6. **Bước 6 — Khóa vĩnh viễn đặc quyền đăng nhập của tài khoản cũ `utt_ung_dung` (`Legacy Superuser Lockdown`):**
   - Sau khi xác nhận không còn kết nối nào dùng `utt_ung_dung` (`SELECT count(*) FROM pg_stat_activity WHERE usename = 'utt_ung_dung'` = `0`):
     1. Thêm dòng chặn tường minh đầu tệp `pg_hba.conf`: `host all utt_ung_dung 0.0.0.0/0 reject` và `host all utt_ung_dung ::/0 reject`, chạy `SELECT pg_reload_conf();`.
     2. Khóa tài khoản: `ALTER ROLE utt_ung_dung NOLOGIN CONNECTION LIMIT 0;` (kèm `NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS` nếu `utt_ung_dung` không phải bootstrap `oid = 10`).
     3. Xác minh đăng nhập bằng `utt_ung_dung` bị từ chối ngay ở tầng xác thực PostgreSQL, đảm bảo cả ứng dụng lẫn người vận hành không thể lách qua `utt_ung_dung` để vô hiệu hóa trigger bất biến của `audit_ops`.

---

## 4. CÁC RỦI RO TỒN ĐỌNG & GIỚI HẠN KỸ THUẬT ĐƯỢC BÁO CÁO TRUNG THỰC

1. **Độ phủ kho văn bản chính thức trong PostgreSQL Staging hiện mới có `1/29` văn bản có PDF gốc được xác minh toàn văn (`1710/QĐ-ĐHCNGTVT`):**
   - `28` bản ghi `tai_lieu` còn lại là tóm tắt thử nghiệm chưa đính kèm tệp gốc (`tep_tai_lieu = 0`) và đang được cách ly an toàn. Do đó **`277/335` câu baseline** (và `8/35` câu mới thuộc khóa `K71/K73/K74`, hệ từ xa, học phí, học bổng KKHT, chuẩn đầu ra ngoại ngữ/tin học, KTX, phúc khảo, nội bộ `102/QC`, tài khoản `108/TB`) bắt buộc trả `THIEU_CAN_CU` (`Từ chối hợp lệ`) cho tới khi Pha 2 phê duyệt nạp PDF chính thức của từng văn bản tương ứng.
2. **Giới hạn thực tế của chế độ Lexical-Only (`BAT_LLM=False, FAISS_ACTIVE=False`) trên tập `35` câu mới chưa từng tinh chỉnh:**
   - Mặc dù đạt **`0` Sai sự thật, `0` Sai phạm vi khóa/năm, `0` Trích dẫn không chứng minh đáp án**, tập `35` câu mới đóng băng code vẫn ghi nhận **`8/35` ca `Từ chối nhầm`** (chủ yếu do luật loại trừ từ khóa `"trúng tuyển"` và `"miễn giảm"` trong `phan_dinh_khoa.py` chặn lây sang `Điều 20.5`, `Điều 21.2`, `Điều 22.2a` của QĐ `1710`, và hậu kiểm khắt khe trên 2 câu nhiều ý `NEW_HELD_05, 07`), **`3/35` ca `Sai điều khoản`** (`NEW_HELD_02` hỏi trần đánh giá trực tuyến `50%` bị Template `#2` công thức điểm bắt trước; `NEW_HELD_26` hỏi `Điều 18.5` bị Template `#16` bắt trước; `NEW_HELD_15` hỏi `ĐKT < 2,0` trích sang `F < 4,0`), và **`6/35` ca `Đúng một phần`** trên câu ghép nhiều điều khoản xa nhau. Mọi ca này đều được giữ nguyên trung thực trong `HELD-OUT-REGRESSION-BEFORE-AFTER.csv` để xử lý có kiểm soát ở đợt tiếp theo mà không ép code theo bộ test.
3. **Ranh giới bảo mật cấp hệ điều hành máy chủ (Host/OS Boundary):**
   - Trình chạy `chay_artifact_sql_da_ky.py` bảo đảm tính toàn vẹn mật mã và Zero-TOCTOU khi Người triển khai chạy qua cổng triển khai chuẩn với tài khoản hệ điều hành tách biệt khỏi quyền `root`/DBA PostgreSQL. Nếu một cá nhân vừa nắm quyền quản trị hệ điều hành máy chủ PostgreSQL (`Administrator`/`postgres` OS user) vừa tự sửa mã nguồn trình chạy và tự ghi vào `audit_ops.approved_releases`, mọi kiểm soát phần mềm trên một máy đơn đều bị vượt quyền — do đó trên môi trường thật bắt buộc tách riêng tài khoản OS/CI chạy `utt_migrator` khỏi DBA giữ `utt_audit_owner` và Người phê duyệt giữ khóa bí mật RSA-2048 ngoại tuyến.
