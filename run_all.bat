@echo off
title TerritoryPulse TTA - Datathon Data-Territoires 2026
cd /d "%~dp0"
echo =======================================================================
echo   TerritoryPulse TTA - Datathon Data-Territoires 2026
echo   Region Tanger-Tetouan-Al Hoceima (Architecture Offline-First)
echo =======================================================================
echo.
echo Lancement du Backend FastAPI (Port 8000)...
start "TerritoryPulse - Backend FastAPI" cmd /k "call backend\run_backend.bat"

echo.
echo Lancement du Frontend Next.js (Port 3000)...
start "TerritoryPulse - Frontend Next.js" cmd /k "call frontend\run_frontend.bat"

echo.
echo =======================================================================
echo   Services en cours de demarrage :
echo   - Backend API  : http://127.0.0.1:8000 (Swagger: /docs)
echo   - Frontend App : http://localhost:3000
echo =======================================================================
