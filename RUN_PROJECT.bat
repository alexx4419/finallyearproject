@echo off
REM Medical Health Bot - Startup Script

echo.
echo ==========================================
echo Medical Health Bot - Startup
echo ==========================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install from https://www.python.org/
    pause
    exit /b 1
)

REM Check Node
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js not found. Please install from https://nodejs.org/
    pause
    exit /b 1
)

echo [✓] Python found
echo [✓] Node.js found

REM Install backend dependencies
echo.
echo Installing backend dependencies...
cd backend
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install backend dependencies
    pause
    exit /b 1
)
echo [✓] Backend dependencies installed

REM Install frontend dependencies
echo.
echo Installing frontend dependencies...
cd ..
call npm install
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install frontend dependencies
    pause
    exit /b 1
)
echo [✓] Frontend dependencies installed

echo.
echo ==========================================
echo Starting Application...
echo ==========================================
echo.
echo [INFO] Opening 2 new terminal windows...
echo [INFO] Window 1: Backend (Flask) - Port 5000
echo [INFO] Window 2: Frontend (Vite) - Port 5173
echo.
echo After both windows show "running", open:
echo http://localhost:5173
echo.
pause

REM Start backend in new window
start cmd /k "cd backend && python app.py"

REM Wait a moment for backend to start
timeout /t 3 /nobreak

REM Start frontend in new window
start cmd /k "npm run dev"

echo.
echo [✓] Applications launched!
echo [INFO] Check the new terminal windows for status
echo.
pause
