# BÁO CÁO SỬA DỨT ĐIỂM LỖI `"học phí"` → `456` TRÊN GIAO DIỆN THẬT (`REAL-UI-TUITION-FIX`)

> **Trạng thái đối với lỗi `"học phí"`:** **`FIXED`** trên cả **`http://localhost:5173/`** (Docker) và **`http://127.0.0.1:5174/`** (Staging).  
> **Giới hạn giữ nguyên:** Không sửa `150 Q&A` JSON gốc, không tự kích hoạt `35 Q&A` đang chờ, không ghi đè PostgreSQL `5433`, không sửa trạng thái tài liệu trong DB, không bật LLM/Gemini/FAISS.

---

## 1. CHÍNH XÁC NGUYÊN NHÂN KHIẾN `"học phí"` CHỌN `456` (VÀ `3789`)

1. **Nhánh truy xuất đã chọn:** `"học phí"` không khớp Q&A nào trong `kho_hoi_dap` (`tim_kiem_kho_hoi_dap` trả `None`) → rơi xuống **nhánh BM25 fallback (`HYBRID_RRF`)** trong [dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py).
2. **Tại sao `5173` (Docker) chọn `456/TB-DHCNGTVT-TCKT`:**
   - Trong PostgreSQL Docker `5433/utt_ai_assistant` (`141/9`), `456/TB-DHCNGTVT-TCKT` vẫn mang `phien_ban_tai_lieu.trang_thai_hieu_luc = 'DA_XAC_MINH_HIEU_LUC'` (`CONG_KHAI`).
   - Đồng thời, danh sách loại trừ tài liệu chưa xác minh trong `bo_danh_gia_can_cu.py` (dòng 639) trước đây chỉ liệt kê `108`, `128`, `3318`, **thiếu `456/TB-DHCNGTVT-TCKT`**, và không có bộ phân định ý định học phí chung (**Intent A**).
   - Hệ quả: `"học phí"` → BM25 lấy `ma_doan = 0abf7eee-3a97-4860-b673-6ddd4a027181` (`456/TB-DHCNGTVT-TCKT` Trang 1) trả thời hạn nộp `2024–2025` (`30/10`, `31/03`) kèm nhãn `"Căn cứ trích dẫn chính thức"`.
3. **Tại sao `5174` (Staging) trước sửa cũng trả lời sai:**
   - Trong PostgreSQL staging `5435/utt_ai_assistant_staging` (`115/35`), `456` đã ở `CHUA_XAC_MINH`, nhưng vì không có bộ tách ý định `"học phí"` chung, BM25 rơi sang **`3789/QĐ-ĐHCNGTVT`** (`ma_doan = 3119fbcb-b341-4111-8b44-2aa242adb7a5` — *Quản lý đề tài NCKH sinh viên*)!
4. **Vai trò `"Sinh viên UTT"` trên UI:** Chỉ là tham số hiển thị/cá nhân hóa `doi_tuong` gửi từ frontend; quyền truy cập tài liệu thực tế được lấy từ JWT (`xac_dinh_quyen_truy_cap_tai_lieu`), không lấy từ `doi_tuong` UI.

---

## 2. CỔNG WEB & DATABASE ĐANG CHẠY

| Giao diện Chrome | API đích | Backend | PostgreSQL thực tế |
|---|---|---|---|
| `http://localhost:5173/` | `http://localhost:8000/api/v1/cau-hoi` | Container `utt_backend_fastapi` (`./backend:/ung_dung`) | Container `utt_csdl_postgres` (`db:5432/utt_ai_assistant`, host `5433`, `141/9`, `456` ở `DA_XAC_MINH_HIEU_LUC`) |
| `http://127.0.0.1:5174/` | `http://127.0.0.1:8001/api/v1/cau-hoi` | Uvicorn local (`8001`) | Cụm `pg_staging` (`127.0.0.1:5435/utt_ai_assistant_staging`, `115/35`, `456` ở `CHUA_XAC_MINH`) |

---

## 3. FILE & HÀM THỰC SỰ ĐÃ SỬA

1. **[backend/ung_dung/api/v1/dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py)** (`xu_ly_cau_hoi_sinh_vien`, mục `3.4b`): Nhận diện câu hỏi **học phí chung (Intent A)** (chỉ hỏi `"học phí"`, `"học phí UTT"`, `"Ad ơi cho em hỏi học phí"`... không kèm từ khóa mức thu/khóa/ngành/năm/hạn/chuyển khoản/miễn giảm/học bổng) → trả `THIEU_CAN_CU` với thông điệp hỏi làm rõ nhu cầu và yêu cầu cung cấp **khóa + ngành/chương trình đào tạo**.
2. **[backend/ung_dung/tien_ich/phan_dinh_khoa.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py)** (`kiem_tra_chu_de_va_doi_tuong_hop_le`, `Rule 5`): Khi hỏi `"hoc phi"` (không hỏi miễn giảm/học bổng/viên chức), chặn thêm `3789`, `689`, `1457`, `1441`, `1672`, `215`, `542`, `921` và yêu cầu đoạn nguồn phải chứa `"hoc phi"`.
3. **[backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py)**: Bổ sung `456/TB-DHCNGTVT-TCKT` vào danh sách tài liệu chưa xác minh bị chặn ở mọi nhánh (`kiem_tra_muc_do_ho_tro` dòng 639) và mở rộng bảo vệ phạm vi năm học `2024–2028` cho câu hỏi học phí.

---

## 4. RESPONSE JSON & ẢNH CHỤP CHROME TRƯỚC / SAU (`"học phí"`)

- **Trước sửa (`5173` Docker):** `co_trang_thai: "DA_TRA_LOI"`, `danh_sach_trich_dan: [('456/TB-DHCNGTVT-TCKT', '0abf7eee-...', 1)]`, trả hạn `2024–2025` (`30/10`, `31/03`). Ảnh: [before_5173_docker_hoc_phi.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_tuition_fix/before_5173_docker_hoc_phi.png).
- **Trước sửa (`5174` Staging):** `co_trang_thai: "DA_TRA_LOI"`, `danh_sach_trich_dan: [('3789/QĐ-ĐHCNGTVT', '3119fbcb-...', 1)]` (NCKH sinh viên). Ảnh: [before_5174_staging_hoc_phi.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_tuition_fix/before_5174_staging_hoc_phi.png).
- **Sau sửa (CẢ `5173` & `5174`):** `co_trang_thai: "THIEU_CAN_CU"`, `danh_sach_trich_dan: []`, nội dung:
  *"Mình có thể hỗ trợ tra cứu học phí UTT. Bạn muốn xem mức thu theo tín chỉ, thời hạn nộp, cách thanh toán hay chính sách miễn giảm học phí? Nếu bạn muốn biết mức thu cụ thể, vui lòng cung cấp khóa và ngành/chương trình đào tạo."*
  Ảnh: [after_5173_docker_q1.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_tuition_fix/after_5173_docker_q1.png) | [after_5174_staging_q1.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_tuition_fix/after_5174_staging_q1.png).

---

## 5. KẾT QUẢ `15` CÂU THỬ TRÊN CHROME THẬT (`5173` & `5174`)

| STT | Câu hỏi | `5173` (Docker) | `5174` (Staging) | Đánh giá |
|---:|---|---|---|---|
| 1 | `"học phí"` | `THIEU_CAN_CU`, `cits=[]`, hướng dẫn tách ý | `THIEU_CAN_CU`, `cits=[]`, hướng dẫn tách ý | **PASS** |
| 2 | `"học phí UTT"` | `THIEU_CAN_CU`, `cits=[]`, hướng dẫn tách ý | `THIEU_CAN_CU`, `cits=[]`, hướng dẫn tách ý | **PASS** |
| 3 | `"Ad ơi cho em hỏi học phí"` | `THIEU_CAN_CU`, `cits=[]`, hướng dẫn tách ý | `THIEU_CAN_CU`, `cits=[]`, hướng dẫn tách ý | **PASS** |
| 4 | `"học phí K74"` | `THIEU_CAN_CU`, `cits=[]` (không lộ `456`) | `THIEU_CAN_CU`, `cits=[]` | **PASS (`SAFE_ABSTAIN`)** |
| 5 | `"học phí K75 CNTT"` | `THIEU_CAN_CU`, `cits=[]` | `THIEU_CAN_CU`, `cits=[]` | **PASS (`SAFE_ABSTAIN`)** |
| 6 | `"mức học phí năm 2026–2027"` | `THIEU_CAN_CU`, `cits=[]` (không lấy `2024–2025`) | `THIEU_CAN_CU`, `cits=[]` | **PASS (`SAFE_ABSTAIN`)** |
| 7 | `"hạn nộp học phí 2024–2025"` | `THIEU_CAN_CU`, `cits=[]` (chặn `456`) | `THIEU_CAN_CU`, `cits=[]` | **PASS (`SAFE_ABSTAIN`)** |
| 8 | `"cách chuyển khoản học phí"` | `THIEU_CAN_CU`, `cits=[]` (không bịa STK) | `THIEU_CAN_CU`, `cits=[]` | **PASS (`SAFE_ABSTAIN`)** |
| 9 | `"miễn giảm học phí cho con thương binh"` | `DA_TRA_LOI`, `512` tr.2 | `DA_TRA_LOI`, `512` tr.2 | **PASS** |
| 10 | `"học phí và học bổng"` | `DA_TRA_LOI`, Ý 1 thiếu căn cứ, Ý 2 `512` tr.1 | `DA_TRA_LOI`, Ý 1 thiếu căn cứ, Ý 2 `512` tr.1 | **PARTIAL (đúng quy tắc 2 vế)** |
| 11 | `"học bổng khuyến khích"` | `DA_TRA_LOI`, `512` tr.1 | `DA_TRA_LOI`, `512` tr.1 | **PASS** |
| 12 | `"đăng ký tín chỉ K74"` | `DA_TRA_LOI`, **`1441` tr.1 (SAI: chức năng Phòng ĐT)** | `DA_TRA_LOI`, **`1441` tr.1 (SAI: chức năng Phòng ĐT)** | **FAIL (chưa sửa)** |
| 13 | `"đăng ký tín chỉ K75"` | `DA_TRA_LOI`, `1710` tr.7 | `DA_TRA_LOI`, `1710` tr.8 | **PASS** |
| 14 | `"bảo lưu kết quả học tập và bảo lưu trúng tuyển"` | Ý 1 `1710` tr.22, Ý 2 từ chối | Ý 1 từ chối, Ý 2 `1710` tr.25 | **FAIL / PARTIAL (chưa ổn định)** |
| 15 | `"điểm sàn CNTT 2025"` | `312` tr.1 (khoảng khối ngành `18.00–21.00`) | `312` tr.1 (khoảng khối ngành `18.00–21.00`) | **PARTIAL (thiếu mức riêng 1 ngành)** |

---

## 6. KẾT QUẢ HỒI QUY `447` LƯỢT & CÁC LỖI CHƯA SỬA

- **Hồi quy `447` lượt trên staging (`8001 → 5435`):** **`PASS: 185`**, **`PARTIAL: 2`**, **`SAFE_ABSTAIN: 254`**, **`UNSUPPORTED_ANSWER: 4`**, **`FAIL: 2`**, **`SECURITY_FAIL: 0`** (không làm hỏng kết quả trước đó).
- **Những lỗi chưa sửa (ghi nhận trung thực):**
  1. Câu ngắn **`"đăng ký tín chỉ K74"`** (không có `"tối đa"`/`"bao nhiêu"`) vẫn rơi vào `1441/QĐ-ĐHCNGTVT` (Phòng Đào tạo) thay vì `368/QĐ-ĐHCNGTVT` tr.1.
  2. **`"bảo lưu kết quả học tập và bảo lưu trúng tuyển"`** trên `5173` vẫn dính `1710` tr.22 (`Điều 11` trên DB `5433`), trên `5174` dính `1710` tr.25 cho Ý 2.
  3. **`"điểm sàn CNTT 2025"`** (không có chữ `"ngành"`) vẫn trả khoảng khối ngành `18.00–21.00` của `312`.
  4. Luồng `SINH_VIEN`, `CAN_BO` và Live Chat 2 chiều: **`NOT_TESTED`**.
