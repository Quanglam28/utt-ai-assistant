# KẾ HOẠCH TRIỂN KHAI STEP 4: THU THẬP, TRÍCH XUẤT VÀ NẠP DỮ LIỆU UTT
## DỰ ÁN UTT AI ASSISTANT – ĐỀ TÀI 04: TRỢ LÝ HỎI ĐÁP TIẾNG VIỆT VỀ QUY ĐỊNH VÀ DỊCH VỤ ĐẠI HỌC

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 4: Kế hoạch Thu thập, Trích xuất và Nạp Dữ liệu Học vụ** |
| **Căn cứ pháp lý kỹ thuật** | Phê duyệt Chốt STEP 3 (Conditional Pass) & Đề tài 04 chính thức |
| **Hệ thống áp dụng** | Docker Desktop + PostgreSQL 16 (cổng 5433) + FastAPI (cổng 8000) + React (cổng 5173) |
| **Quy ước mã nguồn** | 100% tiếng Việt không dấu (mã định danh), tiếng Việt có dấu (chú thích, tài liệu, giao diện) |

---

## 1. Mục Tiêu của STEP 4

STEP 4 tập trung toàn lực vào việc xây dựng **Kho dữ liệu học vụ thực tế** cho Trường Đại học Công nghệ Giao thông vận tải (UTT), hiện thực hóa quy trình Ingestion Pipeline từ tệp văn bản thô đến các vector nhúng và chỉ mục tìm kiếm sẵn sàng phục vụ RAG:
1. Thu thập và số hóa có hệ thống **20–50 văn bản quy chế, thông báo, quyết định, hướng dẫn chính thức của UTT**.
2. Thực hiện trích xuất nội dung văn bản tiếng Việt từ cả hai định dạng **PDF** và **DOCX**, bảo toàn tuyệt đối **số trang vật lý** và cấu trúc văn bản.
3. Chuẩn hóa siêu dữ liệu (Metadata) pháp lý và phân định rõ trạng thái xác minh hiệu lực (`CHUA_XAC_MINH` vs. `DA_XAC_MINH_HIEU_LUC`).
4. Triển khai phân đoạn văn bản theo cả 2 chiến lược (Cố định 500 ký tự và Theo cấu trúc Điều/Khoản quy phạm).
5. Lưu trữ toàn vẹn vào 16 bảng CSDL PostgreSQL 16 và đồng bộ hóa tự động vào chỉ mục từ khóa BM25 và chỉ mục vector FAISS.
6. Thiết lập quy trình kiểm tra chất lượng dữ liệu (Data Quality Gate) và kịch bản nghiệm thu trước khi chuyển sang STEP 5.

---

## 2. Phạm Vi Thực Hiện STEP 4

### 2.1. Trong Phạm vi (In-Scope)
- Thu thập tài liệu thuộc các mảng học vụ trọng tâm của UTT:
  - Quy chế đào tạo đại học theo học chế tín chỉ.
  - Hướng dẫn đăng ký học phần (ĐKHP), rút học phần, học vượt, học cải thiện.
  - Quy định thi, kiểm tra, hoãn thi, phúc khảo điểm.
  - Thông báo mức thu học phí, thời hạn nộp và hướng dẫn miễn giảm học phí diện chính sách.
  - Tiêu chuẩn xét học bổng khuyến khích học tập và đánh giá điểm rèn luyện.
  - Quy định làm Đồ án tốt nghiệp (ĐATN) / Khóa luận tốt nghiệp (KLTN).
  - Sổ tay sinh viên và thông tin liên hệ các phòng ban (ĐT, CTSV, KHTC, KT&ĐBCL, TTCNTT).
- Hỗ trợ xử lý tệp `.pdf` và `.docx`.
- Thực hiện Ingestion vào PostgreSQL 16 và chỉ mục BM25/FAISS trên máy local/container.

### 2.2. Ngoài Phạm vi (Out-of-Scope) – Tuyệt đối KHÔNG thực hiện trong STEP 4
- **Không tự tạo văn bản quy chế giả định làm dữ liệu thật của UTT**.
- **Không nạp dữ liệu cá nhân sinh viên thật** (điểm số, tài khoản ngân hàng, thông tin CCCD).
- **Không tự động coi tài liệu vừa nạp là đã xác minh hiệu lực pháp lý** (phải qua thẩm định).
- **Chưa kích hoạt Cross-Encoder Reranking** (dành cho Tuần W10).
- **Chưa kích hoạt API LLM trả phí ra ngoài internet** khi chưa có sự đồng ý của Người dùng.

---

## 3. Kiến Trúc Xử Lý Dữ Liệu (Ingestion Pipeline Architecture)

Quy trình nạp liệu 8 bước khép kín từ văn bản thô đến chỉ mục tìm kiếm:

```mermaid
flowchart TD
    A[Văn bản PDF / DOCX chính thức của UTT] --> B[Bước 1: Tiếp nhận & Kiểm tra Định dạng Tệp]
    B --> C[Bước 2: Tính mã băm SHA-256 chống trùng lặp]
    C --> D[Bước 3: Trích xuất Văn bản & Đánh dấu Số trang vật lý]
    D --> E[Bước 4: Kiểm tra Cảnh báo Scan ảnh & Làm sạch Text]
    E --> F[Bước 5: Khởi tạo Hồ sơ CSDL PostgreSQL: tai_lieu & phien_ban_tai_lieu]
    F --> G[Bước 6: Băm đoạn Chunking: Fixed 500t & Semantic Điều/Khoản]
    G --> H[Bước 7: Lưu trữ các đoạn: doan_tai_lieu & trang_tai_lieu]
    H --> I[Bước 8: Đồng bộ Chỉ mục: BM25 Okapi & Vector E5 FAISS]
    I --> J[Kho Tri thức Sẵn sàng cho Truy xuất RAG]
```

---

## 4. Cấu Trúc Thư Mục Lưu Trữ Dữ Liệu

Toàn bộ dữ liệu được tổ chức độc lập, ngăn nắp tại thư mục `du_lieu/`:

```
du_lieu/
├── tai_lieu_goc/                     # Lưu trữ các tệp gốc PDF và DOCX thu thập từ UTT
│   ├── quy_che_dao_tao/             # Quyết định, quy chế đào tạo tín chỉ
│   ├── hoc_phi_hoc_bong/            # Thông báo học phí, chính sách miễn giảm, học bổng
│   ├── khao_thi_kiem_tra/           # Quy định thi, hoãn thi, phúc khảo
│   └── so_tay_dich_vu_sv/           # Sổ tay sinh viên, biểu mẫu một cửa, liên hệ phòng ban
│
├── tai_lieu_da_xu_ly/                # Lưu trữ kết quả trích xuất văn bản thô (.json / .txt)
│   └── [ma_tai_lieu]/               # Thư mục theo UUID của từng tài liệu
│       ├── van_ban_theo_trang.json  # Nội dung text thô bóc tách theo số trang vật lý
│       └── cac_doan_băm.json        # Danh sách các đoạn đã băm kèm metadata
│
├── chi_muc_vector/                   # Nơi lưu trữ chỉ mục FAISS vật lý
│   ├── faiss_index.bin              # File nhị phân chỉ mục FAISS IndexFlatIP
│   └── faiss_id_mapping.json        # Bản đồ ánh xạ giữa faiss_id và ma_doan CSDL
│
└── bo_du_lieu_danh_gia/              # Bộ 100-150 câu hỏi kiểm thử benchmark
    ├── cau_hoi_danh_gia.py          # Bộ câu hỏi có nhãn ground-truth
    └── ket_qua_thuc_nghiem.json     # Lưu trữ số liệu Recall@5, MRR đo đạc thực tế
```

---

## 5. Quy Chuẩn Siêu Dữ Liệu (Metadata Specification)

Mỗi văn bản khi nạp vào hệ thống bắt buộc phải khai báo đầy đủ 7 trường siêu dữ liệu cốt lõi:

| Trường Siêu Dữ Liệu | Kiểu Dữ Liệu | Ràng Buộc | Ý Nghĩa Nghiệp Vụ | Ví Dụ |
|---|---|---|---|---|
| `tieu_de` | `VARCHAR(255)` | Bắt buộc | Tên chính thức của văn bản ban hành | Quy chế đào tạo đại học theo hệ thống tín chỉ |
| `so_hieu` | `VARCHAR(100)` | Unique, Bắt buộc | Số ký hiệu văn bản chính thức của UTT | 1234/QĐ-ĐHCNGTVT |
| `don_vi_ban_hanh` | `VARCHAR(100)` | Bắt buộc | Cơ quan hoặc phòng ban ký ban hành | Hiệu trưởng Trường ĐH Công nghệ GTVT |
| `nhan_phien_ban` | `VARCHAR(30)` | Bắt buộc | Ký hiệu phiên bản áp dụng | 1.0 (hoặc 2024) |
| `ngay_ban_hanh` | `DATE` | Bắt buộc | Ngày ký ban hành văn bản | 2024-08-15 |
| `ngay_hieu_luc` | `DATE` | Bắt buộc | Ngày văn bản bắt đầu có hiệu lực áp dụng | 2024-09-01 |
| `ngay_het_hieu_luc`| `DATE` | Tùy chọn | Ngày văn bản hết giá trị áp dụng | null (nếu đang áp dụng) |
| `trang_thai_hieu_luc`| `VARCHAR(30)` | Bắt buộc | Trạng thái xác minh giá trị pháp lý | `CHUA_XAC_MINH` hoặc `DA_XAC_MINH_HIEU_LUC` |

---

## 6. Mẫu Metadata Đại Diện cho 20–50 Tài Liệu UTT

Dưới đây là cấu trúc bảng siêu dữ liệu mẫu chuẩn bị cho đợt thu thập 20–50 văn bản thực tế:

| STT | Số Hiệu Văn Bản | Tiêu Đề Văn Bản Quy Định UTT | Đơn Vị Ban Hành | Ngày Ban Hành | Ngày Hiệu Lực | Trạng Thái Hiệu Lực Ban Đầu |
|:---:|---|---|---|:---:|:---:|:---:|
| **1** | `1234/QĐ-ĐHCNGTVT` | Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ | Hiệu trưởng | 2023-08-15 | 2023-09-01 | `CHUA_XAC_MINH` |
| **2** | `567/TB-ĐHCNGTVT` | Thông báo thu học phí học kỳ I năm học 2024–2025 | Phòng Kế hoạch Tài chính | 2024-08-20 | 2024-09-01 | `CHUA_XAC_MINH` |
| **3** | `890/QĐ-ĐHCNGTVT` | Quy định xét cấp học bổng khuyến khích học tập sinh viên | Hiệu trưởng | 2022-10-10 | 2022-11-01 | `CHUA_XAC_MINH` |
| **4** | `345/HD-ĐHCNGTVT` | Hướng dẫn đăng ký học phần trực tuyến trên cổng học vụ | Phòng Đào tạo | 2024-01-05 | 2024-01-10 | `CHUA_XAC_MINH` |
| **5** | `678/QĐ-ĐHCNGTVT` | Quy định công tác khảo thí, kiểm tra và thi kết thúc học phần | Hiệu trưởng | 2023-05-12 | 2023-06-01 | `CHUA_XAC_MINH` |
| **6** | `912/HD-ĐHCNGTVT` | Hướng dẫn thực hiện chế độ chính sách, miễn giảm học phí | Phòng Công tác sinh viên | 2023-09-05 | 2023-09-15 | `CHUA_XAC_MINH` |
| **7** | `234/QĐ-ĐHCNGTVT` | Quy định làm đồ án, khóa luận tốt nghiệp ngành CNTT | Hiệu trưởng | 2023-11-20 | 2023-12-01 | `CHUA_XAC_MINH` |
| **8** | `456/ST-ĐHCNGTVT` | Sổ tay sinh viên và hướng dẫn thủ tục hành chính một cửa | Phòng Công tác sinh viên | 2024-09-01 | 2024-09-01 | `CHUA_XAC_MINH` |
| ... | *(Tiếp tục cập nhật)* | *(Các quyết định, thông báo học phần, chuẩn đầu ra ngoại ngữ)* | ... | ... | ... | `CHUA_XAC_MINH` |

---

## 7. Quy Trình Thẩm Định và Xác Minh Hiệu Lực Văn Bản

Nhằm tuân thủ tuyệt đối Quy tắc nghiệp vụ BR-001 và BR-002, hệ thống áp dụng quy trình xác minh nghiêm ngặt gồm 4 bước:

1. **Bước 1: Tiếp nhận ban đầu (Ingestion):** Khi văn bản được tải lên và băm đoạn thành công, trạng thái kỹ thuật là `READY`, nhưng trạng thái hiệu lực pháp lý **bắt buộc là `CHUA_XAC_MINH`**.
2. **Bước 2: Đối chiếu và Thẩm định pháp lý (Human-in-the-loop):** Thành viên 1 (BA & Quản lý Dữ liệu) trực tiếp đối chiếu văn bản với các quyết định sửa đổi, bổ sung hiện hành của UTT.
3. **Bước 3: Phê duyệt hiệu lực:**
   - Nếu văn bản đang có hiệu lực áp dụng: Chuyển trạng thái sang **`DA_XAC_MINH_HIEU_LUC`**.
   - Nếu văn bản đã bị quyết định khác bãi bỏ: Chuyển trạng thái sang **`HET_HIEU_LUC`** và khai báo `phien_ban_thay_the_id`.
   - Nếu phát hiện quy định mâu thuẫn giữa 2 quyết định: Đặt trạng thái **`CO_MAU_THUAN`**.
4. **Bước 4: Đồng bộ chỉ mục tự động:** Module `dong_bo_chi_muc.py` sẽ lập tức loại trừ các đoạn của văn bản `HET_HIEU_LUC` khỏi bộ tìm kiếm BM25 và FAISS.

---

## 8. Checklist Kiểm Tra Dữ Liệu Sau Khi Nạp (Data Quality Checklist)

Mỗi tài liệu sau khi nạp phải vượt qua 8 tiêu chí kiểm tra chất lượng:
- [ ] **TC-1:** Tệp gốc định dạng PDF hoặc DOCX đọc được, không bị mã hóa mật khẩu bảo vệ.
- [ ] **TC-2:** Mã băm SHA-256 duy nhất, không trùng lặp với tệp đã có trong kho.
- [ ] **TC-3:** Trích xuất đầy đủ 100% số trang vật lý của tệp PDF (đối chiếu `len(pages)`).
- [ ] **TC-4:** Không có cảnh báo tệp scan ảnh rỗng text (độ dài ký tự trung bình $\ge 150$ ký tự/trang).
- [ ] **TC-5:** Băm đoạn thành công, mỗi đoạn lưu đúng `so_trang` xuất xứ và `thu_tu_doan`.
- [ ] **TC-6:** Đã ghi nhận đầy đủ 7 trường siêu dữ liệu trong bảng `phien_ban_tai_lieu`.
- [ ] **TC-7:** Đoạn văn bản đã được nạp thành công vào tập ngữ liệu của BM25 Okapi.
- [ ] **TC-8:** Vector nhúng của đoạn văn bản đã được tính toán và đưa vào FAISS IndexFlatIP.

---

## 9. Kịch Bản Kiểm Thử Kỹ Thuật Cho STEP 4

1. **Kịch bản KT-4.1: Nạp tệp PDF hợp lệ:** Tải lên tệp PDF quy chế đào tạo mẫu, kiểm tra bản ghi CSDL được tạo, số trang ghi nhận chính xác, băm đoạn bảo toàn `so_trang`.
2. **Kịch bản KT-4.2: Nạp tệp DOCX hợp lệ:** Tải lên tệp hướng dẫn dạng DOCX, kiểm tra trích xuất text các đoạn văn, ước lượng phân đoạn không bị lỗi rỗng.
3. **Kịch bản KT-4.3: Phát hiện trùng lặp tệp:** Tải lên cùng một tệp PDF lần 2, kiểm tra hệ thống phát hiện mã SHA-256 trùng khớp và từ chối nạp trùng.
4. **Kịch bản KT-4.4: Thay thế phiên bản văn bản:** Cập nhật phiên bản mới thay thế phiên bản cũ, kiểm tra trạng thái `HET_HIEU_LUC` và xác nhận BM25/FAISS không còn trả về đoạn của phiên bản cũ.
5. **Kịch bản KT-4.5: Truy xuất đối chiếu số trang:** Đặt câu hỏi tra cứu, kiểm tra câu trả lời hiển thị trích dẫn có đúng tên tệp và đúng số trang nơi chứa thông tin.

---

## 10. Tiêu Chí Nghiệm Thu STEP 4

STEP 4 chỉ được đánh giá PASS khi có bằng chứng thực tế cho 6 tiêu chí:
1. Đã thu thập và lưu trữ an toàn tối thiểu **20 văn bản quy chế chính thức của UTT** trong `du_lieu/tai_lieu_goc/`.
2. 100% văn bản được trích xuất text thành công kèm **số trang vật lý chính xác**.
3. CSDL PostgreSQL lưu trữ đầy đủ hồ sơ tài liệu, phiên bản và các đoạn văn bản.
4. Chỉ mục BM25 và FAISS được đồng bộ thành công với tập dữ liệu mới.
5. Bộ câu hỏi kiểm thử benchmark được mở rộng và đối chiếu trực tiếp với kho dữ liệu thực tế.
6. Toàn bộ kịch bản kiểm thử tự động pytest đạt **100% PASSED**.

---

## 11. Phân Công Trách Nhiệm 4 Thành Viên trong STEP 4

| Thành Viên | Vai Trò Chuyên Trách | Nhiệm Vụ Cụ Thể Trong STEP 4 |
|---|---|---|
| **Thành viên 1** | BA & Quản lý Dữ liệu | - Trực tiếp thu thập 20–50 văn bản quy chế, thông báo học vụ từ website và cổng thông tin chính thức của UTT.<br>- Lập bảng siêu dữ liệu: số hiệu, ngày ban hành, ngày hiệu lực, đơn vị ban hành.<br>- Thực hiện quy trình thẩm định hiệu lực (`DA_XAC_MINH_HIEU_LUC` vs `HET_HIEU_LUC`).<br>- Mở rộng bộ câu hỏi đánh giá benchmark lên 100–150 câu dựa trên văn bản thực tế. |
| **Thành viên 2** | Backend & Database Lead | - Quản lý CSDL PostgreSQL 16 trong Docker, giám sát bảng `tai_lieu`, `phien_ban_tai_lieu`, `doan_tai_lieu`.<br>- Hoàn thiện API upload tệp multipart và background worker xử lý nạp liệu ngầm.<br>- Đảm bảo toàn vẹn dữ liệu, không làm mất Volume CSDL khi nạp dữ liệu lớn. |
| **Thành viên 3** | AI & RAG Engineer | - Vận hành module `trich_xuat.py` (pypdf, python-docx), kiểm tra cảnh báo scan ảnh.<br>- Vận hành bộ băm đoạn `bo_chia_doan.py` (Fixed 500t vs. Điều/Khoản).<br>- Xây dựng chỉ mục vector FAISS và chỉ mục BM25 trên toàn bộ dữ liệu mới.<br>- Thực thi kịch bản đo lường Recall@5 và MRR trên tập dữ liệu thực tế. |
| **Thành viên 4** | Frontend & QA Lead | - Xây dựng giao diện trang Quản lý Tài liệu trên React (danh sách văn bản, trạng thái hiệu lực, nút tải tệp).<br>- Tối ưu hóa khối hiển thị trích dẫn nguồn trên Chatbot widget khi hiển thị dữ liệu thật.<br>- Viết các bài test kiểm thử tích hợp Ingestion Pipeline và kiểm tra checklist chất lượng dữ liệu. |
