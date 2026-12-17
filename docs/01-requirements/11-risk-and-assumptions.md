# 11. GIẢ ĐỊNH, RỦI RO VÀ DANH SÁCH VẤN ĐỀ CẦN XÁC NHẬN (RISKS, ASSUMPTIONS & OPEN ISSUES)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant |
| **Giai đoạn** | STEP 1 – Đặc tả yêu cầu phần mềm |
| **Mục đích** | Quản trị các giả định kỹ thuật, dự báo và phòng ngừa rủi ro dự án trong 14 tuần, tổng hợp danh mục vấn đề cần xác nhận chính thức với Nhà trường |

---

## 11.1. Danh mục Giả định dự án (Project Assumptions)

| Mã | Giả định kỹ thuật & nghiệp vụ | Cơ sở giả định | Tác động nếu giả định sai |
|---|---|---|---|
| **A-01** | Quyền sử dụng tài liệu UTT | Các văn bản quy chế, quy định, thông báo học vụ công khai trên website `utt.edu.vn` được phép sử dụng cho mục đích nghiên cứu, học tập và làm đồ án tốt nghiệp. | Nếu trường yêu cầu giấy phép văn bản, nhóm phải xin văn bản xác nhận từ Khoa/Bộ môn trước khi nạp dữ liệu. |
| **A-02** | Khả năng tiếp cận LLM API thương mại | Nhóm được phép sử dụng API của các nhà cung cấp thương mại (OpenAI GPT-4o-mini / Google Gemini 1.5 Flash) với chi phí ước tính trong phạm vi ngân sách đồ án (< 50 USD cho 14 tuần). | Nếu bị hạn chế ngân sách, phải chuyển sang giải pháp LLM mã nguồn mở tự host (nhưng sẽ đòi hỏi phần cứng GPU mạnh). |
| **A-03** | Tính chất hệ thống Demo độc lập | Website và Chatbot là sản phẩm thử nghiệm khoa học độc lập, không thay thế hệ thống chính thức của trường và không chịu ràng buộc trách nhiệm pháp lý hành chính thật. | Cần gắn thông báo từ chối trách nhiệm (Disclaimer) rõ ràng trên giao diện người dùng. |
| **A-04** | Không tích hợp CSDL sinh viên nội bộ | Không có kết nối trực tiếp với CSDL điểm thi hay tài khoản sinh viên thật của trường; hệ thống chỉ trả lời quy chế chung và thủ tục. | Giúp giảm thiểu rủi ro an toàn thông tin và vi phạm dữ liệu cá nhân. |
| **A-05** | Tỷ lệ tài liệu kỹ thuật số có text cao | Đa số các văn bản quy chế mới của UTT từ 2020 trở lại đây được lưu dưới dạng PDF kỹ thuật số (Born-digital PDF) có lớp text chuẩn, chỉ một phần nhỏ là văn bản scan thuần ảnh. | Nếu tỷ lệ văn bản scan thuần ảnh cao, nhóm sẽ phải tốn thêm thời gian tiền xử lý OCR hoặc nhập liệu thủ công. |
| **A-06** | Môi trường máy chủ thử nghiệm | Nhóm có máy tính cá nhân cấu hình đủ mạnh (RAM tối thiểu 16GB, CPU đa nhân) để chạy thử nghiệm các mô hình embedding (`multilingual-e5-small`) và FAISS ở môi trường nội bộ. | Nếu máy yếu, cần thuê máy chủ ảo Cloud (VPS) có cấu hình phù hợp. |

---

## 11.2. Phân tích và Đánh giá Rủi ro (Risk Assessment)

### 11.2.1. Ma trận Rủi ro (Probability & Impact Matrix)

| Mức độ Rủi ro | Tác động Thấp | Tác động Trung bình | Tác động Nghiêm trọng |
|---|---|---|---|
| **Xác suất Cao** | – | **R-03** (Tài liệu scan không text)<br>**R-05** (Sinh viên hỏi từ viết tắt lạ) | **R-01** (Thiếu metadata hiệu lực)<br>**R-04** (Chi phí / Quota LLM API) |
| **Xác suất Trung bình** | **R-07** (Trình duyệt mobile vỡ layout) | **R-06** (Văn bản có quy định mâu thuẫn) | **R-02** (Không đủ 20 văn bản sạch)<br>**R-08** (Trễ tiến độ tích hợp tuần 12) |
| **Xác suất Thấp** | – | **R-09** (Lỗi thư viện FAISS/Torch) | **R-10** (Tấn công Prompt Injection) |

---

### 11.2.2. Danh mục Rủi ro chi tiết và Kế hoạch giảm thiểu (Risk Mitigation Plan)

| Mã Rủi ro | Tên rủi ro | Mức độ | Kế hoạch phòng ngừa & Giảm thiểu (Mitigation Strategy) | Người phụ trách |
|---|---|---|---|---|
| **R-01** | Không xác định được ngày hết hiệu lực của văn bản | **Nghiêm trọng** | Mặc định gán trạng thái `validity_status = UNKNOWN`; không tự ý suy diễn ngày tải lên là ngày hiệu lực; đưa ra cảnh báo cho sinh viên đối với văn bản chưa xác minh. | Thành viên 1 |
| **R-02** | Không thu thập đủ số lượng 20 văn bản UTT hợp lệ | **Nghiêm trọng** | Bắt đầu thu thập ngay từ Tuần 3; mở rộng nguồn thu thập từ Cổng thông tin đào tạo, các Khoa chuyên ngành và Đoàn thanh niên; chuẩn bị sẵn danh mục nguồn dự phòng. | Thành viên 1 |
| **R-03** | Tệp PDF scan thuần ảnh không trích xuất được text | **Trung bình** | Xây dựng bộ lọc phát hiện sớm trang scan (mật độ ký tự < 20); sử dụng công cụ OCR chuyển đổi trước; đánh dấu cờ tài liệu cần số hóa lại. | Thành viên 2 |
| **R-04** | LLM API bị cạn kiệt ngân sách hoặc chạm hạn ngạch (Rate Limit) | **Nghiêm trọng** | Sử dụng các mô hình tối ưu chi phí cực thấp (OpenAI GPT-4o-mini hoặc Google Gemini 1.5 Flash); lưu bộ đệm kết quả tìm kiếm (Cache); đặt giới hạn trần chi phí $50. | Thành viên 3 |
| **R-05** | Sinh viên sử dụng từ lóng, viết tắt không có trong từ điển | **Trung bình** | Xây dựng từ điển viết tắt mở rộng từ đầu; kết hợp tìm kiếm ngữ nghĩa vector (E5) có khả năng hiểu ngữ cảnh tốt hơn tìm kiếm từ khóa đơn thuần; cung cấp gợi ý câu hỏi mẫu. | Thành viên 1, TV3 |
| **R-06** | Các văn bản ban hành ở các năm khác nhau có nội dung xung đột | **Trung bình** | Áp dụng quy tắc BR-007: Khi phát hiện mâu thuẫn, AI trình bày cả hai nguồn văn bản kèm số hiệu, ngày ban hành và khuyến nghị sinh viên liên hệ Phòng Đào tạo xác nhận. | Thành viên 3 |
| **R-07** | Bố cục chatbot bị lỗi hiển thị trên thiết bị di động | **Thấp** | Thiết kế Mobile-first; tự động chuyển sang chế độ Full-screen modal khi màn hình < 768px; kiểm thử định kỳ trên 3 thiết bị thực tế. | Thành viên 4 |
| **R-08** | Chậm tiến độ tích hợp hệ thống ở tuần thứ 12 | **Nghiêm trọng** | Đóng băng sớm hợp đồng giao diện API (API Contract) và Mock data ngay tại STEP 2 (Tuần 2); họp rà soát tiến độ định kỳ 2 lần/tuần. | Cả nhóm |
| **R-09** | Xung đột thư viện môi trường Python (PyTorch, FAISS) | **Thấp** | Sử dụng file khóa phiên bản `requirements.txt` cố định; sử dụng `faiss-cpu` để tránh phụ thuộc vào driver CUDA phức tạp. | Thành viên 2 |
| **R-10** | Tấn công Prompt Injection từ tài liệu hoặc người dùng | **Nghiêm trọng** | Áp dụng quy tắc BR-008: Đóng gói tài liệu trong thẻ phân tách dữ liệu không tin cậy; thiết lập System Prompt nghiêm ngặt cấm thực thi lệnh từ văn bản. | Thành viên 3 |

---

## 11.3. Danh sách các vấn đề cần xác nhận với Nhà trường / Khách hàng (Open Issues & Questions - TBD List)

Dưới đây là bảng tổng hợp các câu hỏi và vấn đề mở cần trao đổi, xác nhận chính thức với Giảng viên hướng dẫn và các Phòng/Ban chức năng của Trường Đại học Công nghệ GTVT trước khi triển khai STEP 2:

| STT | Vấn đề / Câu hỏi cần xác nhận | Đơn vị / Đối tượng cần làm việc | Thời hạn cần chốt | Người chịu trách nhiệm | Phương án dự phòng nếu chưa có câu trả lời |
|:---:|---|---|---|---|---|
| **01** | Quyền chính thức sử dụng kho văn bản quy chế công khai của UTT để xây dựng cơ sở tri thức cho đồ án tốt nghiệp. | Giảng viên hướng dẫn / Khoa CNTT | Cuối Tuần 2 | Thành viên 1 | Chỉ sử dụng các văn bản được công bố công khai không giới hạn trên website trường; ghi rõ tuyên bố nguồn gốc. |
| **02** | Danh mục văn bản quy chế đào tạo tín chỉ hiện hành đang áp dụng cho từng khóa (Khóa 71, 72, 73, 74...). | Phòng Đào tạo UTT / GVHD | Cuối Tuần 3 | Thành viên 1 | Ghi chú rõ phạm vi áp dụng theo từng quyết định ban hành; đối với khóa cũ đánh dấu trạng thái `UNKNOWN`. |
| **03** | Lựa chọn nhà cung cấp LLM API chính thức và chính sách tài trợ ngân sách (OpenAI vs. Google Gemini vs. Mô hình mã nguồn mở). | Cả nhóm / GVHD | Cuối Tuần 2 | Thành viên 3 | Nhóm tự đóng góp kinh phí thử nghiệm (dự trù kinh phí 30–50 USD cho mô hình GPT-4o-mini hoặc Gemini Flash). |
| **04** | Hình thức xác thực người dùng cho cổng quản trị nội dung (Có yêu cầu SSO Microsoft UTT hay chỉ cần xác thực nội bộ qua JWT?). | GVHD / Thành viên 2 | Cuối Tuần 2 | Thành viên 2 | Thống nhất phạm vi: Sử dụng xác thực tài khoản nội bộ (Local Auth JWT) cho Quản trị viên; Sinh viên hỏi đáp không cần đăng nhập. |
| **05** | Mức độ ưu tiên đối với các tài liệu scan cũ (Có bắt buộc phải làm OCR cho văn bản scan hay chỉ tập trung PDF/DOCX có text?). | GVHD | Cuối Tuần 3 | Thành viên 1, TV2 | Phân loại văn bản scan vào nhóm `Could Have`; ưu tiên hoàn thiện 100% các văn bản kỹ thuật số chuẩn trước. |
| **06** | Môi trường máy chủ demo và bảo vệ đồ án (Sử dụng máy tính cá nhân Localhost demo hay triển khai trên Cloud công cộng như Render/Vercel/AWS?). | Cả nhóm | Cuối Tuần 8 | Thành viên 4 | Chuẩn bị song song: Bản triển khai Cloud (Frontend Vercel, Backend Render) và bản Localhost dự phòng khi mất mạng. |
| **07** | Tiêu chuẩn đánh giá từ ngữ viết tắt trong giao tiếp sinh viên UTT (Ví dụ: "ĐKHP", "KHTN", "CBHD", "ĐRL"). | Khảo sát sinh viên / GVHD | Cuối Tuần 3 | Thành viên 1 | Thu thập từ các nhóm sinh viên UTT trên mạng xã hội và các kênh hỗ trợ của Đoàn trường. |
| **08** | Ai là người có thẩm quyền cao nhất phê duyệt trạng thái hiệu lực văn bản (`VERIFIED_ACTIVE`) khi có sự khác biệt giữa hai quyết định? | GVHD / Phòng Đào tạo | Cuối Tuần 4 | Thành viên 1 | Khi có sự khác biệt mà chưa có văn bản bãi bỏ, hệ thống giữ trạng thái `CONFLICTING` và cảnh báo cả hai văn bản. |
