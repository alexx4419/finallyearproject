@echo off
setlocal enabledelayedexpansion

cls
echo.
echo =========================================
echo Medical Health Bot - Installation & Run
echo =========================================
echo.

REM Check if Python exists
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not installed!
    echo Please install Python from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [OK] Python found

REM Check if Node exists
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not installed!
    echo Please install from: https://nodejs.org/
    pause
    exit /b 1
)
echo [OK] Node.js found
echo.

REM Install backend dependencies
echo [*] Installing backend packages...
cd backend
pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Failed to install backend packages
    pause
    exit /b 1
)
echo [OK] Backend packages installed
cd ..

REM Install frontend dependencies
echo [*] Installing frontend packages...
call npm install >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Failed to install frontend packages
    pause
    exit /b 1
)
echo [OK] Frontend packages installed
echo.

echo =========================================
echo Starting Servers...
echo =========================================
echo.

REM Start backend in new window
echo [*] Starting Backend on port 5000...
start "Medical Health Bot - Backend" cmd /k "cd backend && python app.py"
timeout /t 3 /nobreak >nul

REM Start frontend in new window  
echo [*] Starting Frontend on port 5173...
start "Medical Health Bot - Frontend" cmd /k "npm run dev"
timeout /t 2 /nobreak >nul

echo.
echo =========================================
echo [OK] SERVERS STARTED!
echo =========================================
echo.
echo Backend:  http://localhost:5000
echo Frontend: http://localhost:5173
echo.
echo Opening browser...
start http://localhost:5173

echo.
echo Servers are running in separate windows.
echo Keep both windows open while using the app.
echo.
pause
