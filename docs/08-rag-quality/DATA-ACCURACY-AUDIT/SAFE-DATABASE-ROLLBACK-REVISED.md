# KẾ HOẠCH SAO LƯU, ĐỐI CHIẾU KHÔI PHỤC CÔ LẬP & ROLLBACK DỮ LIỆU AN TOÀN (REVISED)

**Dự án:** UTT AI Assistant  
**Môi trường mục tiêu:** PostgreSQL Staging `127.0.0.1:5435/utt_ai_assistant_staging` (Backend `127.0.0.1:8001`, Frontend `127.0.0.1:5174`, `BAT_LLM=False`, `FAISS_ACTIVE=False`)  
**Trạng thái thực thi:** **`CHO_PHE_DUYET` — CHƯA THỰC THI BẤT KỲ LỆNH `INSERT / UPDATE / DELETE / pg_restore` NÀO TRÊN CSDL.**

---

## 1. NGUYÊN TẮC CỐT LÕI: TẠI SAO KHÔNG DÙNG `pg_restore --clean` LÀM CƠ CHẾ ROLLBACK TỨC THỜI

> [!CAUTION]
> **Bãi bỏ cách coi `pg_restore --clean` trực tiếp lên CSDL Staging đang chạy là phương án rollback tức thời:**
> 1. **Xung đột khóa kết nối trực tiếp (`DROP` lock contention):** `pg_restore --clean` phát lệnh `DROP TABLE / DROP CONSTRAINT` lên CSDL đang có kết nối từ FastAPI (`8001`) hoặc phiên kiểm thử, dễ treo hoặc lỗi giữa chừng khiến CSDL rơi vào trạng thái mất bảng một phần.
> 2. **Xóa mất dữ liệu hội thoại & nhật ký kiểm toán phát sinh (`tin_nhan`, `phien_hoi_thoai`, `trich_dan_tin_nhan`):** Khôi phục toàn phần đè lên toàn bộ phiên chat, log truy vết lỗi và lịch sử kiểm thử sau thời điểm chụp snapshot.
> 3. **Không tách biệt phạm vi bản ghi được duyệt:** Khi chỉ phê duyệt gắn `21` dòng `hoi_dap_nguon` hoặc cập nhật một tập con `ma_qa` xác định, cơ chế hoàn tác chuẩn phải là **Targeted Record-Level Undo SQL theo đúng danh sách UUID đã chạm tới** (hoàn tất trong `< 50 ms` bên trong 1 giao dịch ACID), còn bản `pg_dump` chỉ đóng vai trò **tầng bảo hiểm thảm họa cuối cùng (Disaster Recovery)** được khôi phục sang CSDL mới rồi trỏ cấu hình sang nếu xảy ra sự cố vật lý.

---

## 2. QUY TRÌNH SNAPSHOT + MÃ BĂM SHA-256 + KHÔI PHỤC THỬ CÔ LẬP TRƯỚC MỌI THAO TÁC GHI

Trước khi chạy bất kỳ đợt làm sạch dữ liệu nào (dù chỉ 1 câu lệnh `INSERT`), bắt buộc hoàn tất 3 bước kiểm định không chạm dữ liệu sống dưới đây:

### 2.1. Chụp Snapshot kép & xuất Before-Image của đúng các UUID mục tiêu (Chỉ đọc — Read-Only)

```powershell
# [CHƯA CHẠY - CHỜ PHÊ DUYỆT]
$pgBin = "C:\Program Files\PostgreSQL\16\bin"
$batchId = "batch_1710_links_" + (Get-Date -Format "yyyyMMdd_HHmmss")
$backupDir = "D:\UTT  CHATBOX\backups\$batchId"
New-Item -ItemType Directory -Force -Path $backupDir | Out-Null

# 1. Sao lưu toàn bộ CSDL ở định dạng nén Custom Format (.dump) dùng cho Disaster Recovery
& "$pgBin\pg_dump.exe" -h 127.0.0.1 -p 5435 -U postgres -Fc `
  -f "$backupDir\utt_staging_full.dump" utt_ai_assistant_staging

# 2. Sao lưu riêng nhóm bảng tri thức (KHÔNG đụng chạm tin_nhan / phien_hoi_thoai)
& "$pgBin\pg_dump.exe" -h 127.0.0.1 -p 5435 -U postgres --data-only --inserts `
  -t kho_hoi_dap -t hoi_dap_nguon -t tai_lieu -t phien_ban_tai_lieu -t doan_tai_lieu -t tep_tai_lieu `
  -f "$backupDir\knowledge_tables_data_only.sql" utt_ai_assistant_staging

# 3. Sinh bảng kê mã băm SHA-256 bất biến (MANIFEST_SHA256.txt)
Get-ChildItem "$backupDir\*" -File | ForEach-Object {
    $hash = (Get-FileHash $_.FullName -Algorithm SHA256).Hash
    "$hash  $($_.Name)  $($_.Length) bytes"
} | Set-Content -Encoding UTF8 "$backupDir\MANIFEST_SHA256.txt"
```

### 2.2. Khôi phục thử trên CSDL nháp cô lập (`utt_staging_restore_verify`) & đối chiếu bất biến

Bản sao lưu chỉ được công nhận hợp lệ sau khi khôi phục thành công vào một CSDL nháp độc lập và khớp 100% số lượng bản ghi:

```powershell
# [CHƯA CHẠY - CHỜ PHÊ DUYỆT]
# 1. Tạo CSDL nháp cô lập hoàn toàn với utt_ai_assistant_staging
& "$pgBin\psql.exe" -h 127.0.0.1 -p 5435 -U postgres -d postgres -v ON_ERROR_STOP=1 `
  -c "DROP DATABASE IF EXISTS utt_staging_restore_verify; CREATE DATABASE utt_staging_restore_verify;"

# 2. Khôi phục thử từ tệp .dump vào CSDL nháp cô lập
& "$pgBin\pg_restore.exe" -h 127.0.0.1 -p 5435 -U postgres -d utt_staging_restore_verify `
  --exit-on-error "$backupDir\utt_staging_full.dump"

# 3. Đối chiếu số đếm bất biến giữa CSDL sống và CSDL khôi phục thử
& "$pgBin\psql.exe" -h 127.0.0.1 -p 5435 -U postgres -d utt_staging_restore_verify -v ON_ERROR_STOP=1 -c "
DO \$\$
DECLARE
    v_qa_total INT; v_qa_active INT; v_qa_hold INT;
    v_links INT; v_docs INT; v_chunks INT; v_files INT;
BEGIN
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_total, v_qa_active, v_qa_hold FROM kho_hoi_dap;
    SELECT COUNT(*) INTO v_links FROM hoi_dap_nguon;
    SELECT COUNT(*) INTO v_docs FROM tai_lieu;
    SELECT COUNT(*) INTO v_chunks FROM doan_tai_lieu;
    SELECT COUNT(*) INTO v_files FROM tep_tai_lieu;

    IF v_qa_total <> 150 OR v_qa_active <> 115 OR v_qa_hold <> 35
       OR v_links <> 136 OR v_docs <> 29 OR v_chunks <> 71 OR v_files <> 0 THEN
        RAISE EXCEPTION 'RESTORE_VERIFY_FAILED: qa=% (%/%), links=%, docs=%, chunks=%, files=%',
            v_qa_total, v_qa_active, v_qa_hold, v_links, v_docs, v_chunks, v_files;
    END IF;
END \$\$;
"

# 4. Dọn dẹp CSDL nháp sau khi xác nhận bản sao lưu nguyên vẹn 100%
& "$pgBin\psql.exe" -h 127.0.0.1 -p 5435 -U postgres -d postgres -v ON_ERROR_STOP=1 `
  -c "DROP DATABASE utt_staging_restore_verify;"
```

---

## 3. SQL GẮN NGUỒN `1710` CÓ ĐIỀU KIỆN TIÊN QUYẾT, IDEMPOTENT & ROLLBACK MỨC BẢN GHI

### 3.1. Phạm vi Pha 1 đã kiểm định nguyên tử (Chi tiết tại `COMPLETE-1710-SOURCE-LINK-PLAN.csv`)

Trong 12 câu `1710/QĐ-ĐHCNGTVT` trên Staging đang thiếu `hoi_dap_nguon`:
- **Đủ điều kiện gắn nguồn ngay khi được duyệt (8 câu = `21` dòng liên kết `hoi_dap_nguon`):** `STT 13` (2 đoạn: Trang 23, 1), `STT 70` (2 đoạn: Trang 24, 1), `STT 83` (3 đoạn: Trang 25, 26, 1), `STT 85` (2 đoạn: Trang 27, 1), `STT 96` (4 đoạn: Trang 15, 21, 16, 1), `STT 140` (2 đoạn: Trang 25, 1), `STT 141` (2 đoạn: Trang 19, 1), `STT 145` (4 đoạn: Trang 14, 13, 15, 1). **Giữ nguyên trạng thái `CHO_RA_SOAT` (không tự động mở kích hoạt khi chưa có lệnh duyệt riêng).**
- **Hoãn gắn nguồn chờ sửa nội dung / nạp thêm văn bản đồng hiệu lực (4 câu = `0` dòng chạy ở Pha 1):**
  - `STT 52` (`e26da540-1606-4030-bde2-1269a3b7f8dc`): Chờ bổ sung QĐ `4696/QĐ-ĐHCNGTVT` (GVCN thông báo cảnh báo học tập về gia đình) và QĐ `2677/QĐ-ĐHCNGTVT`.
  - `STT 74` (`df6b864a-39ba-4df5-8ac2-fced15d42e00`): Chờ duyệt bổ sung chi tiết Điều 20 (Trang 28) và QĐ `4648/QĐ-ĐHCNGTVT`.
  - `STT 80` (`ee49ba6a-302a-4636-97a9-1e5dac2de55e`): Chờ duyệt bổ sung phạm vi `(áp dụng từ khóa 75 trở về sau)` và phân biệt chứng chỉ GDTC của K73–K74 (`4648/QĐ`).
  - **`STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`) — CHẶN CỨNG:** Đáp án trên Staging còn mục (2) dẫn sai `Quy chế 368 (10-14 tín chỉ)` trái QĐ `4648/QĐ-ĐHCNGTVT` (`15-30 tín chỉ`); **tuyệt đối không gắn nguồn và không kích hoạt** trước khi sửa xong văn bản đáp án.

### 3.2. Kịch bản SQL Pha 1 Idempotent kèm Preconditions & Kiểm tra `ROW_COUNT` (CHƯA CHẠY)

```sql
-- [CHƯA THỰC THI - CHỈ CHẠY SAU KHI USER PHÊ DUYỆT TƯỜNG MINH]
BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '15s';

DO $$
DECLARE
    v_tl_1710 CONSTANT UUID := '437e269e-8acc-4cca-8973-aa1cdb9bf4d9';
    v_pb_1710 CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_blocked_stt91 CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';
    v_cnt_chunks_1710 INT;
    v_cnt_hold_before INT;
    v_cnt_hold_after INT;
    v_cnt_msg_before BIGINT;
    v_cnt_msg_after BIGINT;
    v_valid_pairs INT;
    v_inserted INT;
    v_total_target_links INT;
BEGIN
    -- 1. Preconditions: kiểm tra trạng thái gốc CSDL trước khi ghi
    SELECT COUNT(*) INTO v_cnt_msg_before FROM tin_nhan;
    SELECT COUNT(*) INTO v_cnt_hold_before FROM kho_hoi_dap WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT';
    IF v_cnt_hold_before <> 35 THEN
        RAISE EXCEPTION 'ABORT_PRECONDITION: Expected 35 CHO_RA_SOAT rows before execution, found %', v_cnt_hold_before;
    END IF;

    SELECT COUNT(*) INTO v_cnt_chunks_1710
    FROM doan_tai_lieu d
    JOIN phien_ban_tai_lieu pb ON pb.ma_phien_ban = d.phien_ban_id
    WHERE pb.tai_lieu_id = v_tl_1710 AND d.phien_ban_id = v_pb_1710;
    IF v_cnt_chunks_1710 <> 30 THEN
        RAISE EXCEPTION 'ABORT_PRECONDITION: Expected 30 chunks for 1710/QD, found %', v_cnt_chunks_1710;
    END IF;

    -- 2. Định nghĩa bảng ánh xạ 21 cặp (qa_id, doan_id, so_trang, cum_doi_chieu_bat_buoc) đã kiểm định
    CREATE TEMP TABLE tmp_approved_1710_links (
        stt_json INT NOT NULL,
        qa_id UUID NOT NULL,
        doan_id UUID NOT NULL,
        expected_page INT NOT NULL,
        expected_snippet TEXT NOT NULL,
        PRIMARY KEY (qa_id, doan_id)
    ) ON COMMIT DROP;

    INSERT INTO tmp_approved_1710_links (stt_json, qa_id, doan_id, expected_page, expected_snippet) VALUES
        -- STT 13 (Trang 23, 1)
        (13,  'dea7c68a-59cc-402c-b180-36f26edb0257', 'f8f33fb0-2100-4e93-b6c4-40a997e0e7c1', 23, 'tối thiểu 4 đợt'),
        (13,  'dea7c68a-59cc-402c-b180-36f26edb0257', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'từ khóa 75 về sau'),
        -- STT 70 (Trang 24, 1)
        (70,  '3ad10334-d677-4a95-a584-c47db43eaf95', '0f812d74-4a47-43ee-baa6-1cab80729915', 24, 'trong thời hạn 03 tháng'),
        (70,  '3ad10334-d677-4a95-a584-c47db43eaf95', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'từ khóa 75 về sau'),
        -- STT 83 (Trang 25, 26, 1)
        (83,  'a8684a92-f6a6-4738-84dd-a1f173023e1b', 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6', 25, 'chuyển sang học một chương trình'),
        (83,  'a8684a92-f6a6-4738-84dd-a1f173023e1b', 'b27b995a-4637-4919-9946-1df4e7b43fbc', 26, 'trưởng phòng đào tạo'),
        (83,  'a8684a92-f6a6-4738-84dd-a1f173023e1b', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'từ khóa 75 về sau'),
        -- STT 85 (Trang 27, 1)
        (85,  '1bb98959-1553-49a2-a0fb-ce4c36a4d4fe', 'd9ba6cf2-2bc4-4ca6-b331-5aa2d9c05063', 27, 'chương trình thứ hai'),
        (85,  '1bb98959-1553-49a2-a0fb-ce4c36a4d4fe', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'từ khóa 75 về sau'),
        -- STT 96 (Trang 15, 21, 16, 1)
        (96,  'ead23672-c7e4-4078-9924-6c39a6cf382a', '9272a128-bfc7-484b-8fcb-6ccec511e440', 15, '8,0 đến 8,4'),
        (96,  'ead23672-c7e4-4078-9924-6c39a6cf382a', '64d8903f-b526-4e0d-bcd1-fbf56cb71bf6', 21, '3,5'),
        (96,  'ead23672-c7e4-4078-9924-6c39a6cf382a', 'ead8431e-9781-403b-a56f-3347646b9ad9', 16, 'điểm chưa hoàn thiện'),
        (96,  'ead23672-c7e4-4078-9924-6c39a6cf382a', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'từ khóa 75 về sau'),
        -- STT 140 (Trang 25, 1)
        (140, '5db03556-61e1-4eeb-b17d-a4ba2b620733', 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6', 25, 'tối thiểu 01 học kỳ'),
        (140, '5db03556-61e1-4eeb-b17d-a4ba2b620733', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'từ khóa 75 về sau'),
        -- STT 141 (Trang 19, 1)
        (141, '4c2cf9a4-e070-44ad-b7f7-4109df926c25', 'f9c22986-62ed-4320-9307-a7e2b5ae04da', 19, 'học cải thiện'),
        (141, '4c2cf9a4-e070-44ad-b7f7-4109df926c25', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'từ khóa 75 về sau'),
        -- STT 145 (Trang 14, 13, 15, 1)
        (145, '199c133b-47c5-4396-b45b-5909fe80a916', '0fd6dcf6-8f45-4b1c-b818-2be7ba386e04', 14, '0,2'),
        (145, '199c133b-47c5-4396-b45b-5909fe80a916', 'cdf1ae66-7262-4f3f-823f-e83825baa119', 13, '02 điểm thành'),
        (145, '199c133b-47c5-4396-b45b-5909fe80a916', '9272a128-bfc7-484b-8fcb-6ccec511e440', 15, '2,0'),
        (145, '199c133b-47c5-4396-b45b-5909fe80a916', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'từ khóa 75 về sau');

    -- Chốt chặn an toàn: khẳng định STT 91 KHÔNG nằm trong tập chạy
    IF EXISTS (SELECT 1 FROM tmp_approved_1710_links WHERE qa_id = v_blocked_stt91) THEN
        RAISE EXCEPTION 'ABORT_SAFETY: Blocked STT 91 must never be linked before content correction!';
    END IF;

    -- Đối chiếu từng dòng với tai_lieu_id, phien_ban_id, so_trang và nội dung đoạn nguồn thực tế
    SELECT COUNT(*) INTO v_valid_pairs
    FROM tmp_approved_1710_links t
    JOIN kho_hoi_dap k ON k.ma_qa = t.qa_id
    JOIN doan_tai_lieu d ON d.ma_doan = t.doan_id
    JOIN phien_ban_tai_lieu pb ON pb.ma_phien_ban = d.phien_ban_id
    WHERE pb.tai_lieu_id = v_tl_1710
      AND d.phien_ban_id = v_pb_1710
      AND d.so_trang = t.expected_page
      AND regexp_replace(lower(d.noi_dung), '\s+', ' ', 'g') LIKE '%' || lower(t.expected_snippet) || '%';

    IF v_valid_pairs <> 21 THEN
        RAISE EXCEPTION 'ABORT_CONTENT_MISMATCH: Expected 21 verified (qa_id, doan_id) pairs, matched only %', v_valid_pairs;
    END IF;

    -- 3. Thực thi INSERT Idempotent (chạy lại nhiều lần không nhân bản dữ liệu)
    INSERT INTO hoi_dap_nguon (qa_id, doan_id)
    SELECT t.qa_id, t.doan_id
    FROM tmp_approved_1710_links t
    WHERE NOT EXISTS (
        SELECT 1 FROM hoi_dap_nguon h WHERE h.qa_id = t.qa_id AND h.doan_id = t.doan_id
    );
    GET DIAGNOSTICS v_inserted = ROW_COUNT;

    -- 4. Post-conditions: tổng liên kết của đúng 8 câu phải bằng đúng 21, CHO_RA_SOAT giữ nguyên 35, tin_nhan không suy suyển
    SELECT COUNT(*) INTO v_total_target_links
    FROM hoi_dap_nguon h
    WHERE h.qa_id IN (SELECT DISTINCT qa_id FROM tmp_approved_1710_links);

    SELECT COUNT(*) INTO v_cnt_hold_after FROM kho_hoi_dap WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT';
    SELECT COUNT(*) INTO v_cnt_msg_after FROM tin_nhan;

    IF v_total_target_links <> 21 OR v_cnt_hold_after <> 35 OR v_cnt_msg_after <> v_cnt_msg_before THEN
        RAISE EXCEPTION 'ABORT_POSTCONDITION: target_links=%, hold_after=%, msg_before=%, msg_after=%',
            v_total_target_links, v_cnt_hold_after, v_cnt_msg_before, v_cnt_msg_after;
    END IF;

    RAISE NOTICE 'SUCCESS: Inserted % new rows (total verified links for 8 QAs = 21; CHO_RA_SOAT preserved = 35).', v_inserted;
END $$;

COMMIT;
```

### 3.3. Kịch bản Targeted Record-Level Undo SQL (Hoàn tác chính xác 21 dòng trong `< 50 ms`, 0 ảnh hưởng bảng khác)

```sql
-- [CHƯA THỰC THI - DÙNG KHI CẦN ROLLBACK RIÊNG ĐỢT GẮN NGUỒN 1710 MÀ KHÔNG CHẠM BẢNG HỘI THOẠI]
BEGIN;
SET LOCAL lock_timeout = '3s';

DO $$
DECLARE
    v_deleted INT;
    v_links_after INT;
BEGIN
    DELETE FROM hoi_dap_nguon
    WHERE (qa_id, doan_id) IN (
        ('dea7c68a-59cc-402c-b180-36f26edb0257'::uuid, 'f8f33fb0-2100-4e93-b6c4-40a997e0e7c1'::uuid),
        ('dea7c68a-59cc-402c-b180-36f26edb0257'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid),
        ('3ad10334-d677-4a95-a584-c47db43eaf95'::uuid, '0f812d74-4a47-43ee-baa6-1cab80729915'::uuid),
        ('3ad10334-d677-4a95-a584-c47db43eaf95'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid),
        ('a8684a92-f6a6-4738-84dd-a1f173023e1b'::uuid, 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6'::uuid),
        ('a8684a92-f6a6-4738-84dd-a1f173023e1b'::uuid, 'b27b995a-4637-4919-9946-1df4e7b43fbc'::uuid),
        ('a8684a92-f6a6-4738-84dd-a1f173023e1b'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid),
        ('1bb98959-1553-49a2-a0fb-ce4c36a4d4fe'::uuid, 'd9ba6cf2-2bc4-4ca6-b331-5aa2d9c05063'::uuid),
        ('1bb98959-1553-49a2-a0fb-ce4c36a4d4fe'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid),
        ('ead23672-c7e4-4078-9924-6c39a6cf382a'::uuid, '9272a128-bfc7-484b-8fcb-6ccec511e440'::uuid),
        ('ead23672-c7e4-4078-9924-6c39a6cf382a'::uuid, '64d8903f-b526-4e0d-bcd1-fbf56cb71bf6'::uuid),
        ('ead23672-c7e4-4078-9924-6c39a6cf382a'::uuid, 'ead8431e-9781-403b-a56f-3347646b9ad9'::uuid),
        ('ead23672-c7e4-4078-9924-6c39a6cf382a'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid),
        ('5db03556-61e1-4eeb-b17d-a4ba2b620733'::uuid, 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6'::uuid),
        ('5db03556-61e1-4eeb-b17d-a4ba2b620733'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid),
        ('4c2cf9a4-e070-44ad-b7f7-4109df926c25'::uuid, 'f9c22986-62ed-4320-9307-a7e2b5ae04da'::uuid),
        ('4c2cf9a4-e070-44ad-b7f7-4109df926c25'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid),
        ('199c133b-47c5-4396-b45b-5909fe80a916'::uuid, '0fd6dcf6-8f45-4b1c-b818-2be7ba386e04'::uuid),
        ('199c133b-47c5-4396-b45b-5909fe80a916'::uuid, 'cdf1ae66-7262-4f3f-823f-e83825baa119'::uuid),
        ('199c133b-47c5-4396-b45b-5909fe80a916'::uuid, '9272a128-bfc7-484b-8fcb-6ccec511e440'::uuid),
        ('199c133b-47c5-4396-b45b-5909fe80a916'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid)
    );
    GET DIAGNOSTICS v_deleted = ROW_COUNT;

    SELECT COUNT(*) INTO v_links_after FROM hoi_dap_nguon;
    IF v_deleted NOT IN (0, 21) OR v_links_after <> 136 THEN
        RAISE EXCEPTION 'UNDO_ASSERTION_FAILED: deleted=%, total_links_after=%', v_deleted, v_links_after;
    END IF;
END $$;

COMMIT;
```

Đối với các đợt cập nhật nội dung `kho_hoi_dap` ở Pha 2 (sau khi được duyệt từ `VERIFIED-55-APPROVAL-GATE.csv`), trước khi `UPDATE`, kịch bản bắt buộc chụp bảng `audit_before_image_<batch_id>` lưu nguyên trạng `(ma_qa, cau_hoi, cau_tra_loi, trang_thai_hieu_luc, trang_thai_xac_minh, thoi_gian_cap_nhat)` của đúng danh sách `ma_qa` được duyệt để hoàn tác 1-1 theo khóa chính `ma_qa`.

---

## 4. TÁCH BIỆT RÕ ROLLBACK MÃ NGUỒN (CODE ROLLBACK) VÀ ROLLBACK DỮ LIỆU (DATA ROLLBACK)

| Kịch bản sự cố | Phạm vi tác động | Thứ tự thực hiện chuẩn | Tuyệt đối cấm |
|---|---|---|---|
| **Lỗi logic truy xuất / reranker / giao diện sau khi sửa code (Dữ liệu DB chưa thay đổi hoặc dữ liệu mới hoàn toàn đúng)** | Chỉ tầng ứng dụng (`backend/` hoặc `frontend/`) | 1. Khôi phục commit/file code qua `git checkout <commit> -- <files>`<br>2. Khởi động lại Uvicorn `8001` (tự động nạp lại chỉ mục BM25 trong RAM từ PostgreSQL `5435`)<br>3. Chạy `pytest kiem_thu/test_an_toan_du_lieu_runtime_staging.py` | Không chạy bất kỳ lệnh SQL nào lên PostgreSQL `5435`. |
| **Lỗi dữ liệu ở một lô cập nhật DB (ví dụ gắn nhầm `doan_id` hoặc mở nhầm câu Q&A)** | Chỉ các UUID thuộc lô dữ liệu vừa chạy | 1. Chạy `undo_targeted_<batch_id>.sql` trong 1 transaction<br>2. Khởi động lại Uvicorn `8001` (hoặc gọi API đồng bộ lại chỉ mục BM25 trong RAM)<br>3. Kiểm tra lại số đếm bảng và chạy hồi quy | **Không rollback code bảo vệ an toàn** (nếu rollback cả code sẽ làm hở lại lỗi regex `%` hoặc nhả lại chunk sai `368`, `512`, `312`!). |
| **Sự cố phối hợp cả dữ liệu lẫn code của cùng một tính năng mới** | Cả UUID lô dữ liệu mới và nhánh code mới | 1. Chạy `undo_targeted_<batch_id>.sql` trước để đưa DB về trạng thái sạch<br>2. Khôi phục chỉ nhánh code tính năng mới (giữ nguyên các bản vá bảo mật/chặn sai lệch)<br>3. Khởi động lại `8001` và xác nhận qua `pytest` | Không chạy `pg_restore --clean` đè trực tiếp lên CSDL đang mở kết nối. |

---

## 5. ĐIỀU KIỆN DỪNG KHẨN CẤP (HARD ABORT CONDITIONS)

Bất kỳ kịch bản cập nhật dữ liệu nào trong tương lai **BẮT BUỘC DỪNG NGAY LẬP TỨC VÀ `ROLLBACK` TOÀN BỘ GIAO DỊCH** nếu gặp **một trong các dấu hiệu sau**:

1. **Lệch `ROW_COUNT`:** Số dòng được `INSERT` / `UPDATE` / `DELETE` khác với con số định trước trong kế hoạch phê duyệt (ví dụ khác `21` dòng ở Pha 1 gắn nguồn `1710`).
2. **Lệch định danh UUID hoặc phiên bản tài liệu:** Bất kỳ `ma_qa`, `doan_id`, `tai_lieu_id` hoặc `phien_ban_id` nào không tồn tại hoặc không thuộc đúng văn bản đã phê duyệt.
3. **Lệch nội dung đoạn nguồn (`expected_snippet` / `so_trang`):** Nội dung `doan_tai_lieu` tại `doan_id` không chứa đúng mệnh đề/con số quy phạm như biên bản kiểm toán.
4. **Thay đổi trạng thái ngoài phạm vi phê duyệt:** Bất kỳ bản ghi `CHO_RA_SOAT` nào chuyển sang `CON_HIEU_LUC` khi chưa có lệnh duyệt mở riêng, hoặc `STT 91` bị chạm tới khi chưa sửa xong mục `368/QĐ`.
5. **Tác động phụ sang bảng hội thoại hoặc bảng chưa phê duyệt:** Bất kỳ thay đổi số dòng nào trên `phien_hoi_thoai`, `tin_nhan`, `trich_dan_tin_nhan`, `nguoi_dung`, hoặc trên Docker `5433` / Production.
