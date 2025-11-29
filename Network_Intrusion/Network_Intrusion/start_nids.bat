@echo off
echo ========================================
echo Starting Network Intrusion Detection System
echo ========================================

:: Check for administrator privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: This script requires administrator privileges.
    echo Please run as administrator.
    pause
    exit /b 1
)

echo Starting Suricata service...
net start "Suricata-NIDS"

if %errorLevel% neq 0 (
    echo WARNING: Suricata service not found or failed to start.
    echo Starting Suricata manually...
    start /B "Suricata" "C:\Program Files\Suricata\suricata.exe" -c config\suricata.yaml -i Ethernet
)

echo Starting NIDS Monitor...
start /B "NIDS Monitor" python scripts\nids_monitor.py

echo Starting Web Dashboard...
start /B "Web Dashboard" python dashboard\web_dashboard.py

echo.
echo ========================================
echo NIDS Started Successfully!
echo ========================================
echo.
echo Services running:
echo - Suricata IDS Engine
echo - NIDS Monitor (Real-time processing)
echo - Web Dashboard (http://localhost:3000)
echo.
echo To stop NIDS, run: stop_nids.bat
echo To view logs, check the logs\ directory
echo.
echo Press any key to continue...
pause >nul