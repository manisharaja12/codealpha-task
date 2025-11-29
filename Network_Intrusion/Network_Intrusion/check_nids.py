import requests
import time
from datetime import datetime

def check_nids_status():
    """Check if NIDS is running"""
    try:
        response = requests.get('http://localhost:3000/api/stats', timeout=5)
        if response.status_code == 200:
            stats = response.json()
            print("[OK] NIDS is RUNNING")
            print("  Dashboard: http://localhost:3000")
            print(f"  Total Alerts: {stats.get('total', 0)}")
            print(f"  Critical Alerts: {stats.get('critical', 0)}")
            print(f"  Blocked IPs: {stats.get('blocked', 0)}")
            print(f"  Active Threats: {stats.get('threats', 0)}")
            return True
        else:
            print(f"[ERROR] NIDS returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("[ERROR] NIDS is NOT running (connection refused)")
        return False
    except Exception as e:
        print(f"[ERROR] Error checking NIDS: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("NIDS Status Checker")
    print("=" * 50)
    print(f"Time: {datetime.now()}")
    print()
    
    if check_nids_status():
        print()
        print("Your NIDS is working perfectly!")
        print("Open http://localhost:3000 in your browser to see the dashboard")
    else:
        print()
        print("NIDS is not running. Start it with:")
        print("  python minimal_nids.py")
        print("or")
        print("  start_minimal.bat")