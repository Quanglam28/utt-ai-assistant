# KẾ HOẠCH THAY ĐỔI CƠ SỞ DỮ LIỆU AN TOÀN – PHIÊN BẢN 3 (`SAFE-DATABASE-CHANGE-PLAN-V3`)

> **Trạng thái:** **CHỈ LẬP KẾ HOẠCH – CHƯA THỰC THI SQL**. Staging `127.0.0.1:5435/utt_ai_assistant_staging` vẫn giữ nguyên **`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`**.

---

## 1. XÁC MINH DANH TÍNH CSDL, NGUỒN & KHÓA ĐỒNG THỜI

1. Xác minh đúng DB staging: `SELECT current_database(), current_user, version();` (`utt_ai_assistant_staging`, `utt_ung_dung`) + `SELECT trang_thai_hieu_luc, count(*) FROM kho_hoi_dap GROUP BY 1;` (`115` / `35`).
2. Trước mọi ghi chép: xuất snapshot JSON đầy đủ cả `kho_hoi_dap`, `hoi_dap_nguon` (bao gồm **`phien_ban_id` gốc** — `NULL` hoặc UUID cụ thể), `lich_su_cap_nhat_hoi_dap`.
3. Không dùng bất kỳ chuỗi placeholder nào trong SQL thực thi; mọi giá trị cũ/mới phải lấy từ bản ghi snapshot thực tế đã được duyệt.

---

## 2. GIAO DỊCH NGUYÊN TỬ & ROLLBACK ĐỒNG BỘ (KHÔNG ĐỂ LỆCH BẢNG)

```sql
BEGIN;

-- Khóa dòng theo khóa chính thực tế chống cập nhật đồng thời
SELECT ma_qa, cau_tra_loi, trang_thai_hieu_luc, thoi_gian_cap_nhat
FROM kho_hoi_dap WHERE ma_qa = :qa_id FOR UPDATE;

SELECT ma_lien_ket, tai_lieu_id, phien_ban_id, doan_id
FROM hoi_dap_nguon WHERE ma_lien_ket = :ma_lien_ket AND qa_id = :qa_id FOR UPDATE;

-- Kiểm tra nguồn đích vẫn DA_XAC_MINH_HIEU_LUC và thuộc đúng tai_lieu_id cũ
-- Thực hiện UPDATE kho_hoi_dap (kiểm tra thoi_gian_cap_nhat = :old_updated_at, Assert ROW_COUNT = 1)
-- Thực hiện UPDATE hoi_dap_nguon theo ma_lien_ket (Assert ROW_COUNT = 1)
-- Thực hiện INSERT lich_su_cap_nhat_hoi_dap trong CÙNG transaction (Assert ROW_COUNT = 1)
-- Nếu bất kỳ bước nào ROW_COUNT != 1 -> ROLLBACK toàn bộ!

COMMIT;
```

### Rollback chuẩn V3 (khôi phục đúng `phien_ban_id` gốc & đồng bộ cả 3 bảng trong cùng 1 transaction)
```sql
BEGIN;
-- Khóa cả 2 bảng trước khi rollback
SELECT ma_qa, cau_tra_loi FROM kho_hoi_dap WHERE ma_qa = :qa_id FOR UPDATE;
SELECT ma_lien_ket, phien_ban_id, doan_id FROM hoi_dap_nguon WHERE ma_lien_ket = :ma_lien_ket FOR UPDATE;

-- Chỉ rollback khi bản ghi vẫn mang đúng giá trị do transaction trước ghi (tránh ghi đè thay đổi mới hơn)
UPDATE hoi_dap_nguon
SET doan_id = :old_doan_id,
    phien_ban_id = :old_phien_ban_id   -- Khôi phục đúng giá trị cũ (không tự đặt NULL nếu cũ khác NULL)
WHERE ma_lien_ket = :ma_lien_ket
  AND doan_id = :new_doan_id;
-- Assert ROW_COUNT = 1 (nếu != 1 -> ROLLBACK toàn bộ, không để bảng kho_hoi_dap bị sửa đơn lẻ)

UPDATE kho_hoi_dap
SET cau_tra_loi = :old_cau_tra_loi,
    thoi_gian_cap_nhat = NOW()
WHERE ma_qa = :qa_id
  AND cau_tra_loi = :new_cau_tra_loi;
-- Assert ROW_COUNT = 1 (nếu != 1 -> ROLLBACK toàn bộ!)

INSERT INTO lich_su_cap_nhat_hoi_dap (ma_lich_su, qa_id, nguoi_thuc_hien, noi_dung_cu, noi_dung_moi, ly_do_thay_doi)
VALUES (gen_random_uuid(), :qa_id, :actor, :new_cau_tra_loi, :old_cau_tra_loi, 'Rollback co kiem soat');
-- Assert ROW_COUNT = 1

COMMIT;
```
