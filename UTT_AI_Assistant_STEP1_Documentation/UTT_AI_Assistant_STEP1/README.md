# UTT AI Assistant – STEP 1 Documentation Pack

**Phiên bản:** 1.0  
**Trạng thái:** Dự thảo baseline – cần 4 thành viên rà soát và phê duyệt  
**Phạm vi:** Phân tích yêu cầu; chưa triển khai code.

## Thứ tự đọc

1. `01-project-overview.md` – hiểu bài toán và mục tiêu.
2. `02-scope.md` – chốt việc làm/không làm.
3. `03-srs.md` – yêu cầu hệ thống tổng thể.
4. `04-actor-usecase.md` – actor và luồng nghiệp vụ.
5. `05-functional-requirements.md` – yêu cầu chức năng.
6. `06-non-functional-requirements.md` – yêu cầu chất lượng.
7. `07-business-rules.md` – quy tắc nghiệp vụ và an toàn.
8. `08-acceptance-criteria.md` – nghiệm thu, phân công và 14 tuần.
9. `PROMPT-ANTIGRAVITY-STEP1.md` – prompt để Antigravity tạo/đối chiếu tài liệu trong repository.

## Baseline công nghệ định hướng

React + TypeScript; Python + FastAPI; PostgreSQL dự kiến; pypdf/python-docx; BM25; multilingual-e5-small; FAISS; Hybrid Search; Cross-Encoder; LLM API.

Các lựa chọn chi tiết (LLM provider/model, hosting, auth/SSO, OCR, ngưỡng retrieval/chunking) chưa được chốt và phải được ghi nhận trong danh sách TBD.

## Quy ước ID

- `ACT`: Actor
- `UC`: Use Case
- `FR`: Functional Requirement
- `NFR`: Non-functional Requirement
- `BR`: Business Rule
- `AC`: Acceptance Criteria
- `TC`: Test Case (sẽ phát triển chi tiết ở giai đoạn kiểm thử)

## Các điểm cần nhóm xác nhận

- [ ] Quyền sử dụng và nguồn gốc từng tài liệu UTT.
- [ ] Danh sách tài liệu thực tế, phiên bản và metadata hiệu lực.
- [ ] Nhà cung cấp/model LLM API, chính sách lưu trữ dữ liệu và ngân sách.
- [ ] Hình thức đăng nhập và phân quyền; có hay không SSO.
- [ ] Có cần OCR cho PDF scan hay không.
- [ ] Môi trường hosting/demo và cấu hình máy.
- [ ] Ngưỡng top-K, chunk size, overlap, threshold sau benchmark.
- [ ] Người có trách nhiệm xác minh trạng thái hiệu lực tài liệu.

## Quy tắc thay đổi

Không sửa ID đã được tham chiếu nếu không cập nhật toàn bộ ma trận traceability. Mọi thay đổi phạm vi phải có Change Log và đánh giá tác động tới 14 tuần.
