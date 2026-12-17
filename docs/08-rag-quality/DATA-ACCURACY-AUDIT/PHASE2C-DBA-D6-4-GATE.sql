-- D6-4. D6-3 guard bodies below retain prior operations.
BEGIN;
DO $env$
BEGIN
 IF NOT ((inet_server_port()=5438 AND current_database()='utt_d64_test_20261217' AND (SELECT system_identifier FROM pg_control_system())=7719108662472740996)
 OR (inet_server_port()=5435 AND current_database()='utt_ai_assistant_staging' AND (SELECT system_identifier FROM pg_control_system())=7714358299993459420)) THEN RAISE EXCEPTION 'D64_TARGET'; END IF;
END $env$;
GRANT UPDATE(pham_vi_ap_dung) ON public.tai_lieu TO utt_migrator;
GRANT UPDATE(trang_thai_hieu_luc,phien_ban_thay_the_id) ON public.phien_ban_tai_lieu TO utt_migrator;
GRANT SELECT ON public.trich_dan_tin_nhan,public.bien_the_cau_hoi TO utt_audit_owner;
ALTER TABLE audit_ops.approved_releases DROP CONSTRAINT approved_releases_operation_code_check;
ALTER TABLE audit_ops.approved_releases ADD CONSTRAINT approved_releases_operation_code_check CHECK ((((operation_code)::text = ANY (ARRAY['PHASE1_APPLY'::text, 'PHASE1_UNDO'::text, 'PHASE2_ACTIVATE_QA'::text, 'PHASE2_UNDO_QA'::text, 'PHASE2C_REVISE_LINK_QA'::text, 'PHASE2C_UNDO_REVISE_QA'::text, 'PHASE2C_ACTIVATE_5QA'::text, 'PHASE2C_UNDO_ACTIVATE_5QA'::text, 'PHASE2C_REGISTER_1710_PDF'::text, 'PHASE2C_UNDO_1710_PDF'::text, 'PHASE2C_D5_4030_APPLY'::text, 'PHASE2C_D5_4030_UNDO'::text, 'PHASE2C_D5D2_B2_APPLY'::text, 'PHASE2C_D5D2_B2_UNDO'::text, 'PHASE2C_D5D3_2754_238_APPLY'::text, 'PHASE2C_D5D3_2754_238_UNDO'::text, 'PHASE2C_D6_3_6868_6500_APPLY'::text, 'PHASE2C_D6_3_6868_6500_UNDO'::text]))) OR operation_code IN ('PHASE2C_D6_4_1545_APPLY','PHASE2C_D6_4_1545_UNDO'));
ALTER TABLE audit_ops.consumed_approvals DROP CONSTRAINT consumed_approvals_operation_code_check;
ALTER TABLE audit_ops.consumed_approvals ADD CONSTRAINT consumed_approvals_operation_code_check CHECK ((((operation_code)::text = ANY (ARRAY['PHASE1_APPLY'::text, 'PHASE1_UNDO'::text, 'PHASE2_ACTIVATE_QA'::text, 'PHASE2_UNDO_QA'::text, 'PHASE2C_REVISE_LINK_QA'::text, 'PHASE2C_UNDO_REVISE_QA'::text, 'PHASE2C_ACTIVATE_5QA'::text, 'PHASE2C_UNDO_ACTIVATE_5QA'::text, 'PHASE2C_REGISTER_1710_PDF'::text, 'PHASE2C_UNDO_1710_PDF'::text, 'PHASE2C_D5_4030_APPLY'::text, 'PHASE2C_D5_4030_UNDO'::text, 'PHASE2C_D5D2_B2_APPLY'::text, 'PHASE2C_D5D2_B2_UNDO'::text, 'PHASE2C_D5D3_2754_238_APPLY'::text, 'PHASE2C_D5D3_2754_238_UNDO'::text, 'PHASE2C_D6_3_6868_6500_APPLY'::text, 'PHASE2C_D6_3_6868_6500_UNDO'::text]))) OR operation_code IN ('PHASE2C_D6_4_1545_APPLY','PHASE2C_D6_4_1545_UNDO'));
ALTER TABLE audit_ops.approved_releases DROP CONSTRAINT approved_releases_check1;
ALTER TABLE audit_ops.approved_releases ADD CONSTRAINT approved_releases_check1 CHECK ((((((operation_code)::text = 'PHASE1_APPLY'::text) AND (pairs21_sha256 IS NOT NULL) AND (target_run_id IS NULL)) OR (((operation_code)::text = 'PHASE1_UNDO'::text) AND (target_run_id IS NOT NULL) AND (expected_del_count IS NOT NULL) AND (del_links_sha256 IS NOT NULL)) OR (((operation_code)::text = 'PHASE2_ACTIVATE_QA'::text) AND (pairs21_sha256 IS NULL) AND (target_run_id IS NULL)) OR (((operation_code)::text = 'PHASE2_UNDO_QA'::text) AND (target_run_id IS NOT NULL) AND (expected_del_count = 8)) OR (((operation_code)::text = 'PHASE2C_REVISE_LINK_QA'::text) AND (pairs21_sha256 IS NOT NULL) AND (target_run_id IS NULL)) OR (((operation_code)::text = 'PHASE2C_UNDO_REVISE_QA'::text) AND (target_run_id IS NOT NULL) AND (expected_del_count = 18) AND (del_links_sha256 IS NOT NULL)) OR (((operation_code)::text = 'PHASE2C_ACTIVATE_5QA'::text) AND (pairs21_sha256 IS NOT NULL) AND (target_run_id IS NULL)) OR (((operation_code)::text = 'PHASE2C_UNDO_ACTIVATE_5QA'::text) AND (target_run_id IS NOT NULL) AND (expected_del_count = 5)) OR (((operation_code)::text = 'PHASE2C_REGISTER_1710_PDF'::text) AND (pairs21_sha256 IS NOT NULL) AND (target_run_id IS NULL) AND (expected_del_count IS NULL)) OR (((operation_code)::text = 'PHASE2C_UNDO_1710_PDF'::text) AND (target_run_id IS NOT NULL) AND (expected_del_count = 1)) OR (((operation_code)::text = 'PHASE2C_D5_4030_APPLY'::text) AND (pairs21_sha256 IS NOT NULL) AND (target_run_id IS NULL) AND (expected_del_count IS NULL)) OR (((operation_code)::text = 'PHASE2C_D5_4030_UNDO'::text) AND (target_run_id IS NOT NULL) AND (expected_del_count = 12) AND (del_links_sha256 IS NOT NULL)) OR (((operation_code)::text = 'PHASE2C_D5D2_B2_APPLY'::text) AND (pairs21_sha256 IS NULL) AND (target_run_id IS NULL) AND (expected_del_count = 3) AND (del_links_sha256 IS NOT NULL)) OR (((operation_code)::text = 'PHASE2C_D5D2_B2_UNDO'::text) AND (pairs21_sha256 IS NULL) AND (target_run_id IS NOT NULL) AND (expected_del_count = 3) AND (del_links_sha256 IS NOT NULL)) OR (((operation_code)::text = 'PHASE2C_D5D3_2754_238_APPLY'::text) AND (pairs21_sha256 IS NOT NULL) AND (target_run_id IS NULL) AND (expected_del_count IS NULL)) OR (((operation_code)::text = 'PHASE2C_D5D3_2754_238_UNDO'::text) AND (target_run_id IS NOT NULL) AND (expected_del_count = 32) AND (del_links_sha256 IS NOT NULL)) OR (((operation_code)::text = 'PHASE2C_D6_3_6868_6500_APPLY'::text) AND (pairs21_sha256 IS NOT NULL) AND (target_run_id IS NULL) AND (expected_del_count IS NULL)) OR (((operation_code)::text = 'PHASE2C_D6_3_6868_6500_UNDO'::text) AND (target_run_id IS NOT NULL) AND (expected_del_count = 8) AND (del_links_sha256 IS NOT NULL)))) OR (operation_code='PHASE2C_D6_4_1545_APPLY' AND pairs21_sha256 IS NOT DISTINCT FROM 'a9fc9806bf8720e0da6330289238988a4c80135a980b0fa157d2f2e2c7534560' AND target_run_id IS NULL AND expected_del_count IS NULL AND del_links_sha256 IS NULL)
 OR (operation_code='PHASE2C_D6_4_1545_UNDO' AND target_run_id IS NOT NULL AND expected_del_count IS NOT DISTINCT FROM 4 AND del_links_sha256 IS NOT DISTINCT FROM 'bc9ced4adad730ed704d60ab03708b76f7de79bb9dec366d18fd268b9b268fca' AND pairs21_sha256 IS NULL));

CREATE OR REPLACE FUNCTION audit_ops.check_d64_state(post boolean) RETURNS void
 LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp SET timezone='UTC' AS $state$
BEGIN
 IF (SELECT encode(sha256(convert_to(string_agg(j::text,chr(10) ORDER BY j::text COLLATE "C"),'UTF8')),'hex') FROM (select to_jsonb(x) j from public.tai_lieu x) AS rows) IS DISTINCT FROM (CASE WHEN post THEN '7d1d45b69316001eee8e0ae4990212d01f65c74c7d262615e004379cbd0f82f7' ELSE '3e02f6fc06a410bf2d75d2859490e9076654ea2e764318ccfc4608e51e0c5ee9' END) THEN RAISE EXCEPTION 'D64_STATE_tai_lieu'; END IF;
IF (SELECT encode(sha256(convert_to(string_agg(j::text,chr(10) ORDER BY j::text COLLATE "C"),'UTF8')),'hex') FROM (select case when x.ma_phien_ban in ('7dcf973b-eca1-5e08-98b9-ea82f86e6a13') then to_jsonb(x)||jsonb_build_object('thoi_gian_tao',null) else to_jsonb(x) end j from public.phien_ban_tai_lieu x) AS rows) IS DISTINCT FROM (CASE WHEN post THEN '4ef9fe61cd7af1511b347b68fd61c8feae980b6b97b87334855c0afcf2ff884c' ELSE '25de37709e70f7df4d88b808f023d28b04108449ee75d0f454110f4d305dc5c3' END) THEN RAISE EXCEPTION 'D64_STATE_phien_ban_tai_lieu'; END IF;
IF (SELECT encode(sha256(convert_to(string_agg(j::text,chr(10) ORDER BY j::text COLLATE "C"),'UTF8')),'hex') FROM (select to_jsonb(x) j from public.trang_tai_lieu x) AS rows) IS DISTINCT FROM (CASE WHEN post THEN '050f2a1d1e8b18d01bbded258a4f807ce69900c80aa659da490aacb7a0d86e83' ELSE '449d8f997dcba3b312e71e1f06767c2159f5267b72339373b616dbc539a0d000' END) THEN RAISE EXCEPTION 'D64_STATE_trang_tai_lieu'; END IF;
IF (SELECT encode(sha256(convert_to(string_agg(j::text,chr(10) ORDER BY j::text COLLATE "C"),'UTF8')),'hex') FROM (select case when x.ma_doan in ('22b398e5-d680-53e8-9eee-c7e4715c82f1','05afdf4c-32ca-5718-8040-eb406f5d5098','d0853d7e-adea-5516-8504-570f5e868bf5','518309ee-f3cc-5dba-b499-485fdc10041f','74631700-9d2b-5395-a62d-835abcc27aea','45ca22e7-e560-5407-a7ac-8ebfd8a1cac2','d9cb737b-6b28-529c-81bb-278f4d5dffd9','8c9e9f0a-315a-50b1-92a1-46d8262baa27','09ff25f3-7bc1-55e4-81c4-b04c85414c78','f3391f0d-8e6e-5aab-b776-7956bbc1c8a6','3d5153a9-912d-5b98-9c26-6364fc228602','a660023e-b7f2-5525-be52-f52be9d410f2','966651ad-ba94-5f83-bf9e-99c571d2310e','22041ade-2cbd-5931-ad3c-38fd4a7a43b9','0c2672d5-545e-5608-a352-ac0b916ad5b1','d9687004-f603-50e8-867b-17536bd80be5','b1791b5e-d2c3-5294-8412-98219de41c84','9a4184b7-5603-5347-97ac-b53dc498ebc8','c0f6e351-d25d-5fb1-be89-10728b25e111','98395453-adad-566b-b208-3e1d85ead20e','69bf0f0d-6b1d-5626-8a19-9521bc25c9c9','9b6da75b-b193-565f-b5a9-832204c22388','c0691b5d-1c92-5984-806e-2816771da960','ca754fc4-05f0-5376-b6b7-d00c6ccb0f35','c6d7cef3-50ec-5eb8-bfaf-2b51c6ff43ac','a519d999-32a9-59c2-8265-0349b6841c68','d274037d-476c-5887-8e9d-7f31c664fe4e','058cdd05-5edc-5a5c-8438-4d12ca180345','bd1022d0-d0de-5a20-b5ee-c7fe464f73d1','9cd26866-3454-5581-80e3-a6d4056e79de','9712126d-6d88-5da0-abaa-aaad3a6f8ed7','253bf2cb-aade-5a49-8bc7-90cb9307b95f','970c81ef-cf7a-5667-875e-d90994c4f8a4','b365f97c-2c09-53fb-acc2-394a8cabcf34','339aae99-46cf-500f-a047-1fe48c0b673d','05c1c425-1030-5d92-bdb1-f6145440240c','1c889f6f-7748-5520-9f56-06632f6165cb','2f494783-cdd3-52a5-824e-43c8917e703e','490dc53d-eb0b-533d-b64b-e55d380dca4b','592e454d-4333-5d9f-aa4a-2cef2465790b','9de1da74-9867-5ff4-917e-1dd13c2dd8b8','2abb0f28-9365-5bae-9c40-17ab6c959a69','8e38788d-c769-5b57-9fe4-cb721648cbd4','a239cd98-d98d-5b16-9737-3d691fc30b15','4bf44872-ea80-59b5-b769-81289881b59e','32897a33-9dfc-561c-80cd-a6c539f0e88d','406c6e7e-3b1f-5c6d-a50a-ec62cd3f90ba','90e71513-83cf-5bd9-8f29-18fc275bce60','40fa1c71-13aa-526e-845a-ae3966ea2421','da9657e5-6484-51c9-b2a4-be95e87a0b6f','97e2fac6-4d10-53a5-8f02-6ffc3205acc1','8708768a-eb4e-5467-9885-3bf80890dd89','06612e8e-0929-5c89-b3d2-38c20a04cb76','42a13593-f218-5c34-b116-8d7254f838d6','3a9e71b0-431c-5c1f-9ed8-0770baef368b','4bc8086f-ccaf-59a9-bf79-b6e852617618','82f53743-e9c7-593d-8503-6578b1c307be','189abee0-bc7e-5600-aa73-df99f5f4c868','6088852d-a4ec-5755-9939-3d3ff9ca6801','c9604049-832b-5b76-98f6-00d35b261994','51b88208-3cea-57d4-b64e-be41523ab867','652bf808-0516-59fa-aaea-f2e1117d4dae','72267e5b-807b-58f0-a0ab-c388227b2ad9','93c6693b-238b-57b5-bb46-dfa4de0f928a','86c087ca-2712-5382-8e5a-ed9917749180','061625b4-7979-5478-a28d-c9817d121d68','c85512b6-21a5-52bf-b7aa-cd6084756b63','47d3e317-4065-5514-92a9-3385fc0d5c41','4ff15d03-7967-5874-b6f5-9d5d260753ad','baf697af-fb03-5541-b038-e8d7f0a326ac','c89a9bec-7135-5489-aab8-333325acb03a','d9ac5631-e86b-5c2a-bd04-08f43c673211','8063b6d9-a035-532d-9167-e9903386a3b3','af518d8f-b3ce-5101-b7df-e981933e4d0d','31222b79-5492-5cc3-9368-51b01de05a3f','43123b4a-4ff1-51dc-b23a-2ccf7e10ea62','742edd49-8d10-5dac-8fc9-c740d1347ad9','b7324ec7-c400-5908-97e1-950731e14894','e62a9aeb-711a-5b1c-b5cc-31252428cfd4','54ae689e-daf8-5bc9-8e6a-62fcc6533fa4','13ff1d8d-5954-5a22-9b7f-4d33f5917128','843248fb-5b76-541f-bd30-90b0ed8a8002','2a825843-f7e4-574b-a2e0-21ac935f3b48','c22d1175-47db-5e3a-979a-98a530ea4277','6f84ef7a-5e64-5504-b2e3-a96ad6dcda1b','1a311858-9b13-52a7-9088-660509837e95','d7f8f685-cfa6-5c3c-83bc-fb106a634cbd','2b73aca6-da5f-59c4-9944-50c153a73645','a24ec384-19d5-5ec2-9a29-561e79d09e16','f24c6e6f-b69d-56a6-849c-636c43ba82d2','3b2fc3e1-0c27-56c5-b34d-466b18633119','68b83a21-3d04-5b5d-8d20-7cfc6d2c79b1','e11be2b3-b851-5c73-800a-9a336cf08b6a','94b7b0e2-99eb-5c0d-9672-c2ce0b2319df','48381370-405e-53c0-b7b1-350ce721e860','b306c5a3-9035-5aa9-aad2-9a9ba63e7c59','b7973697-e8bf-5c1b-8b4d-4fc4926be3fa','cb24cde0-5f51-5f39-a8fb-d769ceea70a0','a2d7f30d-0f53-5b1f-8ca2-a26566887154','54c61f75-a656-5ada-8cf2-96a298fbe792') then to_jsonb(x)||jsonb_build_object('thoi_gian_tao',null) else to_jsonb(x) end j from public.doan_tai_lieu x) AS rows) IS DISTINCT FROM (CASE WHEN post THEN '81ef3e7ffc05dfed56c5cb746a252db130d918017c1bec413f230165f47c0c76' ELSE '37986041688fc887adf0c250c2180c5c9f78a6979a4674b1fe2176461d94b662' END) THEN RAISE EXCEPTION 'D64_STATE_doan_tai_lieu'; END IF;
IF (SELECT encode(sha256(convert_to(string_agg(j::text,chr(10) ORDER BY j::text COLLATE "C"),'UTF8')),'hex') FROM (select case when x.ma_tep in ('68f4f8d2-4db9-5b75-b51f-5fa3a03217e8') then to_jsonb(x)||jsonb_build_object('thoi_gian_tai_len',null) else to_jsonb(x) end j from public.tep_tai_lieu x) AS rows) IS DISTINCT FROM (CASE WHEN post THEN '99a22587a6073ccd46a6d4556c564d3ee31f90b9a33c3867b634debb7ec2be27' ELSE '19d314d6e58bbb3ef45e9b7f6be35e75c8d8ee40a16c14b13201ec12d36f2d3a' END) THEN RAISE EXCEPTION 'D64_STATE_tep_tai_lieu'; END IF;
IF (SELECT encode(sha256(convert_to(string_agg(j::text,chr(10) ORDER BY j::text COLLATE "C"),'UTF8')),'hex') FROM (select to_jsonb(x) j from public.kho_hoi_dap x) AS rows) IS DISTINCT FROM (CASE WHEN post THEN '051a3e6ff9fd6eead4874c4c80ee7d83117a464b021a3ffb25a9467c0293447e' ELSE 'c424aa1bfee12f65051034546dca3c04f8c9f74b9cb054776080052109ef297f' END) THEN RAISE EXCEPTION 'D64_STATE_kho_hoi_dap'; END IF;
IF (SELECT encode(sha256(convert_to(string_agg(j::text,chr(10) ORDER BY j::text COLLATE "C"),'UTF8')),'hex') FROM (select to_jsonb(x) j from public.hoi_dap_nguon x) AS rows) IS DISTINCT FROM (CASE WHEN post THEN 'c71fd1543e7199539956cbb9ea61e26f248520bc8767b7c2cd20efcec71517c3' ELSE '8dd11f50b7ec2ab955ba877669c82f87ce975157d0883efd687e4f00cf30be4f' END) THEN RAISE EXCEPTION 'D64_STATE_hoi_dap_nguon'; END IF;
IF (SELECT encode(sha256(convert_to(string_agg(j::text,chr(10) ORDER BY j::text COLLATE "C"),'UTF8')),'hex') FROM (select to_jsonb(x) j from public.bien_the_cau_hoi x) AS rows) IS DISTINCT FROM (CASE WHEN post THEN '0a19c27b388660037118126164182eaf46cc12564f76382dd2504b977cfd1036' ELSE '0a19c27b388660037118126164182eaf46cc12564f76382dd2504b977cfd1036' END) THEN RAISE EXCEPTION 'D64_STATE_bien_the_cau_hoi'; END IF;
IF (SELECT encode(sha256(convert_to(string_agg(j::text,chr(10) ORDER BY j::text COLLATE "C"),'UTF8')),'hex') FROM (select to_jsonb(x) j from public.trich_dan_tin_nhan x where doan_id='0e113717-2b9f-451f-a316-dd115be41d8d') AS rows) IS DISTINCT FROM 'b7b6334c3486dd95401529424a25f41314b75f2728e47f6dac4539b33fff4df1'
 OR EXISTS (SELECT 1 FROM public.trich_dan_tin_nhan WHERE doan_id IN ('22b398e5-d680-53e8-9eee-c7e4715c82f1','05afdf4c-32ca-5718-8040-eb406f5d5098','d0853d7e-adea-5516-8504-570f5e868bf5','518309ee-f3cc-5dba-b499-485fdc10041f','74631700-9d2b-5395-a62d-835abcc27aea','45ca22e7-e560-5407-a7ac-8ebfd8a1cac2','d9cb737b-6b28-529c-81bb-278f4d5dffd9','8c9e9f0a-315a-50b1-92a1-46d8262baa27','09ff25f3-7bc1-55e4-81c4-b04c85414c78','f3391f0d-8e6e-5aab-b776-7956bbc1c8a6','3d5153a9-912d-5b98-9c26-6364fc228602','a660023e-b7f2-5525-be52-f52be9d410f2','966651ad-ba94-5f83-bf9e-99c571d2310e','22041ade-2cbd-5931-ad3c-38fd4a7a43b9','0c2672d5-545e-5608-a352-ac0b916ad5b1','d9687004-f603-50e8-867b-17536bd80be5','b1791b5e-d2c3-5294-8412-98219de41c84','9a4184b7-5603-5347-97ac-b53dc498ebc8','c0f6e351-d25d-5fb1-be89-10728b25e111','98395453-adad-566b-b208-3e1d85ead20e','69bf0f0d-6b1d-5626-8a19-9521bc25c9c9','9b6da75b-b193-565f-b5a9-832204c22388','c0691b5d-1c92-5984-806e-2816771da960','ca754fc4-05f0-5376-b6b7-d00c6ccb0f35','c6d7cef3-50ec-5eb8-bfaf-2b51c6ff43ac','a519d999-32a9-59c2-8265-0349b6841c68','d274037d-476c-5887-8e9d-7f31c664fe4e','058cdd05-5edc-5a5c-8438-4d12ca180345','bd1022d0-d0de-5a20-b5ee-c7fe464f73d1','9cd26866-3454-5581-80e3-a6d4056e79de','9712126d-6d88-5da0-abaa-aaad3a6f8ed7','253bf2cb-aade-5a49-8bc7-90cb9307b95f','970c81ef-cf7a-5667-875e-d90994c4f8a4','b365f97c-2c09-53fb-acc2-394a8cabcf34','339aae99-46cf-500f-a047-1fe48c0b673d','05c1c425-1030-5d92-bdb1-f6145440240c','1c889f6f-7748-5520-9f56-06632f6165cb','2f494783-cdd3-52a5-824e-43c8917e703e','490dc53d-eb0b-533d-b64b-e55d380dca4b','592e454d-4333-5d9f-aa4a-2cef2465790b','9de1da74-9867-5ff4-917e-1dd13c2dd8b8','2abb0f28-9365-5bae-9c40-17ab6c959a69','8e38788d-c769-5b57-9fe4-cb721648cbd4','a239cd98-d98d-5b16-9737-3d691fc30b15','4bf44872-ea80-59b5-b769-81289881b59e','32897a33-9dfc-561c-80cd-a6c539f0e88d','406c6e7e-3b1f-5c6d-a50a-ec62cd3f90ba','90e71513-83cf-5bd9-8f29-18fc275bce60','40fa1c71-13aa-526e-845a-ae3966ea2421','da9657e5-6484-51c9-b2a4-be95e87a0b6f','97e2fac6-4d10-53a5-8f02-6ffc3205acc1','8708768a-eb4e-5467-9885-3bf80890dd89','06612e8e-0929-5c89-b3d2-38c20a04cb76','42a13593-f218-5c34-b116-8d7254f838d6','3a9e71b0-431c-5c1f-9ed8-0770baef368b','4bc8086f-ccaf-59a9-bf79-b6e852617618','82f53743-e9c7-593d-8503-6578b1c307be','189abee0-bc7e-5600-aa73-df99f5f4c868','6088852d-a4ec-5755-9939-3d3ff9ca6801','c9604049-832b-5b76-98f6-00d35b261994','51b88208-3cea-57d4-b64e-be41523ab867','652bf808-0516-59fa-aaea-f2e1117d4dae','72267e5b-807b-58f0-a0ab-c388227b2ad9','93c6693b-238b-57b5-bb46-dfa4de0f928a','86c087ca-2712-5382-8e5a-ed9917749180','061625b4-7979-5478-a28d-c9817d121d68','c85512b6-21a5-52bf-b7aa-cd6084756b63','47d3e317-4065-5514-92a9-3385fc0d5c41','4ff15d03-7967-5874-b6f5-9d5d260753ad','baf697af-fb03-5541-b038-e8d7f0a326ac','c89a9bec-7135-5489-aab8-333325acb03a','d9ac5631-e86b-5c2a-bd04-08f43c673211','8063b6d9-a035-532d-9167-e9903386a3b3','af518d8f-b3ce-5101-b7df-e981933e4d0d','31222b79-5492-5cc3-9368-51b01de05a3f','43123b4a-4ff1-51dc-b23a-2ccf7e10ea62','742edd49-8d10-5dac-8fc9-c740d1347ad9','b7324ec7-c400-5908-97e1-950731e14894','e62a9aeb-711a-5b1c-b5cc-31252428cfd4','54ae689e-daf8-5bc9-8e6a-62fcc6533fa4','13ff1d8d-5954-5a22-9b7f-4d33f5917128','843248fb-5b76-541f-bd30-90b0ed8a8002','2a825843-f7e4-574b-a2e0-21ac935f3b48','c22d1175-47db-5e3a-979a-98a530ea4277','6f84ef7a-5e64-5504-b2e3-a96ad6dcda1b','1a311858-9b13-52a7-9088-660509837e95','d7f8f685-cfa6-5c3c-83bc-fb106a634cbd','2b73aca6-da5f-59c4-9944-50c153a73645','a24ec384-19d5-5ec2-9a29-561e79d09e16','f24c6e6f-b69d-56a6-849c-636c43ba82d2','3b2fc3e1-0c27-56c5-b34d-466b18633119','68b83a21-3d04-5b5d-8d20-7cfc6d2c79b1','e11be2b3-b851-5c73-800a-9a336cf08b6a','94b7b0e2-99eb-5c0d-9672-c2ce0b2319df','48381370-405e-53c0-b7b1-350ce721e860','b306c5a3-9035-5aa9-aad2-9a9ba63e7c59','b7973697-e8bf-5c1b-8b4d-4fc4926be3fa','cb24cde0-5f51-5f39-a8fb-d769ceea70a0','a2d7f30d-0f53-5b1f-8ca2-a26566887154','54c61f75-a656-5ada-8cf2-96a298fbe792')) THEN RAISE EXCEPTION 'D64_HISTORY'; END IF;
END $state$;
ALTER FUNCTION audit_ops.check_d64_state(boolean) OWNER TO utt_audit_owner;
REVOKE ALL ON FUNCTION audit_ops.check_d64_state(boolean) FROM PUBLIC;

CREATE OR REPLACE FUNCTION audit_ops.guard_d64_release() RETURNS trigger
 LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $guard$
DECLARE
 r audit_ops.approved_releases%ROWTYPE;
 is_apply boolean := NEW.operation_code='PHASE2C_D6_4_1545_APPLY';
BEGIN
 IF NEW.operation_code NOT IN ('PHASE2C_D6_4_1545_APPLY','PHASE2C_D6_4_1545_UNDO') THEN RETURN NEW; END IF;
 SELECT * INTO STRICT r FROM audit_ops.approved_releases WHERE approval_id=NEW.approval_id;
 IF TG_WHEN='BEFORE' THEN
    IF session_user <> 'utt_migrator' OR NEW.target_run_id IS NULL OR r.plan_code IS DISTINCT FROM 'PHA2C_D6_4_1545'
       OR r.script_version IS DISTINCT FROM '1.0' OR r.qa8_sha256 IS DISTINCT FROM '44a1f0c4a0b7e8ae524ad67bc0269c09358cc5a20eb8f5399a4371a67df505ee'
       OR r.expires_at_epoch-r.issued_at_epoch NOT BETWEEN 1 AND 1800
       OR r.expected_script_sha256 IS DISTINCT FROM (CASE WHEN is_apply THEN '7748c0861b3873e5e4a708473c5d9037048b4a8414d6786089c3f9b6184e7a4b' ELSE 'b1d19ff26e04c3785f8de99104bf9a7a68c6908a963b07c2943ca5921a9a78de' END)
       OR r.sql_file_size_bytes IS DISTINCT FROM (CASE WHEN is_apply THEN 229244 ELSE 8208 END)
       OR NEW.operation_code IS DISTINCT FROM r.operation_code
       OR NEW.consumed_xid IS DISTINCT FROM pg_current_xact_id()
       THEN RAISE EXCEPTION 'D64_BINDING'; END IF;
    IF NOT is_apply AND (NEW.target_run_id IS DISTINCT FROM r.target_run_id OR NOT EXISTS (
        SELECT 1 FROM audit_ops.audit_runs WHERE run_id=r.target_run_id AND execution_mode='PHASE2C_D6_4_1545_APPLY')
        OR EXISTS (SELECT 1 FROM audit_ops.audit_events WHERE run_id=r.target_run_id AND event_type='UNDO'))
       THEN RAISE EXCEPTION 'D64_UNDO_RUN'; END IF;
    PERFORM audit_ops.check_d64_state(NOT is_apply);
 ELSE
    PERFORM audit_ops.check_d64_state(is_apply);
    IF NOT EXISTS (SELECT 1 FROM audit_ops.audit_events WHERE approval_id=NEW.approval_id AND run_id=NEW.target_run_id AND event_type=CASE WHEN is_apply THEN 'APPLY' ELSE 'UNDO' END)
       THEN RAISE EXCEPTION 'D64_EVENT'; END IF;
 END IF;
 RETURN NEW;
END $guard$;
ALTER FUNCTION audit_ops.guard_d64_release() OWNER TO utt_audit_owner;
REVOKE ALL ON FUNCTION audit_ops.guard_d64_release() FROM PUBLIC;
CREATE OR REPLACE TRIGGER trg_guard_d64_release BEFORE INSERT ON audit_ops.consumed_approvals FOR EACH ROW EXECUTE FUNCTION audit_ops.guard_d64_release();
DROP TRIGGER IF EXISTS trg_commit_d64_release ON audit_ops.consumed_approvals;
CREATE CONSTRAINT TRIGGER trg_commit_d64_release AFTER INSERT ON audit_ops.consumed_approvals DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION audit_ops.guard_d64_release();
CREATE OR REPLACE FUNCTION audit_ops.guard_d5_doc_table_dml()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'audit_ops', 'public', 'pg_temp'
AS $function$
DECLARE
    is_apply boolean;
    v_approval_raw TEXT;
    v_approval_id  UUID;
    v_rel          audit_ops.approved_releases%ROWTYPE;
    v_obj_id       TEXT;
    v_tl_ok        BOOLEAN := FALSE;
    v_pb_ok        BOOLEAN := FALSE;
BEGIN

    SELECT operation_code='PHASE2C_D6_4_1545_APPLY' INTO is_apply FROM audit_ops.consumed_approvals
      WHERE consumed_xid=pg_current_xact_id() AND operation_code IN ('PHASE2C_D6_4_1545_APPLY','PHASE2C_D6_4_1545_UNDO')
        AND approval_id::text=current_setting('utt.approval_id',true);
    IF FOUND THEN
      IF session_user <> 'utt_migrator' THEN RAISE EXCEPTION 'D64_ACTOR'; END IF;
      IF TG_TABLE_NAME='tai_lieu' THEN
        IF TG_OP='UPDATE' THEN IF OLD.ma_tai_lieu='8b7dccf5-5681-4ea7-9f60-f1342eea260a' AND (to_jsonb(NEW)-ARRAY['pham_vi_ap_dung'])=(to_jsonb(OLD)-ARRAY['pham_vi_ap_dung']) THEN RETURN NEW; END IF; END IF;
      END IF;
      IF TG_TABLE_NAME='phien_ban_tai_lieu' THEN
        IF TG_OP='UPDATE' THEN IF OLD.ma_phien_ban='2f3e8047-ea3e-46f8-86ef-998a93d9d1d0' AND (to_jsonb(NEW)-ARRAY['trang_thai_hieu_luc','phien_ban_thay_the_id'])=(to_jsonb(OLD)-ARRAY['trang_thai_hieu_luc','phien_ban_thay_the_id']) THEN RETURN NEW; END IF; END IF;
        IF TG_OP='INSERT' AND is_apply THEN
       IF NEW.ma_phien_ban IN ('7dcf973b-eca1-5e08-98b9-ea82f86e6a13') AND NEW.thoi_gian_tao=transaction_timestamp() THEN RETURN NEW; END IF;
    ELSIF TG_OP='DELETE' AND NOT is_apply THEN
       IF OLD.ma_phien_ban IN ('7dcf973b-eca1-5e08-98b9-ea82f86e6a13') THEN RETURN OLD; END IF;
    END IF;
      END IF;
      IF TG_TABLE_NAME='trang_tai_lieu' THEN
        IF TG_OP='INSERT' AND is_apply THEN
       IF NEW.ma_trang IN ('b144150e-19f9-5f72-a8d9-1de20c92a838','b9be596f-67dc-5f0c-9508-cdca7bf288c2','b6b62451-dcd5-5a8e-9721-1f292c86906a','295af3cc-edd5-569b-983e-b7ca49b85073','48a38188-67fb-5184-878b-00e1435f7c84','b92cc49d-5745-5b61-8225-6e22637e702a','98e4e02b-b80f-508d-83ac-9b53ac8d6ffb','f4c79075-0443-5d77-a552-9ad10712949f','eae4f6f1-834e-5cf7-b667-dd520030e511','d947c269-b086-5296-b66e-452cffa371cc','ed6b7ed4-1dd1-5e17-a7ae-e990a2a8ffb7','3eb0a35e-6c29-5932-9788-a0092505040a','390c5941-3981-539d-8c62-df5dc036dfb7','729f77ba-bd77-5a7c-8254-1e514e60e61a','3f83a44e-93b9-51fd-8d36-485ec5636645','cae04987-c157-5fda-aff0-7fee143f46e6','1271bc1e-4674-5b1d-80b1-68be0fbcb85c','f8935356-6f02-5a8a-83ce-b24ad7158c64','0397f19a-63d5-5255-9bc2-d41d08a07a0c','bea75016-0b6b-5549-b24e-756a5337463a','ace6ab65-704d-54ba-ad1e-e60273c605d3','4c12d3d5-0405-557c-9bd5-ae6edd4ead73','13e95e63-6984-5f5e-a7f5-29427b56c406','869dcbb3-28db-56cb-92ab-062d3fc06ddc','76197cbf-70bb-56d4-9960-eba7ca015bd5','18c9d146-e943-51c2-a204-aef45e7ebef8','86b8985a-fca5-5236-ba07-8007daa0cffc','79e2457e-a14e-5680-839f-98396795fdcc','3b075774-7431-5700-8348-4547d698dab1','cc2a6af1-bfff-570e-9cc6-8b8a3b12b580','53aef8fe-5c25-5cb8-a716-e72c0a9980e5','000f3cc8-9bad-506a-ba75-271f06edb588','0a55ff6e-0189-5dd5-872c-6f4a99b417a5','2bf26f34-fcc8-5c6b-ae33-891e50f69429','9ef0d3c1-3f94-5e6e-80f4-3667076d606a','27cf6a73-b883-518f-a61d-ca41f616c135','256cc295-a3e0-5907-96bd-495c701f51c0') THEN RETURN NEW; END IF;
    ELSIF TG_OP='DELETE' AND NOT is_apply THEN
       IF OLD.ma_trang IN ('b144150e-19f9-5f72-a8d9-1de20c92a838','b9be596f-67dc-5f0c-9508-cdca7bf288c2','b6b62451-dcd5-5a8e-9721-1f292c86906a','295af3cc-edd5-569b-983e-b7ca49b85073','48a38188-67fb-5184-878b-00e1435f7c84','b92cc49d-5745-5b61-8225-6e22637e702a','98e4e02b-b80f-508d-83ac-9b53ac8d6ffb','f4c79075-0443-5d77-a552-9ad10712949f','eae4f6f1-834e-5cf7-b667-dd520030e511','d947c269-b086-5296-b66e-452cffa371cc','ed6b7ed4-1dd1-5e17-a7ae-e990a2a8ffb7','3eb0a35e-6c29-5932-9788-a0092505040a','390c5941-3981-539d-8c62-df5dc036dfb7','729f77ba-bd77-5a7c-8254-1e514e60e61a','3f83a44e-93b9-51fd-8d36-485ec5636645','cae04987-c157-5fda-aff0-7fee143f46e6','1271bc1e-4674-5b1d-80b1-68be0fbcb85c','f8935356-6f02-5a8a-83ce-b24ad7158c64','0397f19a-63d5-5255-9bc2-d41d08a07a0c','bea75016-0b6b-5549-b24e-756a5337463a','ace6ab65-704d-54ba-ad1e-e60273c605d3','4c12d3d5-0405-557c-9bd5-ae6edd4ead73','13e95e63-6984-5f5e-a7f5-29427b56c406','869dcbb3-28db-56cb-92ab-062d3fc06ddc','76197cbf-70bb-56d4-9960-eba7ca015bd5','18c9d146-e943-51c2-a204-aef45e7ebef8','86b8985a-fca5-5236-ba07-8007daa0cffc','79e2457e-a14e-5680-839f-98396795fdcc','3b075774-7431-5700-8348-4547d698dab1','cc2a6af1-bfff-570e-9cc6-8b8a3b12b580','53aef8fe-5c25-5cb8-a716-e72c0a9980e5','000f3cc8-9bad-506a-ba75-271f06edb588','0a55ff6e-0189-5dd5-872c-6f4a99b417a5','2bf26f34-fcc8-5c6b-ae33-891e50f69429','9ef0d3c1-3f94-5e6e-80f4-3667076d606a','27cf6a73-b883-518f-a61d-ca41f616c135','256cc295-a3e0-5907-96bd-495c701f51c0') THEN RETURN OLD; END IF;
    END IF;
      END IF;
      IF TG_TABLE_NAME='doan_tai_lieu' THEN
        IF TG_OP='INSERT' AND is_apply THEN
       IF NEW.ma_doan IN ('22b398e5-d680-53e8-9eee-c7e4715c82f1','05afdf4c-32ca-5718-8040-eb406f5d5098','d0853d7e-adea-5516-8504-570f5e868bf5','518309ee-f3cc-5dba-b499-485fdc10041f','74631700-9d2b-5395-a62d-835abcc27aea','45ca22e7-e560-5407-a7ac-8ebfd8a1cac2','d9cb737b-6b28-529c-81bb-278f4d5dffd9','8c9e9f0a-315a-50b1-92a1-46d8262baa27','09ff25f3-7bc1-55e4-81c4-b04c85414c78','f3391f0d-8e6e-5aab-b776-7956bbc1c8a6','3d5153a9-912d-5b98-9c26-6364fc228602','a660023e-b7f2-5525-be52-f52be9d410f2','966651ad-ba94-5f83-bf9e-99c571d2310e','22041ade-2cbd-5931-ad3c-38fd4a7a43b9','0c2672d5-545e-5608-a352-ac0b916ad5b1','d9687004-f603-50e8-867b-17536bd80be5','b1791b5e-d2c3-5294-8412-98219de41c84','9a4184b7-5603-5347-97ac-b53dc498ebc8','c0f6e351-d25d-5fb1-be89-10728b25e111','98395453-adad-566b-b208-3e1d85ead20e','69bf0f0d-6b1d-5626-8a19-9521bc25c9c9','9b6da75b-b193-565f-b5a9-832204c22388','c0691b5d-1c92-5984-806e-2816771da960','ca754fc4-05f0-5376-b6b7-d00c6ccb0f35','c6d7cef3-50ec-5eb8-bfaf-2b51c6ff43ac','a519d999-32a9-59c2-8265-0349b6841c68','d274037d-476c-5887-8e9d-7f31c664fe4e','058cdd05-5edc-5a5c-8438-4d12ca180345','bd1022d0-d0de-5a20-b5ee-c7fe464f73d1','9cd26866-3454-5581-80e3-a6d4056e79de','9712126d-6d88-5da0-abaa-aaad3a6f8ed7','253bf2cb-aade-5a49-8bc7-90cb9307b95f','970c81ef-cf7a-5667-875e-d90994c4f8a4','b365f97c-2c09-53fb-acc2-394a8cabcf34','339aae99-46cf-500f-a047-1fe48c0b673d','05c1c425-1030-5d92-bdb1-f6145440240c','1c889f6f-7748-5520-9f56-06632f6165cb','2f494783-cdd3-52a5-824e-43c8917e703e','490dc53d-eb0b-533d-b64b-e55d380dca4b','592e454d-4333-5d9f-aa4a-2cef2465790b','9de1da74-9867-5ff4-917e-1dd13c2dd8b8','2abb0f28-9365-5bae-9c40-17ab6c959a69','8e38788d-c769-5b57-9fe4-cb721648cbd4','a239cd98-d98d-5b16-9737-3d691fc30b15','4bf44872-ea80-59b5-b769-81289881b59e','32897a33-9dfc-561c-80cd-a6c539f0e88d','406c6e7e-3b1f-5c6d-a50a-ec62cd3f90ba','90e71513-83cf-5bd9-8f29-18fc275bce60','40fa1c71-13aa-526e-845a-ae3966ea2421','da9657e5-6484-51c9-b2a4-be95e87a0b6f','97e2fac6-4d10-53a5-8f02-6ffc3205acc1','8708768a-eb4e-5467-9885-3bf80890dd89','06612e8e-0929-5c89-b3d2-38c20a04cb76','42a13593-f218-5c34-b116-8d7254f838d6','3a9e71b0-431c-5c1f-9ed8-0770baef368b','4bc8086f-ccaf-59a9-bf79-b6e852617618','82f53743-e9c7-593d-8503-6578b1c307be','189abee0-bc7e-5600-aa73-df99f5f4c868','6088852d-a4ec-5755-9939-3d3ff9ca6801','c9604049-832b-5b76-98f6-00d35b261994','51b88208-3cea-57d4-b64e-be41523ab867','652bf808-0516-59fa-aaea-f2e1117d4dae','72267e5b-807b-58f0-a0ab-c388227b2ad9','93c6693b-238b-57b5-bb46-dfa4de0f928a','86c087ca-2712-5382-8e5a-ed9917749180','061625b4-7979-5478-a28d-c9817d121d68','c85512b6-21a5-52bf-b7aa-cd6084756b63','47d3e317-4065-5514-92a9-3385fc0d5c41','4ff15d03-7967-5874-b6f5-9d5d260753ad','baf697af-fb03-5541-b038-e8d7f0a326ac','c89a9bec-7135-5489-aab8-333325acb03a','d9ac5631-e86b-5c2a-bd04-08f43c673211','8063b6d9-a035-532d-9167-e9903386a3b3','af518d8f-b3ce-5101-b7df-e981933e4d0d','31222b79-5492-5cc3-9368-51b01de05a3f','43123b4a-4ff1-51dc-b23a-2ccf7e10ea62','742edd49-8d10-5dac-8fc9-c740d1347ad9','b7324ec7-c400-5908-97e1-950731e14894','e62a9aeb-711a-5b1c-b5cc-31252428cfd4','54ae689e-daf8-5bc9-8e6a-62fcc6533fa4','13ff1d8d-5954-5a22-9b7f-4d33f5917128','843248fb-5b76-541f-bd30-90b0ed8a8002','2a825843-f7e4-574b-a2e0-21ac935f3b48','c22d1175-47db-5e3a-979a-98a530ea4277','6f84ef7a-5e64-5504-b2e3-a96ad6dcda1b','1a311858-9b13-52a7-9088-660509837e95','d7f8f685-cfa6-5c3c-83bc-fb106a634cbd','2b73aca6-da5f-59c4-9944-50c153a73645','a24ec384-19d5-5ec2-9a29-561e79d09e16','f24c6e6f-b69d-56a6-849c-636c43ba82d2','3b2fc3e1-0c27-56c5-b34d-466b18633119','68b83a21-3d04-5b5d-8d20-7cfc6d2c79b1','e11be2b3-b851-5c73-800a-9a336cf08b6a','94b7b0e2-99eb-5c0d-9672-c2ce0b2319df','48381370-405e-53c0-b7b1-350ce721e860','b306c5a3-9035-5aa9-aad2-9a9ba63e7c59','b7973697-e8bf-5c1b-8b4d-4fc4926be3fa','cb24cde0-5f51-5f39-a8fb-d769ceea70a0','a2d7f30d-0f53-5b1f-8ca2-a26566887154','54c61f75-a656-5ada-8cf2-96a298fbe792') AND NEW.thoi_gian_tao=transaction_timestamp() THEN RETURN NEW; END IF;
    ELSIF TG_OP='DELETE' AND NOT is_apply THEN
       IF OLD.ma_doan IN ('22b398e5-d680-53e8-9eee-c7e4715c82f1','05afdf4c-32ca-5718-8040-eb406f5d5098','d0853d7e-adea-5516-8504-570f5e868bf5','518309ee-f3cc-5dba-b499-485fdc10041f','74631700-9d2b-5395-a62d-835abcc27aea','45ca22e7-e560-5407-a7ac-8ebfd8a1cac2','d9cb737b-6b28-529c-81bb-278f4d5dffd9','8c9e9f0a-315a-50b1-92a1-46d8262baa27','09ff25f3-7bc1-55e4-81c4-b04c85414c78','f3391f0d-8e6e-5aab-b776-7956bbc1c8a6','3d5153a9-912d-5b98-9c26-6364fc228602','a660023e-b7f2-5525-be52-f52be9d410f2','966651ad-ba94-5f83-bf9e-99c571d2310e','22041ade-2cbd-5931-ad3c-38fd4a7a43b9','0c2672d5-545e-5608-a352-ac0b916ad5b1','d9687004-f603-50e8-867b-17536bd80be5','b1791b5e-d2c3-5294-8412-98219de41c84','9a4184b7-5603-5347-97ac-b53dc498ebc8','c0f6e351-d25d-5fb1-be89-10728b25e111','98395453-adad-566b-b208-3e1d85ead20e','69bf0f0d-6b1d-5626-8a19-9521bc25c9c9','9b6da75b-b193-565f-b5a9-832204c22388','c0691b5d-1c92-5984-806e-2816771da960','ca754fc4-05f0-5376-b6b7-d00c6ccb0f35','c6d7cef3-50ec-5eb8-bfaf-2b51c6ff43ac','a519d999-32a9-59c2-8265-0349b6841c68','d274037d-476c-5887-8e9d-7f31c664fe4e','058cdd05-5edc-5a5c-8438-4d12ca180345','bd1022d0-d0de-5a20-b5ee-c7fe464f73d1','9cd26866-3454-5581-80e3-a6d4056e79de','9712126d-6d88-5da0-abaa-aaad3a6f8ed7','253bf2cb-aade-5a49-8bc7-90cb9307b95f','970c81ef-cf7a-5667-875e-d90994c4f8a4','b365f97c-2c09-53fb-acc2-394a8cabcf34','339aae99-46cf-500f-a047-1fe48c0b673d','05c1c425-1030-5d92-bdb1-f6145440240c','1c889f6f-7748-5520-9f56-06632f6165cb','2f494783-cdd3-52a5-824e-43c8917e703e','490dc53d-eb0b-533d-b64b-e55d380dca4b','592e454d-4333-5d9f-aa4a-2cef2465790b','9de1da74-9867-5ff4-917e-1dd13c2dd8b8','2abb0f28-9365-5bae-9c40-17ab6c959a69','8e38788d-c769-5b57-9fe4-cb721648cbd4','a239cd98-d98d-5b16-9737-3d691fc30b15','4bf44872-ea80-59b5-b769-81289881b59e','32897a33-9dfc-561c-80cd-a6c539f0e88d','406c6e7e-3b1f-5c6d-a50a-ec62cd3f90ba','90e71513-83cf-5bd9-8f29-18fc275bce60','40fa1c71-13aa-526e-845a-ae3966ea2421','da9657e5-6484-51c9-b2a4-be95e87a0b6f','97e2fac6-4d10-53a5-8f02-6ffc3205acc1','8708768a-eb4e-5467-9885-3bf80890dd89','06612e8e-0929-5c89-b3d2-38c20a04cb76','42a13593-f218-5c34-b116-8d7254f838d6','3a9e71b0-431c-5c1f-9ed8-0770baef368b','4bc8086f-ccaf-59a9-bf79-b6e852617618','82f53743-e9c7-593d-8503-6578b1c307be','189abee0-bc7e-5600-aa73-df99f5f4c868','6088852d-a4ec-5755-9939-3d3ff9ca6801','c9604049-832b-5b76-98f6-00d35b261994','51b88208-3cea-57d4-b64e-be41523ab867','652bf808-0516-59fa-aaea-f2e1117d4dae','72267e5b-807b-58f0-a0ab-c388227b2ad9','93c6693b-238b-57b5-bb46-dfa4de0f928a','86c087ca-2712-5382-8e5a-ed9917749180','061625b4-7979-5478-a28d-c9817d121d68','c85512b6-21a5-52bf-b7aa-cd6084756b63','47d3e317-4065-5514-92a9-3385fc0d5c41','4ff15d03-7967-5874-b6f5-9d5d260753ad','baf697af-fb03-5541-b038-e8d7f0a326ac','c89a9bec-7135-5489-aab8-333325acb03a','d9ac5631-e86b-5c2a-bd04-08f43c673211','8063b6d9-a035-532d-9167-e9903386a3b3','af518d8f-b3ce-5101-b7df-e981933e4d0d','31222b79-5492-5cc3-9368-51b01de05a3f','43123b4a-4ff1-51dc-b23a-2ccf7e10ea62','742edd49-8d10-5dac-8fc9-c740d1347ad9','b7324ec7-c400-5908-97e1-950731e14894','e62a9aeb-711a-5b1c-b5cc-31252428cfd4','54ae689e-daf8-5bc9-8e6a-62fcc6533fa4','13ff1d8d-5954-5a22-9b7f-4d33f5917128','843248fb-5b76-541f-bd30-90b0ed8a8002','2a825843-f7e4-574b-a2e0-21ac935f3b48','c22d1175-47db-5e3a-979a-98a530ea4277','6f84ef7a-5e64-5504-b2e3-a96ad6dcda1b','1a311858-9b13-52a7-9088-660509837e95','d7f8f685-cfa6-5c3c-83bc-fb106a634cbd','2b73aca6-da5f-59c4-9944-50c153a73645','a24ec384-19d5-5ec2-9a29-561e79d09e16','f24c6e6f-b69d-56a6-849c-636c43ba82d2','3b2fc3e1-0c27-56c5-b34d-466b18633119','68b83a21-3d04-5b5d-8d20-7cfc6d2c79b1','e11be2b3-b851-5c73-800a-9a336cf08b6a','94b7b0e2-99eb-5c0d-9672-c2ce0b2319df','48381370-405e-53c0-b7b1-350ce721e860','b306c5a3-9035-5aa9-aad2-9a9ba63e7c59','b7973697-e8bf-5c1b-8b4d-4fc4926be3fa','cb24cde0-5f51-5f39-a8fb-d769ceea70a0','a2d7f30d-0f53-5b1f-8ca2-a26566887154','54c61f75-a656-5ada-8cf2-96a298fbe792') THEN RETURN OLD; END IF;
    END IF;
      END IF;
      RAISE EXCEPTION 'D64_ROW: % %',TG_TABLE_NAME,TG_OP;
    END IF;
    IF TG_OP = 'UPDATE' THEN
        RAISE EXCEPTION 'ABORT_D5_FORBIDDEN_DOC_OP: % on public.% is forbidden!', TG_OP, TG_TABLE_NAME;
    END IF;

    v_approval_raw := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '');
    IF v_approval_raw IS NULL THEN
        RAISE EXCEPTION 'ABORT_D5_UNAPPROVED_DOC_DML: Direct % on public.% outside release forbidden!', TG_OP, TG_TABLE_NAME;
    END IF;
    v_approval_id := v_approval_raw::uuid;

    SELECT * INTO v_rel FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'ABORT_D5_UNKNOWN_APPROVAL_ID_DOC: %', v_approval_id;
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_APPLY' THEN
            IF TG_TABLE_NAME = 'tai_lieu' THEN
                v_tl_ok := (NEW.ma_tai_lieu = 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid AND NEW.so_hieu = '6868/QĐ-ĐHCNGTVT')
                        OR (NEW.ma_tai_lieu = 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid AND NEW.so_hieu = '6500/QĐ-ĐHCNGTVT');
                IF NOT v_tl_ok THEN RAISE EXCEPTION 'ABORT_D6_3_INVALID_TAI_LIEU: %', NEW.ma_tai_lieu; END IF;
            ELSIF TG_TABLE_NAME = 'phien_ban_tai_lieu' THEN
                v_pb_ok := (NEW.ma_phien_ban = 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid AND NEW.tai_lieu_id = 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid)
                        OR (NEW.ma_phien_ban = '4281d763-6817-5907-893b-a6e3608b9144'::uuid AND NEW.tai_lieu_id = 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid);
                IF NOT v_pb_ok THEN RAISE EXCEPTION 'ABORT_D6_3_INVALID_PHIEN_BAN: %', NEW.ma_phien_ban; END IF;
            ELSIF TG_TABLE_NAME IN ('trang_tai_lieu', 'doan_tai_lieu') THEN
                IF NEW.phien_ban_id NOT IN ('e9631005-8585-58a6-80c0-775ff9d69efc'::uuid, '4281d763-6817-5907-893b-a6e3608b9144'::uuid) THEN
                    RAISE EXCEPTION 'ABORT_D6_3_INVALID_DOC_CHILD_PB: %', NEW.phien_ban_id;
                END IF;
            ELSIF TG_TABLE_NAME IN ('tai_lieu_chu_de', 'tai_lieu_doi_tuong') THEN
                IF NEW.ma_tai_lieu NOT IN ('d562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid, 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid) THEN
                    RAISE EXCEPTION 'ABORT_D6_3_INVALID_TAXONOMY: %', NEW.ma_tai_lieu;
                END IF;
            END IF;
            RETURN NEW;
        ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
            IF TG_TABLE_NAME IN ('tai_lieu', 'tai_lieu_chu_de', 'tai_lieu_doi_tuong') THEN
                IF NEW.ma_tai_lieu NOT IN ('1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid) THEN
                    RAISE EXCEPTION 'ABORT_D5D3_INVALID_DOC_TL: %', NEW.ma_tai_lieu;
                END IF;
            ELSIF TG_TABLE_NAME = 'phien_ban_tai_lieu' THEN
                IF NEW.tai_lieu_id NOT IN ('1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid) THEN
                    RAISE EXCEPTION 'ABORT_D5D3_INVALID_DOC_PB: %', NEW.ma_phien_ban;
                END IF;
            ELSIF TG_TABLE_NAME IN ('trang_tai_lieu', 'doan_tai_lieu') THEN
                IF NEW.phien_ban_id NOT IN ('8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid) THEN
                    RAISE EXCEPTION 'ABORT_D5D3_INVALID_DOC_CHILD: %', NEW.phien_ban_id;
                END IF;
            END IF;
            RETURN NEW;
        ELSIF v_rel.operation_code = 'PHASE2C_D5_4030_APPLY' THEN
            RETURN NEW;
        ELSE
            RAISE EXCEPTION 'ABORT_D5_WRONG_OP_DOC_INSERT: op=% on %!', v_rel.operation_code, TG_TABLE_NAME;
        END IF;
    ELSIF TG_OP = 'DELETE' THEN
        IF v_rel.operation_code NOT IN ('PHASE2C_D6_3_6868_6500_UNDO', 'PHASE2C_D5D3_2754_238_UNDO', 'PHASE2C_D5_4030_UNDO') THEN
            RAISE EXCEPTION 'ABORT_D5_WRONG_OP_DOC_DELETE: op=% on %!', v_rel.operation_code, TG_TABLE_NAME;
        END IF;
        IF TG_TABLE_NAME = 'tai_lieu' THEN v_obj_id := OLD.ma_tai_lieu::text;
        ELSIF TG_TABLE_NAME = 'phien_ban_tai_lieu' THEN v_obj_id := OLD.ma_phien_ban::text;
        ELSIF TG_TABLE_NAME = 'trang_tai_lieu' THEN v_obj_id := OLD.ma_trang::text;
        ELSIF TG_TABLE_NAME = 'doan_tai_lieu' THEN v_obj_id := OLD.ma_doan::text;
        ELSIF TG_TABLE_NAME = 'tai_lieu_chu_de' THEN v_obj_id := OLD.ma_tai_lieu::text || ':' || OLD.ma_chu_de::text;
        ELSIF TG_TABLE_NAME = 'tai_lieu_doi_tuong' THEN v_obj_id := OLD.ma_tai_lieu::text || ':' || OLD.ma_doi_tuong::text;
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM audit_ops.audit_d5_created_doc_objects o
             WHERE o.run_id = v_rel.target_run_id AND o.object_table = TG_TABLE_NAME AND o.object_id = v_obj_id
        ) THEN
            RAISE EXCEPTION 'ABORT_D5_PROTECTED_DOC_DELETE: %.% not created by run %!', TG_TABLE_NAME, v_obj_id, v_rel.target_run_id;
        END IF;
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$function$
;
CREATE OR REPLACE FUNCTION audit_ops.guard_tep_tai_lieu_dml()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'audit_ops', 'public', 'pg_temp'
AS $function$
DECLARE
    is_apply boolean;
    v_approval_raw TEXT;
    v_approval_id  UUID;
    v_rel          audit_ops.approved_releases%ROWTYPE;
BEGIN

    SELECT operation_code='PHASE2C_D6_4_1545_APPLY' INTO is_apply FROM audit_ops.consumed_approvals
      WHERE consumed_xid=pg_current_xact_id() AND operation_code IN ('PHASE2C_D6_4_1545_APPLY','PHASE2C_D6_4_1545_UNDO')
        AND approval_id::text=current_setting('utt.approval_id',true);
    IF FOUND THEN
      IF session_user <> 'utt_migrator' THEN RAISE EXCEPTION 'D64_ACTOR'; END IF;
      IF TG_TABLE_NAME='tep_tai_lieu' THEN
        IF TG_OP='INSERT' AND is_apply THEN
       IF NEW.ma_tep IN ('68f4f8d2-4db9-5b75-b51f-5fa3a03217e8') AND NEW.thoi_gian_tai_len=transaction_timestamp() THEN RETURN NEW; END IF;
    ELSIF TG_OP='DELETE' AND NOT is_apply THEN
       IF OLD.ma_tep IN ('68f4f8d2-4db9-5b75-b51f-5fa3a03217e8') THEN RETURN OLD; END IF;
    END IF;
      END IF;
      RAISE EXCEPTION 'D64_ROW: % %',TG_TABLE_NAME,TG_OP;
    END IF;
    IF TG_OP = 'UPDATE' THEN
        RAISE EXCEPTION 'ABORT_FORBIDDEN_TEP_UPDATE: UPDATE on public.tep_tai_lieu is forbidden!';
    END IF;

    v_approval_raw := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '');
    IF v_approval_raw IS NULL THEN
        RAISE EXCEPTION 'ABORT_UNAPPROVED_TEP_DML: Direct % on public.tep_tai_lieu outside signed release is forbidden!', TG_OP;
    END IF;
    v_approval_id := v_approval_raw::uuid;

    SELECT * INTO v_rel FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'ABORT_UNKNOWN_APPROVAL_ID_FOR_TEP: %', v_approval_id;
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_APPLY' THEN
            IF (NEW.ma_tep = '3f8a7901-8b09-56e2-8131-59b6c852bed8'::uuid
                AND NEW.phien_ban_id = 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid
                AND NEW.duong_dan_luu = 'du_lieu/QUYET_DINH_6868_QD_DHCNGTVT.pdf'
                AND NEW.kich_thuoc_bytes = 1392112
                AND NEW.ma_bam_sha256 = '95210c27be75be39c5c1f0144f48bd3d5b23580148e0bfeb53ec1e7a8f1ec56d')
               OR (NEW.ma_tep = 'f32741e8-0a7a-5860-ab51-5eafe86fddd1'::uuid
                AND NEW.phien_ban_id = '4281d763-6817-5907-893b-a6e3608b9144'::uuid
                AND NEW.duong_dan_luu = 'du_lieu/QUYET_DINH_6500_QD_DHCNGTVT.pdf'
                AND NEW.kich_thuoc_bytes = 1505602
                AND NEW.ma_bam_sha256 = '9342386d7471b3426362d5d54111ce48520698385a0705df4531756c2e5b0973') THEN
                RETURN NEW;
            END IF;
            RAISE EXCEPTION 'ABORT_D6_3_INVALID_TEP_INSERT: %', NEW.ma_tep;
        ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
            IF (NEW.phien_ban_id = '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid AND NEW.ma_bam_sha256 = '52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de')
               OR (NEW.phien_ban_id = '79113b3f-0193-5680-998f-343ae8af22c3'::uuid AND NEW.ma_bam_sha256 = 'b9bb871fa524482a1f61d48ba953c0ae5f776326df34292298cf7ce0d2bf5c46') THEN
                RETURN NEW;
            END IF;
            RAISE EXCEPTION 'ABORT_D5D3_INVALID_TEP_INSERT: %', NEW.ma_tep;
        ELSIF v_rel.operation_code = 'PHASE2C_D5_4030_APPLY' THEN
            RETURN NEW;
        ELSIF v_rel.operation_code = 'PHASE2C_REGISTER_1710_PDF' THEN
            RETURN NEW;
        ELSE
            RAISE EXCEPTION 'ABORT_WRONG_OP_TEP_INSERT: %', v_rel.operation_code;
        END IF;
    ELSIF TG_OP = 'DELETE' THEN
        IF v_rel.operation_code NOT IN ('PHASE2C_D6_3_6868_6500_UNDO', 'PHASE2C_D5D3_2754_238_UNDO', 'PHASE2C_D5_4030_UNDO', 'PHASE2C_UNDO_1710_PDF') THEN
            RAISE EXCEPTION 'ABORT_WRONG_OP_TEP_DELETE: %', v_rel.operation_code;
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM audit_ops.audit_created_files f
             WHERE f.run_id = v_rel.target_run_id AND f.ma_tep = OLD.ma_tep
        ) THEN
            RAISE EXCEPTION 'ABORT_PROTECTED_TEP_DELETE: %', OLD.ma_tep;
        END IF;
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$function$
;
CREATE OR REPLACE FUNCTION audit_ops.guard_kho_hoi_dap_p2_dml()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'audit_ops', 'public', 'pg_temp'
AS $function$
DECLARE
    is_apply boolean;
    v_approval_raw TEXT;
    v_approval_id  UUID;
    v_rel          audit_ops.approved_releases%ROWTYPE;
    v_target_5     CONSTANT UUID[] := ARRAY[
        'da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid,
        '4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid,
        'df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid,
        '56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid,
        'cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid
    ];
    v_target_6     CONSTANT UUID[] := ARRAY[
        'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid,
        'da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid,
        '4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid,
        'df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid,
        '56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid,
        'cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid
    ];
    v_target_b2    CONSTANT UUID[] := ARRAY[
        '6e15d902-a949-4541-bfd8-6ed22c1e522d'::uuid,
        '7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0'::uuid,
        'a4b694c8-56a9-40b8-a026-7187eaa4d08f'::uuid
    ];
    v_target_4     CONSTANT UUID[] := ARRAY[
        '0075b5f1-8805-4135-bf91-a815185d060f'::uuid,
        '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid,
        '3a260751-0691-4ad7-ac56-071326596a3c'::uuid,
        'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid
    ];
    v_target_d6_3  CONSTANT UUID[] := ARRAY[
        '91c5966c-d103-4389-9cf4-996017987b56'::uuid,
        'a0792008-2b51-4ae5-a255-065cfc686402'::uuid,
        'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid
    ];
BEGIN

    SELECT operation_code='PHASE2C_D6_4_1545_APPLY' INTO is_apply FROM audit_ops.consumed_approvals
      WHERE consumed_xid=pg_current_xact_id() AND operation_code IN ('PHASE2C_D6_4_1545_APPLY','PHASE2C_D6_4_1545_UNDO')
        AND approval_id::text=current_setting('utt.approval_id',true);
    IF FOUND THEN
      IF session_user <> 'utt_migrator' THEN RAISE EXCEPTION 'D64_ACTOR'; END IF;
      IF TG_TABLE_NAME='kho_hoi_dap' THEN
        IF TG_OP='UPDATE' THEN IF OLD.ma_qa='be49ddae-1f5d-41cf-a817-ecaf1f50b302' AND (to_jsonb(NEW)-ARRAY['cau_tra_loi','dieu_khoan','so_trang'])=(to_jsonb(OLD)-ARRAY['cau_tra_loi','dieu_khoan','so_trang']) THEN RETURN NEW; END IF; END IF;
      END IF;
      RAISE EXCEPTION 'D64_ROW: % %',TG_TABLE_NAME,TG_OP;
    END IF;
    IF TG_OP IN ('INSERT', 'DELETE') THEN
        RAISE EXCEPTION 'ABORT_P2_FORBIDDEN_QA_OP: % on public.kho_hoi_dap is forbidden!', TG_OP;
    END IF;

    v_approval_raw := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '');
    IF v_approval_raw IS NULL THEN
        RAISE EXCEPTION 'ABORT_P2_UNAPPROVED_QA_UPDATE: Direct UPDATE on public.kho_hoi_dap outside signed release is forbidden!';
    END IF;
    v_approval_id := v_approval_raw::uuid;

    SELECT * INTO v_rel FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'ABORT_P2_UNKNOWN_APPROVAL_ID: %', v_approval_id;
    END IF;

    IF v_rel.operation_code IN ('PHASE2C_D6_3_6868_6500_APPLY', 'PHASE2C_D6_3_6868_6500_UNDO') THEN
        IF NOT (OLD.ma_qa = ANY(v_target_d6_3)) THEN
            RAISE EXCEPTION 'ABORT_D6_3_OUT_OF_SCOPE_QA: %', OLD.ma_qa;
        END IF;
        IF NEW.ma_qa <> OLD.ma_qa OR NEW.cau_hoi IS DISTINCT FROM OLD.cau_hoi
           OR NEW.url_nguon IS DISTINCT FROM OLD.url_nguon
           OR NEW.trang_thai_xac_minh IS DISTINCT FROM OLD.trang_thai_xac_minh
           OR NEW.pham_vi_truy_cap IS DISTINCT FROM OLD.pham_vi_truy_cap
           OR NEW.la_thu_nghiem IS DISTINCT FROM OLD.la_thu_nghiem
           OR NEW.thoi_gian_tao IS DISTINCT FROM OLD.thoi_gian_tao THEN
            RAISE EXCEPTION 'ABORT_D6_3_IMMUTABLE_QA_COLUMN: Only cau_tra_loi/dieu_khoan/so_trang/trang_thai_hieu_luc/thoi_gian_cap_nhat allowed for %!', OLD.ma_qa;
        END IF;
        IF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_APPLY' THEN
            IF OLD.ma_qa = 'a0792008-2b51-4ae5-a255-065cfc686402'::uuid THEN
                IF OLD.trang_thai_hieu_luc <> 'CON_HIEU_LUC' OR NEW.trang_thai_hieu_luc <> 'CHO_RA_SOAT'
                   OR NEW.cau_tra_loi IS DISTINCT FROM OLD.cau_tra_loi THEN
                    RAISE EXCEPTION 'ABORT_D6_3_PT_STATUS_ONLY: %', OLD.ma_qa;
                END IF;
            ELSE
                IF OLD.trang_thai_hieu_luc <> 'CON_HIEU_LUC' OR NEW.trang_thai_hieu_luc <> 'CON_HIEU_LUC' THEN
                    RAISE EXCEPTION 'ABORT_D6_3_QA_STATUS_DRIFT: %', OLD.ma_qa;
                END IF;
            END IF;
        END IF;
        RETURN NEW;
    END IF;

    IF v_rel.operation_code IN ('PHASE2C_D5D3_2754_238_APPLY', 'PHASE2C_D5D3_2754_238_UNDO') THEN
        IF NOT (OLD.ma_qa = ANY(v_target_4)) THEN
            RAISE EXCEPTION 'ABORT_D5D3_OUT_OF_SCOPE_QA: %', OLD.ma_qa;
        END IF;
        IF NEW.ma_qa <> OLD.ma_qa OR NEW.cau_hoi IS DISTINCT FROM OLD.cau_hoi
           OR NEW.url_nguon IS DISTINCT FROM OLD.url_nguon
           OR NEW.trang_thai_xac_minh IS DISTINCT FROM OLD.trang_thai_xac_minh
           OR NEW.trang_thai_hieu_luc IS DISTINCT FROM OLD.trang_thai_hieu_luc
           OR NEW.pham_vi_truy_cap IS DISTINCT FROM OLD.pham_vi_truy_cap
           OR NEW.la_thu_nghiem IS DISTINCT FROM OLD.la_thu_nghiem
           OR NEW.thoi_gian_tao IS DISTINCT FROM OLD.thoi_gian_tao THEN
            RAISE EXCEPTION 'ABORT_D5D3_IMMUTABLE_QA_COLUMN: %', OLD.ma_qa;
        END IF;
        RETURN NEW;
    END IF;

    IF v_rel.operation_code IN ('PHASE2C_D5D2_B2_APPLY', 'PHASE2C_D5D2_B2_UNDO') THEN
        IF NOT (OLD.ma_qa = ANY(v_target_b2)) THEN
            RAISE EXCEPTION 'ABORT_D5D2_OUT_OF_SCOPE_QA: %', OLD.ma_qa;
        END IF;
        IF NEW.ma_qa <> OLD.ma_qa OR NEW.cau_hoi IS DISTINCT FROM OLD.cau_hoi
           OR NEW.cau_tra_loi IS DISTINCT FROM OLD.cau_tra_loi
           OR NEW.dieu_khoan IS DISTINCT FROM OLD.dieu_khoan
           OR NEW.so_trang IS DISTINCT FROM OLD.so_trang
           OR NEW.url_nguon IS DISTINCT FROM OLD.url_nguon
           OR NEW.trang_thai_xac_minh IS DISTINCT FROM OLD.trang_thai_xac_minh
           OR NEW.pham_vi_truy_cap IS DISTINCT FROM OLD.pham_vi_truy_cap
           OR NEW.la_thu_nghiem IS DISTINCT FROM OLD.la_thu_nghiem
           OR NEW.thoi_gian_tao IS DISTINCT FROM OLD.thoi_gian_tao THEN
            RAISE EXCEPTION 'ABORT_D5D2_IMMUTABLE_QA_COLUMN: %', OLD.ma_qa;
        END IF;
        RETURN NEW;
    END IF;

    IF v_rel.operation_code IN ('PHASE2C_ACTIVATE_5QA', 'PHASE2C_UNDO_ACTIVATE_5QA') THEN
        IF NOT (OLD.ma_qa = ANY(v_target_5)) THEN
            RAISE EXCEPTION 'ABORT_P2C_D3_OUT_OF_SCOPE_QA: %', OLD.ma_qa;
        END IF;
        RETURN NEW;
    END IF;

    IF v_rel.operation_code IN ('PHASE2C_REVISE_LINK_QA', 'PHASE2C_UNDO_REVISE_QA') THEN
        IF NOT (OLD.ma_qa = ANY(v_target_6)) THEN
            RAISE EXCEPTION 'ABORT_P2C_OUT_OF_SCOPE_QA: %', OLD.ma_qa;
        END IF;
        RETURN NEW;
    END IF;

    IF v_rel.operation_code NOT IN ('PHASE2_ACTIVATE_QA', 'PHASE2_UNDO_QA') THEN
        RAISE EXCEPTION 'ABORT_P2_UNEXPECTED_OP_FOR_QA: %', v_rel.operation_code;
    END IF;

    RETURN NEW;
END;
$function$
;
CREATE OR REPLACE FUNCTION audit_ops.guard_hoi_dap_nguon_dml()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'audit_ops', 'public', 'pg_temp'
AS $function$
DECLARE
    is_apply boolean;
    v_approval_raw TEXT;
    v_approval_id  UUID;
    v_rel          audit_ops.approved_releases%ROWTYPE;
    v_old_1892     CONSTANT UUID[] := ARRAY[
        '3e077622-d9c1-4d07-a408-4f34b6394c9c'::uuid,
        '9ecfd854-19f1-4caa-98bb-065a536b7c30'::uuid,
        'd99f2fe9-a9c1-40ff-9473-5fd30f2b37d0'::uuid
    ];
    v_old_512      CONSTANT UUID[] := ARRAY[
        '47a7270d-7fa3-4d3b-ad29-c40dda5d544f'::uuid,
        '4abfe8af-04c1-4264-a35e-b9aadaf9de7d'::uuid,
        '6d524316-d3c2-4154-a2d5-ff0bba304329'::uuid,
        '89370055-1a3a-4537-90d5-71cf5284bad7'::uuid
    ];
    v_b2_512       CONSTANT UUID[] := ARRAY[
        '8ccbd0ad-0a54-47b6-b62c-1ad5fc257cc3'::uuid,
        '539f6490-ad4b-4e92-88fe-9c42230ae523'::uuid,
        'bb663051-f543-4950-a7d5-a054341e3528'::uuid
    ];
BEGIN

    SELECT operation_code='PHASE2C_D6_4_1545_APPLY' INTO is_apply FROM audit_ops.consumed_approvals
      WHERE consumed_xid=pg_current_xact_id() AND operation_code IN ('PHASE2C_D6_4_1545_APPLY','PHASE2C_D6_4_1545_UNDO')
        AND approval_id::text=current_setting('utt.approval_id',true);
    IF FOUND THEN
      IF session_user <> 'utt_migrator' THEN RAISE EXCEPTION 'D64_ACTOR'; END IF;
      IF TG_TABLE_NAME='hoi_dap_nguon' THEN
        IF TG_OP='INSERT' AND is_apply THEN
       IF NEW.ma_lien_ket IN ('2ebe6d4e-3631-5b26-b578-33dadd68883d','a0fda813-fc4c-50d0-89f0-86a8eba4ddd1','e08599c0-a283-5e04-b955-84716b9a2952','d54f93af-d200-5405-857e-264cba64f32c') THEN RETURN NEW; END IF;
    ELSIF TG_OP='DELETE' AND NOT is_apply THEN
       IF OLD.ma_lien_ket IN ('2ebe6d4e-3631-5b26-b578-33dadd68883d','a0fda813-fc4c-50d0-89f0-86a8eba4ddd1','e08599c0-a283-5e04-b955-84716b9a2952','d54f93af-d200-5405-857e-264cba64f32c') THEN RETURN OLD; END IF;
    END IF;
        IF TG_OP='DELETE' AND is_apply THEN IF OLD.ma_lien_ket='0f29cb1a-724f-47f9-b134-7bd10633f079' THEN RETURN OLD; END IF;
    ELSIF TG_OP='INSERT' AND NOT is_apply THEN IF NEW.ma_lien_ket='0f29cb1a-724f-47f9-b134-7bd10633f079' THEN RETURN NEW; END IF; END IF;
      END IF;
      RAISE EXCEPTION 'D64_ROW: % %',TG_TABLE_NAME,TG_OP;
    END IF;
    IF TG_OP = 'UPDATE' THEN
        RAISE EXCEPTION 'ABORT_FORBIDDEN_LINK_UPDATE: UPDATE on public.hoi_dap_nguon is forbidden!';
    END IF;

    v_approval_raw := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '');
    IF v_approval_raw IS NULL THEN
        RAISE EXCEPTION 'ABORT_UNAPPROVED_LINK_DML: Direct % on public.hoi_dap_nguon outside signed release is forbidden!', TG_OP;
    END IF;
    v_approval_id := v_approval_raw::uuid;

    SELECT * INTO v_rel FROM audit_ops.approved_releases WHERE approval_id = v_approval_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'ABORT_UNKNOWN_APPROVAL_ID_FOR_LINK: %', v_approval_id;
    END IF;

    IF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_APPLY' THEN
        IF TG_OP = 'DELETE' THEN
            IF NOT (OLD.ma_lien_ket = ANY(v_old_1892)) OR OLD.tai_lieu_id <> '733961e9-a366-41c7-bc62-9bedfc11a659'::uuid THEN
                RAISE EXCEPTION 'ABORT_D6_3_PROTECTED_LINK_DELETE: %', OLD.ma_lien_ket;
            END IF;
            RETURN OLD;
        ELSIF TG_OP = 'INSERT' THEN
            IF NOT (
                (NEW.qa_id = '91c5966c-d103-4389-9cf4-996017987b56'::uuid AND NEW.tai_lieu_id = 'd90c061c-f85c-50c1-a630-dc39d617ac76'::uuid AND NEW.phien_ban_id = '4281d763-6817-5907-893b-a6e3608b9144'::uuid)
                OR (NEW.qa_id = 'ae8f45ae-b84c-4a7a-870d-bc548f1af9d4'::uuid AND NEW.tai_lieu_id = 'd562c6be-a1d9-5f56-a1c4-9ee386c5b41d'::uuid AND NEW.phien_ban_id = 'e9631005-8585-58a6-80c0-775ff9d69efc'::uuid)
            ) THEN
                RAISE EXCEPTION 'ABORT_D6_3_OUT_OF_SCOPE_LINK_INSERT: qa=% tl=%', NEW.qa_id, NEW.tai_lieu_id;
            END IF;
            RETURN NEW;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D6_3_6868_6500_UNDO' THEN
        IF TG_OP = 'DELETE' THEN
            IF NOT EXISTS (
                SELECT 1 FROM audit_ops.audit_created_links c
                 WHERE c.run_id = v_rel.target_run_id AND c.ma_lien_ket = OLD.ma_lien_ket
            ) THEN
                RAISE EXCEPTION 'ABORT_D6_3_PROTECTED_LINK_DELETE_UNDO: %', OLD.ma_lien_ket;
            END IF;
            RETURN OLD;
        ELSIF TG_OP = 'INSERT' THEN
            IF NOT (NEW.ma_lien_ket = ANY(v_old_1892)) OR NEW.tai_lieu_id <> '733961e9-a366-41c7-bc62-9bedfc11a659'::uuid THEN
                RAISE EXCEPTION 'ABORT_D6_3_UNDO_LINK_RESTORE_MISMATCH: %', NEW.ma_lien_ket;
            END IF;
            RETURN NEW;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_APPLY' THEN
        IF TG_OP = 'DELETE' THEN
            IF NOT (OLD.ma_lien_ket = ANY(v_old_512)) THEN
                RAISE EXCEPTION 'ABORT_D5D3_PROTECTED_LINK_DELETE: %', OLD.ma_lien_ket;
            END IF;
            RETURN OLD;
        ELSIF TG_OP = 'INSERT' THEN
            RETURN NEW;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D5D3_2754_238_UNDO' THEN
        IF TG_OP = 'DELETE' THEN
            IF NOT EXISTS (
                SELECT 1 FROM audit_ops.audit_created_links c
                 WHERE c.run_id = v_rel.target_run_id AND c.ma_lien_ket = OLD.ma_lien_ket
            ) THEN
                RAISE EXCEPTION 'ABORT_D5D3_PROTECTED_LINK_DELETE_UNDO: %', OLD.ma_lien_ket;
            END IF;
            RETURN OLD;
        ELSIF TG_OP = 'INSERT' THEN
            IF NOT (NEW.ma_lien_ket = ANY(v_old_512)) THEN
                RAISE EXCEPTION 'ABORT_D5D3_UNDO_LINK_RESTORE_MISMATCH: %', NEW.ma_lien_ket;
            END IF;
            RETURN NEW;
        END IF;
    ELSIF v_rel.operation_code = 'PHASE2C_D5D2_B2_APPLY' THEN
        IF TG_OP = 'DELETE' AND (OLD.ma_lien_ket = ANY(v_b2_512)) THEN
            RETURN OLD;
        END IF;
        RAISE EXCEPTION 'ABORT_D5D2_FORBIDDEN_LINK_OP';
    ELSIF v_rel.operation_code = 'PHASE2C_D5D2_B2_UNDO' THEN
        IF TG_OP = 'INSERT' AND (NEW.ma_lien_ket = ANY(v_b2_512)) THEN
            RETURN NEW;
        END IF;
        RAISE EXCEPTION 'ABORT_D5D2_FORBIDDEN_LINK_UNDO_OP';
    ELSIF TG_OP = 'DELETE' THEN
        IF NOT EXISTS (
            SELECT 1 FROM audit_ops.audit_created_links c
             WHERE c.run_id = v_rel.target_run_id AND c.ma_lien_ket = OLD.ma_lien_ket
        ) THEN
            RAISE EXCEPTION 'ABORT_PROTECTED_LINK_DELETE: %', OLD.ma_lien_ket;
        END IF;
        RETURN OLD;
    END IF;

    RETURN NEW;
END;
$function$
;
COMMIT;
