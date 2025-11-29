// Global variables
let isCapturing = false;
let isPaused = false;
let packetCount = 0;
let tcpCount = 0;
let udpCount = 0;
let otherCount = 0;
let threatCount = 0;
let dataVolume = 0;
let uniqueIPs = new Set();
let captureInterval;
let allPackets = [];
let autoScroll = true;
let packetRate = 0;
let lastPacketTime = Date.now();
let charts = {};

// DOM Elements
const startBtn = document.getElementById('startBtn');
const stopBtn = document.getElementById('stopBtn');
const clearBtn = document.getElementById('clearBtn');
const exportBtn = document.getElementById('exportBtn');
const pauseBtn = document.getElementById('pauseBtn');
const saveBtn = document.getElementById('saveBtn');
const loadBtn = document.getElementById('loadBtn');
const packetTableBody = document.getElementById('packetTableBody');
const statusText = document.getElementById('statusText');
const statusDot = document.getElementById('statusDot');

// Enhanced sample packets with threat detection
const samplePackets = [
    { protocol: 'TCP', srcIP: '192.168.1.100', dstIP: '142.250.191.14', srcPort: '52341', dstPort: '443', payload: 'GET /search?q=test HTTP/1.1', size: 1420, threat: 'safe' },
    { protocol: 'UDP', srcIP: '192.168.1.100', dstIP: '8.8.8.8', srcPort: '53241', dstPort: '53', payload: 'google.com DNS query', size: 64, threat: 'safe' },
    { protocol: 'HTTP', srcIP: '10.0.0.5', dstIP: '192.168.1.100', srcPort: '80', dstPort: '52342', payload: 'HTTP/1.1 200 OK', size: 1500, threat: 'safe' },
    { protocol: 'TCP', srcIP: '203.0.113.5', dstIP: '192.168.1.100', srcPort: '4444', dstPort: '22', payload: 'SSH brute force attempt', size: 128, threat: 'high' },
    { protocol: 'ICMP', srcIP: '192.168.1.100', dstIP: '8.8.8.8', srcPort: '-', dstPort: '-', payload: 'ping request', size: 32, threat: 'safe' },
    { protocol: 'TCP', srcIP: '198.51.100.10', dstIP: '192.168.1.100', srcPort: '80', dstPort: '52343', payload: 'Suspicious payload detected', size: 2048, threat: 'medium' },
    { protocol: 'UDP', srcIP: '192.168.1.50', dstIP: '224.0.0.251', srcPort: '5353', dstPort: '5353', payload: 'mDNS query', size: 128, threat: 'safe' },
    { protocol: 'DNS', srcIP: '192.168.1.100', dstIP: '1.1.1.1', srcPort: '53244', dstPort: '53', payload: 'malware.example.com query', size: 72, threat: 'high' },
    { protocol: 'HTTPS', srcIP: '192.168.1.100', dstIP: '140.82.112.4', srcPort: '52344', dstPort: '443', payload: 'TLS handshake', size: 1200, threat: 'safe' }
];

// Initialize charts
function initCharts() {
    // Protocol Distribution Chart
    const protocolCtx = document.getElementById('protocolChart').getContext('2d');
    charts.protocol = new Chart(protocolCtx, {
        type: 'doughnut',
        data: {
            labels: ['TCP', 'UDP', 'HTTP', 'HTTPS', 'DNS', 'Other'],
            datasets: [{
                data: [0, 0, 0, 0, 0, 0],
                backgroundColor: ['#e74c3c', '#3498db', '#9b59b6', '#2ecc71', '#f39c12', '#95a5a6']
            }]
        },
        options: { responsive: true, maintainAspectRatio: false }
    });

    // Traffic Over Time Chart
    const trafficCtx = document.getElementById('trafficChart').getContext('2d');
    charts.traffic = new Chart(trafficCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Packets/sec',
                data: [],
                borderColor: '#3498db',
                fill: false
            }]
        },
        options: { responsive: true, maintainAspectRatio: false }
    });

    // Top Source IPs Chart
    const sourceCtx = document.getElementById('sourceChart').getContext('2d');
    charts.source = new Chart(sourceCtx, {
        type: 'bar',
        data: {
            labels: [],
            datasets: [{
                label: 'Packet Count',
                data: [],
                backgroundColor: '#2ecc71'
            }]
        },
        options: { responsive: true, maintainAspectRatio: false }
    });

    // Port Activity Chart
    const portCtx = document.getElementById('portChart').getContext('2d');
    charts.port = new Chart(portCtx, {
        type: 'horizontalBar',
        data: {
            labels: [],
            datasets: [{
                label: 'Activity',
                data: [],
                backgroundColor: '#f39c12'
            }]
        },
        options: { responsive: true, maintainAspectRatio: false }
    });
}

// Tab functionality
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tabName = btn.dataset.tab;
        
        // Remove active class from all tabs and contents
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        
        // Add active class to clicked tab and corresponding content
        btn.classList.add('active');
        document.getElementById(`${tabName}-tab`).classList.add('active');
        
        // Update charts when analysis tab is opened
        if (tabName === 'analysis') {
            updateCharts();
        }
    });
});

// Packet capture and display functions
function addPacketToTable(packet) {
    const tableBody = document.getElementById('packetTableBody');
    const row = document.createElement('tr');
    const time = packet.timestamp || new Date().toLocaleTimeString();
    const packetId = packet.id || (Date.now() + Math.random());
    
    const threatClass = packet.threat === 'high' ? 'threat-high' : 
                       packet.threat === 'medium' ? 'threat-medium' : 
                       packet.threat === 'low' ? 'threat-low' : 'threat-safe';
    
    row.innerHTML = `
        <td>${time}</td>
        <td><span class="protocol-${packet.protocol.toLowerCase()}">${packet.protocol}</span></td>
        <td>${packet.srcIP}</td>
        <td>${packet.dstIP}</td>
        <td>${packet.srcPort}</td>
        <td>${packet.dstPort}</td>
        <td>${packet.size}B</td>
        <td><span class="${threatClass}">${packet.threat.toUpperCase()}</span></td>
        <td><span class="payload">${packet.payload.substring(0, 20)}...</span></td>
        <td>
            <button class="btn small details" onclick="showPacketDetails('${packetId}')">View</button>
        </td>
    `;
    
    tableBody.appendChild(row);
}

function simulatePacketCapture() {
    if (isPaused) return;
    
    const randomPacket = samplePackets[Math.floor(Math.random() * samplePackets.length)];
    const randomSrcPort = Math.floor(Math.random() * 65535);
    const randomSize = Math.floor(Math.random() * 1500) + 64;
    
    const modifiedPacket = {
        ...randomPacket,
        srcPort: randomPacket.srcPort === '-' ? '-' : randomSrcPort.toString(),
        size: randomSize,
        id: Date.now() + Math.random(),
        timestamp: new Date().toLocaleTimeString(),
        fullTimestamp: new Date().toISOString()
    };
    
    allPackets.push(modifiedPacket);
    uniqueIPs.add(modifiedPacket.srcIP);
    uniqueIPs.add(modifiedPacket.dstIP);
    
    // Only add to table if it passes current filters
    if (passesFilters(modifiedPacket)) {
        addPacketToTable(modifiedPacket);
    }
    
    // Update statistics
    packetCount++;
    dataVolume += modifiedPacket.size;
    
    if (modifiedPacket.protocol === 'TCP') tcpCount++;
    else if (modifiedPacket.protocol === 'UDP') udpCount++;
    else otherCount++;
    
    if (modifiedPacket.threat === 'high' || modifiedPacket.threat === 'medium') {
        threatCount++;
        addThreatAlert(modifiedPacket);
    }
    
    updateStats();
    updatePacketRate();
    drawNetworkTopology();
}

function updateStats() {
    document.getElementById('totalPackets').textContent = packetCount;
    document.getElementById('tcpPackets').textContent = tcpCount;
    document.getElementById('udpPackets').textContent = udpCount;
    document.getElementById('threatCount').textContent = threatCount;
    document.getElementById('dataVolume').textContent = formatBytes(dataVolume);
    document.getElementById('uniqueIPs').textContent = uniqueIPs.size;
}

function updatePacketRate() {
    const now = Date.now();
    const timeDiff = (now - lastPacketTime) / 1000;
    if (timeDiff > 0) {
        packetRate = Math.round(1 / timeDiff * 10) / 10;
        document.getElementById('packetRate').textContent = packetRate;
    }
    lastPacketTime = now;
}

function formatBytes(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Filter functions
function passesFilters(packet) {
    if (!packet) return false;
    
    try {
        const protocolFilterEl = document.getElementById('protocolFilter');
        const ipFilterEl = document.getElementById('ipFilter');
        const portFilterEl = document.getElementById('portFilter');
        const threatFilterEl = document.getElementById('threatFilter');
        
        const protocolFilter = protocolFilterEl ? protocolFilterEl.value : 'all';
        const ipFilter = ipFilterEl ? ipFilterEl.value.toLowerCase().trim() : '';
        const portFilter = portFilterEl ? portFilterEl.value.trim() : '';
        const threatFilter = threatFilterEl ? threatFilterEl.value : 'all';
        
        // Protocol filter
        if (protocolFilter && protocolFilter !== 'all') {
            if (!packet.protocol || packet.protocol.toUpperCase() !== protocolFilter.toUpperCase()) {
                return false;
            }
        }
        
        // IP filter
        if (ipFilter && ipFilter.length > 0) {
            const srcIP = packet.srcIP || '';
            const dstIP = packet.dstIP || '';
            const srcMatch = srcIP.toLowerCase().includes(ipFilter);
            const dstMatch = dstIP.toLowerCase().includes(ipFilter);
            if (!srcMatch && !dstMatch) {
                return false;
            }
        }
        
        // Port filter
        if (portFilter && portFilter.length > 0) {
            const srcPort = packet.srcPort ? packet.srcPort.toString() : '';
            const dstPort = packet.dstPort ? packet.dstPort.toString() : '';
            const srcMatch = srcPort.includes(portFilter);
            const dstMatch = dstPort.includes(portFilter);
            if (!srcMatch && !dstMatch) {
                return false;
            }
        }
        
        // Threat filter
        if (threatFilter && threatFilter !== 'all') {
            if (!packet.threat || packet.threat !== threatFilter) {
                return false;
            }
        }
        
        return true;
    } catch (error) {
        console.error('Error in passesFilters:', error);
        return false;
    }
}

function applyFilters() {
    const tableBody = document.getElementById('packetTableBody');
    tableBody.innerHTML = '';
    
    if (allPackets.length === 0) {
        tableBody.innerHTML = '<tr><td colspan="10" style="text-align:center; padding:20px;">Start Capture to see packets</td></tr>';
        return;
    }
    
    // Get filter values
    const protocol = document.getElementById('protocolFilter').value;
    const ip = document.getElementById('ipFilter').value.trim();
    const port = document.getElementById('portFilter').value.trim();
    const threat = document.getElementById('threatFilter').value;
    
    let matchCount = 0;
    
    // Filter packets
    allPackets.forEach(packet => {
        let match = true;
        
        // Protocol filter
        if (protocol !== 'all' && packet.protocol !== protocol) {
            match = false;
        }
        
        // IP filter
        if (ip && match) {
            if (!packet.srcIP.includes(ip) && !packet.dstIP.includes(ip)) {
                match = false;
            }
        }
        
        // Port filter
        if (port && match) {
            if (packet.srcPort.toString() !== port && packet.dstPort.toString() !== port) {
                match = false;
            }
        }
        
        // Threat filter
        if (threat !== 'all' && match) {
            if (packet.threat !== threat) {
                match = false;
            }
        }
        
        if (match) {
            addPacketToTable(packet);
            matchCount++;
        }
    });
    
    if (matchCount === 0) {
        tableBody.innerHTML = '<tr><td colspan="10" style="text-align:center; padding:20px;">No packets match filters</td></tr>';
    }
}

function resetFilters() {
    document.getElementById('protocolFilter').value = 'all';
    document.getElementById('ipFilter').value = '';
    document.getElementById('portFilter').value = '';
    document.getElementById('threatFilter').value = 'all';
    
    // Show all packets
    applyFilters();
}

// Threat monitoring
function addThreatAlert(packet) {
    const alertsContainer = document.getElementById('threatAlerts');
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert-item ${packet.threat}`;
    
    const threatIcon = packet.threat === 'high' ? '🚨' : '⚠️';
    const threatMsg = packet.threat === 'high' ? 'High Risk Threat Detected' : 'Medium Risk Activity';
    
    alertDiv.innerHTML = `
        <span class="alert-icon">${threatIcon}</span>
        <div class="alert-content">
            <strong>${threatMsg}</strong>
            <p>Source: ${packet.srcIP} → ${packet.dstIP}:${packet.dstPort}</p>
            <p>Payload: ${packet.payload}</p>
        </div>
        <span class="alert-time">${new Date().toLocaleTimeString()}</span>
    `;
    
    alertsContainer.insertBefore(alertDiv, alertsContainer.firstChild);
    
    if (alertsContainer.children.length > 10) {
        alertsContainer.removeChild(alertsContainer.lastChild);
    }
}

// Network topology visualization
function drawNetworkTopology() {
    const canvas = document.getElementById('networkCanvas');
    const nodes = Array.from(uniqueIPs).slice(0, 20); // Show top 20 IPs
    
    canvas.innerHTML = '<div class="network-legend"><div class="legend-item"><span class="node local"></span> Local Network</div><div class="legend-item"><span class="node external"></span> External</div><div class="legend-item"><span class="node threat"></span> Threat</div></div>';
    
    nodes.forEach((ip, index) => {
        const node = document.createElement('div');
        node.className = 'network-node';
        
        const isLocal = ip.startsWith('192.168.') || ip.startsWith('10.') || ip.startsWith('172.');
        const hasThreat = allPackets.some(p => (p.srcIP === ip || p.dstIP === ip) && (p.threat === 'high' || p.threat === 'medium'));
        
        if (hasThreat) node.classList.add('threat');
        else if (isLocal) node.classList.add('local');
        else node.classList.add('external');
        
        node.style.left = `${20 + (index % 5) * 80}px`;
        node.style.top = `${50 + Math.floor(index / 5) * 60}px`;
        node.title = ip;
        node.textContent = ip.split('.').pop();
        
        canvas.appendChild(node);
    });
}

// Chart updates
function updateCharts() {
    // Update protocol chart
    const protocolCounts = { TCP: tcpCount, UDP: udpCount, HTTP: 0, HTTPS: 0, DNS: 0, Other: otherCount };
    allPackets.forEach(p => {
        if (p.protocol === 'HTTP') protocolCounts.HTTP++;
        else if (p.protocol === 'HTTPS') protocolCounts.HTTPS++;
        else if (p.protocol === 'DNS') protocolCounts.DNS++;
    });
    
    charts.protocol.data.datasets[0].data = Object.values(protocolCounts);
    charts.protocol.update();
    
    // Update traffic chart
    const now = new Date().toLocaleTimeString();
    charts.traffic.data.labels.push(now);
    charts.traffic.data.datasets[0].data.push(packetRate);
    
    if (charts.traffic.data.labels.length > 20) {
        charts.traffic.data.labels.shift();
        charts.traffic.data.datasets[0].data.shift();
    }
    charts.traffic.update();
}

// Modal functions
function showPacketDetails(packetId) {
    const packet = allPackets.find(p => p.id == packetId);
    if (!packet) return;
    
    const details = `
        <div class="packet-detail">
            <h3>Packet Information</h3>
            <p><strong>Timestamp:</strong> ${packet.fullTimestamp}</p>
            <p><strong>Protocol:</strong> ${packet.protocol}</p>
            <p><strong>Source IP:</strong> ${packet.srcIP}</p>
            <p><strong>Destination IP:</strong> ${packet.dstIP}</p>
            <p><strong>Source Port:</strong> ${packet.srcPort}</p>
            <p><strong>Destination Port:</strong> ${packet.dstPort}</p>
            <p><strong>Packet Size:</strong> ${packet.size} bytes</p>
            <p><strong>Threat Level:</strong> <span class="threat-${packet.threat}">${packet.threat.toUpperCase()}</span></p>
            <p><strong>Full Payload:</strong></p>
            <pre class="payload-full">${packet.payload}</pre>
        </div>
    `;
    
    document.getElementById('packetDetails').innerHTML = details;
    document.getElementById('packetModal').style.display = 'block';
}

function analyzePacket(packetId) {
    const packet = allPackets.find(p => p.id == packetId);
    if (!packet) return;
    
    const analysis = `
        <div class="analysis-detail">
            <h3>Deep Packet Analysis</h3>
            <div class="analysis-section">
                <h4>Header Analysis</h4>
                <p>Protocol: ${packet.protocol}</p>
                <p>Source: ${packet.srcIP}:${packet.srcPort}</p>
                <p>Destination: ${packet.dstIP}:${packet.dstPort}</p>
                <p>Size: ${packet.size} bytes</p>
            </div>
            <div class="analysis-section">
                <h4>Security Assessment</h4>
                <p>Threat Level: <span class="threat-${packet.threat}">${packet.threat.toUpperCase()}</span></p>
                <p>Risk Factors: ${packet.threat === 'high' ? 'Suspicious payload, unusual port' : packet.threat === 'medium' ? 'Moderate risk indicators' : 'No significant risks detected'}</p>
            </div>
            <div class="analysis-section">
                <h4>Payload Analysis</h4>
                <pre>${packet.payload}</pre>
            </div>
        </div>
    `;
    
    document.getElementById('analysisContent').innerHTML = analysis;
    document.getElementById('analysisModal').style.display = 'block';
}

// Export and save functions
function exportToCSV() {
    const headers = ['Timestamp', 'Protocol', 'Source IP', 'Dest IP', 'Src Port', 'Dst Port', 'Size', 'Threat', 'Payload'];
    const csvContent = [headers.join(',')];
    
    allPackets.forEach(packet => {
        const row = [
            packet.fullTimestamp || packet.timestamp,
            packet.protocol,
            packet.srcIP,
            packet.dstIP,
            packet.srcPort,
            packet.dstPort,
            packet.size,
            packet.threat,
            `"${packet.payload.replace(/"/g, '""')}"`
        ];
        csvContent.push(row.join(','));
    });
    
    const blob = new Blob([csvContent.join('\n')], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `network_capture_${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

function saveSession() {
    const sessionData = {
        packets: allPackets,
        stats: { packetCount, tcpCount, udpCount, otherCount, threatCount, dataVolume },
        timestamp: new Date().toISOString()
    };
    
    const blob = new Blob([JSON.stringify(sessionData, null, 2)], { type: 'application/json' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `session_${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

function loadSession() {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.json';
    input.onchange = (e) => {
        const file = e.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = (e) => {
                try {
                    const sessionData = JSON.parse(e.target.result);
                    allPackets = sessionData.packets || [];
                    packetCount = sessionData.stats?.packetCount || 0;
                    tcpCount = sessionData.stats?.tcpCount || 0;
                    udpCount = sessionData.stats?.udpCount || 0;
                    otherCount = sessionData.stats?.otherCount || 0;
                    threatCount = sessionData.stats?.threatCount || 0;
                    dataVolume = sessionData.stats?.dataVolume || 0;
                    
                    // Rebuild UI
                    packetTableBody.innerHTML = '';
                    allPackets.slice(-100).forEach(packet => addPacketToTable(packet));
                    updateStats();
                    alert('Session loaded successfully!');
                } catch (error) {
                    alert('Error loading session file');
                }
            };
            reader.readAsText(file);
        }
    };
    input.click();
}

// Report generation
function generateReport() {
    const reportType = document.getElementById('reportType').value;
    const reportContent = document.getElementById('reportContent');
    
    let report = '';
    
    switch (reportType) {
        case 'summary':
            report = `
                <h4>Traffic Summary Report</h4>
                <p><strong>Generated:</strong> ${new Date().toLocaleString()}</p>
                <p><strong>Total Packets:</strong> ${packetCount}</p>
                <p><strong>TCP Packets:</strong> ${tcpCount}</p>
                <p><strong>UDP Packets:</strong> ${udpCount}</p>
                <p><strong>Data Volume:</strong> ${formatBytes(dataVolume)}</p>
                <p><strong>Unique IPs:</strong> ${uniqueIPs.size}</p>
                <p><strong>Threats Detected:</strong> ${threatCount}</p>
            `;
            break;
        case 'security':
            report = `
                <h4>Security Analysis Report</h4>
                <p><strong>Generated:</strong> ${new Date().toLocaleString()}</p>
                <p><strong>Total Threats:</strong> ${threatCount}</p>
                <p><strong>High Risk Events:</strong> ${allPackets.filter(p => p.threat === 'high').length}</p>
                <p><strong>Medium Risk Events:</strong> ${allPackets.filter(p => p.threat === 'medium').length}</p>
                <p><strong>Security Status:</strong> ${threatCount > 5 ? 'High Alert' : threatCount > 0 ? 'Caution' : 'Normal'}</p>
            `;
            break;
        default:
            report = '<p>Report generated successfully. Select a different report type for more details.</p>';
    }
    
    reportContent.innerHTML = report;
}

// Event listeners
startBtn.addEventListener('click', () => {
    if (!isCapturing) {
        isCapturing = true;
        isPaused = false;
        startBtn.disabled = true;
        stopBtn.disabled = false;
        pauseBtn.disabled = false;
        statusText.textContent = 'Capturing...';
        statusDot.className = 'status-dot running';
        
        captureInterval = setInterval(simulatePacketCapture, Math.random() * 1500 + 500);
    }
});

stopBtn.addEventListener('click', () => {
    if (isCapturing) {
        isCapturing = false;
        isPaused = false;
        startBtn.disabled = false;
        stopBtn.disabled = true;
        pauseBtn.disabled = true;
        pauseBtn.textContent = 'Pause';
        clearInterval(captureInterval);
        statusText.textContent = 'Stopped';
        statusDot.className = 'status-dot stopped';
    }
});

pauseBtn.addEventListener('click', () => {
    if (isCapturing) {
        isPaused = !isPaused;
        pauseBtn.textContent = isPaused ? 'Resume' : 'Pause';
        statusText.textContent = isPaused ? 'Paused' : 'Capturing...';
        statusDot.className = isPaused ? 'status-dot paused' : 'status-dot running';
    }
});

clearBtn.addEventListener('click', () => {
    packetTableBody.innerHTML = '';
    allPackets = [];
    packetCount = tcpCount = udpCount = otherCount = threatCount = dataVolume = 0;
    uniqueIPs.clear();
    updateStats();
    document.getElementById('threatAlerts').innerHTML = '<div class="alert-item safe"><span class="alert-icon">✅</span><div class="alert-content"><strong>System Status: Normal</strong><p>No threats detected</p></div><span class="alert-time">Now</span></div>';
});

exportBtn.addEventListener('click', exportToCSV);
saveBtn.addEventListener('click', saveSession);
loadBtn.addEventListener('click', loadSession);

document.getElementById('generateReport').addEventListener('click', generateReport);

// Modal close events
document.querySelectorAll('.close').forEach(closeBtn => {
    closeBtn.addEventListener('click', (e) => {
        e.target.closest('.modal').style.display = 'none';
    });
});

window.addEventListener('click', (event) => {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
    }
});

// Auto scroll toggle
document.getElementById('autoScrollBtn').addEventListener('click', () => {
    autoScroll = !autoScroll;
    const btn = document.getElementById('autoScrollBtn');
    btn.classList.toggle('active');
    btn.textContent = autoScroll ? 'Auto Scroll' : 'Manual Scroll';
});

// Filter functions are now called directly from HTML onclick

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    initCharts();
    updateStats();
    statusText.textContent = 'Ready';
    statusDot.className = 'status-dot stopped';
});