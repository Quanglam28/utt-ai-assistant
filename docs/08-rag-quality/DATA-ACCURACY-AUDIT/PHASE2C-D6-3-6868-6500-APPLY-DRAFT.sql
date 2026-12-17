-- ============================================================================
-- PHASE2C-D6-3-6868-6500-APPLY-DRAFT.sql
-- Ingests official 6868/QĐ-ĐHCNGTVT (05/09/2025, 6 PROOFREAD_100PCT_VISUAL_SCAN chunks)
-- and 6500/QĐ-ĐHCNGTVT (20/08/2024, 6 PROOFREAD_100PCT_VISUAL_SCAN chunks),
-- updates 91c5966c & ae8f45ae, moves a0792008 (Placement Test) -> CHO_RA_SOAT,
-- deletes 3 old 1892 links, inserts 8 priority links (net 208 -> 213).
-- QA3_SCOPE_SHA256       : 415ea2ad44f1e121116d903062109426c0af97a10516fe7c014e4d124f98d9d0
-- OLD_1892_LINKS3_SHA256 : 9190cf87a8b691dbd1178fe48c7940cfac06e2ded52703342f12445b84d3468a
-- PAIRS8_SHA256          : a1c9ae2c4625826dc8186664e8cf567dae9a633fe9ad9cc45286992da0015564
-- DEL_LINKS8_SHA256      : 4d50d8756fefbf76a830df13f3a4669a8eae88746256b59b07d8094492e83ba0
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id   UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256 TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_run_id        UUID := gen_random_uuid();
    v_pre_links     INT;
    v_cnt           INT;
BEGIN
    IF v_approval_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_D6_3_MISSING_RUNNER_BINDING';
    END IF;

    SELECT COUNT(*) INTO v_pre_links FROM public.hoi_dap_nguon;

    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256, issued_at_epoch, expires_at_epoch
    )
    SELECT r.approval_id, r.key_id, r.operation_code, r.plan_code, v_run_id,
           r.script_version, v_script_sha256, r.manifest_sha256, r.signature_sha256, r.issued_at_epoch, r.expires_at_epoch
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    INSERT INTO audit_ops.audit_runs (
        run_id, plan_code, execution_mode, target_database, system_identifier, server_port,
        approval_id, approver_key_id, manifest_sha256, signature_sha256,
        pre_total_links, pre_target_qa_links, inserted_count, post_total_links
    )
    SELECT v_run_id, r.plan_code, r.operation_code, r.target_database, r.system_identifier, r.server_port,
           r.approval_id, r.key_id, r.manifest_sha256, r.signature_sha256,
           v_pre_links, 3, 8, v_pre_links - 3 + 8
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    -- Snapshot before-images (3 Q&As + 3 old 1892 links)
    INSERT INTO audit_ops.audit_before_image_qa_v2 (
        run_id, ma_qa, cau_hoi, cau_tra_loi, dieu_khoan, so_trang,
        trang_thai_xac_minh, trang_thai_hieu_luc, pham_vi_truy_cap, la_thu_nghiem, thoi_gian_cap_nhat
    )
    SELECT v_run_id, q.ma_qa, q.cau_hoi, q.cau_tra_loi, q.dieu_khoan, q.so_trang,
           q.trang_thai_xac_minh, q.trang_thai_hieu_luc, q.pham_vi_truy_cap, q.la_thu_nghiem, q.thoi_gian_cap_nhat
      FROM public.kho_hoi_dap q
     WHERE q.ma_qa = ANY (ARRAY['91c5966c-d103-4389-9cf4-996017987b56'::uuid, 'a0792008-2b51-4ae5-a255-065cfc686402'::uuid, 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid]);

    INSERT INTO audit_ops.audit_before_image_links (
        run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT v_run_id, h.ma_lien_ket, h.qa_id, h.tai_lieu_id, h.phien_ban_id, h.doan_id, h.so_hieu_van_ban, h.ten_van_ban
      FROM public.hoi_dap_nguon h
     WHERE h.ma_lien_ket = ANY (ARRAY['3e077622-d9c1-4d07-a408-4f34b6394c9c'::uuid, '9ecfd854-19f1-4caa-98bb-065a536b7c30'::uuid, 'd99f2fe9-a9c1-40ff-9473-5fd30f2b37d0'::uuid]);

    -- 1. Insert 6868 & 6500 documents, versions, pages, chunks, taxonomy & files
    INSERT INTO public.tai_lieu (
        ma_tai_lieu, tieu_de, so_hieu, don_vi_ban_hanh, pham_vi_ap_dung, url_nguon,
        ngay_thu_thap, la_thu_nghiem, pham_vi_truy_cap, da_xoa, nguoi_tao_id
    ) VALUES
        ('d562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, $td6868$Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$td6868$, '6868/QĐ-ĐHCNGTVT', $dv6868$Trường Đại học Công nghệ GTVT$dv6868$, $pv6868$Áp dụng đối với sinh viên trình độ đại học của Trường Đại học Công nghệ Giao thông vận tải (hiệu lực từ ngày 05/09/2025)$pv6868$, 'https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quyet-dinh-ve-viec-ban-hanh-quy-dinh-chuan-dau-ra-trinh-do-cong-nghe-thong-tin-doi-voi-sinh-vien-tot-nghiep-dai-hoc-tai-truong-dh-cong-nghe-gtvt-a16508.html', DATE '2026-12-17', FALSE, 'CONG_KHAI', FALSE, NULL),
        ('d90c061c-f85c-50c1-a630-dc39d617ac76'::uuid, $td6500$Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$td6500$, '6500/QĐ-ĐHCNGTVT', $dv6500$Trường Đại học Công nghệ GTVT$dv6500$, $pv6500$Áp dụng đối với sinh viên tốt nghiệp trình độ đại học từ năm học 2024-2025 (ban hành ngày 20/08/2024; không áp dụng đối với lưu học sinh nước ngoài)$pv6500$, 'https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quyet-dinh-ve-viec-ban-hanh-quy-dinh-chuan-dau-ra-trinh-do-ngoai-ngu-doi-voi-sinh-vien-tot-nghiep-dai-hoc-a16200.html', DATE '2026-12-17', FALSE, 'CONG_KHAI', FALSE, NULL);

    INSERT INTO public.phien_ban_tai_lieu (
        ma_phien_ban, tai_lieu_id, nhan_phien_ban, ngay_ban_hanh, ngay_hieu_luc, ngay_het_hieu_luc,
        trang_thai_hieu_luc, trang_thai_xu_ly, nguoi_xac_minh, phien_ban_thay_the_id, ghi_chu
    ) VALUES
        ('e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, '2025.1', DATE '2025-09-05', DATE '2025-09-05', NULL, 'DA_XAC_MINH_HIEU_LUC', 'HOAN_TAT', 'he_thong_staging', NULL, 'Ban hành ngày 05/09/2025; 6 chunk PROOFREAD_100PCT_VISUAL_SCAN.'),
        ('4281d763-6817-5907-893b-a6e3608b9144'::uuid, 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid, '2024.1', DATE '2024-08-20', DATE '2024-08-20', NULL, 'DA_XAC_MINH_HIEU_LUC', 'HOAN_TAT', 'he_thong_staging', NULL, 'Ban hành ngày 20/08/2024; 6 chunk PROOFREAD_100PCT_VISUAL_SCAN.');

    INSERT INTO public.trang_tai_lieu (ma_trang, phien_ban_id, so_trang, van_ban_tho, canh_bao_scan) VALUES
        ('ec1b3e0b-b64b-599a-a47e-a40ecef27c1d'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 1, $t6868_1$BỘ XÂY DỰNG - TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT. Số: 6868/QĐ-ĐHCNGTVT. Hà Nội, ngày 05 tháng 9 năm 2025.
QUYẾT ĐỊNH Về việc ban hành Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải.
HIỆU TRƯỞNG TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GIAO THÔNG VẬN TẢI.
Căn cứ Nghị định số 99/NĐ-CP ngày 30/12/2019 của Chính phủ; Quyết định số 1982/QĐ-TTg ngày 18/10/2016 của Thủ tướng Chính phủ phê duyệt khung trình độ quốc gia Việt Nam; Thông tư số 03/2014/TT-BTTTT ngày 11/03/2014 của Bộ trưởng Bộ Thông tin và Truyền thông quy định Chuẩn kỹ năng sử dụng công nghệ thông tin; Thông tư số 17/2021/TT-BGDĐT ngày 22/6/2021 của Bộ GD&ĐT; Nghị quyết số 05/2025/NQ-HĐT ngày 26 tháng 5 năm 2025 của Hội đồng trường Trường Đại học Công nghệ Giao thông vận tải; Công văn số 2274/BTTTT-CNTT ngày 13 tháng 7 năm 2018 của Bộ Thông tin và Truyền thông; đề nghị của Trưởng phòng Đào tạo, Giám đốc TTCNTT-TV.
Điều 1. Ban hành kèm theo Quyết định này Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải.
Điều 2. Quyết định này có hiệu lực kể từ ngày ký. Những quy định trước đây, trái với Quy định này đều bị bãi bỏ.$t6868_1$, FALSE),
        ('e2d3707e-a8f4-53a3-9e7c-2165dafe5203'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 2, $t6868_2$Điều 3. Trưởng phòng Đào tạo, trưởng các khoa, viện, trung tâm, trưởng các bộ môn và các đơn vị có liên quan, giảng viên, sinh viên của Trường chịu trách nhiệm thi hành Quyết định này.
Nơi nhận: Như Điều 3 (để t/h); Các PHT (để c/đ); Lưu VT, ĐT, TTCNTT-TV.
HIỆU TRƯỞNG: PGS. TS. Nguyễn Hoàng Long (đã ký và đóng dấu đỏ Trường Đại học Công nghệ Giao thông vận tải).$t6868_2$, FALSE),
        ('cf6e358f-3acf-5009-be3e-e0fccb1766d5'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 3, $t6868_3$QUY ĐỊNH Chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải (Ban hành kèm theo Quyết định số: 6868/QĐ-ĐHCNGTVT ngày 05 tháng 9 năm 2025 của Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải).
Điều 1. Phạm vi và đối tượng áp dụng
Văn bản này quy định trình độ công nghệ thông tin tối thiểu mà sinh viên cần phải đạt được trước khi tốt nghiệp ra trường; Quy định này được áp dụng đối với sinh viên trình độ đại học của Trường Đại học Công nghệ Giao thông vận tải.
Điều 2. Chuẩn đầu ra trình độ công nghệ thông tin
1. Chuẩn đầu ra trình độ công nghệ thông tin của sinh viên Trường Đại học Công nghệ Giao thông vận tải là yêu cầu tối thiểu về khả năng sử dụng công nghệ thông tin của sinh viên trong học tập và làm việc, được Nhà trường cam kết với người học, xã hội và công bố công khai cùng với các điều kiện đảm bảo chất lượng khác.
2. Chuẩn đầu ra trình độ công nghệ thông tin là điều kiện bắt buộc để xét công nhận tốt nghiệp đối với sinh viên đại học không chuyên về công nghệ thông tin của Trường. Đến thời điểm xét tốt nghiệp, nếu sinh viên chưa đạt chuẩn đầu ra trình độ công nghệ thông tin sẽ không đủ điều kiện công nhận tốt nghiệp.
3. Chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường được xây dựng dựa trên cơ sở Chuẩn kỹ năng sử dụng công nghệ thông tin cơ bản theo Thông tư số 03/2014/TT-BTTTT ngày 11 tháng 3 năm 2014 của Bộ Thông tin và Truyền thông, gồm 06 mô đun kỹ năng sau đây:
a) Mô đun kỹ năng 01: Hiểu biết về CNTT cơ bản
b) Mô đun kỹ năng 02: Sử dụng máy tính cơ bản
c) Mô đun kỹ năng 03: Xử lý văn bản cơ bản
d) Mô đun kỹ năng 04: Sử dụng bảng tính cơ bản
đ) Mô đun kỹ năng 05: Sử dụng trình chiếu cơ bản
e) Mô đun kỹ năng 06: Sử dụng Internet cơ bản$t6868_3$, FALSE),
        ('dbf362fd-c49f-59c0-ac63-c3431c9252e2'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 4, $t6868_4$Điều 3. Các trường hợp được công nhận đạt chuẩn đầu ra trình độ công nghệ thông tin
1. Sinh viên đã có bằng tốt nghiệp trung cấp các ngành công nghệ thông tin, tin học văn phòng;
2. Sinh viên đã có bằng tốt nghiệp cao đẳng các ngành như Phụ lục 01 của Quy định này;
3. Sinh viên đã hoàn thành chương trình đào tạo đại học các ngành như Phụ lục 02 của Quy định này;
4. Sinh viên có chứng chỉ tin học quốc tế được tham chiếu tương đương với chuẩn kỹ năng sử dụng công nghệ thông tin cơ bản và nâng cao, theo quy định tại Thông tư 03/2014/TT-BTTTT của Bộ Thông tin và Truyền thông như: IC3 (Digital Literacy Certification) hoặc MOS (Microsoft Office Specialist) - 03 mô đun;
5. Sinh viên có chứng chỉ Ứng dụng công nghệ thông tin cơ bản (hoặc nâng cao) do các đơn vị được Bộ Giáo dục và Đào tạo phê duyệt tổ chức thi, cấp chứng chỉ.
Điều 4. Tổ chức thực hiện
Phòng Đào tạo chủ trì, phối hợp với các đơn vị liên quan hướng dẫn và triển khai thực hiện Quy định này đến cán bộ, giảng viên và sinh viên của Trường. Trong quá trình thực hiện, nếu có vấn đề chưa phù hợp, các đơn vị đề xuất với Nhà trường (qua phòng Đào tạo) để bổ sung, chỉnh sửa cho phù hợp.$t6868_4$, FALSE),
        ('cb0e6342-8215-5aee-932e-c7a6050bd153'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 5, $t6868_5$Phụ lục 01: Danh sách các ngành đào tạo cao đẳng đáp ứng các yêu cầu của Chuẩn kỹ năng sử dụng CNTT cơ bản (Ban hành kèm theo Quyết định số: 6868/QĐ-ĐHCNGTVT ngày 05 tháng 9 năm 2025):
1. An ninh mạng; 2. Công nghệ kỹ thuật máy tính; 3. Công nghệ thông tin; 4. Công nghệ thông tin (ứng dụng phần mềm); 5. Công nghệ truyền thông; 6. Hệ thống thông tin; 7. Hệ thống thông tin quản lý; 8. Khoa học máy tính; 9. Lập trình máy tính; 10. Quản trị cơ sở dữ liệu; 11. Quản trị mạng máy tính; 12. Thiết kế trang Web; 13. Thương mại điện tử; 14. Tin học ứng dụng; 15. Tin học văn phòng; 16. Tin học viễn thông ứng dụng; 17. Truyền thông đa phương tiện; 18. Truyền thông và mạng máy tính; 19. Xử lý dữ liệu.$t6868_5$, FALSE),
        ('95295a07-e70b-50a6-8c8b-ed19df09ddc7'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 6, $t6868_6$Phụ lục 02: Danh sách các ngành đào tạo đại học đáp ứng các yêu cầu của Chuẩn kỹ năng sử dụng CNTT cơ bản (Ban hành kèm theo Quyết định số: 6868/QĐ-ĐHCNGTVT ngày 05 tháng 9 năm 2025):
1. An toàn thông tin; 2. Công nghệ kỹ thuật điện tử - viễn thông; 3. Công nghệ kỹ thuật máy tính; 4. Công nghệ thông tin; 5. Công nghệ truyền thông; 6. Hệ thống thông tin; 7. Hệ thống thông tin quản lý; 8. Khoa học máy tính; 9. Kỹ thuật máy tính; 10. Kỹ thuật phần mềm; 11. Mạng máy tính và truyền thông dữ liệu; 12. Thương mại điện tử; 13. Toán tin; 14. Toán ứng dụng; 15. Truyền thông đa phương tiện; 16. Truyền thông mạng máy tính.$t6868_6$, FALSE),
        ('e33455c5-634a-511d-98b0-f979d313cca3'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 1, $t6500_1$BỘ GIAO THÔNG VẬN TẢI - TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT. Số: 6500/QĐ-ĐHCNGTVT. Hà Nội, ngày 20 tháng 8 năm 2024.
QUYẾT ĐỊNH Về việc ban hành Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải.
HIỆU TRƯỞNG TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GIAO THÔNG VẬN TẢI.
Căn cứ Nghị định số 99/NĐ-CP ngày 30/12/2019 của Chính phủ; Quyết định số 1982/QĐ-TTg ngày 18/10/2016 của Thủ tướng Chính phủ phê duyệt khung trình độ quốc gia Việt Nam; Thông tư số 01/2014/TT-BGDĐT ngày 24/01/2014 của Bộ GD&ĐT về việc ban hành Khung năng lực ngoại ngữ 6 bậc dùng cho Việt Nam; Thông tư số 17/2021/TT-BGDĐT ngày 22/6/2021 của Bộ GD&ĐT; Quyết định số 630/QĐ-TTg ngày 27/4/2011 của Thủ tướng Chính phủ; Nghị quyết số 09/2024/NQ-HĐT ngày 21 tháng 6 năm 2024 của Hội đồng trường Trường Đại học Công nghệ Giao thông vận tải; đề nghị của Trưởng phòng Đào tạo.
Điều 1. Ban hành kèm theo Quyết định này Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải.
Điều 2. Quyết định này có hiệu lực kể từ ngày ký. Những quy định trước đây, trái với Quy định này đều bị bãi bỏ.$t6500_1$, FALSE),
        ('59bed7e7-380f-5461-b5ff-5492d45d464a'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 2, $t6500_2$Điều 3. Trưởng phòng Đào tạo, trưởng các khoa, viện, trung tâm, trưởng các bộ môn và các đơn vị có liên quan, giảng viên, sinh viên của Trường chịu trách nhiệm thi hành Quyết định này.
Nơi nhận: Như Điều 3 (để t/h); Các PHT (để c/đ); Lưu VT, ĐT.
HIỆU TRƯỞNG: PGS.TS. Nguyễn Hoàng Long (đã ký và đóng dấu đỏ Trường Đại học Công nghệ Giao thông vận tải).$t6500_2$, FALSE),
        ('64c31acc-bfc3-52ec-b88f-412a18a3dc98'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 3, $t6500_3$QUY ĐỊNH Chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải (Ban hành kèm theo Quyết định số: 6500/QĐ-ĐHCNGTVT ngày 20 tháng 8 năm 2024 của Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải).
Điều 1. Phạm vi và đối tượng áp dụng
1. Văn bản này quy định trình độ ngoại ngữ (TĐNN) tối thiểu mà sinh viên cần phải đạt được trước khi tốt nghiệp; các trường hợp được công nhận chuẩn đầu ra trình độ ngoại ngữ (CĐR TĐNN) đối với sinh viên Trường Đại học Công nghệ Giao thông vận tải.
2. Quy định này được áp dụng đối với sinh viên tốt nghiệp trình độ đại học từ năm học 2024-2025.
3. Quy định này không áp dụng đối với các đối tượng lưu học sinh nước ngoài theo học tại Trường.
Điều 2. Chuẩn đầu ra trình độ ngoại ngữ
1. CĐR TĐNN của sinh viên Trường Đại học Công nghệ Giao thông vận tải là yêu cầu tối thiểu về khả năng sử dụng tiếng nước ngoài của sinh viên trong học tập và làm việc, được Nhà trường cam kết với người học, xã hội và công bố công khai cùng với các điều kiện đảm bảo chất lượng khác.
2. CĐR TĐNN là điều kiện bắt buộc khi xét công nhận tốt nghiệp đối với sinh viên. Tại thời điểm xét tốt nghiệp, nếu sinh viên chưa đạt CĐR TĐNN sẽ không được công nhận tốt nghiệp.
3. CĐR TĐNN quy định đối với các chương trình đào tạo của Trường như sau:
a) Sinh viên theo học các chương trình đại trà, tốt nghiệp đại học phải đạt TĐNN tối thiểu bậc 3 theo khung năng lực ngoại ngữ 6 bậc dùng cho Việt Nam (Phụ lục 1, Phụ lục 2);$t6500_3$, FALSE),
        ('fb35bce7-8653-55bb-8bfe-7271bfa1e3b6'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 4, $t6500_4$b) Sinh viên theo học ngành Ngôn ngữ Anh, tốt nghiệp đại học phải đạt trình độ tiếng Anh tối thiểu bậc 5 theo khung năng lực ngoại ngữ 6 bậc dùng cho Việt Nam; và đạt TĐNN thứ 2 (ngoài tiếng Anh) tối thiểu bậc 3 theo khung năng lực ngoại ngữ 6 bậc dùng cho Việt Nam (Phụ lục 1, Phụ lục 2);
c) Sinh viên theo học các chương trình đào tạo song ngữ, tăng cường ngoại ngữ tốt nghiệp đại học phải đạt TĐNN tối thiểu bậc 4 theo khung năng lực ngoại ngữ 6 bậc dùng cho Việt Nam (Phụ lục 1, Phụ lục 2);
d) Sinh viên theo học các chương trình liên kết đào tạo quốc tế phải đạt CĐR TĐNN theo đề án của chương trình và các quy định hiện hành.
Điều 3. Các trường hợp được công nhận chuẩn đầu ra trình độ ngoại ngữ
1. Sinh viên có kết quả thi đánh giá trình độ tiếng Anh nội bộ của Trường Đại học Công nghệ GTVT đạt CĐR TĐNN đáp ứng mức tối thiểu được quy định tại điểm a, b, c của khoản 3, Điều 2 nêu trên;
2. Sinh viên có bằng tốt nghiệp đại học ngoại ngữ chuyên ngành tiếng Anh, Pháp, Nga, Đức, Trung, Nhật, Hàn, Tây Ban Nha, Ả Rập hoặc bằng tốt nghiệp đại học theo chương trình đào tạo bằng một trong các thứ tiếng nêu trên do các trường đại học có uy tín, được chứng nhận kiểm định chất lượng đào tạo cấp;
3. Sinh viên có một trong các chứng chỉ tiếng Anh quốc tế (TOEIC, IELTS, TOEFL, Cambridge Tests, Aptis), do các tổ chức đánh giá nước ngoài được Bộ Giáo dục và Đào tạo công nhận cấp, đáp ứng mức tối thiểu được quy định tại khoản 3, Điều 2 nêu trên. Riêng đối với sinh viên ngành Ngôn ngữ Anh, yêu cầu chứng chỉ tiếng Anh quốc tế phải là chứng chỉ đo lường 04 kỹ năng Nghe, Nói, Đọc, Viết;
4. Sinh viên có chứng chỉ tiếng Anh theo khung năng lực ngoại ngữ 6 bậc dành cho Việt Nam do các trường đại học của Việt Nam được Bộ Giáo dục và Đào tạo công nhận cấp, đáp ứng mức tối thiểu được quy định tại điểm a, b, c của khoản 3, Điều 2 nêu trên;
5. Sinh viên có chứng chỉ ngoại ngữ thông dụng khác ngoài tiếng Anh do các tổ chức đánh giá nước ngoài được Bộ Giáo dục và Đào tạo Việt Nam công nhận cấp, đáp ứng mức tối thiểu được quy định tại khoản 3, Điều 2 nêu trên (Phụ lục 2);$t6500_4$, FALSE),
        ('06f5a3e3-8174-5d96-9382-449d1abb796c'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 5, $t6500_5$6. Những chứng chỉ thi theo hình thức thi tại nhà (ví dụ như TOEFL iBT Home edition) và hình thức trực tuyến (ví dụ như PTE Academic Online, TOEIC Bridge) không được chấp nhận.
Điều 4. Khen thưởng, kỷ luật
1. Các tập thể, cá nhân thực hiện tốt các nội dung tại Quy chế này, góp phần nâng cao trình độ ngoại ngữ của sinh viên, đáp ứng yêu cầu chuẩn đầu ra sẽ được Nhà trường khen thưởng theo các quy định hiện hành.
2. Sinh viên sử dụng các văn bằng, chứng chỉ, chứng nhận bất hợp pháp, tùy mức độ vi phạm sẽ bị xử lý từ cảnh cáo đến buộc thôi học (nếu đang trong quá trình học tập); hủy kết quả xét công nhận tốt nghiệp và thu hồi văn bằng chứng chỉ (nếu đã tốt nghiệp). Trường hợp đặc biệt, ngoài các hình thức xử lý nêu trên, còn bị xử lý theo các quy định của pháp luật hiện hành.
Điều 5. Tổ chức thực hiện
Phòng Đào tạo chủ trì, phối hợp với các đơn vị liên quan hướng dẫn và triển khai thực hiện Quy định này đến cán bộ, giảng viên và sinh viên của Trường. Trong quá trình triển khai thực hiện, nếu có vấn đề chưa phù hợp, các đơn vị đề xuất với Nhà trường (qua phòng Đào tạo) để điều chỉnh, bổ sung cho phù hợp.$t6500_5$, FALSE),
        ('bf892eba-316d-56b3-9435-14bcff81fe4f'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 6, $t6500_6$Phụ lục 1: Bảng quy đổi điểm các chứng chỉ tiếng Anh quốc tế với Khung năng lực ngoại ngữ Việt Nam (KNLNNVN), khung Tham chiếu ngôn ngữ chung Châu Âu (CEFR):
- CEFR C1-C2 | KNLNNVN (VSTEP) Bậc 5-6 | IELTS 7.0-9.0 | TOEIC (Nghe - Đọc) 850-990 | TOEIC (Nói) 180-200 | TOEIC (Viết) 180-200 | TOEFL ITP 627-677 | TOEFL iBT 94-120 | Cambridge Tests 180-230 | APTIS C1-C2 | PTE 66-90.
- CEFR B2 | KNLNNVN (VSTEP) Bậc 4 | IELTS 5.5-6.5 | TOEIC (Nghe - Đọc) 600-845 | TOEIC (Nói) 160-170 | TOEIC (Viết) 150-170 | TOEFL ITP 500-626 | TOEFL iBT 46-93 | Cambridge Tests 160-179 | APTIS B2 | PTE 36-65.
- CEFR B1 | KNLNNVN (VSTEP) Bậc 3 | IELTS 4.0-5.0 | TOEIC (Nghe - Đọc) 450-595 | TOEIC (Nói) 120-150 | TOEIC (Viết) 120-140 | TOEFL ITP 450-499 | TOEFL iBT 30-45 | Cambridge Tests 140-159 | APTIS B1 | PTE 23-35.
Phụ lục 2: Bảng tham chiếu quy đổi chứng chỉ một số ngoại ngữ khác tương đương cấp độ B1, B2 khung Châu Âu:
- B2: Tiếng Nga TRKI 2; Tiếng Pháp DELF B2, TCF niveau 4; Tiếng Đức B2 test, DaF level 4; Tiếng Trung HSK cấp độ 4; Tiếng Nhật JLPT N3; Tiếng Hàn TOPIK II cấp độ 4.
- B1: Tiếng Nga TRKI 1; Tiếng Pháp DELF B1, TCF niveau 3; Tiếng Đức B1 ZD; Tiếng Trung HSK cấp độ 3; Tiếng Nhật JLPT N4; Tiếng Hàn TOPIK II cấp độ 3.
Đối với một số chứng chỉ quốc tế không thông dụng khác, Hội đồng Khoa học và Đào tạo của Trường sẽ xem xét cụ thể về việc quy đổi tương đương.$t6500_6$, FALSE);

    INSERT INTO public.doan_tai_lieu (ma_doan, phien_ban_id, trang_id, thu_tu_doan, noi_dung, so_trang, duong_dan_tieu_de, so_luong_token, faiss_id) VALUES
        ('098dbfb4-4b24-595f-a347-f466b036ec19'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 'ec1b3e0b-b64b-599a-a47e-a40ecef27c1d'::uuid, 1, $d6868_1$BỘ XÂY DỰNG - TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT. Số: 6868/QĐ-ĐHCNGTVT. Hà Nội, ngày 05 tháng 9 năm 2025.
QUYẾT ĐỊNH Về việc ban hành Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải.
HIỆU TRƯỞNG TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GIAO THÔNG VẬN TẢI.
Căn cứ Nghị định số 99/NĐ-CP ngày 30/12/2019 của Chính phủ; Quyết định số 1982/QĐ-TTg ngày 18/10/2016 của Thủ tướng Chính phủ phê duyệt khung trình độ quốc gia Việt Nam; Thông tư số 03/2014/TT-BTTTT ngày 11/03/2014 của Bộ trưởng Bộ Thông tin và Truyền thông quy định Chuẩn kỹ năng sử dụng công nghệ thông tin; Thông tư số 17/2021/TT-BGDĐT ngày 22/6/2021 của Bộ GD&ĐT; Nghị quyết số 05/2025/NQ-HĐT ngày 26 tháng 5 năm 2025 của Hội đồng trường Trường Đại học Công nghệ Giao thông vận tải; Công văn số 2274/BTTTT-CNTT ngày 13 tháng 7 năm 2018 của Bộ Thông tin và Truyền thông; đề nghị của Trưởng phòng Đào tạo, Giám đốc TTCNTT-TV.
Điều 1. Ban hành kèm theo Quyết định này Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải.
Điều 2. Quyết định này có hiệu lực kể từ ngày ký. Những quy định trước đây, trái với Quy định này đều bị bãi bỏ.$d6868_1$, 1, $dd6868_1$6868/QĐ-ĐHCNGTVT > Quyết định ban hành (Trang 1)$dd6868_1$, 246, NULL),
        ('cdec3f1f-c268-5b30-afe9-e037890092de'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 'e2d3707e-a8f4-53a3-9e7c-2165dafe5203'::uuid, 2, $d6868_2$Điều 3. Trưởng phòng Đào tạo, trưởng các khoa, viện, trung tâm, trưởng các bộ môn và các đơn vị có liên quan, giảng viên, sinh viên của Trường chịu trách nhiệm thi hành Quyết định này.
Nơi nhận: Như Điều 3 (để t/h); Các PHT (để c/đ); Lưu VT, ĐT, TTCNTT-TV.
HIỆU TRƯỞNG: PGS. TS. Nguyễn Hoàng Long (đã ký và đóng dấu đỏ Trường Đại học Công nghệ Giao thông vận tải).$d6868_2$, 2, $dd6868_2$6868/QĐ-ĐHCNGTVT > Điều 3 & Chữ ký (Trang 2)$dd6868_2$, 74, NULL),
        ('09f7b8c0-efd3-5bec-88da-736017933157'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 'cf6e358f-3acf-5009-be3e-e0fccb1766d5'::uuid, 3, $d6868_3$QUY ĐỊNH Chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải (Ban hành kèm theo Quyết định số: 6868/QĐ-ĐHCNGTVT ngày 05 tháng 9 năm 2025 của Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải).
Điều 1. Phạm vi và đối tượng áp dụng
Văn bản này quy định trình độ công nghệ thông tin tối thiểu mà sinh viên cần phải đạt được trước khi tốt nghiệp ra trường; Quy định này được áp dụng đối với sinh viên trình độ đại học của Trường Đại học Công nghệ Giao thông vận tải.
Điều 2. Chuẩn đầu ra trình độ công nghệ thông tin
1. Chuẩn đầu ra trình độ công nghệ thông tin của sinh viên Trường Đại học Công nghệ Giao thông vận tải là yêu cầu tối thiểu về khả năng sử dụng công nghệ thông tin của sinh viên trong học tập và làm việc, được Nhà trường cam kết với người học, xã hội và công bố công khai cùng với các điều kiện đảm bảo chất lượng khác.
2. Chuẩn đầu ra trình độ công nghệ thông tin là điều kiện bắt buộc để xét công nhận tốt nghiệp đối với sinh viên đại học không chuyên về công nghệ thông tin của Trường. Đến thời điểm xét tốt nghiệp, nếu sinh viên chưa đạt chuẩn đầu ra trình độ công nghệ thông tin sẽ không đủ điều kiện công nhận tốt nghiệp.
3. Chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường được xây dựng dựa trên cơ sở Chuẩn kỹ năng sử dụng công nghệ thông tin cơ bản theo Thông tư số 03/2014/TT-BTTTT ngày 11 tháng 3 năm 2014 của Bộ Thông tin và Truyền thông, gồm 06 mô đun kỹ năng sau đây:
a) Mô đun kỹ năng 01: Hiểu biết về CNTT cơ bản
b) Mô đun kỹ năng 02: Sử dụng máy tính cơ bản
c) Mô đun kỹ năng 03: Xử lý văn bản cơ bản
d) Mô đun kỹ năng 04: Sử dụng bảng tính cơ bản
đ) Mô đun kỹ năng 05: Sử dụng trình chiếu cơ bản
e) Mô đun kỹ năng 06: Sử dụng Internet cơ bản$d6868_3$, 3, $dd6868_3$6868/QĐ-ĐHCNGTVT > Điều 1 - Điều 2 (Trang 3)$dd6868_3$, 395, NULL),
        ('93b0cba0-244b-5bb8-a0d6-2f3453e3424e'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 'dbf362fd-c49f-59c0-ac63-c3431c9252e2'::uuid, 4, $d6868_4$Điều 3. Các trường hợp được công nhận đạt chuẩn đầu ra trình độ công nghệ thông tin
1. Sinh viên đã có bằng tốt nghiệp trung cấp các ngành công nghệ thông tin, tin học văn phòng;
2. Sinh viên đã có bằng tốt nghiệp cao đẳng các ngành như Phụ lục 01 của Quy định này;
3. Sinh viên đã hoàn thành chương trình đào tạo đại học các ngành như Phụ lục 02 của Quy định này;
4. Sinh viên có chứng chỉ tin học quốc tế được tham chiếu tương đương với chuẩn kỹ năng sử dụng công nghệ thông tin cơ bản và nâng cao, theo quy định tại Thông tư 03/2014/TT-BTTTT của Bộ Thông tin và Truyền thông như: IC3 (Digital Literacy Certification) hoặc MOS (Microsoft Office Specialist) - 03 mô đun;
5. Sinh viên có chứng chỉ Ứng dụng công nghệ thông tin cơ bản (hoặc nâng cao) do các đơn vị được Bộ Giáo dục và Đào tạo phê duyệt tổ chức thi, cấp chứng chỉ.
Điều 4. Tổ chức thực hiện
Phòng Đào tạo chủ trì, phối hợp với các đơn vị liên quan hướng dẫn và triển khai thực hiện Quy định này đến cán bộ, giảng viên và sinh viên của Trường. Trong quá trình thực hiện, nếu có vấn đề chưa phù hợp, các đơn vị đề xuất với Nhà trường (qua phòng Đào tạo) để bổ sung, chỉnh sửa cho phù hợp.$d6868_4$, 4, $dd6868_4$6868/QĐ-ĐHCNGTVT > Điều 3 - Điều 4 (Trang 4)$dd6868_4$, 245, NULL),
        ('1903ccee-d7bb-5ad6-8bb5-017d7929c3f0'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 'cb0e6342-8215-5aee-932e-c7a6050bd153'::uuid, 5, $d6868_5$Phụ lục 01: Danh sách các ngành đào tạo cao đẳng đáp ứng các yêu cầu của Chuẩn kỹ năng sử dụng CNTT cơ bản (Ban hành kèm theo Quyết định số: 6868/QĐ-ĐHCNGTVT ngày 05 tháng 9 năm 2025):
1. An ninh mạng; 2. Công nghệ kỹ thuật máy tính; 3. Công nghệ thông tin; 4. Công nghệ thông tin (ứng dụng phần mềm); 5. Công nghệ truyền thông; 6. Hệ thống thông tin; 7. Hệ thống thông tin quản lý; 8. Khoa học máy tính; 9. Lập trình máy tính; 10. Quản trị cơ sở dữ liệu; 11. Quản trị mạng máy tính; 12. Thiết kế trang Web; 13. Thương mại điện tử; 14. Tin học ứng dụng; 15. Tin học văn phòng; 16. Tin học viễn thông ứng dụng; 17. Truyền thông đa phương tiện; 18. Truyền thông và mạng máy tính; 19. Xử lý dữ liệu.$d6868_5$, 5, $dd6868_5$6868/QĐ-ĐHCNGTVT > Phụ lục 01 (Trang 5)$dd6868_5$, 149, NULL),
        ('c23e3398-7bbc-5f15-998d-3eb5adac7ed2'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, '95295a07-e70b-50a6-8c8b-ed19df09ddc7'::uuid, 6, $d6868_6$Phụ lục 02: Danh sách các ngành đào tạo đại học đáp ứng các yêu cầu của Chuẩn kỹ năng sử dụng CNTT cơ bản (Ban hành kèm theo Quyết định số: 6868/QĐ-ĐHCNGTVT ngày 05 tháng 9 năm 2025):
1. An toàn thông tin; 2. Công nghệ kỹ thuật điện tử - viễn thông; 3. Công nghệ kỹ thuật máy tính; 4. Công nghệ thông tin; 5. Công nghệ truyền thông; 6. Hệ thống thông tin; 7. Hệ thống thông tin quản lý; 8. Khoa học máy tính; 9. Kỹ thuật máy tính; 10. Kỹ thuật phần mềm; 11. Mạng máy tính và truyền thông dữ liệu; 12. Thương mại điện tử; 13. Toán tin; 14. Toán ứng dụng; 15. Truyền thông đa phương tiện; 16. Truyền thông mạng máy tính.$d6868_6$, 6, $dd6868_6$6868/QĐ-ĐHCNGTVT > Phụ lục 02 (Trang 6)$dd6868_6$, 131, NULL),
        ('58cf7f0f-4386-5ab1-bb0c-eeb1009a1e3d'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 'e33455c5-634a-511d-98b0-f979d313cca3'::uuid, 1, $d6500_1$BỘ GIAO THÔNG VẬN TẢI - TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT. Số: 6500/QĐ-ĐHCNGTVT. Hà Nội, ngày 20 tháng 8 năm 2024.
QUYẾT ĐỊNH Về việc ban hành Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải.
HIỆU TRƯỞNG TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GIAO THÔNG VẬN TẢI.
Căn cứ Nghị định số 99/NĐ-CP ngày 30/12/2019 của Chính phủ; Quyết định số 1982/QĐ-TTg ngày 18/10/2016 của Thủ tướng Chính phủ phê duyệt khung trình độ quốc gia Việt Nam; Thông tư số 01/2014/TT-BGDĐT ngày 24/01/2014 của Bộ GD&ĐT về việc ban hành Khung năng lực ngoại ngữ 6 bậc dùng cho Việt Nam; Thông tư số 17/2021/TT-BGDĐT ngày 22/6/2021 của Bộ GD&ĐT; Quyết định số 630/QĐ-TTg ngày 27/4/2011 của Thủ tướng Chính phủ; Nghị quyết số 09/2024/NQ-HĐT ngày 21 tháng 6 năm 2024 của Hội đồng trường Trường Đại học Công nghệ Giao thông vận tải; đề nghị của Trưởng phòng Đào tạo.
Điều 1. Ban hành kèm theo Quyết định này Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải.
Điều 2. Quyết định này có hiệu lực kể từ ngày ký. Những quy định trước đây, trái với Quy định này đều bị bãi bỏ.$d6500_1$, 1, $dd6500_1$6500/QĐ-ĐHCNGTVT > Quyết định ban hành (Trang 1)$dd6500_1$, 233, NULL),
        ('254ef985-b083-5bc4-a59d-1e683f4bbdab'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, '59bed7e7-380f-5461-b5ff-5492d45d464a'::uuid, 2, $d6500_2$Điều 3. Trưởng phòng Đào tạo, trưởng các khoa, viện, trung tâm, trưởng các bộ môn và các đơn vị có liên quan, giảng viên, sinh viên của Trường chịu trách nhiệm thi hành Quyết định này.
Nơi nhận: Như Điều 3 (để t/h); Các PHT (để c/đ); Lưu VT, ĐT.
HIỆU TRƯỞNG: PGS.TS. Nguyễn Hoàng Long (đã ký và đóng dấu đỏ Trường Đại học Công nghệ Giao thông vận tải).$d6500_2$, 2, $dd6500_2$6500/QĐ-ĐHCNGTVT > Điều 3 & Chữ ký (Trang 2)$dd6500_2$, 72, NULL),
        ('dfaded60-a50a-58bf-96bc-a19fcbe2e92a'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, '64c31acc-bfc3-52ec-b88f-412a18a3dc98'::uuid, 3, $d6500_3$QUY ĐỊNH Chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải (Ban hành kèm theo Quyết định số: 6500/QĐ-ĐHCNGTVT ngày 20 tháng 8 năm 2024 của Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải).
Điều 1. Phạm vi và đối tượng áp dụng
1. Văn bản này quy định trình độ ngoại ngữ (TĐNN) tối thiểu mà sinh viên cần phải đạt được trước khi tốt nghiệp; các trường hợp được công nhận chuẩn đầu ra trình độ ngoại ngữ (CĐR TĐNN) đối với sinh viên Trường Đại học Công nghệ Giao thông vận tải.
2. Quy định này được áp dụng đối với sinh viên tốt nghiệp trình độ đại học từ năm học 2024-2025.
3. Quy định này không áp dụng đối với các đối tượng lưu học sinh nước ngoài theo học tại Trường.
Điều 2. Chuẩn đầu ra trình độ ngoại ngữ
1. CĐR TĐNN của sinh viên Trường Đại học Công nghệ Giao thông vận tải là yêu cầu tối thiểu về khả năng sử dụng tiếng nước ngoài của sinh viên trong học tập và làm việc, được Nhà trường cam kết với người học, xã hội và công bố công khai cùng với các điều kiện đảm bảo chất lượng khác.
2. CĐR TĐNN là điều kiện bắt buộc khi xét công nhận tốt nghiệp đối với sinh viên. Tại thời điểm xét tốt nghiệp, nếu sinh viên chưa đạt CĐR TĐNN sẽ không được công nhận tốt nghiệp.
3. CĐR TĐNN quy định đối với các chương trình đào tạo của Trường như sau:
a) Sinh viên theo học các chương trình đại trà, tốt nghiệp đại học phải đạt TĐNN tối thiểu bậc 3 theo khung năng lực ngoại ngữ 6 bậc dùng cho Việt Nam (Phụ lục 1, Phụ lục 2);$d6500_3$, 3, $dd6500_3$6500/QĐ-ĐHCNGTVT > Điều 1 - Điều 2 (Trang 3)$dd6500_3$, 320, NULL),
        ('bcb341cd-4216-537f-909f-1f8d5d3e79c6'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 'fb35bce7-8653-55bb-8bfe-7271bfa1e3b6'::uuid, 4, $d6500_4$b) Sinh viên theo học ngành Ngôn ngữ Anh, tốt nghiệp đại học phải đạt trình độ tiếng Anh tối thiểu bậc 5 theo khung năng lực ngoại ngữ 6 bậc dùng cho Việt Nam; và đạt TĐNN thứ 2 (ngoài tiếng Anh) tối thiểu bậc 3 theo khung năng lực ngoại ngữ 6 bậc dùng cho Việt Nam (Phụ lục 1, Phụ lục 2);
c) Sinh viên theo học các chương trình đào tạo song ngữ, tăng cường ngoại ngữ tốt nghiệp đại học phải đạt TĐNN tối thiểu bậc 4 theo khung năng lực ngoại ngữ 6 bậc dùng cho Việt Nam (Phụ lục 1, Phụ lục 2);
d) Sinh viên theo học các chương trình liên kết đào tạo quốc tế phải đạt CĐR TĐNN theo đề án của chương trình và các quy định hiện hành.
Điều 3. Các trường hợp được công nhận chuẩn đầu ra trình độ ngoại ngữ
1. Sinh viên có kết quả thi đánh giá trình độ tiếng Anh nội bộ của Trường Đại học Công nghệ GTVT đạt CĐR TĐNN đáp ứng mức tối thiểu được quy định tại điểm a, b, c của khoản 3, Điều 2 nêu trên;
2. Sinh viên có bằng tốt nghiệp đại học ngoại ngữ chuyên ngành tiếng Anh, Pháp, Nga, Đức, Trung, Nhật, Hàn, Tây Ban Nha, Ả Rập hoặc bằng tốt nghiệp đại học theo chương trình đào tạo bằng một trong các thứ tiếng nêu trên do các trường đại học có uy tín, được chứng nhận kiểm định chất lượng đào tạo cấp;
3. Sinh viên có một trong các chứng chỉ tiếng Anh quốc tế (TOEIC, IELTS, TOEFL, Cambridge Tests, Aptis), do các tổ chức đánh giá nước ngoài được Bộ Giáo dục và Đào tạo công nhận cấp, đáp ứng mức tối thiểu được quy định tại khoản 3, Điều 2 nêu trên. Riêng đối với sinh viên ngành Ngôn ngữ Anh, yêu cầu chứng chỉ tiếng Anh quốc tế phải là chứng chỉ đo lường 04 kỹ năng Nghe, Nói, Đọc, Viết;
4. Sinh viên có chứng chỉ tiếng Anh theo khung năng lực ngoại ngữ 6 bậc dành cho Việt Nam do các trường đại học của Việt Nam được Bộ Giáo dục và Đào tạo công nhận cấp, đáp ứng mức tối thiểu được quy định tại điểm a, b, c của khoản 3, Điều 2 nêu trên;
5. Sinh viên có chứng chỉ ngoại ngữ thông dụng khác ngoài tiếng Anh do các tổ chức đánh giá nước ngoài được Bộ Giáo dục và Đào tạo Việt Nam công nhận cấp, đáp ứng mức tối thiểu được quy định tại khoản 3, Điều 2 nêu trên (Phụ lục 2);$d6500_4$, 4, $dd6500_4$6500/QĐ-ĐHCNGTVT > Điều 2 - Điều 3 (Trang 4)$dd6500_4$, 455, NULL),
        ('cc49feab-6f79-5d53-844c-7637dfb7e7d6'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, '06f5a3e3-8174-5d96-9382-449d1abb796c'::uuid, 5, $d6500_5$6. Những chứng chỉ thi theo hình thức thi tại nhà (ví dụ như TOEFL iBT Home edition) và hình thức trực tuyến (ví dụ như PTE Academic Online, TOEIC Bridge) không được chấp nhận.
Điều 4. Khen thưởng, kỷ luật
1. Các tập thể, cá nhân thực hiện tốt các nội dung tại Quy chế này, góp phần nâng cao trình độ ngoại ngữ của sinh viên, đáp ứng yêu cầu chuẩn đầu ra sẽ được Nhà trường khen thưởng theo các quy định hiện hành.
2. Sinh viên sử dụng các văn bằng, chứng chỉ, chứng nhận bất hợp pháp, tùy mức độ vi phạm sẽ bị xử lý từ cảnh cáo đến buộc thôi học (nếu đang trong quá trình học tập); hủy kết quả xét công nhận tốt nghiệp và thu hồi văn bằng chứng chỉ (nếu đã tốt nghiệp). Trường hợp đặc biệt, ngoài các hình thức xử lý nêu trên, còn bị xử lý theo các quy định của pháp luật hiện hành.
Điều 5. Tổ chức thực hiện
Phòng Đào tạo chủ trì, phối hợp với các đơn vị liên quan hướng dẫn và triển khai thực hiện Quy định này đến cán bộ, giảng viên và sinh viên của Trường. Trong quá trình triển khai thực hiện, nếu có vấn đề chưa phù hợp, các đơn vị đề xuất với Nhà trường (qua phòng Đào tạo) để điều chỉnh, bổ sung cho phù hợp.$d6500_5$, 5, $dd6500_5$6500/QĐ-ĐHCNGTVT > Điều 3 - Điều 5 (Trang 5)$dd6500_5$, 242, NULL),
        ('4e4c5fc1-ed9c-531c-82ea-39a53c2cd9c2'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 'bf892eba-316d-56b3-9435-14bcff81fe4f'::uuid, 6, $d6500_6$Phụ lục 1: Bảng quy đổi điểm các chứng chỉ tiếng Anh quốc tế với Khung năng lực ngoại ngữ Việt Nam (KNLNNVN), khung Tham chiếu ngôn ngữ chung Châu Âu (CEFR):
- CEFR C1-C2 | KNLNNVN (VSTEP) Bậc 5-6 | IELTS 7.0-9.0 | TOEIC (Nghe - Đọc) 850-990 | TOEIC (Nói) 180-200 | TOEIC (Viết) 180-200 | TOEFL ITP 627-677 | TOEFL iBT 94-120 | Cambridge Tests 180-230 | APTIS C1-C2 | PTE 66-90.
- CEFR B2 | KNLNNVN (VSTEP) Bậc 4 | IELTS 5.5-6.5 | TOEIC (Nghe - Đọc) 600-845 | TOEIC (Nói) 160-170 | TOEIC (Viết) 150-170 | TOEFL ITP 500-626 | TOEFL iBT 46-93 | Cambridge Tests 160-179 | APTIS B2 | PTE 36-65.
- CEFR B1 | KNLNNVN (VSTEP) Bậc 3 | IELTS 4.0-5.0 | TOEIC (Nghe - Đọc) 450-595 | TOEIC (Nói) 120-150 | TOEIC (Viết) 120-140 | TOEFL ITP 450-499 | TOEFL iBT 30-45 | Cambridge Tests 140-159 | APTIS B1 | PTE 23-35.
Phụ lục 2: Bảng tham chiếu quy đổi chứng chỉ một số ngoại ngữ khác tương đương cấp độ B1, B2 khung Châu Âu:
- B2: Tiếng Nga TRKI 2; Tiếng Pháp DELF B2, TCF niveau 4; Tiếng Đức B2 test, DaF level 4; Tiếng Trung HSK cấp độ 4; Tiếng Nhật JLPT N3; Tiếng Hàn TOPIK II cấp độ 4.
- B1: Tiếng Nga TRKI 1; Tiếng Pháp DELF B1, TCF niveau 3; Tiếng Đức B1 ZD; Tiếng Trung HSK cấp độ 3; Tiếng Nhật JLPT N4; Tiếng Hàn TOPIK II cấp độ 3.
Đối với một số chứng chỉ quốc tế không thông dụng khác, Hội đồng Khoa học và Đào tạo của Trường sẽ xem xét cụ thể về việc quy đổi tương đương.$d6500_6$, 6, $dd6500_6$6500/QĐ-ĐHCNGTVT > Phụ lục 1 & 2 (Trang 6)$dd6500_6$, 288, NULL);

    INSERT INTO public.tai_lieu_chu_de (ma_tai_lieu, ma_chu_de) VALUES
        ('d562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'DAO_TAO_TIN_CHI'),
        ('d90c061c-f85c-50c1-a630-dc39d617ac76'::uuid, 'DAO_TAO_TIN_CHI');

    INSERT INTO public.tai_lieu_doi_tuong (ma_tai_lieu, ma_doi_tuong) VALUES
        ('d562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'SINH_VIEN'),
        ('d90c061c-f85c-50c1-a630-dc39d617ac76'::uuid, 'SINH_VIEN');

    INSERT INTO audit_ops.audit_d5_created_doc_objects (run_id, object_table, object_id) VALUES
        (v_run_id, 'tai_lieu', 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'),
        (v_run_id, 'phien_ban_tai_lieu', 'e9631005-8585-58a6-80c0-775ff9d69efc'),
        (v_run_id, 'tai_lieu_chu_de', 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d:DAO_TAO_TIN_CHI'),
        (v_run_id, 'tai_lieu_doi_tuong', 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d:SINH_VIEN'),
        (v_run_id, 'tai_lieu', 'd90c061c-f85c-50c1-a630-dc39d617ac76'),
        (v_run_id, 'phien_ban_tai_lieu', '4281d763-6817-5907-893b-a6e3608b9144'),
        (v_run_id, 'tai_lieu_chu_de', 'd90c061c-f85c-50c1-a630-dc39d617ac76:DAO_TAO_TIN_CHI'),
        (v_run_id, 'tai_lieu_doi_tuong', 'd90c061c-f85c-50c1-a630-dc39d617ac76:SINH_VIEN'),
        (v_run_id, 'trang_tai_lieu', 'ec1b3e0b-b64b-599a-a47e-a40ecef27c1d'),
        (v_run_id, 'trang_tai_lieu', 'e2d3707e-a8f4-53a3-9e7c-2165dafe5203'),
        (v_run_id, 'trang_tai_lieu', 'cf6e358f-3acf-5009-be3e-e0fccb1766d5'),
        (v_run_id, 'trang_tai_lieu', 'dbf362fd-c49f-59c0-ac63-c3431c9252e2'),
        (v_run_id, 'trang_tai_lieu', 'cb0e6342-8215-5aee-932e-c7a6050bd153'),
        (v_run_id, 'trang_tai_lieu', '95295a07-e70b-50a6-8c8b-ed19df09ddc7'),
        (v_run_id, 'doan_tai_lieu', '098dbfb4-4b24-595f-a347-f466b036ec19'),
        (v_run_id, 'doan_tai_lieu', 'cdec3f1f-c268-5b30-afe9-e037890092de'),
        (v_run_id, 'doan_tai_lieu', '09f7b8c0-efd3-5bec-88da-736017933157'),
        (v_run_id, 'doan_tai_lieu', '93b0cba0-244b-5bb8-a0d6-2f3453e3424e'),
        (v_run_id, 'doan_tai_lieu', '1903ccee-d7bb-5ad6-8bb5-017d7929c3f0'),
        (v_run_id, 'doan_tai_lieu', 'c23e3398-7bbc-5f15-998d-3eb5adac7ed2'),
        (v_run_id, 'trang_tai_lieu', 'e33455c5-634a-511d-98b0-f979d313cca3'),
        (v_run_id, 'trang_tai_lieu', '59bed7e7-380f-5461-b5ff-5492d45d464a'),
        (v_run_id, 'trang_tai_lieu', '64c31acc-bfc3-52ec-b88f-412a18a3dc98'),
        (v_run_id, 'trang_tai_lieu', 'fb35bce7-8653-55bb-8bfe-7271bfa1e3b6'),
        (v_run_id, 'trang_tai_lieu', '06f5a3e3-8174-5d96-9382-449d1abb796c'),
        (v_run_id, 'trang_tai_lieu', 'bf892eba-316d-56b3-9435-14bcff81fe4f'),
        (v_run_id, 'doan_tai_lieu', '58cf7f0f-4386-5ab1-bb0c-eeb1009a1e3d'),
        (v_run_id, 'doan_tai_lieu', '254ef985-b083-5bc4-a59d-1e683f4bbdab'),
        (v_run_id, 'doan_tai_lieu', 'dfaded60-a50a-58bf-96bc-a19fcbe2e92a'),
        (v_run_id, 'doan_tai_lieu', 'bcb341cd-4216-537f-909f-1f8d5d3e79c6'),
        (v_run_id, 'doan_tai_lieu', 'cc49feab-6f79-5d53-844c-7637dfb7e7d6'),
        (v_run_id, 'doan_tai_lieu', '4e4c5fc1-ed9c-531c-82ea-39a53c2cd9c2');

    INSERT INTO public.tep_tai_lieu (
        ma_tep, phien_ban_id, ten_tep_goc, loai_tep, duong_dan_luu, kich_thuoc_bytes, ma_bam_sha256
    ) VALUES
        ('3f8a7901-8b09-56e2-8131-59b6c852bed8'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 'QD_6868_2025_CDR_CNTT.pdf', 'pdf', 'du_lieu/QUYET_DINH_6868_QD_DHCNGTVT.pdf', 1392112, '95210c27be75be39c5c1f0144f48bd3d5b23580148e0bfeb53ec1e7a8f1ec56d'),
        ('f32741e8-0a7a-5860-ab51-5eafe86fddd1'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 'QD_6500_2024_CDR_NGOAI_NGU.pdf', 'pdf', 'du_lieu/QUYET_DINH_6500_QD_DHCNGTVT.pdf', 1505602, '9342386d7471b3426362d5d54111ce48520698385a0705df4531756c2e5b0973');

    INSERT INTO audit_ops.audit_created_files (
        run_id, ma_tep, phien_ban_id, ma_bam_sha256, kich_thuoc_bytes, duong_dan_luu
    ) VALUES
        (v_run_id, '3f8a7901-8b09-56e2-8131-59b6c852bed8'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, '95210c27be75be39c5c1f0144f48bd3d5b23580148e0bfeb53ec1e7a8f1ec56d', 1392112, 'du_lieu/QUYET_DINH_6868_QD_DHCNGTVT.pdf'),
        (v_run_id, 'f32741e8-0a7a-5860-ab51-5eafe86fddd1'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, '9342386d7471b3426362d5d54111ce48520698385a0705df4531756c2e5b0973', 1505602, 'du_lieu/QUYET_DINH_6500_QD_DHCNGTVT.pdf');

    -- 2. Delete 3 old 1892 links
    DELETE FROM public.hoi_dap_nguon
     WHERE ma_lien_ket = ANY (ARRAY['3e077622-d9c1-4d07-a408-4f34b6394c9c'::uuid, '9ecfd854-19f1-4caa-98bb-065a536b7c30'::uuid, 'd99f2fe9-a9c1-40ff-9473-5fd30f2b37d0'::uuid])
       AND tai_lieu_id = '733961e9-a366-41c7-bc62-9bedfc11a659'::uuid;
    GET DIAGNOSTICS v_cnt = ROW_COUNT;
    IF v_cnt <> 3 THEN RAISE EXCEPTION 'ABORT_D6_3_DEL_1892_CNT: %', v_cnt; END IF;

    -- 3. Update 91c5966c & ae8f45ae; move a0792008 -> CHO_RA_SOAT
    UPDATE public.kho_hoi_dap
       SET cau_tra_loi = $ans_nn$Căn cứ Quyết định số 6500/QĐ-ĐHCNGTVT ngày 20 tháng 8 năm 2024 (áp dụng đối với sinh viên tốt nghiệp trình độ đại học từ năm học 2024-2025, không áp dụng đối với lưu học sinh nước ngoài), chuẩn đầu ra trình độ ngoại ngữ (Điều 2 Khoản 3) gồm: chương trình đại trà đạt tối thiểu bậc 3 theo khung năng lực ngoại ngữ 6 bậc dùng cho Việt Nam; chương trình đào tạo song ngữ, tăng cường ngoại ngữ đạt tối thiểu bậc 4; ngành Ngôn ngữ Anh đạt tiếng Anh tối thiểu bậc 5 và ngoại ngữ thứ 2 (ngoài tiếng Anh) tối thiểu bậc 3; chương trình liên kết đào tạo quốc tế theo đề án của chương trình và các quy định hiện hành.

Các trường hợp được công nhận (Điều 3): kết quả thi đánh giá trình độ tiếng Anh nội bộ của Trường; bằng tốt nghiệp đại học ngoại ngữ hoặc chương trình đào tạo bằng ngoại ngữ theo quy định; chứng chỉ tiếng Anh quốc tế (TOEIC, IELTS, TOEFL, Cambridge Tests, Aptis) do tổ chức nước ngoài được Bộ Giáo dục và Đào tạo công nhận cấp (riêng ngành Ngôn ngữ Anh phải đo lường 04 kỹ năng Nghe, Nói, Đọc, Viết); chứng chỉ tiếng Anh theo khung năng lực ngoại ngữ 6 bậc dành cho Việt Nam (VSTEP) do trường đại học Việt Nam được Bộ Giáo dục và Đào tạo công nhận cấp; hoặc chứng chỉ ngoại ngữ thông dụng khác ngoài tiếng Anh (Phụ lục 2). Theo Phụ lục 1 (mức Bậc 3 / B1): IELTS 4.0-5.0, TOEIC (Nghe - Đọc) 450-595, TOEFL ITP 450-499, TOEFL iBT 30-45, Cambridge Tests 140-159, APTIS B1, PTE 23-35. Lưu ý: Những chứng chỉ thi theo hình thức thi tại nhà (ví dụ TOEFL iBT Home edition) và hình thức trực tuyến (ví dụ PTE Academic Online, TOEIC Bridge) không được chấp nhận.$ans_nn$,
           dieu_khoan = 'Điều 2, Điều 3, Phụ lục 1, Phụ lục 2',
           so_trang = 3,
           thoi_gian_cap_nhat = NOW()
     WHERE ma_qa = '91c5966c-d103-4389-9cf4-996017987b56'::uuid;

    UPDATE public.kho_hoi_dap
       SET cau_tra_loi = $ans_cntt$Căn cứ Quyết định số 6868/QĐ-ĐHCNGTVT ngày 05 tháng 9 năm 2025 (hiệu lực kể từ ngày ký), chuẩn đầu ra trình độ công nghệ thông tin là điều kiện bắt buộc để xét công nhận tốt nghiệp đối với sinh viên đại học không chuyên về công nghệ thông tin của Trường (Điều 2 Khoản 2), xây dựng trên cơ sở Chuẩn kỹ năng sử dụng công nghệ thông tin cơ bản theo Thông tư số 03/2014/TT-BTTTT ngày 11 tháng 3 năm 2014 gồm 06 mô đun kỹ năng.

Các trường hợp được công nhận đạt chuẩn đầu ra trình độ công nghệ thông tin (Điều 3): có bằng tốt nghiệp trung cấp các ngành công nghệ thông tin, tin học văn phòng; có bằng tốt nghiệp cao đẳng các ngành thuộc Phụ lục 01 (19 ngành); đã hoàn thành chương trình đào tạo đại học các ngành thuộc Phụ lục 02 (16 ngành); có chứng chỉ tin học quốc tế tương đương như IC3 (Digital Literacy Certification) hoặc MOS (Microsoft Office Specialist) - 03 mô đun; hoặc có chứng chỉ Ứng dụng công nghệ thông tin cơ bản (hoặc nâng cao) do các đơn vị được Bộ Giáo dục và Đào tạo phê duyệt tổ chức thi, cấp chứng chỉ.$ans_cntt$,
           dieu_khoan = 'Điều 2, Điều 3, Phụ lục 01, Phụ lục 02',
           so_trang = 3,
           thoi_gian_cap_nhat = NOW()
     WHERE ma_qa = 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid;

    UPDATE public.kho_hoi_dap
       SET trang_thai_hieu_luc = 'CHO_RA_SOAT',
           thoi_gian_cap_nhat = NOW()
     WHERE ma_qa = 'a0792008-2b51-4ae5-a255-065cfc686402'::uuid;

    -- 4. Insert 8 priority links
    INSERT INTO public.hoi_dap_nguon (
        ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    ) VALUES
        ('cf9a31d1-4743-57de-be8f-b8631c8bc708'::uuid, '91c5966c-d103-4389-9cf4-996017987b56'::uuid, 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 'dfaded60-a50a-58bf-96bc-a19fcbe2e92a'::uuid, '6500/QĐ-ĐHCNGTVT', $ten_cf9a31$Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$ten_cf9a31$),
        ('3579e634-6398-5c30-a295-cf537b038e77'::uuid, '91c5966c-d103-4389-9cf4-996017987b56'::uuid, 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 'bcb341cd-4216-537f-909f-1f8d5d3e79c6'::uuid, '6500/QĐ-ĐHCNGTVT', $ten_3579e6$Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$ten_3579e6$),
        ('459de425-6e5c-5186-a2e4-f33e738843e2'::uuid, '91c5966c-d103-4389-9cf4-996017987b56'::uuid, 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 'cc49feab-6f79-5d53-844c-7637dfb7e7d6'::uuid, '6500/QĐ-ĐHCNGTVT', $ten_459de4$Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$ten_459de4$),
        ('0df77754-230d-5d75-9fb0-3d8414aa4629'::uuid, '91c5966c-d103-4389-9cf4-996017987b56'::uuid, 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, '4e4c5fc1-ed9c-531c-82ea-39a53c2cd9c2'::uuid, '6500/QĐ-ĐHCNGTVT', $ten_0df777$Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$ten_0df777$),
        ('0b857595-8cc5-5c46-a8fc-179cbfa9444b'::uuid, 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid, 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, '09f7b8c0-efd3-5bec-88da-736017933157'::uuid, '6868/QĐ-ĐHCNGTVT', $ten_0b8575$Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$ten_0b8575$),
        ('8e47edda-2c14-594f-aba4-e5d61fbcaa28'::uuid, 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid, 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, '93b0cba0-244b-5bb8-a0d6-2f3453e3424e'::uuid, '6868/QĐ-ĐHCNGTVT', $ten_8e47ed$Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$ten_8e47ed$),
        ('837b3925-dd01-5bbe-96ae-15e7ce0c5051'::uuid, 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid, 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, '1903ccee-d7bb-5ad6-8bb5-017d7929c3f0'::uuid, '6868/QĐ-ĐHCNGTVT', $ten_837b39$Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$ten_837b39$),
        ('76b8f4cd-bd76-5929-ab72-c761a0b3e057'::uuid, 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid, 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 'c23e3398-7bbc-5f15-998d-3eb5adac7ed2'::uuid, '6868/QĐ-ĐHCNGTVT', $ten_76b8f4$Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$ten_76b8f4$);

    INSERT INTO audit_ops.audit_created_links (
        run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    ) VALUES
        (v_run_id, 'cf9a31d1-4743-57de-be8f-b8631c8bc708'::uuid, '91c5966c-d103-4389-9cf4-996017987b56'::uuid, 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 'dfaded60-a50a-58bf-96bc-a19fcbe2e92a'::uuid, '6500/QĐ-ĐHCNGTVT', $cl_cf9a31$Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$cl_cf9a31$),
        (v_run_id, '3579e634-6398-5c30-a295-cf537b038e77'::uuid, '91c5966c-d103-4389-9cf4-996017987b56'::uuid, 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 'bcb341cd-4216-537f-909f-1f8d5d3e79c6'::uuid, '6500/QĐ-ĐHCNGTVT', $cl_3579e6$Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$cl_3579e6$),
        (v_run_id, '459de425-6e5c-5186-a2e4-f33e738843e2'::uuid, '91c5966c-d103-4389-9cf4-996017987b56'::uuid, 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, 'cc49feab-6f79-5d53-844c-7637dfb7e7d6'::uuid, '6500/QĐ-ĐHCNGTVT', $cl_459de4$Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$cl_459de4$),
        (v_run_id, '0df77754-230d-5d75-9fb0-3d8414aa4629'::uuid, '91c5966c-d103-4389-9cf4-996017987b56'::uuid, 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid, '4e4c5fc1-ed9c-531c-82ea-39a53c2cd9c2'::uuid, '6500/QĐ-ĐHCNGTVT', $cl_0df777$Quy định chuẩn đầu ra trình độ ngoại ngữ đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$cl_0df777$),
        (v_run_id, '0b857595-8cc5-5c46-a8fc-179cbfa9444b'::uuid, 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid, 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, '09f7b8c0-efd3-5bec-88da-736017933157'::uuid, '6868/QĐ-ĐHCNGTVT', $cl_0b8575$Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$cl_0b8575$),
        (v_run_id, '8e47edda-2c14-594f-aba4-e5d61fbcaa28'::uuid, 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid, 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, '93b0cba0-244b-5bb8-a0d6-2f3453e3424e'::uuid, '6868/QĐ-ĐHCNGTVT', $cl_8e47ed$Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$cl_8e47ed$),
        (v_run_id, '837b3925-dd01-5bbe-96ae-15e7ce0c5051'::uuid, 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid, 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, '1903ccee-d7bb-5ad6-8bb5-017d7929c3f0'::uuid, '6868/QĐ-ĐHCNGTVT', $cl_837b39$Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$cl_837b39$),
        (v_run_id, '76b8f4cd-bd76-5929-ab72-c761a0b3e057'::uuid, 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid, 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, 'c23e3398-7bbc-5f15-998d-3eb5adac7ed2'::uuid, '6868/QĐ-ĐHCNGTVT', $cl_76b8f4$Quy định chuẩn đầu ra trình độ công nghệ thông tin đối với sinh viên tốt nghiệp đại học tại Trường Đại học Công nghệ Giao thông vận tải$cl_76b8f4$);

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    ) VALUES
        (v_run_id, v_approval_id, 'APPLY', current_user, 45, v_pre_links - 3 + 8, 'PHA2C_D6_3_6868_6500_APPLY: +6868/6500, upd 2 QAs, hold a0792008, -3/+8 links.');
END $$;

COMMIT;
