# PHA 2C-D6-4B — QĐ 1545, Guard G15 và kiểm thử cô lập

Ngày 17/12/2026. Hoàn tất kiểm thử D6-4B. Chờ Chủ dự án khóa hash. Chưa quảng bá PDF 1545 hoặc chạy Gate, APPLY, UNDO trên Staging.

## 1. Phạm vi và nguồn

Staging 127.0.0.1 cổng 5435, utt_ai_assistant_staging, sysid 7714358299993459420. Dùng pg_dump -Fc với default_transaction_read_only=on. Khôi phục bằng pg_restore --exit-on-error vào database mới utt_d64_test_20261217 trên 127.0.0.1 cổng 5438, sysid 7719108662472740996. Cả hai exit 0. Tệp nguồn dưới du_lieu_cach_ly/pha2c_d6_4_tu_xa, kiểm tra trước và sau.

| Đầu vào | Byte | SHA-256 |
|---|---:|---|
| source_copies/QD_1545_2025_DAO_TAO_TU_XA.pdf | 486944 | 67836d384c2ba8fc1f767cc0459ae5dffaa2e83af9b769ae0bfaae807ccbd174 |
| doan_tai_lieu.json | 122819 | 07824c706bb0249c0a5b366a9b8c077f0354c8046f854f9702701882f2cd4777 |
| grounding.json | 2736 | a344b6dfacfad32cca741bfc9ae863af5d193e1d04e36d5ccd633c8714c428d0 |

[Hash trước khi sửa](../../../du_lieu_cach_ly/pha2c_d6_4_tu_xa/prepatch_d6_4b/SHA256SUMS.txt). Đã lưu bản sao theo cấu trúc backend trước khi vá. Không sửa kỳ vọng kiểm thử cũ. Các tệp mới không có bản trước.

## 2. Kết quả

| Môi trường | QA | Tài liệu / PDF / liên kết | BM25 gốc + ĐTTX | Pytest | Scope | Benchmark |
|---|---|---|---|---|---|---|
| 5438 trước APPLY | 150 = 124/26 | 34 / 6 / 213 | 174 + 0 | 105/105 | 25/25 | 17/20 + 5/5 |
| 5438 sau APPLY | 150 = 124/26 | 34 / 7 / 216 | 174 + 100 | 105/105 | 25/25 | 17/20 + 5/5 |
| 5438 sau UNDO | 150 = 124/26 | 34 / 6 / 213 | 174 + 0 | 105/105 | 25/25 | 17/20 + 5/5 |
| 5435 kiểm thử tiến trình riêng | 150 = 124/26 | 34 / 6 / 213 | 174 + 0 | 105/105 | 25/25 | 17/20 + 5/5 |

Sau APPLY dùng UTT_TEST_RELEASE_STAGE=P2C_D6_4_1545. Các lượt còn lại dùng P2C_D6_3_6868_6500. Pytest chạy với thư mục tạm riêng và -p no:cacheprovider. Lượt cuối từng chặng exit 0, có 6 cảnh báo cấu hình Pydantic cũ. Lượt đầu sau APPLY phát hiện nhận nhầm “học phần tối đa” thành “hạn tối đa” khi bỏ dấu. Đã thêm ranh giới từ và chạy lại toàn bộ chặng sau APPLY. Lượt Pre-Apply ban đầu đi trước sửa này. Post-Undo trên cùng dữ liệu đã kiểm thử lại mã cuối.

Không lệch bất kỳ trạng thái hoặc danh sách số hiệu trích dẫn nào của 50 ID so với trước APPLY. SC-11 và SC-12 THIEU_CAN_CU, không trích dẫn. SC-13 DA_TRA_LOI từ 1710, SC-24 DA_TRA_LOI từ 6500. CH-001…025 không trích 1545. CH-013, CH-017, CH-019 vẫn thiếu câu trả lời. SHA-256 của từ điển IDF gốc sắp khóa bằng JSON là `46499bfad643c3af680adeb961e30e72468bde1712c39ee1f9aa3138e547f6f2` ở cả bốn lượt. Xem d64b_scope1.json đến d64b_scope4.json trong thư mục cách ly.

**Phân biệt hai chế độ thử.** Trên 5438 có ghi hội thoại trong giao dịch ngoài và rollback. Trên 5435 đặt PGOPTIONS=-c default_transaction_read_only=on, UTT_TEST_READ_ONLY=1 và SET TRANSACTION READ ONLY. Fixture giữ các đối tượng phiên, tin nhắn và trích dẫn mới trong RAM, cấp UUID và thời gian tạo trước khi flush. Đã bổ sung thời gian sau khi lần đầu chạy scope bị lỗi xác thực DTO. Truy vấn và xử lý câu hỏi chạy trên DB thật ở cả hai chế độ. Kiểm thử 5435 không kiểm tra lưu hội thoại xuống đĩa. Không gọi HTTP gửi câu hỏi.

## 3. Thiết kế và giới hạn

- G15.1 kiểm tra số hiệu, ACL công khai, trạng thái, UUID tài liệu 8b7dccf5-5681-4ea7-9f60-f1342eea260a, phiên bản 7dcf973b-eca1-5e08-98b9-ea82f86e6a13 nhãn 2025.03.12, tệp 68f4f8d2-4db9-5b75-b51f-5fa3a03217e8 và hợp đồng 100 đoạn. Kiểm lại DB_PHYSICAL khi trả lời. Bản cũ 2f3e8047 và đoạn 0e113717 bị loại. Kiểm thử sai UUID, thiếu đoạn, ACL, nội dung, mất hoặc đổi một byte PDF.
- G15.2–G15.5 định tuyến trước exact/fuzzy. CHUYEN_SANG_TU_XA giữ đường 1710. Tín hiệu online/LMS/Portal riêng lẻ không mở 1545. Hỏi học vụ ĐTTX cần khóa phù hợp. Chặn ngành, tuyển sinh, học phí, học bổng, chuẩn đầu ra và yêu cầu ngoài phạm vi. Mã 1545 đã có trong regex nhận diện số hiệu. Chỉ mục mới tách khỏi 174 đoạn gốc.
- Nhánh ĐTTX giới hạn đầu ra theo ý định và tham chiếu đã duyệt. Không tự tổng hợp tất cả 29 điều. BM25 riêng truy xuất 100 đoạn, thứ tự trích dẫn do hợp đồng quyết định. Q&A be49ddae và hai biến thể chung lấy câu trả lời đã ghim, bốn trích dẫn QD, D4-4, D13-1, D28-5 theo thứ tự, có K76. Biến thể hỏi ngành bị từ chối. Không sửa hàng biến thể. Các ca K76 dùng QD kết hợp Đ5.5, Đ12.2, Đ18.1 hoặc Đ16.2 theo ý định. Giữ nguyên bảng và dẫn chiếu bất thường. G15.6 loại thông tin sai cũ, không cấm trọng số 0,7 hợp lệ.
- SQL tạo phiên bản mới và đổi trạng thái bản cũ, không gán ngày bãi bỏ. Giữ URL, đổi phạm vi. Nạp 1 tệp, 37 trang, 100 đoạn. Thay 1 liên kết rỗng bằng 4 liên kết. DB_PHYSICAL sau APPLY có 1710, 4030, 2754, 238, 6868, 6500, 1545. Còn 27 tài liệu thiếu PDF. Không còn liên kết 512 hoặc 1892.
- Gate thêm quyền UPDATE theo cột phạm vi và trạng thái/con trỏ thay thế cho utt_migrator, SELECT hai bảng lịch sử và biến thể cho utt_audit_owner để kiểm hash. Gate phân nhánh theo giao dịch đã tiêu thụ approval, bảng, UUID, cột và xác minh hash trạng thái trước/sau bằng exception. Các nhánh cũ được giữ. Khi tạo mới, timestamp lấy từ giao dịch, hash trạng thái sau loại riêng thời điểm tạo của hàng mới. Hash so sánh Undo bao gồm đầy đủ timestamp của hàng cũ.
- Với check_asserts=off, cả 9 phép thử cho utt_migrator bị từ chối P0001 và 9 phép thử cho utt_app_runtime bị từ chối 42501. Gồm UPDATE bản 1.0, DELETE đoạn cũ, sửa be49ddae, STT 52/91, a0792008 và ba câu B2. Các phép thử âm đều rollback.

## 4. Chữ ký, APPLY và Targeted Undo trên 5438

Gate exit 0. Hai khóa thử RSA-2048 riêng được mã hóa, chỉ mô phỏng getpass trong tiến trình thử. Sign --help không có tùy chọn mật khẩu, TTL cho phép 1–1800 giây. Từ chối ghi đè mặc định. Với cả hai thao tác, OpenSSL Verified OK và Runner dry-verify-only exit 0. Đổi một byte manifest bị cả hai chặn. Đổi một byte SQL bị Runner chặn trước thực thi. Đăng ký bằng utt_dba_breakglass và chạy bằng utt_migrator, REG_EXIT=0 và EXEC_EXIT=0 cả hai lần.

| Thao tác | approval_id thử | run_id được tạo hoặc hoàn tác |
|---|---|---|
| APPLY | edfb0729-fdc3-4cac-8c90-6f650d967948 | 672819db-94f4-47a2-851a-c7f31d62747c |
| UNDO | 75ebd527-76be-4c94-88b3-666fe9ebf14e | 672819db-94f4-47a2-851a-c7f31d62747c |

[Hợp đồng UUID và SHA-256](../../../du_lieu_cach_ly/pha2c_d6_4_tu_xa/d64b_contract.json) · [APPLY](../../../du_lieu_cach_ly/pha2c_d6_4_tu_xa/d64b_PHASE2C_D6_4_1545_APPLY.json) · [UNDO](../../../du_lieu_cach_ly/pha2c_d6_4_tu_xa/d64b_PHASE2C_D6_4_1545_UNDO.json)

- SHA-256 hợp đồng JSON UTF-8 sắp khóa `44a1f0c4a0b7e8ae524ad67bc0269c09358cc5a20eb8f5399a4371a67df505ee`.
- Hash 4 hàng mới `a9fc9806bf8720e0da6330289238988a4c80135a980b0fa157d2f2e2c7534560`. Hash 4 UUID cần gỡ `bc9ced4adad730ed704d60ab03708b76f7de79bb9dec366d18fd268b9b268fca`.
- UNDO kiểm target_run_id, trạng thái và không có trích dẫn mới tới 100 đoạn. Xóa tường minh theo FK, phục hồi dữ liệu cũ đã ghim trong SQL. Không dựa vào CASCADE. Không cho rằng có thể Undo nếu đã phát sinh trích dẫn hoặc dữ liệu nghiệp vụ đã đổi. Không thử ghi thêm trích dẫn ngoài phạm vi để ép điều kiện lỗi này.

### SHA-256 trước APPLY và sau UNDO

Quy ước PostgreSQL UTC, từng hàng to_jsonb dạng text, sắp theo COLLATE C, nối bằng LF và SHA-256 UTF-8. [Trước](../../../du_lieu_cach_ly/pha2c_d6_4_tu_xa/d64b_snapshot1.json) · [Sau APPLY](../../../du_lieu_cach_ly/pha2c_d6_4_tu_xa/d64b_snapshot2.json) · [Sau Undo](../../../du_lieu_cach_ly/pha2c_d6_4_tu_xa/d64b_snapshot3.json). Dòng trich_dan_tin_nhan chỉ gồm 18 quan hệ của đoạn cũ. Dữ liệu 5435 cũng đã đối chiếu khớp cả 9 hash.

| Bảng | SHA-256 trùng nhau |
|---|---|
| tai_lieu | 3e02f6fc06a410bf2d75d2859490e9076654ea2e764318ccfc4608e51e0c5ee9 |
| phien_ban_tai_lieu | 25de37709e70f7df4d88b808f023d28b04108449ee75d0f454110f4d305dc5c3 |
| trang_tai_lieu | 449d8f997dcba3b312e71e1f06767c2159f5267b72339373b616dbc539a0d000 |
| doan_tai_lieu | 37986041688fc887adf0c250c2180c5c9f78a6979a4674b1fe2176461d94b662 |
| tep_tai_lieu | 19d314d6e58bbb3ef45e9b7f6be35e75c8d8ee40a16c14b13201ec12d36f2d3a |
| kho_hoi_dap | c424aa1bfee12f65051034546dca3c04f8c9f74b9cb054776080052109ef297f |
| hoi_dap_nguon | 8dd11f50b7ec2ab955ba877669c82f87ce975157d0883efd687e4f00cf30be4f |
| bien_the_cau_hoi | 0a19c27b388660037118126164182eaf46cc12564f76382dd2504b977cfd1036 |
| trich_dan_tin_nhan | b7b6334c3486dd95401529424a25f41314b75f2728e47f6dac4539b33fff4df1 |

## 5. Staging và dọn dẹp

5435 giữ 150 câu, 124 còn hiệu lực, 26 chờ rà soát, 34 tài liệu, 6 tệp và 213 liên kết. 0 liên kết 1892 và 512. STT 52, 91, a0792008 đều CHO_RA_SOAT, tương ứng 2, 0, 0 nguồn. Hội thoại trước và sau (10988, 22484, 6111). 6 PDF khớp hash DB. PID PostgreSQL 67432, Backend 88752, Frontend 44312. HTTP 200 tại 8001/, 8001/openapi.json, 5174/. Không restart nên daemon đang chạy vẫn là bản trước G15. Không bật LLM hoặc FAISS. Không dùng Vault thật hoặc khóa thật.

Đã xóa khóa riêng tạm sau mỗi lần ký và thư mục test_5438 gồm dump và PDF mô phỏng. Giữ database thử sau Undo để bảo toàn audit, bao gồm các bản ghi khóa công khai thử và Gate. Không đụng database khác trên 5438. Tên DB thử được ghim trong Gate, Runner và cấu hình kiểm thử. Không dùng ID thử cho Staging.

## 6. Danh sách đề nghị khóa trước D6-4C

### Mã runtime và kiểm thử

| Tệp | Byte | SHA-256 |
|---|---:|---|
| backend/ung_dung/api/v1/dieu_tuyen.py | 110683 | 688b8a78a542a5de4f56913be5a59ad1aea12772f0750fee7ae5a9e832782f11 |
| backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py | 24098 | 125031177b8e76130b8ea8655a81f04db6cbe4f41d839bf69a0438717d261fcb |
| backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py | 14867 | 1e586cbe64e3fe81614ae274046337598353f235de6a65035160a285d51bfeba |
| backend/ung_dung/chia_doan/tach_dieu_khoan_bo_nho.py | 28154 | adf07c8042887de0349f54c42c22d1aaad6603b8234026ac57b397304a708196 |
| backend/kiem_thu/conftest.py | 10238 | a5845b20f77d20ffde7b25481e28e9507c6aa8b6adbead67b4f3f2d9c9a3ad32 |
| backend/ung_dung/tien_ich/guard_1545.py | 6995 | 751862208f2a6b1a7839aff5ad5adc8ff89395c4df0ba0cff711e5b8e0940871 |
| backend/kiem_thu/test_pha2c_d6_4_1545_guard.py | 5109 | d94eecc399cb7c15600dc0153d55396e095c88bd55f4085f3c25e49e8c4f3996 |

### Năm artifact D6-4

| Tệp | Byte | SHA-256 |
|---|---:|---|
| docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-DBA-D6-4-GATE.sql | 57060 | 9d28cf0f5ce735b0663775cf2f49f328ecf189f0f22eb696af6a384034726ec9 |
| docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D6-4-1545-APPLY-DRAFT.sql | 229244 | 7748c0861b3873e5e4a708473c5d9037048b4a8414d6786089c3f9b6184e7a4b |
| docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D6-4-1545-TARGETED-UNDO-DRAFT.sql | 8208 | b1d19ff26e04c3785f8de99104bf9a7a68c6908a963b07c2943ca5921a9a78de |
| backend/cong_cu/ky_manifest_p2c_d6_4.py | 6291 | 3b98f371353d17f9230ebe37cef3e244e053872ea24bbd7178b062e06c53fdd1 |
| backend/cong_cu/chay_artifact_sql_p2c_d6_4.py | 16970 | ec4733063dca889e149db6e7c38357add29940d9dc8e1aac9c6fa4bb5daf8805 |

Chưa có phê duyệt thực thi D6-4C. Trước khi phát hành cần đối chiếu lại hash, baseline, backup và restore test, Gate, kiểm tra PDF tại đường dẫn đã ký và chờ Chủ dự án ký riêng cho 5435. Không dùng thao tác D6-3 hay khóa thử.
