# BẰNG CHỨNG XÁC MINH TOÀN DIỆN CHỐT CHẶN 5 NHÂN TỐ, SỔ CÁI APPEND-ONLY & DRY-RUN CÔ LẬP (`FINAL-DRYRUN-VERIFICATION.md`)

**Dự án:** UTT AI Assistant  
**Cụm PostgreSQL kiểm chứng:** PostgreSQL 16 cổng `127.0.0.1:5435` (`pg_control_system().system_identifier = 7714358299993459420`, Role: `utt_ung_dung`, `LC_COLLATE = 'C'`, `LC_CTYPE = 'C'`)  
**CSDL Staging thật (`utt_ai_assistant_staging`):** **TUYỆT ĐỐI KHÔNG CHẠM** (`pg_stat_user_tables` delta = `{}`, `audit_ops` tồn tại trên Staging = `False`, `hoi_dap_nguon = 136`, `kho_hoi_dap = 150 (115/35)`, `STT 91` = `CHO_RA_SOAT` với `0` liên kết)  
**CSDL nháp cô lập đã dùng & dọn sạch sau kiểm thử:** `utt_staging_dryrun_20261207`, `utt_wrong_env_sim_20261207`, và cụm độc lập thử nghiệm `pg_wrong_cluster_5439` (`system_identifier = 7716583551679918000`)  
**Bộ 3 kịch bản SQL được kiểm chứng:**
1. `PHASE1-DRYRUN-STRICT-GUARD.sql`
2. `PHASE1-STAGING-STRICT-GUARD.sql` *(kiểm chứng chặn âm tính trên DB nháp — CHƯA CHẠY trên Staging thật)*
3. `PHASE1-APPEND-ONLY-AUDIT-UNDO.sql`

---

## 1. ĐÍNH KÈM NHẬT KÝ SAO LƯU & KHÔI PHỤC CÔ LẬP TRƯỚC ĐÓ (`dryrun_evidence.json` — NGÀY 2026-12-06)

Theo yêu cầu Mục VIII, dưới đây là toàn bộ thông số sao lưu chỉ đọc và khôi phục cô lập từ nhật ký trước đó (`scratch/dryrun_backup_20261206/dryrun_evidence.json`):

| Hạng mục nhật ký trước (`2026-12-06`) | Giá trị thực tế đã ghi nhận |
|---|---|
| **Tệp sao lưu nhị phân đầy đủ (`pg_dump -Fc`)** | `utt_staging_full.dump` — `3,087,509 bytes` — chụp trong `730.21 ms` |
| **Mã băm `SHA-256` (`utt_staging_full.dump`)** | `9a9f954d63f0b2cebff8db3292079470c2a5fa7a6402e3d0692489758d42d05f` |
| **Tệp sao lưu dữ liệu tri thức (`--data-only`)** | `knowledge_tables_data_only.sql` — `297,246 bytes` — chụp trong `261.51 ms` |
| **Mã băm `SHA-256` (`knowledge_tables_data_only.sql`)** | `a71720c33a06ef23c263dcc93e8fa0dcb8866eea3c3b64e67a44b2afa42d0437` |
| **Thời gian `CREATE DATABASE` + `pg_restore --exit-on-error` (đợt 2026-12-06)** | `CREATE`: `813.75 ms` \| `pg_restore`: `1153.11 ms` |
| **Đối chiếu 11 chỉ số bảng (`live_before_counts` vs `restored_counts`)** | `[150, 115, 35, 136, 29, 29, 71, 0, 21970, 10745, 6079]` == `[150, 115, 35, 136, 29, 29, 71, 0, 21970, 10745, 6079]` (**Khớp 11/11**) |
| **Hạn chế đã phát hiện ở bản SQL cũ (`2026-12-06`)** | (1) `CREATE SCHEMA IF NOT EXISTS audit_ops` đặt trước khối `DO $$` kiểm tra tên DB; (2) Dùng chung 1 tệp cho Dry-run & Staging với denylist yếu; (3) Tái sử dụng `batch_id` tĩnh và `DELETE` bảng `audit_ops.phase1_*` khi Apply lại sau Undo. **Cả 3 lỗi gốc rễ này đã được triệt tiêu hoàn toàn ở bộ SQL mới bên dưới.** |

---

## 2. KẾT QUẢ 14 KỊCH BẢN KIỂM THỬ AN TOÀN CSDL MỚI (`2026-12-07` — CHỐT CHẶN 5 NHÂN TỐ & SỔ CÁI APPEND-ONLY)

- **Xác minh lại mã băm bản sao lưu trước khi khôi phục:** `SHA-256 = 9a9f954d63f0b2cebff8db3292079470c2a5fa7a6402e3d0692489758d42d05f` (**Khớp 100%**).
- **Khôi phục cô lập vào `utt_staging_dryrun_20261207`:** `CREATE DATABASE` (`1427.19 ms`) + `pg_restore --exit-on-error` (`1339.56 ms`), khớp `11/11` chỉ số bảng: `[150, 115, 35, 136, 29, 29, 71, 0, 21970, 10745, 6079]`.

| Mã kịch bản | Nội dung kiểm thử khắt khe | Mã thoát `psql` | Wall-Clock (`ms`) | Kết quả & Bằng chứng thực tế |
|---|---|---:|---:|---|
| **S01** | Sai tên DB (`utt_wrong_env_sim_20261207`) trên `PHASE1-DRYRUN-STRICT-GUARD.sql` | `3` (ABORT) | `147.32` | Chặn ngay Bước 0 với `ABORT_STRICT_DB_GUARD [DRYRUN_ONLY]`; **`audit_ops` được tạo = `False` (`0` DDL rò rỉ)**. |
| **S02** | Chạy nhầm kịch bản Staging (`PHASE1-STAGING-STRICT-GUARD.sql`) trên DB nháp | `3` (ABORT) | `84.06` | Chặn ngay Bước 0 với `ABORT_STRICT_DB_GUARD [STAGING_ONLY]`; **`audit_ops` được tạo = `False` (`0` DDL)**. |
| **S03** | Đúng tên DB nháp nhưng thiếu hợp đồng phiên `utt.execution_target` | `3` (ABORT) | `92.14` | Chặn ngay Bước 0 với `ABORT_STRICT_DB_GUARD [MISSING_EXECUTION_CONTRACT]`; **`audit_ops` được tạo = `False`**. |
| **S04a / S04b** | Cụm PostgreSQL thứ 2 độc lập (`initdb` mới, cổng `5439`, `sys_id = 7716583551679918000`) có **cùng tên DB `utt_staging_dryrun_20261207` & cùng user `utt_ung_dung`** | `3 / 3` (ABORT) | `126.47 / 97.2` | **S04a:** Chặn bởi `[WRONG_PORT]`. **S04b (giả lập trùng cả cổng):** Chặn cứng bởi `[WRONG_CLUSTER]` đối chiếu `pg_control_system().system_identifier`! **`0` DDL trên cụm lạ.** |
| **S05** | Apply chuẩn lần 1 (`run_1 = 10000000-...-0001`) gắn 21 liên kết nguồn QĐ `1710` | `0` (PASS) | `235.69` | `hoi_dap_nguon`: `136 -> 157` (`+21` dòng, `21/21` dòng đủ 7 cột `NOT NULL`); `115/35` giữ nguyên; `STT 91` = `0` liên kết; `tin_nhan = 21,970` & `phien_hoi_thoai = 10,745` bất biến. |
| **S06** | Reapply lần 2 (`run_noop = 10000000-...-0002`) kiểm tra Idempotency | `0` (PASS) | `199.81` | `inserted = 0` (`157 -> 157`), không tạo trùng dòng, ghi sự kiện `APPLY_NOOP` mới, **giữ nguyên 100% Before-Image của `run_1`**. |
| **S07** | Cố tình `DELETE / UPDATE / TRUNCATE` các bảng `audit_ops.*` và tái sử dụng `run_1` | Bị chặn 100% | `104.88` | Cả 4 lệnh xóa/sửa/truncate sổ cái bị PostgreSQL Trigger chặn với `IMMUTABLE_AUDIT_VIOLATION`; tái sử dụng `run_id` bị chặn bởi `ABORT_DUPLICATE_RUN_ID`. |
| **S08** | Targeted Undo `run_1` (`PHASE1-APPEND-ONLY-AUDIT-UNDO.sql`) | `0` (PASS) | `156.25` | Xóa chính xác `-21` dòng (`157 -> 136`), ghi nối tiếp sự kiện `UNDO` vào `audit_events`, **giữ nguyên 21 dòng `audit_created_links` và 8 dòng `audit_before_image_qa` của `run_1`**. |
| **S09** | Re-Undo lần 2 kiểm tra Idempotent Undo | `0` (PASS) | `106.61` | `0` dòng bị xóa (`136 -> 136`), ghi nối tiếp sự kiện `UNDO_NOOP`, không phát sinh lỗi giả. |
| **S10** | Chu trình đa đợt: `Apply (run_1) -> Undo -> Apply mới (run_2) -> Undo (run_2)` | `0 / 0` (PASS) | `198.44 / 120.76` | Sổ cái bảo toàn nguyên vẹn **3 `audit_runs`**, **42 `audit_created_links` phân biệt** (`21` của `run_1` + `21` của `run_2`), **24 dòng `audit_before_image_qa`** (`0` dòng lịch sử bị ghi đè hay xóa!). |
| **S11** | Đã có sẵn 1 liên kết cũ (`11111111-...-5555`) trước khi Apply `run_3` (`+20`) rồi Undo `run_3` (`-20`) | `0 / 0` (PASS) | `195.92 / 109.8` | Apply chỉ chèn `20` dòng thiếu (`137 -> 157`); Undo chỉ xóa đúng `20` dòng do `run_3` tạo (`157 -> 137`), **bảo toàn 100% liên kết có trước `11111111-2222-4333-8444-555555555555`**. |
| **S12** | Sai `ma_qa` UUID trong dữ liệu đối chiếu | `3` (ABORT) | `176.02` | Chặn cứng bởi `ABORT_PAIR_VERIFICATION`, rollback toàn bộ giao dịch (`hoi_dap_nguon` giữ nguyên `136`). |
| **S13a / S13b** | Sai nội dung đáp án DB (`8,0 -> 7,8`) hoặc sai câu hỏi gốc trong `kho_hoi_dap` | `3 / 3` (ABORT) | `172.09 / 167.51` | Cả hai trường hợp bị chặn cứng bởi `ABORT_PAIR_VERIFICATION`, rollback sạch về `136` dòng. |
| **S14** | Sai nội dung đoạn nguồn `doan_tai_lieu` (`03 tháng -> 09 tháng`) | `3` (ABORT) | `214.35` | Chặn cứng bởi `ABORT_PAIR_VERIFICATION`, rollback sạch về `136` dòng. |

---

## 3. ĐO THỜI GIAN `EXPLAIN (ANALYZE, BUFFERS)` CỦA TRUY VẤN HOÀN TÁC APPEND-ONLY

```text
Delete on hoi_dap_nguon h  (cost=9.68..16.18 rows=0 width=0) (actual time=0.235..0.236 rows=0 loops=1)
  Buffers: shared hit=47
  ->  Nested Loop Anti Join  (cost=9.68..16.18 rows=2 width=18) (actual time=0.160..0.184 rows=21 loops=1)
        Buffers: shared hit=26
        ->  Hash Join  (cost=9.53..15.12 rows=2 width=28) (actual time=0.148..0.158 rows=21 loops=1)
              Hash Cond: (h.ma_lien_ket = c.ma_lien_ket)
              Buffers: shared hit=5
              ->  Seq Scan on hoi_dap_nguon h  (cost=0.00..5.04 rows=204 width=22) (actual time=0.022..0.041 rows=157 loops=1)
                    Buffers: shared hit=3
              ->  Hash  (cost=9.50..9.50 rows=2 width=22) (actual time=0.048..0.049 rows=21 loops=1)
                    Buckets: 1024  Batches: 1  Memory Usage: 10kB
                    Buffers: shared hit=2
                    ->  Bitmap Heap Scan on audit_created_links c  (cost=4.16..9.50 rows=2 width=22) (actual time=0.034..0.036 rows=21 loops=1)
                          Recheck Cond: (run_id = '10000000-0000-4000-8000-000000000001'::uuid)
                          Heap Blocks: exact=1
                          Buffers: shared hit=2
                          ->  Bitmap Index Scan on audit_created_links_pkey  (cost=0.00..4.16 rows=2 width=0) (actual time=0.028..0.028 rows=21 loops=1)
                                Index Cond: (run_id = '10000000-0000-4000-8000-000000000001'::uuid)
                                Buffers: shared hit=1
        ->  Index Scan using audit_before_image_links_pkey on audit_before_image_links b  (cost=0.15..0.40 rows=1 width=22) (actual time=0.001..0.001 rows=0 loops=21)
              Index Cond: ((run_id = '10000000-0000-4000-8000-000000000001'::uuid) AND (ma_lien_ket = h.ma_lien_ket))
              Buffers: shared hit=21
Planning:
  Buffers: shared hit=270
Planning Time: 3.091 ms
Execution Time: 0.916 ms
```

- **Thời gian thực thi `DELETE` thuần túy trong engine PostgreSQL:** `< 1 ms`.
- **Tổng thời gian giao dịch SQL phía Server (`BEGIN` → kiểm tra Before-Image & Postconditions → ghi `audit_events` → `COMMIT`):** `~18 – 35 ms`.
- **Tổng thời gian đầu-cuối tiến trình `psql.exe` trên Windows (Wall-Clock):** `156.25 ms` (S08), `120.76 ms` (S10b), `109.8 ms` (S11b).

---

## 4. BẰNG CHỨNG BẤT BIẾN 100% TRÊN CSDL STAGING THẬT (`127.0.0.1:5435/utt_ai_assistant_staging`)

Đối chiếu snapshot chỉ đọc (`SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY`) trước và sau toàn bộ 14 kịch bản:

- **Chênh lệch bộ đếm ghi `pg_stat_user_tables` (`n_tup_ins`, `n_tup_upd`, `n_tup_del`, `n_tup_hot_upd`) trên mọi bảng của `utt_ai_assistant_staging`:** **`{}` (`0` thao tác ghi)**.
- **Schema `audit_ops` trên `utt_ai_assistant_staging`:** **`False` (chưa tạo bất kỳ schema/bảng mới nào trên Staging thật)**.
- **11 chỉ số bảng trên `utt_ai_assistant_staging`:** `kho_hoi_dap = 150` (`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`), `hoi_dap_nguon = 136`, `tai_lieu = 29`, `phien_ban_tai_lieu = 29`, `doan_tai_lieu = 71`, `tep_tai_lieu = 0`, `tin_nhan = 21,970`, `phien_hoi_thoai = 10,745`, `trich_dan_tin_nhan = 6,079`.
- **Trạng thái `STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`):** `CHO_RA_SOAT`, `0` liên kết nguồn.
