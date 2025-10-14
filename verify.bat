@echo off
echo ====================================
echo VulnScan Installation Verification
echo ====================================
echo.

echo [1/5] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org/
    pause
    exit /b 1
) else (
    python --version
    echo [OK] Python is installed
)
echo.

echo [2/5] Checking Node.js installation...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
) else (
    node --version
    echo [OK] Node.js is installed
)
echo.

echo [3/5] Checking npm installation...
npm --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] npm is not installed
    pause
    exit /b 1
) else (
    npm --version
    echo [OK] npm is installed
)
echo.

echo [4/5] Checking backend dependencies...
cd backend
if exist requirements.txt (
    echo [OK] requirements.txt found
) else (
    echo [ERROR] requirements.txt not found
    cd ..
    pause
    exit /b 1
)
cd ..
echo.

echo [5/5] Checking frontend dependencies...
cd frontend
if exist package.json (
    echo [OK] package.json found
) else (
    echo [ERROR] package.json not found
    cd ..
    pause
    exit /b 1
)
cd ..
echo.

echo ====================================
echo All Prerequisites Met!
echo ====================================
echo.
echo Next steps:
echo 1. Install Python packages: cd backend ^&^& pip install -r requirements.txt
echo 2. Install Node.js packages: cd frontend ^&^& npm install
echo 3. Run the application: start.bat
echo.
echo Or run the automated installer:
echo - install.bat
echo.
pause
