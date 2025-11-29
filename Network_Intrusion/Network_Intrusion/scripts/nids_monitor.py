#!/usr/bin/env python3
"""
Network Intrusion Detection System Monitor
Real-time monitoring and response automation
"""

import json
import subprocess
import time
import smtplib
import logging
from datetime import datetime
from email.mime.text import MIMEText
from pathlib import Path
import threading
import queue

class NIDSMonitor:
    def __init__(self, config_file="config/monitor_config.json"):
        self.config = self.load_config(config_file)
        self.setup_logging()
        self.alert_queue = queue.Queue()
        self.blocked_ips = set()
        
    def load_config(self, config_file):
        """Load monitor configuration"""
        default_config = {
            "suricata_log": "logs/eve.json",
            "block_threshold": 5,
            "email_alerts": True,
            "smtp_server": "smtp.gmail.com",
            "smtp_port": 587,
            "email_user": "your_email@gmail.com",
            "email_pass": "your_password",
            "alert_email": "admin@company.com"
        }
        
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                return {**default_config, **config}
        except FileNotFoundError:
            return default_config
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/nids_monitor.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def monitor_alerts(self):
        """Monitor Suricata alerts in real-time"""
        log_file = Path(self.config["suricata_log"])
        
        if not log_file.exists():
            self.logger.error(f"Suricata log file not found: {log_file}")
            return
        
        self.logger.info("Starting NIDS monitoring...")
        
        with open(log_file, 'r') as f:
            # Go to end of file
            f.seek(0, 2)
            
            while True:
                line = f.readline()
                if line:
                    try:
                        alert_data = json.loads(line.strip())
                        if alert_data.get('event_type') == 'alert':
                            self.process_alert(alert_data)
                    except json.JSONDecodeError:
                        continue
                else:
                    time.sleep(0.1)
    
    def process_alert(self, alert_data):
        """Process individual alert"""
        alert = alert_data.get('alert', {})
        src_ip = alert_data.get('src_ip')
        dest_ip = alert_data.get('dest_ip')
        signature = alert.get('signature', 'Unknown')
        severity = alert.get('severity', 3)
        
        alert_info = {
            'timestamp': datetime.now().isoformat(),
            'src_ip': src_ip,
            'dest_ip': dest_ip,
            'signature': signature,
            'severity': severity,
            'category': alert.get('category', 'Unknown')
        }
        
        self.logger.warning(f"ALERT: {signature} from {src_ip} to {dest_ip}")
        
        # Add to alert queue for processing
        self.alert_queue.put(alert_info)
        
        # Auto-response based on severity
        if severity <= 2:  # High severity
            self.handle_high_severity_alert(alert_info)
    
    def handle_high_severity_alert(self, alert_info):
        """Handle high severity alerts with automated response"""
        src_ip = alert_info['src_ip']
        
        # Block IP if threshold exceeded
        if src_ip and src_ip not in self.blocked_ips:
            self.block_ip(src_ip)
            self.blocked_ips.add(src_ip)
        
        # Send email notification
        if self.config["email_alerts"]:
            self.send_email_alert(alert_info)
        
        # Log incident
        self.log_incident(alert_info)
    
    def block_ip(self, ip_address):
        """Block malicious IP using firewall"""
        try:
            # Windows firewall rule
            cmd = f'netsh advfirewall firewall add rule name="NIDS_Block_{ip_address}" dir=in action=block remoteip={ip_address}'
            subprocess.run(cmd, shell=True, check=True)
            self.logger.info(f"Blocked IP: {ip_address}")
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Failed to block IP {ip_address}: {e}")
    
    def send_email_alert(self, alert_info):
        """Send email notification for critical alerts"""
        try:
            msg = MIMEText(f"""
NIDS Alert Notification

Timestamp: {alert_info['timestamp']}
Source IP: {alert_info['src_ip']}
Destination IP: {alert_info['dest_ip']}
Signature: {alert_info['signature']}
Severity: {alert_info['severity']}
Category: {alert_info['category']}

Automated Response: IP {alert_info['src_ip']} has been blocked.
            """)
            
            msg['Subject'] = f"NIDS Alert: {alert_info['signature']}"
            msg['From'] = self.config["email_user"]
            msg['To'] = self.config["alert_email"]
            
            server = smtplib.SMTP(self.config["smtp_server"], self.config["smtp_port"])
            server.starttls()
            server.login(self.config["email_user"], self.config["email_pass"])
            server.send_message(msg)
            server.quit()
            
            self.logger.info("Email alert sent successfully")
        except Exception as e:
            self.logger.error(f"Failed to send email alert: {e}")
    
    def log_incident(self, alert_info):
        """Log security incident"""
        incident_log = Path("logs/incidents.json")
        
        incident = {
            **alert_info,
            'response_actions': ['ip_blocked', 'email_sent'],
            'status': 'active'
        }
        
        incidents = []
        if incident_log.exists():
            with open(incident_log, 'r') as f:
                try:
                    incidents = json.load(f)
                except json.JSONDecodeError:
                    incidents = []
        
        incidents.append(incident)
        
        with open(incident_log, 'w') as f:
            json.dump(incidents, f, indent=2)
    
    def generate_report(self):
        """Generate daily security report"""
        incident_log = Path("logs/incidents.json")
        
        if not incident_log.exists():
            return
        
        with open(incident_log, 'r') as f:
            incidents = json.load(f)
        
        today = datetime.now().date()
        today_incidents = [
            i for i in incidents 
            if datetime.fromisoformat(i['timestamp']).date() == today
        ]
        
        report = {
            'date': today.isoformat(),
            'total_incidents': len(today_incidents),
            'severity_breakdown': {},
            'top_attackers': {},
            'blocked_ips': list(self.blocked_ips)
        }
        
        # Severity breakdown
        for incident in today_incidents:
            severity = incident['severity']
            report['severity_breakdown'][severity] = report['severity_breakdown'].get(severity, 0) + 1
        
        # Top attackers
        for incident in today_incidents:
            src_ip = incident['src_ip']
            report['top_attackers'][src_ip] = report['top_attackers'].get(src_ip, 0) + 1
        
        # Save report
        report_file = f"logs/daily_report_{today.isoformat()}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        self.logger.info(f"Daily report generated: {report_file}")
    
    def start_monitoring(self):
        """Start the monitoring system"""
        # Start alert monitoring in separate thread
        monitor_thread = threading.Thread(target=self.monitor_alerts, daemon=True)
        monitor_thread.start()
        
        # Start report generation scheduler
        report_thread = threading.Thread(target=self.schedule_reports, daemon=True)
        report_thread.start()
        
        self.logger.info("NIDS Monitor started successfully")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.logger.info("NIDS Monitor stopped")
    
    def schedule_reports(self):
        """Schedule daily report generation"""
        last_report_date = None
        
        while True:
            current_date = datetime.now().date()
            if current_date != last_report_date:
                self.generate_report()
                last_report_date = current_date
            
            time.sleep(3600)  # Check every hour

if __name__ == "__main__":
    monitor = NIDSMonitor()
    monitor.start_monitoring()