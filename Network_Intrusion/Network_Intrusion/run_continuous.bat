@echo off
title Network Intrusion Detection System - Continuous Mode

echo ========================================
echo Network Intrusion Detection System
echo Continuous Monitoring Mode
echo ========================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

:: Install required packages if needed
echo Installing/updating required packages...
pip install flask flask-socketio psutil pandas matplotlib plotly

:: Create logs directory if it doesn't exist
if not exist "logs" mkdir logs

:: Start the NIDS system
echo.
echo Starting NIDS in continuous mode...
echo Dashboard will be available at: http://localhost:3000
echo Press Ctrl+C to stop the system
echo.

:restart
python run_nids.py
if %errorLevel% neq 0 (
    echo.
    echo NIDS stopped unexpectedly. Restarting in 5 seconds...
    timeout /t 5 /nobreak >nul
    goto restart
)

echo.
echo NIDS stopped normally.
pause