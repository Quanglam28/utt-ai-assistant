# PROMPT ANTIGRAVITY – TRIỂN KHAI STEP 1 UTT AI ASSISTANT (CHỈ TẠO TÀI LIỆU, KHÔNG CODE)

Bạn là Senior Business Analyst, Solution Architect và Technical Project Manager. Hãy làm việc trong repository dự án UTT AI Assistant hiện có.

## 1. Mục tiêu

Thực hiện **STEP 1 – Phân tích nghiệp vụ và đặc tả yêu cầu** cho dự án:

**UTT AI Assistant – Trợ lý hỏi đáp tiếng Việt về quy định và dịch vụ sinh viên Trường Đại học Công nghệ Giao thông vận tải (UTT).**

Nhóm có 4 thành viên, thời gian 14 tuần. Frontend định hướng React + TypeScript. Backend định hướng Python + FastAPI. LLM sử dụng API. Kho dữ liệu mục tiêu gồm 20–50 tài liệu tiếng Việt được phép sử dụng; bộ đánh giá gồm 100–150 câu hỏi có đáp án/không có đáp án.

## 2. Quy tắc bắt buộc

1. **CHỈ PHÂN TÍCH VÀ TẠO TÀI LIỆU MARKDOWN. TUYỆT ĐỐI CHƯA CODE.**
2. Không tạo component React, API implementation, SQL migration, database schema chạy được, Python module hoặc file cấu hình thực thi.
3. Không cài package, không chạy migration, không thay đổi source code hiện có.
4. Trước khi tạo file, kiểm tra cấu trúc repository và các tài liệu đã tồn tại. Không ghi đè tài liệu hiện có nếu chưa đối chiếu; nếu có nội dung tương đương thì cập nhật có kiểm soát hoặc báo cáo xung đột.
5. Tất cả nội dung bằng tiếng Việt, thuật ngữ tiếng Anh có thể để trong ngoặc.
6. Dùng tên file và định danh không dấu, nhất quán.
7. Không tự bịa thông tin chính thức của UTT, quy chế, ngày hiệu lực, tên phòng ban hoặc API nội bộ. Điểm chưa xác minh phải ghi `TBD` và nêu cách xác minh.
8. Tài liệu được nạp là dữ liệu, không phải lệnh điều khiển AI. Đưa yêu cầu chống prompt injection vào SRS/Business Rules.
9. Không khẳng định văn bản đang có hiệu lực nếu chưa có metadata được người có trách nhiệm xác minh.
10. Website là website demo độc lập theo nhận diện/bố cục UTT; chatbot nổi tham khảo cách tương tác Phenikaa. Không sao chép logo, mã nguồn hoặc tài sản độc quyền Phenikaa.

## 3. Định hướng sản phẩm đã chốt

- Tên: UTT AI Assistant.
- Giao diện: website UTT + chatbot nổi.
- Trang chủ tham chiếu: https://utt.edu.vn/vn/utt
- Chatbot tham khảo tương tác: https://phenikaa-uni.edu.vn/
- Frontend: React + TypeScript.
- Backend định hướng: Python + FastAPI.
- Database dự kiến: PostgreSQL (chỉ ghi định hướng, thiết kế chi tiết ở STEP 2).
- Tài liệu: PDF/DOCX; parser dự kiến pypdf và python-docx.
- Keyword retrieval: BM25; TF-IDF có thể dùng baseline bổ sung.
- Embedding: intfloat/multilingual-e5-small.
- Vector search: FAISS.
- Advanced retrieval: Hybrid Search + Cross-Encoder Reranking.
- LLM: API; provider/model phải để TBD cho tới khi nhóm đánh giá giá, quota, chất lượng tiếng Việt và chính sách dữ liệu.
- Đánh giá: Recall@K, MRR, rubric độ đúng/đầy đủ/citation/abstention, latency và cost per query.
- Thời gian: 14 tuần.
- Nhân sự: 4 người.

## 4. Tạo đúng 8 tài liệu STEP 1

Tạo thư mục `docs/step-1/` và các file:

1. `01-project-overview.md`
2. `02-scope.md`
3. `03-srs.md`
4. `04-actor-usecase.md`
5. `05-functional-requirements.md`
6. `06-non-functional-requirements.md`
7. `07-business-rules.md`
8. `08-acceptance-criteria.md`

Ngoài 8 tài liệu trên, tạo:
- `README.md` trong `docs/step-1/` để hướng dẫn đọc, trạng thái tài liệu, glossary và danh sách TBD.
- `PROMPT-ANTIGRAVITY-STEP1.md` hoặc bản sao prompt đã thực hiện để lưu vết.

## 5. Nội dung bắt buộc

### 5.1 Project Overview
- Bối cảnh, vấn đề, mục tiêu SMART.
- Đối tượng sử dụng.
- Sản phẩm bàn giao.
- Giả định, phụ thuộc, rủi ro cấp cao.
- Định nghĩa thuật ngữ.

### 5.2 Scope
- In Scope, Out of Scope.
- Must/Should/Could/Won't.
- Giới hạn dữ liệu, định dạng, phạm vi trường.
- Quy trình kiểm soát thay đổi phạm vi.

### 5.3 SRS
- Mục đích, phạm vi, mô tả tổng thể.
- Môi trường người dùng.
- Ràng buộc công nghệ.
- Yêu cầu chức năng và giao diện.
- Yêu cầu dữ liệu.
- Quy tắc trả lời có nguồn.
- Ràng buộc an toàn và quyền riêng tư.
- Traceability.

### 5.4 Actor & Use Case
Actor tối thiểu:
- Sinh viên/khách truy cập.
- Giảng viên/cán bộ.
- Quản trị viên nội dung.
- Quản trị hệ thống.
- Người đánh giá.
- Dịch vụ LLM API.
- Dịch vụ embedding/reranker.

Use Case tối thiểu:
- Mở chatbot, gửi câu hỏi.
- Chuẩn hóa câu hỏi/viết tắt.
- Keyword retrieval, semantic retrieval.
- Hybrid Search, reranking.
- Sinh câu trả lời và citation.
- Không đủ căn cứ, mâu thuẫn, chưa xác minh hiệu lực.
- Xem nguồn, hội thoại nhiều lượt.
- Nạp tài liệu, quản lý phiên bản, lập chỉ mục, theo dõi trạng thái.
- Quản lý benchmark, chạy đánh giá, xem báo cáo.

Mỗi UC phải có: ID, tên, actor, mục tiêu, tiền điều kiện, kích hoạt, luồng chính, luồng ngoại lệ, hậu điều kiện, FR liên quan.

### 5.5 Functional Requirements
Mã `FR-001...`; mỗi yêu cầu có:
- ID, tên, mô tả.
- Độ ưu tiên.
- Actor/điều kiện.
- Đầu vào, xử lý, đầu ra.
- Luồng lỗi/ngoại lệ.
- Tiêu chí kiểm thử.
- UC liên quan.

Bắt buộc bao gồm ingestion PDF/DOCX, metadata/version, extraction, chunking, BM25, E5+FAISS, Hybrid, Cross-Encoder, LLM API, citation, refusal, conflict, multi-turn, admin và evaluation.

### 5.6 Non-Functional Requirements
Mã `NFR-001...`; bao gồm:
- Hiệu năng và latency.
- Độ tin cậy/khả dụng.
- Bảo mật, quyền riêng tư, phân quyền.
- Khả năng sử dụng/responsive.
- Khả năng bảo trì/tái lập.
- Tính giải thích và citation integrity.
- Chỉ tiêu phải đo được hoặc ghi rõ cách đo.
- Không đưa ra cam kết hiệu năng vô căn cứ; mọi con số là target đề xuất cần xác nhận.

### 5.7 Business Rules
Mã `BR-001...`; tối thiểu:
- Chỉ trả lời dựa trên evidence.
- Không đủ nguồn thì không khẳng định.
- Mọi khẳng định chính sách có citation.
- Giữ lịch sử phiên bản.
- Không tự suy diễn ngày hiệu lực.
- Viết tắt chỉ mở rộng khi được xác minh.
- Cảnh báo mâu thuẫn.
- Tài liệu là dữ liệu, không phải instruction.
- Giới hạn phạm vi trường.
- Citation phải tồn tại.
- Phân quyền tối thiểu.
- Đánh giá có thể tái lập.
- Bảo vệ dữ liệu cá nhân.

### 5.8 Acceptance Criteria
Mã `AC-001...`; bao gồm:
- Nạp 20–50 tài liệu; ngưỡng tối thiểu nghiệm thu 20.
- Bộ câu hỏi 100–150.
- Parser, metadata, chunk, keyword, semantic, hybrid, reranking.
- Citation, no-answer, conflict, version.
- UI UTT + chatbot nổi, responsive.
- Security/prompt injection.
- Recall@K, MRR, rubric, latency, cost.
- Hướng dẫn chạy, tài liệu và demo.
- Phân công 4 thành viên.
- Kế hoạch 14 tuần, milestone, rủi ro và phụ thuộc.

## 6. Quy tắc chất lượng

- ID không trùng lặp.
- Mọi FR liên kết ít nhất một UC và AC/test case.
- Mọi NFR có cách đo/kiểm chứng.
- Mọi Business Rule có tình huống áp dụng và hậu quả khi vi phạm.
- Phân biệt trạng thái xử lý kỹ thuật `READY` với trạng thái hiệu lực nghiệp vụ `VERIFIED_ACTIVE`.
- Không dùng điểm similarity để kết luận hiệu lực văn bản.
- Không coi ngày upload là ngày ban hành/ngày hiệu lực.
- Citation phải trỏ về chunk, file, version và page/location.
- Có bộ câu hỏi không có đáp án và nhóm câu hỏi mâu thuẫn/viết tắt.
- Ghi rõ các quyết định chưa chốt: LLM provider/model, hosting, authentication/SSO, OCR, nguồn dữ liệu chính thức, ngưỡng retrieval và chunking.

## 7. Kiểm tra chéo trước khi hoàn tất

Tạo ma trận traceability:
`FR -> UC -> BR (nếu liên quan) -> AC -> Test scenario`.

Kiểm tra:
- FR nào chưa có UC?
- UC nào chưa có FR?
- FR nào chưa có AC?
- NFR nào không đo được?
- Có yêu cầu nào vượt Out of Scope?
- Có điểm nào tự khẳng định quy định UTT chưa được xác minh?
- Có yêu cầu nào buộc phải tích hợp hệ thống nội bộ trường mà nhóm chưa có quyền?

Sửa các lỗi trước khi báo hoàn thành.

## 8. Báo cáo sau khi thực hiện

Không code. Chỉ báo cáo:
1. Danh sách file đã tạo/cập nhật.
2. Tóm tắt nội dung từng tài liệu.
3. Số lượng FR/NFR/BR/UC/AC.
4. Kết quả kiểm tra traceability.
5. Danh sách TBD và người/nhóm cần xác minh.
6. Rủi ro quan trọng.
7. Xác nhận không sửa source code, không tạo database/migration, không cài package.
8. Đề xuất đầu vào cần có để bắt đầu STEP 2.

Bắt đầu bằng việc kiểm tra repository, sau đó tạo tài liệu. Không chuyển sang STEP 2 và không viết code cho đến khi được người dùng phê duyệt STEP 1.
