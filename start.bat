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

:: Activate venv and start backend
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
