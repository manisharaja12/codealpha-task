@echo off
cls
color 0A
title NIDS - Continuous Monitoring

echo.
echo ==========================================
echo   NETWORK INTRUSION DETECTION SYSTEM
echo   Continuous Monitoring Mode
echo ==========================================
echo.

:loop
echo [%date% %time%] Starting NIDS...
echo Dashboard will be available at: http://localhost:3000
echo.

python minimal_nids.py

echo.
echo [%date% %time%] NIDS stopped. Restarting in 3 seconds...
timeout /t 3 /nobreak >nul
echo.
goto loop