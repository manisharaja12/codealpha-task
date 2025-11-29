#!/usr/bin/env python3
"""
Simple NIDS - Continuous Running Version
"""

import os
import sys
import time
import threading
import json
import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO

# Create Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'nids_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*")

class SimpleDashboard:
    def __init__(self):
        self.setup_database()
        self.running = True
        
    def setup_database(self):
        """Setup SQLite database"""
        Path("logs").mkdir(exist_ok=True)
        self.db_path = "logs/dashboard.db"
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                src_ip TEXT,
                dest_ip TEXT,
                signature TEXT,
                severity INTEGER,
                category TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS blocked_ips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip_address TEXT UNIQUE,
                blocked_at TEXT,
                reason TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_alert(self, alert_data):
        """Add new alert"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO alerts (timestamp, src_ip, dest_ip, signature, severity, category)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            alert_data['timestamp'],
            alert_data['src_ip'],
            alert_data['dest_ip'],
            alert_data['signature'],
            alert_data['severity'],
            alert_data['category']
        ))
        
        conn.commit()
        conn.close()
        
        # Emit to dashboard
        socketio.emit('new_alert', alert_data)
        print(f"Alert: {alert_data['signature']} from {alert_data['src_ip']}")

# Global dashboard instance
dashboard = SimpleDashboard()

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/stats')
def get_stats():
    """Get statistics"""
    conn = sqlite3.connect(dashboard.db_path)
    cursor = conn.cursor()
    
    yesterday = (datetime.now() - timedelta(days=1)).isoformat()
    
    cursor.execute('SELECT COUNT(*) FROM alerts WHERE timestamp > ?', (yesterday,))
    total_alerts = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM alerts WHERE timestamp > ? AND severity <= 2', (yesterday,))
    critical_alerts = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM blocked_ips')
    blocked_ips = cursor.fetchone()[0]
    
    last_hour = (datetime.now() - timedelta(hours=1)).isoformat()
    cursor.execute('SELECT COUNT(DISTINCT src_ip) FROM alerts WHERE timestamp > ?', (last_hour,))
    active_threats = cursor.fetchone()[0]
    
    conn.close()
    
    return jsonify({
        'total_alerts': total_alerts,
        'critical_alerts': critical_alerts,
        'blocked_ips': blocked_ips,
        'active_threats': active_threats
    })

@app.route('/api/alerts')
def get_alerts():
    """Get recent alerts"""
    limit = request.args.get('limit', 20, type=int)
    
    conn = sqlite3.connect(dashboard.db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT timestamp, src_ip, dest_ip, signature, severity, category
        FROM alerts
        ORDER BY timestamp DESC
        LIMIT ?
    ''', (limit,))
    
    alerts = []
    for row in cursor.fetchall():
        alerts.append({
            'timestamp': row[0],
            'src_ip': row[1],
            'dest_ip': row[2],
            'signature': row[3],
            'severity': row[4],
            'category': row[5]
        })
    
    conn.close()
    return jsonify(alerts)

@app.route('/api/alerts/severity')
def get_alerts_by_severity():
    """Get alerts by severity"""
    conn = sqlite3.connect(dashboard.db_path)
    cursor = conn.cursor()
    
    yesterday = (datetime.now() - timedelta(days=1)).isoformat()
    cursor.execute('''
        SELECT severity, COUNT(*) 
        FROM alerts 
        WHERE timestamp > ? 
        GROUP BY severity
    ''', (yesterday,))
    
    severity_data = {}
    for row in cursor.fetchall():
        severity_labels = {1: 'Critical', 2: 'High', 3: 'Medium', 4: 'Low'}
        severity_data[severity_labels.get(row[0], f'Severity {row[0]}')] = row[1]
    
    conn.close()
    return jsonify(severity_data)

@app.route('/api/alerts/timeline')
def get_alerts_timeline():
    """Get alerts timeline"""
    conn = sqlite3.connect(dashboard.db_path)
    cursor = conn.cursor()
    
    yesterday = (datetime.now() - timedelta(days=1)).isoformat()
    cursor.execute('''
        SELECT datetime(timestamp, 'localtime') as hour, COUNT(*)
        FROM alerts 
        WHERE timestamp > ?
        GROUP BY datetime(timestamp, 'localtime', 'start of hour')
        ORDER BY hour
    ''', (yesterday,))
    
    timeline_data = []
    for row in cursor.fetchall():
        timeline_data.append({
            'time': row[0],
            'count': row[1]
        })
    
    conn.close()
    return jsonify(timeline_data)

@app.route('/api/block_ip', methods=['POST'])
def block_ip():
    """Block an IP address"""
    data = request.get_json()
    ip_address = data.get('ip_address')
    reason = data.get('reason', 'Blocked from dashboard')
    
    if not ip_address:
        return jsonify({'error': 'IP address required'}), 400
    
    conn = sqlite3.connect(dashboard.db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO blocked_ips (ip_address, blocked_at, reason)
            VALUES (?, ?, ?)
        ''', (ip_address, datetime.now().isoformat(), reason))
        
        conn.commit()
        return jsonify({'success': True, 'message': f'IP {ip_address} blocked'})
        
    except sqlite3.IntegrityError:
        return jsonify({'error': 'IP already blocked'}), 400
    finally:
        conn.close()

def generate_sample_alerts():
    """Generate continuous sample alerts"""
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
    
    # Create initial alerts
    for i in range(5):
        alert = {
            'timestamp': (datetime.now() - timedelta(minutes=i*5)).isoformat(),
            'src_ip': random.choice(source_ips),
            'dest_ip': '192.168.1.10',
            'signature': f'NIDS: {random.choice(attack_types)}',
            'severity': random.randint(1, 4),
            'category': 'Automated Detection'
        }
        dashboard.add_alert(alert)
    
    # Continue generating alerts
    while dashboard.running:
        try:
            alert = {
                'timestamp': datetime.now().isoformat(),
                'src_ip': random.choice(source_ips),
                'dest_ip': '192.168.1.10',
                'signature': f'NIDS: {random.choice(attack_types)}',
                'severity': random.randint(1, 4),
                'category': 'Live Detection'
            }
            
            dashboard.add_alert(alert)
            
            # Wait 30-90 seconds for next alert
            time.sleep(random.randint(30, 90))
            
        except Exception as e:
            print(f"Alert generation error: {e}")
            time.sleep(30)

def main():
    print("=" * 50)
    print("Network Intrusion Detection System")
    print("Simple Continuous Version")
    print("=" * 50)
    
    # Start alert generation in background
    alert_thread = threading.Thread(target=generate_sample_alerts, daemon=True)
    alert_thread.start()
    
    print("Starting NIDS Dashboard...")
    print("Dashboard URL: http://localhost:3000")
    print("Press Ctrl+C to stop")
    
    try:
        socketio.run(app, host='0.0.0.0', port=3000, debug=False, allow_unsafe_werkzeug=True)
    except KeyboardInterrupt:
        print("\nStopping NIDS...")
        dashboard.running = False
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()