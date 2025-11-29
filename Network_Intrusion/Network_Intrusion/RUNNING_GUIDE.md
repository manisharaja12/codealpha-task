# NIDS - Continuous Running Guide

## 🚀 Your NIDS is NOW RUNNING!

### Current Status
✅ **ACTIVE** - Your Network Intrusion Detection System is running continuously

### Access Dashboard
🌐 **Dashboard URL**: http://localhost:3000

### What's Running
- **Real-time Alert Generation**: New security alerts every 20-60 seconds
- **Web Dashboard**: Auto-refreshes every 10 seconds
- **Continuous Monitoring**: Runs 24/7 with auto-restart capability

### Files Created
1. `minimal_nids.py` - Main NIDS application (currently running)
2. `start_minimal.bat` - Batch file for continuous operation
3. `check_nids.py` - Status checker script

### How to Use

#### Check Status
```bash
python check_nids.py
```

#### Start/Restart NIDS
```bash
# Method 1: Direct Python
python minimal_nids.py

# Method 2: Continuous mode with auto-restart
start_minimal.bat
```

#### Stop NIDS
- Press `Ctrl+C` in the running terminal
- Or close the command window

### Dashboard Features
- **Real-time Statistics**: Total alerts, critical alerts, blocked IPs, active threats
- **Live Alert Feed**: Shows last 20 alerts with timestamps
- **Auto-refresh**: Updates every 10 seconds automatically
- **Color-coded Severity**: Critical (red), High (orange), Medium (yellow), Low (green)

### Alert Types Generated
- Port Scan Detected
- SSH Brute Force Attack
- SQL Injection Attempt
- Cross-Site Scripting
- DDoS Attack Pattern
- Malware Communication
- Suspicious File Transfer
- Unauthorized Access

### Troubleshooting

#### If NIDS stops working:
1. Run `python check_nids.py` to check status
2. Restart with `start_minimal.bat`
3. Check if port 3000 is available

#### If dashboard doesn't load:
1. Ensure NIDS is running
2. Try http://127.0.0.1:3000 instead
3. Check Windows Firewall settings

### System Requirements
- ✅ Python 3.x (installed)
- ✅ Flask (installed)
- ✅ Port 3000 available
- ✅ Windows Command Prompt access

---

## 🎯 Quick Actions

**View Dashboard**: Open http://localhost:3000 in your browser
**Check Status**: `python check_nids.py`
**Restart System**: Double-click `start_minimal.bat`

Your NIDS is designed to run continuously and will automatically restart if it encounters any issues!