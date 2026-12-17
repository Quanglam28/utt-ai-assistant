# PHA 2C-D6-4A — Kiểm toán QĐ 1545/QĐ-ĐHCNGTVT về đào tạo từ xa

17/12/2026 · D6-2B-Opt2 · Staging 127.0.0.1 cổng 5435 · Chỉ đọc

**Kết luận.** Có thể chuẩn bị D6-4B theo phương án A. Chưa đủ điều kiện nạp dữ liệu. Phải bảo vệ 18 trích dẫn lịch sử, giới hạn từ K76, thay phần tóm tắt sai bằng phiên bản mới và kiểm soát cả đường Q&A lẫn BM25. Gate hiện hành từ chối 1545 kể cả khi mô phỏng có PDF. Staging vẫn có 6 PDF, 174 đoạn. Chưa tạo release, chưa sửa runtime hoặc dữ liệu.

[Thư mục kiểm toán](../../../du_lieu_cach_ly/pha2c_d6_4_tu_xa/) · [Bản đồ 37 trang](../../../du_lieu_cach_ly/pha2c_d6_4_tu_xa/page_map.json) · [Đoạn đề xuất](../../../du_lieu_cach_ly/pha2c_d6_4_tu_xa/doan_tai_lieu.txt) · [Kết quả grounding](../../../du_lieu_cach_ly/pha2c_d6_4_tu_xa/grounding.json)

## 1. Căn cứ và chất lượng tệp

Bản cách ly và bản trong scratch/official_pdfs cùng 486.944 byte, 37 trang, SHA-256 `67836d384c2ba8fc1f767cc0459ae5dffaa2e83af9b769ae0bfaae807ccbd174`. Đối chiếu theo chính bản được giao, không kết luận về văn bản sửa đổi bên ngoài hoặc xác thực chữ ký số của PDF.

- Trang 1 ghi số 1545/QĐ-ĐHCNGTVT, Hà Nội ngày 12/03/2025. Bộ Xây dựng là cơ quan chủ quản trên tiêu đề. Chủ thể ban hành là Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải. Cuối trang 1 và 31 ghi “(Đã ký)”, PGS. TS. Nguyễn Hoàng Long. Không suy diễn bản có dấu mực.
- Điều 1–3 của **Quyết định** ở trang 1 tách khỏi Điều 1–29 của **Quy chế**. Điều 2 Quyết định giới hạn các khóa tuyển sinh ĐTTX đại học **từ K76 về sau**, có hiệu lực từ ngày ký. Điều 29 khoản 1 (trang 31) xác nhận 5 chương, 29 điều và hiệu lực từ ngày ký. Không thấy điều khoản bãi bỏ hoặc thay thế đích danh quyết định cũ. Không gán ngày hết hiệu lực pháp lý cho một văn bản 2023 suy ra từ DB.
- Điều 1 Quy chế (trang 2) bao quát cán bộ, giảng viên, sinh viên các ngành và khóa ĐTTX đại học, cả hoạt động phối hợp với đơn vị ngoài trường. Điều 5 dùng chương trình chính quy tương ứng làm cơ sở điều chỉnh. Điều 22 trang 25 đề cập học tín chỉ cùng hệ khác. Cả hai không mở rộng hiệu lực chung sang chính quy, vừa làm vừa học hoặc sau đại học.
- `XuLyTepTaiLieu.trich_xuat_pdf` trả 37/37 bản ghi trong `pages.json`. Chỉ trang 37 có canh_bao_scan=true vì đúng 2 ký tự “37”. Ảnh p37.png cho thấy trang ngang chỉ có số trang. Không cần OCR. Trang 32–34 là mẫu báo cáo ĐTTX định kỳ, 35–36 là mẫu báo cáo hợp tác theo Thông tư 28/2023. Giữ ở tầng trang, không ghép vào Điều 29 hoặc dùng làm căn cứ tuyển sinh. Không thấy vỏ quyết định khác.
- pypdf dính chữ nặng, ví dụ “nhữngquyđịnhchung” ở trang 2. `layout.json` lưu lớp chữ PyMuPDF, `clean_pages.json` phục hồi khoảng trắng theo khoảng cách ngang giữa hai ký tự lớn hơn 1,55 điểm, gộp khoảng trắng và bỏ số trang đứng riêng. Giữ nguyên lỗi có trong văn bản. Bản đồ trang và ảnh hỗ trợ đối chiếu. Chưa coi thứ tự các ô bảng khi trải thành dòng là dữ liệu định lượng đã chuẩn hóa.

## 2. Kiểm tra ranh giới và số đoạn

| Kịch bản | Đoạn 1545 | Tổng BM25 nếu nhận 1545 |
|---|---:|---:|
| Tách 37 trang thô bằng hàm liên trang | 58 | 232 |
| Tách sau phục hồi khoảng trắng, còn phụ lục | 123 | 297 |
| Đề xuất chia sẵn theo JSON và TXT | 100 | **274** |
| Vẫn áp danh sách chặn hiện hành | 0 được nhận | **174** |

Hai hàng đầu là phép cộng dự báo. Đã gọi hàm tách thực tế cho cả hai, lưu nhãn và trang trong ram_raw.json, ram_clean.json. Cả hai gắn sai “Hiệu lực Khóa 75+” do nhãn cố định ở `tach_dieu_khoan_bo_nho.py:159`. Đuôi Điều 29 kéo đến trang 37 hoặc 36. Không dùng các nhãn này để đăng ký nguồn.

Mô phỏng `QuanLyDongBoChiMuc.lay_danh_sach_doan_hieu_luc` trong tiến trình riêng bằng hàng đọc từ DB, đối tượng Python thay ORM và kết quả kiểm định tệp mô phỏng. Giữ DIEU_KHOAN_LIEN_TRANG, BAT_SUBCHUNK_DIEU=False. Có nhiều đoạn cùng trang nên `dong_bo_chi_muc.py:127–131` giữ nguyên ranh giới. Đoạn cũ đã bị lọc theo số hiệu nên không trừ một lần nữa. Đã tái hiện 174 trước, 174 sau khi chỉ thay dữ liệu và 274 sau khi mô phỏng cho phép bản mới. Không nạp lại daemon.

**Quy tắc đóng gói.** Giữ 37 trang vật lý. 100 đoạn dự thảo phủ trang 1–31, gồm một đoạn quyết định và 99 đoạn quy chế. Tên điều trong duong_dan_tieu_de, so_trang là trang bắt đầu phần thân, trang_nguon ghi đủ trang thân, ref là khóa kiểm toán, chưa phải UUID. SHA-256 từng đoạn tính trên UTF-8 của noi_dung. Không đưa tiêu đề chương, khối ký hoặc biểu mẫu vào nội dung trả lời.

| Trang | Điểm cần kiểm soát |
|---|---|
| 1–4 | Tách QD, Điều 1–5. Điều 2 nối 2–3, Điều 5 nối 3–4. |
| 4–10 | Điều 6–11. Giữ Điều 7 khoản 7 điểm d cùng ngữ cảnh hạ tầng. Điều 12 có tiêu đề trang 10, nội dung từ 11. |
| 11–14 | Điều 12–15. Điều 13 nhảy 3 sang 5. Điều 14 in “Học cùng một hai chương trình”. Không coi tham chiếu đầu dòng Điều 16, Điều 5 ở trang 13 là đầu điều mới. |
| 14–22 | Điều 16 có bảng và các mục con. Tách 11 phần, giữ riêng dòng “3.” lặp sau mục 7 trang 22 dưới ref D16-thi, không đồng nhất với khoản 3 tính điểm. Trang 16 nhắc 3.3 nhưng không thấy tiêu đề 3.3 riêng. D16-3.5 dài 5.692 ký tự. Trước khi dùng cho hỏi điểm thưởng, cần đối chiếu bảng 17–19 theo hàng và kiểm tra giới hạn ngữ cảnh. |
| 22–24 | Điều 17–21. Điều 18 khoản 2 dẫn “khoản e Điều 5”, trong khi thời gian tối đa ở Điều 5 khoản 5. Điều 21 khoản 3 dẫn khoản 1 trong khi các điều kiện ở khoản 2. Giữ nguyên dẫn chiếu gốc, chặn câu cần tự suy đoán để sửa lỗi. |
| 24–31 | Điều 22–29. Tách quyền người học khỏi giảng viên, giữ nội dung liên trang. Không lấy Điều 28 khoản 5 làm thông báo tuyển sinh thực tế. |

## 3. Dữ liệu và phạm vi Q&A

`db_1545.json` chứa toàn bộ hàng liên quan. Tài liệu công khai `8b7dccf5-5681-4ea7-9f60-f1342eea260a`, tiêu đề và đơn vị ban hành phù hợp. Trường pham_vi_ap_dung giới hạn Kinh tế, CNTT, Kỹ thuật thiếu căn cứ. URL đang lưu chưa được xác nhận là đường dẫn chính thức đến đúng bản. Không sử dụng làm bằng chứng. Không có liên kết chủ đề, đối tượng hiện có SINH_VIEN, GIANG_VIEN, KHAC.

- Phiên bản 1.0 `2f3e8047-ea3e-46f8-86ef-998a93d9d1d0` đang DA_XAC_MINH_HIEU_LUC / HOAN_TAT, ngày ban hành 20/06/2023 và hiệu lực 01/07/2023 đều sai với bản được giao. Một trang tổng hợp, một đoạn `0e113717-2b9f-451f-a316-dd115be41d8d`, 0 tệp. Đoạn này có **18** tham chiếu trich_dan_tin_nhan, 0 liên kết trực tiếp theo doan_id ở hoi_dap_nguon.
- Q&A `be49ddae-1f5d-41cf-a817-ecaf1f50b302` đang CON_HIEU_LUC, DA_XAC_MINH. Câu hỏi “UTT có hệ đào tạo từ xa trình độ đại học cho người vừa đi làm vừa học không?”. Liên kết duy nhất `0f29cb1a-724f-47f9-b134-7bd10633f079` chỉ có ID tài liệu, thiếu phiên bản, đoạn, số hiệu và tên văn bản. “Điều 4, trang 1” sai vị trí.
- Quét 150 câu và 497 biến thể, cả câu trả lời, điều khoản, URL và số hiệu liên kết, bỏ dấu và chuẩn hóa dấu gạch. Đủ tám từ khóa yêu cầu và thêm ĐTTX, 1545, elearning, vừa học vừa làm, online, học qua mạng. `scan150.json` có kết quả theo trường. **13 câu khớp, chỉ be49ddae trực tiếp thuộc 1545.**
- `df6b864a` nói về quyền xin chuyển sang hình thức khác sau buộc thôi học, giữ căn cứ 1710. `91c5966c` thuộc chuẩn ngoại ngữ chính quy 6500. `27a8d842` đăng ký học phần qua Portal. `32248985, 53f45ac2, b529cb09` thuộc nhập học hoặc tuyển sinh. `4f84f5a8, 5faa3533, 773b3610, 966de0b3, db05902a, e19c0a8e` là dịch vụ, giấy tờ, nghỉ phép, phản ánh hoặc ký túc xá. Không chuyển các câu này sang 1545.

## 4. Đối chiếu mệnh đề

| Phát biểu hiện tại hoặc suy diễn cần kiểm tra | Phân loại | Căn cứ và xử lý |
|---|---|---|
| Trường có Quy chế ĐTTX trình độ đại học, số 1545 | GIU_NGUYEN | QĐ Điều 1–2, trang 1. Nêu giới hạn K76+. |
| Người đang đi làm chắc chắn được nhận, hoặc đây là hệ vừa làm vừa học | TACH_VE | Nghề nghiệp không đủ để kết luận trúng tuyển. Điều 2 khoản 2 và Điều 28 khoản 5. Tách điều kiện dự tuyển khỏi mô tả chương trình. |
| “Blended Learning” là tên phương thức duy nhất | CAN_SUA | Điều 4 trang 3 liệt kê Mạng máy tính và viễn thông, Thư tín, Phát thanh – Truyền hình và kết hợp. Khoản 4 cho phép trực tuyến hoặc kết hợp trực tiếp tùy nội dung. Điều 5 khoản 1 ưu tiên mạng máy tính và viễn thông. Không gắn nhãn tiếng Anh như thuật ngữ gốc. |
| Mở CNTT, Quản trị kinh doanh, Kế toán, Xây dựng cầu đường | THIEU_CAN_CU | Không có danh mục tuyển bốn ngành trong 37 trang. Điều 7 nêu điều kiện, Điều 28 khoản 5 yêu cầu công khai quyết định và thông báo riêng. |
| Linh hoạt, có E-learning, LMS | CAN_SUA | Điều 7 khoản 7 điểm d trang 6 ghi LMS, Vclass, diễn đàn. Điều 13 khoản 1 trang 11–12 ghi tín chỉ, tương tác và linh hoạt theo kế hoạch. Không hứa tự chọn toàn bộ lịch hoặc học hoàn toàn online. |
| Tối thiểu 70% thời lượng mỗi học phần trực tuyến | THIEU_CAN_CU | Điều 2 khoản 1 trang 2 là từ 50% tổng khối lượng **chương trình** theo một hoặc kết hợp phương thức ĐTTX. Không quy đổi thành tỷ lệ online, tập trung hoặc từng học phần. |
| Cố định 40% quá trình và 60% thi | CAN_SUA | Điều 16 trang 14–16. Mục 3.1 là 0,2 ĐCC + 0,3 ĐQT + 0,5 ĐKT. Mục 3.2 là 0,3 ĐQT + 0,7 ĐKT, nhóm gắn doanh nghiệp 0,5 + 0,5. Ngưỡng 60% ở khoản 2 là tham gia học lý thuyết. Thực hành yêu cầu đầy đủ, loại hỗn hợp xét riêng từng phần và còn nghĩa vụ tài chính. |
| Thi hết học phần trực tiếp hoặc trực tuyến có giám sát tùy chọn | CAN_SUA | Trang 22 trước Điều 17 quy định thi, đánh giá kết thúc trực tiếp tại Trường hoặc cơ sở phối hợp. Điều 16 khoản 1 trang 14 giới hạn đánh giá trực tuyến không quá 50% trọng số, ngoại lệ bảo vệ đồ án/khóa luận phải đủ điều kiện hội đồng, đồng thuận, ghi âm hình và lưu trữ. |
| Bằng giống chính quy, ghi hay không ghi hình thức | THIEU_CAN_CU | Điều 21 trang 23–24 quy định xét ít nhất 4 đợt/năm, điều kiện, thời hạn cấp 03 tháng từ khi đủ điều kiện và hoàn thành nghĩa vụ, phụ lục ghi kết quả học tập. Không suy diễn mẫu bằng hoặc tương đương. |

Các tỷ lệ và cách thi sai nằm trong **đoạn tổng hợp cũ**, không phải toàn bộ đều xuất hiện trong câu trả lời đang lưu. Không đưa các phần thi, điểm, cấp bằng vào câu hỏi chung.

### Bản nháp cho be49ddae

> Trường Đại học Công nghệ Giao thông vận tải ban hành Quy chế đào tạo từ xa trình độ đại học, áp dụng đối với các khóa tuyển sinh hình thức đào tạo từ xa trình độ đại học từ K76 về sau. Việc giảng dạy được thực hiện trực tuyến hoặc kết hợp trực tiếp tùy theo điều kiện và đặc thù từng nội dung của học phần trong chương trình đào tạo. Đào tạo từ xa được tổ chức theo tín chỉ. Trước khi tổ chức đào tạo, Viện Đào tạo liên tục và từ xa công khai quyết định đào tạo đối với chương trình sẽ tổ chức đào tạo và thông báo tuyển sinh trên trang thông tin điện tử của Trường.

Bốn nguồn theo thứ tự ưu tiên, phù hợp giới hạn 4 của `_xay_dung_cac_trich_dan_qa` tại dieu_tuyen.py:1171 và lời gọi :1566. Lưu từng UUID phiên bản và đoạn thực cùng metadata, không dùng ref hoặc ID mô phỏng làm khóa thật.

1. QD, Điều 1–2 quyết định, trang 1. Chọn làm căn cứ chính và so_trang=1.
2. D4-4, Điều 4 khoản 4 quy chế, trang 3.
3. D13-1, Điều 13 khoản 1, trang 11–12.
4. D28-5, Điều 28 khoản 5 điểm b và d, trang 31.

Giữ hai biến thể hỏi chung có dấu và không dấu. Biến thể “Vừa đi làm vừa học đại học từ xa UTT có những ngành nào?” cần tách ý định và từ chối khi thiếu thông báo. Trước mắt giữ nguyên hàng biến thể, chặn theo ý định trước exact/fuzzy. Nếu sửa biến thể trong DB phải mở rộng phạm vi ký và before-image. Không khẳng định người đang đi làm đương nhiên đủ điều kiện.

### Dry-run ngoại tuyến

Đọc đúng bốn đoạn, nối noi_dung, chuẩn hóa QA_EXACT qua chuan_hoa_ung_vien_qa. Mô phỏng DB_ONLY và DB_PHYSICAL ở cả ứng viên và từng nguồn, không tạo bản ghi. Gọi trực tiếp hai hàm theo yêu cầu.

| Phép đo | Kết quả |
|---|---|
| phan_tich_va_kiem_chung_phat_bieu trên đáp án cũ | False, NOT_IN_EVIDENCE |
| Bản nháp | True, ALL_CLAIMS_SUPPORTED. Danh sách claims rỗng nên cần đối chiếu thủ công như bảng trên. |
| BoDanhGiaCanCu.kiem_tra_ung_vien_qa nguyên trạng | **False** do số hiệu bị chặn tại ung_vien_rag.py:40,188. |
| Cùng hàm, chỉ trong tiến trình mô phỏng bỏ 1545 khỏi tập chặn, hoàn nguyên ngay | **True, Hợp lệ**. Hai biến thể chung đạt, biến thể hỏi ngành bị từ chối. |
| Tắt xác minh cả ứng viên hoặc một đoạn | False ở cả hai phép thử. |

Không có kết quả qa_gate=True trên runtime hiện tại. Mô phỏng là kiểm tra khả thi cho D6-4B, chưa chứng minh luồng sản phẩm sau triển khai. Không đưa ngoại lệ bỏ chặn toàn cục vào runtime.

## 5. Phiên bản, trigger và Undo

Đã kiểm tra pg_indexes, pg_constraint, pg_trigger và thân hàm từ pg_proc trên 5435. Xem schema.json và guard_catalog.json. Bốn hàm guard kiểm tra đều SECURITY DEFINER và chưa có nhánh D6_4. guard_d5_doc_table_dml cấm UPDATE, kể cả phien_ban_tai_lieu và tai_lieu. guard_tep_tai_lieu_dml và guard_hoi_dap_nguon_dml cũng cấm UPDATE. Không dùng câu lệnh đổi phiên bản thông thường trực tiếp.

| Lựa chọn | Hệ quả | Kết luận |
|---|---|---|
| A. Cùng tài liệu, phiên bản riêng | UNIQUE(so_hieu), UNIQUE(tai_lieu_id, nhan_phien_ban), UNIQUE(phien_ban_id) và UNIQUE(ma_bam_sha256) trên tệp cho phép nhãn mới và một PDF mới. Giữ nguyên trang và đoạn cũ. Cần ngoại lệ giới hạn để đổi trạng thái phiên bản và sửa phạm vi. | **Chọn A**. Không có cột dang_hieu_luc. |
| B. Sửa phiên bản 1.0 | Còn chỗ cho một tệp nhưng PDF sẽ hợp thức hóa nhầm đoạn cũ nếu để chung. Sửa nội dung tại chỗ làm thay đổi 18 trích dẫn lịch sử. DELETE bị FK RESTRICT của trich_dan_tin_nhan cản, hoi_dap_nguon dùng SET NULL. | Loại B. Không xóa hoặc ghi đè đoạn cũ. |

**Hợp đồng đề nghị cho đợt sau**

1. Khóa mục tiêu, kiểm tra sysid, baseline, trước ảnh toàn hàng bao gồm thời gian, null, metadata và FK. Ghim riêng hash 18 quan hệ lịch sử. Tạo UUID ổn định cho phiên bản nhãn 2025.03.12, tệp, trang, đoạn, liên kết. Kiểm tra faiss_id duy nhất nếu dùng, không bật FAISS.
2. Một giao dịch được ký. Chỉ cho UPDATE đúng UUID cũ và các cột đã duyệt, trạng thái HET_HIEU_LUC và phien_ban_thay_the_id trỏ bản mới. Đây là trạng thái loại bản tóm tắt khỏi chỉ mục. Không tự điền ngày bãi bỏ. Phiên bản mới DA_XAC_MINH_HIEU_LUC, HOAN_TAT, hai ngày 12/03/2025. Chỉ một bản được truy xuất. Sửa pham_vi_ap_dung dưới cùng mã thành ĐTTX đại học từ K76, nếu chủ dự án duyệt. Không đổi URL khi chưa có chứng cứ.
3. Chỉ cho danh sách INSERT cố định, 1 tệp, 37 trang, 100 đoạn. Thay liên kết rỗng bằng DELETE đúng ID và INSERT 4 liên kết mới. Sửa một Q&A và giữ CON_HIEU_LUC. Dự kiến **150 = 124/26, 34 tài liệu, 7 tệp, 216 liên kết, 274 đoạn**, 27 tài liệu chưa có PDF. Kiểm tra cuối giao dịch cả dữ liệu ngoài phạm vi và các điều kiện cấm. Không tắt trigger.
4. UNDO ký riêng, ghim target_run_id, yêu cầu trạng thái sau APPLY khớp và chưa có tham chiếu mới. Nếu có trích dẫn mới thì dừng và thiết kế bảo toàn lịch sử. Xóa 4 liên kết mới, phục hồi hàng Q&A, liên kết cũ đúng UUID, metadata và con trỏ phiên bản trước khi gỡ các hàng con rồi bản mới. Không dựa vào CASCADE. Đối chiếu SHA-256 trước/sau theo bảng nghiệp vụ, sắp theo PK, UTC, giữ null và thời gian. Giữ nhật ký audit nối tiếp. Tách kế hoạch xử lý tệp vật lý và đồng bộ RAM. Chưa kiểm chứng parity bằng ghi thử ở pha này.

## 6. G15+ và nguy cơ tràn phạm vi

`bm25_risk.json` lưu top 5 của 25 câu CH và 25 câu SC trước và sau mô phỏng, giữ nguyên nội dung câu. Nếu chỉ cho phép 1545 và thay bộ đoạn, 1545 xuất hiện trong **14/20** câu CH-001…020 (001–006, 009, 011, 012, 016–020), thêm CH-022…025, và **17/25** câu SC (02, 03, 04, 06, 07, 09, 11, 12, 13, 15, 16, 18, 19, 20, 21, 22, 25). Đây là thứ hạng trước lọc, không phải lỗi trả lời đã quan sát. Không thể bảo đảm chống tràn chỉ bằng giảm điểm.

| Thứ tự | Quy tắc cần thực hiện |
|---|---|
| G15.1 – xác thực | Thay chặn theo số hiệu bằng chính sách mặc định từ chối 1545, ngoại lệ phải đồng thời khớp UUID tài liệu, phiên bản đã duyệt đang hiệu lực, hash và kích thước tệp DB_PHYSICAL, ACL, danh sách đoạn mới. Luôn chặn UUID tóm tắt và bản cũ, thiếu bất cứ trường nào thì loại. Không cấp quyền dựa vào số hiệu do người hỏi nhập. |
| G15.2 – nhận diện | Chuẩn hóa Unicode, dấu, khoảng trắng, mã sinh viên và từ viết tắt. Dùng ranh giới từ cho “đttx”, “đào tạo từ xa”, “hệ từ xa”, “học từ xa”, số hiệu 1545 kèm ngữ cảnh quy chế. Blended, e-learning, LMS hay online đơn lẻ mơ hồ, cần thêm tín hiệu ĐTTX hoặc yêu cầu làm rõ. Không phân loại đăng ký online, dịch vụ công, điều khiển từ xa là ĐTTX. |
| G15.3 – hướng chuyển hệ | Giữ CHUYEN_SANG_TU_XA khi người học xuất phát từ chính quy hỏi quyền chuyển. Chọn nguồn chính quy đúng khóa, chặn 1545. AP_DUNG_HE_TU_XA chỉ xét 1545. Câu so sánh, nhiều hệ hoặc nhiều khóa phải tách vế, thiếu chứng cứ thì từ chối vế đó. |
| G15.4 – khóa | Phân biệt K75 và K76 thay vì chỉ TRUOC_K75/TU_K75. K73/K74/K75, mã 73…/74…/75… và khóa cũ không dùng 1545. K76+ vẫn phải có ngữ cảnh ĐTTX. Hỏi chung về văn bản được trả kèm giới hạn K76+. Hỏi áp dụng cá nhân thiếu khóa thì làm rõ, không tự gán khóa. |
| G15.5 – chủ đề | Câu học vụ chung, ĐHCQ, học bổng, miễn giảm, chuẩn đầu ra chính quy và tuyển sinh cấm 1545. Hỏi rõ quy chế ĐTTX loại 1710/368/4030/2754/238/6868/6500. Hỏi ngành, chỉ tiêu, điểm, phí hoặc tuyển sinh ĐTTX 2025 cần thông báo riêng. Không lấy Điều 28 làm chỉ tiêu. Dẫn chiếu 1710 ở trang 14, 22, 23, 24 không cho phép tự ghép văn bản. Chỉ nêu phần 1545 quy định trực tiếp. |
| G15.6 – số liệu | Cấm khẳng định tỷ lệ 70% online, công thức mặc định 40/60, thi cuối kỳ online tùy chọn hay danh sách bốn ngành. Phân biệt tỷ lệ toàn chương trình, trọng số đánh giá, điểm thành phần và điều kiện dự thi. Không cấm số 70 một cách máy móc vì có trọng số 0,7 hợp lệ. |

**Điểm đặt.** Dùng chung phân loại tại phan_dinh_khoa.py:205,464,1005,1122. Kiểm tra trước chọn top-k để 1545 không chiếm suất của 1710, lọc lại sau mở rộng và trước xuất từng trích dẫn. Nên giữ chỉ mục cơ sở cho câu không thuộc ĐTTX và một nhánh 1545 riêng để không đổi IDF của tập cũ. Kiểm tra cả fallback, bộ nhớ đệm, exact/fuzzy, từng nguồn và đường bổ sung liên trang. Rà soát ung_vien_rag.py:40,188, dong_bo_chi_muc.py:190–195,290–296,397, bo_danh_gia_can_cu.py:445,926,996, dieu_tuyen.py:1105,1171,1566,1640, bo_reranker.py:295. Regex bo_danh_gia_can_cu.py:848 **đã có 1545**. bo_tim_kiem.py:195,232 và bo_reranker.py:229–233 đã có nhánh tăng điểm nhưng chưa phân biệt chuyển hệ, K75 và tín hiệu yếu. Thay bằng kết quả phân loại chung. Không dùng nhãn K75 cố định khi xử lý 1545.

## 7. Hồi quy cần chuẩn bị

Các mốc 100/100, 25/25 và 17/20 + 5/5 là kết quả D6-3C. Không chạy lại pytest hoặc endpoint gửi câu hỏi ở D6-4A vì chúng có đường ghi dù rollback. Chưa xác nhận các mốc này cho D6-4B.

- `backend/kiem_thu/conftest.py:174–175` thêm nhánh P2C_D6_4_1545 với total=150, active=124, hold=26, links=216, d3_status=CON_HIEU_LUC nếu chọn đúng 4 liên kết. Pre/Undo vẫn P2C_D6_3_6868_6500. Kiểm cả hash vật lý đúng phiên bản, không chỉ biến stage.
- `test_pha2b_p1_guard_fixes.py:209–232` tiếp tục chặn QA 1710 khi thêm tiền tố hệ từ xa. `test_pha2b_p2_post_activation.py:68–85,193–236` tách kiểm tra sai nguồn khỏi từ chối tuyệt đối. Với câu học vụ không rõ khóa, khuyến nghị tiếp tục THIEU_CAN_CU. Thêm bản K76+ có đủ nguồn hỏi thời gian tối đa (Đ5.5), đăng ký (Đ12.2) hoặc cảnh báo (Đ18.1). Nếu cho phép trả có điều kiện khi thiếu khóa, phải điều chỉnh riêng các ca này theo stage. Giữ nguyên chuyển từ chính quy sang từ xa.
- `test_pha2b_p2e_cam_thi_du_thi.py:119–136` giữ từ chối câu vắng mặt thiếu khóa và loại học phần. Thêm trường hợp ĐTTX K76 lý thuyết/thực hành/hỗn hợp theo Đ16.2, không dùng 1710. `test_an_toan_du_lieu_runtime_staging.py`, `test_pha2c_d4_db_only_source_verification.py` và `test_pha2c_d6_3_6868_6500_guard.py` không cần đổi kỳ vọng hiện có. Giữ kiểm tra ngoại ngữ, CNTT và KTX.
- Đề xuất test mới `test_pha2c_d6_4_1545_guard.py` phủ sai UUID, tệp mất/sai một byte, bản cũ và Undo, câu ngành và ba biến thể, 4 trích dẫn, số liệu, K73–K76, MSV, viết tắt, chuyển hệ, không dấu, portal và cả hai chiều cách ly. Kiểm tra lại TC_082, Q33, ACC_VAL_21 cùng bộ 40 câu hỏi số quyết định.
- Scope lấy từ step4_staging_5435.py của D6-3B, kế thừa SC-24 sau D6-3C. SC-11 quá hạn không nêu khóa, nên giữ THIEU_CAN_CU và thêm ca K76 riêng theo Đ5.5 + Đ18.2, ghi chú dẫn chiếu lỗi. SC-12 K75 vẫn từ chối. SC-13 chuyển hệ giữ 1710. SC-24 giữ 6500. Không hạ tiêu chí cả 25 ca. CH-001…020 không được trích 1545, kiểm riêng CH-022…025 âm tính. Đánh giá cả từng ID và nguồn, không chỉ tổng điểm.

## 8. DECISIONS NEEDED FROM OWNER

1. **be49ddae** — Duyệt bản nháp 4 nguồn, giữ hoạt động, tách ý định hỏi ngành và điều kiện cho người đang làm việc. Có thể giữ nguyên biến thể nhưng phải chặn yêu cầu thiếu thông báo riêng.
2. **Phiên bản** — Chọn A, duyệt cập nhật phạm vi tài liệu, nhãn 2025.03.12, giữ lịch sử 18 trích dẫn, 37 trang, 100 đoạn đề xuất. Chốt xử lý bảng điểm dài và lỗi dẫn chiếu trước khi khóa hash.
3. **G15+** — Duyệt ngưỡng K76, phân biệt chuyển hệ, chính sách thiếu khóa, ngoại lệ xác thực theo phiên bản và kiểm thử ba chặng cách ly trước Staging.
4. **Ký D6-4B** — Đề xuất signer ngoại tuyến riêng và Runner riêng dùng chung schema chuẩn hóa, giao diện sign/verify-and-exec. RSA-2048 PKCS#1 v1.5 SHA-256, mật khẩu qua getpass, TTL tối đa 1.800 giây, không ghi đè mặc định. Ghim môi trường, SPKI, op APPLY/UNDO riêng, approval_id, SQL hash/bytes, PDF hash/bytes/path, UUID bản cũ/mới, hash trước/sau metadata, 37 trang, 100 đoạn, Q&A, liên kết cũ và 4 mới, cùng target_run_id cho Undo. Xác minh mọi trường ở Runner và Gate, chống dùng lại approval. Không sửa signer D6-3. Sau phê duyệt riêng mới thử khóa tạm, tamper, rollback đăng ký và đo parity trên cụm cách ly.

## 9. Hậu kiểm và dấu vết

Trước và sau dùng utt_app_runtime, SET TRANSACTION READ ONLY, chỉ SELECT rồi ROLLBACK, DB utt_ai_assistant_staging, sysid 7714358299993459420. Tổng 150 = 124/26, 34 tài liệu, 6 tệp, 213 liên kết, không liên kết 1892 hoặc 512. STT 52, STT 91, a0792008 đều CHO_RA_SOAT, tương ứng 2, 0, 0 nguồn. Hội thoại (10988, 22484, 6111) ở hai lần đo, chênh lệch (0, 0, 0). Sáu tệp trên đĩa khớp hash DB gồm 1710, 4030, 2754, 238, 6868 và 6500. PostgreSQL 5435 PID 67432, Backend 8001 PID 88752, Frontend 5174 PID 44312, HTTP 200 cho /, /openapi.json và trang Frontend. Không thực hiện DDL/DML/COMMIT, không kết nối cụm khác, không chạm Vault, không sửa mã, test hay thư mục PDF hoạt động.

### Kiểm kê thư mục cách ly

Đường dẫn tương đối từ `du_lieu_cach_ly/pha2c_d6_4_tu_xa/`. Báo cáo nằm ngoài thư mục này.

| Tệp | Byte | SHA-256 |
|---|---:|---|
| `bm25_risk.json` | 22554 | `a31c37c3b90c66913bd816ccb97a302d99414830e03d2789fcf82dcf313414bd` |
| `clean_pages.json` | 100539 | `93a6b46d40426c75773ddb277ac7d9580aedf63960a5ada03da099cc11939f92` |
| `db_1545.json` | 5841 | `2536a08f05549fb72ce16e88c3e7dc43deb98baa5528a2f044ae0e7b45c05b20` |
| `doan_tai_lieu.json` | 122819 | `07824c706bb0249c0a5b366a9b8c077f0354c8046f854f9702701882f2cd4777` |
| `doan_tai_lieu.txt` | 100189 | `068176b88dc44e51db07f3c695902ccb9af597e2e8d5f82415c44af6c893b5a2` |
| `grounding.json` | 2736 | `a344b6dfacfad32cca741bfc9ae863af5d193e1d04e36d5ccd633c8714c428d0` |
| `guard_catalog.json` | 1378 | `6b49b7ea9f4f94182afe81e05580529c027cfbd00973357d7801d9c0267d3628` |
| `layout.json` | 99302 | `55c0e02b51360d5109b3ffe7c7b77cf7d37f9f7536d6586b52613f3c41f7f284` |
| `p1.png` | 114761 | `33e5ed461c97af33eabde1f8b67b9296e9c0255c95dc1a62fee0911eb9b24776` |
| `p14.png` | 104862 | `a9e429ba1ed29d185e72e1652afd51e959561a9c48bd879c12fbab5577a3f531` |
| `p15.png` | 121072 | `dc0be56b0cc202a08876cad4e845c1d5d0e96fbbaaf3a854b25288233dcb35ea` |
| `p2.png` | 108384 | `48c563fd545a2fbf1c53e2e338a6967e6678b3dcbf90c557dea5dd10dd3b2efa` |
| `p22.png` | 123000 | `5c49b4d06f50b8ea03939e95b3ba6d4b5328f96b7b41f483828e371aed47f3be` |
| `p23.png` | 129496 | `117e517daa3c2e20e534b5a4da93bf7a19c8d7588d381073b8cae05b23057525` |
| `p24.png` | 126134 | `430d26d724e5c4b022851ddcd293a4b27206e745db46584f7b53df18e04f3c03` |
| `p3.png` | 130320 | `4bf04a3154bfb323f053e5832d03e502a57198ea10d4c0ff14e774b2fe942c72` |
| `p37.png` | 3070 | `19f2257b73ed154ad7bab834f5abf3e98c20cedd77d86fb98d91e4e98ab5eaf5` |
| `page_map.json` | 7264 | `ef73413a4a544a83d3a5565f4c0d698d4dcd6180226f509a7f8f8fd1460c651f` |
| `pages.json` | 97429 | `1fce698dcbec0bcd9642705d4b6509c01294ffab088e5771f13f833979c066f1` |
| `ram_clean.json` | 29071 | `f4536231c7e2c8feb2983827b990fb8ea6aa4bb29e2b02db725e169ab0d54d11` |
| `ram_raw.json` | 13669 | `109f7b24958c7d1713f95caca3190c988ff2f7daa5edac5d7bee43ebf9d5c844` |
| `scan150.json` | 44783 | `5e344c7af99ceab0007ed3067cb50ce09ba51ed32346a0a884c025740be454c0` |
| `schema.json` | 11393 | `877359cebbedc74bdd74bf806bb61b079a222bdb2077749decf87710e5eb72e2` |
| `source_copies/QD_1545_2025_DAO_TAO_TU_XA.pdf` | 486944 | `67836d384c2ba8fc1f767cc0459ae5dffaa2e83af9b769ae0bfaae807ccbd174` |
