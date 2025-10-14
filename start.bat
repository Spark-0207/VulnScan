@echo off
echo Starting VulnScan Application...
echo.

echo [1/2] Starting Backend Server...
start cmd /k "cd backend && python app.py"

timeout /t 5 /nobreak >nul

echo [2/2] Starting Frontend Server...
start cmd /k "cd frontend && npm start"

echo.
echo VulnScan is starting...
echo Backend: http://localhost:5000
echo Frontend: http://localhost:3000
echo.
echo Press any key to close this window (servers will keep running)...
pause >nul
