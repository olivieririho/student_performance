@echo off
echo ==========================================
echo Student Performance System - Server Startup
echo ==========================================
echo.

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Start Backend Server (Flask)
echo Starting Backend Server on http://localhost:8000...
start "Backend Server" cmd /k "cd backend && python app.py"

REM Wait a moment
timeout /t 3 /nobreak > nul

REM Start Frontend Server (Python HTTP)
echo Starting Frontend Server on http://localhost:8000...
start "Frontend Server" cmd /k "python -m http.server 8000"

echo.
echo ==========================================
echo Both servers starting...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:8000/frontend/
echo ==========================================
echo.
echo Wait for both windows to show "Running" then open browser
echo.
pause
