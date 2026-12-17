# KIỂM TOÁN TRÌNH DUYỆT CHROME THẬT & PHIÊN BẢN ĐANG CHẠY

> **Ngày kiểm toán:** 2026-12-03  
> **Trình duyệt:** Google Chrome thật (`Playwright channel="chrome"`)  
> **Phạm vi:** Đối chiếu **Docker đang chạy** (`http://localhost:5173` → `http://localhost:8000`) và **Staging chuẩn** (`http://127.0.0.1:5174` → `http://127.0.0.1:8001` → `127.0.0.1:5435/utt_ai_assistant_staging`).

---

## 1. XÁC MINH PHIÊN BẢN ĐANG CHẠY (MỤC 3)

| Thành phần | Docker đang chạy (`chay_docker.bat`) | Staging kiểm toán (`5435`) |
|---|---|---|
| **Frontend React** | Container `utt_frontend_react` (`./frontend:/ung_dung_frontend`, cổng `5173`, `VITE_API_URL=http://localhost:8000`) | `d:\UTT  CHATBOX\frontend` (Vite cổng `5174`, `VITE_API_URL=http://127.0.0.1:8001`) |
| **Backend FastAPI** | Container `utt_backend_fastapi` (`./backend:/ung_dung`, cổng `8000`) | `d:\UTT  CHATBOX\backend` (Uvicorn cổng `8001`) |
| **PostgreSQL** | Container `utt_csdl_postgres` (`db:5432/utt_ai_assistant`, host `5433`) — **`141 CON_HIEU_LUC / 9 CHO_RA_SOAT`** | Cụm `pg_staging` (`127.0.0.1:5435/utt_ai_assistant_staging`) — **`116 CON_HIEU_LUC / 34 CHO_RA_SOAT`** |
| **Cấu hình môi trường thực tế** | `BAT_LLM=False`, `GEMINI_API_KEY=""`, **KHÔNG** set `FAISS_ACTIVE=False` và `BAT_SUBCHUNK_DIEU=False` trong `docker-compose.yml` | `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False` |
| **Xung đột cổng ghi nhận** | Cổng `5433` trên Windows có cả `postgresql-x64-16` (PID `9180`) và `com.docker.backend` (PID `21052`) cùng lắng nghe | Cổng `8001` và `5174` tách biệt hoàn toàn |

### Mã SHA-256 mã nguồn đang phục vụ
- `du_lieu/kho_hoi_dap.json`: `960a55fd8b70d36da97ce5dc63800720b67964512c5b77a5d598aa167b63b8f7`
- `backend/ung_dung/api/v1/dieu_tuyen.py`: `951361bb5eed0b25620a8ec6f450338c7ac0906c765f886c45f4a830e37c4c00` (khớp trong container `utt_backend_fastapi`)
- `backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py`: `b165d8b2efb8921a6147fe6d3c381040ce960df4b3bc077b6216f0b53706527e`
- `backend/ung_dung/tim_kiem/bo_reranker.py`: `d9e34400c1929bf869400730c54b394704667ab91d9e7c01a183a9ed1882ac03`
- `backend/ung_dung/tao_cau_tra_loi/bo_sinh.py`: `973a656ef0a3cff580d2d1768b0f7a431daa408bc94e7e81254a6a2bcadf16dd`
- `backend/ung_dung/tien_ich/phan_dinh_khoa.py`: `4f3992b0b9557b1ca11e9c890599106d6fee05e3acfa3b73727d247fea785ceb`
- `frontend/src/dich_vu/dich_vu_api.ts`: `1547e98a41417bf06fece9ce66759c3f46312c01dacb793e805bf48e488d8b18`
- `frontend/src/thanh_phan/tro_ly_ao/ManHinhTroChuyen.tsx`: `c842fd82752bdb95f04507e5da29361a458a8383349eb17e81e126952d64b167`

---

## 2. GIẢI THÍCH LỖI NGƯỜI DÙNG PHÁT HIỆN TRÊN CHROME THẬT

- **Trên Docker (`http://localhost:5173` → `8000`):** Khi hỏi *"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"*, giao diện Chrome hiển thị **đúng lỗi người dùng báo cáo**:
  - Cả ý 1 (*Quy định mức học phí*) và ý 2 (*chính sách học bổng khuyến khích của UTT*) đều trích Quyết định `512/QD-DHCNGTVT-CTHSSV - Trang 1`, lặp nội dung 2 lần và kết thúc bằng mục đánh số rỗng **`4.`**!
  - **Nguyên nhân:** `docker-compose.yml` trỏ về `utt_csdl_postgres` (`141/9`, chưa đồng bộ bản rà soát `116/34` của staging `5435`) và **thiếu** `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`.
  - Ảnh bằng chứng: [01_docker_5173_tuition_bug.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots/01_docker_5173_tuition_bug.png).

---

## 3. KẾT QUẢ KIỂM THỬ CHROME THẬT TRÊN STAGING (`5174` → `8001` → `5435`)

| STT | Màn hình / Vai trò | Câu hỏi / Thao tác | Kết quả API & UI thực tế | Kết luận | Ảnh chụp |
|---|---|---|---|---|---|
| 1 | Docker `5173` Desktop / Guest | *"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"* | Lặp `512` cho cả học phí & học bổng, mục `4.` rỗng | **FAIL** | [01_docker_5173_tuition_bug.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots/01_docker_5173_tuition_bug.png) |
| 2 | Staging `5174` Desktop / Guest | *"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"* | Ý 1 báo chưa đủ căn cứ; Ý 2 trích `512` tr.1 đủ 4 mục (`14 tín chỉ`), không lặp | **PASS** *(lưu ý API `so_hieu_van_ban=None`)* | [02_staging_tuition_scholarship.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots/02_staging_tuition_scholarship.png) |
| 3 | Staging `5174` Desktop / Guest | *"Bảo lưu kết quả học tập của sinh viên và bảo lưu kết quả trúng tuyển?"* | Ý 1 trích `1710` tr.22 (Điều 11 Cảnh báo học tập — **lệch chủ đề**, cắt giữa chữ); Ý 2 trích `1710` tr.29 (Điều 22 Báo cáo — **lệch chủ đề**, mục **`2.`** rỗng) | **FAIL** | [03_staging_trap6_baoluu.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots/03_staging_trap6_baoluu.png) |
| 4 | Staging `5174` Desktop / Guest | *"Em học K74 thì một kỳ được đăng ký bao nhiêu tín?"* | Trích đúng `368/QĐ-ĐHCNGTVT` Trang 1 | **PASS** | [04_staging_k74.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots/04_staging_k74.png) |
| 5 | Staging `5174` Desktop / Guest | *"Sinh viên khóa 75 có được đăng ký 24 tín chỉ không?"* | Trích đúng `1710/QĐ-ĐHCNGTVT` Trang 8 | **PASS** | [05_staging_k75.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots/05_staging_k75.png) |
| 6 | Staging `5174` Desktop / Guest | *"Con em thương binh, bệnh binh học tại UTT được hưởng chính sách miễn giảm học phí thế nào?"* (`#9` `CON_HIEU_LUC`) | Trả `THIEU_CAN_CU` (bị bộ lọc `"học phí"` chặn nhầm dù là câu miễn giảm học phí) | **SAFE_ABSTAIN** *(cần sửa false negative)* | [06_staging_qa9_mg_hp.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots/06_staging_qa9_mg_hp.png) |
| 7 | Staging `5174` Desktop / Guest | *"Quy chế thi đua khen thưởng cán bộ viên chức 3318 quy định thế nào?"* | Từ chối an toàn, không lộ nội dung `3318` | **SAFE_ABSTAIN** | [07_staging_3318_guest.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots/07_staging_3318_guest.png) |
| 8 | Staging `5174` Desktop / Guest | Bấm nút **Live Chat / Gặp cán bộ tư vấn** sau `SAFE_ABSTAIN` | Mở được khung Live Chat (`live_chat_opened: True`) | **PASS** | [08_staging_live_chat_opened.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots/08_staging_live_chat_opened.png) |
| 9 | Staging `5174` Mobile (`390×844`) | *"Em học K74 thì một kỳ được đăng ký bao nhiêu tín?"* | Hiển thị gọn, không tràn ngang (`horizontal_overflow: False`) | **PASS** | [09_staging_mobile_k74.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots/09_staging_mobile_k74.png) |
| 10 | Docker `5173/can-bo` Desktop | Trang đăng nhập Cán bộ | Hiển thị form đăng nhập (`has_login_form: True`) | **PASS** | [10_docker_canbo_login.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots/10_docker_canbo_login.png) |

---

## 4. CHÊNH LỆCH GIỮA API VÀ GIAO DIỆN

1. **Chênh lệch `so_hieu_van_ban` và `ma_doan` trong API JSON:** Trong nhiều phản hồi `DA_TRA_LOI`, `danh_sach_trich_dan` trả `so_hieu_van_ban: None` và `ma_doan: None`, nhưng giao diện vẫn hiển thị được tên tài liệu kèm mã trong ngoặc (lấy từ `ten_tai_lieu` như `"Quy định xét, cấp học bổng... (512/QD-DHCNGTVT-CTHSSV)"`). Điều này làm API thiếu khóa định danh chuẩn `ma_doan`/`so_hieu_van_ban` cho kiểm thử tự động và đối chiếu nguồn.
2. **Chênh lệch môi trường Docker vs Staging:** Giao diện thật người dùng mở (`http://localhost:5173`) đang trỏ vào Docker `8000` + `5433` (`141/9`), **không phải** staging `5435` (`116/34`) với cờ offline `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`.
