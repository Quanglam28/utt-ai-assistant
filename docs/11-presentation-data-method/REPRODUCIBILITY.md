# HƯỚNG DẪN TÁI LẬP THỰC NGHIỆM (REPRODUCIBILITY)

## 1. CẤU HÌNH MÔI TRƯỜNG AN TOÀN (STAGING)

- **Database Staging:** PostgreSQL 16 trên `127.0.0.1:5435/utt_ai_assistant_staging` (không chạm production, không xóa Docker Volume).
- **Biến môi trường bắt buộc:**
  - `URL_CSDL=postgresql+psycopg://utt_ung_dung@127.0.0.1:5435/utt_ai_assistant_staging`
  - `BAT_LLM=False`
  - `GEMINI_API_KEY=""`
  - `FAISS_ACTIVE=False`
  - `BAT_SUBCHUNK_DIEU=False`
- **Tài liệu khóa & Checksum:** Đối chiếu SHA-256 tại [safe_rag_security_lock.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/safe_rag_security_lock.json).

---

## 2. LỆNH CHẠY LẠI KHÔNG LÀM THAY ĐỔI DỮ LIỆU STAGING

### A. Khởi động Backend Staging (cổng `8000`) & Frontend (cổng `5173`)
```powershell
cd "d:\UTT  CHATBOX\backend"
$env:URL_CSDL = "postgresql+psycopg://utt_ung_dung@127.0.0.1:5435/utt_ai_assistant_staging"
$env:BAT_LLM = "False"; $env:GEMINI_API_KEY = ""; $env:FAISS_ACTIVE = "False"; $env:BAT_SUBCHUNK_DIEU = "False"
python -m uvicorn ung_dung.chinh:ung_dung --host 127.0.0.1 --port 8000
```
```powershell
cd "d:\UTT  CHATBOX\frontend"
npm run build
npm run dev
```

### B. Chạy 4 bộ kiểm thử tự động (read-only đối với 150 Q&A & trạng thái tài liệu)
```powershell
cd "d:\UTT  CHATBOX\backend"
$env:PYTHONPATH = "d:\UTT  CHATBOX\backend"
python kiem_thu/kiem_thu_kien_truc_rag_sau_sua.py
python kiem_thu/kiem_thu_live_chat_e2e.py
python kiem_thu/kiem_tra_hoi_quy_nguon_xac_minh.py
python kiem_thu/kiem_thu_faiss_adapter.py
```

---

## 3. ĐỐI CHIẾU KẾT QUẢ & TRẠNG THÁI CSDL

- [final_security_eval_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/final_security_eval_results.json): đối chiếu nguyên văn câu trả lời, trạng thái `DA_TRA_LOI` / `THIEU_CAN_CU` và `danh_sach_trich_dan` (`D10` phải giữ 2 nguồn `512` Điều 8 & Điều 4).
- [security_matrix_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/security_matrix_results.json): đối chiếu `HTTP 403` cho Guest/Sinh viên/Cán bộ thiếu scope trên `108, 3318, 456, 128, 102`.
- [browser_acceptance_results.json](file:///d:/UTT%20%20CHATBOX/docs/09-frontend-quality/browser_acceptance_results.json): đối chiếu kiểm thử giao diện Chrome thật (`1280x800` & `390x844`).
