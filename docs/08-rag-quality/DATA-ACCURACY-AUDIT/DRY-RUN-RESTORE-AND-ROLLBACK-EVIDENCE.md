# BẰNG CHỨNG CHẠY THỬ SAO LƯU, KHÔI PHỤC CÔ LẬP & ĐO THỜI GIAN ROLLBACK THỰC TẾ

**Dự án:** UTT AI Assistant  
**Cụm PostgreSQL kiểm thử:** PostgreSQL 16 cổng `127.0.0.1:5435` (Role superuser thực tế: `utt_ung_dung`; `LC_COLLATE = 'C'`, `LC_CTYPE = 'C'`)  
**CSDL Staging thật (KHÔNG CHẠM):** `utt_ai_assistant_staging` (`0` lệnh ghi — xác minh bằng `pg_stat_user_tables` trước & sau)  
**CSDL nháp khôi phục cô lập (đã dọn sạch sau kiểm thử):** `utt_staging_dryrun_20261206`  
**Hai kịch bản SQL đã kiểm chứng:** `PHASE1-SQL-SCHEMA-VERIFIED.sql` & `PHASE1-TARGETED-UNDO-VERIFIED.sql`

---

## 1. CÁC PHÁT HIỆN SCHEMA & MÔI TRƯỜNG THỰC TẾ ĐÃ SỬA TRƯỚC KHI CHẠY THỬ

Kiểm tra trực tiếp catalog hệ thống (`information_schema.columns`, `pg_constraint`, `pg_indexes`, `pg_trigger`, `pg_roles`, `pg_database`) trên cổng `5435` đã phát hiện và khắc phục triệt để **5 điểm lệch thực tế** so với bản nháp trước:

1. **Cột khóa chính `ma_lien_ket` của `public.hoi_dap_nguon` là `uuid NOT NULL` và KHÔNG CÓ `DEFAULT` (`column_default IS NULL`):**
   - Schema thực tế gồm 7 cột:
     - `ma_lien_ket uuid NOT NULL` (`PRIMARY KEY (ma_lien_ket)`)
     - `qa_id uuid NOT NULL` (`REFERENCES kho_hoi_dap(ma_qa) ON DELETE CASCADE`)
     - `tai_lieu_id uuid NULL` (`REFERENCES tai_lieu(ma_tai_lieu) ON DELETE SET NULL`)
     - `phien_ban_id uuid NULL` (`REFERENCES phien_ban_tai_lieu(ma_phien_ban) ON DELETE SET NULL`)
     - `doan_id uuid NULL` (`REFERENCES doan_tai_lieu(ma_doan) ON DELETE SET NULL`)
     - `so_hieu_van_ban character varying NULL`
     - `ten_van_ban character varying NULL`
   - Không có `UNIQUE (qa_id, doan_id)` và có `0` user trigger trên cả `hoi_dap_nguon` lẫn `kho_hoi_dap`.
   - **Khắc phục trong `PHASE1-SQL-SCHEMA-VERIFIED.sql`:** Cấp đầy đủ cả **7 trường** (theo đúng chuẩn 5 dòng `1710/QĐ-ĐHCNGTVT` hiện hữu trong DB) với `ma_lien_ket` UUIDv5 tất định cho từng cặp `(batch_id, qa_id, doan_id)`, kết hợp `LOCK TABLE public.hoi_dap_nguon IN SHARE ROW EXCLUSIVE MODE` để triệt tiêu race condition khi chưa có `UNIQUE (qa_id, doan_id)`.
2. **Role đăng nhập thực tế trên cổng `5435` là `utt_ung_dung` (`rolsuper = true, rolcreatedb = true`), KHÔNG tồn tại role `postgres`:**
   - Mọi lệnh `pg_dump`, `pg_restore`, `psql` đã chuẩn hóa sang `-U utt_ung_dung`.
3. **Collation thực tế của CSDL là `LC_COLLATE = 'C'`, `LC_CTYPE = 'C'`:**
   - Trên PostgreSQL Windows với `LC_CTYPE = 'C'`, hàm `lower('Trưởng phòng Đào tạo ĐKT')` trả về `'trưởng phòng Đào tạo Đkt'` (không hạ chữ hoa tiếng Việt có dấu `'Đ'` xuống `'đ'`).
   - **Khắc phục:** Toàn bộ điều kiện `expected_q_snippet`, `expected_a_snippet`, `expected_chunk_snippet` trong `PHASE1-SQL-SCHEMA-VERIFIED.sql` đã đối chiếu chuẩn xác hoa–thường Unicode tiếng Việt thực tế trong DB.
4. **Sửa liên kết đoạn nguồn tại `STT 96` (`ead23672-c7e4-4078-9924-6c39a6cf382a`):**
   - Đáp án DB của `STT 96` dẫn *Điều 9 Khoản 3.4* và *Điều 10 Khoản 2*, không nhắc tới điểm chữ `I, X, R` hay điểm thưởng Olympic ở Trang 16 (`ead8431e-9781-403b-a56f-3347646b9ad9`). Đã thay liên kết Trang 16 thừa bằng **Trang 20 (`f37ce6ea-5764-446e-abb2-8e75e06c7263`)** — nơi chứa câu dẫn nhập *“Điều 10... 2. Để tính điểm trung bình chung, điểm chữ của học phần được quy đổi về điểm số như dưới đây:”* ngay trước bảng quy đổi hệ 4 ở Trang 21 (`64d8903f-b526-4e0d-bcd1-fbf56cb71bf6`). Tổng số liên kết của 8 câu giữ đúng **21 dòng**, 100% chứng minh trực tiếp phát biểu trong câu trả lời.
5. **Tách riêng hoàn toàn `CREATE DATABASE` và `DROP DATABASE` có chốt chặn an toàn:**
   - Hai tệp `PHASE1-SQL-SCHEMA-VERIFIED.sql` và `PHASE1-TARGETED-UNDO-VERIFIED.sql` chỉ chứa giao dịch dữ liệu (`BEGIN ... COMMIT`), tuyệt đối không nhúng `CREATE DATABASE` hay `DROP DATABASE`. Vòng đời tạo/xóa CSDL nháp được chạy bằng các bước độc lập có kiểm tra regex `^utt_staging_dryrun_[0-9]{8}(_[0-9]{6})?$`, danh sách cấm (`utt_ai_assistant_staging`, `postgres`, `template0`, `template1`) và kiểm tra `pg_stat_activity = 0`.

---

## 2. BẰNG CHỨNG SAO LƯU CHỈ ĐỌC & MÃ BĂM SHA-256

Thực thi `pg_dump.exe` chỉ đọc từ `utt_ai_assistant_staging` ra thư mục nháp kiểm thử:

| Tệp sao lưu | Dung lượng (bytes) | Thời gian chụp | Mã băm `SHA-256` |
|---|---:|---:|---|
| `utt_staging_full.dump` (`-Fc`) | `3,087,509` | `730.21 ms` | `9a9f954d63f0b2cebff8db3292079470c2a5fa7a6402e3d0692489758d42d05f` |
| `knowledge_tables_data_only.sql` | `297,246` | `261.51 ms` | `a71720c33a06ef23c263dcc93e8fa0dcb8866eea3c3b64e67a44b2afa42d0437` |

---

## 3. BẰNG CHỨNG KHÔI PHỤC CÔ LẬP TRÊN `utt_staging_dryrun_20261206`

- **Bước độc lập A (`CREATE DATABASE`):** Kiểm tra `utt_staging_dryrun_20261206` chưa tồn tại → thực thi `CREATE DATABASE` hoàn tất trong **`813.75 ms`**.
- **Bước độc lập B (`pg_restore --exit-on-error`):** Khôi phục toàn bộ `utt_staging_full.dump` vào `utt_staging_dryrun_20261206` hoàn tất trong **`1,153.11 ms`**.
- **Đối chiếu 11 chỉ số bảng giữa `utt_ai_assistant_staging` và `utt_staging_dryrun_20261206` ngay sau khôi phục:**
  - `kho_hoi_dap = 150` (`115 CON_HIEU_LUC` / `35 CHO_RA_SOAT`)
  - `hoi_dap_nguon = 136`
  - `tai_lieu = 29` | `phien_ban_tai_lieu = 29` | `doan_tai_lieu = 71` | `tep_tai_lieu = 0`
  - `tin_nhan = 21,970` | `phien_hoi_thoai = 10,745` | `trich_dan_tin_nhan = 6,079`  
  → **Khớp 100% (`11/11` chỉ số).**

---

## 4. KẾT QUẢ 3 KỊCH BẢN KIỂM THỬ APPLY, IDEMPOTENCY, BẢO TOÀN LIÊN KẾT CŨ & ROLLBACK

### 4.1. Bảng đo thời gian thực tế (KHÔNG giả định lý thuyết `< 50 ms`)

> [!IMPORTANT]
> Đo thực nghiệm cho thấy cần phân biệt rõ **3 mốc thời gian khác nhau**:
> 1. **Thời gian thực thi lệnh `DELETE` thuần túy trong PostgreSQL (`EXPLAIN ANALYZE`):** `0.711 ms` (Planning: `1.135 ms`).
> 2. **Tổng thời gian giao dịch phía PostgreSQL Server (`\timing` từ `BEGIN` → `DO $$` kiểm tra Before-Image & Postconditions → `COMMIT`):** `31.850 ms – 32.566 ms`.
> 3. **Tổng thời gian đầu-cuối khi gọi tiến trình `psql.exe` qua TCP trên Windows (Client Wall-Clock):** **`113.63 ms – 210.42 ms`**.  
> Vì vậy, tài liệu vận hành **không cam kết rollback tổng thể dưới `50 ms`**, mà ghi nhận trung thực khoảng **`~32 ms` phía engine SQL** và **`~115–215 ms` đầu-cuối qua `psql.exe`**.

| Kịch bản chạy trên `utt_staging_dryrun_20261206` | Mã thoát | Số dòng thay đổi | Server SQL `\timing` (`DO` + `COMMIT`) | Tổng Wall-Clock `psql.exe` | Kết quả kiểm chứng |
|---|---:|---|---:|---:|---|
| **Kịch bản 1a — Apply lần 1 (`PHASE1-SQL-SCHEMA-VERIFIED.sql`)** | `0` | `+21` (`136 → 157`) | `86.649 ms` (`DO: 73.285 ms`, `COMMIT: 13.364 ms` + tạo bảng `audit_ops`: `43.36 ms`) | `204.16 ms` | Đủ 21/21 dòng có đủ 7 cột `NOT NULL`; `CHO_RA_SOAT = 35` giữ nguyên; `STT 91` = `0` liên kết; `tin_nhan` = `21,970` không đổi. |
| **Kịch bản 1b — Apply lần 2 (Kiểm tra Idempotent)** | `0` | `+0` (`157 → 157`) | `86.452 ms` (`DO: 73.771 ms`, `COMMIT: 12.681 ms`) | `165.46 ms` | `inserted = 0`, không sinh dòng trùng, **không ghi đè Before-Image gốc**. |
| **Kịch bản 1c — Targeted Undo lần 1 (`PHASE1-TARGETED-UNDO-VERIFIED.sql`)** | `0` | `-21` (`157 → 136`) | **`32.116 ms`** (`DO: 31.161 ms`, `COMMIT: 0.955 ms`) | **`210.42 ms`** | Xóa chính xác 21 `ma_lien_ket` do batch tạo, trả `hoi_dap_nguon` về đúng `136`. |
| **Kịch bản 1d — Targeted Undo lần 2 (Kiểm tra Idempotent Undo)** | `0` | `0` (`136 → 136`) | `22.007 ms` (`DO: 21.860 ms`, `COMMIT: 0.147 ms`) | `96.98 ms` | Nhận diện `status = 'UNDONE'`, `0` dòng bị xóa, không báo lỗi giả. |
| **Kịch bản 2a — Apply khi đã có sẵn 1 liên kết cũ trước batch** | `0` | `+20` (`137 → 157`) | `98.341 ms` (`DO: 84.019 ms`, `COMMIT: 14.322 ms`) | `173.52 ms` | Chụp dòng cũ `11111111-2222-4333-8444-555555555555` vào `phase1_before_image_links`, chỉ chèn 20 dòng còn thiếu. |
| **Kịch bản 2b — Undo bảo toàn liên kết có trước batch** | `0` | `-20` (`157 → 137`) | **`31.206 ms`** (`DO: 30.386 ms`, `COMMIT: 0.820 ms`) | **`113.63 ms`** | `deleted = 20`, **`preserved = 1`** — dòng liên kết có trước batch còn nguyên vẹn 100% (`total = 137`). |
| **Kịch bản 3 — Tự động khóa / Rollback khi câu hỏi không nhất quán** | `3` (Expected Abort) | `0` (`136 → 136`) | `82.006 ms` (tự động Rollback) | `166.50 ms` | Khi giả lập sửa lệch câu hỏi `STT 13` trên DB nháp, SQL lập tức ném `ABORT_PAIR_VERIFICATION: Expected 21 verified pairs, matched only 19` và rollback toàn bộ (`hoi_dap_nguon = 136`). |

### 4.2. Kế hoạch thực thi `EXPLAIN (ANALYZE, BUFFERS, TIMING)` của câu lệnh `DELETE` hoàn tác

```text
Delete on hoi_dap_nguon h  (cost=8.32..14.38 rows=0 width=0) (actual time=0.198..0.200 rows=0 loops=1)
  Buffers: shared hit=68
  ->  Nested Loop Anti Join  (cost=8.32..14.38 rows=1 width=18) (actual time=0.098..0.145 rows=21 loops=1)
        Buffers: shared hit=47
        ->  Hash Join  (cost=8.17..13.76 rows=1 width=28) (actual time=0.089..0.101 rows=21 loops=1)
              Hash Cond: (h.ma_lien_ket = c.ma_lien_ket)
              ->  Seq Scan on hoi_dap_nguon h  (actual time=0.011..0.033 rows=157 loops=1)
              ->  Hash  (actual time=0.032..0.032 rows=21 loops=1)
                    ->  Index Scan using phase1_created_links_pkey on phase1_created_links c  (actual time=0.014..0.022 rows=21 loops=1)
                          Index Cond: ((batch_id)::text = 'PHASE1_1710_LINKS_V2'::text)
                          Filter: (undone_at IS NULL)
        ->  Index Scan using phase1_before_image_links_pkey on phase1_before_image_links b  (actual time=0.001..0.001 rows=0 loops=21)
              Index Cond: (((batch_id)::text = 'PHASE1_1710_LINKS_V2'::text) AND (ma_lien_ket = h.ma_lien_ket))
Planning Time: 1.135 ms
Execution Time: 0.711 ms
```

---

## 5. BẰNG CHỨNG DỌN DẸP CSDL NHÁP & KHÔNG CHẠM CSDL STAGING THẬT

1. **Bước độc lập C (`DROP DATABASE` có chốt chặn):**
   - Kiểm tra điều kiện tên khớp `^utt_staging_dryrun_[0-9]{8}(_[0-9]{6})?$`, không thuộc danh sách bảo vệ và `pg_stat_activity` = `0` phiên hoạt động (`109.13 ms`), sau đó chạy `DROP DATABASE utt_staging_dryrun_20261206;` hoàn tất trong **`414.07 ms`**.
2. **Đối chiếu bộ đếm ghi mức engine (`pg_stat_user_tables`) trên CSDL Staging thật `utt_ai_assistant_staging` trước và sau toàn bộ quá trình thử nghiệm:**
   - Số lượng bản ghi trước và sau: `(150, 115, 35, 136, 29, 29, 71, 0, 21970, 10745, 6079)` → **Giống hệt 100%**.
   - Độ lệch bộ đếm tuple ghi `(n_tup_ins, n_tup_upd, n_tup_del, n_tup_hot_upd)` trên toàn bộ các bảng của `utt_ai_assistant_staging`: **`{}` (Bằng `0` tuyệt đối trên mọi bảng).**
