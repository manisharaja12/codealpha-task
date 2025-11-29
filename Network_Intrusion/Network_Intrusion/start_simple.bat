@echo off
title NIDS - Continuous Mode

echo ========================================
echo Network Intrusion Detection System
echo Starting Continuous Mode...
echo ========================================

:start
echo.
echo [%date% %time%] Starting NIDS...
python simple_nids.py

if %errorLevel% neq 0 (
    echo.
    echo [%date% %time%] NIDS stopped with error. Restarting in 5 seconds...
    timeout /t 5 /nobreak >nul
    goto start
) else (
    echo.
    echo [%date% %time%] NIDS stopped normally.
)

echo.
echo Press any key to restart or close window to exit...
pause >nul
goto start