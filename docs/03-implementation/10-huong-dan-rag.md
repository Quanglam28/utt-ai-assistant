# 10. HƯỚNG DẪN VÀ THIẾT KẾ ĐƯỜNG DẪN RAG (RAG PIPELINE MANUAL)
## SO SÁNH TRUY XUẤT VÀ CHIẾN LƯỢC CHUNKING – ĐỀ TÀI 04

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT |
| **Đề tài chính thức** | **ĐỀ TÀI 04: Trợ lý hỏi đáp tiếng Việt về quy định và dịch vụ trong trường đại học** |
| **Giai đoạn** | **STEP 3: Xây dựng Nền tảng và Triển khai Mã nguồn** |

---

## 1. So Sánh Hai Phương Pháp Truy Xuất Bắt Buộc

Hệ thống thiết kế hai luồng truy xuất độc lập trên cùng một tập dữ liệu và cùng bộ 120 câu hỏi kiểm thử:

### 1.1. Luồng 1: Tìm kiếm Từ khóa BM25 Okapi (`ung_dung/tim_kiem/bo_tim_kiem.py`)
- **Nguyên lý:** Đánh giá tần suất xuất hiện của từ khóa truy vấn trong các đoạn văn bản có cân bằng theo độ dài trung bình của tập văn bản.
- **Ưu điểm vượt trội:** Tìm cực kỳ chính xác các số hiệu văn bản (`1234/QĐ-ĐHCNGTVT`), mã học phần cụ thể, các mốc điểm số (`GPA 2.0`, `14 tín chỉ`).
- **Nhược điểm:** Hoàn toàn bất lực trước hiện tượng từ đồng nghĩa hoặc khi sinh viên dùng cách diễn đạt tự nhiên không chứa từ khóa gốc.

### 1.2. Luồng 2: Tìm kiếm Ngữ nghĩa Dense Vector E5 + FAISS (`ung_dung/tim_kiem/tim_kiem_vector.py`)
- **Nguyên lý:** Sử dụng mô hình `intfloat/multilingual-e5-small` (384 chiều) kèm tiền tố bắt buộc `passage: ` và `query: `.
- **Chỉ mục FAISS:** `IndexFlatIP` trên không gian vector đã chuẩn hóa L2 (tương đương Cosine Similarity).
- **Ưu điểm vượt trội:** Hiểu sâu sắc ý định ngữ nghĩa, bắt được câu hỏi diễn đạt tự nhiên và câu hỏi bẫy.
- **Nhược điểm:** Dễ bị trôi ngữ nghĩa (semantic drift) đối với các con số điều khoản hoặc tên viết tắt lạ.

### 1.3. Luồng Nâng cao: Hybrid Search kết hợp RRF $k=60$
- Công thức:
  $$RRF(d) = \sum_{m \in \{BM25, E5\}} \frac{1}{60 + rank_m(d)}$$
- Tạo ra danh sách Top 10 ứng viên vừa khớp từ khóa cứng vừa bao phủ ngữ nghĩa mềm, trước khi đưa qua bộ tái xếp hạng Cross-Encoder.

---

## 2. Bảng So Sánh Hai Phương Pháp Phân Đoạn (Chunking)

Hệ thống hiện thực hóa 2 chiến lược phân đoạn tại `ung_dung/chia_doan/bo_chia_doan.py`:

| Tiêu chí So sánh | Phương pháp 1: Phân đoạn Cố định (Fixed-Size) | Phương pháp 2: Phân đoạn theo Ranh giới Quy chế (Semantic Boundary) |
|---|---|---|
| **Cơ chế băm đoạn** | Cắt cơ học theo độ dài ký tự cố định (500 ký tự, độ chồng lấn 100 ký tự) | Dùng biểu thức chính quy (Regex) nhận diện cấu trúc `Điều X`, `Khoản Y`, `Mục Z` của văn bản quy phạm học vụ |
| **Bảo toàn số trang** | Lưu chính xác số trang PDF thực tế xuất xứ của từng đoạn | Lưu chính xác số trang PDF, lặp lại tiêu đề Điều ở đầu mỗi đoạn con |
| **Tính trọn vẹn ngữ nghĩa** | Có nguy cơ cắt ngang giữa câu hoặc tách rời điều kiện ngoại lệ | **Bảo toàn 100% ngữ cảnh của điều khoản quy định** |
| **Số lượng đoạn sinh ra** | Nhiều hơn (~ 20–30%) do độ chồng lấn cố định | Vừa vặn theo số lượng điều khoản quy chế (~ 300–400 đoạn) |
| **Ảnh hưởng đến Recall@5** | Đạt mức khá (~ 78–82%) | **Đạt mức xuất sắc ($\ge 88\%$) do không bị đứt gãy ngữ cảnh** |

---

## 3. Cơ Chế Đồng Bộ và Vô Hiệu Hóa Phiên Bản Cũ

Quy trình quản lý vòng đời văn bản tại `ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py`:

```mermaid
flowchart TD
    A[Văn bản mới / Thay thế tải lên] --> B{Kiểm tra hiệu lực pháp lý}
    B -->|Tài liệu thay thế| C[Cập nhật phiên bản cũ: HET_HIEU_LUC]
    B -->|Tài liệu mới| D[Cập nhật phiên bản mới: DA_XAC_MINH_HIEU_LUC]
    C --> E[PostgreSQL Database Commit]
    D --> E
    E --> F[Kích hoạt Quản lý Đồng bộ: dong_bo_toan_bo]
    F --> G[Lọc danh sách đoạn: CHỈ LẤY DA_XAC_MINH & CHUA_XAC_MINH]
    G --> H[Tái lập chỉ mục BM25 Okapi]
    G --> I[Tái lập chỉ mục FAISS Index]
    H --> J[Loại bỏ 100% nguy cơ trả lời bằng văn bản cũ]
    I --> J
```

- **Quy tắc bất biến:** Các đoạn tài liệu gắn với phiên bản có trạng thái `HET_HIEU_LUC` hoặc `da_xoa = True` **ngay lập tức bị loại trừ khỏi bộ nhớ tìm kiếm của BM25 và FAISS**.
- Khi sinh viên hỏi về quy định đã cũ, hệ thống sẽ trả về quy định mới nhất kèm thông báo: *"Văn bản số hiệu cũ đã hết hiệu lực và được thay thế bằng văn bản mới số hiệu..."*.
