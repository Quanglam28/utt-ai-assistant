# -*- coding: utf-8 -*-
"""
Script cập nhật thông tin bảo mật cho STEP 4.8 Hotfix:
1. Sinh JWT Secret ngẫu nhiên an toàn (64 hex characters).
2. Sinh mật khẩu ngẫu nhiên an toàn cho các tài khoản test (16 ký tự an toàn).
3. Cập nhật hash bcrypt vào CSDL PostgreSQL.
4. Ghi các khóa bí mật vào file .env nội bộ, không ghi vào báo cáo hay mã nguồn.
"""

import os
import secrets
import bcrypt
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.mo_hinh.csdl import NguoiDung

def hash_pw(pw: str) -> str:
    return bcrypt.hashpw(pw.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def main():
    pwd_admin = secrets.token_urlsafe(16)
    pwd_canbo = secrets.token_urlsafe(16)
    pwd_giangvien = secrets.token_urlsafe(16)
    pwd_sinhvien = secrets.token_urlsafe(16)
    jwt_secret = secrets.token_hex(32)

    users_pw = {
        'admin': pwd_admin,
        'canbo_daotao': pwd_canbo,
        'giangvien01': pwd_giangvien,
        'sinhvien01': pwd_sinhvien
    }

    db = next(lay_phien_csdl())
    for username, pwd in users_pw.items():
        u = db.query(NguoiDung).filter(NguoiDung.ten_dang_nhap == username).first()
        if u:
            u.mat_khau_ma_hoa = hash_pw(pwd)
            u.dang_hoat_dong = True
    db.commit()
    print("SUCCESS: CSDL da cap nhat hash mat khau moi thanh cong.")

    env_lines = [
        "# Cau hinh moi truong bao mat UTT AI Assistant",
        "MOI_TRUONG=phat_trien",
        "CHE_DO_GO_LOI=True",
        'TEN_HE_THONG="UTT AI Assistant"',
        "PHIEN_BAN=1.0.0",
        "",
        "CONG_BACKEND=8000",
        "CONG_FRONTEND=5173",
        "CONG_DATABASE_CONTAINER=5432",
        "CONG_DATABASE_NGOAI=5433",
        "",
        "CSDL_NGUOI_DUNG=utt_ung_dung",
        "CSDL_MAT_KHAU=utt_mat_khau_bao_mat_2026",
        "CSDL_TEN=utt_ai_assistant",
        "CSDL_MAY_CHU=db",
        "CSDL_CONG=5432",
        "URL_CSDL=postgresql+psycopg://utt_ung_dung:utt_mat_khau_bao_mat_2026@db:5432/utt_ai_assistant",
        "",
        f"KHOA_BI_MAT_JWT={jwt_secret}",
        "THOI_GIAN_HET_HAN_PHUT=1440",
        "THUAT_TOAN_JWT=HS256",
        "",
        "# Bien moi truong mat khau test",
        f"MK_TEST_ADMIN={pwd_admin}",
        f"MK_TEST_CANBO={pwd_canbo}",
        f"MK_TEST_GIANGVIEN={pwd_giangvien}",
        f"MK_TEST_SINHVIEN={pwd_sinhvien}",
        "",
        "MO_HINH_EMBEDDING=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        "MO_HINH_RERANKER=cross-encoder/ms-marco-MiniLM-L-6-v2",
        "DUONG_DAN_CHI_MUC_FAISS=/ung_dung/du_lieu/chi_muc_vector/faiss_index.bin",
        "",
        "LOAI_LLM=gemini",
        "GEMINI_API_KEY=tam_thoi_chua_co_key",
        "OPENAI_API_KEY=",
        "OLLAMA_BASE_URL=http://localhost:11434",
        "",
        "KICH_THUOC_DOAN_KY_TU=500",
        "DO_CHONG_LAN_KY_TU=100",
        "SO_DOAN_TRUY_XUAT_TOP_K=5",
        "NGUONG_TIN_CAY_DIEM_SO=0.35"
    ]
    env_content = "\n".join(env_lines) + "\n"

    # Ghi vao ca thu muc goc va backend
    for p in [".env", "backend/.env"]:
        try:
            with open(p, "w", encoding="utf-8") as f:
                f.write(env_content)
            print(f"SUCCESS: Da ghi {p}")
        except Exception as e:
            print(f"Loi ghi {p}: {e}")

if __name__ == "__main__":
    main()
