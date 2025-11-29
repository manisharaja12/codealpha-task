@echo off
title Enhanced NIDS - Advanced Features

echo ========================================
echo Starting Enhanced NIDS with New Features
echo ========================================

cd /d "%~dp0"

echo Installing required packages...
pip install flask requests >nul 2>&1

echo.
echo Starting Enhanced NIDS...
echo Dashboard: http://localhost:3000
echo.
echo New Features Available:
echo - Forensics Analysis
echo - Vulnerability Scanner  
echo - Geolocation Threats
echo - Attack Campaign Detection
echo - Advanced Settings
echo.

python minimal_nids.py

pause