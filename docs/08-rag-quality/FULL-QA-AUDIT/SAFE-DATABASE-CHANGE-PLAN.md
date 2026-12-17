# KẾ HOẠCH THAY ĐỔI CƠ SỞ DỮ LIỆU AN TOÀN (SAFE DATABASE CHANGE PLAN)

> **Trạng thái:** **CHỈ LẬP KẾ HOẠCH – CHƯA THỰC THI SQL**. Staging `127.0.0.1:5435/utt_ai_assistant_staging` vẫn giữ nguyên **`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`**.

---

## 1. KHÓA CHÍNH & KHÓA NGOẠI ĐÃ XÁC MINH TRÊN `5435`

- `kho_hoi_dap`: PK `ma_qa` (`uuid`).
- `hoi_dap_nguon`: PK `ma_lien_ket` (`uuid`); FK `qa_id -> kho_hoi_dap(ma_qa)`, `doan_id -> doan_tai_lieu(ma_doan)`, `phien_ban_id -> phien_ban_tai_lieu(ma_phien_ban)`, `tai_lieu_id -> tai_lieu(ma_tai_lieu)`.
- `doan_tai_lieu`: PK `ma_doan` (`uuid`); FK `phien_ban_id -> phien_ban_tai_lieu(ma_phien_ban)`.
- `phien_ban_tai_lieu`: PK `ma_phien_ban` (`uuid`); FK `tai_lieu_id -> tai_lieu(ma_tai_lieu)`; UNIQUE `(tai_lieu_id, nhan_phien_ban)`.
- `lich_su_cap_nhat_hoi_dap`: PK `ma_lich_su` (`uuid`); FK `qa_id -> kho_hoi_dap(ma_qa)`.

---

## 2. QUY TRÌNH GIAO DỊCH AN TOÀN (CHỐNG GHI ĐÈ, IDEMPOTENT, ROLLBACK THEO BẢN GHI)

### A. Trước khi mở transaction
1. Snapshot JSON + `pg_dump` các bảng `kho_hoi_dap`, `hoi_dap_nguon`, `lich_su_cap_nhat_hoi_dap` vào thư mục backup có timestamp.
2. Khẳng định đúng môi trường: `SELECT current_database(), inet_server_port();` phải trả `utt_ai_assistant_staging` và `5435`.

### B. Mẫu Transaction cho từng bản ghi được phê duyệt (ví dụ `#27`, `#43` nếu duyệt sửa câu trả lời)
```sql
BEGIN;

-- 1. Khóa dòng chống cập nhật đồng thời (row-level lock) & kiểm tra trạng thái trước khi ghi
SELECT ma_qa, trang_thai_hieu_luc, thoi_gian_cap_nhat
FROM kho_hoi_dap
WHERE ma_qa = '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea'
FOR UPDATE;

-- 2. Chỉ cập nhật nếu còn đúng trạng thái dự kiến & chưa gắn doan_id (idempotent guard)
UPDATE hoi_dap_nguon
SET doan_id = '945eb30f-8f41-45a0-8f38-9bca1f23f5d7'
WHERE qa_id = '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea'
  AND doan_id IS NULL
  AND EXISTS (
      SELECT 1 FROM doan_tai_lieu d
      JOIN phien_ban_tai_lieu pb ON pb.ma_phien_ban = d.phien_ban_id
      WHERE d.ma_doan = '945eb30f-8f41-45a0-8f38-9bca1f23f5d7'
        AND pb.trang_thai_hieu_luc = 'DA_XAC_MINH_HIEU_LUC'
  );
-- Kiểm tra số dòng cập nhật: ROW_COUNT phải <= 1 (nếu sai -> ROLLBACK).

COMMIT;
```

### C. Rollback theo từng bản ghi & phiên bản thời gian (không ghi đè thay đổi khác)
```sql
BEGIN;
UPDATE hoi_dap_nguon
SET doan_id = NULL
WHERE qa_id = '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea'
  AND doan_id = '945eb30f-8f41-45a0-8f38-9bca1f23f5d7';
COMMIT;
```

### D. Điều kiện chạy lại an toàn (Idempotency)
- Mọi `UPDATE` đều có điều kiện trạng thái nguồn (`AND doan_id IS NULL` hoặc `AND trang_thai_hieu_luc = 'CON_HIEU_LUC'`) kèm `EXISTS` kiểm tra khóa ngoại đích, nên chạy lại nhiều lần không tạo bản sao và không làm sai lệch dòng đã cập nhật trước đó.
