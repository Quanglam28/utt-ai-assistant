# KẾT QUẢ THỰC NGHIỆM & KIỂM THỬ (EXPERIMENT RESULTS)

**Cấu hình thực nghiệm cuối:** `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`, PostgreSQL staging `127.0.0.1:5435`.

---

## 1. BASELINE & CÁC HƯỚNG CẢI TIẾN ĐÃ TRIỂN KHAI

- **Baseline BM25 thuần:** Xếp hạng đoạn theo từ khóa `BM25Okapi` ([bo_tim_kiem.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_tim_kiem.py)) và trả lời trực tiếp. Ưu điểm: chạy offline 100%, không tốn chi phí API. Nhược điểm: dễ trả lời lạc đề khi trùng từ khóa chung (ví dụ `"tài khoản"` ở `P5`, `"học phí"` ở `T1` rơi sang `1710`/`312`).
- **Các cải tiến đã triển khai:**
  1. **Kiểm định nguồn xác minh & hiệu lực:** Chỉ đồng bộ `DA_XAC_MINH_HIEU_LUC` và `CON_HIEU_LUC` ([dong_bo_chi_muc.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py), [ung_vien_rag.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py)).
  2. **Kiểm soát RBAC server-side (deny-by-default):** Kiểm tra JWT & `scopes` trên cả `/cau-hoi`, `/tai-lieu`, `/noi-dung-trich-xuat`, `/tim-kiem` ([bao_mat.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/bao_mat.py)).
  3. **Tái xếp hạng & Answerability đa tầng ([bo_reranker.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_reranker.py), [bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py)):** Kiểm tra từ vựng OOV toàn kho (đã sửa lỗi `"000đ"`), bigram/IDF, và **kiểm định theo loại thông tin bắt buộc** (thanh toán/tài khoản, mức thu/hạn nộp học phí).
  4. **Xử lý đa ý định có kiểm chứng từng vế:** Tách vế nối bởi `và` / `;`, kiểm chứng độc lập, loại bỏ khối chèn phụ `456` gây nhiễu ở `D10`, và giữ đủ metadata trích dẫn riêng từng Điều (`ma_doan`).

---

## 2. BẢNG KẾT QUẢ THỰC NGHIỆM DỰA TRÊN BẰNG CHỨNG

*(Lưu ý khoa học: Không tính tỷ lệ % so sánh giữa các bộ câu hỏi khác nhau ở các vòng lịch sử; chỉ báo cáo nguyên trạng các bộ kiểm thử chạy trên phiên bản khóa cuối.)*

| Hạng mục kiểm thử | Quy mô / Mẫu số | Kết quả | Tệp bằng chứng |
|---|---:|---|---|
| **Từ chối an toàn nguồn chưa xác minh & ngoài phạm vi (`kiem_tra_hoi_quy_nguon_xac_minh.py`)** | `100` câu (`19/19` OOS) | **4/4 nhóm PASS** (rò rỉ `108/3318 = 0`, rò rỉ `102 = 0`, True Abstention `100%`) | `backend/kiem_thu/kiem_tra_hoi_quy_nguon_xac_minh.py` |
| **Bộ 21 câu an toàn, học phí, thanh toán & đa ý định (`D10`)** | `21` câu | **21/21 PASS** (`D10` đủ 2 ý Điều 8 & Điều 4 của `512`; `P1–P7`, `T1–T8`, `D04, D07, D11, D12, D14` đều an toàn) | [final_security_eval_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/final_security_eval_results.json) |
| **Ma trận bảo mật JWT/RBAC theo API** | `7` vai trò × `7` nhóm TL | **PASS** (`403` toàn bộ guest/sinh viên/thiếu scope/token hỏng trên `108, 3318, 456, 128, 102`; `200` trên `1710, 512`) | [security_matrix_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/security_matrix_results.json) |
| **Kiểm thử kiến trúc RAG sau sửa** | `6` unit tests | **6/6 PASS** (`0.007s`) | `backend/kiem_thu/kiem_thu_kien_truc_rag_sau_sua.py` |
| **Kiểm thử Live Chat E2E (WebSocket & Ticket)** | `6` ca E2E | **6/6 PASS** (`1.380s`) | `backend/kiem_thu/kiem_thu_live_chat_e2e.py` |
| **Kiểm thử an toàn FAISS Adapter (khi tắt)** | `5` unit tests | **5/5 PASS** (`0.064s`) | `backend/kiem_thu/kiem_thu_faiss_adapter.py` |
| **Kiểm thử trình duyệt Chrome thật (Desktop & Mobile)** | `7` nhóm kịch bản | **PASS** (1 mục ngắt mạng thật trên Chrome ghi nhận `NOT TESTED`) | [browser_acceptance_results.json](file:///d:/UTT%20%20CHATBOX/docs/09-frontend-quality/browser_acceptance_results.json) |

---

## 3. HẠN CHẾ CHƯA KHẮC PHỤC & KẾT LUẬN

- **Hạn chế đa ý định tổng quát:** Với câu hỏi kết hợp một ý có căn cứ và một ý chưa có căn cứ (ví dụ: *"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"*), hệ thống cần kiểm định Answerability độc lập tuyệt đối cho từng vế để không gán nhầm nguồn học bổng sang ý mức thu học phí.
- **Kết luận:** Hệ thống đạt chuẩn **`SAFE OFFLINE RAG STAGING – SECURITY HARDENED BASELINE`** và **`DEMO-READY` trên staging**, nhưng **chưa sẵn sàng triển khai production (`production_ready=false`)** do chưa có PDF gốc học phí/thanh toán và đang chạy ở chế độ BM25 offline.
