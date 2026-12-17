# 01. TỔNG QUAN DỰ ÁN – UTT AI ASSISTANT

| Thuộc tính | Nội dung |
|---|---|
| **Tên dự án** | UTT AI Assistant – Trợ lý thông minh hỗ trợ hỏi đáp quy định và dịch vụ sinh viên |
| **Đơn vị chủ quản** | Trường Đại học Công nghệ Giao thông vận tải (UTT) |
| **Loại sản phẩm** | Website tích hợp Chatbot AI thông minh nổi (Floating Widget) |
| **Phiên bản tài liệu**| 1.0 – STEP 1: Đặc tả yêu cầu phần mềm (SRS) |
| **Thời lượng thực hiện** | 14 tuần |
| **Quy mô nhân sự** | 4 thành viên |
| **Trạng thái** | Baseline chính thức – Đã chuẩn hóa toàn diện |
| **Phương pháp luận** | Phát triển theo mô hình lặp (Iterative), kiến trúc RAG (Retrieval-Augmented Generation) dẫn nguồn minh bạch |

---

## 1.1. Bối cảnh dự án

Trường Đại học Công nghệ Giao thông vận tải (UTT) là trường đại học công lập đa ngành, đào tạo theo định hướng ứng dụng với quy mô hàng chục nghìn sinh viên tại nhiều cơ sở (Hà Nội, Vĩnh Phúc, Thái Nguyên). Trong quá trình học tập và rèn luyện, sinh viên thường xuyên phát sinh nhu cầu tra cứu thông tin học vụ và các dịch vụ hỗ trợ sinh viên:
- Quy chế đào tạo tín chỉ, chuẩn đầu ra ngoại ngữ, tin học, giáo dục thể chất, quốc phòng.
- Quy định và hướng dẫn đăng ký học phần, đăng ký học lại, học cải thiện, xét tốt nghiệp.
- Khung kế hoạch năm học, lịch thi, kiểm tra, hoãn thi, phúc khảo bài thi.
- Học phí, các khoản thu, thủ tục miễn giảm học phí, trợ cấp xã hội, học bổng khuyến khích.
- Công tác sinh viên: đánh giá điểm rèn luyện, nội ngoại trú, bảo hiểm y tế, cố vấn học tập.
- Quy trình thủ tục hành chính một cửa (cấp giấy xác nhận sinh viên, cấp bảng điểm, rút hồ sơ).
- Thông tin liên hệ, chức năng nhiệm vụ của các Phòng, Khoa, Trung tâm chức năng.

**Thực trạng hiện nay:**
1. **Dữ liệu phân tán và đa dạng:** Văn bản hướng dẫn, quyết định, quy chế được ban hành rải rác dưới nhiều dạng file (PDF, DOCX) qua nhiều năm, nằm ở nhiều chuyên mục trên cổng thông tin nhà trường.
2. **Nguy cơ lỗi thời:** Nhiều văn bản sửa đổi, bổ sung thay thế văn bản cũ nhưng sinh viên khó phân biệt được văn bản nào đang có hiệu lực hiện hành.
3. **Quá tải kênh hỗ trợ truyền thống:** Phòng Đào tạo, Phòng Công tác sinh viên và Cố vấn học tập thường xuyên quá tải giải đáp các câu hỏi lặp đi lặp lại vào các đợt cao điểm (đầu năm học, đăng ký tín chỉ, xét tốt nghiệp).
4. **Hạn chế của Chatbot dựa trên quy tắc (Rule-based):** Không xử lý được ngôn ngữ tự nhiên đa dạng, câu hỏi viết tắt ("đkhp", "drl", "khtn", "hp", "ctsv"), hoặc câu hỏi phức tạp kết hợp nhiều điều kiện.

Dự án **UTT AI Assistant** ra đời nhằm giải quyết triệt để bài toán này bằng cách ứng dụng công nghệ Trí tuệ nhân tạo tạo sinh kết hợp tìm kiếm tăng cường tri thức (RAG - Retrieval-Augmented Generation).

---

## 1.2. Mục tiêu dự án (Mục tiêu SMART)

1. **Kho tri thức chuẩn hóa (S - Specific, M - Measurable):** Thu thập, kiểm tra bản quyền và số hóa từ 20 đến 50 tài liệu quy chế, biểu mẫu, hướng dẫn chính thức của UTT (định dạng PDF/DOCX) vào hệ thống tri thức vector hóa và từ khóa.
2. **Hỗ trợ ngôn ngữ tự nhiên tiếng Việt chuyên sâu:** Tiếp nhận và xử lý chính xác các câu hỏi tiếng Việt tự nhiên của sinh viên, bao gồm các từ viết tắt chuyên ngành học vụ tại UTT (tỷ lệ giải nghĩa từ viết tắt đạt trên 95% trong từ điển chuẩn hóa).
3. **Truy xuất thông tin lai (Hybrid Search & Reranking):** Kết hợp tìm kiếm từ khóa (BM25) và tìm kiếm ngữ nghĩa vector (multilingual-e5-small + FAISS) cùng bước tái xếp hạng (Cross-Encoder Reranking), nâng chỉ số Recall@5 đạt tối thiểu 85% trên bộ dữ liệu kiểm thử.
4. **Dẫn chứng minh bạch (Grounding & Citation):** 100% câu trả lời khẳng định về chính sách phải có trích dẫn nguồn có thể kiểm chứng (Tên văn bản, số/ký hiệu, phiên bản, ngày ban hành, số trang PDF hoặc vị trí mục/khoản cụ thể).
5. **Chống ảo giác (Anti-Hallucination & Abstention):** Phát hiện chính xác các trường hợp không có dữ liệu trong kho tri thức hoặc văn bản mâu thuẫn; hệ thống chủ động thông báo "không đủ căn cứ xác minh" thay vì tự suy diễn nội dung, đạt độ tin cậy tuyệt đối về mặt pháp lý học vụ.
6. **Đánh giá định lượng toàn diện:** Xây dựng bộ benchmark chuẩn hóa từ 100 đến 150 câu hỏi kiểm thử (bao gồm câu có đáp án, không có đáp án, câu hỏi bẫy, câu viết tắt, câu nhiều điều kiện) để đo lường định kỳ các chỉ số Recall@K, MRR, Answer Correctness, Latency và Cost.
7. **Thời gian và nhân sự (A - Achievable, R - Relevant, T - Time-bound):** Hoàn thành toàn bộ sản phẩm và báo cáo nghiệm thu trong thời gian 14 tuần với nhóm dự án gồm 4 thành viên.

---

## 1.3. Định hướng giao diện và trải nghiệm người dùng

Hệ thống được thiết kế theo mô hình kết hợp:
1. **Cổng thông tin Web UTT độc lập:**
   - Sử dụng ngôn ngữ thiết kế, dải màu nhận diện thương hiệu của Trường Đại học Công nghệ Giao thông vận tải (Tone màu xanh dương chủ đạo kết hợp cam/trắng chuẩn nhận diện UTT).
   - Bố cục trang chủ tham chiếu cấu trúc website chính thức UTT: Topbar tiện ích, Logo Header, Thanh điều hướng (Menu), Banner truyền thông, Khối tin tức học vụ, Khối thông báo mới và Chân trang (Footer).
   - Website đóng vai trò môi trường ngữ cảnh thực tế, cung cấp thông tin liên kết và lưu trữ tiện ích.
2. **Chatbot thông minh dạng Floating Widget:**
   - Biểu tượng Chatbot nổi cố định tại góc dưới bên phải màn hình (Bottom-Right Floating Widget), tương tự cách tương tác hiện đại của Chatbot Phenikaa.
   - Hỗ trợ các trạng thái: Nút tròn mở widget kèm thông điệp chào mừng (Tooltip/Greeting Badge), mở cửa sổ chat tiêu chuẩn, phóng to cực đại (Expand/Full-modal) và thu nhỏ/đóng.
   - Giao diện chat trực quan: Danh sách câu hỏi gợi ý nhanh (Quick Prompts), bong bóng chat phân biệt rõ sinh viên và trợ lý, hiệu ứng đang phân tích/sinh văn bản (Streaming/Typing indicator).
   - **Khu vực trích dẫn độc lập (Citation Card):** Nằm ngay dưới nội dung trả lời, cho phép bấm vào để xem trích đoạn văn bản gốc và vị trí trang/khoản tương ứng.
   - Tối ưu hóa giao diện đa nền tảng (Responsive Design) tương thích hoàn hảo trên Desktop, Tablet và chuyển đổi mượt mà sang giao diện Full-screen trên thiết bị di động (Mobile).

---

## 1.4. Sản phẩm bàn giao dự kiến (Deliverables)

1. **Bộ tài liệu kỹ thuật hoàn chỉnh:**
   - Bộ tài liệu phân tích yêu cầu SRS (11 tài liệu chuyên sâu theo chuẩn công nghệ phần mềm).
   - Bộ tài liệu thiết kế kiến trúc hệ thống, thiết kế CSDL (ERD/Data Dictionary) và đặc tả API Contract (STEP 2).
   - Bộ tài liệu hướng dẫn cài đặt, vận hành và kiểm thử.
2. **Hệ thống phần mềm:**
   - Ứng dụng Frontend React + TypeScript + Tailwind CSS hoàn chỉnh, tích hợp Chatbot Widget.
   - Hệ thống Backend FastAPI (Python) cung cấp RESTful APIs quản trị tài liệu, hội thoại và kiểm thử.
   - Pipeline xử lý tài liệu Ingestion (Parser PDF/DOCX, Cleaner, Semantic Chunking, Metadata Extractor).
   - Pipeline tìm kiếm lai RAG (BM25 + FAISS Vector Index + Cross-Encoder Reranker + LLM Integration).
   - Cơ sở dữ liệu lưu trữ metadata tài liệu, lịch sử hội thoại, nhật ký kiểm thử và từ điển viết tắt.
3. **Bộ dữ liệu và thực nghiệm:**
   - Kho tri thức 20–50 văn bản quy chế, biểu mẫu chính thức của UTT có gán nhãn metadata chuẩn.
   - Từ điển viết tắt thuật ngữ học vụ UTT.
   - Bộ dữ liệu đánh giá 100–150 câu hỏi chuẩn (Benchmark Dataset) kèm ground-truth chunks và answers.
   - Báo cáo khoa học thực nghiệm so sánh định lượng các phương pháp tìm kiếm (BM25 vs. E5-Dense vs. Hybrid vs. Hybrid+Reranker).

---

## 1.5. Giả định ban đầu và Phụ thuộc

| Mã | Giả định / Phụ thuộc | Mô tả chi tiết | Phương án xử lý |
|---|---|---|---|
| **A-01** | Quyền sử dụng tài liệu UTT | Dự án được phép sử dụng các văn bản quy chế, quy định được công khai trên cổng thông tin UTT để làm kho tri thức phục vụ nghiên cứu và đồ án tốt nghiệp. | Chỉ sử dụng văn bản công khai chính thức; ghi chú rõ số hiệu, nguồn gốc từng tài liệu nạp vào hệ thống. |
| **A-02** | Dịch vụ LLM API | Hệ thống sử dụng mô hình ngôn ngữ lớn (LLM) thông qua API thương mại (OpenAI GPT-4o-mini / Google Gemini 1.5 Flash / Groq) để sinh câu trả lời tiếng Việt. | Đánh giá chi phí, hạn ngạch (rate limit), độ trễ và khả năng hiểu văn phong hành chính tiếng Việt tại STEP 2. |
| **A-03** | Tính chất hệ thống Demo | Sản phẩm là đồ án tốt nghiệp / đề tài nghiên cứu độc lập, mang tính chất thử nghiệm giải pháp công nghệ, không thay thế cổng thông tin chính thức của UTT. | Đặt Disclaimer rõ ràng trên giao diện: "Hệ thống thử nghiệm hỗ trợ tra cứu thông tin - Tham chiếu văn bản gốc khi thực hiện thủ tục". |
| **A-04** | Giới hạn tích hợp hệ thống nội bộ | Không can thiệp hoặc kết nối trực tiếp với cơ sở dữ liệu sinh viên / hệ thống đào tạo thật của Nhà trường do vấn đề bảo mật và quyền truy cập. | Hệ thống tập trung giải đáp quy chế, quy định, chính sách chung và hướng dẫn thủ tục hành chính. |
| **A-05** | Tính hợp lệ của văn bản | Một số văn bản có thể bị thay thế nhưng chưa có văn bản công bố hủy bỏ rõ ràng trên web trường. | Hệ thống áp dụng quy tắc gán nhãn trạng thái hiệu lực (`VERIFIED_ACTIVE`, `UNKNOWN`, `CONFLICTING`), tuyệt đối không tự động suy diễn hiệu lực. |

---

## 1.6. Thuật ngữ và Từ viết tắt (Glossary)

- **UTT:** Trường Đại học Công nghệ Giao thông vận tải (University of Transport Technology).
- **RAG (Retrieval-Augmented Generation):** Kỹ thuật kết hợp giữa truy xuất tài liệu liên quan trong kho tri thức và mô hình ngôn ngữ lớn để sinh câu trả lời chính xác, giảm thiểu ảo giác.
- **Chunk (Phân đoạn):** Khối văn bản nhỏ được cắt ra từ tài liệu gốc, giữ nguyên ngữ cảnh ngữ nghĩa và thông tin định vị (trang/mục).
- **Embedding:** Vector số thực nhiều chiều biểu diễn ý nghĩa ngữ nghĩa của một đoạn văn bản (sử dụng mô hình `multilingual-e5-small`).
- **FAISS (Facebook AI Similarity Search):** Thư viện mã nguồn mở chuyên dụng cho việc lưu trữ và tìm kiếm vector tương đồng mật độ cao với tốc độ mili-giây.
- **BM25 (Best Matching 25):** Thuật toán tìm kiếm thông tin xếp hạng tài liệu dựa trên tần suất xuất hiện của từ khóa truy vấn.
- **Hybrid Search:** Kỹ thuật tìm kiếm lai kết hợp điểm số giữa tìm kiếm từ khóa chính xác (BM25) và tìm kiếm ngữ nghĩa (Dense Vector Search) qua thuật toán RRF (Reciprocal Rank Fusion).
- **Reranking:** Giai đoạn chấm điểm lại danh sách ứng viên tiềm năng bằng mô hình Cross-Encoder để chọn lọc những đoạn có liên quan mật thiết nhất đưa vào ngữ cảnh cho LLM.
- **Citation (Trích dẫn):** Thông tin định danh chính xác về văn bản, số hiệu, ngày ban hành và số trang/mục chứa căn cứ trả lời.
- **Grounding (Căn cứ thực tế):** Đảm bảo mọi nội dung do LLM tạo ra đều có bằng chứng hỗ trợ trong các đoạn văn bản được cung cấp trong Context.
- **Abstention (Từ chối trả lời):** Khả năng hệ thống nhận diện việc thiếu thông tin và đưa ra thông báo từ chối lịch sự, tránh đưa ra câu trả lời phỏng đoán.

---

## 1.7. Tiêu chí thành công của dự án (Project Success Criteria)

1. **Về mặt kỹ thuật RAG:**
   - Tối thiểu 20 tài liệu văn bản UTT được xử lý và lập chỉ mục hoàn hảo.
   - Điểm Recall@5 của pipeline tìm kiếm đạt tối thiểu 85%.
   - Tỷ lệ trích dẫn chính xác (Citation Precision) đạt trên 90% đối với các câu hỏi có đáp án.
   - Tỷ lệ từ chối thành công (Abstention Accuracy) đạt trên 90% đối với các câu hỏi ngoài phạm vi hoặc không có căn cứ.
2. **Về mặt hiệu năng và độ ổn định:**
   - Thời gian tìm kiếm nội bộ (Retrieval + Rerank) p95 ≤ 3.0 giây.
   - Thời gian phản hồi toàn trình (End-to-End Latency) p95 ≤ 15.0 giây (phụ thuộc độ trễ LLM API).
   - Tỷ lệ lỗi hệ thống nội bộ (5xx Error Rate) dưới 1% trong quá trình chạy benchmark.
3. **Về mặt học thuật và đồ án:**
   - Bộ mã nguồn được tổ chức theo chuẩn Clean Architecture, tách biệt rõ ràng giữa Core, Ingestion, Retrieval, Generation và UI.
   - Toàn bộ 11 tài liệu STEP 1 và bộ tài liệu STEP 2 được hoàn thiện đồng bộ, phục vụ làm báo cáo đồ án tốt nghiệp xuất sắc.
