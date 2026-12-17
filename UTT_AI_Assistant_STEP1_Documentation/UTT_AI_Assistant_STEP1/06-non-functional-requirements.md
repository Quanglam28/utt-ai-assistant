# 06. Yêu cầu phi chức năng (NFR)

## 6.1. Hiệu năng

| ID | Yêu cầu | Mục tiêu nghiệm thu ban đầu |
|---|---|---|
| NFR-001 | Giao diện phản hồi thao tác mở/đóng chatbot | Không có độ trễ cảm nhận bất thường trên máy thử nghiệm |
| NFR-002 | Truy xuất nội bộ | Đo p50/p95 riêng; mục tiêu p95 ≤ 3 giây trên môi trường demo, không tính LLM API |
| NFR-003 | Thời gian trả lời end-to-end | Đo p50/p95; mục tiêu tham khảo p95 ≤ 15 giây với model/API và mạng thử nghiệm đã ghi nhận |
| NFR-004 | Xử lý đồng thời | Kiểm thử tối thiểu 5 phiên đồng thời trong môi trường demo |
| NFR-005 | Nạp tài liệu | Xử lý bất đồng bộ hoặc hiển thị tiến độ; không treo giao diện |

Các mục tiêu thời gian là ngưỡng đề xuất cho đồ án, phải hiệu chỉnh sau khi chọn nhà cung cấp LLM và cấu hình máy.

## 6.2. Độ tin cậy và khả dụng

| ID | Yêu cầu |
|---|---|
| NFR-006 | Lỗi parser, embedding, FAISS hoặc LLM phải được xử lý có kiểm soát, không làm sập toàn bộ ứng dụng |
| NFR-007 | Mỗi yêu cầu có request ID để truy vết |
| NFR-008 | Có trạng thái rõ ràng khi dịch vụ ngoài timeout/quota/unavailable |
| NFR-009 | Có thể rebuild chỉ mục từ dữ liệu tài liệu và cấu hình đã lưu |
| NFR-010 | Không báo nạp/index thành công nếu một bước thiết yếu thất bại |

## 6.3. Bảo mật và quyền riêng tư

| ID | Yêu cầu |
|---|---|
| NFR-011 | API key và secret chỉ lưu ở backend/environment secret, không đưa vào frontend hoặc repository |
| NFR-012 | API quản trị phải kiểm tra xác thực và phân quyền |
| NFR-013 | Kiểm tra loại file, kích thước, tên file và nội dung upload; lưu file ngoài vùng thực thi |
| NFR-014 | Chống truy cập trái phép vào tài liệu/quản trị |
| NFR-015 | Không gửi dữ liệu cá nhân/nhạy cảm lên LLM API nếu chưa được phê duyệt |
| NFR-016 | Log không chứa API key, mật khẩu hoặc nội dung nhạy cảm không cần thiết |
| NFR-017 | Có chính sách lưu/xóa hội thoại và thông báo cho người dùng |
| NFR-018 | Tài liệu được coi là dữ liệu không tin cậy; chống prompt injection và chỉ dẫn độc hại trong tài liệu |

## 6.4. Chất lượng và tính giải thích

| ID | Yêu cầu |
|---|---|
| NFR-019 | Câu trả lời về quy định phải có nguồn truy xuất được hoặc trạng thái không đủ căn cứ |
| NFR-020 | Citation phải trỏ tới tài liệu/phiên bản/vị trí thực tế |
| NFR-021 | Không suy diễn hiệu lực từ thời điểm upload |
| NFR-022 | Mâu thuẫn phải được cảnh báo, không tự chọn nguồn theo điểm similarity đơn thuần |
| NFR-023 | Có thể tái lập benchmark từ corpus/index/model/prompt version đã lưu |

## 6.5. Khả năng sử dụng và tương thích

| ID | Yêu cầu |
|---|---|
| NFR-024 | Giao diện tiếng Việt rõ ràng, thuật ngữ nhất quán |
| NFR-025 | Responsive trên desktop, tablet và mobile |
| NFR-026 | Các nút chat có nhãn/tooltip phù hợp, trạng thái focus dễ nhận biết |
| NFR-027 | Hiển thị nguồn dễ đọc, có phân biệt nội dung trả lời và căn cứ |
| NFR-028 | Kiểm thử tối thiểu trên Chrome/Edge phiên bản hiện hành tại thời điểm nghiệm thu |

## 6.6. Khả năng bảo trì và mở rộng

| ID | Yêu cầu |
|---|---|
| NFR-029 | Tách frontend, backend, ingestion, retrieval, generation và evaluation thành module rõ ràng |
| NFR-030 | Có cấu hình riêng cho model, top-K, chunk size, overlap, threshold và provider |
| NFR-031 | Có tài liệu setup, biến môi trường mẫu và hướng dẫn chạy |
| NFR-032 | Có unit/integration tests cho các luồng cốt lõi |
| NFR-033 | Có versioning cho corpus, embedding model, FAISS index, reranker và prompt |

## 6.7. Khả năng tiếp cận

- NFR-034: Nội dung có độ tương phản đủ đọc; không chỉ dùng màu để biểu thị trạng thái.
- NFR-035: Ô nhập và nút gửi có thể thao tác bằng bàn phím.
- NFR-036: Thông báo lỗi phải nêu cách khắc phục khi có thể.

## 6.8. Phương pháp đo

- Dùng cùng môi trường thử nghiệm và ghi cấu hình máy/mạng/model.
- Báo cáo p50, p95, số mẫu, lỗi và thời điểm đo.
- Tách latency retrieval, reranking, LLM và tổng end-to-end.
- Chi phí/query tính từ usage và bảng giá tại thời điểm thử nghiệm; nếu không lấy được usage thì ghi rõ là ước tính.
