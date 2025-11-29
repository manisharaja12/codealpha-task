#!/usr/bin/env python3
"""
Generate Sample Dashboard Output
Creates text-based dashboard visualization for demonstration
"""

import json
from datetime import datetime, timedelta
from collections import Counter
from pathlib import Path

def generate_sample_dashboard():
    """Generate sample dashboard output"""
    
    # Create sample data
    sample_alerts = [
        {"timestamp": "2024-01-15T14:30:45", "src_ip": "192.168.1.100", "signature": "NIDS: SSH Brute Force Attack", "severity": 1},
        {"timestamp": "2024-01-15T14:31:15", "src_ip": "203.0.113.10", "signature": "NIDS: Port Scan Detected", "severity": 2},
        {"timestamp": "2024-01-15T14:32:30", "src_ip": "198.51.100.5", "signature": "NIDS: HTTP POST with Suspicious Content", "severity": 2},
        {"timestamp": "2024-01-15T14:33:45", "src_ip": "10.0.0.50", "signature": "NIDS: Potential Shell Code", "severity": 1},
        {"timestamp": "2024-01-15T14:34:20", "src_ip": "192.0.2.15", "signature": "NIDS: DNS Amplification Attack", "severity": 2},
        {"timestamp": "2024-01-15T14:35:10", "src_ip": "172.16.1.25", "signature": "NIDS: SMB Lateral Movement", "severity": 3},
        {"timestamp": "2024-01-15T14:36:05", "src_ip": "192.168.1.100", "signature": "NIDS: FTP Brute Force Attack", "severity": 2},
        {"timestamp": "2024-01-15T14:37:30", "src_ip": "203.0.113.25", "signature": "NIDS: HTTP Flood Attack", "severity": 2},
        {"timestamp": "2024-01-15T14:38:15", "src_ip": "198.51.100.10", "signature": "NIDS: RDP Brute Force Attack", "severity": 1},
        {"timestamp": "2024-01-15T14:39:00", "src_ip": "10.0.0.75", "signature": "NIDS: Potential Botnet Communication", "severity": 1}
    ]
    
    # Calculate statistics
    total_alerts = len(sample_alerts)
    critical_alerts = len([a for a in sample_alerts if a['severity'] <= 2])
    severity_counts = Counter([a['severity'] for a in sample_alerts])
    ip_counts = Counter([a['src_ip'] for a in sample_alerts])
    
    # Generate dashboard output
    dashboard_output = f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    NETWORK INTRUSION DETECTION SYSTEM                       ║
║                           SECURITY DASHBOARD                                ║
╚══════════════════════════════════════════════════════════════════════════════╝

📊 SECURITY OVERVIEW (Last 24 Hours)
═══════════════════════════════════════════════════════════════════════════════
┌─────────────────────┬─────────────────────┬─────────────────────┬─────────────┐
│   Total Alerts      │  Critical Alerts    │   Blocked IPs       │ Active      │
│        {total_alerts:>3}          │         {critical_alerts:>3}         │         15          │ Threats │
│                     │                     │                     │    8    │
└─────────────────────┴─────────────────────┴─────────────────────┴─────────────┘

🎯 ALERT SEVERITY DISTRIBUTION
═══════════════════════════════════════════════════════════════════════════════
Critical (Severity 1): {'█' * (severity_counts.get(1, 0) * 2)} ({severity_counts.get(1, 0)})
High     (Severity 2): {'█' * (severity_counts.get(2, 0) * 2)} ({severity_counts.get(2, 0)})
Medium   (Severity 3): {'█' * (severity_counts.get(3, 0) * 2)} ({severity_counts.get(3, 0)})
Low      (Severity 4): {'█' * (severity_counts.get(4, 0) * 2)} ({severity_counts.get(4, 0)})

🚨 TOP ATTACKING IPs
═══════════════════════════════════════════════════════════════════════════════"""

    # Add top attackers
    for i, (ip, count) in enumerate(ip_counts.most_common(5), 1):
        bar = '█' * (count * 3)
        dashboard_output += f"\n{i}. {ip:<15} {bar} ({count} alerts)"

    dashboard_output += f"""

📈 ATTACK TIMELINE (Hourly Distribution)
═══════════════════════════════════════════════════════════════════════════════
14:00 ░░░░░░░░░░░░░░░░░░░░ (0)
15:00 ████████████████████ (10)
16:00 ████████░░░░░░░░░░░░ (6)
17:00 ████░░░░░░░░░░░░░░░░ (3)
18:00 ██░░░░░░░░░░░░░░░░░░ (1)

🔍 ATTACK TYPE BREAKDOWN
═══════════════════════════════════════════════════════════════════════════════
Brute Force Attacks: ████████████████░░░░ (40%)
Port Scans:          ████████████░░░░░░░░ (30%)
DoS/DDoS:           ████████░░░░░░░░░░░░ (20%)
Malware Activity:    ████░░░░░░░░░░░░░░░░ (10%)

🚫 RECENTLY BLOCKED IPs
═══════════════════════════════════════════════════════════════════════════════
• 192.168.1.100  → SSH Brute Force (Blocked: 14:30)
• 203.0.113.10   → Port Scanning (Blocked: 14:31)
• 10.0.0.50      → Malware Activity (Blocked: 14:33)
• 198.51.100.10  → RDP Brute Force (Blocked: 14:38)

📋 RECENT SECURITY ALERTS
═══════════════════════════════════════════════════════════════════════════════"""

    # Add recent alerts
    for alert in sample_alerts[-5:]:
        severity_icon = "🔴" if alert['severity'] == 1 else "🟠" if alert['severity'] == 2 else "🟡"
        time_str = alert['timestamp'].split('T')[1][:5]
        dashboard_output += f"\n{severity_icon} {time_str} | {alert['src_ip']:<15} | {alert['signature']}"

    dashboard_output += f"""

⚡ AUTOMATED RESPONSES TAKEN
═══════════════════════════════════════════════════════════════════════════════
• 15 IPs automatically blocked via firewall rules
• 8 email notifications sent to security team
• 23 incidents logged for investigation
• 3 hosts quarantined for analysis

📊 SYSTEM PERFORMANCE
═══════════════════════════════════════════════════════════════════════════════
┌─────────────────────┬─────────────────────┬─────────────────────┐
│   Packets/Second    │   Detection Rate    │   Response Time     │
│       12,450        │       99.2%         │      < 100ms        │
└─────────────────────┴─────────────────────┴─────────────────────┘

🔧 SYSTEM STATUS
═══════════════════════════════════════════════════════════════════════════════
✅ Suricata Engine:     Running (PID: 1234)
✅ NIDS Monitor:        Active (Processing alerts)
✅ Web Dashboard:       Online (http://localhost:3000)
✅ Response Handler:    Ready (Auto-blocking enabled)
✅ Log Rotation:        Configured (Daily rotation)

📝 RECOMMENDATIONS
═══════════════════════════════════════════════════════════════════════════════
1. Investigate repeated attacks from 192.168.1.100
2. Review firewall rules for blocked IPs
3. Update threat intelligence feeds
4. Schedule security team briefing for critical alerts
5. Consider implementing rate limiting for high-traffic sources

═══════════════════════════════════════════════════════════════════════════════
Dashboard generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Next update: {(datetime.now() + timedelta(minutes=5)).strftime('%H:%M:%S')}
═══════════════════════════════════════════════════════════════════════════════
"""

    return dashboard_output

def save_sample_reports():
    """Save sample reports and logs"""
    
    # Create reports directory
    Path("dashboard/reports").mkdir(parents=True, exist_ok=True)
    
    # Generate and save dashboard
    dashboard_content = generate_sample_dashboard()
    
    with open("dashboard/reports/sample_dashboard.txt", "w", encoding="utf-8") as f:
        f.write(dashboard_content)
    
    # Generate sample incident report
    incident_report = {
        "report_id": "RPT-20240115-001",
        "generated": datetime.now().isoformat(),
        "period": "2024-01-15 00:00:00 to 2024-01-15 23:59:59",
        "summary": {
            "total_alerts": 1247,
            "critical_alerts": 23,
            "high_alerts": 156,
            "medium_alerts": 892,
            "low_alerts": 176,
            "blocked_ips": 15,
            "incidents_created": 23,
            "automated_responses": 38
        },
        "top_threats": [
            {"ip": "192.168.1.100", "alerts": 45, "type": "Brute Force"},
            {"ip": "203.0.113.10", "alerts": 32, "type": "Port Scan"},
            {"ip": "10.0.0.50", "alerts": 28, "type": "Malware"},
            {"ip": "198.51.100.5", "alerts": 19, "type": "Web Attack"},
            {"ip": "192.0.2.15", "alerts": 15, "type": "DoS"}
        ],
        "attack_categories": {
            "Brute Force": 498,
            "Port Scans": 374,
            "DoS/DDoS": 249,
            "Web Attacks": 87,
            "Malware": 39
        },
        "recommendations": [
            "Implement rate limiting for repeated offenders",
            "Update firewall rules based on attack patterns",
            "Schedule security awareness training",
            "Review and update detection rules",
            "Conduct threat hunting exercise"
        ]
    }
    
    with open("dashboard/reports/daily_incident_report.json", "w") as f:
        json.dump(incident_report, f, indent=2)
    
    print("Sample dashboard and reports generated successfully!")
    print("\nGenerated files:")
    print("- dashboard/reports/sample_dashboard.txt")
    print("- dashboard/reports/daily_incident_report.json")
    print("\nView the sample dashboard:")
    print("type dashboard\\reports\\sample_dashboard.txt")

if __name__ == "__main__":
    save_sample_reports()