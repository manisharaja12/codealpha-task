#!/usr/bin/env python3
"""
NIDS Dashboard - Real-time visualization
"""

import json
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import pandas as pd
from collections import Counter
import seaborn as sns
from pathlib import Path
import threading
import time

class NIDSDashboard:
    def __init__(self):
        self.setup_style()
        self.data_path = Path("../logs")
        
    def setup_style(self):
        """Setup matplotlib style"""
        plt.style.use('dark_background')
        sns.set_palette("husl")
        
    def load_alert_data(self, hours=24):
        """Load alert data from the last N hours"""
        eve_log = self.data_path / "eve.json"
        
        if not eve_log.exists():
            return []
        
        alerts = []
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        try:
            with open(eve_log, 'r') as f:
                for line in f:
                    try:
                        data = json.loads(line.strip())
                        if data.get('event_type') == 'alert':
                            timestamp = datetime.fromisoformat(data['timestamp'].replace('Z', '+00:00'))
                            if timestamp >= cutoff_time:
                                alerts.append(data)
                    except (json.JSONDecodeError, KeyError, ValueError):
                        continue
        except FileNotFoundError:
            pass
            
        return alerts
    
    def create_attack_timeline(self, alerts):
        """Create timeline of attacks"""
        if not alerts:
            return None
            
        timestamps = [datetime.fromisoformat(alert['timestamp'].replace('Z', '+00:00')) for alert in alerts]
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Create hourly bins
        df = pd.DataFrame({'timestamp': timestamps})
        df['hour'] = df['timestamp'].dt.floor('H')
        hourly_counts = df.groupby('hour').size()
        
        ax.plot(hourly_counts.index, hourly_counts.values, marker='o', linewidth=2, markersize=6)
        ax.fill_between(hourly_counts.index, hourly_counts.values, alpha=0.3)
        
        ax.set_title('Attack Timeline (Last 24 Hours)', fontsize=16, fontweight='bold')
        ax.set_xlabel('Time', fontsize=12)
        ax.set_ylabel('Number of Alerts', fontsize=12)
        ax.grid(True, alpha=0.3)
        
        # Format x-axis
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
        ax.xaxis.set_major_locator(mdates.HourLocator(interval=2))
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        return fig
    
    def create_severity_distribution(self, alerts):
        """Create severity distribution pie chart"""
        if not alerts:
            return None
            
        severities = [alert.get('alert', {}).get('severity', 3) for alert in alerts]
        severity_counts = Counter(severities)
        
        severity_labels = {1: 'Critical', 2: 'High', 3: 'Medium', 4: 'Low'}
        colors = {1: '#ff4444', 2: '#ff8800', 3: '#ffdd00', 4: '#44ff44'}
        
        labels = [severity_labels.get(sev, f'Severity {sev}') for sev in severity_counts.keys()]
        sizes = list(severity_counts.values())
        colors_list = [colors.get(sev, '#888888') for sev in severity_counts.keys()]
        
        fig, ax = plt.subplots(figsize=(8, 8))
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors_list, 
                                         autopct='%1.1f%%', startangle=90)
        
        ax.set_title('Alert Severity Distribution', fontsize=16, fontweight='bold')
        
        # Enhance text
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        plt.tight_layout()
        return fig
    
    def create_top_attackers(self, alerts, top_n=10):
        """Create top attackers bar chart"""
        if not alerts:
            return None
            
        src_ips = [alert.get('src_ip', 'Unknown') for alert in alerts]
        ip_counts = Counter(src_ips).most_common(top_n)
        
        if not ip_counts:
            return None
            
        ips, counts = zip(*ip_counts)
        
        fig, ax = plt.subplots(figsize=(12, 8))
        bars = ax.barh(range(len(ips)), counts, color='#ff6b6b')
        
        ax.set_yticks(range(len(ips)))
        ax.set_yticklabels(ips)
        ax.set_xlabel('Number of Alerts', fontsize=12)
        ax.set_title(f'Top {top_n} Attacking IPs', fontsize=16, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')
        
        # Add value labels on bars
        for i, (bar, count) in enumerate(zip(bars, counts)):
            ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2, 
                   str(count), va='center', fontweight='bold')
        
        plt.tight_layout()
        return fig
    
    def create_attack_types(self, alerts):
        """Create attack types distribution"""
        if not alerts:
            return None
            
        signatures = [alert.get('alert', {}).get('signature', 'Unknown') for alert in alerts]
        
        # Group similar signatures
        signature_groups = {}
        for sig in signatures:
            if 'port scan' in sig.lower() or 'scan' in sig.lower():
                key = 'Port Scans'
            elif 'brute force' in sig.lower() or 'login' in sig.lower():
                key = 'Brute Force'
            elif 'sql' in sig.lower() or 'injection' in sig.lower():
                key = 'Injection Attacks'
            elif 'dos' in sig.lower() or 'flood' in sig.lower():
                key = 'DoS/DDoS'
            elif 'malware' in sig.lower() or 'trojan' in sig.lower():
                key = 'Malware'
            else:
                key = 'Other'
            
            signature_groups[key] = signature_groups.get(key, 0) + 1
        
        if not signature_groups:
            return None
            
        fig, ax = plt.subplots(figsize=(10, 6))
        
        categories = list(signature_groups.keys())
        counts = list(signature_groups.values())
        
        bars = ax.bar(categories, counts, color=['#ff9999', '#66b3ff', '#99ff99', 
                                               '#ffcc99', '#ff99cc', '#c2c2f0'])
        
        ax.set_title('Attack Types Distribution', fontsize=16, fontweight='bold')
        ax.set_ylabel('Number of Alerts', fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for bar, count in zip(bars, counts):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                   str(count), ha='center', va='bottom', fontweight='bold')
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        return fig
    
    def create_network_heatmap(self, alerts):
        """Create network traffic heatmap"""
        if not alerts:
            return None
            
        # Extract source and destination IPs
        connections = []
        for alert in alerts:
            src_ip = alert.get('src_ip', '')
            dest_ip = alert.get('dest_ip', '')
            if src_ip and dest_ip:
                connections.append((src_ip, dest_ip))
        
        if not connections:
            return None
            
        # Create connection matrix for top IPs
        all_ips = set()
        for src, dest in connections:
            all_ips.add(src)
            all_ips.add(dest)
        
        top_ips = list(all_ips)[:10]  # Limit to top 10 for readability
        
        matrix = [[0 for _ in top_ips] for _ in top_ips]
        
        for src, dest in connections:
            if src in top_ips and dest in top_ips:
                src_idx = top_ips.index(src)
                dest_idx = top_ips.index(dest)
                matrix[src_idx][dest_idx] += 1
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        im = ax.imshow(matrix, cmap='Reds', aspect='auto')
        
        ax.set_xticks(range(len(top_ips)))
        ax.set_yticks(range(len(top_ips)))
        ax.set_xticklabels(top_ips, rotation=45, ha='right')
        ax.set_yticklabels(top_ips)
        
        ax.set_xlabel('Destination IP', fontsize=12)
        ax.set_ylabel('Source IP', fontsize=12)
        ax.set_title('Network Traffic Heatmap', fontsize=16, fontweight='bold')
        
        # Add colorbar
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Number of Connections', fontsize=12)
        
        plt.tight_layout()
        return fig
    
    def generate_dashboard(self, save_path="dashboard/reports"):
        """Generate complete dashboard"""
        print("Generating NIDS Dashboard...")
        
        # Load data
        alerts = self.load_alert_data(24)
        
        if not alerts:
            print("No alert data found. Generating sample dashboard...")
            alerts = self.generate_sample_data()
        
        # Create output directory
        Path(save_path).mkdir(parents=True, exist_ok=True)
        
        # Generate all charts
        charts = {
            'timeline': self.create_attack_timeline(alerts),
            'severity': self.create_severity_distribution(alerts),
            'attackers': self.create_top_attackers(alerts),
            'attack_types': self.create_attack_types(alerts),
            'heatmap': self.create_network_heatmap(alerts)
        }
        
        # Save charts
        for name, fig in charts.items():
            if fig:
                fig.savefig(f"{save_path}/{name}.png", dpi=300, bbox_inches='tight')
                plt.close(fig)
                print(f"Saved {name}.png")
        
        # Generate summary report
        self.generate_summary_report(alerts, save_path)
        
        print(f"Dashboard generated successfully in {save_path}/")
    
    def generate_sample_data(self):
        """Generate sample alert data for demonstration"""
        sample_alerts = []
        base_time = datetime.now() - timedelta(hours=24)
        
        sample_signatures = [
            "NIDS: Port Scan Detected",
            "NIDS: SSH Brute Force Attack",
            "NIDS: SQL Injection Attempt",
            "NIDS: HTTP Flood Attack",
            "NIDS: Malware Communication"
        ]
        
        sample_ips = [
            "192.168.1.100", "10.0.0.50", "172.16.1.25",
            "203.0.113.10", "198.51.100.5"
        ]
        
        for i in range(100):
            alert_time = base_time + timedelta(minutes=i*14.4)
            alert = {
                'timestamp': alert_time.isoformat(),
                'event_type': 'alert',
                'src_ip': sample_ips[i % len(sample_ips)],
                'dest_ip': '192.168.1.10',
                'alert': {
                    'signature': sample_signatures[i % len(sample_signatures)],
                    'severity': (i % 4) + 1,
                    'category': 'Attempted Information Leak'
                }
            }
            sample_alerts.append(alert)
        
        return sample_alerts
    
    def generate_summary_report(self, alerts, save_path):
        """Generate text summary report"""
        total_alerts = len(alerts)
        
        if total_alerts == 0:
            return
        
        # Calculate statistics
        severities = [alert.get('alert', {}).get('severity', 3) for alert in alerts]
        severity_counts = Counter(severities)
        
        src_ips = [alert.get('src_ip') for alert in alerts if alert.get('src_ip')]
        top_attackers = Counter(src_ips).most_common(5)
        
        report = f"""
NIDS Security Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

SUMMARY
=======
Total Alerts (24h): {total_alerts}
Critical Alerts: {severity_counts.get(1, 0)}
High Severity: {severity_counts.get(2, 0)}
Medium Severity: {severity_counts.get(3, 0)}
Low Severity: {severity_counts.get(4, 0)}

TOP ATTACKERS
=============
"""
        
        for i, (ip, count) in enumerate(top_attackers, 1):
            report += f"{i}. {ip}: {count} alerts\n"
        
        report += f"""

RECOMMENDATIONS
===============
1. Investigate top attacking IPs for potential blocking
2. Review critical and high severity alerts immediately
3. Update firewall rules based on attack patterns
4. Consider implementing rate limiting for high-traffic sources
5. Schedule regular security assessments

Report saved to: {save_path}/summary_report.txt
"""
        
        with open(f"{save_path}/summary_report.txt", 'w') as f:
            f.write(report)

if __name__ == "__main__":
    dashboard = NIDSDashboard()
    dashboard.generate_dashboard()