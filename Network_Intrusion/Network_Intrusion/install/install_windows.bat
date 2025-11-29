@echo off
echo ========================================
echo Network Intrusion Detection System
echo Windows Installation Script
echo ========================================

:: Check for administrator privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: This script requires administrator privileges.
    echo Please run as administrator.
    pause
    exit /b 1
)

echo Installing NIDS components...

:: Create directories
echo Creating directories...
if not exist "logs" mkdir logs
if not exist "temp" mkdir temp

:: Download and install Suricata
echo Downloading Suricata...
if not exist "temp\suricata-6.0.8-64bit.msi" (
    powershell -Command "Invoke-WebRequest -Uri 'https://www.openinfosecfoundation.org/download/windows/suricata-6.0.8-64bit.msi' -OutFile 'temp\suricata-6.0.8-64bit.msi'"
)

echo Installing Suricata...
msiexec /i temp\suricata-6.0.8-64bit.msi /quiet /norestart

:: Install Python dependencies
echo Installing Python dependencies...
pip install --upgrade pip
pip install -r requirements.txt

:: Download Emerging Threats rules
echo Downloading Emerging Threats rules...
if not exist "rules\emerging-threats.rules" (
    powershell -Command "Invoke-WebRequest -Uri 'https://rules.emergingthreats.net/open/suricata/emerging.rules.tar.gz' -OutFile 'temp\emerging.rules.tar.gz'"
    
    :: Extract rules (requires 7-zip or similar)
    if exist "C:\Program Files\7-Zip\7z.exe" (
        "C:\Program Files\7-Zip\7z.exe" x temp\emerging.rules.tar.gz -otemp\
        "C:\Program Files\7-Zip\7z.exe" x temp\emerging.rules.tar -otemp\
        copy temp\rules\*.rules rules\
    ) else (
        echo WARNING: 7-Zip not found. Please manually extract emerging threats rules.
    )
)

:: Configure Windows Firewall for NIDS
echo Configuring Windows Firewall...
netsh advfirewall firewall add rule name="NIDS Suricata" dir=in action=allow program="C:\Program Files\Suricata\suricata.exe"

:: Create Windows service for Suricata
echo Creating Suricata service...
sc create "Suricata-NIDS" binPath= "\"C:\Program Files\Suricata\suricata.exe\" -c config\suricata.yaml -i Ethernet" start= auto

:: Set up network interface for monitoring
echo Configuring network interface...
for /f "tokens=2 delims=:" %%i in ('ipconfig ^| findstr "Ethernet adapter"') do (
    set INTERFACE=%%i
    goto :interface_found
)
:interface_found

:: Copy configuration files
echo Copying configuration files...
copy config\suricata.yaml "C:\Program Files\Suricata\suricata.yaml"
copy rules\*.rules "C:\Program Files\Suricata\rules\"

:: Create startup scripts
echo Creating startup scripts...
echo @echo off > start_nids.bat
echo echo Starting NIDS... >> start_nids.bat
echo net start "Suricata-NIDS" >> start_nids.bat
echo python scripts\nids_monitor.py >> start_nids.bat

echo @echo off > stop_nids.bat
echo echo Stopping NIDS... >> stop_nids.bat
echo net stop "Suricata-NIDS" >> stop_nids.bat

:: Set up scheduled tasks for monitoring
echo Setting up scheduled tasks...
schtasks /create /tn "NIDS Monitor" /tr "%CD%\scripts\nids_monitor.py" /sc onstart /ru SYSTEM

:: Create desktop shortcuts
echo Creating desktop shortcuts...
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\Desktop\Start NIDS.lnk'); $Shortcut.TargetPath = '%CD%\start_nids.bat'; $Shortcut.Save()"

echo ========================================
echo Installation completed successfully!
echo ========================================
echo.
echo Next steps:
echo 1. Configure your network interface in suricata.yaml
echo 2. Review and customize detection rules in rules/
echo 3. Run 'start_nids.bat' to start monitoring
echo 4. Access dashboard at http://localhost:3000
echo.
echo For troubleshooting, check logs/ directory
echo ========================================

pause