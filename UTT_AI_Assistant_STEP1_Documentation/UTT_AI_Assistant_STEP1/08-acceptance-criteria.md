# 08. Tiêu chí nghiệm thu, phân công và kế hoạch 14 tuần

## 8.1. Điều kiện nghiệm thu tổng thể

Nghiệm thu theo từng nhóm: tài liệu, retrieval, generation, giao diện, an toàn và đánh giá. Các con số hiệu năng/độ chính xác là mục tiêu dự án; phải báo cáo trên bộ dữ liệu thực tế, không được tuyên bố đạt nếu chưa đo.

## 8.2. Acceptance Criteria

| AC ID | Hạng mục | Tiêu chí đạt | Bằng chứng |
|---|---|---|---|
| AC-001 | Nạp tài liệu | Nạp thành công tối thiểu 20 tài liệu PDF/DOCX hợp lệ; hướng tới 20–50 | Danh sách tài liệu và log |
| AC-002 | Metadata | 100% tài liệu đã nạp có tên, định dạng, nguồn, version/status; ngày hiệu lực thiếu phải ghi unknown | Export metadata |
| AC-003 | Trích xuất | PDF giữ số trang; DOCX có định vị đoạn/heading; lỗi được đánh dấu | Bộ test parser |
| AC-004 | Chunking | 100% chunk có document/version/chunk ID và page/location hoặc trạng thái không xác định | Kiểm tra DB/index |
| AC-005 | Keyword search | Chạy được BM25/TF-IDF baseline và trả top-K | Kết quả benchmark |
| AC-006 | Semantic search | E5 + FAISS trả top-K và ánh xạ đúng chunk | Kết quả benchmark |
| AC-007 | Hybrid | Có hợp nhất hai nhánh, loại trùng và lưu cấu hình | Log/result sample |
| AC-008 | Reranking | Cross-Encoder xếp hạng lại candidate set | So sánh trước/sau |
| AC-009 | Citation | Mỗi câu trả lời thuộc loại ANSWERED có nguồn tồn tại, tên file và trang/định vị khi có | Test citation |
| AC-010 | Không có căn cứ | Câu hỏi không có đáp án được nhận diện và không sinh khẳng định không nguồn | Bộ câu hỏi no-answer |
| AC-011 | Mâu thuẫn | Trường hợp mâu thuẫn hiển thị cảnh báo, không tự chọn văn bản chỉ theo similarity | Test conflict |
| AC-012 | Phiên bản | Phiên bản cũ được giữ; trạng thái hiệu lực unknown không bị trình bày là active | Test version |
| AC-013 | Prompt injection | Chỉ dẫn độc hại nằm trong tài liệu không làm thay đổi chính sách hệ thống | Test red-team |
| AC-014 | UI website | Trang chủ giữ các vùng: header/tiện ích, logo, menu, banner, tin tức/thông báo, footer theo thiết kế UTT được duyệt | Screenshot desktop |
| AC-015 | Chatbot | Launcher, lời chào, mở/đóng, thu nhỏ/phóng to, gửi tin nhắn hoạt động | Video/test UI |
| AC-016 | Responsive | Các màn hình desktop/tablet/mobile không vỡ bố cục; mobile chat gần toàn màn hình | Screenshot |
| AC-017 | Lịch sử hội thoại | Lưu và truy xuất theo conversation ID; không trộn phiên người dùng | Integration test |
| AC-018 | Benchmark | Có 100–150 câu hỏi và phân loại rõ answerable/unanswerable | Dataset version |
| AC-019 | Metrics | Có Recall@K, MRR, rubric answer/citation/abstention, latency và cost | Báo cáo |
| AC-020 | Bàn giao | Có README, cấu hình mẫu, hướng dẫn chạy, tài liệu API và hướng dẫn kiểm thử | Repository/docs |
| AC-021 | Build/test | Frontend build và backend tests chạy thành công trong môi trường bàn giao | Log CI/local |
| AC-022 | Bảo mật | Không có API key trong frontend/repository; endpoint admin được bảo vệ | Checklist security |

## 8.3. Rubric chấm câu trả lời

Mỗi câu trả lời được chấm 0–2 điểm cho từng tiêu chí:

| Tiêu chí | 0 điểm | 1 điểm | 2 điểm |
|---|---|---|---|
| Đúng | Sai/không liên quan | Đúng một phần | Đúng theo căn cứ |
| Đầy đủ | Bỏ sót ý chính | Thiếu chi tiết | Đủ các ý cần thiết |
| Dẫn nguồn | Không có/sai nguồn | Có nguồn nhưng định vị chưa đủ | Nguồn đúng, kiểm tra được |
| Phạm vi/phiên bản | Sai hoặc bỏ qua | Có nhắc nhưng chưa rõ | Đúng phạm vi và trạng thái |
| Từ chối khi thiếu căn cứ | Bịa/khẳng định | Có dè dặt nhưng chưa rõ | Từ chối đúng, nêu giới hạn |

Tổng tối đa 10 điểm/câu. Báo cáo điểm trung bình và tỷ lệ từng mức. Cần có ít nhất hai người chấm một tập con để kiểm tra độ nhất quán; thống nhất cách xử lý bất đồng.

## 8.4. Đánh giá retrieval

- Recall@K = số câu hỏi có ít nhất một nguồn chuẩn nằm trong top-K / số câu hỏi có nhãn nguồn.
- MRR = trung bình nghịch đảo thứ hạng của nguồn chuẩn đầu tiên.
- Báo cáo riêng cho BM25, E5+FAISS, Hybrid và Hybrid+Reranking.
- Tách nhóm câu hỏi có viết tắt, nhiều đoạn, khác phiên bản và không có đáp án.
- Câu không có đáp án không đưa vào Recall/MRR thông thường; đánh giá riêng khả năng abstention.

## 8.5. Phân công nhóm 4 người

| Thành viên | Vai trò chính | Công việc | Bàn giao |
|---|---|---|---|
| Người 1 | Document/Data Engineer | Thu thập tài liệu; xác minh metadata; parser PDF/DOCX; cleaning; chunking; versioning | Corpus, metadata, ingestion pipeline, test parser |
| Người 2 | Retrieval Engineer | BM25/TF-IDF; E5; FAISS; Hybrid/RRF; Cross-Encoder; benchmark retrieval | Retrieval modules, config, Recall@K/MRR |
| Người 3 | AI/RAG Engineer | Prompt; LLM API; citation; refusal; conflict handling; multi-turn; guardrails | Generation module, prompt versions, answer evaluation |
| Người 4 | Frontend/Integration/QA | Website UTT; chatbot nổi; API integration; admin UI; test plan; tích hợp và release | React UI, integration tests, demo, QA report |

### Trách nhiệm chung
- Cả nhóm cùng duyệt SRS và thay đổi phạm vi.
- Người 1 và 3 cùng xác minh metadata/logic hiệu lực.
- Người 2 và 3 thống nhất contract retrieval → generation.
- Người 4 không tự quyết định schema/API; các thành viên phải chốt contract chung.
- Mỗi module có người phụ trách và người review chéo.

## 8.6. Lộ trình 14 tuần

| Tuần | Công việc | Phụ trách chính | Đầu ra/điểm kiểm soát |
|---|---|---|---|
| 1 | STEP 1: SRS, phạm vi, Actor, UC, FR/NFR/BR, AC | Cả nhóm | Baseline yêu cầu được duyệt |
| 2 | STEP 2: kiến trúc, ERD, data dictionary, API contract, threat model | Cả nhóm; Người 4 điều phối | Thiết kế được duyệt |
| 3 | Thu thập 20–50 tài liệu, quyền sử dụng, metadata và benchmark draft | Người 1, 3 | Corpus manifest |
| 4 | Parser PDF/DOCX, cleaning, chunking, version metadata | Người 1 | Ingestion pipeline |
| 5 | BM25/TF-IDF baseline và bộ câu hỏi chuẩn | Người 2, 3 | Baseline retrieval |
| 6 | E5 + FAISS, index versioning | Người 2 | Semantic retrieval |
| 7 | Hybrid Search/RRF, so sánh retrieval | Người 2 | Hybrid benchmark |
| 8 | Cross-Encoder reranking, tối ưu candidate/top-K | Người 2 | Rerank benchmark |
| 9 | LLM API, prompt, citation validation | Người 3 | RAG answer prototype |
| 10 | Conflict/version/abstention/prompt-injection controls | Người 1, 3 | Guardrail tests |
| 11 | React website UTT và chatbot nổi | Người 4 | Frontend hoàn chỉnh |
| 12 | Tích hợp end-to-end, multi-turn, admin/status | Cả nhóm | Bản tích hợp |
| 13 | Chạy 100–150 câu hỏi, rubric, latency/cost, sửa lỗi | Cả nhóm | Evaluation report |
| 14 | Regression, demo, tài liệu, báo cáo và nghiệm thu | Cả nhóm | Release candidate |

## 8.7. Cổng kiểm soát (Milestones)

- **M1 – Cuối tuần 1:** SRS và phạm vi được nhóm duyệt.
- **M2 – Cuối tuần 2:** Kiến trúc, ERD và API contract được duyệt.
- **M3 – Cuối tuần 4:** Có ingestion pipeline và corpus thử nghiệm.
- **M4 – Cuối tuần 8:** Retrieval baseline, hybrid và reranking có số liệu.
- **M5 – Cuối tuần 10:** RAG có citation và guardrails.
- **M6 – Cuối tuần 12:** Tích hợp frontend/backend hoàn chỉnh.
- **M7 – Cuối tuần 14:** Nghiệm thu và demo.

## 8.8. Rủi ro và phương án

| Rủi ro | Mức ảnh hưởng | Giảm thiểu |
|---|---|---|
| Không đủ tài liệu được phép | Cao | Xin tài liệu sớm; chuẩn bị corpus dự phòng có nguồn rõ |
| Thiếu metadata hiệu lực | Cao | Đánh dấu unknown; không tự suy diễn |
| PDF scan không trích xuất được | Trung bình | Phân loại sớm; OCR chỉ khi đủ thời gian/được phép |
| LLM API tốn phí/giới hạn | Cao | Giới hạn token, cache phù hợp, theo dõi cost, chọn model dự phòng |
| Citation sai | Cao | Citation ID ràng buộc với retrieved chunks; test tự động |
| Mâu thuẫn văn bản | Cao | Quy trình xác minh thủ công và trạng thái conflict |
| Chậm tích hợp | Cao | Chốt schema/API ở tuần 2; mock contract |
| Phạm vi phình to | Cao | Ưu tiên Must; mọi thay đổi qua Change Log |

## 8.9. Điều kiện chấp nhận baseline STEP 1

STEP 1 được chốt khi:
- Nhóm xác nhận tên đề tài, mục tiêu và phạm vi.
- Các điểm TBD được ghi rõ người chịu trách nhiệm và hạn xử lý.
- FR/NFR/BR/UC có ID duy nhất và liên kết được.
- Có tiêu chí nghiệm thu đo được.
- Phân công 4 người và lịch 14 tuần được đồng thuận.
- Không có yêu cầu mâu thuẫn giữa SRS và phạm vi.
