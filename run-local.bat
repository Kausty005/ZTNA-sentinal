@echo off
title ZTNA Sentinel Controller & SOC Dashboard
echo ======================================================================
echo    ZTNA SENTINEL - Zero Trust Network Access Enterprise Framework
echo    NIST SP 800-207 Micro-Segmentation & Continuous Verification
echo ======================================================================
echo.

cd /d "%~dp0"

echo [1/3] Starting ZTNA FastAPI Backend on port 8090...
start "ZTNA-Backend" /min cmd /c "cd backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8090"

echo [2/3] Waiting for backend initialization...
timeout /t 3 /nobreak >nul

echo [3/3] Starting ZTNA SOC Dashboard on port 3050...
start "ZTNA-Dashboard" /min cmd /c "cd dashboard && node server.js"

timeout /t 2 /nobreak >nul

echo.
echo ======================================================================
echo  All ZTNA Services are LIVE!
echo  - SOC Admin Dashboard:  http://localhost:3050
echo  - ZTNA Controller API:  http://localhost:8090/docs (Swagger UI)
echo  - Telemetry WebSocket:  ws://localhost:8090/ws/telemetry
echo ======================================================================
echo.
echo Opening browser to dashboard...
start http://localhost:3050
echo.
echo Press any key to run automated test scenarios or close to keep running.
pause
python test-scenarios.py
python test-microsegmentation.py
pause
