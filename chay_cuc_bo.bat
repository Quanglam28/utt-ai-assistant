@echo off
chcp 65001 >nul
echo =====================================================================
echo    KHOI CHAY NHANH UTT AI ASSISTANT - LOCAL DEVELOPMENT
echo =====================================================================
echo.

echo [1/2] Dang khoi dong Backend FastAPI tai cong 8000...
start "UTT AI Assistant - Backend" cmd /k "cd /d D:\UTT  CHATBOX\backend && set PYTHONPATH=.&& python -m uvicorn ung_dung.chinh:ung_dung --host 0.0.0.0 --port 8000 --reload"

echo [2/2] Dang khoi dong Frontend React Vite tai cong 5173...
start "UTT AI Assistant - Frontend" cmd /k "cd /d D:\UTT  CHATBOX\frontend && npm run dev"

echo.
echo =====================================================================
echo   DA KHOI DONG THANH CONG CAC CUA SO DICH VU!
echo   - Giao dien Web: http://localhost:5173
echo   - API Swagger:   http://localhost:8000/docs
echo =====================================================================
echo.
pause
