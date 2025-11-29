#!/usr/bin/env python3
"""
Network Intrusion Detection System - Main Runner
Continuous monitoring and dashboard system
"""

import os
import sys
import time
import threading
import subprocess
import signal
from pathlib import Path
import logging

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from dashboard.web_dashboard import DashboardData, socketio, app
from scripts.nids_monitor import NIDSMonitor

class NIDSRunner:
    def __init__(self):
        self.setup_logging()
        self.running = True
        self.processes = []
        
    def setup_logging(self):
        """Setup logging for the main runner"""
        Path("logs").mkdir(exist_ok=True)
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/nids_runner.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('NIDSRunner')
    
    def create_sample_data(self):
        """Create sample data for demonstration"""
        from datetime import datetime, timedelta
        import json
        
        # Create sample alerts
        dashboard_data = DashboardData()
        
        sample_alerts = [
            {
                'timestamp': datetime.now().isoformat(),
                'src_ip': '192.168.1.100',
                'dest_ip': '192.168.1.10',
                'signature': 'NIDS: Port Scan Detected',
                'severity': 2,
                'category': 'Attempted Information Leak'
            },
            {
                'timestamp': (datetime.now() - timedelta(minutes=5)).isoformat(),
                'src_ip': '10.0.0.50',
                'dest_ip': '192.168.1.10',
                'signature': 'NIDS: SSH Brute Force Attack',
                'severity': 1,
                'category': 'Attempted Administrator Privilege Gain'
            },
            {
                'timestamp': (datetime.now() - timedelta(minutes=10)).isoformat(),
                'src_ip': '172.16.0.25',
                'dest_ip': '192.168.1.15',
                'signature': 'NIDS: Suspicious HTTP Request',
                'severity': 3,
                'category': 'Web Application Attack'
            }
        ]
        
        for alert in sample_alerts:
            dashboard_data.add_alert(alert)
        
        self.logger.info("Sample data created for demonstration")
    
    def start_dashboard(self):
        """Start the web dashboard"""
        def run_dashboard():
            try:
                self.logger.info("Starting Web Dashboard on http://localhost:3000")
                socketio.run(app, host='0.0.0.0', port=3000, debug=False, allow_unsafe_werkzeug=True)
            except Exception as e:
                self.logger.error(f"Dashboard error: {e}")
        
        dashboard_thread = threading.Thread(target=run_dashboard, daemon=True)
        dashboard_thread.start()
        return dashboard_thread
    
    def start_monitor(self):
        """Start the NIDS monitor"""
        def run_monitor():
            try:
                monitor = NIDSMonitor()
                monitor.start_monitoring()
            except Exception as e:
                self.logger.error(f"Monitor error: {e}")
        
        monitor_thread = threading.Thread(target=run_monitor, daemon=True)
        monitor_thread.start()
        return monitor_thread
    
    def generate_continuous_alerts(self):
        """Generate sample alerts continuously for demonstration"""
        def generate_alerts():
            import random
            from datetime import datetime
            
            dashboard_data = DashboardData()
            
            attack_types = [
                'Port Scan Detected',
                'SSH Brute Force Attack',
                'SQL Injection Attempt',
                'Cross-Site Scripting (XSS)',
                'DDoS Attack Pattern',
                'Malware Communication',
                'Suspicious File Transfer',
                'Unauthorized Access Attempt'
            ]
            
            source_ips = [
                '192.168.1.100', '10.0.0.50', '172.16.0.25', 
                '203.0.113.45', '198.51.100.30', '192.0.2.15'
            ]
            
            while self.running:
                try:
                    alert = {
                        'timestamp': datetime.now().isoformat(),
                        'src_ip': random.choice(source_ips),
                        'dest_ip': '192.168.1.10',
                        'signature': f'NIDS: {random.choice(attack_types)}',
                        'severity': random.randint(1, 4),
                        'category': 'Automated Detection'
                    }
                    
                    dashboard_data.add_alert(alert)
                    self.logger.info(f"Generated alert: {alert['signature']} from {alert['src_ip']}")
                    
                    # Wait between 30-120 seconds for next alert
                    time.sleep(random.randint(30, 120))
                    
                except Exception as e:
                    self.logger.error(f"Alert generation error: {e}")
                    time.sleep(30)
        
        alert_thread = threading.Thread(target=generate_alerts, daemon=True)
        alert_thread.start()
        return alert_thread
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.logger.info("Received shutdown signal, stopping NIDS...")
        self.running = False
        sys.exit(0)
    
    def run(self):
        """Main run method"""
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        self.logger.info("=" * 50)
        self.logger.info("Starting Network Intrusion Detection System")
        self.logger.info("=" * 50)
        
        try:
            # Create initial sample data
            self.create_sample_data()
            
            # Start all components
            dashboard_thread = self.start_dashboard()
            monitor_thread = self.start_monitor()
            alert_thread = self.generate_continuous_alerts()
            
            self.logger.info("All NIDS components started successfully!")
            self.logger.info("Dashboard available at: http://localhost:3000")
            self.logger.info("Press Ctrl+C to stop the system")
            
            # Keep the main thread alive
            while self.running:
                time.sleep(1)
                
                # Check if threads are still alive
                if not dashboard_thread.is_alive():
                    self.logger.warning("Dashboard thread died, restarting...")
                    dashboard_thread = self.start_dashboard()
                
                if not monitor_thread.is_alive():
                    self.logger.warning("Monitor thread died, restarting...")
                    monitor_thread = self.start_monitor()
                
                if not alert_thread.is_alive():
                    self.logger.warning("Alert generation thread died, restarting...")
                    alert_thread = self.generate_continuous_alerts()
        
        except KeyboardInterrupt:
            self.logger.info("Shutdown requested by user")
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
        finally:
            self.logger.info("NIDS stopped")

if __name__ == "__main__":
    runner = NIDSRunner()
    runner.run()