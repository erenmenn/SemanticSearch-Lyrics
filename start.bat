@echo off
title TayloR - Taylor Swift Semantic Search
color 0D

echo.
echo  ========================================
echo    TayloR - Taylor Swift Semantic Search
echo  ========================================
echo.

REM === Start Backend ===
echo  [1/2] Starting Backend (Flask API)...
start "TayloR Backend" cmd /k "cd /d "%~dp0" && call venv\Scripts\activate && python backend\app.py"

REM Wait a few seconds for backend to load models
timeout /t 5 /nobreak >nul

REM === Start Frontend ===
echo  [2/2] Starting Frontend (React + Vite)...
start "TayloR Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo  ----------------------------------------
echo   Backend  : http://localhost:5000
echo   Frontend : http://localhost:5173
echo  ----------------------------------------
echo.
echo  Silakan buka browser ke: http://localhost:5173
echo  (Tunggu backend selesai loading model ~30 detik)
echo.
pause
