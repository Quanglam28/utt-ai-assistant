# BÁO CÁO ĐỒ ÁN TỐT NGHIỆP / NGHIÊN CỨU KHOA HỌC — UTT AI ASSISTANT (STEP 6)

**Đề tài:** Xây dựng hệ thống trợ lý AI hỏi đáp quy chế đào tạo, tuyển sinh và công tác sinh viên tại Trường Đại học Công nghệ Giao thông vận tải (UTT AI Assistant)  
**Ngày hoàn thiện:** 01/12/2026  
**Trạng thái hệ thống:** STEP 5 **`CONDITIONAL PASS`** | STEP 6 **Hoàn thiện hồ sơ** | `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False` | **Chưa triển khai production**

---

## 1. BỐI CẢNH VÀ LÝ DO CHỌN ĐỀ TÀI

Tại Trường Đại học Công nghệ Giao thông vận tải (UTT), thông tin học vụ, tuyển sinh và công tác sinh viên phân tán qua nhiều quyết định, quy chế có hiệu lực khác nhau theo từng khóa tuyển sinh (như QĐ `368/QĐ-ĐHCNGTVT` năm 2021 cho khóa trước K75 và QĐ `1710/QĐ-ĐHCNGTVT` ký ngày 12/03/2024 cho Khóa 75 trở về sau), Đề án tuyển sinh `01/DA-DHCNGTVT-2025`, Thông báo `312/TB-HĐTS-2025`, Quy định chuẩn đầu ra `1892/QĐ-ĐHCNGTVT-ĐT` cùng các văn bản học bổng, rèn luyện, ký túc xá. Việc hỏi đáp bằng mô hình ngôn ngữ lớn (LLM) thông thường dễ dẫn đến suy diễn sai khóa tuyển sinh hoặc bịa đặt trích dẫn ("ảo giác"). Do đó, cần một kiến trúc Retrieval-Augmented Generation (RAG) có kiểm soát nguồn xác minh, phân quyền RBAC và cơ chế từ chối an toàn (`THIEU_CAN_CU`).

## 2. MỤC TIÊU, PHẠM VI VÀ YÊU CẦU HỆ THỐNG

- **Mục tiêu:** Xây dựng hệ thống hỏi đáp tự động có trích dẫn tài liệu gốc (số hiệu, số trang), phân biệt được quy chế theo khóa tuyển sinh và từ chối an toàn khi thiếu căn cứ.
- **Yêu cầu chức năng:** Tra cứu đa văn bản; cá nhân hóa câu trả lời theo 7 nhóm đối tượng (`HOC_SINH_THPT`, `THI_SINH`, `SINH_VIEN`, `PHU_HUYNH`, `GIANG_VIEN`, `CAN_BO`, `KHAC`); quản trị tài liệu/phiên bản và kho Q&A; xác thực JWT với 3 vai trò RBAC (`QUAN_TRI_VIEN`, `CAN_BO_DAO_TAO`, `SINH_VIEN`).
- **Yêu cầu phi chức năng:** Hoạt động được ở chế độ offline/zero-cost (`BAT_LLM=False`), độ trễ thấp, bảo vệ dữ liệu cá nhân (Privacy Guard), cô lập tuyệt đối tài liệu thử nghiệm (`la_thu_nghiem=True`) và chưa xác minh (`CHUA_XAC_MINH`).

## 3. CƠ SỞ LÝ THUYẾT RAG, BM25, FAISS, RRF VÀ RERANKER

- **BM25 Okapi (`bo_tim_kiem.py`):** Mô hình truy xuất thưa dựa trên tần suất từ (`TF`), nghịch đảo tần suất văn bản (`IDF`) và chuẩn hóa độ dài đoạn, phù hợp với văn bản quy phạm tiếng Việt giàu mã số hiệu (`1710`, `368`, `1892`, `01/DA`).
- **FAISS Dense Retrieval (`tim_kiem_vector.py`):** Thiết kế tìm kiếm vector dày `IndexFlatIP` (Cosine Similarity sau chuẩn hóa L2, 384 chiều) với `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (hoặc `intfloat/multilingual-e5-small`). *Trạng thái thực tế:* Do thiếu trọng số trong cache HF cục bộ, `FAISS_ACTIVE=False` và hệ thống fallback về BM25 + Reranker.
- **Reciprocal Rank Fusion (RRF) & Multi-Criteria Reranker (`bo_reranker.py`):** Kết hợp điểm truy xuất, khớp thực thể văn bản, phủ từ khóa và lọc bảo mật nguồn chưa xác minh trước khi đưa vào kiểm định căn cứ.

## 4. THIẾT KẾ KIẾN TRÚC, CSDL, PHÂN QUYỀN VÀ GIAO DIỆN

- **Backend FastAPI (`backend/ung_dung/chinh.py`, `dieu_tuyen.py`):** Cung cấp 24 endpoint `/api/v1/...` phục vụ hỏi đáp, tìm kiếm, đồng bộ chỉ mục, xác thực JWT và quản trị Q&A/tài liệu.
- **CSDL PostgreSQL 16 (`backend/ung_dung/mo_hinh/csdl.py`):** Mở rộng từ 16 bảng lõi 3NF ban đầu lên **29 bảng ORM** thuộc 6 nhóm (Người dùng/RBAC, Tài liệu/Phiên bản, Cá nhân hóa 7 đối tượng/Chủ đề, Hội thoại/Trích dẫn, Đánh giá/Kiểm thử, Kho Q&A & Biến thể).
- **Phân quyền RBAC & Privacy Guard (`bao_mat.py`):** Tách biệt hoàn toàn `doi_tuong` cá nhân hóa trên UI với vai trò JWT. Khách công khai chỉ truy cập `CONG_KHAI`, chặn tuyệt đối `102/QC-DHCNGTVT-NB`, `108/TB-TCKT-2025`, `3318/QC-ĐHCNGTVT`.
- **Frontend React (`frontend/`):** Chạy qua Vite dev server (`npm run dev -- --host 0.0.0.0`, cổng `5173`), hỗ trợ chọn 7 nhóm đối tượng và hiển thị câu trả lời 4 phần kèm danh sách trích dẫn.

## 5. QUY TRÌNH THU THẬP, XÁC MINH VÀ NẠP TÀI LIỆU UTT

Từ dữ liệu gốc (`du_lieu/kho_hoi_dap.json`, `du_lieu/toan_van_1710.txt`, `backend/nap_du_lieu_chinh_thuc_step4_7.py`):
- Trong `150` cặp Q&A ở `kho_hoi_dap.json`, quy trình lọc xác minh giữ lại **`141` Q&A `DA_XAC_MINH`** và loại bỏ **`9` Q&A `CHUA_XAC_MINH`** (gồm `3` câu thử nghiệm `NOI_BO_CAN_BO` và `6` câu công khai chưa xác minh).
- Kết hợp `30` trang toàn văn QĐ `1710/QĐ-ĐHCNGTVT` và `32` trang các văn bản chính thức khác (`368`, `1892`, `01/DA`, `312/TB`, `512`, `1672`, `215`, `1545`, `3789`, `689`, `921`, `01/GT`), tổng cộng **`203` đoạn xác minh** được nạp vào BM25 (`[BẢO MẬT PASS]`).

## 6. PHƯƠNG PHÁP ĐÁNH GIÁ VÀ CÁCH TÍNH TỪNG CHỈ SỐ

- **Factual Accuracy:** Tỷ lệ câu trả lời trên tập hợp lệ (77 câu RAG trong bộ 100 câu) khớp `>= 40%` tiêu chí từ khóa cốt lõi và không bị từ chối nhầm.
- **Citation Faithfulness:** Chỉ tính đạt khi vừa khớp số hiệu văn bản (`so_hieu`), vừa đạt nội dung (`pass_nd`), và được kiểm chứng độc lập trên mẫu 20 câu đối chiếu đoạn gốc (`kiem_chung_citation_20_cau.py`).
- **True Abstention / False Abstention:** Tỷ lệ từ chối đúng (`THIEU_CAN_CU` + `0` trích dẫn) trên câu OOS và tỷ lệ từ chối nhầm trên câu hợp lệ.
- **Recall@K & MRR:** Đo thứ hạng tìm thấy văn bản nguồn kỳ vọng trong top-K (`K=1,3,5`).

## 7. BẢNG KẾT QUẢ STEP 5 ĐÃ ĐÓNG BĂNG (`BAT_LLM=False`, `FAISS_ACTIVE=False`)

| Bộ kiểm thử / Chỉ số | Kết quả thực tế | Ghi chú |
|---|---:|---|
| **Bộ 100 câu STEP 5** (`chay_danh_gia_step5.py`) | **93 / 100 (93.00%)** | Factual **70/77 (90.91%)**, Citation **70/77 (90.91%)**, True Abstention **19/19 (100%)**, False Abstention **1 ca**, RBAC **4/4 (100%)**, Recall@1/3/5 **93.42%/100%/100%**, MRR **0.9649**, Latency P50/P95 **112.14 / 129.05 ms**. |
| **Đối chiếu Citation gốc 20 câu** (`kiem_chung_citation_20_cau.py`) | **16 / 20 (80.0%)** | 4 ca chưa đạt: `Q26`, `Q05`, `Q43`, `Q52`. |
| **Bộ nghiệm thu V2 (60 câu đóng băng)** (`kiem_thu_nghiem_thu_cuoi_step5_v2.py`) | **22/30** OOS (`73.33%`), **28/30** Valid (`2/30 = 6.67%` FA), **25/30** Cit (`83.33%`) | Không đạt cổng `>= 85%` OOS và `<= 5%` FA trên câu hỏi OOS ngữ nghĩa sâu. |
| **Kiểm toán ngữ nghĩa 20 câu** (`kiem_toan_ngu_nghia_20_cau.py`) | **20 / 20 (100.0%)** | `0 PASS_GIA`, `0 FAIL`. |
| **Bảo mật, Nguồn chưa xác minh, Rate Limiter, FAISS Mock** | **6/6**, **4/4**, **3/3**, **5/5** | Tất cả đạt `100%`. |

## 8. PHÂN TÍCH CÁC NHÓM LỖI CÒN TỒN TẠI

1. **8 ca OOS trả lời nhầm trong bộ V2 (`FO2_OOS_02, 03, 06, 08, 11, 15, 24, 25`):** Các câu này tái sử dụng hầu hết từ khóa học vụ hợp lệ (`tín chỉ`, `điểm F`, `MOS 700`, `1710`) trong một quan hệ phi lý.
2. **2 ca hợp lệ từ chối nhầm trong bộ V2 (`FO2_VAL_25`, `FO2_VAL_29`):** Diễn đạt khác cụm từ khóa chuẩn khiến kiểm định IDF/bigram ngoại tuyến từ chối nhầm.
3. **4 ca Citation chưa đạt hoàn toàn (`Q26`, `Q05`, `Q43`, `Q52`):** Do chọn đoạn tóm tắt lân cận trong đúng tài liệu hoặc bằng chứng K74 phải suy ra gián tiếp từ Điều 2 QĐ `1710`.

## 9. PHÂN TÍCH HẠN CHẾ CỦA FAISS CHƯA HOẠT ĐỘNG VÀ GEMINI CHƯA KÍCH HOẠT

- **FAISS (`FAISS_ACTIVE=False`):** Cache Hugging Face thiếu trọng số `paraphrase-multilingual-MiniLM-L12-v2` (`modules.json` 0 byte), nên mọi kết quả STEP 5 là của **BM25 + Multi-Criteria Reranker + Answerability Guard**, **không phải Hybrid Dense+Sparse đầy đủ**.
- **Gemini Adapter (`BAT_LLM=False`):** Bộ sinh câu trả lời chỉ dùng trích xuất văn bản có cấu trúc (`BoSinhTemplateCoBan`), chưa có khả năng suy luận entailment (NLI/LLM) để bóc tách quan hệ chủ thể–hành động tinh vi.

## 10. KẾT LUẬN, ĐÓNG GÓP VÀ HƯỚNG PHÁT TRIỂN

- **Đóng góp:** Xây dựng hoàn chỉnh kiến trúc backend/frontend/PostgreSQL, cơ chế kiểm soát nguồn xác minh không rò rỉ dữ liệu nội bộ, bộ kiểm định căn cứ không hardcode đáp án, và hệ thống kiểm thử đo lường trung thực.
- **Kết luận:** Nghiệm thu STEP 5 ở mức **`CONDITIONAL PASS`**, hoàn thiện hồ sơ STEP 6, **chưa triển khai production**.
- **Hướng phát triển:** Cấp phép tải trọng số embedding về `D:\` (`HF_HOME`), tích hợp mô hình NLI nhẹ hoặc kích hoạt Gemini Free Tier khi được phê duyệt, số hóa đầy đủ toàn văn QĐ `368` và `1892`.

## 11. TÀI LIỆU THAM KHẢO & PHỤ LỤC BẰNG CHỨNG KIỂM THỬ

- **Tài liệu nội bộ:** `docs/05-testing/STEP5-QUALITY-GATE-REPORT.md`, `docs/05-testing/ket_qua_kiem_thu_step5.json`, `docs/06-documentation/STEP6-TECHNICAL-DOCUMENTATION.md`, `docs/06-documentation/STEP6-DEPLOYMENT-GUIDE.md`.
- **Mã nguồn kiểm thử có thể chạy lại:** `backend/kiem_thu/chay_danh_gia_step5.py`, `doi_soat_so_hoc_step5.py`, `kiem_chung_citation_20_cau.py`, `kiem_toan_ngu_nghia_20_cau.py`, `kiem_thu_nghiem_thu_cuoi_step5_v2.py`, `kiem_thu_faiss_adapter.py`, `kiem_tra_hoi_quy_nguon_xac_minh.py`, `kiem_tra_bao_mat_toan_dien_step5.py`, `kiem_tra_da_tien_trinh_process_pool.py`.


---

## 12. BỔ SUNG TÍNH NĂNG LIVE CHAT CÁN BỘ TƯ VẤN (CẬP NHẬT 02/12/2026)

*(Lưu ý: Toàn bộ số liệu đánh giá RAG của STEP 5 ở các mục trên được giữ nguyên ở mức `CONDITIONAL PASS` và không thay đổi.)*

### 12.1. Kiến trúc, CSDL & An toàn Bảo mật
- **Mở rộng CSDL**: Thiết kế migration cộng thêm `002_live_chat_additive.sql` nâng schema trên **PostgreSQL 16.16 Staging** từ **29 bảng lên 33 bảng** (`phien_ho_tro_truc_tiep`, `tin_nhan_ho_tro`, `ticket_ho_tro`, `trang_thai_can_bo`), giữ nguyên 29 bảng cũ và 150 Q&A (môi trường chưa migrate/production vẫn ở mức 29 bảng).
- **Đồng bộ đa tiến trình & Bảo mật**:
  - Sử dụng PostgreSQL `LISTEN/NOTIFY` qua luồng nền `threading.Thread` (`trung_tam_ws.py`), tự động báo trạng thái suy giảm `DEGRADED_SINGLE_WORKER` khi mất kết nối listener.
  - Xác thực WebSocket qua `AUTH` frame (không truyền token trên URL), kiểm tra `Origin`, không tin `role` client tự gửi, tiếp nhận phiên nguyên tử (`rowcount == 1`, `409 Conflict`), khử trùng `client_msg_id` và chống spam phân tán `10 tin / 10 giây`.
- **Giao diện người dùng & Cán bộ**: Bổ sung nút `"Gặp cán bộ tư vấn"` trong widget sinh viên (`ManHinhTroChuyen.tsx`) và Dashboard Cán bộ `/can-bo` (`BangDieuKhienCanBo.tsx`) gồm Tổng quan, Live Chat, Quản lý Tickets và Kho Tài liệu, đáp ứng Desktop và Mobile.

### 12.2. Kết quả Kiểm thử Tích hợp Live Chat (PASS trên Staging)
- **Kiểm thử 2 ngữ cảnh trình duyệt (Microsoft Edge + Playwright)**: **8/8 bước PASS**, `0` lỗi trang, `7` kết nối WS không lộ token URL ([LIVECHAT-INTEGRATION-ACCEPTANCE.md](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/LIVECHAT-INTEGRATION-ACCEPTANCE.md)).
- **Kiểm thử E2E Backend**: **6/6 PASS**; **Đa worker PostgreSQL**: **PASS**; **Frontend build (`npm run build`)**: **PASS** (`1655` modules).
- **Ảnh minh chứng thực tế**: `docs/07-live-chat/evidence/01_can_bo_login_desktop.png` đến `10_can_bo_mobile.png`, kèm bảng kiểm kê SHA-256 tại [LIVECHAT-EVIDENCE-MANIFEST.md](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/LIVECHAT-EVIDENCE-MANIFEST.md).

### 12.3. Hạn chế & Hướng Hoàn thiện Trước Production
- Chưa triển khai lên production; cần hoàn thiện HTTPS/WSS, cấu hình `WS_ALLOWED_ORIGINS`, quản lý tài khoản cán bộ chính thức và đánh giá chuyển token sang `HttpOnly` cookie nếu cần.
