@echo off
chcp 65001 >nul
echo =====================================================================
echo    KHOI CHAY HE THONG UTT AI ASSISTANT - DOCKER COMPOSE
echo =====================================================================
echo.

echo [1/3] Kiem tra cau hinh Docker Compose...
docker compose config >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [LOI] Docker Desktop chua duoc bat hoac Docker Engine chua san sang.
    echo Vui long mo Docker Desktop va thu lai!
    pause
    exit /b 1
)

echo [2/3] Dang khoi chay cac container (PostgreSQL 16, Backend FastAPI, Frontend React)...
docker compose up -d

echo.
echo [3/3] Kiem tra trang thai dich vu:
docker compose ps

echo.
echo =====================================================================
echo   HE THONG DA KHOI CHAY THANH CONG!
echo   - Cong thong tin & Tro ly ao: http://localhost:5173
echo   - Backend FastAPI API Docs:   http://localhost:8000/docs
echo   - PostgreSQL Docker:          localhost:5433 (Username: utt_ung_dung)
echo =====================================================================
echo.
pause
