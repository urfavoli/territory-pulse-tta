@echo off
title TerritoryPulse TTA - Frontend (Next.js)
cd /d "%~dp0"
echo ==============================================================
echo   TerritoryPulse TTA - Frontend Next.js (Port 3000)
echo   Dashboard Decisionnel Dark Mode - 100%% Offline-First
echo ==============================================================
if not exist "node_modules" (
    echo [INFO] Premiere execution : installation des dependances npm...
    call npm install --prefer-offline
)
echo [OK] Demarrage du serveur Next.js sur http://localhost:3000 ...
call npm run dev
pause
