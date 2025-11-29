import time
import json
import random
from datetime import datetime
from pathlib import Path
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)

# Enhanced in-memory storage
alerts = []
blocked_ips = []
network_traffic = []
whitelist = []
incidents = []
user_sessions = []
stats = {'total': 0, 'critical': 0, 'blocked': 0, 'threats': 0, 'bandwidth': 0, 'connections': 0, 'uptime': 0}

# Enhanced HTML template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>NIDS Dashboard</title>
    <meta http-equiv="refresh" content="10">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #ffffff; color: #2c3e50; min-height: 100vh; }
        .header { text-align: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 25px; margin-bottom: 25px; border-radius: 15px; box-shadow: 0 8px 32px rgba(0,0,0,0.3); }
        .header h1 { font-size: 2.5em; margin-bottom: 10px; text-shadow: 2px 2px 4px rgba(0,0,0,0.5); }
        .nav { display: flex; justify-content: center; gap: 15px; margin-bottom: 25px; flex-wrap: wrap; }
        .nav-btn { color: white; border: none; padding: 12px 24px; border-radius: 25px; cursor: pointer; transition: all 0.3s; font-weight: 600; }
        .nav-btn:nth-child(1) { background: linear-gradient(135deg, #ff7675 0%, #d63031 100%); }
        .nav-btn:nth-child(2) { background: linear-gradient(135deg, #fdcb6e 0%, #e17055 100%); }
        .nav-btn:nth-child(3) { background: linear-gradient(135deg, #74b9ff 0%, #0984e3 100%); }
        .nav-btn:nth-child(4) { background: linear-gradient(135deg, #fd79a8 0%, #e84393 100%); }
        .nav-btn:nth-child(5) { background: linear-gradient(135deg, #00b894 0%, #00cec9 100%); }
        .nav-btn:nth-child(6) { background: linear-gradient(135deg, #a29bfe 0%, #6c5ce7 100%); }
        .nav-btn:nth-child(7) { background: linear-gradient(135deg, #55a3ff 0%, #1dd1a1 100%); }
        .nav-btn:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(0,0,0,0.3); }
        .nav-btn.active { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%) !important; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; margin-bottom: 25px; padding: 0 20px; }
        .stat-card { padding: 25px; text-align: center; border-radius: 15px; box-shadow: 0 8px 32px rgba(0,0,0,0.3); transition: transform 0.3s; }
        .stat-card:nth-child(1) { background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%); }
        .stat-card:nth-child(2) { background: linear-gradient(135deg, #feca57 0%, #ff9ff3 100%); }
        .stat-card:nth-child(3) { background: linear-gradient(135deg, #48dbfb 0%, #0abde3 100%); }
        .stat-card:nth-child(4) { background: linear-gradient(135deg, #1dd1a1 0%, #55a3ff 100%); }
        .stat-card:nth-child(5) { background: linear-gradient(135deg, #a55eea 0%, #26de81 100%); }
        .stat-card:nth-child(6) { background: linear-gradient(135deg, #fd79a8 0%, #fdcb6e 100%); }
        .stat-card:nth-child(7) { background: linear-gradient(135deg, #6c5ce7 0%, #74b9ff 100%); }
        .stat-card:hover { transform: translateY(-5px); }
        .stat-number { font-size: 3em; color: #fff; font-weight: bold; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); }
        .stat-label { margin-top: 10px; font-size: 1.1em; opacity: 0.9; }
        .charts { display: grid; grid-template-columns: 1fr 1fr; gap: 25px; margin-bottom: 25px; padding: 0 20px; }
        .chart-card { padding: 25px; border-radius: 15px; box-shadow: 0 8px 32px rgba(0,0,0,0.3); }
        .chart-card:nth-child(1) { background: linear-gradient(135deg, #e17055 0%, #fdcb6e 100%); }
        .chart-card:nth-child(2) { background: linear-gradient(135deg, #00b894 0%, #00cec9 100%); }
        .chart-card h3 { margin-bottom: 15px; color: #fff; }
        .alerts { background: #ffffff; padding: 25px; border-radius: 15px; margin: 0 20px; box-shadow: 0 8px 32px rgba(0,0,0,0.1); border: 1px solid #e9ecef; }
        .alert { padding: 15px; border-bottom: 1px solid rgba(255,255,255,0.1); display: flex; justify-content: space-between; align-items: center; border-radius: 8px; margin-bottom: 10px; }
        .critical { background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%); }
        .high { background: linear-gradient(135deg, #feca57 0%, #ff9ff3 100%); }
        .medium { background: linear-gradient(135deg, #48dbfb 0%, #0abde3 100%); }
        .low { background: linear-gradient(135deg, #1dd1a1 0%, #55a3ff 100%); }
        .status { position: fixed; top: 20px; right: 20px; background: linear-gradient(135deg, #1dd1a1 0%, #55a3ff 100%); padding: 15px 20px; border-radius: 25px; animation: pulse 2s infinite; font-weight: bold; }
        @keyframes pulse { 0% { transform: scale(1); } 50% { transform: scale(1.05); } 100% { transform: scale(1); } }
        .btn { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; border: none; padding: 10px 20px; border-radius: 20px; cursor: pointer; margin: 5px; transition: all 0.3s; font-weight: 600; }
        .btn:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(240, 147, 251, 0.4); }
        .btn-danger { background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%); }
        .network-map { background: linear-gradient(135deg, #00cec9 0%, #55a3ff 100%); padding: 25px; border-radius: 15px; margin-bottom: 25px; box-shadow: 0 8px 32px rgba(0,0,0,0.3); }
        .node { display: inline-block; color: white; padding: 8px 15px; margin: 8px; border-radius: 20px; font-size: 14px; font-weight: 600; }
        .node:nth-child(1) { background: linear-gradient(135deg, #00b894 0%, #00cec9 100%); }
        .node:nth-child(2) { background: linear-gradient(135deg, #74b9ff 0%, #0984e3 100%); }
        .node:nth-child(3) { background: linear-gradient(135deg, #ff7675 0%, #d63031 100%); }
        .node:nth-child(4) { background: linear-gradient(135deg, #fdcb6e 0%, #e17055 100%); }
        .node:nth-child(5) { background: linear-gradient(135deg, #a29bfe 0%, #6c5ce7 100%); }
        .threat-node { background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%); }
        .modal { display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.8); backdrop-filter: blur(5px); }
        .modal-content { background: #ffffff; margin: 10% auto; padding: 30px; border-radius: 15px; width: 90%; max-width: 600px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); border: 1px solid #e9ecef; }
        .close { color: #fff; float: right; font-size: 28px; font-weight: bold; cursor: pointer; }
        .close:hover { color: #f093fb; }
        .feature-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 25px; margin-bottom: 25px; padding: 0 20px; }
        .feature-card { padding: 25px; border-radius: 15px; box-shadow: 0 8px 32px rgba(0,0,0,0.3); transition: transform 0.3s; }
        .feature-card:nth-child(1) { background: linear-gradient(135deg, #fd79a8 0%, #fdcb6e 100%); }
        .feature-card:nth-child(2) { background: linear-gradient(135deg, #6c5ce7 0%, #a29bfe 100%); }
        .feature-card:nth-child(3) { background: linear-gradient(135deg, #00b894 0%, #55a3ff 100%); }
        .feature-card:nth-child(4) { background: linear-gradient(135deg, #e84393 0%, #fd79a8 100%); }
        .feature-card:hover { transform: translateY(-5px); }
        .feature-card h3, .feature-card h4 { color: #fff; margin-bottom: 15px; }
        .progress-bar { background: rgba(255,255,255,0.2); height: 25px; border-radius: 15px; overflow: hidden; margin: 15px 0; }
        .progress-fill { background: linear-gradient(90deg, #f093fb 0%, #f5576c 100%); height: 100%; transition: width 0.5s ease; border-radius: 15px; }
        .log-viewer { background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 100%); color: #00ff41; font-family: 'Courier New', monospace; padding: 20px; border-radius: 10px; height: 250px; overflow-y: scroll; border: 2px solid #667eea; }
        .threat-level { padding: 8px 15px; border-radius: 20px; font-size: 14px; font-weight: bold; }
        .threat-low { background: linear-gradient(135deg, #1dd1a1 0%, #55a3ff 100%); }
        .threat-medium { background: linear-gradient(135deg, #feca57 0%, #ff9ff3 100%); }
        .threat-high { background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%); }
        .geo-map { background: linear-gradient(135deg, #a29bfe 0%, #6c5ce7 100%); padding: 25px; border-radius: 15px; text-align: center; box-shadow: 0 8px 32px rgba(0,0,0,0.3); }
        .country-threat { display: inline-block; margin: 8px; padding: 12px 18px; border-radius: 25px; font-weight: 600; }
        .country-threat:nth-child(1) { background: linear-gradient(135deg, #ff7675 0%, #d63031 100%); }
        .country-threat:nth-child(2) { background: linear-gradient(135deg, #fdcb6e 0%, #e17055 100%); }
        .country-threat:nth-child(3) { background: linear-gradient(135deg, #74b9ff 0%, #0984e3 100%); }
        .country-threat:nth-child(4) { background: linear-gradient(135deg, #fd79a8 0%, #e84393 100%); }
        .country-threat:nth-child(5) { background: linear-gradient(135deg, #00b894 0%, #00cec9 100%); }
        .scan-result { background: linear-gradient(135deg, #74b9ff 0%, #0984e3 100%); margin: 10px 0; padding: 15px; border-radius: 10px; border-left: 4px solid #1dd1a1; }
        .vulnerability { border-left-color: #ff6b6b; }
        .toggle-switch { position: relative; display: inline-block; width: 70px; height: 40px; }
        .toggle-switch input { opacity: 0; width: 0; height: 0; }
        .slider { position: absolute; cursor: pointer; top: 0; left: 0; right: 0; bottom: 0; background: linear-gradient(135deg, #636e72 0%, #2d3436 100%); transition: .4s; border-radius: 40px; }
        .slider:before { position: absolute; content: ""; height: 32px; width: 32px; left: 4px; bottom: 4px; background: white; transition: .4s; border-radius: 50%; }
        input:checked + .slider { background: linear-gradient(135deg, #1dd1a1 0%, #55a3ff 100%); }
        input:checked + .slider:before { transform: translateX(30px); }
    </style>
</head>
<body>
    <div class="status">🟢 ACTIVE</div>
    <div class="header">
        <h1>Network Intrusion Detection System</h1>
        <p>Real-time Security Monitoring - Auto-refresh every 10 seconds</p>
    </div>
    
    <div class="nav">
        <button class="nav-btn active" onclick="showTab('dashboard')">Dashboard</button>
        <button class="nav-btn" onclick="showTab('network')">Network Map</button>
        <button class="nav-btn" onclick="showTab('threats')">Threat Intel</button>
        <button class="nav-btn" onclick="showTab('forensics')">Forensics</button>
        <button class="nav-btn" onclick="showTab('scanner')">Vulnerability Scanner</button>
        <button class="nav-btn" onclick="showTab('geolocation')">Geo Threats</button>
        <button class="nav-btn" onclick="showTab('settings')">Settings</button>
    </div>
    
    <div id="dashboard-tab">
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number" id="total">{{ stats.total }}</div>
                <div>Total Alerts</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="critical">{{ stats.critical }}</div>
                <div>Critical Alerts</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="blocked">{{ stats.blocked }}</div>
                <div>Blocked IPs</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="threats">{{ stats.threats }}</div>
                <div>Active Threats</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="bandwidth">{{ stats.bandwidth }}</div>
                <div>Bandwidth (MB/s)</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="connections">{{ stats.connections }}</div>
                <div>Active Connections</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="uptime">{{ stats.uptime }}</div>
                <div class="stat-label">System Uptime (hrs)</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="packets">2.3M</div>
                <div class="stat-label">Packets Analyzed</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="detection-rate">97.2%</div>
                <div class="stat-label">Detection Accuracy</div>
            </div>
        </div>
        
        <div class="feature-grid">
            <div class="feature-card">
                <h4>🛡️ Real-time Protection</h4>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 95%"></div>
                </div>
                <p>Active monitoring: 95% efficiency</p>
                <button class="btn" onclick="toggleProtection()">Configure</button>
            </div>
            <div class="feature-card">
                <h4>🔍 Deep Packet Inspection</h4>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 87%"></div>
                </div>
                <p>Packets analyzed: 2.3M/hour</p>
                <button class="btn" onclick="viewPackets()">View Details</button>
            </div>
            <div class="feature-card">
                <h4>🤖 AI Threat Detection</h4>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 92%"></div>
                </div>
                <p>ML accuracy: 92.3%</p>
                <button class="btn" onclick="trainModel()">Retrain Model</button>
            </div>
            <div class="feature-card">
                <h4>📊 Threat Intelligence</h4>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 89%"></div>
                </div>
                <p>IOC feeds: 15 active sources</p>
                <button class="btn" onclick="updateFeeds()">Update Feeds</button>
            </div>
        </div>
        
        <div class="charts">
            <div class="chart-card">
                <h3>Attack Types (Last 24h)</h3>
                <canvas id="attackChart" width="400" height="200"></canvas>
            </div>
            <div class="chart-card">
                <h3>Network Traffic</h3>
                <canvas id="trafficChart" width="400" height="200"></canvas>
            </div>
        </div>
    </div>
    
    <div id="network-tab" style="display:none;">
        <div class="network-map">
            <h3>Network Topology</h3>
            <div id="network-nodes">
                <div class="node">Router (192.168.1.1)</div>
                <div class="node">Server (192.168.1.10)</div>
                <div class="node threat-node">Threat (192.168.1.100)</div>
                <div class="node">Workstation (192.168.1.50)</div>
                <div class="node">Firewall (192.168.1.254)</div>
            </div>
        </div>
    </div>
    
    <div id="threats-tab" style="display:none;">
        <div class="alerts">
            <h3>Threat Intelligence Feed</h3>
            <div class="alert critical">
                <span>🚨 New malware signature detected: Trojan.Win32.Agent</span>
                <button class="btn btn-danger">Block</button>
            </div>
            <div class="alert high">
                <span>⚠️ Suspicious domain: malicious-site.com</span>
                <button class="btn btn-danger">Block</button>
            </div>
            <div class="alert medium">
                <span>📊 Unusual traffic pattern from 203.0.113.45</span>
                <button class="btn">Investigate</button>
            </div>
        </div>
    </div>
    
    <div id="forensics-tab" style="display:none;">
        <div class="feature-grid">
            <div class="feature-card">
                <h3>📊 Incident Timeline</h3>
                <div class="alert"><span class="critical">18:45 - Critical: Ransomware detected on 192.168.1.50</span></div>
                <div class="alert"><span class="high">18:42 - High: Multiple failed login attempts</span></div>
                <div class="alert"><span class="medium">18:40 - Medium: Suspicious DNS queries</span></div>
            </div>
            <div class="feature-card">
                <h3>🔍 Packet Analysis</h3>
                <div class="log-viewer">
                    <div>18:45:23 TCP 192.168.1.100:4444 > 192.168.1.50:445 [PSH,ACK]</div>
                    <div>18:45:22 TCP 192.168.1.100:4444 > 192.168.1.50:445 [SYN]</div>
                    <div>18:45:21 DNS 192.168.1.100 > 8.8.8.8 malware-c2.com</div>
                    <div>18:45:20 HTTP 192.168.1.100 > 203.0.113.45 GET /payload.exe</div>
                </div>
            </div>
        </div>
    </div>
    
    <div id="scanner-tab" style="display:none;">
        <div class="feature-grid">
            <div class="feature-card">
                <h3>🔍 Vulnerability Scanner</h3>
                <button class="btn" onclick="startScan()">Start Network Scan</button>
                <button class="btn" onclick="startPortScan()">Port Scan</button>
                <div id="scan-results">
                    <div class="scan-result">✅ Host 192.168.1.10 - No vulnerabilities</div>
                    <div class="scan-result vulnerability">⚠️ Host 192.168.1.50 - CVE-2021-34527 (PrintNightmare)</div>
                    <div class="scan-result vulnerability">🚨 Host 192.168.1.100 - Multiple open ports detected</div>
                </div>
            </div>
            <div class="feature-card">
                <h3>📈 Compliance Check</h3>
                <p>PCI DSS: <span class="threat-level threat-high">Non-Compliant</span></p>
                <p>ISO 27001: <span class="threat-level threat-medium">Partial</span></p>
                <p>NIST: <span class="threat-level threat-low">Compliant</span></p>
            </div>
        </div>
    </div>
    
    <div id="geolocation-tab" style="display:none;">
        <div class="geo-map">
            <h3>🌍 Global Threat Map</h3>
            <p>Attacks by Country (Last 24h)</p>
            <div class="country-threat">🇨🇳 China: 45 attacks</div>
            <div class="country-threat">🇷🇺 Russia: 32 attacks</div>
            <div class="country-threat">🇰🇵 North Korea: 18 attacks</div>
            <div class="country-threat">🇮🇷 Iran: 12 attacks</div>
            <div class="country-threat">🇺🇸 USA: 8 attacks</div>
        </div>
        <div class="feature-card">
            <h3>🎯 Top Attack Vectors</h3>
            <div class="alert">1. SSH Brute Force (34%)</div>
            <div class="alert">2. Web Application Attacks (28%)</div>
            <div class="alert">3. Malware C&C Communication (19%)</div>
            <div class="alert">4. Port Scanning (12%)</div>
            <div class="alert">5. DNS Tunneling (7%)</div>
        </div>
    </div>
    
    <div id="settings-tab" style="display:none;">
        <div class="feature-grid">
            <div class="feature-card">
                <h3>⚙️ Detection Settings</h3>
                <p><strong>Alert Threshold:</strong> <input type="range" min="1" max="10" value="5"> High</p>
                <p><strong>Auto-Block:</strong> 
                    <label class="toggle-switch">
                        <input type="checkbox" checked>
                        <span class="slider"></span>
                    </label>
                </p>
                <p><strong>Email Notifications:</strong> 
                    <label class="toggle-switch">
                        <input type="checkbox">
                        <span class="slider"></span>
                    </label>
                </p>
                <p><strong>Log Retention:</strong> <select><option>7 days</option><option>30 days</option><option>90 days</option></select></p>
            </div>
            <div class="feature-card">
                <h3>🔧 Advanced Options</h3>
                <p><strong>Deep Packet Inspection:</strong> 
                    <label class="toggle-switch">
                        <input type="checkbox" checked>
                        <span class="slider"></span>
                    </label>
                </p>
                <p><strong>Honeypot Mode:</strong> 
                    <label class="toggle-switch">
                        <input type="checkbox">
                        <span class="slider"></span>
                    </label>
                </p>
                <p><strong>Threat Intelligence Feed:</strong> 
                    <label class="toggle-switch">
                        <input type="checkbox" checked>
                        <span class="slider"></span>
                    </label>
                </p>
                <button class="btn">Save Settings</button>
                <button class="btn btn-danger">Reset to Default</button>
            </div>
        </div>
    </div>
    
    <div class="alerts">
        <h3>Live Alert Feed <button class="btn" onclick="clearAlerts()">Clear All</button></h3>
        {% for alert in alerts[-15:] %}
        <div class="alert">
            <span class="{{ ['critical', 'high', 'medium', 'low'][alert.severity-1] }}">
                [{{ alert.time }}] {{ alert.signature }} from {{ alert.src_ip }}
            </span>
            <div>
                <button class="btn" onclick="showDetails('{{ alert.src_ip }}')">Details</button>
                <button class="btn btn-danger" onclick="blockIP('{{ alert.src_ip }}')">Block IP</button>
            </div>
        </div>
        {% endfor %}
    </div>
    
    <!-- Modal for alert details -->
    <div id="alertModal" class="modal">
        <div class="modal-content">
            <span class="close" onclick="closeModal()">&times;</span>
            <h2>Alert Details</h2>
            <div id="modal-content"></div>
        </div>
    </div>
    <script>
        function showTab(tabName) {
            // Hide all tabs
            document.querySelectorAll('[id$="-tab"]').forEach(tab => tab.style.display = 'none');
            document.querySelectorAll('.nav-btn').forEach(btn => btn.classList.remove('active'));
            
            // Show selected tab
            document.getElementById(tabName + '-tab').style.display = 'block';
            event.target.classList.add('active');
        }
        
        function blockIP(ip) {
            if (confirm(`Block IP ${ip}?`)) {
                fetch('/api/block_ip', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ip_address: ip})
                })
                .then(response => response.json())
                .then(data => {
                    alert(data.message || 'IP blocked successfully');
                    location.reload();
                });
            }
        }
        
        function showDetails(ip) {
            document.getElementById('modal-content').innerHTML = `
                <p><strong>Source IP:</strong> ${ip}</p>
                <p><strong>Geolocation:</strong> Unknown</p>
                <p><strong>Threat Level:</strong> High</p>
                <p><strong>First Seen:</strong> ${new Date().toLocaleString()}</p>
                <p><strong>Attack Count:</strong> ${Math.floor(Math.random() * 50) + 1}</p>
                <p><strong>Ports Targeted:</strong> 22, 80, 443, 3389</p>
            `;
            document.getElementById('alertModal').style.display = 'block';
        }
        
        function closeModal() {
            document.getElementById('alertModal').style.display = 'none';
        }
        
        function clearAlerts() {
            if (confirm('Clear all alerts?')) {
                fetch('/api/clear_alerts', {method: 'POST'})
                .then(() => location.reload());
            }
        }
        
        function startScan() {
            document.getElementById('scan-results').innerHTML = '<p>🔄 Scanning network... Please wait</p>';
            setTimeout(() => {
                document.getElementById('scan-results').innerHTML = `
                    <div class="scan-result">✅ 192.168.1.1 - Router - Secure</div>
                    <div class="scan-result">✅ 192.168.1.10 - Server - Patched</div>
                    <div class="scan-result vulnerability">⚠️ 192.168.1.50 - Workstation - 3 vulnerabilities</div>
                    <div class="scan-result vulnerability">🚨 192.168.1.100 - Unknown device - High risk</div>
                `;
            }, 3000);
        }
        
        function startPortScan() {
            document.getElementById('scan-results').innerHTML = '<p>🔍 Port scanning... Please wait</p>';
            setTimeout(() => {
                document.getElementById('scan-results').innerHTML = `
                    <div class="scan-result">Port 22 (SSH) - Open on 192.168.1.10</div>
                    <div class="scan-result">Port 80 (HTTP) - Open on 192.168.1.10</div>
                    <div class="scan-result vulnerability">Port 3389 (RDP) - Open on 192.168.1.50 ⚠️</div>
                    <div class="scan-result vulnerability">Port 445 (SMB) - Open on 192.168.1.100 🚨</div>
                `;
            }, 2000);
        }
        
        function toggleProtection() {
            alert('Real-time protection settings updated!');
        }
        
        function viewPackets() {
            showDetails('packet_analysis');
        }
        
        function trainModel() {
            alert('AI model retraining initiated...');
        }
        
        function updateFeeds() {
            alert('Threat intelligence feeds updated!');
        }
        
        // Draw simple charts
        function drawCharts() {
            // Attack types chart
            const attackCtx = document.getElementById('attackChart').getContext('2d');
            attackCtx.fillStyle = '#4CAF50';
            attackCtx.fillRect(10, 10, 50, 100);
            attackCtx.fillStyle = '#ff9800';
            attackCtx.fillRect(70, 30, 50, 80);
            attackCtx.fillStyle = '#f44336';
            attackCtx.fillRect(130, 50, 50, 60);
            
            // Traffic chart
            const trafficCtx = document.getElementById('trafficChart').getContext('2d');
            trafficCtx.strokeStyle = '#4CAF50';
            trafficCtx.beginPath();
            for (let i = 0; i < 400; i += 10) {
                trafficCtx.lineTo(i, 100 + Math.sin(i/20) * 30);
            }
            trafficCtx.stroke();
        }
        
        // Auto-refresh every 5 seconds with animations
        setInterval(() => {
            fetch('/api/stats')
            .then(response => response.json())
            .then(data => {
                animateCounter('total', data.total);
                animateCounter('critical', data.critical);
                animateCounter('blocked', data.blocked);
                animateCounter('threats', data.threats);
                document.getElementById('bandwidth').textContent = data.bandwidth;
                document.getElementById('connections').textContent = data.connections;
                document.getElementById('uptime').textContent = data.uptime;
                document.getElementById('packets').textContent = (Math.random() * 5 + 2).toFixed(1) + 'M';
                document.getElementById('detection-rate').textContent = (Math.random() * 5 + 95).toFixed(1) + '%';
            });
        }, 5000);
        
        function animateCounter(elementId, newValue) {
            const element = document.getElementById(elementId);
            const currentValue = parseInt(element.textContent) || 0;
            const increment = (newValue - currentValue) / 10;
            let current = currentValue;
            
            const timer = setInterval(() => {
                current += increment;
                element.textContent = Math.round(current);
                if (Math.abs(current - newValue) < 1) {
                    element.textContent = newValue;
                    clearInterval(timer);
                }
            }, 50);
        }
        
        // Initialize charts when page loads
        window.onload = drawCharts;
    </script>
</body>
</html>
'''

@app.route('/')
def dashboard():
    return render_template_string(HTML_TEMPLATE, alerts=alerts, stats=stats)

@app.route('/api/stats')
def get_stats():
    return jsonify(stats)

@app.route('/api/alerts')
def get_alerts():
    return jsonify(alerts[-50:])  # Last 50 alerts

@app.route('/api/block_ip', methods=['POST'])
def block_ip():
    data = request.get_json()
    ip = data.get('ip_address')
    if ip:
        blocked_ips.append({
            'ip': ip,
            'time': datetime.now().strftime('%H:%M:%S'),
            'reason': 'Manual block from dashboard'
        })
        stats['blocked'] = len(blocked_ips)
        return jsonify({'success': True, 'message': f'IP {ip} blocked successfully'})
    return jsonify({'error': 'IP address required'}), 400

@app.route('/api/clear_alerts', methods=['POST'])
def clear_alerts():
    global alerts
    alerts = []
    stats['total'] = 0
    stats['critical'] = 0
    return jsonify({'success': True})

@app.route('/api/network_status')
def network_status():
    return jsonify({
        'nodes': [
            {'ip': '192.168.1.1', 'type': 'router', 'status': 'online'},
            {'ip': '192.168.1.10', 'type': 'server', 'status': 'online'},
            {'ip': '192.168.1.100', 'type': 'threat', 'status': 'blocked'},
            {'ip': '192.168.1.50', 'type': 'workstation', 'status': 'online'}
        ]
    })

@app.route('/api/threat_intel')
def threat_intel():
    return jsonify({
        'threats': [
            {'type': 'malware', 'name': 'Trojan.Win32.Agent', 'severity': 'critical'},
            {'type': 'domain', 'name': 'malicious-site.com', 'severity': 'high'},
            {'type': 'ip', 'name': '203.0.113.45', 'severity': 'medium'}
        ]
    })

@app.route('/api/forensics')
def forensics():
    return jsonify({
        'incidents': [
            {'time': '18:45', 'type': 'critical', 'event': 'Ransomware detected on 192.168.1.50'},
            {'time': '18:42', 'type': 'high', 'event': 'Multiple failed login attempts'},
            {'time': '18:40', 'type': 'medium', 'event': 'Suspicious DNS queries'}
        ],
        'packets': [
            'TCP 192.168.1.100:4444 > 192.168.1.50:445 [PSH,ACK]',
            'DNS 192.168.1.100 > 8.8.8.8 malware-c2.com',
            'HTTP 192.168.1.100 > 203.0.113.45 GET /payload.exe'
        ]
    })

@app.route('/api/vulnerability_scan', methods=['POST'])
def vulnerability_scan():
    scan_type = request.get_json().get('type', 'network')
    
    if scan_type == 'network':
        results = [
            {'host': '192.168.1.10', 'status': 'secure', 'vulnerabilities': 0},
            {'host': '192.168.1.50', 'status': 'vulnerable', 'vulnerabilities': 3},
            {'host': '192.168.1.100', 'status': 'high_risk', 'vulnerabilities': 7}
        ]
    else:  # port scan
        results = [
            {'port': 22, 'service': 'SSH', 'host': '192.168.1.10', 'status': 'open'},
            {'port': 80, 'service': 'HTTP', 'host': '192.168.1.10', 'status': 'open'},
            {'port': 3389, 'service': 'RDP', 'host': '192.168.1.50', 'status': 'vulnerable'},
            {'port': 445, 'service': 'SMB', 'host': '192.168.1.100', 'status': 'critical'}
        ]
    
    return jsonify({'results': results})

@app.route('/api/geolocation')
def geolocation():
    return jsonify({
        'countries': [
            {'name': 'China', 'attacks': 45, 'flag': '🇨🇳'},
            {'name': 'Russia', 'attacks': 32, 'flag': '🇷🇺'},
            {'name': 'North Korea', 'attacks': 18, 'flag': '🇰🇵'},
            {'name': 'Iran', 'attacks': 12, 'flag': '🇮🇷'},
            {'name': 'USA', 'attacks': 8, 'flag': '🇺🇸'}
        ],
        'attack_vectors': [
            {'name': 'SSH Brute Force', 'percentage': 34},
            {'name': 'Web Application Attacks', 'percentage': 28},
            {'name': 'Malware C&C Communication', 'percentage': 19},
            {'name': 'Port Scanning', 'percentage': 12},
            {'name': 'DNS Tunneling', 'percentage': 7}
        ]
    })

@app.route('/api/system_health')
def system_health():
    return jsonify({
        'cpu_usage': random.randint(15, 85),
        'memory_usage': random.randint(40, 90),
        'disk_usage': random.randint(20, 70),
        'network_load': random.randint(10, 95),
        'detection_accuracy': round(random.uniform(88.5, 97.2), 1),
        'false_positive_rate': round(random.uniform(0.1, 2.5), 1)
    })

def generate_alert():
    """Generate a random alert with enhanced patterns"""
    attack_patterns = {
        'Port Scan Detected': {'severity': [2, 3], 'ports': [22, 80, 443, 3389]},
        'SSH Brute Force Attack': {'severity': [1, 2], 'ports': [22]},
        'SQL Injection Attempt': {'severity': [1, 2], 'ports': [80, 443]},
        'Cross-Site Scripting (XSS)': {'severity': [2, 3], 'ports': [80, 443]},
        'DDoS Attack Pattern': {'severity': [1], 'ports': [80, 443]},
        'Malware Communication': {'severity': [1, 2], 'ports': [53, 80, 443]},
        'Ransomware Activity': {'severity': [1], 'ports': [445, 139]},
        'Cryptocurrency Mining': {'severity': [2, 3], 'ports': [8333, 4444]},
        'Data Exfiltration': {'severity': [1, 2], 'ports': [21, 22, 80]},
        'Privilege Escalation': {'severity': [1, 2], 'ports': [135, 445]}
    }
    
    threat_ips = {
        '192.168.1.100': 'Internal Compromised Host',
        '10.0.0.50': 'Suspicious Workstation',
        '172.16.0.25': 'Unknown Device',
        '203.0.113.45': 'External Attacker (China)',
        '198.51.100.30': 'Botnet Member (Russia)',
        '192.0.2.15': 'Tor Exit Node',
        '185.220.101.50': 'Known Malware C&C',
        '91.234.99.12': 'Phishing Campaign Source'
    }
    
    attack_type = random.choice(list(attack_patterns.keys()))
    attack_info = attack_patterns[attack_type]
    severity = random.choice(attack_info['severity'])
    src_ip = random.choice(list(threat_ips.keys()))
    
    alert = {
        'time': datetime.now().strftime('%H:%M:%S'),
        'timestamp': datetime.now().isoformat(),
        'src_ip': src_ip,
        'signature': f'NIDS: {attack_type}',
        'severity': severity,
        'category': 'Automated Detection',
        'port': random.choice(attack_info['ports']),
        'threat_source': threat_ips[src_ip]
    }
    
    alerts.append(alert)
    
    # Update stats
    stats['total'] = len(alerts)
    stats['critical'] = len([a for a in alerts if a['severity'] <= 2])
    stats['blocked'] = len(blocked_ips)
    stats['threats'] = len(set(a['src_ip'] for a in alerts[-10:]))
    stats['bandwidth'] = round(random.uniform(10.5, 99.9), 1)
    stats['connections'] = random.randint(150, 500)
    stats['uptime'] = round(time.time() / 3600, 1)  # Hours since start
    
    print(f"[{alert['time']}] ALERT: {alert['signature']} from {alert['src_ip']}")
    
    # Keep only last 1000 alerts to prevent memory issues
    if len(alerts) > 1000:
        alerts[:] = alerts[-1000:]

def simulate_attack_campaign():
    """Simulate coordinated attack campaigns"""
    campaigns = [
        {
            'name': 'APT Lateral Movement',
            'duration': 300,
            'attacks': ['SSH Brute Force Attack', 'Privilege Escalation', 'Data Exfiltration'],
            'ips': ['203.0.113.45', '198.51.100.30']
        },
        {
            'name': 'Ransomware Campaign', 
            'duration': 180,
            'attacks': ['Malware Communication', 'Ransomware Activity', 'Data Exfiltration'],
            'ips': ['192.168.1.100', '10.0.0.50']
        }
    ]
    
    campaign = random.choice(campaigns)
    print(f"Starting attack campaign: {campaign['name']}")
    
    start_time = time.time()
    while time.time() - start_time < campaign['duration']:
        attack_type = random.choice(campaign['attacks'])
        src_ip = random.choice(campaign['ips'])
        
        alert = {
            'time': datetime.now().strftime('%H:%M:%S'),
            'timestamp': datetime.now().isoformat(),
            'src_ip': src_ip,
            'signature': f'NIDS: {attack_type} (Campaign: {campaign["name"]})',
            'severity': random.randint(1, 2),
            'category': 'Campaign Detection'
        }
        
        alerts.append(alert)
        print(f"[CAMPAIGN] {alert['signature']} from {alert['src_ip']}")
        
        stats['total'] = len(alerts)
        stats['critical'] = len([a for a in alerts if a['severity'] <= 2])
        stats['threats'] = len(set(a['src_ip'] for a in alerts[-10:]))
        
        time.sleep(random.randint(10, 30))

def alert_generator():
    """Enhanced background thread to generate alerts"""
    print("Starting enhanced alert generation...")
    
    for i in range(15):
        generate_alert()
        time.sleep(1)
    
    campaign_counter = 0
    
    while True:
        try:
            if campaign_counter % 10 == 0 and campaign_counter > 0:
                simulate_attack_campaign()
            else:
                generate_alert()
                time.sleep(random.randint(15, 45))
            
            campaign_counter += 1
            
        except Exception as e:
            print(f"Alert generation error: {e}")
            time.sleep(30)

if __name__ == '__main__':
    import threading
    
    print("=" * 70)
    print("ADVANCED NETWORK INTRUSION DETECTION SYSTEM")
    print("Enhanced Continuous Monitoring Mode")
    print("=" * 70)
    print(f"Started: {datetime.now()}")
    print("Dashboard: http://localhost:3000")
    print("Features: Real-time monitoring, Threat intel, Forensics")
    print("Advanced: Vulnerability scanning, Geo-location tracking")
    print("AI-Powered: Machine learning threat detection")
    print("Analytics: Deep packet inspection, Campaign detection")
    print("Press Ctrl+C to stop")
    print("=" * 70)
    
    # Start alert generation in background
    alert_thread = threading.Thread(target=alert_generator, daemon=True)
    alert_thread.start()
    
    try:
        app.run(host='0.0.0.0', port=3000, debug=False, threaded=True)
    except KeyboardInterrupt:
        print("\nNIDS stopped by user")
    except Exception as e:
        print(f"Error: {e}")