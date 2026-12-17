# TỔ CHỨC TẬP DỮ LIỆU & PHƯƠNG PHÁP ĐÁNH GIÁ (DATASET SPLIT & EVALUATION)

## 1. ĐẶC THÙ CỦA HỆ THỐNG RAG OFFLINE BM25

Hệ thống UTT AI Assistant hiện chạy ở cấu hình **`BAT_LLM=False`, `FAISS_ACTIVE=False`** (truy xuất BM25 Okapi kết hợp Kho Q&A và tầng kiểm định `BoDanhGiaCanCu`), **không huấn luyện tham số mô hình học sâu (deep learning)** trên tập train.

Vì vậy, thay cho mô hình chia `train / validation / test` truyền thống, dữ liệu được tổ chức thành **kho tri thức nguồn** tách biệt với **các bộ kiểm thử độc lập**:

| Vai trò | Tệp / Nguồn thực tế | Số lượng | Mục đích |
|---|---|---:|---|
| **Tập dữ liệu nguồn (Knowledge Base)** | `du_lieu/kho_hoi_dap.json` & PostgreSQL `doan_tai_lieu` | `114` Q&A hiệu lực + `64` đoạn BM25 công khai | Phục vụ tra cứu và trích dẫn nguồn thực tế. |
| **Bộ câu hỏi đánh giá chuẩn** | `du_lieu/bo_du_lieu_danh_gia/cau_hoi_danh_gia.py` (`BO_CAU_HOI_KIEM_THU_CHUAN`) | `25` câu | Đánh giá độ phủ nghiệp vụ UTT. |
| **Bộ kiểm thử an toàn, thanh toán, học phí & đa ý định** | `docs/08-rag-quality/final_security_eval_results.json` | `21` câu (`P1–P7`, `T1–T8`, `D04, D07, D10, D11, D12, D14`) | Kiểm tra nội dung thực tế, citation chính xác và từ chối an toàn. |
| **Bộ kiểm thử bảo mật RBAC & cách ly nguồn** | `docs/08-rag-quality/security_matrix_results.json` & `kiem_tra_hoi_quy_nguon_xac_minh.py` | `7` vai trò × `7` nhóm TL; `100` câu + `19` OOS | Kiểm chứng không rò rỉ `108, 3318, 456, 128, 102`. |
| **Bộ kiểm thử kiến trúc, Live Chat & FAISS safety** | `kiem_thu_kien_truc_rag_sau_sua.py`, `kiem_thu_live_chat_e2e.py`, `kiem_thu_faiss_adapter.py` | `6 + 6 + 5` ca | Kiểm thử hồi quy phần mềm & realtime WebSocket. |
| **Bộ kiểm thử trình duyệt thật (Frontend E2E)** | `docs/09-frontend-quality/browser_acceptance_results.json` | `7` nhóm kịch bản Chrome | Kiểm chứng `D10`, `THIEU_CAN_CU`, Live Chat, RBAC, Mobile `390x844`. |

---

## 2. PHÒNG TRÁNH RÒ RỈ DỮ LIỆU ĐÁNH GIÁ & ĐỀ XUẤT CHUẨN HÓA TIẾP THEO

- **Đã áp dụng:**
  - Không hardcode câu trả lời theo từng ID câu hỏi kiểm thử trong `BoDanhGiaCanCu` hay `dieu_tuyen.py`.
  - Cô lập toàn bộ tài liệu `la_thu_nghiem=True` và `CHUA_XAC_MINH` khỏi từ điển OOV/bigram của `BoDanhGiaCanCu.cap_nhat_tri_thuc_kho` để từ vựng chưa xác minh không lọt vào bộ kiểm định.
- **Đề xuất (chưa triển khai trong vòng khóa này):**
  - Thiết lập một **tập Dev/Validation cố định** và một **tập Held-out Test độc lập** (chứa câu hỏi diễn đạt tự do chưa từng xuất hiện trong `kho_hoi_dap.json`) để đo lường nhất quán qua mọi phiên bản nếu sau này bật lại FAISS/LLM.
