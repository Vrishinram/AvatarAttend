@echo off
setlocal
cd /d "%~dp0"
title AvatarAttend - Autonomous AI Digital Twin

echo ==============================================================================
echo                      AvatarAttend - Startup Launcher
echo ==============================================================================
echo Working Directory: %CD%
echo.

REM Check for .env file
if not exist .env (
    echo [.env] not found. Creating from .env.example...
    copy .env.example .env
    echo Created .env. Please update your API keys if needed.
    echo.
)

REM Start Backend with python -m uvicorn
echo Starting FastAPI Backend on http://localhost:8000...
start "AvatarAttend - Backend (Port 8000)" cmd /k "cd /d ""%~dp0backend"" && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

REM Wait 3 seconds for backend to initialize
timeout /t 3 /nobreak >nul

REM Start Frontend
echo Starting Next.js Frontend on http://localhost:3000...
start "AvatarAttend - Frontend (Port 3000)" cmd /k "cd /d ""%~dp0frontend"" && npm run dev"

REM Wait 2 seconds and open browser
timeout /t 2 /nobreak >nul
echo Opening Dashboard in your browser...
start http://localhost:3000

echo.
echo ==============================================================================
echo AvatarAttend is now running!
echo Dashboard:         http://localhost:3000
echo Mock Simulator:    http://localhost:3000/mock-test
echo Live Console:      http://localhost:3000/live
echo Backend Swagger:   http://localhost:8000/docs
echo ==============================================================================
echo.
pause
