# 09. MA TRẬN TRUY VẾT YÊU CẦU (REQUIREMENT TRACEABILITY MATRIX - RTM)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant |
| **Giai đoạn** | STEP 1 – Đặc tả yêu cầu phần mềm |
| **Mục đích** | Đảm bảo 100% Yêu cầu chức năng (FR) được ánh xạ xuyên suốt tới Use Case (UC), Quy tắc nghiệp vụ (BR), Yêu cầu phi chức năng (NFR), Tiêu chí nghiệm thu (AC) và Kịch bản kiểm thử (Test Scenario) |

---

## 9.1. Ý nghĩa và Cấu trúc Ma trận

Ma trận truy vết yêu cầu (RTM) là công cụ kiểm soát chất lượng cốt lõi trong kỹ nghệ phần mềm nhằm:
1. Chứng minh tính đầy đủ (Completeness): Không có yêu cầu nào bị bỏ sót trong quá trình thiết kế, lập trình và kiểm thử.
2. Tránh phát triển dư thừa (Gold Plating): Mọi dòng code và use case đều phải bắt nguồn từ một yêu cầu nghiệp vụ cụ thể.
3. Phân tích tác động thay đổi (Impact Analysis): Khi một yêu cầu hoặc quy tắc nghiệp vụ thay đổi, nhóm có thể xác định ngay lập tức các module, use case và kịch bản test bị ảnh hưởng.

**Quy ước mã định danh:**
- `FR-xxx`: Yêu cầu chức năng (Functional Requirement)
- `UC-xxx`: Trường hợp sử dụng (Use Case)
- `BR-xxx`: Quy tắc nghiệp vụ (Business Rule)
- `NFR-xxx`: Yêu cầu phi chức năng (Non-Functional Requirement)
- `AC-xxx`: Tiêu chí nghiệm thu (Acceptance Criteria)
- `TC-xxx`: Kịch bản kiểm thử tương ứng (Test Case / Scenario)

---

## 9.2. Bảng Ma trận truy vết yêu cầu toàn diện (Full RTM)

| Mã FR | Tên yêu cầu chức năng | Use Case (UC) | Quy tắc nghiệp vụ (BR) | Yêu cầu phi chức năng (NFR) | Tiêu chí nghiệm thu (AC) | Kịch bản kiểm thử (Test Scenario) |
|---|---|---|---|---|---|---|
| **FR-001** | Quản lý hồ sơ tài liệu và siêu dữ liệu | UC-013, UC-014 | BR-004, BR-005, BR-011, BR-012 | NFR-012, NFR-014, NFR-019 | AC-001, AC-002, AC-012 | `TC-DOC-01`: Khai báo hồ sơ văn bản với đầy đủ metadata; `TC-DOC-02`: Kiểm tra từ chối khi thiếu trường bắt buộc. |
| **FR-002** | Tiếp nhận và kiểm tra định dạng tệp | UC-013 | BR-008, BR-012 | NFR-013 | AC-001 | `TC-UPL-01`: Tải lên tệp PDF/DOCX hợp lệ; `TC-UPL-02`: Từ chối tệp >20MB; `TC-UPL-03`: Phát hiện tệp trùng mã SHA-256. |
| **FR-003** | Trích xuất nội dung và định vị cấu trúc văn bản | UC-015 | BR-008 | NFR-005, NFR-009, NFR-018 | AC-003 | `TC-EXT-01`: Trích xuất PDF giữ đúng số trang; `TC-EXT-02`: Trích xuất DOCX giữ heading; `TC-EXT-03`: Phát hiện trang scan không text. |
| **FR-004** | Làm sạch văn bản và phân đoạn ngữ nghĩa | UC-015 | BR-004, BR-008 | NFR-005, NFR-028 | AC-004 | `TC-CHK-01`: Kiểm tra ranh giới cắt Điều/Khoản; `TC-CHK-02`: Kiểm tra kích thước chunk 300–500 tokens; `TC-CHK-03`: Kiểm tra overlap 50–100 tokens. |
| **FR-005** | Quản lý từ điển viết tắt và thuật ngữ UTT | UC-003 | BR-006 | NFR-021 | AC-018 | `TC-GLO-01`: Thêm từ viết tắt hợp lệ; `TC-GLO-02`: Mở rộng từ viết tắt trong câu truy vấn; `TC-GLO-03`: Xử lý từ viết tắt mơ hồ. |
| **FR-006** | Lập chỉ mục từ khóa BM25 | UC-004, UC-015 | BR-008, BR-013 | NFR-002, NFR-007 | AC-005 | `TC-RET-01`: Tạo chỉ mục BM25 thành công; `TC-RET-02`: Truy vấn từ khóa chính xác trả về Top-K; `TC-RET-03`: Tái lập chỉ mục BM25. |
| **FR-007** | Tạo vector embedding E5 và lập chỉ mục FAISS | UC-005, UC-015 | BR-008, BR-013 | NFR-002, NFR-007, NFR-020 | AC-006 | `TC-RET-04`: Nhúng tiền tố `"passage: "` và sinh vector 384 chiều; `TC-RET-05`: Lập chỉ mục FAISS IndexFlatIP; `TC-RET-06`: Ánh xạ FAISS ID - Chunk ID. |
| **FR-008** | Tìm kiếm ngữ nghĩa theo câu hỏi người dùng | UC-005 | BR-001, BR-009 | NFR-002 | AC-006 | `TC-RET-07`: Nhúng tiền tố `"query: "`; `TC-RET-08`: Tìm kiếm câu hỏi diễn đạt đồng nghĩa (Paraphrasing) trả về đúng văn bản quy chế. |
| **FR-009** | Tìm kiếm lai kết hợp (BM25 + FAISS) | UC-006 | BR-001, BR-013 | NFR-002, NFR-006 | AC-007 | `TC-RET-09`: Hợp nhất kết quả qua RRF; `TC-RET-10`: Đánh giá Recall@5 của Hybrid Search vượt trội hơn từng nhánh đơn lẻ. |
| **FR-010** | Tái xếp hạng ứng viên với Cross-Encoder | UC-007 | BR-001, BR-013 | NFR-002, NFR-006 | AC-008 | `TC-RET-11`: Cross-Encoder chấm điểm cặp Query-Chunk; `TC-RET-12`: Đưa đoạn có căn cứ trực tiếp lên vị trí đầu; `TC-RET-13`: Fallback khi reranker timeout. |
| **FR-011** | Tiếp nhận và tiền xử lý câu hỏi qua Chatbot | UC-001, UC-002 | BR-009, BR-014 | NFR-001, NFR-015, NFR-024 | AC-014, AC-015, AC-016 | `TC-UI-01`: Mở/đóng widget mượt mà; `TC-UI-02`: Gửi câu hỏi tiếng Việt; `TC-UI-03`: Kiểm tra chặn câu hỏi rỗng và câu hỏi >500 ký tự. |
| **FR-012** | Tổng hợp ngữ cảnh và sinh câu trả lời RAG | UC-008 | BR-001, BR-008, BR-015 | NFR-003, NFR-008, NFR-012 | AC-009, AC-013 | `TC-GEN-01`: Sinh câu trả lời đúng theo Context; `TC-GEN-02`: Bỏ qua lệnh prompt injection trong tài liệu; `TC-GEN-03`: Xử lý khi LLM timeout. |
| **FR-013** | Trích dẫn và kiểm định nguồn gốc câu trả lời | UC-008, UC-011 | BR-002, BR-010 | NFR-017, NFR-018 | AC-009 | `TC-CIT-01`: Kiểm tra citation ID thuộc tập context; `TC-CIT-02`: Hiển thị đúng tên văn bản và số trang; `TC-CIT-03`: Chặn citation giả mạo. |
| **FR-014** | Xem chi tiết và đối chiếu nguồn trích dẫn gốc | UC-011 | BR-002 | NFR-018, NFR-024 | AC-009 | `TC-CIT-04`: Bấm vào Citation Card mở popover xem trích đoạn gốc; `TC-CIT-05`: Đối chiếu số trang PDF thực tế. |
| **FR-015** | Nhận diện và xử lý câu hỏi thiếu căn cứ | UC-009 | BR-001, BR-003, BR-009 | NFR-017 | AC-010 | `TC-ABS-01`: Kiểm thử 30 câu hỏi không có đáp án đều được từ chối an toàn; `TC-ABS-02`: Câu hỏi dưới ngưỡng tương đồng kích hoạt từ chối. |
| **FR-016** | Phát hiện và cảnh báo tài liệu mâu thuẫn | UC-010 | BR-005, BR-007 | NFR-017, NFR-018 | AC-011 | `TC-CNF-01`: Đặt câu hỏi thuộc phạm vi 2 văn bản khác nhau, hệ thống hiển thị cảnh báo mâu thuẫn và trích dẫn cả 2 nguồn. |
| **FR-017** | Quản lý phiên bản tài liệu và trạng thái hiệu lực | UC-014 | BR-004, BR-005, BR-011 | NFR-019 | AC-012 | `TC-VER-01`: Nạp phiên bản mới không đè bản cũ; `TC-VER-02`: Đổi trạng thái hiệu lực cần quyền admin; `TC-VER-03`: Nhãn hiệu lực `UNKNOWN` được duy trì. |
| **FR-018** | Quản lý cập nhật tài liệu và tái lập chỉ mục | UC-015 | BR-004, BR-013 | NFR-007, NFR-009 | AC-006, AC-007 | `TC-IDX-01`: Reindex một tài liệu đơn lẻ; `TC-IDX-02`: Reindex toàn bộ kho tri thức ở chế độ chạy ngầm an toàn. |
| **FR-019** | Duy trì hội thoại đa lượt có kiểm soát ngữ cảnh | UC-012 | BR-001, BR-015 | NFR-003, NFR-024 | AC-017 | `TC-CONV-01`: Hỏi câu hỏi tiếp nối ("Thế còn năm hai?"); `TC-CONV-02`: Chuyển chủ đề mới thì ngữ cảnh cũ tự động tách biệt. |
| **FR-020** | Quản lý phiên hội thoại và lịch sử chat | UC-012 | BR-014, BR-015 | NFR-015, NFR-024 | AC-017 | `TC-SESS-01`: Lưu lịch sử tin nhắn trong session; `TC-SESS-02`: Bấm nút Xóa cuộc trò chuyện xóa sạch dữ liệu cục bộ; `TC-SESS-03`: Tự hết hạn sau 24h. |
| **FR-021** | Giám sát tiến trình xử lý và trạng thái lập chỉ mục | UC-016 | BR-012 | NFR-005, NFR-009 | AC-001, AC-003 | `TC-MON-01`: Xem tiến trình nạp tệp chuyển trạng thái `QUEUED -> PROCESSING -> READY`; `TC-MON-02`: Xem thông tin lỗi khi file hỏng. |
| **FR-022** | Thu thập đánh giá phản hồi từ người dùng | UC-008 | BR-013 | NFR-024 | AC-015 | `TC-FDB-01`: Bấm Thumbs Up/Down ghi nhận vào CSDL; `TC-FDB-02`: Chặn gửi phản hồi trùng lặp trên cùng một tin nhắn. |
| **FR-023** | Quản lý bộ dữ liệu đánh giá và chạy benchmark | UC-018, UC-019, UC-020 | BR-013, BR-014 | NFR-020 | AC-018, AC-019 | `TC-BNCH-01`: Chạy benchmark tự động 100 câu; `TC-BNCH-02`: Tính toán Recall@5, MRR; `TC-BNCH-03`: Xuất báo cáo so sánh định lượng. |
| **FR-024** | Ghi nhật ký kỹ thuật, bảo mật và truy vết lỗi | UC-002, UC-015, UC-017 | BR-012, BR-014 | NFR-011, NFR-016 | AC-022 | `TC-LOG-01`: Ghi log có `request_id`; `TC-LOG-02`: Quét kiểm tra log không chứa API Key hay mật khẩu; `TC-LOG-03`: Tra cứu log lỗi. |

---

## 9.3. Phân tích Độ bao phủ (Coverage Analysis)

- **Độ bao phủ Yêu cầu chức năng (FR Coverage):** $24 / 24\ (100\%)$ yêu cầu chức năng được ánh xạ đầy đủ đến các Use Case và kịch bản kiểm thử.
- **Độ bao phủ Use Case (UC Coverage):** $20 / 20\ (100\%)$ trường hợp sử dụng đều bắt nguồn trực tiếp từ ít nhất một FR.
- **Độ bao phủ Tiêu chí nghiệm thu (AC Coverage):** $22 / 22\ (100\%)$ tiêu chí nghiệm thu được liên kết trực tiếp với các yêu cầu chức năng và phi chức năng tương ứng.
- **Không có yêu cầu "mồ côi" (Zero Orphan Requirements):** Không tồn tại bất kỳ yêu cầu nào không có phương án kiểm thử hoặc không có quy tắc nghiệp vụ bảo trợ.
