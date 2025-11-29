#!/usr/bin/env python3
"""
NIDS Web Dashboard
Real-time web interface for monitoring network security
"""

from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import json
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3

app = Flask(__name__)
app.config['SECRET_KEY'] = 'nids_dashboard_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*")

class DashboardData:
    def __init__(self):
        self.alerts = []
        self.stats = {
            'total_alerts': 0,
            'critical_alerts': 0,
            'blocked_ips': 0,
            'active_threats': 0
        }
        self.setup_database()
        
    def setup_database(self):
        """Setup SQLite database for dashboard data"""
        self.db_path = "logs/dashboard.db"
        Path("logs").mkdir(exist_ok=True)
        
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
                category TEXT,
                status TEXT DEFAULT 'active'
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS blocked_ips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip_address TEXT UNIQUE,
                blocked_at TEXT,
                reason TEXT,
                status TEXT DEFAULT 'active'
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_alert(self, alert_data):
        """Add new alert to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO alerts (timestamp, src_ip, dest_ip, signature, severity, category)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            alert_data.get('timestamp'),
            alert_data.get('src_ip'),
            alert_data.get('dest_ip'),
            alert_data.get('signature'),
            alert_data.get('severity'),
            alert_data.get('category')
        ))
        
        conn.commit()
        conn.close()
        
        # Update stats
        self.update_stats()
        
        # Emit to connected clients
        socketio.emit('new_alert', alert_data)
    
    def get_recent_alerts(self, limit=50):
        """Get recent alerts from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT timestamp, src_ip, dest_ip, signature, severity, category, status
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
                'category': row[5],
                'status': row[6]
            })
        
        conn.close()
        return alerts
    
    def update_stats(self):
        """Update dashboard statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total alerts (last 24 hours)
        yesterday = (datetime.now() - timedelta(days=1)).isoformat()
        cursor.execute('SELECT COUNT(*) FROM alerts WHERE timestamp > ?', (yesterday,))
        self.stats['total_alerts'] = cursor.fetchone()[0]
        
        # Critical alerts (severity 1-2, last 24 hours)
        cursor.execute('SELECT COUNT(*) FROM alerts WHERE timestamp > ? AND severity <= 2', (yesterday,))
        self.stats['critical_alerts'] = cursor.fetchone()[0]
        
        # Blocked IPs
        cursor.execute('SELECT COUNT(*) FROM blocked_ips WHERE status = "active"')
        self.stats['blocked_ips'] = cursor.fetchone()[0]
        
        # Active threats (unique source IPs with alerts in last hour)
        last_hour = (datetime.now() - timedelta(hours=1)).isoformat()
        cursor.execute('SELECT COUNT(DISTINCT src_ip) FROM alerts WHERE timestamp > ?', (last_hour,))
        self.stats['active_threats'] = cursor.fetchone()[0]
        
        conn.close()

dashboard_data = DashboardData()

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/stats')
def get_stats():
    """Get current statistics"""
    dashboard_data.update_stats()
    return jsonify(dashboard_data.stats)

@app.route('/api/alerts')
def get_alerts():
    """Get recent alerts"""
    limit = request.args.get('limit', 50, type=int)
    alerts = dashboard_data.get_recent_alerts(limit)
    return jsonify(alerts)

@app.route('/api/alerts/severity')
def get_alerts_by_severity():
    """Get alerts grouped by severity"""
    conn = sqlite3.connect(dashboard_data.db_path)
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
    """Get alerts timeline for last 24 hours"""
    conn = sqlite3.connect(dashboard_data.db_path)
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

@app.route('/api/top_attackers')
def get_top_attackers():
    """Get top attacking IPs"""
    conn = sqlite3.connect(dashboard_data.db_path)
    cursor = conn.cursor()
    
    yesterday = (datetime.now() - timedelta(days=1)).isoformat()
    cursor.execute('''
        SELECT src_ip, COUNT(*) as count
        FROM alerts 
        WHERE timestamp > ? AND src_ip IS NOT NULL
        GROUP BY src_ip
        ORDER BY count DESC
        LIMIT 10
    ''', (yesterday,))
    
    attackers = []
    for row in cursor.fetchall():
        attackers.append({
            'ip': row[0],
            'count': row[1]
        })
    
    conn.close()
    return jsonify(attackers)

@app.route('/api/block_ip', methods=['POST'])
def block_ip():
    """Block an IP address"""
    data = request.get_json()
    ip_address = data.get('ip_address')
    reason = data.get('reason', 'Manual block from dashboard')
    
    if not ip_address:
        return jsonify({'error': 'IP address required'}), 400
    
    # Add to blocked IPs database
    conn = sqlite3.connect(dashboard_data.db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO blocked_ips (ip_address, blocked_at, reason)
            VALUES (?, ?, ?)
        ''', (ip_address, datetime.now().isoformat(), reason))
        
        conn.commit()
        
        # Here you would call the actual IP blocking function
        # from response_handler import ResponseHandler
        # handler = ResponseHandler()
        # handler.block_ip(ip_address)
        
        return jsonify({'success': True, 'message': f'IP {ip_address} blocked successfully'})
        
    except sqlite3.IntegrityError:
        return jsonify({'error': 'IP already blocked'}), 400
    finally:
        conn.close()

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    emit('status', {'msg': 'Connected to NIDS Dashboard'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')

def create_dashboard_template():
    """Create HTML template for dashboard"""
    template_dir = Path("templates")
    template_dir.mkdir(exist_ok=True)
    
    html_content = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NIDS Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.0.1/socket.io.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #1a1a1a; color: #fff; }
        .header { background: #2d2d2d; padding: 1rem; text-align: center; }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1rem; padding: 1rem; }
        .stat-card { background: #2d2d2d; padding: 1.5rem; border-radius: 8px; text-align: center; }
        .stat-number { font-size: 2rem; font-weight: bold; color: #4CAF50; }
        .stat-label { margin-top: 0.5rem; color: #ccc; }
        .charts-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; padding: 1rem; }
        .chart-container { background: #2d2d2d; padding: 1rem; border-radius: 8px; }
        .alerts-section { padding: 1rem; }
        .alerts-table { width: 100%; background: #2d2d2d; border-radius: 8px; overflow: hidden; }
        .alerts-table th, .alerts-table td { padding: 1rem; text-align: left; border-bottom: 1px solid #444; }
        .alerts-table th { background: #333; }
        .severity-critical { color: #f44336; }
        .severity-high { color: #ff9800; }
        .severity-medium { color: #ffeb3b; }
        .severity-low { color: #4caf50; }
        .block-btn { background: #f44336; color: white; border: none; padding: 0.5rem 1rem; border-radius: 4px; cursor: pointer; }
        .block-btn:hover { background: #d32f2f; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Network Intrusion Detection System Dashboard</h1>
        <p>Real-time Security Monitoring</p>
    </div>

    <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-number" id="total-alerts">0</div>
            <div class="stat-label">Total Alerts (24h)</div>
        </div>
        <div class="stat-card">
            <div class="stat-number" id="critical-alerts">0</div>
            <div class="stat-label">Critical Alerts</div>
        </div>
        <div class="stat-card">
            <div class="stat-number" id="blocked-ips">0</div>
            <div class="stat-label">Blocked IPs</div>
        </div>
        <div class="stat-card">
            <div class="stat-number" id="active-threats">0</div>
            <div class="stat-label">Active Threats</div>
        </div>
    </div>

    <div class="charts-grid">
        <div class="chart-container">
            <h3>Alert Severity Distribution</h3>
            <canvas id="severityChart"></canvas>
        </div>
        <div class="chart-container">
            <h3>Alerts Timeline (24h)</h3>
            <canvas id="timelineChart"></canvas>
        </div>
    </div>

    <div class="alerts-section">
        <h3>Recent Alerts</h3>
        <table class="alerts-table">
            <thead>
                <tr>
                    <th>Time</th>
                    <th>Source IP</th>
                    <th>Signature</th>
                    <th>Severity</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody id="alerts-tbody">
            </tbody>
        </table>
    </div>

    <script>
        const socket = io();
        
        // Initialize charts
        const severityCtx = document.getElementById('severityChart').getContext('2d');
        const timelineCtx = document.getElementById('timelineChart').getContext('2d');
        
        const severityChart = new Chart(severityCtx, {
            type: 'doughnut',
            data: {
                labels: ['Critical', 'High', 'Medium', 'Low'],
                datasets: [{
                    data: [0, 0, 0, 0],
                    backgroundColor: ['#f44336', '#ff9800', '#ffeb3b', '#4caf50']
                }]
            },
            options: { responsive: true, plugins: { legend: { labels: { color: '#fff' } } } }
        });
        
        const timelineChart = new Chart(timelineCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Alerts',
                    data: [],
                    borderColor: '#4CAF50',
                    backgroundColor: 'rgba(76, 175, 80, 0.1)',
                    fill: true
                }]
            },
            options: { 
                responsive: true, 
                scales: { 
                    y: { ticks: { color: '#fff' } }, 
                    x: { ticks: { color: '#fff' } } 
                },
                plugins: { legend: { labels: { color: '#fff' } } }
            }
        });
        
        // Update dashboard data
        function updateDashboard() {
            fetch('/api/stats')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('total-alerts').textContent = data.total_alerts;
                    document.getElementById('critical-alerts').textContent = data.critical_alerts;
                    document.getElementById('blocked-ips').textContent = data.blocked_ips;
                    document.getElementById('active-threats').textContent = data.active_threats;
                });
            
            fetch('/api/alerts/severity')
                .then(response => response.json())
                .then(data => {
                    severityChart.data.datasets[0].data = [
                        data.Critical || 0,
                        data.High || 0,
                        data.Medium || 0,
                        data.Low || 0
                    ];
                    severityChart.update();
                });
            
            fetch('/api/alerts/timeline')
                .then(response => response.json())
                .then(data => {
                    timelineChart.data.labels = data.map(item => new Date(item.time).toLocaleTimeString());
                    timelineChart.data.datasets[0].data = data.map(item => item.count);
                    timelineChart.update();
                });
            
            fetch('/api/alerts?limit=20')
                .then(response => response.json())
                .then(data => {
                    const tbody = document.getElementById('alerts-tbody');
                    tbody.innerHTML = '';
                    
                    data.forEach(alert => {
                        const row = tbody.insertRow();
                        const severityClass = `severity-${['critical', 'high', 'medium', 'low'][alert.severity - 1] || 'low'}`;
                        
                        row.innerHTML = `
                            <td>${new Date(alert.timestamp).toLocaleString()}</td>
                            <td>${alert.src_ip}</td>
                            <td>${alert.signature}</td>
                            <td class="${severityClass}">${['Critical', 'High', 'Medium', 'Low'][alert.severity - 1] || 'Low'}</td>
                            <td><button class="block-btn" onclick="blockIP('${alert.src_ip}')">Block IP</button></td>
                        `;
                    });
                });
        }
        
        function blockIP(ip) {
            if (confirm(`Block IP ${ip}?`)) {
                fetch('/api/block_ip', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ ip_address: ip, reason: 'Blocked from dashboard' })
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        alert(`IP ${ip} blocked successfully`);
                        updateDashboard();
                    } else {
                        alert(`Error: ${data.error}`);
                    }
                });
            }
        }
        
        // Socket events
        socket.on('new_alert', function(data) {
            updateDashboard();
        });
        
        // Initial load and periodic updates
        updateDashboard();
        setInterval(updateDashboard, 30000); // Update every 30 seconds
    </script>
</body>
</html>
    '''
    
    with open(template_dir / "dashboard.html", "w") as f:
        f.write(html_content)

def monitor_suricata_logs():
    """Monitor Suricata logs and update dashboard"""
    eve_log_path = Path("logs/eve.json")
    
    if not eve_log_path.exists():
        # Create sample data for demonstration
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
            }
        ]
        
        for alert in sample_alerts:
            dashboard_data.add_alert(alert)
        
        return
    
    # Monitor real log file
    with open(eve_log_path, 'r') as f:
        f.seek(0, 2)  # Go to end of file
        
        while True:
            line = f.readline()
            if line:
                try:
                    data = json.loads(line.strip())
                    if data.get('event_type') == 'alert':
                        alert_info = {
                            'timestamp': data.get('timestamp'),
                            'src_ip': data.get('src_ip'),
                            'dest_ip': data.get('dest_ip'),
                            'signature': data.get('alert', {}).get('signature'),
                            'severity': data.get('alert', {}).get('severity', 3),
                            'category': data.get('alert', {}).get('category')
                        }
                        dashboard_data.add_alert(alert_info)
                except json.JSONDecodeError:
                    continue
            else:
                time.sleep(1)

if __name__ == '__main__':
    # Create template
    create_dashboard_template()
    
    # Start log monitoring in background
    log_thread = threading.Thread(target=monitor_suricata_logs, daemon=True)
    log_thread.start()
    
    print("Starting NIDS Web Dashboard...")
    print("Access dashboard at: http://localhost:3000")
    
    socketio.run(app, host='0.0.0.0', port=3000, debug=False, allow_unsafe_werkzeug=True)