// Advanced Features for Network Sniffer

let captureSpeed = 1000; // Default 1 second
let alertsEnabled = false;
let anomalyThreshold = 10; // packets per second
let securityAlerts = [];

// Toggle Alerts Panel
function toggleAlerts() {
    const panel = document.getElementById('alertsPanel');
    alertsEnabled = !alertsEnabled;
    panel.style.display = alertsEnabled ? 'block' : 'none';
    
    if (alertsEnabled) {
        document.getElementById('alertsBtn').textContent = '🔕 Hide Alerts';
        startSecurityMonitoring();
    } else {
        document.getElementById('alertsBtn').textContent = '🔔 Alerts';
    }
}

// Toggle Search Panel
function toggleSearch() {
    const panel = document.getElementById('searchPanel');
    const isVisible = panel.style.display === 'block';
    panel.style.display = isVisible ? 'none' : 'block';
    
    document.getElementById('searchBtn').textContent = isVisible ? '🔍 Search' : '❌ Close';
}

// Change Capture Speed
function changeSpeed() {
    const speed = document.getElementById('speedControl').value;
    
    switch(speed) {
        case 'slow': captureSpeed = 2000; break;
        case 'normal': captureSpeed = 1000; break;
        case 'fast': captureSpeed = 500; break;
        case 'turbo': captureSpeed = 200; break;
    }
    
    // Restart capture with new speed if running
    if (isCapturing) {
        clearInterval(captureInterval);
        captureInterval = setInterval(simulatePacketCapture, captureSpeed);
    }
}

// Auto Filter - Automatically filter suspicious traffic
function autoFilter() {
    // Filter for high-risk packets
    document.getElementById('threatFilter').value = 'high';
    applyFilters();
    
    // Show notification
    showNotification('Auto-filtered to show high-risk packets only', 'warning');
}

// Advanced Search Function
function advancedSearch() {
    const payloadSearch = document.getElementById('payloadSearch').value.toLowerCase();
    const timeSearch = document.getElementById('timeSearch').value;
    const sizeFilter = document.getElementById('sizeFilter').value;
    
    const tableBody = document.getElementById('packetTableBody');
    tableBody.innerHTML = '';
    
    let results = 0;
    
    allPackets.forEach(packet => {
        let match = true;
        
        // Payload search
        if (payloadSearch && !packet.payload.toLowerCase().includes(payloadSearch)) {
            match = false;
        }
        
        // Size filter
        if (sizeFilter !== 'all' && match) {
            const size = packet.size;
            if (sizeFilter === 'small' && size >= 100) match = false;
            if (sizeFilter === 'medium' && (size < 100 || size > 1000)) match = false;
            if (sizeFilter === 'large' && size <= 1000) match = false;
        }
        
        // Time filter (simplified)
        if (timeSearch && match) {
            const packetTime = packet.timestamp || '';
            if (!packetTime.includes(timeSearch.split('-')[0])) match = false;
        }
        
        if (match) {
            addPacketToTable(packet);
            results++;
        }
    });
    
    showNotification(`Found ${results} packets matching search criteria`, 'info');
}

// Deep Analysis
function deepAnalysis() {
    const analysis = {
        totalPackets: allPackets.length,
        protocols: {},
        topIPs: {},
        suspiciousActivity: [],
        dataTransfer: 0
    };
    
    allPackets.forEach(packet => {
        // Protocol analysis
        analysis.protocols[packet.protocol] = (analysis.protocols[packet.protocol] || 0) + 1;
        
        // IP analysis
        analysis.topIPs[packet.srcIP] = (analysis.topIPs[packet.srcIP] || 0) + 1;
        
        // Data transfer
        analysis.dataTransfer += packet.size;
        
        // Suspicious activity
        if (packet.threat === 'high' || packet.threat === 'medium') {
            analysis.suspiciousActivity.push(packet);
        }
    });
    
    // Show analysis modal
    showAnalysisModal(analysis);
}

// Detect Anomalies
function detectAnomalies() {
    const anomalies = [];
    const ipCounts = {};
    const portCounts = {};
    const protocolCounts = {};
    const sizeCounts = { small: 0, medium: 0, large: 0 };
    
    allPackets.forEach(packet => {
        // Count IPs
        ipCounts[packet.srcIP] = (ipCounts[packet.srcIP] || 0) + 1;
        
        // Count ports
        if (packet.srcPort !== '-') {
            portCounts[packet.srcPort] = (portCounts[packet.srcPort] || 0) + 1;
        }
        
        // Count protocols
        protocolCounts[packet.protocol] = (protocolCounts[packet.protocol] || 0) + 1;
        
        // Count sizes
        if (packet.size < 100) sizeCounts.small++;
        else if (packet.size < 1000) sizeCounts.medium++;
        else sizeCounts.large++;
    });
    
    // Find IP anomalies
    Object.entries(ipCounts).forEach(([ip, count]) => {
        if (count > anomalyThreshold) {
            anomalies.push({
                type: 'High Traffic Volume',
                description: `IP ${ip} generated ${count} packets`,
                severity: count > 20 ? 'high' : 'medium',
                recommendation: 'Monitor this IP for potential DDoS or scanning activity'
            });
        }
    });
    
    // Find port anomalies
    Object.entries(portCounts).forEach(([port, count]) => {
        if (count > 5 && ['22', '23', '3389', '21', '25'].includes(port)) {
            anomalies.push({
                type: 'Suspicious Port Activity',
                description: `Port ${port} accessed ${count} times`,
                severity: 'high',
                recommendation: 'Check for brute force attacks or unauthorized access attempts'
            });
        }
    });
    
    // Find protocol anomalies
    const totalPackets = allPackets.length;
    Object.entries(protocolCounts).forEach(([protocol, count]) => {
        const percentage = (count / totalPackets) * 100;
        if (percentage > 80) {
            anomalies.push({
                type: 'Protocol Dominance',
                description: `${protocol} represents ${Math.round(percentage)}% of traffic`,
                severity: 'medium',
                recommendation: 'Investigate if this traffic pattern is expected'
            });
        }
    });
    
    // Check for size anomalies
    if (sizeCounts.large > sizeCounts.small + sizeCounts.medium) {
        anomalies.push({
            type: 'Large Packet Dominance',
            description: `${sizeCounts.large} large packets detected`,
            severity: 'low',
            recommendation: 'Monitor for potential data exfiltration'
        });
    }
    
    // Show in modal
    const modal = document.getElementById('anomaliesModal');
    const content = document.getElementById('anomaliesContent');
    
    if (anomalies.length === 0) {
        content.innerHTML = `
            <div class="no-anomalies">
                <div class="success-icon">✅</div>
                <h3>No Anomalies Detected</h3>
                <p>Network traffic appears normal based on current analysis.</p>
                <div class="analysis-summary">
                    <p><strong>Analyzed:</strong> ${totalPackets} packets</p>
                    <p><strong>Unique IPs:</strong> ${Object.keys(ipCounts).length}</p>
                    <p><strong>Protocols:</strong> ${Object.keys(protocolCounts).join(', ')}</p>
                </div>
            </div>
        `;
    } else {
        content.innerHTML = `
            <div class="anomalies-list">
                <div class="anomaly-summary">
                    <h3>🔍 ${anomalies.length} Anomal${anomalies.length === 1 ? 'y' : 'ies'} Detected</h3>
                    <p>Review the following unusual patterns in your network traffic:</p>
                </div>
                
                ${anomalies.map((anomaly, index) => `
                    <div class="anomaly-item severity-${anomaly.severity}">
                        <div class="anomaly-header">
                            <span class="anomaly-type">${anomaly.type}</span>
                            <span class="severity-badge ${anomaly.severity}">${anomaly.severity.toUpperCase()}</span>
                        </div>
                        <p class="anomaly-description">${anomaly.description}</p>
                        <p class="anomaly-recommendation"><strong>Recommendation:</strong> ${anomaly.recommendation}</p>
                    </div>
                `).join('')}
                
                <div class="anomaly-actions">
                    <button onclick="exportAnomalies()" class="btn small">Export Report</button>
                    <button onclick="document.getElementById('anomaliesModal').style.display='none'" class="btn small secondary">Close</button>
                </div>
            </div>
        `;
    }
    
    modal.style.display = 'block';
}

// Show Statistics
function showStatistics() {
    const stats = {
        totalPackets: allPackets.length,
        avgPacketSize: allPackets.reduce((sum, p) => sum + p.size, 0) / allPackets.length || 0,
        protocolDistribution: {},
        threatLevels: { safe: 0, low: 0, medium: 0, high: 0 },
        uniqueIPs: new Set(allPackets.map(p => p.srcIP)).size,
        timeSpan: getTimeSpan(),
        totalDataVolume: allPackets.reduce((sum, p) => sum + p.size, 0)
    };
    
    allPackets.forEach(packet => {
        stats.protocolDistribution[packet.protocol] = (stats.protocolDistribution[packet.protocol] || 0) + 1;
        stats.threatLevels[packet.threat]++;
    });
    
    // Show in modal
    const modal = document.getElementById('statsModal');
    const content = document.getElementById('statsContent');
    
    content.innerHTML = `
        <div class="stats-dashboard">
            <div class="stats-row">
                <div class="stat-box">
                    <h3>📊 Traffic Overview</h3>
                    <p><strong>Total Packets:</strong> ${stats.totalPackets}</p>
                    <p><strong>Data Volume:</strong> ${formatBytes(stats.totalDataVolume)}</p>
                    <p><strong>Average Size:</strong> ${Math.round(stats.avgPacketSize)} bytes</p>
                    <p><strong>Unique IPs:</strong> ${stats.uniqueIPs}</p>
                    <p><strong>Time Span:</strong> ${stats.timeSpan}</p>
                </div>
                
                <div class="stat-box">
                    <h3>🔒 Security Status</h3>
                    <p><span class="threat-safe">✅ Safe:</span> ${stats.threatLevels.safe}</p>
                    <p><span class="threat-low">⚠️ Low Risk:</span> ${stats.threatLevels.low}</p>
                    <p><span class="threat-medium">🔶 Medium Risk:</span> ${stats.threatLevels.medium}</p>
                    <p><span class="threat-high">🚨 High Risk:</span> ${stats.threatLevels.high}</p>
                </div>
            </div>
            
            <div class="stats-row">
                <div class="stat-box full-width">
                    <h3>📡 Protocol Distribution</h3>
                    <div class="protocol-bars">
                        ${Object.entries(stats.protocolDistribution).map(([protocol, count]) => {
                            const percentage = Math.round((count / stats.totalPackets) * 100);
                            return `
                                <div class="protocol-bar">
                                    <span class="protocol-name">${protocol}</span>
                                    <div class="bar-container">
                                        <div class="bar-fill protocol-${protocol.toLowerCase()}" style="width: ${percentage}%"></div>
                                    </div>
                                    <span class="protocol-count">${count} (${percentage}%)</span>
                                </div>
                            `;
                        }).join('')}
                    </div>
                </div>
            </div>
        </div>
    `;
    
    modal.style.display = 'block';
}

// Export to PDF
function exportPDF() {
    const content = generatePDFContent();
    const blob = new Blob([content], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `network_analysis_${new Date().toISOString().slice(0, 10)}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    
    showNotification('Network analysis report exported!', 'success');
}

// Security Monitoring
function startSecurityMonitoring() {
    setInterval(() => {
        if (!alertsEnabled) return;
        
        const recentPackets = allPackets.slice(-10);
        const highRiskCount = recentPackets.filter(p => p.threat === 'high').length;
        
        if (highRiskCount > 3) {
            addSecurityAlert('Multiple high-risk packets detected!', 'critical');
        }
        
        // Check for port scanning
        const uniquePorts = new Set(recentPackets.map(p => p.dstPort));
        if (uniquePorts.size > 8) {
            addSecurityAlert('Possible port scanning detected', 'warning');
        }
    }, 5000);
}

// Add Security Alert
function addSecurityAlert(message, level) {
    const alert = {
        message,
        level,
        time: new Date().toLocaleTimeString(),
        id: Date.now()
    };
    
    securityAlerts.unshift(alert);
    if (securityAlerts.length > 20) securityAlerts.pop();
    
    updateAlertsDisplay();
    
    // Show notification
    showNotification(message, level);
}

// Update Alerts Display
function updateAlertsDisplay() {
    const alertsList = document.getElementById('alertsList');
    alertsList.innerHTML = '';
    
    securityAlerts.forEach(alert => {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert-item ${alert.level}`;
        alertDiv.innerHTML = `
            <span class="alert-time">${alert.time}</span>
            <span class="alert-message">${alert.message}</span>
            <button onclick="dismissAlert(${alert.id})" class="btn tiny">×</button>
        `;
        alertsList.appendChild(alertDiv);
    });
}

// Dismiss Alert
function dismissAlert(id) {
    securityAlerts = securityAlerts.filter(alert => alert.id !== id);
    updateAlertsDisplay();
}

// Show Notification
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.classList.add('show');
    }, 100);
    
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => document.body.removeChild(notification), 300);
    }, 3000);
}

// Toggle Auto Scroll
function toggleAutoScroll() {
    autoScroll = !autoScroll;
    const btn = document.getElementById('autoScrollBtn');
    btn.textContent = autoScroll ? 'Auto Scroll' : 'Manual Scroll';
    btn.classList.toggle('active');
}

// Helper Functions
function getTimeSpan() {
    if (allPackets.length < 2) return 'N/A';
    const first = new Date(allPackets[0].fullTimestamp || Date.now());
    const last = new Date(allPackets[allPackets.length - 1].fullTimestamp || Date.now());
    return Math.round((last - first) / 1000) + ' seconds';
}

function generatePDFContent() {
    return `
NETWORK TRAFFIC ANALYSIS REPORT
Generated: ${new Date().toLocaleString()}

SUMMARY:
- Total Packets: ${allPackets.length}
- Unique IPs: ${new Set(allPackets.map(p => p.srcIP)).size}
- Threats Detected: ${allPackets.filter(p => p.threat === 'high' || p.threat === 'medium').length}
- Data Volume: ${formatBytes(allPackets.reduce((sum, p) => sum + p.size, 0))}

PROTOCOL DISTRIBUTION:
${Object.entries(allPackets.reduce((acc, p) => {
    acc[p.protocol] = (acc[p.protocol] || 0) + 1;
    return acc;
}, {})).map(([protocol, count]) => `- ${protocol}: ${count} packets`).join('\n')}

SECURITY ALERTS:
${securityAlerts.map(alert => `[${alert.time}] ${alert.level.toUpperCase()}: ${alert.message}`).join('\n')}
    `;
}

// Modal Functions
function showAnalysisModal(analysis) {
    const modal = document.getElementById('analysisModal');
    const content = document.getElementById('analysisContent');
    
    content.innerHTML = `
        <h3>Deep Network Analysis</h3>
        <div class="analysis-grid">
            <div class="analysis-card">
                <h4>Traffic Summary</h4>
                <p>Total Packets: ${analysis.totalPackets}</p>
                <p>Data Transfer: ${formatBytes(analysis.dataTransfer)}</p>
                <p>Suspicious Activity: ${analysis.suspiciousActivity.length} incidents</p>
            </div>
            <div class="analysis-card">
                <h4>Protocol Breakdown</h4>
                ${Object.entries(analysis.protocols).map(([protocol, count]) => 
                    `<p>${protocol}: ${count} packets (${Math.round(count/analysis.totalPackets*100)}%)</p>`
                ).join('')}
            </div>
            <div class="analysis-card">
                <h4>Top Source IPs</h4>
                ${Object.entries(analysis.topIPs).slice(0, 5).map(([ip, count]) => 
                    `<p>${ip}: ${count} packets</p>`
                ).join('')}
            </div>
        </div>
    `;
    
    modal.style.display = 'block';
}

// Export Anomalies Report
function exportAnomalies() {
    const anomalies = document.querySelectorAll('.anomaly-item');
    let report = 'NETWORK ANOMALIES REPORT\n';
    report += '='.repeat(50) + '\n';
    report += `Generated: ${new Date().toLocaleString()}\n\n`;
    
    anomalies.forEach((item, index) => {
        const type = item.querySelector('.anomaly-type').textContent;
        const description = item.querySelector('.anomaly-description').textContent;
        const recommendation = item.querySelector('.anomaly-recommendation').textContent;
        
        report += `${index + 1}. ${type}\n`;
        report += `   ${description}\n`;
        report += `   ${recommendation}\n\n`;
    });
    
    const blob = new Blob([report], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `anomalies_report_${new Date().toISOString().slice(0, 10)}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    
    showNotification('Anomalies report exported!', 'success');
}