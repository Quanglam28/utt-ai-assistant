# 02. PHẠM VI VÀ GIỚI HẠN DỰ ÁN (SCOPE SPECIFICATION)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant |
| **Giai đoạn** | STEP 1 – Đặc tả yêu cầu phần mềm |
| **Mục đích** | Xác lập ranh giới rõ ràng giữa các hạng mục cam kết thực hiện (In Scope) và các hạng mục không thực hiện (Out of Scope) |

---

## 2.1. Hạng mục Trong phạm vi (In Scope)

Dự án UTT AI Assistant tập trung vào 4 nhóm hạng mục cốt lõi:

### Nhóm A – Giao diện Người dùng và Trải nghiệm Trợ lý (UI/UX)
1. **Trang chủ Cổng thông tin UTT (Demo Portal):**
   - Thiết kế giao diện hiện đại, responsive, tái hiện bố cục nhận diện website UTT: Thanh tiện ích (Topbar), Đầu trang có Logo UTT (Header), Thanh điều hướng (Menu), Banner truyền thông, Khối tin tức hoạt động, Khối thông báo học vụ và Chân trang (Footer).
   - Đóng vai trò là ngữ cảnh thực tế của môi trường sinh viên tra cứu thông tin.
2. **Chatbot Widget nổi (Floating Assistant):**
   - Biểu tượng Chatbot nổi cố định tại góc dưới bên phải màn hình (Bottom-Right Widget).
   - Trạng thái thu nhỏ với bong bóng chào đón (Greeting Badge), mở cửa sổ tương tác chuẩn, phóng to kích thước lớn (Expanded View) và đóng cửa sổ.
   - Hộp thoại hỏi đáp: Hỗ trợ Markdown, hiển thị tin nhắn người dùng và trợ lý, trạng thái loading/streaming khi AI đang xử lý.
   - Gợi ý câu hỏi nhanh (Quick Prompts) phân loại theo các chủ đề: Đào tạo, Học phí, Điểm rèn luyện, Lịch thi, Thủ tục hành chính.
   - Thẻ hiển thị nguồn trích dẫn (Citation Cards): Cho phép người dùng bấm vào để xem chi tiết tên tài liệu, số hiệu, ngày ban hành và số trang/vị trí điều khoản trích dẫn.
3. **Trang quản trị tài liệu cơ bản (Admin Document Portal):**
   - Giao diện dành cho người quản trị nội dung xem danh mục văn bản đã nạp, kiểm tra trạng thái xử lý/lập chỉ mục (Processing / Ready / Failed) và xem chi tiết metadata.

### Nhóm B – Xử lý Tài liệu và Quản lý Tri thức (Document Ingestion & Knowledge Management)
1. **Tiếp nhận và xác thực tệp tài liệu:**
   - Hỗ trợ định dạng tệp PDF và DOCX (dung lượng tối đa 20MB/file).
   - Kiểm tra mã băm checksum (SHA-256) chống trùng lặp file.
2. **Khai báo và quản lý siêu dữ liệu (Metadata Management):**
   - Bắt buộc ghi nhận: Mã định danh tài liệu (`document_id`), Tên văn bản, Loại văn bản (Quy chế / Hướng dẫn / Thông báo / Biểu mẫu), Cơ quan/Đơn vị ban hành (Hiệu trưởng / Phòng Đào tạo / Phòng CTSV...), Số ký hiệu văn bản, Phiên bản (`version_label`), Ngày ban hành, Ngày hiệu lực, Trạng thái hiệu lực nghiệp vụ (`VERIFIED_ACTIVE`, `VERIFIED_INACTIVE`, `UNKNOWN`, `CONFLICTING`), Phạm vi áp dụng (Khóa đào tạo, Hệ đào tạo).
3. **Trích xuất nội dung văn bản (Extraction):**
   - Trích xuất văn bản từ PDF giữ nguyên cấu trúc số trang gốc (Page Numbering).
   - Trích xuất văn bản từ DOCX giữ nguyên cấu trúc phân đoạn và tiêu đề (Headings, Paragraphs).
   - Phát hiện các trang scan/ảnh không có văn bản và gắn cờ cảnh báo lỗi trích xuất.
4. **Làm sạch và Phân đoạn văn bản (Text Cleaning & Semantic Chunking):**
   - Loại bỏ ký tự rác, chuẩn hóa khoảng trắng, dấu ngắt dòng.
   - Phân đoạn thông minh bảo toàn tính toàn vẹn của Điều, Khoản, Điểm; cấu hình kích thước đoạn (Chunk size ~ 300 - 500 tokens) và độ gối đầu (Chunk overlap ~ 50 - 100 tokens).
   - Gắn nhãn định danh duy nhất (`chunk_id`) kèm siêu dữ liệu đầy đủ cho từng đoạn văn.
5. **Từ điển chuẩn hóa viết tắt và thuật ngữ UTT:**
   - Xây dựng bảng tra cứu từ viết tắt thường gặp của sinh viên UTT: ĐKHP, ĐRL, KHTN, CTSV, TN, TT, KTX, BHYT, KTTĐ, CBHD...
   - Mở rộng câu truy vấn có kiểm soát mà không làm biến dạng ý định câu hỏi gốc.

### Nhóm C – Truy xuất Thông tin và Sinh câu trả lời (Hybrid Search & RAG Generation)
1. **Truy xuất từ khóa cơ sở (Keyword Retrieval):**
   - Xây dựng chỉ mục BM25 (hoặc TF-IDF đối chiếu) trên toàn bộ kho chunk.
   - Tách từ tiếng Việt chuẩn hóa, trả về Top-K ứng viên kèm điểm số BM25.
2. **Truy xuất ngữ nghĩa vector (Dense Vector Retrieval):**
   - Tạo vector embedding cho từng chunk sử dụng mô hình mã nguồn mở hàng đầu tiếng Việt: `intfloat/multilingual-e5-small`.
   - Lưu trữ và truy vấn tương đồng cosine bằng thư viện FAISS (Facebook AI Similarity Search).
3. **Tìm kiếm lai (Hybrid Search):**
   - Kết hợp kết quả từ hai luồng BM25 và FAISS Vector Search thông qua thuật toán Reciprocal Rank Fusion (RRF) hoặc weighted scoring.
4. **Tái xếp hạng nâng cao (Cross-Encoder Reranking):**
   - Áp dụng mô hình Cross-Encoder để chấm điểm độ tương đồng trực tiếp giữa cặp `(Câu hỏi, Đoạn văn bản)`.
   - Chọn lọc Top-N đoạn có độ liên quan cao nhất (Top 3 - Top 5) đưa vào ngữ cảnh Prompt cho LLM.
5. **Tạo lập Prompt và Sinh câu trả lời qua LLM API:**
   - Xây dựng cấu trúc Prompt nghiêm ngặt (System Instruction): Phân định rõ ràng giữa chỉ thị của hệ thống và dữ liệu tham khảo (Context) nhằm chống Prompt Injection từ văn bản.
   - Tích hợp mô hình ngôn ngữ lớn qua API (OpenAI GPT-4o-mini / Google Gemini 1.5 Flash / Groq).
   - Cơ chế bắt buộc LLM chỉ trả lời dựa trên các dữ kiện có trong Context; trích xuất chính xác `citation_id`.
6. **Xử lý các tình huống đặc biệt:**
   - Trường hợp không có dữ liệu hoặc độ tương đồng dưới ngưỡng: Hệ thống kích hoạt cơ chế từ chối trả lời (Abstention) lịch sự.
   - Trường hợp văn bản có thông tin mâu thuẫn hoặc chưa xác minh hiệu lực: Hiển thị cảnh báo rủi ro cho sinh viên.
7. **Hội thoại đa lượt (Multi-turn Conversation):**
   - Duy trì ngữ cảnh hội thoại ngắn trong phiên làm việc (Session), hỗ trợ sinh viên đặt câu hỏi tiếp nối ("Thế còn năm thứ hai thì sao?", "Hạn nộp là khi nào?").

### Nhóm D – Đánh giá Định lượng và Báo cáo Nghiệm thu (Benchmarking & Evaluation)
1. **Bộ câu hỏi đánh giá chuẩn:**
   - Xây dựng bộ dữ liệu 100 đến 150 câu hỏi kiểm thử bao gồm: Câu hỏi trực tiếp, câu hỏi có từ viết tắt, câu hỏi phức hợp nhiều đoạn, câu hỏi kiểm tra phiên bản văn bản, câu hỏi mâu thuẫn, và nhóm câu hỏi ngoài phạm vi/không có đáp án.
2. **Đo lường định lượng:**
   - Đo lường hiệu năng truy xuất: Recall@K, MRR (Mean Reciprocal Rank).
   - Đo lường chất lượng câu trả lời theo rubric chuẩn 5 tiêu chí: Độ chính xác, Độ đầy đủ, Tính chính xác của trích dẫn, Tính đúng đắn của phiên bản, Khả năng từ chối khi thiếu căn cứ.
   - Đo lường chỉ số kỹ thuật: Thời gian phản hồi (p50, p95), chi phí API trên mỗi lượt truy vấn (Cost per Query).
   - So sánh định lượng giữa 4 kiến trúc: BM25 thuần túy, Dense Vector thuần túy, Hybrid Search (BM25 + FAISS), và Hybrid Search kết hợp Cross-Encoder Reranker.

---

## 2.2. Hạng mục Ngoài phạm vi (Out of Scope)

Các hạng mục sau đây **tuyệt đối không thuộc phạm vi cam kết** của dự án UTT AI Assistant trong đợt triển khai 14 tuần này:

1. **Không thay thế Cổng thông tin chính thức của UTT:**
   - Website sản phẩm là môi trường mô phỏng (Demo Portal) phục vụ đồ án và thử nghiệm giải pháp, không có giá trị pháp lý thay thế trang chủ `utt.edu.vn`.
2. **Không tự động thực hiện các giao dịch nghiệp vụ đào tạo thật:**
   - Hệ thống không có chức năng đăng ký học phần tự động, không thu tiền học phí, không cấp bảng điểm điện tử thật và không duyệt đơn xin nghỉ học của sinh viên.
3. **Không tích hợp dữ liệu cá nhân sinh viên và CSDL đào tạo nội bộ:**
   - Hệ thống không kết nối trực tiếp với CSDL quản lý sinh viên của UTT; không tra cứu điểm thi cá nhân, số chứng minh nhân dân/CCCD, nợ môn cụ thể của từng cá nhân nếu chưa được Nhà trường cấp quyền truy cập và API an toàn.
4. **Không đưa ra kết luận pháp lý có tính ràng buộc thay Ban Giám hiệu / Phòng chức năng:**
   - Mọi câu trả lời của AI chỉ mang tính chất tham khảo, hướng dẫn sinh viên tìm đến đúng văn bản và đầu mối xử lý.
5. **Không tự động kết luận hiệu lực văn bản dựa trên suy đoán AI:**
   - AI không tự ý phán đoán một văn bản là "còn hiệu lực" hay "hết hiệu lực" nếu siêu dữ liệu văn bản đó chưa được người quản trị kiểm chứng.
6. **Không tự huấn luyện (Pre-train) mô hình nền tảng từ đầu:**
   - Không đào tạo mô hình Foundation LLM từ đầu do vượt quá nguồn lực tính toán và thời gian của đồ án tốt nghiệp; sử dụng API của các nhà cung cấp uy tín.
7. **Không cam kết hỗ trợ mọi loại tài liệu phức tạp (Scan kém chất lượng, chữ viết tay):**
   - Giai đoạn này tập trung vào tệp PDF gốc (Born-digital PDF) và DOCX chuẩn. Tài liệu scan ảnh mờ nhạt, biểu bảng lồng nhau phức tạp không thuộc phạm vi xử lý tối ưu.
8. **Không tích hợp hệ thống xác thực một lần (SSO) UTT:**
   - Không can thiệp vào tài khoản Microsoft Office 365 / Google Workspace nội bộ của trường UTT. Giao diện quản trị viên sử dụng cơ chế xác thực nội bộ (Local JWT / Session).

---

## 2.3. Phân định ưu tiên theo mô hình MoSCoW

| Mức độ | Ý nghĩa | Các hạng mục chức năng & kỹ thuật |
|---|---|---|
| **Must Have**<br>*(Bắt buộc phải có để nghiệm thu)* | Nếu thiếu một trong các tính năng này thì dự án bị coi là không hoàn thành | - Nạp và trích xuất tối thiểu 20 văn bản PDF/DOCX UTT có cấu trúc.<br>- Quản lý siêu dữ liệu và trạng thái văn bản.<br>- Lập chỉ mục BM25 và chỉ mục vector FAISS với `multilingual-e5-small`.<br>- Triển khai Pipeline RAG sinh câu trả lời tiếng Việt dẫn nguồn trang/văn bản chính xác.<br>- Cơ chế từ chối khi không có căn cứ (Abstention).<br>- Giao diện Website UTT kèm Floating Chatbot Widget.<br>- Bộ benchmark 100–150 câu hỏi và báo cáo đo lường Recall@K, MRR, Rubric.<br>- Tài liệu kỹ thuật hoàn chỉnh. |
| **Should Have**<br>*(Nên có nếu không gặp trở ngại lớn)* | Tăng cường chất lượng vượt trội cho giải pháp | - Tìm kiếm lai Hybrid Search kết hợp BM25 + FAISS qua RRF.<br>- Tái xếp hạng Cross-Encoder Reranking trước khi nạp Context.<br>- Từ điển viết tắt thuật ngữ sinh viên UTT.<br>- Quản lý phiên hội thoại đa lượt (Multi-turn Conversation).<br>- Bảng điều khiển quản trị tài liệu (Admin Document Dashboard). |
| **Could Have**<br>*(Có thể làm nếu dư thời gian)* | Tính năng mở rộng nâng cao trải nghiệm | - Xử lý OCR cho tài liệu PDF scan mức độ nhẹ bằng Tesseract/EasyOCR.<br>- Chức năng đánh giá hữu ích / không hữu ích (Thumbs Up/Down) trên từng câu trả lời.<br>- Xuất kết quả hội thoại ra file PDF.<br>- Gợi ý các câu hỏi liên quan sau mỗi lượt trả lời. |
| **Won't Have**<br>*(Không thực hiện trong giai đoạn này)* | Rõ ràng nằm ngoài phạm vi 14 tuần | - Tích hợp SSO với tài khoản sinh viên UTT.<br>- Đăng ký môn học tự động, nộp học phí trực tuyến.<br>- Tự động huấn luyện lại mô hình (Fine-tuning LLM).<br>- Triển khai Production chính thức trên hạ tầng máy chủ nội bộ UTT. |

---

## 2.4. Quy trình kiểm soát thay đổi phạm vi (Scope Change Control Process)

Nhằm đảm bảo tiến độ khắt khe 14 tuần của 4 thành viên, mọi đề xuất thay đổi phạm vi phải tuân thủ nghiêm ngặt quy trình 4 bước:

1. **Đề xuất thay đổi (Change Request - CR):**
   - Thành viên đưa ra yêu cầu phải lập phiếu đề xuất nêu rõ: Lý do thay đổi, tính cấp thiết, và phân loại theo MoSCoW.
2. **Đánh giá tác động (Impact Analysis):**
   - Phân tích tác động tới: Kiến trúc hệ thống, CSDL, Pipeline AI, Khối lượng công việc của từng thành viên và rủi ro trễ mốc 14 tuần.
3. **Phê duyệt tập thể (Approval):**
   - Bắt buộc có sự đồng thuận của cả 4 thành viên trong nhóm.
   - Nguyên tắc bất di bất dịch: **Chỉ chấp nhận thêm tính năng mới nếu một tính năng Should/Could tương đương được loại bỏ hoặc tinh giản, tuyệt đối không làm ảnh hưởng các mục tiêu Must Have.**
4. **Cập nhật tài liệu (Documentation Update):**
   - Mọi thay đổi được phê duyệt phải được ghi nhận vào Nhật ký thay đổi (Change Log) tại SRS và cập nhật lại Ma trận truy vết (RTM).
