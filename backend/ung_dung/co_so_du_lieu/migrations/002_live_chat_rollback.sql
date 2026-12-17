-- Rollback an toàn cho tính năng Live Chat (chỉ gỡ 4 bảng cộng thêm, giữ nguyên dữ liệu cũ)
DROP TABLE IF EXISTS trang_thai_can_bo;
DROP TABLE IF EXISTS ticket_ho_tro;
DROP TABLE IF EXISTS tin_nhan_ho_tro;
DROP TABLE IF EXISTS phien_ho_tro_truc_tiep;
