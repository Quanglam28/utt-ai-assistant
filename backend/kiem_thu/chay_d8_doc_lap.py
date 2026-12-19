"""Chạy từ backend. Tạo cụm PostgreSQL dùng một lần, không nhận URL DB từ ngoài."""

import os
import secrets
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import psycopg
from psycopg import sql


def main():
    ai = "--ai" in sys.argv[1:]
    ocr = ai or "--ocr" in sys.argv[1:]
    suite = "test_ai_d8" if ai else "test_ocr_d8" if ocr else "test_vong_doi_tai_lieu_d8"
    binary = Path(
        os.getenv("PG_BIN")
        or Path(shutil.which("pg_ctl") or r"C:\Program Files\PostgreSQL\16\bin\pg_ctl.exe").parent
    )
    if " 16." not in subprocess.check_output([binary / "postgres", "--version"], text=True):
        raise RuntimeError("D8 cần PostgreSQL 16")
    password = secrets.token_hex(24)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    if port in (5432, 5433, 5435, 5438, 55464, 55465):
        raise RuntimeError("Cổng được bảo vệ")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("PG", "UTT_TEST_"))}
    with TemporaryDirectory(prefix="utt_d8_") as tmp:
        home = Path(tmp)
        pw = home / "pw"
        pw.write_text(password, encoding="ascii")
        data = home / "db"
        ctl = [binary / "pg_ctl", "-D", data, "-w"]
        subprocess.run(
            [
                binary / "initdb",
                "-D",
                data,
                "-E",
                "UTF8",
                "--locale=C",
                "-U",
                "postgres",
                "--auth=scram-sha-256",
                "--pwfile",
                pw,
            ],
            check=True,
            env=env,
            stdout=subprocess.DEVNULL,
        )
        pw.unlink()
        subprocess.run(
            [*ctl, "-o", f"-h 127.0.0.1 -p {port}", "-l", home / "pg.log", "start"], check=True, env=env
        )
        try:
            with psycopg.connect(
                host="127.0.0.1",
                port=port,
                user="postgres",
                password=password,
                dbname="postgres",
                autocommit=True,
            ) as db:
                if Path(db.execute("show data_directory").fetchone()[0]).resolve() != data.resolve():
                    raise RuntimeError("Sai cụm DB test")
                db.execute(
                    sql.SQL("CREATE ROLE utt_app_runtime LOGIN PASSWORD {}").format(
                        sql.Literal(password)
                    )
                )
                db.execute("CREATE DATABASE utt_d7_test_d8")
            env.update(
                URL_CSDL=f"postgresql+psycopg://utt_app_runtime:{password}@127.0.0.1:{port}/utt_d7_test_d8",
                D8_TEST_HOME=str(data),
                MOI_TRUONG="dev",
                BAT_BUOC_MUC_TIEU_STAGING="False",
                BAT_DE_XUAT_QA_LIVE_CHAT="True",
                BAT_KIEM_DUYET_QA="True",
                BAT_XUAT_BAN_QA_LIVE_CHAT="True",
                DONG_BANG_KHO_TRI_THUC="False",
                KHOA_BI_MAT_JWT=secrets.token_hex(32),
                CHE_DO_XAC_MINH_TEP_GOC="DB_ONLY",
                BAT_QUAN_LY_VONG_DOI_TAI_LIEU="True",
                BAT_OCR_PDF_SCAN=str(ocr),
                BAT_D8_AI=str(ai),
                BAT_D8_AI_CHAT_TAI_LIEU=str(ai),
                GEMINI_API_KEY="",
                OPENAI_API_KEY="",
                OPENROUTER_API_KEY="",
                GROQ_API_KEY="",
                D8_AI_NHA_CUNG_CAP="gemini",
                D8_AI_BASE_URL="",
                D8_AI_MODEL="",
                D8_AI_MODEL_DU_PHONG="",
                D8_AI_CHI_GOI_FREE_TIER="True",
                BAT_LLM="False",
                FAISS_ACTIVE="False",
                PYTHONDONTWRITEBYTECODE="1",
            )
            # Cờ tắt phải import được ứng dụng ngay cả khi DB chưa có schema.
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-c",
                    "import sys; from ung_dung.chinh import ung_dung as app; "
                    "assert not any(r.path.startswith('/api/v1/d8') for r in app.routes); "
                    "assert 'ung_dung.vong_doi_tai_lieu.chi_muc' not in sys.modules; "
                    "assert 'ung_dung.vong_doi_tai_lieu.ocr' not in sys.modules",
                ],
                cwd=Path(__file__).resolve().parents[1],
                check=True,
                env=dict(env, BAT_QUAN_LY_VONG_DOI_TAI_LIEU="False"),
            )
            return subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-X",
                    "utf8",
                    "-m",
                    "pytest",
                    "--noconftest",
                    "-q",
                    "-x",
                    "--tb=short",
                    "-p",
                    "no:cacheprovider",
                    f"kiem_thu/{suite}.py",
                ],
                cwd=Path(__file__).resolve().parents[1],
                env=env,
            ).returncode
        finally:
            subprocess.run([*ctl, "-m", "fast", "stop"], env=env, check=True)


if __name__ == "__main__":
    sys.exit(main())
