@echo off
echo ======================================================================
echo Healthcare Management System - Starting...
echo ======================================================================
echo.

cd /d "%~dp0\features\FEAT-HEALTH-001-patient-records\code\backend"

echo Starting server on http://localhost:8001
echo.
echo Opening browser in 3 seconds...
timeout /t 3 /nobreak >nul

start http://localhost:8001

python main.py
