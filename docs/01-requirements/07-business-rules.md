# 07. QUY TẮC NGHIỆP VỤ VÀ QUY TẮC DỮ LIỆU (BUSINESS RULES)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant |
| **Giai đoạn** | STEP 1 – Đặc tả yêu cầu phần mềm |
| **Mục đích** | Xác định các quy tắc nghiệp vụ bất biến, các ràng buộc dữ liệu pháp lý và nguyên tắc ứng xử của AI |

---

## 7.1. Danh mục Quy tắc nghiệp vụ cốt lõi (Core Business Rules)

| Mã BR | Tên quy tắc nghiệp vụ | Định nghĩa chi tiết | Tình huống áp dụng | Hậu quả khi vi phạm |
|---|---|---|---|---|
| **BR-001** | Chỉ trả lời dựa trên căn cứ thực tế (Grounding Only) | Mọi câu trả lời mang tính khẳng định về quy chế, thời hạn, thủ tục, học phí bắt buộc phải dựa trên dữ liệu trích xuất từ kho tri thức UTT. | Toàn bộ các câu hỏi học vụ gửi đến hệ thống. | Hệ thống sinh thông tin sai lệch (Hallucination), gây hậu quả học tập nghiêm trọng cho sinh viên. |
| **BR-002** | Bắt buộc có trích dẫn nguồn (Mandatory Citation) | Mọi câu trả lời được phân loại là `ANSWERED` bắt buộc phải kèm ít nhất một trích dẫn hợp lệ trỏ tới văn bản nguồn cụ thể. | Mọi phản hồi chính thức của Chatbot. | Câu trả lời bị hệ thống đánh giá là không đạt chuẩn (Fail QA) và gắn cờ cảnh báo thiếu căn cứ. |
| **BR-003** | Thiếu căn cứ phải từ chối (Safe Abstention) | Khi độ tương đồng của văn bản tìm được dưới ngưỡng tin cậy hoặc câu hỏi không có trong kho, hệ thống phải thông báo không đủ căn cứ và hướng dẫn liên hệ đơn vị chuyên môn. | Câu hỏi ngoài phạm vi, câu hỏi về dữ liệu chưa nạp. | Sinh viên ngộ nhận thông tin suy đoán là quy định chính thức của trường. |
| **BR-004** | Bảo toàn tính bất biến của phiên bản cũ (Version Preservation) | Văn bản quy chế cũ khi có văn bản mới sửa đổi/bổ sung không được phép xóa bỏ hoặc ghi đè, mà phải lưu trữ riêng biệt kèm nhãn phiên bản và quan hệ liên kết. | Quá trình nạp và cập nhật tài liệu của Quản trị viên. | Mất lịch sử quy chế áp dụng cho sinh viên các khóa cũ đang theo học theo chương trình trước đó. |
| **BR-005** | Hiệu lực văn bản phải do con người xác minh (Human-Verified Validity) | Trạng thái hiệu lực của văn bản quy chế (`VERIFIED_ACTIVE`, `VERIFIED_INACTIVE`) chỉ được công nhận khi có sự xác nhận của Quản trị viên con người; AI không được tự ý kết luận hiệu lực. | Khai báo metadata và hiển thị câu trả lời. | Áp dụng nhầm văn bản đã hết hiệu lực pháp lý vào giải đáp sinh viên. |
| **BR-006** | Kiểm soát mở rộng từ viết tắt (Controlled Abbreviation) | Chỉ thực hiện mở rộng câu truy vấn đối với các từ viết tắt đã được định nghĩa trong Từ điển thuật ngữ UTT đã phê duyệt; từ viết tắt mơ hồ phải giữ nguyên câu gốc. | Bước tiền xử lý câu hỏi sinh viên. | Mở rộng sai ý định câu hỏi (ví dụ: hiểu nhầm "TT" là "Thông tin" hay "Thực tập"). |
| **BR-007** | Minh bạch khi phát hiện mâu thuẫn (Conflict Disclosure) | Khi phát hiện hai văn bản quy định khác nhau về cùng một vấn đề mà chưa có văn bản bãi bỏ xác nhận, hệ thống phải nêu rõ quan hệ mâu thuẫn và khuyến nghị sinh viên xác minh. | Các câu hỏi liên quan đến quy chế chuyển tiếp giữa các năm học. | Sinh viên thực hiện sai quy trình do chỉ nhận được thông tin từ một nguồn đơn lẻ. |
| **BR-008** | Tài liệu là dữ liệu, không phải chỉ thị (Data Isolation) | Toàn bộ nội dung tài liệu trích xuất được coi là dữ liệu thô (Untrusted Data), tuyệt đối không cho phép tài liệu ghi đè Prompt hệ thống hoặc quy tắc bảo mật. | Bước tạo Prompt và gọi LLM API. | Hệ thống bị tấn công Prompt Injection, rò rỉ dữ liệu hoặc thay đổi hành vi trợ lý. |
| **BR-009** | Giới hạn phạm vi thẩm quyền UTT (Scope Confinement) | Trợ lý chỉ giải đáp các vấn đề thuộc phạm vi hoạt động, đào tạo và dịch vụ của Trường Đại học Công nghệ GTVT; từ chối tư vấn các vấn đề nằm ngoài thẩm quyền. | Toàn bộ truy vấn của người dùng. | Đưa ra thông tin sai lệch ngoài chức năng, nhiệm vụ của trường. |
| **BR-010** | Tính toàn vẹn của mã trích dẫn (Citation Integrity) | Mã định danh trích dẫn (`citation_id`) trả về cho người dùng bắt buộc phải thuộc danh sách các đoạn văn bản (`chunk_id`) thực tế đã đưa vào ngữ cảnh Prompt của lượt gọi đó. | Tầng kiểm soát logic trước khi trả về Client. | Hiển thị trích dẫn giả mạo (Phantom Citation). |
| **BR-011** | Thời điểm tải lên không phải ngày hiệu lực (Upload ≠ Effective) | Ngày tệp tin được tải lên hệ thống hoàn toàn độc lập với Ngày ký ban hành và Ngày có hiệu lực pháp lý của văn bản. | Phân tích cú pháp và hiển thị thông tin văn bản. | Sai lệch thời điểm áp dụng quy chế học vụ. |
| **BR-012** | Phân quyền tối thiểu cho quản trị (Least Privilege) | Chỉ tài khoản có vai trò Quản trị viên nội dung (ACT-03) hoặc Quản trị hệ thống (ACT-04) mới được phép nạp văn bản, sửa metadata và kích hoạt lập chỉ mục. | Toàn bộ các API quản trị backend. | Rò rỉ quyền can thiệp vào kho tri thức pháp lý của nhà trường. |
| **BR-013** | Khả năng tái lập kết quả đánh giá (Evaluation Reproducibility) | Mọi báo cáo kết quả kiểm thử định lượng phải lưu trữ đầy đủ: Phiên bản tập câu hỏi, phiên bản chỉ mục, phiên bản mô hình embedding và cấu hình tham số. | Module chạy benchmark tự động. | Không thể thẩm định và đối chứng kết quả nghiên cứu khoa học. |
| **BR-014** | Tối thiểu hóa dữ liệu cá nhân (Privacy Minimization) | Hệ thống không lưu trữ, không yêu cầu và không truyền tải thông tin định danh cá nhân nhạy cảm của sinh viên lên các dịch vụ AI bên ngoài. | Tầng tiếp nhận câu hỏi và gọi LLM API. | Vi phạm quy định về bảo vệ dữ liệu cá nhân theo pháp luật hiện hành. |
| **BR-015** | Trách nhiệm pháp lý của nội dung tư vấn (Legal Disclaimer) | Mọi câu trả lời của Trợ lý AI đều mang tính chất hướng dẫn và hỗ trợ tra cứu; không thay thế quyết định hành chính chính thức bằng văn bản của Ban Giám hiệu UTT. | Hiển thị chân trang Chatbot và câu trả lời. | Phát sinh tranh chấp pháp lý giữa sinh viên và Nhà trường. |

---

## 7.2. Phân định rõ Trạng thái Kỹ thuật và Trạng thái Hiệu lực Nghiệp vụ

Một trong những lỗi nghiêm trọng nhất trong các hệ thống RAG hành chính là **đánh đồng trạng thái xử lý kỹ thuật của tệp tin với trạng thái hiệu lực pháp lý của văn bản**. UTT AI Assistant phân định tuyệt đối hai nhóm trạng thái này:

### 7.2.1. Trạng thái Kỹ thuật của Tệp tin (Technical Processing Status)
Phản ánh tiến trình xử lý trong Ingestion Pipeline:
- `DRAFT`: Hồ sơ tài liệu mới được tạo, tệp mới tải lên, chưa bắt đầu xử lý.
- `PROCESSING`: Đang trong tiến trình trích xuất text, băm đoạn hoặc sinh vector embedding.
- `READY`: Quá trình trích xuất, phân đoạn và nạp vào chỉ mục BM25/FAISS thành công 100%. Tệp đã sẵn sàng về mặt dữ liệu kỹ thuật để tìm kiếm.
- `FAILED`: Quá trình xử lý kỹ thuật thất bại (tệp lỗi, tệp scan không có text, lỗi thư viện). Tệp không tham gia vào chỉ mục tìm kiếm.

### 7.2.2. Trạng thái Hiệu lực Nghiệp vụ của Văn bản (Business Validity Status)
Phản ánh giá trị áp dụng pháp lý của văn bản theo quy định của UTT do Quản trị viên con người xác nhận:
- `VERIFIED_ACTIVE`: Văn bản chính thức đang có hiệu lực áp dụng hiện hành trong toàn trường hoặc cho đối tượng xác định.
- `VERIFIED_INACTIVE`: Văn bản đã hết hiệu lực do có văn bản mới thay thế hoặc đã quá thời hạn thi hành.
- `UNKNOWN`: Văn bản chưa đủ thông tin hoặc chưa được cán bộ có thẩm quyền xác minh tính hiệu lực hiện hành.
- `CONFLICTING`: Văn bản đang có nội dung quy định chồng chéo hoặc mâu thuẫn với một văn bản khác mà chưa có văn bản giải thích chính thức.
- `ARCHIVED`: Văn bản lưu trữ lịch sử, không ưu tiên hiển thị trong kết quả tra cứu mặc định của sinh viên.

> [!CRITICAL]
> **Quy tắc bất biến:** Một tài liệu có trạng thái kỹ thuật là `READY` hoàn toàn có thể mang trạng thái nghiệp vụ là `UNKNOWN` hoặc `VERIFIED_INACTIVE`. Hệ thống **tuyệt đối không bao giờ** tự động gán trạng thái `VERIFIED_ACTIVE` cho một tài liệu chỉ vì tài liệu đó đã được nạp thành công vào hệ thống!

---

## 7.3. Quy tắc xử lý tình huống đặc biệt trong Hỏi đáp

```mermaid
flowchart TD
  Q([Sinh viên gửi câu hỏi]) --> Filter{Hợp lệ & Trong phạm vi?}
  Filter -- Không --> Abstain1[Từ chối: Ngoài phạm vi thẩm quyền UTT]
  Filter -- Có --> Search[Hybrid Search + Reranker]
  Search --> Threshold{Điểm tương đồng >= Ngưỡng tin cậy?}
  Threshold -- Không --> Abstain2[Từ chối: Kho tri thức chưa có căn cứ cụ thể]
  Threshold -- Có --> ConflictCheck{Văn bản trích xuất có mâu thuẫn?}
  ConflictCheck -- Có --> AnswerConflict[Trả lời đa chiều + Cảnh báo mâu thuẫn + Dẫn nguồn cả 2]
  ConflictCheck -- Không --> AnswerActive[Sinh câu trả lời chính xác + Dẫn nguồn văn bản hiện hành]
  AnswerConflict --> Finish([Hiển thị cho sinh viên])
  AnswerActive --> Finish
  Abstain1 --> Finish
  Abstain2 --> Finish
```

1. **Khi câu hỏi có phạm vi mơ hồ (ví dụ: "Bao nhiêu điểm thì bị cảnh cáo?"):**
   - Hệ thống kiểm tra xem quy chế áp dụng theo khóa học (Niên chế hay Tín chỉ, Khóa tuyển sinh trước hay sau năm 2021).
   - Nếu câu hỏi không nêu rõ khóa học, câu trả lời phải nêu rõ điều kiện áp dụng tương ứng với từng đối tượng: *"Nếu bạn thuộc hệ đào tạo tín chỉ theo Quy chế số... thì mức điểm là..., còn nếu áp dụng theo Quy chế số... thì mức điểm là..."*.
2. **Khi sinh viên hỏi về dữ liệu cá nhân (ví dụ: "Kỳ này em có được học bổng không?"):**
   - Hệ thống kích hoạt quy tắc an toàn: Từ chối tra cứu thông tin cá nhân và hướng dẫn sinh viên tra cứu trên Cổng thông tin đào tạo cá nhân hoặc liên hệ Cố vấn học tập kèm theo quy định về tiêu chuẩn xét học bổng chung của trường.
