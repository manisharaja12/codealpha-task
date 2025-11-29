@echo off
echo ========================================
echo Stopping Network Intrusion Detection System
echo ========================================

:: Check for administrator privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: This script requires administrator privileges.
    echo Please run as administrator.
    pause
    exit /b 1
)

echo Stopping Suricata service...
net stop "Suricata-NIDS"

echo Stopping NIDS Monitor processes...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq NIDS Monitor*" 2>nul

echo Stopping Web Dashboard...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Web Dashboard*" 2>nul

echo Stopping any remaining Suricata processes...
taskkill /F /IM suricata.exe 2>nul

echo.
echo ========================================
echo NIDS Stopped Successfully!
echo ========================================
echo.
echo All NIDS services have been stopped.
echo Logs are preserved in the logs\ directory.
echo.
pause