# NIDS Continuous Runner
Write-Host "========================================" -ForegroundColor Green
Write-Host "Network Intrusion Detection System" -ForegroundColor Green
Write-Host "Starting Continuous Mode..." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $scriptPath

while ($true) {
    Write-Host ""
    Write-Host "[$(Get-Date)] Starting NIDS..." -ForegroundColor Yellow
    
    try {
        python nids_continuous.py
    }
    catch {
        Write-Host "[$(Get-Date)] Error: $_" -ForegroundColor Red
    }
    
    Write-Host "[$(Get-Date)] NIDS stopped. Restarting in 5 seconds..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5
}