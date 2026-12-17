# PHA 2C-D5b-1c — BÁO CÁO KHẮC PHỤC LỖI RUNTIME GUARD TRƯỚC KHI TRIỂN KHAI PDF `4030`

## 1. Kết luận tổng hợp
**Trạng thái:** `PASS`

- Toàn bộ 4 lỗi Runtime Guard **G1–G4** (cùng **2** lỗi phát hiện bổ sung **G5–G6** khi chạy đủ 79 bài hồi quy trên cụm cô lập `5438` ở trạng thái đang Apply `4030`) đã được khắc phục tối thiểu trong `backend/ung_dung/tien_ich/phan_dinh_khoa.py`.
- Đã kiểm thử đạt 100% trên PostgreSQL cô lập `5438` ở cả **3 cấu hình** (Trước Apply -> Sau Apply `4030` -> Sau Targeted Undo): **`84/84`** pytest (`79` hồi quy cũ + `5` test mới), **`25/25`** scope, **`5/5`** unanswerable, **`6/6`** dương tính HBKKHT & **`9/9`** ca âm tính, **`100%`** khớp SHA-256 trước/sau Undo.
- Đã triển khai bản vá lên Backend Staging `127.0.0.1:8001` (`DB_ONLY`) và xác minh toàn bộ bất biến Staging `127.0.0.1:5435` nguyên vẹn (`150` Q&A `128/22`, `175` link, `tep_tai_lieu=1`, `audit=5/5/5/5/1`, `7` Q&A `512` còn lại không đổi).

---

## 2. Nguyên nhân gốc rễ và Cách sửa G1–G4 (kèm G5–G6 phát hiện khi hồi quy)

| Nhóm lỗi | Nguyên nhân gốc rễ | Cách sửa đã áp dụng (`phan_dinh_khoa.py`) |
|---|---|---|
| **G1 — Nhận diện TBCHT & dấu phẩy/chấm thập phân** | Dòng `452` trước sửa chỉ nhận `["gpa", "3.60", "3.20", "2.50"]`, bỏ sót thuật ngữ `"TBCHT"`, `"điểm trung bình chung học tập"` và chuẩn dấu phẩy `"2,50"`, `"3,20"`, `"3,60"` trong PDF `4030`. | Chuẩn hóa số thập phân `re.sub(r"(\d),(\d)", r"\1.\2", nd_body)` (không làm tròn), hỗ trợ `"tbcht"`, `"diem trung binh chung hoc tap"`, `"gpa"` và kiểm tra đúng hạng mức từng loại (`loai kha` / `2.50`, `loai gioi` / `3.20`, `xuat sac` / `3.60`), không suy diễn đủ điều kiện chỉ từ GPA đơn lẻ. |
| **G2 — Phân loại học bổng & Tách đa ý định** | Nhóm `"HOC_BONG"` gộp chung mọi học bổng; `4030` chưa bị chặn cho học bổng doanh nghiệp/tài trợ, Thủ khoa/Á khoa, khen thưởng tốt nghiệp; `"Thủ khoa và Á khoa..."` bị tách sai thành `"Thủ khoa"` đơn lẻ. | Tách nhóm `"HOC_BONG_KHAC"` trong `_NHOM_CHU_DE`; `tach_y_dinh_thong_minh` không tách vế có tập chủ đề là tập con của nhau (`Thủ khoa và Á khoa...`), nhưng tách rành mạch câu hỗn hợp (`HBKKHT loại Khá` + `học bổng Thủ khoa đầu vào`) để vế `4030` vẫn trả lời đúng và vế thiếu nguồn báo chưa đủ căn cứ; chặn `"4030"` (và đoạn không khớp loại) đối với đầu vào, Thủ khoa/Á khoa, HSG quốc gia/quốc tế, doanh nghiệp/tài trợ và khen thưởng tốt nghiệp. |
| **G3 — Phân biệt Học bổng với Chính sách học phí** | `4030` chưa bị chặn đối với câu hỏi miễn giảm học phí, hỗ trợ chi phí học tập, hộ nghèo/cận nghèo (`cc86bb2f`), thương binh/bệnh binh (`1d0f9096`), khuyết tật; `tach_y_dinh_thong_minh` có nguy cơ tách `"học bổng ra sao"` khỏi `"hộ nghèo, cận nghèo"`. | Thêm `"4030"` vào danh sách chặn nhóm chính sách học phí/miễn giảm; buộc đoạn nguồn chứa từ khóa nhóm chính sách tương ứng (`ho ngheo`, `can ngheo`, `ho tro chi phi hoc tap`, ...); bảo vệ `cc86bb2f` giữ nguyên là một truy vấn nguyên vẹn và luôn trả `THIEU_CAN_CU`. |
| **G4 — Không nhầm ĐKHP / Kỳ phụ hè (`CH-017`)** | `4030` trang `4–5` có cụm `"học kỳ mới"`, `"tối đa 01 tuần"` khiến BM25 kéo `4030` vào trả lời `CH-017` (`"Thời gian ĐKHP kỳ phụ hè cho sv khóa 73 khi nào mở?"`). | Chặn `"4030"` trong nhánh hỏi `dkhp`, `dang ky hoc phan`, `dang ky mon`, `mo dang ky`, `lich dang ky`, `ky phu`, `hoc ky phu`, `hoc ky he`, `ky he` mà không làm ảnh hưởng `CH-010` (`1710` kỳ phụ hè) hay guard `CH-025` về thời khóa biểu chi tiết. |
| **G5 — Điểm rèn luyện (hồi quy `test_boost_root_cause_fixes.py`)** | Mục `7c` mới chặn `["1710", "368"]` cho câu hỏi thang/xếp loại điểm rèn luyện không nhắc học bổng (`"Các mức xếp loại điểm rèn luyện sinh viên ở UTT?"`), làm `4030` trang `3–4` lọt vào khi đang Apply. | Thêm `"4030"` vào kiểm tra `7c` (`if "hoc bong" not in ch_kd and any(s in sh for s in ["1710", "368", "4030"])`). |
| **G6 — Quy đổi điểm 10 / điểm chữ / thang 4 (hồi quy `ead23672` biến thể `K73`)** | Nhánh `"quy doi"` kiểm tra `thang diem 4` trong `nd_body`; `4030` trang `4` (Điều 3) có cụm `"thang điểm 4"` nên lọt qua khi `1710` bị chặn cho `K73`. | Chặn `"4030"` trong nhánh `"quy doi"` khi câu hỏi hỏi quy đổi `diem chu`, `thang diem 4`, `diem 10`. |

> [!NOTE]
> **Thay đổi ngoài `phan_dinh_khoa.py` (trong phạm vi mục 6):**
> Chỉ bổ sung 1 nhánh stage profile `P2C_D5_4030` (`total=150, active=128, hold=22, links=183, d3_status=CON_HIEU_LUC`) vào `xac_minh_ho_so_trang_thai_pha2c()` tại [conftest.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/conftest.py#L168-L170) để toàn bộ `79` kiểm thử hồi quy cũ kiểm chứng được đúng trạng thái `183` liên kết khi `4030` đang được Apply trên `5438`; các cấu hình `P2C_D2B_BASELINE` (`123/27`, `175`) và `P2C_D3_5QA` (`128/22`, `175`) giữ nguyên tuyệt đối. Không sửa `bo_danh_gia_can_cu.py` hay bất kỳ artifact Gate/SQL/Runner D5 nào.

---

## 3. SHA-256 Code, Test & Artifact (Trước và Sau)

| Tệp | Trước sửa | Sau sửa / Hiện hành | Ghi chú |
|---|---|---|---|
| `backend/ung_dung/tien_ich/phan_dinh_khoa.py` | `a19159c2c9db92db8d6ade098f9e6e513d6705ad56c7abe4abc109fd3916c03b` | `2d8fd4291477e1162471fa5de0ba616744761db4ce51332291f7952f56727509` | Bản gốc đã sao lưu tại `scratch/p2cd5b_1c_backup/phan_dinh_khoa.py.bak` |
| `backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py` | `45262da715be41a5827615ab3224ee66919c865371155dc6630ef1bbdd96ae3a` | `45262da715be41a5827615ab3224ee66919c865371155dc6630ef1bbdd96ae3a` | Không thay đổi |
| `backend/kiem_thu/conftest.py` | *(chưa có `P2C_D5_4030`)* | `e731fc852c169953348b10689c101d7b294ccf913ba0c15508ac96511028080c` | Chỉ thêm stage `P2C_D5_4030` (`183` links) |
| `backend/kiem_thu/test_pha2c_d5b1c_4030_guard.py` | *(mới)* | `410c45b19dbcc465cd6b4b830df765be9f80a4608d0fa9c4d6f8ac7517cc6b06` | `5` bài test (4 unit/contract G1–G4 + 1 E2E DB_ONLY) |
| `PHASE2C-DBA-D5-GATE.sql` | `359516167f8a9dd6eb2c600643958a5e51b5332f22b9e9846223ea3a604a4d35` | `359516167f8a9dd6eb2c600643958a5e51b5332f22b9e9846223ea3a604a4d35` | Giữ nguyên 100% |
| `PHASE2C-D5-APPLY-4030-DRAFT.sql` | `f81549523e585dacd645b720cdde73fb1bcfd199ae853b2defe9edbad15e5204` | `f81549523e585dacd645b720cdde73fb1bcfd199ae853b2defe9edbad15e5204` | Giữ nguyên 100% |
| `PHASE2C-D5-TARGETED-UNDO-DRAFT.sql` | `e58475854e35169754dc690207fed3becf004640b70ffcb988a098cd3de1b89b` | `e58475854e35169754dc690207fed3becf004640b70ffcb988a098cd3de1b89b` | Giữ nguyên 100% |
| `backend/cong_cu/chay_artifact_sql_p2c_d5.py` | `de7c7922746733af253bd04f8a5942f78f5bbd3ca6f5a72118155cff1e6bb6d4` | `de7c7922746733af253bd04f8a5942f78f5bbd3ca6f5a72118155cff1e6bb6d4` | Giữ nguyên 100% |

---

## 4. Kết quả Kiểm thử 3 Cấu hình trên PostgreSQL Cô lập `5438` (`sysid=7719108662472740996`)

| Chỉ số / Hạng mục | A. Trước Apply `4030` | B. Sau Apply `4030` (`run_id=c35a27f8-680a-415e-8db5-f90805623436`) | C. Sau Targeted Undo |
|---|---|---|---|
| `kho_hoi_dap` (`tot / active / hold`) | `150 / 128 / 22` | `150 / 128 / 22` | `150 / 128 / 22` |
| `hoi_dap_nguon` / `tep_tai_lieu` / `tai_lieu` | `175` / `1` / `29` | `183` / `2` / `30` | `175` / `1` / `29` |
| `DB_PHYSICAL` | `['1710/QĐ-ĐHCNGTVT']` | `['1710/QĐ-ĐHCNGTVT', '4030/QĐ-ĐHCNGTVT']` | `['1710/QĐ-ĐHCNGTVT']` |
| `6/6` HBKKHT dương tính + `K74`/`K75` + hỗn hợp | `4/4` Q&A trả `THIEU_CAN_CU` | **`6/6` `DA_TRA_LOI`** + mixed `4030` & `chưa đủ căn cứ` PASS | **`4/4` trở lại `THIEU_CAN_CU`** |
| `9/9` ca âm tính (`cc86bb2f`, `CH-017`, `CH-025`, đầu vào, Thủ khoa, tốt nghiệp, doanh nghiệp, MGHP, con TB) | `9/9` `THIEU_CAN_CU` | **`9/9` `THIEU_CAN_CU`** | `9/9` `THIEU_CAN_CU` |
| Benchmark 25 câu (`ans` / `unans`) | `12/20` / `5/5` (`CH-015=THIEU_CAN_CU`) | **`13/20`** / **`5/5`** (`CH-015=DA_TRA_LOI`, `CH-017=THIEU_CAN_CU`, `CH-025=THIEU_CAN_CU`) | `12/20` / `5/5` (`CH-015=THIEU_CAN_CU`) |
| Kiểm thử phạm vi (`25/25`) | **`25/25`** | **`25/25`** | **`25/25`** |
| `pytest` (79 hồi quy cũ + 5 test mới = 84) | **`84 passed, 0 failed`** (`77.53s`) | **`84 passed, 0 failed`** (`80.97s`, `P2C_D5_4030`) | **`84 passed, 0 failed`** (`79.23s`) |
| `qa_sha` / `hdn_sha` parity | `f28dfb4b...` / `412a1c2b...` | `43b553d6...` / `4eda9fa6...` | **`f28dfb4b...` / `412a1c2b...`** (khớp 100%) |

---

## 5. Triển khai & Hậu kiểm Backend Staging `8001` và Staging `5435`

### 5.1. Bằng chứng Backend `8001` nạp code mới và giữ nguyên cấu hình `DB_ONLY`
- Quá trình restart chạy duy nhất tiến trình Backend Staging `127.0.0.1:8001` (`PID 40176`, command `python -m uvicorn ung_dung.chinh:ung_dung --host 127.0.0.1 --port 8001`; không restart PostgreSQL `5435` hay Vite `5174`).
- Thời điểm khởi tạo tiến trình `PID 40176`: `2026-12-14T21:23:34.6784340+07:00` **sau** `CODE_MTIME` của `phan_dinh_khoa.py` (`21:17:44.3953231+07:00`) và `PYC_MTIME` (`21:18:12.8086665+07:00`).
- Biến môi trường tiến trình `8001`: `MOI_TRUONG=staging`, `BAT_BUOC_MUC_TIEU_STAGING=True`, `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY`, `BAT_BUOC_TEP_GOC_TU_DB=True`, `BAT_LLM=False`, `FAISS_ACTIVE=False`, `DONG_BANG_KHO_TRI_THUC=True`, `CHE_DO_CHIA_DOAN_BO_NHO=DIEU_KHOAN_LIEN_TRANG`, `BAT_SUBCHUNK_DIEU=False`.
- Kiểm tra trực tiếp HTTP `127.0.0.1:8001`: `GET /` trả HTTP `200`, `GET /openapi.json` trả HTTP `200` (`UTT AI Assistant`), `POST /api/v1/tai-lieu/tai-len` (chưa xác thực) bị chặn `401 Unauthorized`; `pg_stat_activity` trên `5435` ghi nhận kết nối ứng dụng qua `utt_app_runtime` (`2` kết nối), `0` kết nối `utt_ung_dung`.

### 5.2. Kết quả kiểm thử trên Staging `5435` (chưa nạp `4030`) & Bất biến
- `pytest` toàn bộ `84` bài (`79` hồi quy cũ + `5` test mới G1–G4, `UTT_TEST_RELEASE_STAGE=P2C_D3_5QA`, dùng Savepoint Rollback): **`84 passed, 0 failed` (`82.19s`)**.
- Benchmark 25 câu trên `5435`: **`12/20`** có đáp án, **`5/5`** từ chối đúng.
- Kiểm thử phạm vi trên `5435`: **`25/25 PASS`**.
- Toàn bộ bất biến Staging `5435` giữ nguyên 100%:
  - `system_identifier = 7714358299993459420`
  - `kho_hoi_dap = 150` (`128 CON_HIEU_LUC / 22 CHO_RA_SOAT`)
  - `hoi_dap_nguon = 175`, `tai_lieu = 29`, `tep_tai_lieu = 1` (chỉ `1710/QĐ-ĐHCNGTVT` đạt `DB_PHYSICAL`)
  - `audit_ops = 5/5/5/5/1` (`approved_releases/consumed_approvals/audit_runs/audit_events/audit_created_files`)
  - `STT 52 = ('CHO_RA_SOAT', 2)`, `STT 91 = ('CHO_RA_SOAT', 0)`
  - Hội thoại = `10984 / 22470 / 6111`
  - `7` Q&A còn lại gắn `512` (`rem7=7` trên tổng `all512=11`) giữ nguyên 100%, không trả lời nhầm từ `512` hay tài liệu thiếu PDF.
  - `D:\UTT  CHATBOX\du_lieu\*.pdf` vẫn chỉ có duy nhất `QUYET_DINH_1710_QD_DHCNGTVT.pdf` (`1.021.476` bytes).

---

## 6. Điều kiện còn thiếu trước khi DBA Gate D5 được phép áp dụng

1. Quyết định phê duyệt riêng cho bước **Backup checkpoint pre-D5 (`pg_dump -Fc` + restore test cô lập)** và áp dụng **`PHASE2C-DBA-D5-GATE.sql`** lên Staging `5435`.
2. Quyết định phê duyệt **quảng bá tệp PDF `4030`** sang `du_lieu/QUYET_DINH_4030_QD_DHCNGTVT.pdf` (xác minh SHA-256 `b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a`).
3. Chủ dự án **tự ký manifest RSA-2048** bằng khóa thật `UTT-OWNER-RSA2048-2026` qua `chay_artifact_sql_p2c_d5.py sign`, DBA đăng ký `approved_releases` và chạy `PHASE2C-D5-APPLY-4030-DRAFT.sql`, sau đó đồng bộ lại chỉ mục RAM cho Backend `8001`.
