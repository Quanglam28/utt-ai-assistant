# D7 · Duyệt câu trả lời từ Live Chat

Nhánh `feat/d7-livechat-qa-review` dùng kho đề xuất riêng. Cả ba cờ mặc định tắt. Khi tắt, FastAPI giữ nguyên tuyến hỏi đáp và mô hình trả về D6. Không cần tạo bảng D7 để chạy D6.

## Chạy thử

**Kiểm thử tự động** từ thư mục `backend` với Python của dự án, pytest, psycopg và PostgreSQL 16.

```powershell
python -B -X utf8 kiem_thu/chay_d7_doc_lap.py
```

Nếu cần, đặt `PG_BIN` trỏ tới thư mục chứa `initdb` và `pg_ctl`. Lệnh tạo cụm PostgreSQL tạm trên loopback, chọn cổng trống, tạo dữ liệu giả lập và kiểm tra UP → DOWN → UP. Tiến trình pytest riêng dùng `--noconftest` để không nạp kết nối của bộ D6. Từng bài dùng giao dịch ngoài và savepoint. Cụm tạm dừng khi kết thúc.

**Dùng thử giao diện** trên một cụm dev đã có schema nền UTT, dữ liệu mẫu, vai trò `utt_app_runtime` với quyền chạy ứng dụng và hai tài khoản riêng. Đặt tên DB `utt_d7_dev`, ví dụ dùng cổng `55464`. Tránh mọi biến kết nối kế thừa từ Staging. Không sao chép dữ liệu cá nhân để thử.

1. Từ `backend`, dùng tài khoản chủ schema dev để chạy `psql -h 127.0.0.1 -p 55464 -U <chu_schema_dev> -d utt_d7_dev -v ON_ERROR_STOP=1 -f di_chuyen_du_lieu/d7_up.sql`. Thay tên tài khoản trước khi chạy. DOWN xóa dữ liệu ba bảng mới, chỉ dùng để tháo bản thử. Cặp migration từ chối các cổng 5432, 5433, 5435, 5438 và DB ngoài nhóm D7.
2. Tạo biến môi trường riêng cho tiến trình dev. `URL_CSDL` phải dùng `postgresql+psycopg` với `utt_app_runtime`, đúng tên DB và cổng dev. Dùng `KHOA_BI_MAT_JWT` ngẫu nhiên riêng, không ghi bí mật vào Git. Chạy trong thư mục `backend`.

```powershell
$env:MOI_TRUONG = 'dev'
$env:BAT_BUOC_MUC_TIEU_STAGING = 'False'
$env:BAT_DE_XUAT_QA_LIVE_CHAT = 'True'
$env:BAT_KIEM_DUYET_QA = 'True'
$env:BAT_XUAT_BAN_QA_LIVE_CHAT = 'True'
$env:DONG_BANG_KHO_TRI_THUC = 'False'
$env:CHE_DO_XAC_MINH_TEP_GOC = 'DB_ONLY'
$env:BAT_LLM = 'False'
$env:FAISS_ACTIVE = 'False'
$env:WS_ALLOWED_ORIGINS = 'http://127.0.0.1:5175'
python -m uvicorn ung_dung.chinh:ung_dung --host 127.0.0.1 --port 8002
```

3. Trong cửa sổ riêng tại `frontend`, đặt `$env:VITE_API_URL = 'http://127.0.0.1:8002'` rồi chạy `npm run dev -- --host 127.0.0.1 --port 5175`. Mở `http://127.0.0.1:5175/` và `/can-bo` ở hai hồ sơ trình duyệt.
4. Cán bộ phụ trách chọn tin mình gửi, bấm **+ Lưu vào kho chờ duyệt**, kiểm tra câu hỏi gốc, bỏ chi tiết riêng tư. Hướng dẫn nghiệp vụ cần hạn dùng trước khi duyệt. Quy chế cần đoạn nguồn từ PDF công khai đã xác minh. Cần đọc và đối chiếu nội dung thật, công cụ che thông tin chỉ hỗ trợ nhận diện một số mẫu.
5. Dùng tài khoản khác có vai trò `KIEM_DUYET_QA` hoặc `QUAN_TRI_VIEN`. Vào **Chờ rà soát QA**, kiểm tra trùng lặp, nguồn, phạm vi rồi tích ba ô. Thay thế sẽ đồng thời thu hồi bản cũ. Đặt cờ đóng băng và khởi động lại để thử khóa duyệt HTTP 503.
6. Hỏi lại câu cùng đối tượng. Câu hỏi phải nêu đúng khóa và hệ nếu bản có giới hạn. D6 chạy trước. D7 chỉ tiếp nhận một số lý do thiếu dữ liệu chung, so khớp thận trọng theo chuỗi từ và bỏ qua trường hợp có nhiều ứng viên. Khi thiếu thông tin hoặc gặp từ chối cứng, giữ kết quả gốc. Nhãn cán bộ chỉ hiện trên phản hồi D7, không tạo trích dẫn PDF giả.
7. Mỗi phiên đã nhận phản hồi có thể báo sai một lần mỗi phiên bản. Hai phiên báo sai sẽ đưa bản về hàng chờ. Đây là kiểm tra theo phiên, không xác minh hai người khác nhau. Hết hạn được xử lý khi có truy vấn. Tắt ba cờ và khởi động lại để ngừng sử dụng D7 mà vẫn giữ các đề xuất.

## Tệp triển khai

| Nhóm | Tệp trong dự án |
| --- | --- |
| Tạo mới · SQL | `backend/di_chuyen_du_lieu/d7_up.sql`, `backend/di_chuyen_du_lieu/d7_down.sql` |
| Tạo mới · Backend | `backend/ung_dung/api/v1/de_xuat_qa.py`, `backend/ung_dung/live_chat/kho_de_xuat.py` |
| Sửa · Backend | Trong `backend/ung_dung/` gồm `cau_hinh/cai_dat.py`, `chinh.py`, `luoc_do/khuon_mau.py`, `tien_ich/bao_mat.py` |
| Tạo mới · Kiểm thử | `backend/kiem_thu/chay_d7_doc_lap.py`, `backend/kiem_thu/test_de_xuat_qa_live_chat.py` |
| Tạo mới · Giao diện | Trong `frontend/src/thanh_phan/quan_tri/` gồm `SoanDeXuat.tsx`, `QuanLyChoRaSoatQA.tsx` |
| Sửa · Giao diện | Trong `frontend/src/` gồm `dich_vu/dich_vu_api.ts`, `kieu_du_lieu/mo_hinh.ts`, `trang/BangDieuKhienCanBo.tsx`, `thanh_phan/tro_ly_ao/ManHinhTroChuyen.tsx` |
| Tạo mới · Tài liệu | `docs/07-live-chat/D7-LIVECHAT-QA-REVIEW.md` |

## Chốt hồi quy D7 ngày 18/12/2026

**E2E đạt 7/7 bước** trên Edge với Vite `5175`, API `8002` và PostgreSQL DEV `55464`. Đã kiểm tra chatbot thiếu căn cứ, chuyển Live Chat, lưu đề xuất, từ chối, yêu cầu sửa và gửi lại, duyệt xuất bản, tái sử dụng và báo sai. Hai phiên báo sai đưa phiếu về `CHO_RA_SOAT`. Chatbot ngừng dùng câu trả lời đó.

- Đợt 1 chỉnh bố cục hai cột, thông tin và ngữ cảnh phiếu, chọn khóa kèm cảnh báo, nút làm mới và nhãn đoạn nguồn, cùng thẻ nguồn trong bản xem trước.
- Đợt 2 cho phép bỏ từ đệm và đảo nhẹ cụm từ khi vẫn giữ đủ từ chính. Đã thử lại trên DEV với “có thể” và câu đảo cụm. Khác khóa, thiếu khóa hoặc đổi “mượn” thành “trả” đều bị chặn. Sau khi duyệt, màn hình tự mở **Đã xuất bản (Hiệu lực)** và chọn đúng phiếu. Đã thu hồi phiếu thử riêng.

| Kiểm tra trước commit | Kết quả |
| --- | --- |
| Pytest D7 trên PostgreSQL tạm | 35/35 đạt |
| Pytest D6-4C với ba cờ D7 tắt | 105/105 đạt, 0 lỗi, 0 bỏ qua. Chạy chỉ đọc với `P2C_D6_4_1545`, `UTT_TEST_READ_ONLY=1` và `default_transaction_read_only=on`. |
| `npm run build` | TypeScript và Vite đạt, 0 lỗi |
| 13 tệp khóa D6-4 | 13/13 khớp kích thước và SHA-256 đã duyệt |

Đối chiếu Staging 5435 từ 12:13:54 đến 12:15:58 (UTC+7) cho thấy số dòng khớp 33/33 bảng và hash toàn bảng khớp 32/33. Chỉ `trang_thai_can_bo.lan_cuoi_hoat_dong` thay đổi từ 12:13:38 sang 12:15:38, phù hợp với heartbeat. Bảng vẫn có một dòng và hash của các trường còn lại giữ nguyên. Bộ kiểm thử dùng kết nối chỉ đọc. Không chạy migration trên Staging.

## Kết quả đợt đầu ngày 18/12/2026

| Kiểm tra | Kết quả |
| --- | --- |
| PostgreSQL tạm và API D7 | UP → DOWN → UP và 18/18 Pytest đạt. Đã thử JWT, quyền duyệt, tách người đề xuất và người duyệt, thông tin cá nhân, báo sai, hết hạn, thay thế, thu hồi, khóa duyệt và đổi nội dung tệp thử cùng kích thước. |
| D6 khi tắt cờ | 105 đạt, 0 lỗi, 0 bỏ qua. Chạy riêng với kết nối chỉ đọc. |
| Scope và Benchmark | 25/25 Scope. Benchmark trả lời 17/20 và từ chối đúng 5/5. CH-013, CH-017, CH-019 vẫn thiếu căn cứ. Trạng thái và danh sách trích dẫn khớp 50/50 câu so với kết quả chuẩn. |
| BM25, IDF và nguồn vật lý | 174 + 100 đoạn, 7/34 tài liệu xác minh được. SHA-256 từ điển IDF gốc `46499bfad643c3af680adeb961e30e72468bde1712c39ee1f9aa3138e547f6f2`. |
| Giao diện | `npm run build` đạt. Vite cảnh báo gói JS chính 501,39 kB sau nén gọn. Đợt đầu dùng Edge với API giả lập để kiểm tra lưu, ẩn MSSV, duyệt, đóng băng, nhãn nguồn và báo sai. |
| Mốc khóa | 13/13 tệp khớp kích thước và SHA-256 phê duyệt. `audit_ops.check_d64_state(true)` đạt. |

Kết quả D6 lưu tại `du_lieu_cach_ly/pha2c_d6_4_tu_xa/d7_check_1797528961402_final/` gồm `pytest.xml`, `pytest.log` và `scope_benchmark.json`. Bộ pytest có cảnh báo về API thư viện sắp bỏ.

### Ngoại lệ khi đối chiếu Staging

Đọc `utt_ai_assistant_staging` trên 127.0.0.1:5435, sysid `7714358299993459420`, bằng giao dịch chỉ đọc. Hai lần đo khoảng 00:28 và 00:50 UTC+7. Số dòng khớp **33/33**, SHA-256 khớp **32/33**. Không đủ bằng chứng xác nhận toàn bộ Staging bất biến. Không chạy migration, không ghi dữ liệu hay dừng Backend trên Staging.

Bảng `trang_thai_can_bo` giữ 1 dòng. Hai lần quan sát bổ sung cho thấy cùng mã cán bộ đã ẩn danh và cùng trạng thái trực tuyến, nhưng `lan_cuoi_hoat_dong` chuyển từ 00:46:56 sang 00:49:38. Nhật ký Backend 8001 có các lệnh POST heartbeat trả HTTP 200. Luồng này ghi giờ hoạt động khi nhận heartbeat. Nếu cần 33/33 hash trùng, phải đo lại trong khoảng không có heartbeat và tiến trình ghi khác.

<details>
<summary>Đối chiếu 33 bảng public</summary>

SHA-256 tính trên các dòng JSONB sắp theo chuỗi với collation C, nối bằng ký tự xuống dòng và mã hóa UTF-8. Bảng rỗng có kết quả NULL.

| Bảng | Số dòng trước và sau | SHA-256 trước | Sau |
| --- | ---: | --- | --- |
| `bien_the_cau_hoi` | 497 | `e8b8334c02f76787a7db362ff11485f7a8ad8620f394ac8e7bae2aabb1580435` | Khớp |
| `cau_hinh_he_thong` | 0 | `NULL` | Khớp |
| `cau_hoi_kiem_thu` | 0 | `NULL` | Khớp |
| `chu_de_tai_lieu` | 7 | `e88c8ecdd13390da2630ae547702f6441b8b33ae868465b9336c4c766f31860d` | Khớp |
| `danh_gia_phan_hoi` | 0 | `NULL` | Khớp |
| `doan_tai_lieu` | 212 | `ba3d26a2286af1f072910f9bfc22e4a434ceda9f2277168eb73b8100c99b2c41` | Khớp |
| `doi_tuong_nguoi_dung` | 7 | `e4cdf714729ad6f27698d2c353457d7bc7e049112a580ea4548f95665dac4842` | Khớp |
| `hoi_dap_chu_de` | 56 | `0ead2a10ba42b479be2f70e269dcfdc7d8b5ea95b94fab8d7bb2ffe2238ba62f` | Khớp |
| `hoi_dap_doi_tuong` | 196 | `f8bee71915fe1c7952226b4118d189c02d54864c0df07fa41aa6daab582f5c06` | Khớp |
| `hoi_dap_nguon` | 216 | `c71fd1543e7199539956cbb9ea61e26f248520bc8767b7c2cd20efcec71517c3` | Khớp |
| `ket_qua_kiem_thu` | 0 | `NULL` | Khớp |
| `kho_hoi_dap` | 150 | `7bdf9c33ff57ce57e56b2d6eae91b1e3f4f8622a5be7785cd6e112cb417d0d1c` | Khớp |
| `lich_su_cap_nhat_hoi_dap` | 12 | `48cc52b627e336e2bbeb937767be3c3326d92484717fc079122538b1d29be10a` | Khớp |
| `nguoi_dung` | 3 | `defb3bedab2e88f071a24e3572a93c0c96d6615d1ff532a05acccc047f532d5d` | Khớp |
| `nhat_ky_he_thong` | 0 | `NULL` | Khớp |
| `phien_ban_tai_lieu` | 35 | `4a2891261112af504232e634292df57875cb16e58f5815663a55fbcf73041ea9` | Khớp |
| `phien_ho_tro_truc_tiep` | 46 | `5c3fb961243b64f972e10b7b7c21c09c983d6193acca8800931f85d3e67bbaba` | Khớp |
| `phien_hoi_thoai` | 10990 | `7bb8f0ec3088e4dfdab2b31db86ac60d44d8fd4c3a65a513b26aecb6c743be39` | Khớp |
| `sieu_du_lieu_tai_lieu` | 0 | `NULL` | Khớp |
| `tac_vu_xu_ly` | 0 | `NULL` | Khớp |
| `tai_lieu` | 34 | `520e569407df28f938f674792d28a2a0e85147e6ca94f2f4b278edc6bd8288a4` | Khớp |
| `tai_lieu_chu_de` | 12 | `f162b59d60e36fbee0701b05da86ad137f2c664732b450f99481700c4e286107` | Khớp |
| `tai_lieu_doi_tuong` | 90 | `c8f73bc221acc0b683112f26dec50bc380673267c5f5545581ab15f6897b5f42` | Khớp |
| `tep_tai_lieu` | 7 | `b1a316f34fdb9b775d81518d89434f614427d6d5980fe9d16b4182a19537f869` | Khớp |
| `ticket_ho_tro` | 46 | `2ec5256ce6f6ba37850049de9cc6551036068377778b65c85eb2921faaf783fe` | Khớp |
| `tin_nhan` | 22494 | `be875b650a4d8a73fd9c82acbf6aead5bcc2e0fdd397270070c51276d368f1cc` | Khớp |
| `tin_nhan_ho_tro` | 213 | `466d92616d7265dadd8b114b68c1ecb518976b86b538865c7a953aeaee52e38f` | Khớp |
| `trang_tai_lieu` | 136 | `050f2a1d1e8b18d01bbded258a4f807ce69900c80aa659da490aacb7a0d86e83` | Khớp |
| `trang_thai_can_bo` | 1 | `49310001d8921d740219342a8457360af1d142d1b881d28a279af1cb7a9fb19c` | `9298e4f6949dd5da45076909e4fe74f07e7f5ea74126a1a31e709e50880e62d7` |
| `trich_dan_tin_nhan` | 6119 | `7710fb3180fd0237fa2c3de2b4ef2c50129b2a588fea57d3b70d8412f8ea5835` | Khớp |
| `tu_dien_thuat_ngu` | 0 | `NULL` | Khớp |
| `vai_tro` | 3 | `47755050786c667b680a217ec2902b660194528d3c06f47e10e5e920d9e553e4` | Khớp |
| `vai_tro_nguoi_dung` | 3 | `e3ad7d51946e17489dd23c9124e6e604152e4fd1ecb877634ddb5e0622c836df` | Khớp |

</details>
