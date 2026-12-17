# KẾ HOẠCH THAY ĐỔI CƠ SỞ DỮ LIỆU AN TOÀN – PHIÊN BẢN 2 (`SAFE-DATABASE-CHANGE-PLAN-V2`)

> **Trạng thái:** **CHỈ LẬP KẾ HOẠCH – CHƯA THỰC THI SQL**. Staging `127.0.0.1:5435/utt_ai_assistant_staging` vẫn giữ nguyên **`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`**.

---

## 1. XÁC MINH MÔI TRƯỜNG ĐÍCH (KHÔNG DỰA VÀO `inet_server_port()`)

Do cổng `5435` có thể được ánh xạ qua NAT/Docker/PostgreSQL `-p`, trước mọi transaction phải xác minh danh tính CSDL bằng:
```sql
SELECT current_database(), current_user, inet_server_addr(), version();
-- Yêu cầu: current_database() = 'utt_ai_assistant_staging' AND current_user = 'utt_ung_dung'
-- Kèm kiểm tra số lượng bản ghi đặc trưng của staging:
SELECT trang_thai_hieu_luc, count(*) FROM kho_hoi_dap GROUP BY 1 ORDER BY 1;
-- Phải đúng: CHO_RA_SOAT = 35, CON_HIEU_LUC = 115
```

---

## 2. KHÓA ĐÚNG DÒNG BẰNG `ma_lien_ket` & TRANSACTION ĐỒNG BỘ CHO `#27` / `#43` (NẾU ĐƯỢC DUYỆT SAU NÀY)

- **`#27`:** `kho_hoi_dap.ma_qa = '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea'`, `hoi_dap_nguon.ma_lien_ket = '870f855a-547e-44e0-982a-896d6c8ff77c'`, `tai_lieu_id = '58b71bb8-9e1d-45de-8149-65a7a150845d'`, `doan_id` ứng viên = `'945eb30f-8f41-45a0-8f38-9bca1f23f5d7'`.
- **`#43`:** `kho_hoi_dap.ma_qa = '4fc57707-8e52-4c07-b0a8-ee24deab9039'`, `hoi_dap_nguon.ma_lien_ket = 'c02c1556-a19d-4090-84b0-4743bf555649'`, `tai_lieu_id = 'b7b86df4-8583-4091-8441-0ab437bf6d61'`, `doan_id` ứng viên = `'b573ef3f-e9e1-4bbb-b462-caa8275d5ddc'`.

### Mẫu Transaction chuẩn (sửa `cau_tra_loi` + gắn `doan_id` + ghi `lich_su_cap_nhat_hoi_dap` trong CÙNG 1 transaction)
```sql
BEGIN;

-- 1. Khóa dòng kho_hoi_dap và hoi_dap_nguon chống cập nhật đồng thời
SELECT ma_qa, cau_tra_loi, trang_thai_hieu_luc, trang_thai_xac_minh, thoi_gian_cap_nhat
FROM kho_hoi_dap
WHERE ma_qa = '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea'
FOR UPDATE;

SELECT ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id
FROM hoi_dap_nguon
WHERE ma_lien_ket = '870f855a-547e-44e0-982a-896d6c8ff77c'
  AND qa_id = '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea'
FOR UPDATE;

-- 2. Kiểm tra điều kiện nguồn (chỉ chạy nếu nguồn còn DA_XAC_MINH_HIEU_LUC & doan_id IS NULL)
-- 3. Cập nhật kho_hoi_dap (kiểm tra ROW_COUNT = 1)
UPDATE kho_hoi_dap
SET cau_tra_loi = '<NOI_DUNG_DA_CAT_THEO_DIEU_2_1457>',
    thoi_gian_cap_nhat = NOW()
WHERE ma_qa = '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea'
  AND trang_thai_hieu_luc = 'CON_HIEU_LUC'
  AND thoi_gian_cap_nhat = '<THOI_GIAN_CAP_NHAT_SNAPSHOT>';
-- Assert: ROW_COUNT = 1 (nếu != 1 -> ROLLBACK)

-- 4. Cập nhật hoi_dap_nguon theo đúng ma_lien_ket (kiểm tra ROW_COUNT = 1)
UPDATE hoi_dap_nguon
SET doan_id = '945eb30f-8f41-45a0-8f38-9bca1f23f5d7',
    phien_ban_id = (SELECT phien_ban_id FROM doan_tai_lieu WHERE ma_doan = '945eb30f-8f41-45a0-8f38-9bca1f23f5d7')
WHERE ma_lien_ket = '870f855a-547e-44e0-982a-896d6c8ff77c'
  AND qa_id = '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea'
  AND doan_id IS NULL;
-- Assert: ROW_COUNT = 1 (nếu != 1 -> ROLLBACK)

-- 5. Ghi lịch sử (bảng lich_su_cap_nhat_hoi_dap: ma_lich_su, qa_id, nguoi_thuc_hien, noi_dung_cu, noi_dung_moi, ly_do_thay_doi)
INSERT INTO lich_su_cap_nhat_hoi_dap (ma_lich_su, qa_id, nguoi_thuc_hien, noi_dung_cu, noi_dung_moi, ly_do_thay_doi)
VALUES (gen_random_uuid(), '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea', 'quan_tri_vien', '<CAU_TRA_LOI_CU>', '<NOI_DUNG_MOI>', 'Gan doan_id 945eb30f va chuan hoa noi dung theo 1457 Dieu 2');
-- Assert: ROW_COUNT = 1

-- 6. Kiểm tra lại trước khi COMMIT (pre-COMMIT verification)
SELECT q.ma_qa, hdn.ma_lien_ket, hdn.doan_id, pb.trang_thai_hieu_luc
FROM kho_hoi_dap q
JOIN hoi_dap_nguon hdn ON hdn.qa_id = q.ma_qa
JOIN doan_tai_lieu d ON d.ma_doan = hdn.doan_id
JOIN phien_ban_tai_lieu pb ON pb.ma_phien_ban = d.phien_ban_id
WHERE q.ma_qa = '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea';

COMMIT;
```

---

## 3. ROLLBACK CÓ ĐIỀU KIỆN (KHÔNG GHI ĐÈ THAY ĐỔI HỢP LỆ SAU ĐÓ)

```sql
BEGIN;
-- Chỉ rollback nếu đúng giá trị do transaction trên ghi vào (kiểm tra cả noi_dung_moi và doan_id)
UPDATE hoi_dap_nguon
SET doan_id = NULL, phien_ban_id = NULL
WHERE ma_lien_ket = '870f855a-547e-44e0-982a-896d6c8ff77c'
  AND doan_id = '945eb30f-8f41-45a0-8f38-9bca1f23f5d7';

UPDATE kho_hoi_dap
SET cau_tra_loi = '<CAU_TRA_LOI_CU>', thoi_gian_cap_nhat = NOW()
WHERE ma_qa = '2fb6f1a7-30e2-45a8-b187-b3136d4e3eea'
  AND cau_tra_loi = '<NOI_DUNG_DA_CAT_THEO_DIEU_2_1457>';
COMMIT;
```
*(Áp dụng tương tự với `ma_qa = '4fc57707-8e52-4c07-b0a8-ee24deab9039'`, `ma_lien_ket = 'c02c1556-a19d-4090-84b0-4743bf555649'`, `doan_id = 'b573ef3f-e9e1-4bbb-b462-caa8275d5ddc'` cho `#43`.)*
