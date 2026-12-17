# PHA 2C-D6-3B — BÁO CÁO VÁ GUARD `G12–G14`, ĐÓNG GÓI ARTIFACT `D6-3` & KIỂM THỬ 3 CHẶNG TRÊN CỤM CÔ LẬP `5438`

- **Giai đoạn:** `PHA 2C-D6-3B` *(Ghi DB thử nghiệm 100% trên PostgreSQL cô lập `127.0.0.1:5438`; Staging `127.0.0.1:5435` và `D:\UTT  CHATBOX\du_lieu\` 100% READ-ONLY / bất biến)*
- **Ngày thực hiện:** `17/12/2026`
- **Trạng thái tổng thể:** **`READY_FOR_D6_3C_APPROVAL`** *(3/3 chặng `5438` PASS; **`100/100`** pytest PASS ở Pre-Apply, Post-Apply, Post-Undo và Staging `5435`; **`25/25`** scope & **`17/20 + 5/5`** benchmark PASS ở cả 3 chặng; Targeted Undo đạt **100% SHA-256 parity**; `0` DDL/DML lên `5435`; `0` tệp PDF mới trong `du_lieu/`; không dùng khóa RSA thật; không restart Backend `8001` / Frontend `5174`)*
- **Cụm cô lập thử nghiệm:** `127.0.0.1:5438` (`system_identifier = 7719108662472740996`), thư mục tệp vật lý mô phỏng riêng `C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\p2cd6_3b\sim_du_lieu\du_lieu\` (6 PDF: `1710`, `4030`, `2754`, `238`, `6868`, `6500`).
- **Khóa ký thử nghiệm:** `UTT-TEST-5438-D6-3` *(tạo và chỉ đăng ký trên `5438`, không chạm khóa RSA thật `UTT-OWNER-RSA2048-2026`)*.

---

## 1. Bước 1 — Vá Runtime Guard `G12–G14` & Cập nhật Kiểm thử

### 1.1. Tóm tắt Guard `G12–G14`
- **G12 (Tách CĐR Ngoại ngữ `6500` / CNTT `6868` ↔ Tuyển sinh đầu vào):** Trong [phan_dinh_khoa.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py), chặn `6500`/`6868`/`1892` cả ở nhánh tuyển sinh chung (`L792`) lẫn nhánh `7f` (`L896`) khi câu hỏi hỏi về xét tuyển, tuyển sinh, cộng điểm, đầu vào đại học.
- **G13 (Chặn chéo & Ngoại lệ phạm vi):** Chặn `6500`/`6868` đối với câu hỏi Placement Test / kiểm tra tiếng Anh đầu vào (`a0792008`), lưu học sinh nước ngoài (Điều 1 Khoản 3 QĐ `6500`), cán bộ/giảng viên, sau đại học, điểm F, học bổng/MGHP (`4030`/`2754`/`238`), và chuyên cần/cấm thi (`L1092` — đồng thời bịt luôn rò rỉ `4030` trên câu K73 chuyên cần); chặn ngược lại `1710`/`4030`/`2754`/`238` khỏi câu hỏi chuẩn đầu ra CNTT/Ngoại ngữ.
- **G14 (Chặn mốc sai `1892` & Cập nhật định tuyến):** Trong [bo_kiem_chung_phat_bieu.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py), chặn phát biểu khẳng định `"1892/qd"`, `"2 bai thi word"`, `"700/1000"`; bổ sung `6868|6500` vào regex số hiệu tại [bo_danh_gia_can_cu.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py#L848) và cập nhật nhận diện `1892|6868|6500` trong [bo_tim_kiem.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_tim_kiem.py) & [bo_reranker.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_reranker.py).

### 1.2. Cập nhật Kiểm thử (`Q4=4A`)
- [conftest.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/conftest.py): Thêm stage `P2C_D6_3_6868_6500` (`total=150, active=124, hold=26, links=213, d3_status="CON_HIEU_LUC"`).
- [test_an_toan_du_lieu_runtime_staging.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_an_toan_du_lieu_runtime_staging.py) & [test_pha2c_d4_db_only_source_verification.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d4_db_only_source_verification.py): Cập nhật có điều kiện `_co_6868_6500_vat_ly` tại dòng 88 và chuyển `q_other_doc` sang câu hỏi KTX (`215/QD` vẫn thiếu PDF).
- [test_pha2c_d6_3_6868_6500_guard.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d6_3_6868_6500_guard.py): Thêm **4 test mới** (nâng tổng bộ test lên **`100`** bài) phủ `G12–G14`, `91c5966c`, `ae8f45ae`, `SC-24`, `a0792008` (`Placement Test`), IELTS tuyển sinh 2025 và lưu học sinh nước ngoài.

---

## 2. Bước 2 — Khóa SHA-256 Toàn bộ Tệp Runtime, Test & 4 Artifact `D6-3`

*(Bản sao pre-patch được lưu tại `scratch\p2cd6_3b\prepatch\`.)*

| Tệp | Kích thước (bytes) | SHA-256 |
|---|---:|---|
| [phan_dinh_khoa.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py) | `71,654` | `3f9e738060d6c9ab5fe3e116e19fdde7cca65f357e710ec9a37e6006625cfe92` |
| [bo_kiem_chung_phat_bieu.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py) | `25,465` | `388813fed32a0e442500baca925299bfd318684dea249543ed697a68c80388dd` |
| [bo_danh_gia_can_cu.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py) | `72,295` | `b941d0b1f07a5eaa5817a9ba1fbdad6a9ff5d4011a5f3c61ccb61378e206c6de` |
| [bo_tim_kiem.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_tim_kiem.py) | `20,561` | `2d694ba413590db742cb33e0cec525e902b8a04d453329e84e95dece84a6011b` |
| [bo_reranker.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_reranker.py) | `18,273` | `3be11b81b649e9c8c1b7f6ef3f0fd065acd56777ccb3f4ede2b865d3f776d892` |
| [conftest.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/conftest.py) | `8,868` | `8ba01f707f86d8f6418e8c5b04ead5b4c6d074c2aac4ccf87d6c65ab15d23074` |
| [test_an_toan_du_lieu_runtime_staging.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_an_toan_du_lieu_runtime_staging.py) | `12,990` | `304d13803f38fbeea5ec513364d36a4e72f3a9c63b103cc839dddc011a8d3268` |
| [test_pha2c_d4_db_only_source_verification.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d4_db_only_source_verification.py) | `14,701` | `d4e8ce917d2a95b7ffb59b4a7a4917fefa28bb296f30c037a15f9a1eef337c2c` |
| [test_pha2c_d6_3_6868_6500_guard.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d6_3_6868_6500_guard.py) | `6,245` | `cfde9c60768596216feb7b3c7e4b43f00ec5d1bdbcaf903d3298fd2629437632` |
| [chay_artifact_sql_p2c_d6_3.py](file:///D:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_p2c_d6_3.py) | `12,794` | `93aeae88a13e3eda6f1f8fe580b9d0d2e4c116655ac1c820e4fe52bf3027e8fd` |
| [PHASE2C-DBA-D6-3-GATE.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-DBA-D6-3-GATE.sql) | `36,116` | `8c53941891d79f8b06ac41e70c26b7da634bf4c8e9db34dfd3ed3cb2002f2cdd` |
| [PHASE2C-D6-3-6868-6500-APPLY-DRAFT.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D6-3-6868-6500-APPLY-DRAFT.sql) | `63,684` | `d392f9b573974d4f0f2d49f3daa43cf6b426daa5de51a9c2ceccddb1857eeaf2` |
| [PHASE2C-D6-3-6868-6500-TARGETED-UNDO-DRAFT.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D6-3-6868-6500-TARGETED-UNDO-DRAFT.sql) | `5,168` | `f6e087fde20c55b84b1ef96e7dedd801af8a8f1a90874393581562286739aa23` |

- **UUIDv5 cố định (`6868/QĐ-ĐHCNGTVT`):** `tai_lieu = d562c6be-a1d9-5f56-a1c4-9ee386c5b41d`, `phien_ban = e9631005-8585-58a6-80c0-775ff9d69efc`, `tep = 3f8a7901-8b09-56e2-8131-59b6c852bed8`.
- **UUIDv5 cố định (`6500/QĐ-ĐHCNGTVT`):** `tai_lieu = d90c061c-f85c-50c1-a630-dc39d617ac76`, `phien_ban = 4281d763-6817-5907-893b-a6e3608b9144`, `tep = f32741e8-0a7a-5860-ab51-5eafe86fddd1`.
- **Contract SHA-256:** `QA3_SCOPE_SHA256 = 415ea2ad44f1e121116d903062109426c0af97a10516fe7c014e4d124f98d9d0` | `OLD_1892_LINKS3_SHA256 = 9190cf87a8b691dbd1178fe48c7940cfac06e2ded52703342f12445b84d3468a` | `PAIRS8_SHA256 = a1c9ae2c4625826dc8186664e8cf567dae9a633fe9ad9cc45286992da0015564` | `DEL_LINKS8_SHA256 = 4d50d8756fefbf76a830df13f3a4669a8eae88746256b59b07d8094492e83ba0`.

---

## 3. Bước 3 — Kết quả Kiểm thử 3 Chặng trên Cụm Cô lập `5438`

| Chặng (`5438`) | CSDL & Trigger / RBAC | Pytest (`100` bài) | Scope & Benchmark |
|---|---|---|---|
| **1. Pre-Apply** | Snapshot: `qa_sha=ae5e9095eb74ffb5`, `lk_sha=e1baff538039baca` | **`100 passed in 77.85s`** (`P2C_D5D3_2754_238`) | `BM25=142` \| **`25/25`** scope \| **`17/20 + 5/5`** |
| **2. Post-Apply** | `GATE_D6_3_5438_EXIT=0`; 1-byte tamper bị chặn (`ABORT_RUNNER_SQL_TAMPER_DETECTED`); `APPLY` COMMIT (`run_id=6cf2fcea-a25e-4280-9f19-d03a0b3258ab`); `qa=(150, 124, 26)`, `tl=34`, `tep=6`, `hdn=213`, `rem1892=0`, `rem512=0`; `3/3` RBAC/trigger âm tính bị chặn | **`100 passed in 80.43s`** (`P2C_D6_3_6868_6500`) | `BM25=174` \| **`25/25`** scope (`SC-24=DA_TRA_LOI`) \| **`17/20 + 5/5`** |
| **3. Post-Undo** | `UNDO` COMMIT; `qa=(150, 125, 25)`, `tl=32`, `tep=4`, `hdn=208`; **`100% SHA-256 parity`** (`qa_sha=ae5e9095eb74ffb5`, `lk_sha=e1baff538039baca`) | **`100 passed in 77.16s`** (`P2C_D5D3_2754_238`) | `BM25=142` \| **`25/25`** scope \| **`17/20 + 5/5`** |

---

## 4. Bước 4 — Hậu kiểm Bất biến & Hồi quy trên Staging `5435`

- **DB Staging `5435` (`READ ONLY`):** `sysid=7714358299993459420`, `qa=(150, 125, 25)`, `tl=32`, `tep=4`, `hdn=208`, `rem512=0`, `STT 52=('CHO_RA_SOAT', 2)`, `STT 91=('CHO_RA_SOAT', 0)`, `du_lieu/*.pdf` đúng **4** tệp, `conv_before == conv_after == (10988, 22484, 6111)` (**`0`** dòng phát sinh).
- **Pytest trên Staging `5435` (`P2C_D5D3_2754_238`, Savepoint Rollback):** **`100 passed in 77.25s`** | `BM25=142` | **`25/25`** scope | **`17/20 + 5/5`** benchmark.
- **Dịch vụ giữ nguyên PID & HTTP `200`:** PostgreSQL `5435` (`67432`), Backend `8001` (`18184`, `/` & `/openapi.json` = `200`), Frontend `5174` (`44312`, `200`).
