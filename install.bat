@echo off
echo ====================================
echo VulnScan Automated Installation
echo ====================================
echo.
echo This will install all dependencies...
echo.
pause

echo [Step 1/2] Installing Python dependencies...
cd backend
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install Python dependencies
    cd ..
    pause
    exit /b 1
)
echo [OK] Python dependencies installed
cd ..
echo.

echo [Step 2/2] Installing Node.js dependencies...
cd frontend
call npm install
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install Node.js dependencies
    cd ..
    pause
    exit /b 1
)
echo [OK] Node.js dependencies installed
cd ..
echo.

echo ====================================
echo Installation Complete!
echo ====================================
echo.
echo To start VulnScan, run:
echo   start.bat
echo.
echo Or manually:
echo   Terminal 1: cd backend ^&^& python app.py
echo   Terminal 2: cd frontend ^&^& npm start
echo.
echo Access the application at:
echo   http://localhost:3000
echo.
pause
