# GHI CHÚ THUYẾT TRÌNH (PRESENTATION SPEAKER NOTES)

## Slide 1: Cover
Kính chào quý thầy cô. Hôm nay em xin trình bày hai phần trọng tâm của đồ án UTT AI Assistant: Quy trình chuẩn bị dữ liệu và Xây dựng phương pháp truy xuất trả lời có kiểm định căn cứ. Toàn bộ số liệu trong báo cáo được đối chiếu trực tiếp từ mã nguồn và môi trường staging đã khóa.

## Slide 2: Tổng quan giải pháp
Trên slide này là toàn bộ luồng xử lý của UTT AI Assistant. Câu hỏi từ giao diện React đi qua FastAPI để xác thực quyền, chuẩn hóa và tách ý định, sau đó truy xuất trên kho Q&A và 64 đoạn BM25 offline. Điểm cốt lõi là bước Kiểm định căn cứ trước khi sinh câu trả lời: nếu không đủ bằng chứng, hệ thống từ chối trung thực và chuyển sang Live Chat với cán bộ.

## Slide 3: Nguồn dữ liệu
Dữ liệu của hệ thống gồm hai nguồn: kho 150 Q&A và kho văn bản quy chế băm đoạn. Chúng em phân tách rạch ròi 4 nhóm dữ liệu: công khai đã xác minh, nội bộ, chưa xác minh do thiếu bản gốc PDF như 456 hay 128, và 34 Q&A đang chờ rà soát.

## Slide 4: Thống kê dữ liệu
Đây là bức tranh số liệu thực tế trên PostgreSQL staging. Trong 150 Q&A gốc, có 116 câu đạt chuẩn hiệu lực (77,3%) và 34 câu tạm giữ chờ rà soát (22,7%) để tránh sai lệch học phí, số tài khoản hoặc điều khoản chưa duyệt. Riêng chỉ mục BM25 hiện có 64 đoạn văn bản công khai đã xác minh; đây là đơn vị đoạn văn bản nên không cộng gộp với số Q&A.

## Slide 5: Kiểm tra nguồn & điều kiện
Một bài học quan trọng của đồ án là không dùng chung một cờ cho mọi mục đích. Chúng em tách độc lập 3 thuộc tính: Tính xác thực, Hiệu lực và Quyền truy cập. Nhờ vậy, văn bản nội bộ như 3318 vẫn được gán NOI_BO_CAN_BO độc lập với trạng thái CHUA_XAC_MINH do thiếu bản gốc.

## Slide 6: Tiền xử lý & làm sạch
Pipeline tiền xử lý trong mã nguồn tập trung vào chuẩn hóa tiếng Việt NFC/NFD, bảo toàn các thực thể pháp lý như số hiệu 1710, điều khoản và chuẩn hóa số tiền VNĐ để tránh lỗi tách nhầm thành OOV. Đồng thời mọi bản ghi Q&A phải liên kết với chunk nguồn thực tế, tuyệt đối không lấy câu trả lời Q&A làm trích dẫn giả.

## Slide 7: Gán nhãn & kiểm định
Slide này minh họa bộ quy tắc gán nhãn từ LABELING-GUIDELINE.md. Mọi bản ghi muốn đi vào câu trả lời công khai đều phải vượt qua 4 cổng: không phải dữ liệu thử nghiệm, đã xác minh và còn hiệu lực, nằm trong phạm vi quyền của JWT, và vượt qua Answerability. Khi không chắc chắn, hệ thống ưu tiên chuyển sang chờ rà soát.

## Slide 8: Tổ chức tập kiểm thử
Vì hệ thống chạy BM25 offline không huấn luyện trọng số như deep learning, chúng em không chia train/val/test theo kiểu truyền thống mà tách rõ Tập dữ liệu nguồn với 4 nhóm tập kiểm thử độc lập: bộ 25 câu chuẩn, bộ 21 câu an toàn & đa ý định, ma trận RBAC 7 vai trò, và bộ kiểm thử E2E trên trình duyệt thật.

## Slide 9: Mẫu kiểm tra
Đây là 4 mẫu kiểm tra điển hình trong bộ đánh giá. Điểm quan trọng là chúng em không chấm PASS chỉ vì API trả HTTP 200 hay DA_TRA_LOI, mà kiểm tra trực tiếp văn bản trả về và từng citation. Như ở D10, cả Điều 8 trang 2 và Điều 4 trang 1 của văn bản 512 đều phải hiện đúng.

## Slide 10: Baseline BM25
Baseline của hệ thống là BM25 Okapi kết hợp tách từ tiếng Việt chuyên biệt cho văn bản pháp lý. Ưu điểm lớn nhất là nhẹ, chạy offline hoàn toàn và khớp số hiệu rất nhanh. Tuy nhiên, nếu dùng BM25 thuần, câu hỏi về tài khoản chuyển tiền rất dễ khớp nhầm sang tài khoản sinh viên trong quy chế đào tạo 1710.

## Slide 11: Kiến trúc phương pháp đề xuất
Đây là kiến trúc chính xác trong dieu_tuyen.py. Đầu vào qua JWT RBAC và guardrails bảo mật, chuẩn hóa và tách đa ý định. Nếu là câu đơn ý, hệ thống thử ứng viên Q&A kèm kiểm định căn cứ trước; nếu chưa đủ điều kiện sẽ truy xuất BM25 trên 64 đoạn xác minh, rerank, kiểm định Answerability theo loại thông tin và sinh phản hồi kèm trích dẫn hoặc chuyển Live Chat.

## Slide 12: Hướng cải tiến
So với baseline BM25 thuần, phiên bản cải tiến bổ sung lớp kiểm soát trạng thái xác minh, RBAC theo JWT scopes và kiểm định Answerability theo loại thông tin. Nhờ vậy hệ thống chặn được các lỗi trả lời lạc đề ở P5, P6, T1–T6 và lỗ hổng API tài liệu. Tuy nhiên chúng em cũng ghi nhận trung thực là lỗi đa ý định hỗn hợp vẫn cần tiếp tục hoàn thiện.

## Slide 13: Thực nghiệm & cấu hình
Môi trường thực nghiệm được khóa cố định trên PostgreSQL staging cổng 5435 với BAT_LLM=False và FAISS_ACTIVE=False. Toàn bộ mã nguồn lõi từ truy xuất BM25, reranker, Answerability đến RBAC đều đã được tính SHA-256 trong tệp safe_rag_security_lock.json.

## Slide 14: Bảng kết quả thực nghiệm
Bảng này tổng hợp kết quả thực nghiệm trên bản khóa cuối cùng với tệp bằng chứng cụ thể cho từng hạng mục. Chúng em tuân thủ nguyên tắc không so sánh phần trăm giữa hai tập câu hỏi khác nhau, mà báo cáo rõ kết quả đạt được trên bộ 21 câu an toàn, ma trận RBAC, 4 bộ unit/E2E và kiểm thử trên Chrome thật.

## Slide 15: Case Study D10
Đây là kết quả chụp trực tiếp trên trình duyệt Chrome cho ca D10. Với câu hỏi gồm 2 ý, hệ thống giữ nguyên 2 thẻ trích dẫn riêng biệt của văn bản 512: Điều 8 trang 2 và Điều 4 trang 1. Chúng em sửa logic chống trùng trích dẫn theo bộ ba số hiệu–trang–mã đoạn để không gộp nhầm hai căn cứ này.

## Slide 16: Case Study Giới hạn
Bên cạnh kết quả tốt ở D10, chúng em trình bày thẳng thắn một giới hạn đã phát hiện trong quá trình kiểm thử: với câu hỏi 'Quy định mức học phí và chính sách học bổng khuyến khích của UTT?', vì Điều 4 văn bản 512 có cụm '120% mức học phí', hệ thống có thể gán nhầm nguồn học bổng cho cả phần mức thu học phí. Hướng xử lý đúng là kiểm định Answerability độc lập cho từng vế.

## Slide 17: Tái lập thực nghiệm
Để quý thầy cô hoặc người kiểm toán độc lập có thể chạy lại toàn bộ thực nghiệm, chúng em đã đóng gói cấu hình an toàn, các snapshot CSDL, manifest SHA-256 và bộ 4 lệnh kiểm thử tự động trong REPRODUCIBILITY.md. Việc chạy lại hoàn toàn không làm thay đổi 150 Q&A gốc hay trạng thái các tài liệu đã cô lập.

## Slide 18: Tổng kết
Tổng kết lại cả hai giai đoạn Chuẩn bị dữ liệu và Xây dựng phương pháp: mục tiêu cốt lõi của nhóm không phải là ép hệ thống trả lời bằng mọi giá, mà là xây dựng một trợ lý biết dựa trên căn cứ đã xác minh, biết từ chối trung thực khi thiếu dữ liệu và chuyển tiếp liền mạch sang Cán bộ tư vấn qua Live Chat. Em xin cảm ơn quý thầy cô đã lắng nghe.
