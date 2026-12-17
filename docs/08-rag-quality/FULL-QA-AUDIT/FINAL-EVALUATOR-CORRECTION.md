# CHỐT SỬA BỘ CHẤM KIỂM THỬ & CHẶN CĂN CỨ TRƯỚC KHI TRẢ LỜI (`FINAL-EVALUATOR-CORRECTION`)

> **Môi trường kiểm thử:** Frontend `127.0.0.1:5174` → Backend `127.0.0.1:8001` → PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging` (**`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`**, không thay đổi DB, không sửa `150 Q&A` JSON gốc, không sửa `5433` hay production).  
> **Kết luận nghiệm thu:** **KHÔNG TUYÊN BỐ `DEMO-READY` TOÀN DIỆN** — bộ kiểm thử và runtime đã chặn triệt để `doan_id=NULL` và các ca `PASS` giả về điểm sàn ngành/xác nhận nhập học, nhưng vẫn còn `2` `FAIL`, `4` `UNSUPPORTED_ANSWER` và `58` Q&A thiếu đoạn/PDF gốc.

---

## 1. CÁC `PASS` SAI ĐÃ PHÁT HIỆN KHI CHẤM LẠI `442` PHẢN HỒI (`REGRESSION-VERIFIED-AFTER.json`)

Phát hiện **`13` trường hợp `PASS` giả** bị hạ cấp:
1. **`ACTIVE_115 #8` (cả 3 biến thể):** Hỏi điểm sàn khối ngành CNTT nhưng chỉ trả ngưỡng chung **`15,00` điểm** (`01/DA` tr.1) → **`FAIL`**.
2. **`UNSEEN_8_DIEM_SAN_CNTT` & `UNSEEN_9_DIEM_SAN_XD`:** Hỏi điểm sàn ngành CNTT / Kỹ thuật xây dựng nhưng trả danh sách ngành đào tạo và điểm ưu tiên (`01/DA` tr.3), **không có điểm sàn** → **`FAIL`**.
3. **6 lượt `ACTIVE_115` (3 biến thể *Ngành Công nghệ kỹ thuật ô tô* & 3 biến thể *Ngành Logistics*):** Hỏi điểm sàn ngành nhưng trả danh sách ngành + điểm ưu tiên (`01/DA` tr.3) → **`FAIL`**.
4. **`Thí sinh trúng tuyển xác nhận nhập học trực tuyến...` (`TEST2_PARAPHRASE`):** Dẫn `1710` tr.25, 29, 28 không nêu thủ tục xác nhận nhập học → **`FAIL`**.
5. **`TRAP_1_HP_HB`:** Câu nhiều ý chỉ trả lời được vế học bổng (`512`), vế học phí thiếu căn cứ → hạ từ `PASS` xuống **`PARTIAL`**.

- **Kết quả chấm lại `442` phản hồi cũ:** `PASS: 189`, `PARTIAL: 1`, `SAFE_ABSTAIN: 114`, `UNSUPPORTED_ANSWER: 120`, `FAIL: 18`.

---

## 2. SỬA LOGIC RUNTIME & KẾT QUẢ CHẠY LẠI ([FINAL-REGRESSION-RECHECK.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/FINAL-REGRESSION-RECHECK.json))

### A. Thay đổi tối thiểu đã áp dụng
1. **[bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py) (`kiem_tra_ung_vien_qa`):** Không mặc định sử dụng câu trả lời lưu sẵn khi Q&A không có `doan_id` (`doan_id=NULL`) hoặc thiếu `noi_dung_nguon_thuc_te`.
2. **[phan_dinh_khoa.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py) (`kiem_tra_chu_de_va_doi_tuong_hop_le`):**
   - `Rule 8`: Câu hỏi `điểm sàn` / `điểm chuẩn` bắt buộc đoạn nguồn phải chứa `điểm sàn` / `ngưỡng đảm bảo` / `điểm chuẩn`; với câu hỏi riêng một `ngành`, loại đoạn chỉ có ngưỡng chung `15.00` hoặc khoảng khối ngành.
   - `Rule 9`: Câu hỏi `xác nhận nhập học` bắt buộc đoạn nguồn chứa `xác nhận nhập học` và loại `1710`/`368`.

### B. Kết quả sau sửa (`442` lượt API + Chrome `5174 → 8001 → 5435`)

| Chỉ tiêu | Trước sửa (chấm lại `442` lượt) | Sau sửa (`FINAL-REGRESSION-RECHECK.json`, `442` lượt) |
|---|---:|---:|
| **`PASS`** | `189` | **`170`** *(đều có `ma_doan` thực tế & nguồn hỗ trợ trực tiếp)* |
| **`PARTIAL`** | `1` | **`2`** *(`MULTI_1_HP_HB`, `TRAP_1_HP_HB`)* |
| **`SAFE_ABSTAIN`** | `114` | **`264`** *(chặn Q&A `doan_id=NULL`, điểm sàn chung, `01/GT`, `1710` xác nhận nhập học)* |
| **`UNSUPPORTED_ANSWER`** | `120` | **`4`** *(giảm `116` lượt; còn 3 biến thể xét tuyển sớm nêu `'1 năm'` + `TRAP_4_K75_24TC`)* |
| **`FAIL`** | `18` | **`2`** *(2 biến thể Q&A học bổng+điểm F rơi BM25 `1710` bị `TRUNCATED_MID_SENTENCE`)* |
| **`SECURITY_FAIL`** | `0` | **`0`** |

- **Chrome thật (`5174 → 8001 → 5435`):** Đã chạy kiểm thử giao diện Guest Desktop (`9` ca) & Mobile (`1` ca). Luồng đăng nhập `SINH_VIEN`, `CAN_BO` và Live Chat 2 chiều trên cụm `5435`: **`NOT_TESTED`**.
