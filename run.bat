@echo off
REM Test Strategy Generator - One-Command Startup

echo.
echo 🚀 Starting Test Strategy Generator...
echo.

REM Start Backend in new terminal
echo 📡 Starting Backend (localhost:5000)...
start cmd /k "cd /d %~dp0 && python tools/backend_api.py"

REM Wait for backend to initialize
timeout /t 3 /nobreak

REM Start Frontend
echo 🎨 Starting Frontend (localhost:5173)...
cd /d %~dp0\react-app

REM Check if node_modules exists
if not exist "node_modules" (
    echo 📦 Installing dependencies...
    call npm install
)

REM Start dev server
echo.
echo ✅ All systems starting up...
echo 📋 Backend: http://localhost:5000
echo 🌐 Frontend: http://localhost:5173
echo.

call npm run dev
