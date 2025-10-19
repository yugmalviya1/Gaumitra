@echo off
echo ========================================
echo     Starting Gaumitra Application
echo ========================================
echo.

echo [1/4] Checking MongoDB service...
sc query MongoDB > nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: MongoDB service not found!
    echo Please install and start MongoDB first.
    pause
    exit /b 1
)

net start MongoDB 2>nul
echo ✅ MongoDB is running
echo    Database: gaumitra_db (localhost:27017)
echo    Collections: user, uploads, breeds, images

echo.
echo [2/4] Starting Backend Server...
start "Gaumitra Backend" cmd /k "cd /d backend && echo Starting Flask backend server... && python app.py"

echo Waiting for backend to initialize...
timeout /t 5 >nul

echo.
echo [3/4] Installing Frontend Dependencies...
cd frontend
if not exist node_modules (
    echo Installing npm dependencies...
    call npm install
)

echo.
echo [4/4] Starting Frontend Server...
start "Gaumitra Frontend" cmd /k "echo Starting Vite development server... && npm run dev"

cd ..

echo.
echo ========================================
echo     Gaumitra Application Started!
echo ========================================
echo.
echo 🌐 Frontend: http://localhost:5173
echo 🔧 Backend:  http://localhost:5000
echo 💬 Chat API: http://localhost:5000/api/chat
echo.
echo ⚠️  Keep all windows open while using the app
echo ⚠️  Close this window will stop all servers
echo.
echo Press any key to open the application in browser...
pause >nul

start http://localhost:5173

echo.
echo Application is now running!
echo Press Ctrl+C in any server window to stop that service.
echo Close this window to stop monitoring.
echo.
pause
