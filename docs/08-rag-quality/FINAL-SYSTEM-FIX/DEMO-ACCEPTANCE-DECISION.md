# QUYẾT ĐỊNH NGHIỆM THU DEMO (DEMO ACCEPTANCE DECISION)

## 1. Kết luận chính thức

**QUYẾT ĐỊNH:** **`PASS CÓ ĐIỀU KIỆN CHO GUEST RAG TRÊN STAGING (KHÔNG CÔNG BỐ 100% / KHÔNG ĐẠT PRODUCTION UNCONDITIONAL)`**

Bộ kiểm chứng phát biểu nguyên tử (`bo_kiem_chung_phat_bieu.py`) đã chặn hoàn toàn các câu trả lời sai số liệu (`#16`: `03 lần` vs `05 năm`), thêm điều kiện kỷ luật (`#15`: `Khiển trách`), thêm địa điểm/giờ không có trong nguồn (`#75`: `24/7`, `Hà Nội/Vĩnh Phúc`), trả lời nhầm hạng thành khen thưởng (`#62`), và lỗi cắt cụt số điện thoại (`#112`). Tuy nhiên, báo cáo giữ nguyên đánh giá trung thực về **khoảng trống nguồn PDF gốc** và **mâu thuẫn `312/TB` với website UTT**.

## 2. Bảng số liệu kiểm toán cuối cùng (`FINAL-415-RETEST.json`)

| Hạng mục | Số lượng | Diễn giải trung thực |
| --- | --- | --- |
| **PASS nguồn PDF/HTML thật (Nhóm A)** | **`13`** (`3` ACTIVE + `10` HOLD) | Có đối chiếu file PDF/HTML `1710/QĐ-ĐHCNGTVT` trên đĩa |
| **PASS khớp đoạn DB chưa có PDF đĩa (Nhóm B)** | **`174`** (`161` ACTIVE + `13` HOLD) | Khớp đoạn trích DB & kiểm chứng từng phát biểu đạt, nhưng **chưa có file PDF/HTML thật trên đĩa** |
| **PASS bị hạ cấp so với báo cáo trước** | **`8`** | `#15` (3 biến thể → `VALID_ABSTAIN`), `#62` (3 biến thể → `VALID_ABSTAIN`), `#4` (`ORIG` & `STUDENT` → `FALSE_ABSTAIN`) |
| **Từ chối đúng (`VALID_ABSTAIN`)** | **`214`** (`167` ACTIVE + `47` HOLD) | Bao gồm cả `#46`, `#49`, `#15`, `#62`, `#5`, `#12` |
| **Bỏ sót có căn cứ (`FALSE_ABSTAIN`)** | **`14`** | Gồm `5` lượt bỏ sót thực sự (`#4 ORIG/STUDENT`, `#82 ORIG/STUDENT`, `#89 STUDENT`) và `9` cờ bảo thủ (`#35`, `#68`, `#100`) mà nguồn DB thực tế chưa trả lời trực tiếp |
| **Lỗi phát biểu hồi cứu phát hiện / còn sót** | **`63`** phát hiện / **`0`** còn sót | `0` câu trả lời trên `FINAL-415-RETEST.json` chứa phát biểu `CONTRADICTED`/`NOT_IN_EVIDENCE` nội bộ DB |
| **Ma trận an toàn RRF `0.015` (24 ca biên)** | `{'VALID_ABSTAIN': 11, 'CHUNK_MATCH_PASS': 9, 'OFFICIAL_SOURCE_PASS': 2, 'PARTIAL': 2}` | `0` ca sai nguồn, `0` ca lạc đề |

## 3. Các vấn đề dữ liệu & xuất xứ chưa xử lý (chờ phê duyệt cập nhật DB)

1. **Mâu thuẫn nguồn `312/TB-HĐTS-2025` (`#8`):** Đoạn DB nêu điểm sàn `18.00–21.00`, trái với thông báo ngày 21/07/2025 trên `utt.edu.vn` (`a16360.html`: PT2 `>= 16.00`, Luật `>= 18.00`, PT3 `>= 18.00`). Hệ thống giữ nguyên DB `5435` theo lệnh đóng băng.
2. **Thiếu PDF gốc của 23 văn bản Nhóm B & sai lệch số điện thoại Thái Nguyên trong `01/GT`:** DB ghi `(0208) 3856 465`, web `utt.edu.vn` ghi `0208.385.6545`; `2104`, `512`, `215` không có file PDF gốc và không khớp mã số hiệu trên `utt.edu.vn`.
3. **Q&A lưu sẵn trong `kho_hoi_dap` chứa thông tin sai/vượt nguồn (`#4, #9, #15, #16, #39, #59, #63, #75, #104, #107`):** Runtime đã tự động chặn không hiển thị phần sai/vượt nguồn, nhưng dữ liệu gốc trong DB `5435` (`115/35`) chưa được phép chỉnh sửa.
4. **Phạm vi `NOT_TESTED` & sai khác Docker:** Đăng nhập `SINH_VIEN`, `CAN_BO`, Live Chat 2 chiều chưa test được do thiếu tài khoản hợp lệ; Docker `5173/8000` chạy DB `5433` chưa đồng bộ với staging `5435`.
