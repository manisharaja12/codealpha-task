#!/usr/bin/env python3
"""
NIDS Status Checker
Quick status check for all NIDS components
"""

import requests
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timedelta

def check_dashboard():
    """Check if dashboard is running"""
    try:
        response = requests.get('http://localhost:3000/api/stats', timeout=5)
        if response.status_code == 200:
            return True, "Dashboard is running"
        else:
            return False, f"Dashboard returned status {response.status_code}"
    except requests.exceptions.RequestException as e:
        return False, f"Dashboard not accessible: {e}"

def check_database():
    """Check database status"""
    try:
        db_path = "logs/dashboard.db"
        if not Path(db_path).exists():
            return False, "Database file not found"
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check alerts table
        cursor.execute("SELECT COUNT(*) FROM alerts")
        alert_count = cursor.fetchone()[0]
        
        # Check recent alerts (last hour)
        last_hour = (datetime.now() - timedelta(hours=1)).isoformat()
        cursor.execute("SELECT COUNT(*) FROM alerts WHERE timestamp > ?", (last_hour,))
        recent_alerts = cursor.fetchone()[0]
        
        conn.close()
        
        return True, f"Database OK - {alert_count} total alerts, {recent_alerts} in last hour"
        
    except Exception as e:
        return False, f"Database error: {e}"

def check_logs():
    """Check log files"""
    log_files = [
        "logs/nids_runner.log",
        "logs/nids_monitor.log",
        "logs/dashboard.db"
    ]
    
    status = []
    for log_file in log_files:
        if Path(log_file).exists():
            size = Path(log_file).stat().st_size
            status.append(f"{log_file}: {size} bytes")
        else:
            status.append(f"{log_file}: NOT FOUND")
    
    return True, "\n".join(status)

def main():
    print("=" * 50)
    print("NIDS Status Check")
    print("=" * 50)
    print(f"Timestamp: {datetime.now()}")
    print()
    
    # Check dashboard
    dashboard_ok, dashboard_msg = check_dashboard()
    print(f"Dashboard: {'✓' if dashboard_ok else '✗'} {dashboard_msg}")
    
    # Check database
    db_ok, db_msg = check_database()
    print(f"Database: {'✓' if db_ok else '✗'} {db_msg}")
    
    # Check logs
    logs_ok, logs_msg = check_logs()
    print(f"Log Files:")
    for line in logs_msg.split('\n'):
        print(f"  {line}")
    
    print()
    
    if dashboard_ok and db_ok:
        print("✓ NIDS is running normally")
        
        # Get some stats
        try:
            response = requests.get('http://localhost:3000/api/stats', timeout=5)
            if response.status_code == 200:
                stats = response.json()
                print(f"  - Total alerts (24h): {stats.get('total_alerts', 0)}")
                print(f"  - Critical alerts: {stats.get('critical_alerts', 0)}")
                print(f"  - Blocked IPs: {stats.get('blocked_ips', 0)}")
                print(f"  - Active threats: {stats.get('active_threats', 0)}")
        except:
            pass
    else:
        print("✗ NIDS has issues - check the logs")
    
    print()
    print("Dashboard URL: http://localhost:3000")

if __name__ == "__main__":
    main()