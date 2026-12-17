@echo off
chcp 65001 >nul
echo =====================================================================
echo    KHOI CHAY DEMO STAGING CHUAN - UTT AI ASSISTANT (115/35)
echo =====================================================================
echo.
if "%UTT_STAGING_ENV_FILE%"=="" set "UTT_STAGING_ENV_FILE=C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\a4_runtime_connection_ready.env"
if "%URL_CSDL%"=="" if exist "%UTT_STAGING_ENV_FILE%" (
    for /f "usebackq tokens=1,* delims==" %%A in ("%UTT_STAGING_ENV_FILE%") do (
        if /I "%%A"=="URL_CSDL" set "URL_CSDL=%%B"
    )
)
if "%URL_CSDL%"=="" (
    echo [LOI] Thieu URL_CSDL cho Staging ^(utt_app_runtime@127.0.0.1:5435/utt_ai_assistant_staging^).
    echo Tu choi khoi dong de tranh roi ve Docker db:5432.
    exit /b 2
)
echo [1/2] Dang khoi dong Backend FastAPI Staging tai cong 8001 (CSDL 5435 - utt_app_runtime)...
start "UTT Staging Backend (8001)" cmd /k "cd /d D:\UTT  CHATBOX\backend && set PYTHONPATH=.&& set MOI_TRUONG=staging&& set BAT_BUOC_MUC_TIEU_STAGING=True&& set CSDL_NGUOI_DUNG=utt_app_runtime&& set CSDL_MAY_CHU=127.0.0.1&& set CSDL_CONG=5435&& set CSDL_TEN=utt_ai_assistant_staging&& set WS_ALLOWED_ORIGINS=http://127.0.0.1:5174,http://localhost:5174&& set BAT_LLM=False&& set GEMINI_API_KEY=&& set FAISS_ACTIVE=False&& set DONG_BANG_KHO_TRI_THUC=True&& set CHE_DO_CHIA_DOAN_BO_NHO=DIEU_KHOAN_LIEN_TRANG&& set BAT_SUBCHUNK_DIEU=False&& python -m uvicorn ung_dung.chinh:ung_dung --host 127.0.0.1 --port 8001"

echo [2/2] Dang khoi dong Frontend React Staging tai cong 5174...
start "UTT Staging Frontend (5174)" cmd /k "cd /d D:\UTT  CHATBOX\frontend && set VITE_API_URL=http://127.0.0.1:8001&& npx vite --host 127.0.0.1 --port 5174 --strictPort"

echo.
echo =====================================================================
echo   DEMO STAGING DA SAN SANG!
echo   - Giao dien Web Demo: http://127.0.0.1:5174
echo   - API Swagger:        http://127.0.0.1:8001/docs
echo   - PostgreSQL Staging: 127.0.0.1:5435/utt_ai_assistant_staging
echo =====================================================================
echo.
pause
