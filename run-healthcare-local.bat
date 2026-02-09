@echo off
REM FEAT-HEALTH-001 Local Test Script
echo ======================================================================
echo VISION OS - Healthcare Management System Local Test
echo ======================================================================
echo.

cd /d "%~dp0"
cd features\FEAT-HEALTH-001-patient-records\code\backend

echo [1/3] Starting Backend Server...
echo.
echo Server will start on: http://localhost:8000
echo.
echo Available endpoints:
echo   - GET  http://localhost:8000/api/v1/health
echo   - POST http://localhost:8000/api/v1/patients
echo   - GET  http://localhost:8000/api/v1/patients/{id}
echo.
echo Press Ctrl+C to stop the server
echo.
echo ======================================================================
echo.

python main.py
