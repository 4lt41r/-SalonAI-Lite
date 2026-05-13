@echo off
title SalonAI Lite — Launcher
color 0A

echo.
echo  ============================================
echo   ✂  SalonAI Lite — Starting...
echo  ============================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.11+
    echo         https://www.python.org/downloads/
    pause & exit /b 1
)

:: Check Node
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not found. Please install Node.js 18+
    echo         https://nodejs.org/
    pause & exit /b 1
)

:: Check Ollama
ollama list >nul 2>&1
if errorlevel 1 (
    echo [WARN] Ollama not responding. Starting without LLM support.
) else (
    echo [OK] Ollama running.
)

:: ── Auto-install missing dependencies (F: drive only) ────────────────────────
set "SCRIPT_DRIVE=%~d0"
if /i "%SCRIPT_DRIVE%"=="F:" (
    echo.
    echo  [F: drive detected] Checking required files...

    :: Backend venv
    if not exist "%~dp0backend\venv\Scripts\activate" (
        echo  [MISSING] backend\venv — creating virtual environment...
        pushd "%~dp0backend"
        python -m venv venv
        if errorlevel 1 ( echo [ERROR] venv creation failed. & pause & exit /b 1 )
        call venv\Scripts\activate
        pip install --upgrade pip --quiet
        pip install -r requirements.txt
        if errorlevel 1 ( echo [ERROR] pip install failed. & pause & exit /b 1 )
        popd
        echo  [OK] Python dependencies installed.
    ) else (
        echo  [OK] backend\venv found.
    )

    :: Backend .env
    if not exist "%~dp0backend\.env" (
        echo  [MISSING] backend\.env — copying from .env.example...
        copy "%~dp0backend\.env.example" "%~dp0backend\.env" >nul
        echo  [OK] .env created. Edit backend\.env before running in production.
    ) else (
        echo  [OK] backend\.env found.
    )

    :: Frontend node_modules
    if not exist "%~dp0frontend\node_modules" (
        echo  [MISSING] frontend\node_modules — running npm install...
        pushd "%~dp0frontend"
        call npm install
        if errorlevel 1 ( echo [ERROR] npm install failed. & pause & exit /b 1 )
        popd
        echo  [OK] Node.js dependencies installed.
    ) else (
        echo  [OK] frontend\node_modules found.
    )
) else (
    echo  [INFO] Not on F: drive — skipping dependency auto-install.
)

:: ── Start services ────────────────────────────────────────────────────────────
echo.
echo  Starting backend on http://localhost:8000 ...
start "SalonAI Backend" cmd /k "cd /d %~dp0backend && venv\Scripts\activate && uvicorn main:app --host 0.0.0.0 --port 8000"

:: Wait 4 seconds for backend to boot
timeout /t 4 /nobreak >nul

:: Start frontend
echo  Starting frontend on http://localhost:3000 ...
start "SalonAI Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

:: Wait 3 seconds then open browser
timeout /t 3 /nobreak >nul
start http://localhost:3000

echo.
echo  ============================================
echo   ✅  SalonAI Lite is running!
echo   Dashboard → http://localhost:3000
echo   API docs  → http://localhost:8000/docs
echo  ============================================
echo.
echo  Close the two terminal windows to stop.
echo.
pause
