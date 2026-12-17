# 06. YÊU CẦU PHI CHỨC NĂNG (NON-FUNCTIONAL REQUIREMENTS - NFR)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant |
| **Giai đoạn** | STEP 1 – Đặc tả yêu cầu phần mềm |
| **Mục đích** | Xác lập các tiêu chuẩn chất lượng kỹ thuật, hiệu năng, an toàn và độ tin cậy của hệ thống |

---

## 6.1. Nhóm Yêu cầu về Hiệu năng và Độ trễ (Performance & Latency)

| Mã NFR | Tên yêu cầu | Chỉ tiêu mục tiêu ban đầu | Phương pháp kiểm chứng & Đo lường |
|---|---|---|---|
| **NFR-001** | Độ trễ thao tác giao diện | Thao tác mở/đóng widget, phóng to, bấm câu hỏi gợi ý phản hồi trong thời gian $\le 100\text{ ms}$ trên môi trường thử nghiệm tiêu chuẩn. | Sử dụng công cụ Chrome DevTools Performance Profiler đo lường thời gian dựng hình (Rendering/Layout time). |
| **NFR-002** | Độ trễ truy xuất nội bộ (Retrieval Latency) | Thời gian thực thi toàn bộ pipeline truy xuất (BM25 + FAISS + RRF + Cross-Encoder Reranker) đạt chỉ số: $p50 \le 1.0\text{ giây}$, $p95 \le 3.0\text{ giây}$ trên tập dữ liệu 20–50 tài liệu. | Ghi nhận thời gian bắt đầu và kết thúc của hàm truy xuất tại backend, đo trên 100 câu truy vấn benchmark. |
| **NFR-003** | Thời gian phản hồi toàn trình (End-to-End Latency) | Tổng thời gian từ lúc sinh viên nhấn "Gửi" đến khi nhận câu trả lời hoàn chỉnh kèm trích dẫn đạt: $p50 \le 8.0\text{ giây}$, $p95 \le 15.0\text{ giây}$ (sử dụng LLM API thương mại tiêu chuẩn). | Ghi nhận timestamp tại frontend từ lúc gửi request HTTP tới lúc nhận response JSON hoàn tất. |
| **NFR-004** | Khả năng xử lý đồng thời (Concurrency) | Hệ thống backend hỗ trợ ổn định tối thiểu 5 phiên hỏi đáp đồng thời trong môi trường thử nghiệm demo mà không xảy ra lỗi sập tiến trình. | Chạy kiểm thử tải (Load test) bằng công cụ `Locust` hoặc `k6` giả lập 5 người dùng ảo đồng thời gửi truy vấn. |
| **NFR-005** | Tốc độ xử lý tài liệu Ingestion | Thời gian phân tích, băm đoạn và lập chỉ mục hoàn chỉnh cho một tài liệu PDF 50 trang $\le 60\text{ giây}$. Quá trình chạy ngầm bất đồng bộ, không làm đơ giao diện quản trị. | Đo lường thời gian từ lúc bắt đầu tác vụ Background Task tại FastAPI đến khi tài liệu chuyển sang trạng thái `READY`. |

*Ghi chú kỹ thuật:* Các chỉ số thời gian phản hồi toàn trình phụ thuộc một phần vào tốc độ mạng Internet và độ trễ của nhà cung cấp LLM API (OpenAI / Google). Trong trường hợp API bị nghẽn mạng cục bộ, tiêu chuẩn chấp nhận dựa trên độ trễ truy xuất nội bộ (NFR-002).

---

## 6.2. Nhóm Yêu cầu về Độ tin cậy và Khả năng sẵn sàng (Reliability & Availability)

| Mã NFR | Tên yêu cầu | Nội dung đặc tả kỹ thuật |
|---|---|---|
| **NFR-006** | Cơ chế suy giảm dịch vụ có kiểm soát (Graceful Degradation) | Khi một thành phần nâng cao gặp sự cố (ví dụ: Cross-Encoder Reranker bị quá tải hoặc FAISS index bị lỗi bộ nhớ), hệ thống tự động suy giảm xuống sử dụng kết quả của BM25 hoặc Hybrid thông thường mà không làm gián đoạn việc trả lời câu hỏi của người dùng. |
| **NFR-007** | Khả năng tự phục hồi và tái tạo chỉ mục (Index Rebuildability) | Toàn bộ chỉ mục tìm kiếm (BM25 Inverted Index và FAISS Vector Index) có khả năng được tái tạo hoàn toàn tự động từ dữ liệu văn bản gốc và siêu dữ liệu lưu trữ trong PostgreSQL trong trường hợp máy chủ gặp sự cố khởi động lại. |
| **NFR-008** | Xử lý lỗi dịch vụ bên ngoài (LLM Resiliency) | Khi dịch vụ LLM API bên ngoài trả về lỗi (HTTP 429 Quota Exceeded, HTTP 500/503 Service Unavailable, Timeout), hệ thống thực hiện Retry có khoảng lùi số mũ (Exponential Backoff, tối đa 2 lần). Nếu vẫn thất bại, trả về thông báo lỗi thân thiện thay vì crash server. |
| **NFR-009** | Tính toàn vẹn của tác vụ xử lý tài liệu | Nếu một bước trong chu trình nạp tài liệu (Parser -> Clean -> Chunk -> Embed -> Index) bị lỗi, toàn bộ trạng thái tài liệu phải được đánh dấu là `FAILED` kèm lý do cụ thể. Tuyệt đối không đánh dấu trạng thái `READY` giả lập khi dữ liệu chưa được lập chỉ mục đầy đủ. |
| **NFR-010** | Tính khả dụng trong môi trường thử nghiệm | Hệ thống hoạt động ổn định với thời gian sẵn sàng (Uptime) $\ge 98\%$ trong suốt giai đoạn kiểm thử tích hợp (Tuần 12 đến Tuần 14). |

---

## 6.3. Nhóm Yêu cầu về Bảo mật và Quyền riêng tư (Security & Privacy)

| Mã NFR | Tên yêu cầu | Nội dung đặc tả kỹ thuật |
|---|---|---|
| **NFR-011** | Quản lý bí mật và khóa API an toàn (Secret Management) | Toàn bộ khóa bảo mật (LLM API Keys, Database Password, JWT Secret) phải được lưu trữ độc quyền trong biến môi trường (`.env`) trên máy chủ Backend. Tuyệt đối không hard-code khóa vào mã nguồn và không bao giờ gửi khóa API về phía Client/Frontend hoặc đẩy lên Git. |
| **NFR-012** | Phòng chống tấn công Prompt Injection từ tài liệu | Tài liệu văn bản nạp vào hệ thống được định nghĩa là dữ liệu không tin cậy (Untrusted Data). Prompt của hệ thống sử dụng cấu trúc phân tách rõ ràng (thẻ XML hoặc dấu phân định Markdown); LLM được chỉ thị nghiêm ngặt bỏ qua mọi câu lệnh can thiệp logic hệ thống nằm trong nội dung tài liệu. |
| **NFR-013** | Bảo mật tải lên tệp tin (Secure File Upload) | Kiểm tra nghiêm ngặt phần mở rộng tệp và định dạng MIME. Giới hạn kích thước tệp tối đa 20MB. Đổi tên tệp ngẫu nhiên theo UUID và lưu trữ tệp tại thư mục cách ly ngoài cây thư mục có thể thực thi mã lệnh (`non-executable directory`). |
| **NFR-014** | Kiểm soát quyền truy cập trang quản trị (Admin Authorization) | Các endpoint API quản trị tài liệu, tái lập chỉ mục và xem log hệ thống bắt buộc phải xác thực thông qua mã thông báo an toàn (Bearer JWT Token) ở tầng Backend; không dựa vào việc ẩn nút bấm trên giao diện người dùng. |
| **NFR-015** | Bảo vệ dữ liệu riêng tư và ẩn danh hóa (Data Minimization) | Hệ thống không yêu cầu sinh viên đăng nhập hay khai báo thông tin định danh cá nhân (Họ tên, Mã sinh viên, CCCD, Số điện thoại) để hỏi đáp. Dữ liệu gửi lên LLM API chỉ bao gồm câu hỏi trừu tượng và các đoạn văn bản quy chế cần thiết. |
| **NFR-016** | An toàn trong lưu trữ nhật ký (Safe Logging) | Nhật ký hệ thống (Audit Logs) tuyệt đối không ghi nhận mật khẩu, token xác thực, API Key, hoặc các nội dung câu hỏi chứa thông tin nhạy cảm của người dùng. |

---

## 6.4. Nhóm Yêu cầu về Tính chính xác và Minh bạch (Accuracy & Citation Integrity)

| Mã NFR | Tên yêu cầu | Nội dung đặc tả kỹ thuật |
|---|---|---|
| **NFR-017** | Tính toàn vẹn của trích dẫn (Citation Integrity) | 100% các trích dẫn được hiển thị trên giao diện phải trỏ chính xác về một đoạn văn bản (`chunk_id`) thực sự tồn tại trong kho dữ liệu và có mặt trong ngữ cảnh đã cung cấp cho LLM. Nghiêm cấm hoàn toàn trích dẫn giả mạo (Hallucinated Citations). |
| **NFR-018** | Khả năng truy xuất ngược nguồn gốc (Source Traceability) | Từ bất kỳ thông tin trích dẫn nào, người dùng có thể tra cứu ngược lại tên văn bản quy chế chính thức, đơn vị ban hành, số hiệu văn bản và số trang PDF gốc để kiểm chứng văn bản vật lý. |
| **NFR-019** | Tính bất biến của phiên bản văn bản (Version Immutability) | Khi một văn bản có phiên bản mới được ban hành, hệ thống lưu trữ phiên bản mới dưới dạng bản ghi độc lập. Không ghi đè hoặc xóa mất phiên bản cũ để đảm bảo tính truy vết cho các khóa sinh viên áp dụng theo quy chế cũ. |
| **NFR-020** | Khả năng tái lập kết quả đánh giá (Evaluation Reproducibility) | Mọi báo cáo kết quả thực nghiệm benchmark phải có khả năng tái lập lại chính xác với cùng tập dữ liệu câu hỏi, cùng phiên bản chỉ mục (Index Version) và cấu hình tham số đã ghi nhận. |

---

## 6.5. Nhóm Yêu cầu về Khả năng sử dụng và Tương thích (Usability & Compatibility)

| Mã NFR | Tên yêu cầu | Nội dung đặc tả kỹ thuật |
|---|---|---|
| **NFR-021** | Ngôn ngữ và Thuật ngữ nhất quán | Toàn bộ giao diện người dùng, thông điệp hướng dẫn, cảnh báo lỗi và câu trả lời của trợ lý AI sử dụng tiếng Việt chuẩn mực, văn phong sư phạm, lịch sự và đúng các thuật ngữ học vụ chuẩn của UTT. |
| **NFR-022** | Thiết kế thích ứng đa nền tảng (Responsive Design) | Giao diện hiển thị tối ưu trên các độ phân giải màn hình phổ biến: Desktop (1920x1080, 1366x768), Tablet (768px - 1024px) và Mobile (< 768px). Trên điện thoại, cửa sổ chat tự động chuyển sang chế độ Full-screen để tạo trải nghiệm gõ phím thuận tiện. |
| **NFR-023** | Tương thích trình duyệt phổ biến | Hoạt động trơn tru trên các trình duyệt web hiện đại phiên bản mới nhất: Google Chrome, Microsoft Edge, Mozilla Firefox, Apple Safari mà không bị vỡ bố cục hoặc lỗi kịch bản JavaScript. |
| **NFR-024** | Trải nghiệm tương tác trực quan | Biểu tượng Chatbot Widget nổi bật nhưng không che khuất các menu và thông tin điều hướng quan trọng của website. Cung cấp các nút thao tác nhanh: Thu nhỏ, Phóng to, Đóng, Xóa lịch sử và Thử lại khi có lỗi. |

---

## 6.6. Nhóm Yêu cầu về Khả năng tiếp cận (Accessibility)

- **NFR-025 (Độ tương phản màu sắc):** Tỷ lệ tương phản giữa chữ và nền (Contrast Ratio) đạt tối thiểu $4.5:1$ đối với văn bản thông thường theo tiêu chuẩn WCAG 2.1 cấp độ AA.
- **NFR-026 (Điều hướng bàn phím):** Người dùng có thể sử dụng hoàn toàn bàn phím (Phím Tab, Enter, Esc) để mở widget, nhập câu hỏi, gửi tin nhắn và đóng cửa sổ chat mà không bắt buộc dùng chuột.
- **NFR-027 (Thông báo trạng thái trợ năng):** Các trạng thái động (Đang tải, Lỗi, Hoàn thành) có gắn nhãn ARIA (`aria-live="polite"`, `aria-label`) để hỗ trợ các công cụ đọc màn hình cho người khiếm thị.

---

## 6.7. Nhóm Yêu cầu về Khả năng bảo trì và Phát triển (Maintainability & Extensibility)

- **NFR-028 (Kiến trúc phân tầng sạch - Clean Architecture):** Mã nguồn Backend được cấu trúc tách biệt thành các tầng: `Core` (cấu hình, tiện ích), `Ingestion` (xử lý tệp, chunking), `Retrieval` (BM25, FAISS, Rerank), `Generation` (LLM API, Prompt template) và `API` (Routers, Schemas, Dependencies).
- **NFR-029 (Cấu hình hóa linh hoạt - Configuration-driven):** Các tham số quan trọng như `CHUNK_SIZE`, `CHUNK_OVERLAP`, `TOP_K_BM25`, `TOP_K_VECTOR`, `RERANK_THRESHOLD`, `LLM_MODEL_NAME` được quản lý tập trung trong file cấu hình, có thể thay đổi mà không cần sửa mã nguồn.
- **NFR-030 (Kiểm thử tự động - Automated Testing):** Đảm bảo độ bao phủ kiểm thử tự động (Unit Tests & Integration Tests) đạt tối thiểu $70\%$ cho các module xử lý dữ liệu và logic truy xuất cốt lõi trước khi nghiệm thu.
