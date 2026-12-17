# BÁO CÁO PHA 2C-D5a: KIỂM KÊ VÀ ƯU TIÊN BỔ SUNG 28 TÀI LIỆU GỐC (READ-ONLY)

- **Trạng thái cổng:** `READY_FOR_SOURCE_ACQUISITION`
- **Ngày kiểm kê:** 2026-12-14
- **Chế độ thực thi:** `READ-ONLY` hoàn toàn (0 DDL/DML, 0 thay đổi `tep_tai_lieu`, 0 tải đè vào `du_lieu/`, giữ nguyên `DB_ONLY` trên Backend `8001`).

---

## 1. DANH SÁCH ĐỦ 29 TÀI LIỆU VÀ TRẠNG THÁI NGUỒN (`DB_PHYSICAL` / `MISSING`)

Kiểm kê toàn bộ `29` tài liệu (`29` phiên bản trong `public.tai_lieu` / `public.phien_ban_tai_lieu`) trên Staging `5435`, kết hợp quét `16` tệp `.pdf`/`.docx`/`.html` trong workspace:
- Chỉ có **`1/29`** tài liệu có PDF gốc xác minh (`DB_PHYSICAL`): `1710/QĐ-ĐHCNGTVT` (`du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf`, `1021476` bytes, SHA-256 `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab`, `30` trang).
- Toàn bộ **`28/29`** tài liệu còn lại đều đang ở trạng thái **`MISSING`** trong `public.tep_tai_lieu` (`tep_tai_lieu = 1` chỉ riêng cho `1710`). Trong workspace ngoài `du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf` và `du_lieu/trang_1710.html` (`25932` B) không có PDF thật nào khác cho `28` văn bản này (`13` tệp dưới `du_lieu/tai_lieu_goc/`, `du_lieu/thu_nghiem/`, `du_lieu/tai_lieu_da_xu_ly/` là tệp mẫu thử nghiệm `TEST_DOC_*` / `ASTU_*` và `1` slide thuyết trình).
- Tất cả `28` số hiệu chưa có PDF gốc đồng thời nằm trong danh sách cách ly `SO_HIEU_BI_CHAN_MAC_DINH` của runtime.

| # | `so_hieu` | `ma_tai_lieu` | `phien_ban_id` | Hiệu lực | Phạm vi | Trang / Đoạn | Q&A (HL/RS) | Link | Trạng thái PDF | Lý do chưa xác minh / Chứng cứ |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `01/DA-DHCNGTVT-2025` | `0c26d8e8-d30e-41ba-a683-064e47340381` | `5237c3c5-af6f-4ce0-98da-cee937d25160` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 3 / 4 | 23 (23/0) | 23 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; bị chặn tại `SO_HIEU_BI_CHAN_MAC_DINH`; DB ghi URL `https://utt.edu.vn/tuyensinh` |
| 2 | `1710/QĐ-ĐHCNGTVT` | `437e269e-8acc-4cca-8973-aa1cdb9bf4d9` | `0bfb5194-97e0-4e31-84d3-1deef5e75253` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 30 / 30 | 16 (15/1) | 44 | **DB_PHYSICAL** | Đã đăng ký `tep_tai_lieu` + khớp `du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf` (`1021476` B, SHA-256 `1e478b5b...`) |
| 3 | `01/GT-DHCNGTVT` | `c4cb0ea9-f267-4048-8359-e5d5c83fb452` | `0d22afc3-0b32-46e2-b9d6-07b7553183d4` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 2 / 3 | 13 (13/0) | 13 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; bị chặn tại `SO_HIEU_BI_CHAN_MAC_DINH`; URL DB `https://utt.edu.vn/vn/utt/gioi-thieu-n18.html` |
| 4 | `512/QD-DHCNGTVT-CTHSSV` | `f4346f0f-fa42-4e6b-bdfd-f65ba0ab36fe` | `e360145d-95e3-441d-9f9a-d4494f8492cf` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 2 / 2 | 11 (11/0) | 11 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; bị chặn tại `SO_HIEU_BI_CHAN_MAC_DINH`; số hiệu không khớp `2754/QĐ-ĐHCNGTVT` thực tế |
| 5 | `215/QD-DHCNGTVT-KTX` | `83bbcaf3-9d25-4d52-8c43-76c3f634038f` | `6a649a66-c25c-40a1-9530-b4e9f200fdd1` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 7 (7/0) | 7 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; bị chặn tại `SO_HIEU_BI_CHAN_MAC_DINH`; URL DB `https://utt.edu.vn/vn/utt/ky-tuc-xa-sinh-vien-n50.html` |
| 6 | `1672/QĐ-ĐHCNGTVT-KTĐBCL` | `a8d8d5ea-c0e9-456c-b25b-154416d135df` | `4534fd28-5f93-496e-ac14-5945936771ec` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 6 (6/0) | 6 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; trên `utt.edu.vn` số `1672/QĐ` thực tế là QĐ Hội đồng GS/PGS 2022 (lệch chủ đề) |
| 7 | `312/TB-HĐTS-2025` | `71498453-c2b1-40d8-9ab3-1b1d49a5b8dc` | `01d9821b-714e-4fbe-bb16-2fa5f7a623fd` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 5 (5/0) | 5 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; bị chặn vì mâu thuẫn thông báo điểm sàn chính thức 2025 |
| 8 | `689/QD-DHCNGTVT-KHCN` | `1de3c093-72c2-44b0-b455-b8844035a2c4` | `0c2593cc-8a0b-45ac-9931-ffe6e8461029` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 2 / 2 | 5 (5/0) | 5 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; bị chặn tại `SO_HIEU_BI_CHAN_MAC_DINH`; chưa có PDF gốc |
| 9 | `845/QĐ-ĐHCNGTVT-VP` | `2ec1fb81-9869-4369-b6ba-2d0884458416` | `cfb1e784-afb7-40c0-91db-5fc2b02bba13` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 5 (5/0) | 5 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; bị chặn tại `SO_HIEU_BI_CHAN_MAC_DINH`; chưa có PDF công khai |
| 10 | `3789/QĐ-ĐHCNGTVT` | `90ae4019-e1c5-4b3b-b31a-25601cccab60` | `e8339996-e4db-4900-8849-0cc38b76746f` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 4 (4/0) | 4 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; QĐ số `3789/QĐ-ĐHCNGTVT` (14/11/2018) có ghi nhận trên `utt.edu.vn` |
| 11 | `4027/QĐ-ĐHCNGTVT` | `038623cd-04f1-4c0f-b849-6df98683c2ba` | `355c679d-298a-4e77-8dca-49de590a052a` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 4 (4/0) | 4 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; đoạn DB có chi tiết thêm so với nội quy công khai (02/12/2016) |
| 12 | `782/HD-ĐT-2024` | `a3269193-81c2-4c30-be8c-ae264cb8963f` | `7945d95e-ed62-4888-bbb5-f8c7b8378de3` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 4 (4/0) | 4 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; bị chặn tại `SO_HIEU_BI_CHAN_MAC_DINH` |
| 13 | `1453/QĐ-ĐHCNGTVT` | `143ce547-62c3-4171-89f4-db134582fb3b` | `48b9a1b4-2e82-4c83-8aae-78d8173961c3` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 3 (3/0) | 3 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; QĐ 23/08/2011 có trên `utt.edu.vn`, DB chỉ có 1 đoạn tóm tắt |
| 14 | `1892/QĐ-ĐHCNGTVT-ĐT` | `733961e9-a366-41c7-bc62-9bedfc11a659` | `98133fce-bdd8-4498-839a-c6d26de354d1` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 2 | 3 (3/0) | 3 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; không khớp số hiệu công khai trên `utt.edu.vn` |
| 15 | `2104/QC-ĐHCNGTVT-TCCB` | `53ce6b2a-7aac-41bb-84e8-5fa5c163b44b` | `b720464e-60ea-4a8a-a4d1-5bbdeb463b95` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 3 (3/0) | 3 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; bị chặn tại `SO_HIEU_BI_CHAN_MAC_DINH` |
| 16 | `3827/QĐ-ĐHCNGTVT` | `56dacb4a-1205-418e-9710-5ca1517fd855` | `86bcec06-2a21-4740-9f26-79ed54802fce` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 3 (3/0) | 3 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; QĐ 29/06/2022 có trên `utt.edu.vn`, DB chỉ có 1 đoạn tóm tắt |
| 17 | `921/TB-CTHSSV-2024` | `e88982d8-4465-415f-8ba4-d9ba32ad5bb7` | `b847afd5-ccb6-407c-b665-e02a5563b031` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 3 (3/0) | 3 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; bị chặn tại `SO_HIEU_BI_CHAN_MAC_DINH` |
| 18 | `12/QC-HĐT-2023` | `b2cab6d8-7fc2-4b3d-8a30-91d35ee33e24` | `9e4fcea5-13fa-427f-88d5-ef394e265b48` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 2 (2/0) | 2 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; bị chặn tại `SO_HIEU_BI_CHAN_MAC_DINH` |
| 19 | `1439/QĐ-ĐHCNGTVT` | `a4575176-82e0-47b3-a668-1ffe44d01795` | `c6cc090f-3f07-4131-8c34-d4fc7310f0f7` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 2 (2/0) | 2 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; địa chỉ Tân Thịnh cũ trong DB đã lỗi thời |
| 20 | `1441/QĐ-ĐHCNGTVT` | `b7b86df4-8583-4091-8441-0ab437bf6d61` | `821d5625-3678-4ce3-9219-70d493182df2` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 2 (2/0) | 2 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; QĐ 23/08/2011 có trên `utt.edu.vn` |
| 21 | `1457/QĐ-ĐHCNGTVT` | `58b71bb8-9e1d-45de-8149-65a7a150845d` | `2be51fe4-f992-4aab-b660-db87648e04d2` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 2 (2/0) | 2 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; QĐ 23/08/2011 có trên `utt.edu.vn` |
| 22 | `542/TB-CTHSSV-2024` | `a5856707-0d76-442e-9790-56c3d2f5073d` | `5a5e84e1-6086-419b-a57f-d5f55def147c` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 2 (2/0) | 2 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; bị chặn tại `SO_HIEU_BI_CHAN_MAC_DINH` |
| 23 | `1545/QĐ-ĐHCNGTVT` | `8b7dccf5-5681-4ea7-9f60-f1342eea260a` | `2f3e8047-ea3e-46f8-86ef-998a93d9d1d0` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 1 / 1 | 1 (1/0) | 1 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; DB ghi 2023-06-20 trái QĐ 1545 (12/03/2025) |
| 24 | `456/TB-DHCNGTVT-TCKT` | `50d38b18-3627-413d-8a5f-76801f957ed7` | `f90dc338-6bf0-4b6d-be2b-95ba02f4c5c8` | `CHUA_XAC_MINH` | `CONG_KHAI` | 1 / 2 | 6 (0/6) | 6 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; phiên bản `CHUA_XAC_MINH`; toàn bộ 6 Q&A đang `CHO_RA_SOAT` |
| 25 | `3318/QC-ĐHCNGTVT` | `1e65d4a5-3bcd-4bcf-8bed-caf1709863c1` | `39960c94-4aa8-411a-b7c7-3f5e4e1a8d1c` | `CHUA_XAC_MINH` | `NOI_BO_CAN_BO` | 1 / 1 | 4 (0/4) | 4 | **MISSING** | Thiếu `tep_tai_lieu`; nội bộ cán bộ (`NOI_BO_CAN_BO`); phiên bản `CHUA_XAC_MINH` |
| 26 | `102/QC-DHCNGTVT-NB` | `6a0db23b-fac4-45ec-8e1a-fcc276fb81cb` | `18dd6433-7357-4769-b17a-3770ed9b3f21` | `CHUA_XAC_MINH` | `NOI_BO_CAN_BO` | 2 / 2 | 3 (0/3) | 3 | **MISSING** | Thiếu `tep_tai_lieu`; nội bộ cán bộ (`NOI_BO_CAN_BO`); phiên bản `CHUA_XAC_MINH` |
| 27 | `128/HD-TCKT-2024` | `cea1c6e7-b287-4f53-8938-e2b26b33ab83` | `cf254480-6e09-4ca3-aa3f-f53b7de20bbe` | `CHUA_XAC_MINH` | `CONG_KHAI` | 1 / 1 | 3 (0/3) | 3 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; phiên bản `CHUA_XAC_MINH`; dữ liệu STK rủi ro |
| 28 | `108/TB-TCKT-2025` | `a8776cc3-9140-4b2f-9db2-966dfd6a54fd` | `176e3d5b-1147-4ecd-9c35-09c4623cc622` | `CHUA_XAC_MINH` | `CONG_KHAI` | 1 / 1 | 1 (0/1) | 1 | **MISSING** | Thiếu `tep_tai_lieu` & PDF thật; phiên bản `CHUA_XAC_MINH`; toàn bộ `CHO_RA_SOAT` |
| 29 | `368/QĐ-ĐHCNGTVT` | `65a6fd20-3638-4f0f-b3ef-284464ea3af5` | `07da3773-fa09-4a28-a66f-6c63293c1575` | `DA_XAC_MINH_HIEU_LUC` | `CONG_KHAI` | 3 / 4 | 1 (0/1) | 1 | **MISSING** | Thiếu `tep_tai_lieu` & PDF gốc; đã được thay thế bởi QĐ `1710` (12/03/2024) |

*(Tổng cộng `175` liên kết `hoi_dap_nguon`: `44` gắn `1710` + `131` gắn `28` văn bản còn lại; `0` liên kết mồ côi `tai_lieu_id IS NULL`; không có Q&A gắn đồng thời nhiều `tai_lieu`.)*

---

## 2. TỔNG HỢP 28 TÀI LIỆU CHƯA ĐƯỢC XÁC MINH THEO NHÓM CHỨNG CỨ

28 tài liệu thiếu PDF gốc (`#1, #3..#29` trong bảng trên) phân thành 4 nhóm rõ rệt:
1. **Nhóm 1 — Cần thay thế hoặc làm sạch số hiệu do bản DB hiện tại mâu thuẫn/lệch văn bản công khai mới (`7` tài liệu, `55` Q&A = `48` HL / `7` RS):** `01/DA-DHCNGTVT-2025`, `312/TB-HĐTS-2025`, `512/QD-DHCNGTVT-CTHSSV` (thực tế công khai có `2754/QĐ-ĐHCNGTVT`), `1672/QĐ-ĐHCNGTVT-KTĐBCL` (số `1672` trên web là Hội đồng GS/PGS 2022), `1892/QĐ-ĐHCNGTVT-ĐT`, `1545/QĐ-ĐHCNGTVT` (bản DB ghi `2023-06-20`, bản web ban hành `12/03/2025`), `368/QĐ-ĐHCNGTVT` (đã thay thế bởi `1710`).
2. **Nhóm 2 — Có số hiệu/quyết định tồn tại trên `utt.edu.vn` nhưng DB chỉ có tóm tắt `1` đoạn, thiếu PDF gốc (`7` tài liệu, `20` Q&A HL):** `3789/QĐ-ĐHCNGTVT`, `4027/QĐ-ĐHCNGTVT`, `1453/QĐ-ĐHCNGTVT`, `3827/QĐ-ĐHCNGTVT`, `1439/QĐ-ĐHCNGTVT`, `1441/QĐ-ĐHCNGTVT`, `1457/QĐ-ĐHCNGTVT`.
3. **Nhóm 3 — Không tìm thấy bản công khai khớp số hiệu qua tìm kiếm, cần chủ dự án cung cấp trực tiếp (`12` tài liệu, `46` Q&A = `37` HL / `9` RS):** `01/GT-DHCNGTVT` (`13`), `215/QD-DHCNGTVT-KTX` (`7`), `689/QD-DHCNGTVT-KHCN` (`5`), `845/QĐ-ĐHCNGTVT-VP` (`5`), `782/HD-ĐT-2024` (`4`), `2104/QC-ĐHCNGTVT-TCCB` (`3`), `921/TB-CTHSSV-2024` (`3`), `542/TB-CTHSSV-2024` (`2`), `12/QC-HĐT-2023` (`2`), `456/TB-DHCNGTVT-TCKT` (`6` RS), `128/HD-TCKT-2024` (`3` RS), `108/TB-TCKT-2025` (`1` RS) — *lưu ý: `3` văn bản `TCKT` (`456/128/108`) đều có dấu hiệu rủi ro học phí/STK và đang `CHUA_XAC_MINH`.*
4. **Nhóm 4 — Tài liệu `NOI_BO_CAN_BO` (`2` tài liệu, `7` Q&A `CHO_RA_SOAT`):** `3318/QC-ĐHCNGTVT` (`4`), `102/QC-DHCNGTVT-NB` (`3`). **Không bao giờ mở khóa thành `CONG_KHAI`.**

---

## 3. THỐNG KÊ PHÂN LOẠI 150 Q&A TRÊN STAGING

| Phân loại | Số lượng | Tỷ lệ / Tổng `150` | Trạng thái dưới `DB_ONLY` |
|---|---|---|---|
| **A. `CON_HIEU_LUC` gắn nguồn `1710/QĐ-ĐHCNGTVT` (`DB_PHYSICAL`)** | `15` | `10,00%` | **`15/15` trả `DA_TRA_LOI`** (`da_xac_minh_tep_goc = True`) |
| **B. `CON_HIEU_LUC` gắn nguồn thiếu PDF nhưng được BM25 `1710` cứu hợp lệ** | `1` | `0,67%` | **`1/1` trả `DA_TRA_LOI`** (câu hoãn thi từ `1672` chuyển sang trang `15, 16, 19` của `1710`) |
| **C. `CON_HIEU_LUC` bị chặn vì thiếu PDF gốc ở `28` tài liệu khác** | `112` | `74,67%` | **`112/112` trả `THIEU_CAN_CU`** |
| **D. `CHO_RA_SOAT` đã gắn nguồn `1710` (`STT 52`)** | `1` | `0,67%` | **`1/1` trả `THIEU_CAN_CU`** (chờ duyệt nội dung) |
| **E. `CHO_RA_SOAT` có câu hỏi trả lời hợp lệ qua BM25 `1710` (`DB_PHYSICAL`)** | `3` | `2,00%` | **`3/3` trả `DA_TRA_LOI`** qua BM25 `1710` (`STT 91` K75+ tr.`7,8,21`; `STT 88` tr.`28`; hồ sơ tốt nghiệp tr.`23,24`) |
| **F. `CHO_RA_SOAT` còn lại chưa đủ nguồn / chờ duyệt (`3` câu `link_cnt=0`, `15` câu `28` docs)** | `18` | `12,00%` | **`18/18` trả `THIEU_CAN_CU`** |
| **Tổng cộng** | **`150`** | **`100%`** | **`19 DA_TRA_LOI` (`16` HL + `3` RS) / `131 THIEU_CAN_CU`** |

*(Ghi chú: không có Q&A nào gắn đồng thời nhiều tài liệu hoặc có trích dẫn hỗn hợp nhiều nguồn cần đối chiếu ở trạng thái `CON_HIEU_LUC` hiện tại.)*

---

## 4. BENCHMARK ĐỘ PHỦ TRẢ LỜI HIỆN TẠI (TÁCH BIỆT 3 CHỈ SỐ)

Thực hiện hoàn toàn bằng `Savepoint Rollback` (`0` ghi dữ liệu) dưới `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY` trên Staging `5435`:

1. **Tỷ lệ kiểm thử kỹ thuật & an toàn (`Pytest`):** **`73/73 PASS` (`100%`)** + **`25/25` phạm vi PASS (`100%`)**. *(Chỉ đo tính đúng đắn của cơ chế kiểm chứng, Guard và từ chối an toàn — KHÔNG đại diện cho độ phủ câu trả lời thực tế của sinh viên.)*
2. **Tỷ lệ Q&A có nguồn gốc được xác minh `DB_PHYSICAL`:**
   - Trong `128` Q&A `CON_HIEU_LUC`: **`15/128` (`11,72%`)**.
   - Trong toàn bộ `150` Q&A: **`16/150` (`10,67%`)**.
3. **Tỷ lệ trả lời thực tế dưới `DB_ONLY`:**
   - **Trên tập `128` Q&A `CON_HIEU_LUC`:** **`16/128` (`12,50%`)** trả `DA_TRA_LOI`; **`112/128` (`87,50%`)** từ chối `THIEU_CAN_CU`.
   - **Trên toàn tập `150` Q&A:** **`19/150` (`12,67%`)** trả `DA_TRA_LOI`.
   - **Trên bộ đánh giá đại diện [cau_hoi_danh_gia.py](file:///D:/UTT%20%20CHATBOX/du_lieu/bo_du_lieu_danh_gia/cau_hoi_danh_gia.py) (`25` câu):**
     - Nhóm `co_dap_an = True` (`20` câu): **`12/20` (`60,00%`)** trả `DA_TRA_LOI` (`4/4` Đăng ký học phần, `5/8` Quy chế đào tạo, `3/5` Từ viết tắt học vụ qua `1710`; còn `0/1` Học bổng và `0/2` Học phí trả `THIEU_CAN_CU`).
     - Nhóm `co_dap_an = False` (`5` câu): **`4/5` (`80,00%`)** từ chối đúng `THIEU_CAN_CU`; `1` ca (`CH-025`: *"Thời khóa biểu chi tiết của lớp Công nghệ thông tin 74 khóa sau?"*) khớp BM25 `1710` và trả `DA_TRA_LOI` (ghi nhận để xem xét sau, không sửa runtime trong pha D5a).

---

## 5. DANH SÁCH TÀI LIỆU ƯU TIÊN CAO NHẤT KÈM LÝ DO ĐỊNH LƯỢNG

Xếp hạng theo 6 tiêu chí: số Q&A bị ảnh hưởng, mức độ phổ biến với sinh viên, hiệu lực hiện tại, khả năng xác minh PDF gốc, rủi ro nhầm khóa/hệ, và phạm vi `CONG_KHAI`/`NOI_BO_CAN_BO`:

| Hạng | Tài liệu / Chủ đề đích | Số Q&A bị chặn hiện nay | Phổ biến SV | Hiệu lực & Chứng cứ công khai | Rủi ro khóa / hệ / dữ liệu | Khuyến nghị hành động |
|---|---|---|---|---|---|---|
| **P1** | **Bộ Tuyển sinh đại học chính quy 2025–2026** (thay cho bản DB lỗi `01/DA-DHCNGTVT-2025` & `312/TB-HĐTS-2025`) | **`28` Q&A HL** (`23 + 5`, chiếm `25,0%` tổng số câu bị chặn) | Rất cao (thí sinh & tân SV) | Đã thấy trang thông báo ngưỡng điểm 2025 trên `utt.edu.vn` (`PT2 >= 16.00`, `Luật >= 18.00`, `TSA >= 40.18`, `HSA >= 56.75`, `SPT >= 10.95`) | **Cao:** bản DB cũ chứa điểm sàn `15.00` và mã `GTP` sai | Chủ dự án tải PDF chính thức từ `tuyensinh.utt.edu.vn` / ký xác nhận nguồn thay bản DB cũ |
| **P2** | **QĐ `2754/QĐ-ĐHCNGTVT` (16/04/2024) & Quy định Học bổng KKHT hiện hành** (thay/đối chiếu `512/QD-DHCNGTVT-CTHSSV`) | **`11` Q&A HL** (`9,8%` tổng số câu bị chặn) | Rất cao (học bổng & miễn giảm) | `2754/QĐ-ĐHCNGTVT` ngày `16/04/2024` xác nhận có trên `utt.edu.vn`; số `512` không khớp trên web | **Cao:** bản DB `512` từng sai ngưỡng `81%` miễn `100%` | Thu thập PDF gốc `2754/QĐ-ĐHCNGTVT` (+ QĐ học bổng KKHT gốc nếu tách riêng) |
| **P3** | **Giới thiệu tổng quan & Các cơ sở đào tạo hiện hành** + `1439`/`1441`/`1453`/`1457` | **`22` Q&A HL** (`13` của `01/GT` + `9` QĐ thành lập đơn vị) | Cao (tân SV, phụ huynh) | `1439`, `1441`, `1453`, `1457` (23/08/2011) có trên `utt.edu.vn` | **Trung bình:** `01/GT` & `1439` DB dính Sắc lệnh `54`/`63` và địa chỉ P. Tân Thịnh cũ | Lấy PDF các QĐ thành lập + văn bản giới thiệu địa chỉ/sắc lệnh chuẩn hóa mới nhất |
| **P4** | **Quy định Ký túc xá (`215/QD-DHCNGTVT-KTX`), Một cửa (`845/QĐ`), ĐKHP Portal (`782/HD-ĐT-2024`), Điểm rèn luyện (`921/TB`)** | **`19` Q&A HL** (`7 + 5 + 4 + 3`) | Cao (đời sống & thủ tục SV hằng ngày) | Chưa tìm thấy PDF công khai qua tìm kiếm Google | **Thấp–Trung bình:** thiếu văn bản gốc để kiểm chứng từng mức phí/thời hạn | Chủ dự án xuất PDF gốc trực tiếp từ Phòng CTSV / Đào tạo / Văn phòng |
| **P5** | **Quy định Khảo thí & Chuẩn đầu ra (`1672` gốc đúng số hiệu, `1892` gốc, `3827/QĐ-ĐHCNGTVT`)** | **`11` Q&A HL** còn bị chặn (`5` khảo thí + `3` `1892` + `3` `3827`) | Cao | `3827/QĐ-ĐHCNGTVT` (29/06/2022) có trên `utt.edu.vn`; `1672` trong DB nhầm số hiệu với QĐ GS/PGS 2022 | **Cao:** cần đúng QĐ Khảo thí & QĐ Chuẩn đầu ra Ngoại ngữ/CNTT thật của trường | Chủ dự án cấp PDF đúng số hiệu hiện hành; xử lý `3827` trước vì số hiệu thật |
| **P6** | **Thông báo Học phí & Nộp học phí chính thức (`3836/TB-ĐHCNGTVT`, `6572/TB-ĐHCNGTVT` thay cho `456/128/108`)** | **`10` Q&A RS** (`6 + 3 + 1`) | Rất cao (mỗi học kỳ) | Có thấy số TB `3836/TB-ĐHCNGTVT`, `6572/TB-ĐHCNGTVT` trên `utt.edu.vn`; `456/128/108` trong DB đều `CHUA_XAC_MINH` | **Rất cao:** rủi ro sai STK ngân hàng & mức thu học phí theo năm | **Phải có PDF có dấu đỏ từ Phòng TCKT** |
| **P7** | **Quy chế đào tạo từ xa (`1545/QĐ-ĐHCNGTVT` ngày `12/03/2025`)** & **Quy chế cũ cho K73–K74** | **`1` Q&A HL + `1` RS (`STT 91`) + nhiều câu K73–K74/từ xa** | Trung bình–Cao | QĐ `1545/QĐ-ĐHCNGTVT` ban hành `12/03/2025` có ghi nhận trên `utt.edu.vn` | **Rất cao:** tuyệt đối phải tách `pham_vi_ap_dung` riêng khỏi `1710` (`K75+` chính quy) | Thu thập PDF gốc `1545` (12/03/2025); tích hợp Guard phân tách hệ trước khi mở khóa |
| **P8** | **Giảng viên / Quản trị (`689`, `3789`, `2104`, `4027`, `542`, `12/QC`)** | **`18` Q&A HL** (`5+4+3+4+2+2` trừ trùng) | Trung bình | `3789/QĐ` (14/11/2018) & `4027/QĐ` (02/12/2016) có trên `utt.edu.vn` | **Thấp–Trung bình** | Xếp sau các gói tác động trực tiếp đến sinh viên |
| **Không mở khóa** | **Tài liệu nội bộ (`3318/QC-ĐHCNGTVT`, `102/QC-DHCNGTVT-NB`)** | `7` Q&A `CHO_RA_SOAT` | Chỉ cán bộ | Giữ `NOI_BO_CAN_BO`, `CHUA_XAC_MINH` | **Rất cao:** rò rỉ thu nhập/chi tiêu nội bộ | Chỉ nạp khi được chủ dự án phê duyệt riêng và **giữ nguyên `NOI_BO_CAN_BO`** |

---

## 6. BẰNG CHỨNG NGUỒN GỐC ĐÃ KIỂM CHỨNG HIỆN CÓ

- **Trong kho hiện hành (`du_lieu/`):** Chỉ có [QUYET_DINH_1710_QD_DHCNGTVT.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf) (bản PDF gốc `30` trang, `1021476` bytes, SHA-256 `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab`) là bản gốc hợp lệ. Tệp `du_lieu/trang_1710.html` chỉ là trang trích xuất phụ trợ.
- **Tài liệu xác nhận tồn tại số hiệu & ngày ban hành trên cổng thông tin chính thức `utt.edu.vn` (bằng chứng tìm kiếm READ-ONLY):**
  - `1545/QĐ-ĐHCNGTVT` (ngày `12/03/2025`): Quy chế đào tạo từ xa trình độ đại học.
  - `2754/QĐ-ĐHCNGTVT` (ngày `16/04/2024`): Hướng dẫn thực hiện chính sách miễn, giảm học phí và hỗ trợ chi phí học tập đối với sinh viên (thay thế dữ liệu `512` cũ).
  - `3827/QĐ-ĐHCNGTVT` (ngày `29/06/2022`): Quy định xây dựng, điều chỉnh, thẩm định và ban hành chuẩn đầu ra, CTĐT trình độ đại học.
  - `3789/QĐ-ĐHCNGTVT` (ngày `14/11/2018`): Quy định hoạt động KH&CN.
  - `4027/QĐ-ĐHCNGTVT` (ngày `02/12/2016`): Nội quy ra, vào cơ quan.
  - `1439/QĐ-ĐHCNGTVT`, `1441/QĐ-ĐHCNGTVT`, `1453/QĐ-ĐHCNGTVT`, `1457/QĐ-ĐHCNGTVT` (cùng ngày `23/08/2011`): Thành lập Cơ sở Đào tạo Thái Nguyên, Phòng Đào tạo, Khoa KTVT, Khoa CNTT.
  - Tuyển sinh 2025 & Học phí công khai: Thông báo ngưỡng điểm đảm bảo chất lượng 2025 trên `utt.edu.vn` / `tuyensinh.utt.edu.vn`, cùng các số thông báo học phí công khai như `3836/TB-ĐHCNGTVT`, `6572/TB-ĐHCNGTVT`.
- **Chưa tải về máy và chưa có SHA-256 / số trang PDF thật** cho bất kỳ tài liệu nào trong `28` mục trên (tuân thủ yêu cầu READ-ONLY không tải đè hoặc gán giả SHA-256).

---

## 7. DANH SÁCH TÀI LIỆU CẦN CHỦ DỰ ÁN CUNG CẤP BẢN PDF GỐC

Toàn bộ `28` văn bản đều hiện ở trạng thái **`MISSING`** PDF vật lý trên đĩa và trong `tep_tai_lieu`, đặc biệt chủ dự án cần cung cấp hoặc kiểm tra xuất xứ bản gốc cho các nhóm trọng điểm sau:
1. **Không tìm thấy trên cổng công khai (bắt buộc chủ dự án cấp từ kho nội bộ / e-office / phòng ban):**
   - `215/QD-DHCNGTVT-KTX`, `845/QĐ-ĐHCNGTVT-VP`, `782/HD-ĐT-2024`, `921/TB-CTHSSV-2024`, `542/TB-CTHSSV-2024`, `689/QD-DHCNGTVT-KHCN`, `2104/QC-ĐHCNGTVT-TCCB`, `12/QC-HĐT-2023`, văn bản giới thiệu `01/GT-DHCNGTVT` chuẩn địa chỉ mới, QĐ Khảo thí thực tế & QĐ Chuẩn đầu ra Ngoại ngữ/CNTT thực tế (do `1672` & `1892` trong DB không khớp số hiệu công khai), cùng các thông báo học phí/hướng dẫn nộp tiền chính thức có hiệu lực.
   - `3318/QC-ĐHCNGTVT`, `102/QC-DHCNGTVT-NB` (chỉ nếu muốn phục vụ nhóm `NOI_BO_CAN_BO`).
2. **Có thông tin công khai trên `utt.edu.vn` nhưng cần chủ dự án tải & kiểm tra bản PDF gốc có dấu xác thực trước khi nạp:**
   - Bộ Tuyển sinh 2025–2026 chính thức, `2754/QĐ-ĐHCNGTVT` (16/04/2024), `1545/QĐ-ĐHCNGTVT` (12/03/2025), `3827/QĐ-ĐHCNGTVT` (29/06/2022), `3789/QĐ-ĐHCNGTVT` (14/11/2018), `4027/QĐ-ĐHCNGTVT` (02/12/2016), và bộ `1439/1441/1453/1457` (23/08/2011).

---

## 8. ĐỀ XUẤT MỘT ĐỢT BỔ SUNG NHỎ, KIỂM THỬ & HOÀN TÁC ĐƯỢC (`BATCH D5b-1`)

Không nạp hàng loạt khi bản DB cũ đang sai lệch nội dung. Đề xuất phương án đợt nhỏ **Batch D5b-1 (1–2 tài liệu PDF chính thức)** sau khi chủ dự án cung cấp tệp gốc:
- **Ứng viên tối ưu để mở khóa nhanh & sạch nhất (`1` văn bản quy phạm rõ số hiệu):** `2754/QĐ-ĐHCNGTVT` (ngày `16/04/2024`, miễn giảm học phí & hỗ trợ chi phí học tập) **hoặc** `1545/QĐ-ĐHCNGTVT` (ngày `12/03/2025`, Quy chế đào tạo từ xa — sau khi đối chiếu Guard tách `hệ từ xa` riêng khỏi `1710`), **hoặc** gói PDF **Tuyển sinh chính quy 2025–2026** (mở khóa mảng nhiều câu hỏi nhất = `28` Q&A tuyển sinh sau khi thay thế các đoạn sai của `01/DA` & `312`).
- **Quy trình thực thi an toàn cho đợt nhỏ:**
  1. Chủ dự án cung cấp PDF gốc, đo `SHA-256` & kích thước, lưu vào `du_lieu/<ten_chuan>.pdf` với đường dẫn tương đối an toàn.
  2. Tách/OCR đối chiếu trang thực tế (không dùng đoạn tóm tắt `1` trang cũ), kiểm tra trên PostgreSQL cô lập `5438` dưới `DB_ONLY` + hồi quy không làm rớt `1710` hay phá `K73/K74/TU_XA`.
  3. Tạo cặp DBA Gate + SQL Apply + SQL Targeted Undo có chữ ký RSA-2048 gắn đúng `phien_ban_id` và `ma_bam_sha256` của đợt đó (cho phép rút lại nguyên trạng bằng `run_id`).

---

## 9. XÁC NHẬN BẤT BIẾN STAGING & `DB_ONLY` HẬU KIỂM KÊ

- **Backend `8001` & Frontend `5174`:** Đang hoạt động (`HTTP 200`), Backend giữ nguyên `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY`.
- **PostgreSQL Staging `127.0.0.1:5435`:**
  - `150` Q&A = `128 CON_HIEU_LUC` / `22 CHO_RA_SOAT`
  - `hoi_dap_nguon = 175`
  - `tep_tai_lieu = 1`
  - `audit_ops = 5/5/5/5` (`audit_created_files = 1`)
  - `STT 52 = ('CHO_RA_SOAT', 2)`
  - `STT 91 = ('CHO_RA_SOAT', 0)`
  - Hội thoại giữ nguyên `10984` `phien_hoi_thoai` / `22470` `tin_nhan` / `6111` `trich_dan_tin_nhan`
  - `0` DDL/DML, `0` whitelist thay đổi, `0` tài liệu mới nạp.
