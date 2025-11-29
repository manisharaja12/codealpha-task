#!/usr/bin/env python3
"""
NIDS Continuous Runner - Minimal Dependencies
"""

import time
import threading
import json
import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO

app = Flask(__name__)
app.config['SECRET_KEY'] = 'nids_key'
socketio = SocketIO(app, cors_allowed_origins="*")

class NIDSCore:
    def __init__(self):
        self.running = True
        self.setup_db()
        self.create_initial_data()
        
    def setup_db(self):
        Path("logs").mkdir(exist_ok=True)
        conn = sqlite3.connect("logs/nids.db")
        cursor = conn.cursor()
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY,
            timestamp TEXT,
            src_ip TEXT,
            signature TEXT,
            severity INTEGER
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS blocked_ips (
            id INTEGER PRIMARY KEY,
            ip_address TEXT UNIQUE,
            blocked_at TEXT
        )''')
        
        conn.commit()
        conn.close()
    
    def create_initial_data(self):
        """Create some initial alerts"""
        alerts = [
            ('192.168.1.100', 'Port Scan Detected', 2),
            ('10.0.0.50', 'SSH Brute Force', 1),
            ('172.16.0.25', 'Suspicious HTTP', 3),
            ('203.0.113.45', 'Malware Communication', 1),
            ('198.51.100.30', 'DDoS Pattern', 2)
        ]
        
        conn = sqlite3.connect("logs/nids.db")
        cursor = conn.cursor()
        
        for i, (ip, sig, sev) in enumerate(alerts):
            timestamp = (datetime.now() - timedelta(minutes=i*10)).isoformat()
            cursor.execute('''INSERT OR IGNORE INTO alerts 
                (timestamp, src_ip, signature, severity) VALUES (?, ?, ?, ?)''',
                (timestamp, ip, f'NIDS: {sig}', sev))
        
        conn.commit()
        conn.close()
        print("Initial alerts created")
    
    def add_alert(self, src_ip, signature, severity):
        conn = sqlite3.connect("logs/nids.db")
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        cursor.execute('''INSERT INTO alerts 
            (timestamp, src_ip, signature, severity) VALUES (?, ?, ?, ?)''',
            (timestamp, src_ip, signature, severity))
        
        conn.commit()
        conn.close()
        
        alert_data = {
            'timestamp': timestamp,
            'src_ip': src_ip,
            'signature': signature,
            'severity': severity
        }
        
        socketio.emit('new_alert', alert_data)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Alert: {signature} from {src_ip}")

nids = NIDSCore()

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/stats')
def stats():
    conn = sqlite3.connect("logs/nids.db")
    cursor = conn.cursor()
    
    yesterday = (datetime.now() - timedelta(days=1)).isoformat()
    
    cursor.execute('SELECT COUNT(*) FROM alerts WHERE timestamp > ?', (yesterday,))
    total = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM alerts WHERE timestamp > ? AND severity <= 2', (yesterday,))
    critical = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM blocked_ips')
    blocked = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(DISTINCT src_ip) FROM alerts WHERE timestamp > ?', 
                  ((datetime.now() - timedelta(hours=1)).isoformat(),))
    threats = cursor.fetchone()[0]
    
    conn.close()
    
    return jsonify({
        'total_alerts': total,
        'critical_alerts': critical,
        'blocked_ips': blocked,
        'active_threats': threats
    })

@app.route('/api/alerts')
def alerts():
    limit = request.args.get('limit', 20, type=int)
    
    conn = sqlite3.connect("logs/nids.db")
    cursor = conn.cursor()
    
    cursor.execute('''SELECT timestamp, src_ip, signature, severity 
        FROM alerts ORDER BY timestamp DESC LIMIT ?''', (limit,))
    
    result = []
    for row in cursor.fetchall():
        result.append({
            'timestamp': row[0],
            'src_ip': row[1],
            'signature': row[2],
            'severity': row[3]
        })
    
    conn.close()
    return jsonify(result)

@app.route('/api/alerts/severity')
def severity():
    conn = sqlite3.connect("logs/nids.db")
    cursor = conn.cursor()
    
    yesterday = (datetime.now() - timedelta(days=1)).isoformat()
    cursor.execute('''SELECT severity, COUNT(*) FROM alerts 
        WHERE timestamp > ? GROUP BY severity''', (yesterday,))
    
    data = {}
    labels = {1: 'Critical', 2: 'High', 3: 'Medium', 4: 'Low'}
    for row in cursor.fetchall():
        data[labels.get(row[0], f'Level {row[0]}')] = row[1]
    
    conn.close()
    return jsonify(data)

@app.route('/api/alerts/timeline')
def timeline():
    conn = sqlite3.connect("logs/nids.db")
    cursor = conn.cursor()
    
    yesterday = (datetime.now() - timedelta(days=1)).isoformat()
    cursor.execute('''SELECT datetime(timestamp, 'localtime') as hour, COUNT(*)
        FROM alerts WHERE timestamp > ? 
        GROUP BY datetime(timestamp, 'localtime', 'start of hour')
        ORDER BY hour''', (yesterday,))
    
    result = []
    for row in cursor.fetchall():
        result.append({'time': row[0], 'count': row[1]})
    
    conn.close()
    return jsonify(result)

@app.route('/api/block_ip', methods=['POST'])
def block_ip():
    data = request.get_json()
    ip = data.get('ip_address')
    
    if not ip:
        return jsonify({'error': 'IP required'}), 400
    
    conn = sqlite3.connect("logs/nids.db")
    cursor = conn.cursor()
    
    try:
        cursor.execute('INSERT INTO blocked_ips (ip_address, blocked_at) VALUES (?, ?)',
                      (ip, datetime.now().isoformat()))
        conn.commit()
        return jsonify({'success': True, 'message': f'IP {ip} blocked'})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'IP already blocked'}), 400
    finally:
        conn.close()

def generate_alerts():
    """Generate continuous alerts"""
    attacks = [
        'Port Scan Detected', 'SSH Brute Force', 'SQL Injection',
        'XSS Attack', 'DDoS Pattern', 'Malware Communication',
        'File Transfer Anomaly', 'Unauthorized Access'
    ]
    
    ips = ['192.168.1.100', '10.0.0.50', '172.16.0.25', '203.0.113.45', '198.51.100.30']
    
    while nids.running:
        try:
            ip = random.choice(ips)
            attack = random.choice(attacks)
            severity = random.randint(1, 4)
            
            nids.add_alert(ip, f'NIDS: {attack}', severity)
            
            # Wait 15-45 seconds
            time.sleep(random.randint(15, 45))
            
        except Exception as e:
            print(f"Alert generation error: {e}")
            time.sleep(30)

def main():
    print("=" * 60)
    print("NETWORK INTRUSION DETECTION SYSTEM")
    print("Continuous Monitoring Mode")
    print("=" * 60)
    print(f"Started at: {datetime.now()}")
    print("Dashboard: http://localhost:3000")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    # Start alert generation
    alert_thread = threading.Thread(target=generate_alerts, daemon=True)
    alert_thread.start()
    
    try:
        socketio.run(app, host='0.0.0.0', port=3000, debug=False, allow_unsafe_werkzeug=True)
    except KeyboardInterrupt:
        print("\nStopping NIDS...")
        nids.running = False
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())