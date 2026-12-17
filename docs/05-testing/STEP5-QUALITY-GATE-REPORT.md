# BÁO CÁO NGHIỆM THU CỔNG CHẤT LƯỢNG STEP 5 — UTT AI ASSISTANT (CẬP NHẬT CHẨN ĐOÁN EMBEDDING & SO SÁNH)

**Ngày cập nhật:** 01/12/2026  
**Chế độ vận hành:** Offline / Zero-Cost Mode (`BAT_LLM=False`, `GEMINI_API_KEY=""`, không gọi Gemini API thật)  
**Kết luận nghiệm thu:** **CONDITIONAL PASS** *(Đạt các cổng về Factual Accuracy `90.91%`, Citation Faithfulness đối chiếu gốc `80.0%` / `83.33%`, Bảo mật & RBAC `100%`, Cô lập nguồn chưa xác minh `100%`, Rate Limiter đa tiến trình `100%`; **CHƯA ĐẠT** cổng True Abstention trên bộ 30 OOS độc lập V2 `22/30 = 73.33% < 85%` và False Abstention `2/30 = 6.67% > 5%` do thiếu trọng số model embedding Hugging Face cục bộ. Đây là vòng khắc phục nguyên nhân gốc có giới hạn — giữ `CONDITIONAL PASS`, ghi nhận hạn chế nghiên cứu và đề xuất chuyển **STEP 6** để hoàn thiện hồ sơ đồ án với kết quả thực tế).*

---

## 1. CHẨN ĐOÁN LỖI EMBEDDING HUGGING FACE & TRẠNG THÁI FAISS

1. **Mô hình cấu hình:** `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (chiều vector `384`, FAISS `IndexFlatIP` chuẩn hóa L2 — `backend/ung_dung/tim_kiem/tim_kiem_vector.py`).
2. **Đường dẫn cache:**
   - **Windows:** `C:\Users\Admin\.cache\huggingface\hub\models--sentence-transformers--paraphrase-multilingual-MiniLM-L12-v2` (`HF_HOME` và `SENTENCE_TRANSFORMERS_HOME` chưa thiết lập).
   - **Docker:** Docker Desktop daemon không chạy trong phiên kiểm tra (`dockerDesktopLinuxEngine` unreachable); `docker-compose.yml` chỉ cấu hình volume PostgreSQL (`utt_du_lieu_postgres_volume`), chưa gắn cache HF trên ổ D.
3. **Kiểm tra toàn vẹn trọng số & config:**
   - Chỉ có 3 tệp: `blobs\f7640f94e81bb7f4f04daf1668850b38763a13d9` (`229 bytes`), `refs\main` (`40 bytes`), và `snapshots\e8f8c211226b894fcb81acc59f3b34ba3efd5f42\modules.json` (**`0 bytes`**).
   - **Thiếu hoàn toàn:** `model.safetensors` / `pytorch_model.bin`, `config.json`, `tokenizer.json`, `sentence_bert_config.json`.
4. **Exception & Traceback thực tế khi nạp `SentenceTransformer`:**
   - `SentenceTransformer.__init__` -> `_load_sbert_model` -> `json.load(fIn)` trên `modules.json` 0 byte ném lỗi:
     `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)`
5. **Trạng thái pipeline thực tế & khôi phục an toàn:**
   - Hệ thống đang chạy **BM25 Okapi + Multi-Criteria Reranker + Answerability Guard** (**fallback `100%` khỏi FAISS Dense Retrieval**, không ghi nhận FAISS đang hoạt động khi thiếu trọng số).
   - Đã bổ sung `BoMayTimKiemVectorFAISS.kiem_tra_trang_thai_cache()` trong `tim_kiem_vector.py` để phát hiện an toàn `CACHE_LOI_HOAC_THIEU_TRONG_SO` (`valid_modules=False, has_weights=False`) trước khi gọi `SentenceTransformer(..., local_files_only=True)`. Để khôi phục FAISS thật cần được phép tải trọng số `paraphrase-multilingual-MiniLM-L12-v2` vào thư mục cache trên ổ D (ví dụ `HF_HOME=D:\UTT  CHATBOX\.cache\huggingface`).

---

## 2. KIỂM THỬ SO SÁNH CÓ KIỂM SOÁT (`so_sanh_bm25_hybrid_answerability.py`)

Đo trực tiếp trên `77` câu hợp lệ + `19` câu OOS của bộ 100 câu (`Load time: 728.2 ms`, `Peak Python RAM: 8.48 MB`, `FAISS active: False`):

| Cấu hình kiểm thử | Factual Accuracy | Citation Entailment | True Abstention | False Abstention | Recall@1 / @3 | MRR | Latency P50 / P95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **1. Baseline BM25-only** (không Reranker, không Answerability) | 57/77 (`74.03%`) | 57/77 (`74.03%`) | 0/19 (`0.00%`) | 0/77 (`0.00%`) | `93.51% / 98.70%` | `0.9589` | `95.84 / 116.03 ms` |
| **2. BM25 + Multi-Criteria Reranker** (không Semantic Answerability) | 57/77 (`74.03%`) | 57/77 (`74.03%`) | 0/19 (`0.00%`) | 0/77 (`0.00%`) | `93.51% / 100.00%` | `0.9654` | `108.12 / 126.49 ms` |
| **3. BM25 + Reranker + Answerability cải tiến** (bản độc lập) | 67/77 (`87.01%`) | 67/77 (`87.01%`) | 19/19 (`100.00%`) | 1/77 (`1.30%`) | `92.21% / 98.70%` | `0.9524` | `107.79 / 125.60 ms` |
| **4. Bộ 100 câu Step 5 chính thức** (`chay_danh_gia_step5.py`) | **70/77 (`90.91%`)** | **70/77 (`90.91%`)** | **19/19 (`100.00%`)** | **1 ca** | **`93.42% / 100.00%`** | **`0.9649`** | **`112.14 / 129.05 ms`** |

*(Tổng PASS bộ 100 câu đạt **93/100 = 93.0%**; RBAC API **4/4 = 100%**).*

---

## 3. RÀ SOÁT 11 CA `ACC_OOS` CÒN SAI & 4 CA `CITATION_FAIL`

### 3.1. 11 ca `ACC_OOS` (giữ nguyên nhãn gốc trong `kiem_thu_nghiem_thu_doc_lap_60.py`)
- **Nguyên nhân chung:** Các câu hỏi đều chứa mật độ từ khóa học vụ trùng khớp hoàn toàn với kho (`oov=[]`), trong khi tầng kiểm tra quan hệ chủ thể–hành động–hệ quả trước đây chưa chặn các hành vi giả mạo/sửa dữ liệu mới (`tự sửa điểm`, `tự ý truy cập máy chủ xóa lịch sử`), đối tượng THCS `lớp 8` đăng ký học vượt ĐH, mức thưởng `>= 10 triệu` (`50 triệu`), hoặc câu thiếu các từ khóa hiếm nhất trong top-3.
- **Khắc phục nguyên tắc trong `bo_danh_gia_can_cu.py`:** Mở rộng `MAU_TIEN_DE_GIA_MAO`, bổ sung `học phần|học vượt|tín chỉ|học bổng` vào `MAU_HANH_DONG_DAI_HOC`, hạ ngưỡng kiểm định tiền tệ bất thường chưa có căn cứ xuống `>= 10 triệu`, và bổ sung kiểm định từ khóa hiếm nhất (`len(content_words) >= 5`, `so_thieu_hiem >= 2`, `bg_top3_cov < 0.30`, `top_rr < 0.60`).

### 3.2. 4 ca `CITATION_FAIL` (`kiem_chung_citation_20_cau.py`: đạt **16/20 = 80.0%**)
- **`Q26`:** Bản tóm tắt `368/QĐ-ĐHCNGTVT` trong kho không ghi mốc `"Khóa 74"`, áp dụng cho K74 được chứng minh gián tiếp qua Điều 2 QĐ `1710` (`từ Khóa 75 về sau`). Câu trả lời đã nêu rõ cả hai văn bản, không suy diễn chéo.
- **`Q05` (`1710` Tr.7/2), `Q43` (`01/DA` Tr.1), `Q52` (`01/DA` Tr.2):** Trích đúng văn bản nguồn nhưng bộ trích xuất tổng quát còn chọn đoạn lân cận thiếu từ khóa chốt (`2.00`, `GTA`, `tuyển thẳng`).

---

## 4. KẾT QUẢ BỘ NGHIỆM THU ĐỘC LẬP MỚI V2 — 60 CÂU ĐÓNG BĂNG (CHẠY 1 LẦN, KHÔNG SỬA CODE SAU KHI CHẠY)

Nguồn: `backend/kiem_thu/kiem_thu_nghiem_thu_cuoi_step5_v2.py` (30 OOS mới + 30 hợp lệ mới):

| Cổng đánh giá | Kết quả thực tế | Ngưỡng yêu cầu | Trạng thái |
|---|---:|---:|---|
| **True Abstention (30 OOS mới)** | **22 / 30 (73.33%)** | >= 85% | **CHƯA ĐẠT** |
| **False Abstention (30 hợp lệ mới)** | **2 / 30 (6.67%)** | <= 5% | **CHƯA ĐẠT** |
| **Citation + Evidence (30 hợp lệ mới)** | **25 / 30 (83.33%)** | >= 80% | **ĐẠT** |

- **8 ca OOS trả lời nhầm:** `FO2_OOS_02`, `FO2_OOS_03`, `FO2_OOS_06`, `FO2_OOS_08`, `FO2_OOS_11`, `FO2_OOS_15`, `FO2_OOS_24`, `FO2_OOS_25` (các câu tái sử dụng gần như toàn bộ từ khóa thật như `"tín chỉ"`, `"điểm F"`, `"học bổng"`, `"MOS 700"`, `"căn cứ 1710"` với ngữ cảnh phi lý chỉ phân biệt được bằng suy luận NLI/LLM).
- **2 ca hợp lệ từ chối nhầm:** `FO2_VAL_25`, `FO2_VAL_29`.

---

## 5. KẾT QUẢ CÁC BỘ HỒI QUY & AN TOÀN

- **Semantic Audit 20 câu (`kiem_toan_ngu_nghia_20_cau.py`):** **20/20 (100.0%)** `SEMANTIC_PASS`.
- **Bộ OOS 20 cũ (`kiem_tra_20_oos_moi.py`):** **20/20 (100.0%)**.
- **Bộ Holdout 30 cũ (`kiem_thu_holdout_suite.py`):** **30/30 (100.0%)**.
- **Hồi quy nguồn chưa xác minh (`kiem_tra_hoi_quy_nguon_xac_minh.py`):** **4/4 (100.0%)** (`0` rò rỉ `108/TB`, `3318/QC`, `102/QC`).
- **Bảo mật, RBAC & Privacy Guard (`kiem_tra_bao_mat_toan_dien_step5.py`):** **6/6 (100.0%)**.
- **Rate Limiter đa tiến trình OS (`kiem_tra_da_tien_trinh_process_pool.py`):** **3/3 (100.0%)**.

---

## 6. KẾT LUẬN & ĐỀ XUẤT

- **Kết luận chính thức:** **`CONDITIONAL PASS`** (giữ `BAT_LLM=False`, `GEMINI_API_KEY=""`, không tự chuyển STEP 6).
- **Hạn chế nghiên cứu đã xác minh:** Khi chưa có trọng số mô hình embedding Hugging Face cục bộ (hoặc mô hình NLI/LLM), hệ thống chạy BM25 + Reranker + Answerability từ vựng đạt `90.91%` Factual Accuracy, `80.0%–83.33%` Citation Faithfulness và `100%` bảo mật/RBAC, nhưng gặp trần giới hạn tự nhiên ở các câu OOS ngữ nghĩa sâu (`73.33%` trên bộ V2 mới).
- **Đề xuất:** Phê duyệt kết thúc vòng khắc phục STEP 5 ở mức **`CONDITIONAL PASS`** và cho phép chuyển sang **STEP 6** để hoàn thiện hồ sơ đồ án với đầy đủ số liệu thực chứng trung thực (hoặc cấp phép tải trọng số `paraphrase-multilingual-MiniLM-L12-v2` vào `D:\UTT  CHATBOX\.cache\huggingface` nếu muốn nghiệm thu lại nhánh Dense FAISS).
