# BIÊN BẢN BÀN GIAO CUỐI ĐỢT STEP 6 — UTT AI ASSISTANT

**Ngày bàn giao:** 01/12/2026  
**Trạng thái nghiệm thu:**
- **STEP 5:** **`CONDITIONAL PASS`** (kết quả đã đóng băng, không chỉnh sửa lại benchmark)
- **STEP 6:** **Hồ sơ đã hoàn thiện sau rà soát**
- **Triển khai production:** **CHƯA TRIỂN KHAI PRODUCTION**

---

## 1. TRẠNG THÁI CẤU HÌNH & AN TOÀN BÀN GIAO

- `BAT_LLM=False`
- `GEMINI_API_KEY=""`
- `FAISS_ACTIVE=False` (trong lần kiểm thử cuối do thiếu trọng số Hugging Face cục bộ; có Unit Test mock xác nhận cơ chế an toàn khi lỗi runtime và khi nạp model giả lập)
- Không gọi Gemini API thật, không bật Billing, không tải thêm mô hình Hugging Face, không xóa PostgreSQL hoặc Docker Volume (`utt_du_lieu_postgres_volume`), không sửa kho 150 Q&A gốc, không sửa giao diện React.

---

## 2. DANH MỤC HỒ SƠ STEP 6 (`docs/06-documentation/`)

1. `docs/06-documentation/STEP6-TECHNICAL-DOCUMENTATION.md` — Kiến trúc thực tế, 29 bảng ORM PostgreSQL (16 bảng lõi + 13 bảng mở rộng), chuẩn hóa chính xác 7 `doi_tuong` và phân biệt với 3 vai trò JWT, đối chiếu `150` Q&A (`141` xác minh / `9` loại trừ), 24 API endpoints và Vite dev server (`:5173`).
2. `docs/06-documentation/STEP6-DEPLOYMENT-GUIDE.md` — Hướng dẫn Docker Compose (`utt_csdl_postgres`, `utt_backend_fastapi`, `utt_frontend_react`), quy trình sao lưu an toàn `pg_dump -Fc` + `docker cp` + `pg_restore --list` + thử nghiệm trên DB riêng, cảnh báo tuyệt đối không dùng `docker compose down -v`.
3. `docs/06-documentation/STEP6-THESIS-REPORT.md` — Báo cáo đồ án đầy đủ 11 mục theo chuẩn nghiên cứu, ghi nhận trung thực số liệu STEP 5 đóng băng và các giới hạn nghiên cứu.
4. `docs/06-documentation/STEP6-FINAL-HANDOVER.md` — Biên bản bàn giao cuối cùng.

---

## 3. GIỚI HẠN NGHIÊN CỨU CHƯA ĐẠT ĐƯỢC GHI NHẬN

1. **Cache embedding Hugging Face chưa đầy đủ (`FAISS_ACTIVE=False`):** Hệ thống thực tế vận hành bằng BM25 + Multi-Criteria Reranker + Answerability Guard, chưa chạy Hybrid Dense FAISS.
2. **True Abstention OOS khó (`22/30 = 73.33%` < `85%`) & False Abstention (`2/30 = 6.67%` > `5%`)** trên bộ nghiệm thu độc lập V2 do thiếu mô hình NLI/LLM phân tích quan hệ chủ thể–hành động.
3. **Độ chính xác trích dẫn thực chứng** đạt `16/20 (80.0%)` đối chiếu gốc và `25/30 (83.33%)` trên V2 (còn `Q26`, `Q05`, `Q43`, `Q52` do hạn chế trích xuất tóm tắt).
4. **Docker Desktop** không chạy trong phiên chẩn đoán cuối ngày 01/12/2026 nên lệnh sao lưu PostgreSQL được chuẩn hóa theo `docker-compose.yml` để thực thi khi daemon hoạt động.

---

## 4. CÁC TỆP KIỂM THỬ VÀ BẰNG CHỨNG CÓ THỂ CHẠY LẠI

- `backend/kiem_thu/kiem_thu_faiss_adapter.py` (**5/5 tests OK** — gồm test lỗi runtime truy vấn FAISS bằng mock)
- `backend/kiem_thu/chay_danh_gia_step5.py` (**93/100**, Factual `70/77 = 90.91%`, True Abstention `19/19`)
- `backend/kiem_thu/doi_soat_so_hoc_step5.py` (khớp 100% số học JSON)
- `backend/kiem_thu/kiem_chung_citation_20_cau.py` (**16/20 = 80.0%**)
- `backend/kiem_thu/kiem_thu_nghiem_thu_cuoi_step5_v2.py` (`22/30` OOS, `28/30` Valid, `25/30` Cit)
- `backend/kiem_thu/kiem_toan_ngu_nghia_20_cau.py` (**20/20 = 100.0%**)
- `backend/kiem_thu/kiem_tra_hoi_quy_nguon_xac_minh.py` (**4/4 = 100.0%**)
- `backend/kiem_thu/kiem_tra_bao_mat_toan_dien_step5.py` (**6/6 = 100.0%**)
- `backend/kiem_thu/kiem_tra_da_tien_trinh_process_pool.py` (**3/3 = 100.0%**)


---

## 5. BÀN GIAO TÍNH NĂNG LIVE CHAT CÁN BỘ TƯ VẤN (CẬP NHẬT 02/12/2026)

- **Trạng thái tổng thể**:
  - **Live Chat**: **PASS trên môi trường PostgreSQL 16.16 Staging** (chưa triển khai production).
  - **STEP 5 RAG**: Giữ nguyên **`CONDITIONAL PASS`** với các số liệu đã đóng băng ở mục trên.
- **Trạng thái Schema**: PostgreSQL Staging đã áp dụng `002_live_chat_additive.sql` (**33 bảng**); các môi trường chưa chạy migration giữ nguyên **29 bảng**.
- **Tài liệu & Bằng chứng đã khóa**:
  - Kế hoạch & Kiến trúc: [LIVECHAT-IMPLEMENTATION-PLAN.md](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/LIVECHAT-IMPLEMENTATION-PLAN.md), [LIVECHAT-ARCHITECTURE-AND-HANDOVER.md](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/LIVECHAT-ARCHITECTURE-AND-HANDOVER.md)
  - Nghiệm thu tích hợp Staging: [LIVECHAT-INTEGRATION-ACCEPTANCE.md](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/LIVECHAT-INTEGRATION-ACCEPTANCE.md)
  - Bản kiểm kê & Mã băm SHA-256: [LIVECHAT-EVIDENCE-MANIFEST.md](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/LIVECHAT-EVIDENCE-MANIFEST.md)
  - Kịch bản Demo 5–7 phút: [DEMO-SCRIPT-5-7-MIN.md](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/DEMO-SCRIPT-5-7-MIN.md)
- **Tệp kiểm thử Live Chat mới**:
  - `backend/kiem_thu/kiem_thu_live_chat_e2e.py` (**6/6 PASS**)
  - `backend/kiem_thu/kiem_thu_multi_worker_pg.py` (**PASS** — `MULTI_WORKER_PG_ACTIVE`, `[200, 409]`, `429`, phục hồi `LISTEN/NOTIFY`)
  - `backend/kiem_thu/kiem_thu_trinh_duyet_live_chat.py` (**8/8 bước PASS**, `0` page errors)
- **Việc cần làm trước khi lên Production**: Sao lưu `pg_dump -Fc` -> áp dụng `002_live_chat_additive.sql` -> cấu hình `HTTPS/WSS` & `WS_ALLOWED_ORIGINS` -> cấp tài khoản cán bộ chính thức.
