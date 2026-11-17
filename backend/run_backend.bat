@echo off
title TerritoryPulse TTA - Backend API (FastAPI)
cd /d "%~dp0"
echo ==============================================================
echo   TerritoryPulse TTA - Datathon Data-Territoires 2026
echo   Region Tanger-Tetouan-Al Hoceima (Mode Offline-First)
echo ==============================================================
if not exist ".venv\Scripts\python.exe" (
    echo [INFO] Initialisation de l'environnement virtuel local...
    python -m venv .venv
    .venv\Scripts\pip.exe install -r requirements.txt
)
echo [OK] Demarrage du serveur FastAPI sur http://127.0.0.1:8000 ...
.venv\Scripts\uvicorn.exe main:app --host 127.0.0.1 --port 8000 --reload
pause
