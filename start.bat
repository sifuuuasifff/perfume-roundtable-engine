@echo off
echo ==========================================
echo   Perfume Roundtable Engine - Startup
echo ==========================================
echo.

set PROJECT_DIR=%~dp0
set NODE_RUNTIME=C:\Users\mohib\AppData\Local\Programs\kimi-desktop\resources\resources\runtime\node.exe
set NPM_CLI=C:\Users\mohib\AppData\Local\Programs\kimi-desktop\resources\resources\runtime\node_modules\npm\bin\npm-cli.js
set BACKEND_VENV=%PROJECT_DIR%backend\venv\Scripts\python.exe

echo Starting Combined App (Backend + Frontend) on port 8006...
start "Perfume Roundtable Engine" cmd /k "cd /d %PROJECT_DIR%backend && %BACKEND_VENV% -m uvicorn main:app --host 0.0.0.0 --port 8006"

echo.
echo ==========================================
echo   App is running!
echo.
echo   Open your browser to:
echo   http://localhost:8006
echo.
echo   Close the command window to stop.
echo ==========================================
pause
