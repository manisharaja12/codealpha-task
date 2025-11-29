// NIDS Dashboard JavaScript
const socket = io();

// Initialize charts
let severityChart, timelineChart, categoryChart;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    initializeCharts();
    updateDashboard();
    setupEventListeners();
    
    // Auto-refresh every 30 seconds
    setInterval(updateDashboard, 30000);
});

function initializeCharts() {
    // Severity Distribution Chart
    const severityCtx = document.getElementById('severityChart').getContext('2d');
    severityChart = new Chart(severityCtx, {
        type: 'doughnut',
        data: {
            labels: ['Critical', 'High', 'Medium', 'Low'],
            datasets: [{
                data: [0, 0, 0, 0],
                backgroundColor: ['#f44336', '#ff9800', '#ffeb3b', '#4caf50'],
                borderWidth: 2,
                borderColor: '#333'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: '#fff', padding: 20, usePointStyle: true }
                }
            }
        }
    });

    // Timeline Chart
    const timelineCtx = document.getElementById('timelineChart').getContext('2d');
    timelineChart = new Chart(timelineCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Alerts',
                data: [],
                borderColor: '#4CAF50',
                backgroundColor: 'rgba(76, 175, 80, 0.1)',
                fill: true,
                tension: 0.4,
                borderWidth: 3
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true, ticks: { color: '#fff' }, grid: { color: '#333' } },
                x: { ticks: { color: '#fff' }, grid: { color: '#333' } }
            },
            plugins: { legend: { labels: { color: '#fff' } } }
        }
    });
}

function setupEventListeners() {
    document.getElementById('severity-filter').addEventListener('change', updateAlertsTable);
    
    socket.on('new_alert', function(data) {
        updateDashboard();
        showNotification('New Alert', `${data.signature} from ${data.src_ip}`);
    });
}

function updateDashboard() {
    updateStats();
    updateSeverityChart();
    updateTimelineChart();
    updateTopAttackers();
    updateAlertsTable();
    updateLastUpdate();
}

function updateStats() {
    fetch('/api/stats')
        .then(response => response.json())
        .then(data => {
            document.getElementById('total-alerts').textContent = data.total_alerts || 0;
            document.getElementById('critical-alerts').textContent = data.critical_alerts || 0;
            document.getElementById('blocked-ips').textContent = data.blocked_ips || 0;
            document.getElementById('active-threats').textContent = data.active_threats || 0;
        });
}

function updateSeverityChart() {
    fetch('/api/alerts/severity')
        .then(response => response.json())
        .then(data => {
            severityChart.data.datasets[0].data = [
                data.Critical || 0, data.High || 0, data.Medium || 0, data.Low || 0
            ];
            severityChart.update();
        });
}

function updateTimelineChart() {
    fetch('/api/alerts/timeline')
        .then(response => response.json())
        .then(data => {
            timelineChart.data.labels = data.map(item => new Date(item.time).toLocaleTimeString());
            timelineChart.data.datasets[0].data = data.map(item => item.count);
            timelineChart.update();
        });
}

function updateTopAttackers() {
    fetch('/api/top_attackers')
        .then(response => response.json())
        .then(data => {
            const container = document.getElementById('top-attackers');
            container.innerHTML = '';
            
            data.slice(0, 10).forEach((attacker, index) => {
                const item = document.createElement('div');
                item.className = 'attacker-item';
                item.innerHTML = `
                    <div><span class="attacker-ip">#${index + 1} ${attacker.ip}</span></div>
                    <div>
                        <span class="attacker-count">${attacker.count} alerts</span>
                        <button class="block-btn" onclick="blockIP('${attacker.ip}')">Block</button>
                    </div>
                `;
                container.appendChild(item);
            });
        });
}

function updateAlertsTable() {
    fetch('/api/alerts?limit=50')
        .then(response => response.json())
        .then(data => {
            const tbody = document.getElementById('alerts-tbody');
            tbody.innerHTML = '';
            
            data.forEach(alert => {
                const row = tbody.insertRow();
                const severityClass = ['severity-critical', 'severity-high', 'severity-medium', 'severity-low'][alert.severity - 1];
                const severityText = ['Critical', 'High', 'Medium', 'Low'][alert.severity - 1];
                
                row.innerHTML = `
                    <td>${new Date(alert.timestamp).toLocaleString()}</td>
                    <td><code>${alert.src_ip || 'N/A'}</code></td>
                    <td><code>${alert.dest_ip || 'N/A'}</code></td>
                    <td>${alert.signature || 'Unknown'}</td>
                    <td><span class="${severityClass}">${severityText}</span></td>
                    <td>${alert.category || 'Uncategorized'}</td>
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
            alert(data.success ? `IP ${ip} blocked successfully` : `Error: ${data.error}`);
            if (data.success) updateDashboard();
        });
    }
}

function showNotification(title, message) {
    if ('Notification' in window && Notification.permission === 'granted') {
        new Notification(title, { body: message });
    }
}

function updateLastUpdate() {
    document.getElementById('last-update').textContent = new Date().toLocaleString();
}