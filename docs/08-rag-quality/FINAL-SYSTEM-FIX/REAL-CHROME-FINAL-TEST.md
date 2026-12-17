# REAL-CHROME-FINAL-TEST

Kiểm thử tự động trên trình duyệt **Google Chrome** thật (Playwright `channel="chrome"`), cả hai môi trường:
- `http://127.0.0.1:5174` (Staging `8001` → `5435`)
- `http://localhost:5173` (Docker `8000` → `5433`)

## 1. Kết quả tổng quan

| Môi trường | Desktop `1366×900` | Nút Live Chat (`Gặp cán bộ tư vấn`) | Mobile `390×844` (tràn ngang) | Lỗi JS console |
|---|---:|---|---|---:|
| `http://127.0.0.1:5174` | 7/7 PASS | Có nút & mở được (`True`) | `False` | 0 |
| `http://localhost:5173` | 7/7 PASS | Có nút & mở được (`True`) | `False` | 0 |

## 2. Chi tiết các luồng kiểm thử trên Chrome (`Khách vãng lai`)
1. `"học phí"` → Từ chối an toàn, không dẫn `456/TB`, `30/10`, `31/03`.
2. `"đăng ký tín chỉ K74"` → Không dẫn `1441` hay `01/DA` (5174 trả `368/QĐ-ĐHCNGTVT`; 5173 từ chối an toàn).
3. `"Ad ơi học bổng xuất sắc cần GPA bao nhiêu với ạ?"` → Dẫn đúng `512/QD-DHCNGTVT-CTHSSV`.
4. `"Sinh viên có môn học bị điểm F hoặc bị kỷ luật có được xét cấp học bổng khuyến khích học tập không?"` → Dẫn `512`, không lạc sang `1710 Trang 28`.
5. `"bảo lưu kết quả học tập và bảo lưu trúng tuyển"` → Không lạc sang `Cảnh báo học tập` / `Điều 11`.
6. `"điểm sàn CNTT 2025"` → Từ chối an toàn, không lấy ngưỡng chung `15.00` hay khoảng điểm `18.00–21.00`.
7. `"ad oi cho em hoi dinh muc gio chuan giang day cua giang vien"` → Dẫn đúng `689/QD-DHCNGTVT-KHCN`.

Ảnh chụp màn hình Desktop & Mobile đã được lưu tại `docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/`.
