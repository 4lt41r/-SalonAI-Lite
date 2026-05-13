@echo off
title SalonAI Lite — First-time Setup
color 0B

echo.
echo  ============================================
echo   ✂  SalonAI Lite — Setup
echo  ============================================
echo.

:: ── Backend ─────────────────────────────────────────────────
echo [1/5] Creating Python virtual environment...
cd /d %~dp0backend
python -m venv venv
if errorlevel 1 ( echo [ERROR] venv creation failed. & pause & exit /b 1 )

echo [2/5] Installing Python dependencies...
call venv\Scripts\activate
pip install --upgrade pip --quiet
pip install -r requirements.txt
if errorlevel 1 ( echo [ERROR] pip install failed. & pause & exit /b 1 )

echo [3/5] Setting up environment file...
if not exist .env (
    copy .env.example .env
    echo       Created .env from .env.example
) else (
    echo       .env already exists — skipping.
)

echo [4/5] Seeding database with sample data...
python seed.py

:: ── Frontend ─────────────────────────────────────────────────
echo [5/5] Installing Node.js dependencies...
cd /d %~dp0frontend
call npm install
if errorlevel 1 ( echo [ERROR] npm install failed. & pause & exit /b 1 )

echo.
echo  ============================================
echo   ✅  Setup complete!
echo.
echo   Next step: run start.bat to launch SalonAI
echo  ============================================
echo.
pause
