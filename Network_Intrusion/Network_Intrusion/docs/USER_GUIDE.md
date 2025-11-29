# NIDS User Guide

## Getting Started

### Quick Start
1. **Install the system**: Run the appropriate installation script for your OS
2. **Configure network interfaces**: Update `config/suricata.yaml` with your network settings
3. **Start monitoring**: Execute `start_nids.bat` (Windows) or `./start_nids.sh` (Linux)
4. **Access dashboard**: Open http://localhost:3000 in your web browser

### System Requirements Check
Before starting, ensure your system meets the requirements:
- Administrative/root privileges
- Python 3.8+ installed
- Network interface in promiscuous mode capability
- Sufficient disk space for logs (recommended: 10GB+)

## Configuration

### Network Interface Configuration

#### Identifying Your Network Interface

**Windows:**
```cmd
ipconfig
```
Look for your active network adapter (usually "Ethernet" or "Wi-Fi").

**Linux:**
```bash
ip addr show
# or
ifconfig
```
Look for your active interface (usually eth0, ens33, or similar).

#### Updating Suricata Configuration

Edit `config/suricata.yaml`:

```yaml
af-packet:
  - interface: YOUR_INTERFACE_NAME  # Replace with your interface
    cluster-id: 99
    cluster-type: cluster_flow
    defrag: yes
```

### Rule Configuration

#### Understanding Rule Structure
```
alert tcp any any -> $HOME_NET any (msg:"NIDS: Port Scan Detected"; flags:S; threshold: type both, track by_src, count 10, seconds 60; sid:1000001; rev:1;)
```

**Components:**
- `alert`: Action (alert, pass, drop, reject)
- `tcp`: Protocol (tcp, udp, icmp, ip)
- `any any`: Source IP and port
- `-> $HOME_NET any`: Direction and destination
- `msg`: Alert message
- `flags:S`: TCP flags (S=SYN, A=ACK, etc.)
- `threshold`: Rate limiting
- `sid`: Unique rule ID

#### Adding Custom Rules

1. Edit `rules/custom-rules.rules`
2. Add your rule following the format above
3. Restart Suricata to load new rules

**Example - Detect specific malware:**
```
alert tcp any any -> any any (msg:"NIDS: Malware XYZ Communication"; content:"malware_signature"; sid:2000001; rev:1;)
```

### Alert Configuration

#### Alert Outputs
Configure in `config/suricata.yaml`:

```yaml
outputs:
  - fast:
      enabled: yes
      filename: fast.log
  - eve-log:
      enabled: yes
      filename: eve.json
      types:
        - alert
        - http
        - dns
```

#### Email Notifications
Edit `scripts/nids_monitor.py`:

```python
config = {
    "email_alerts": True,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "email_user": "your_email@gmail.com",
    "email_pass": "your_app_password",
    "alert_email": "security@yourcompany.com"
}
```

## Operating the System

### Starting the NIDS

**Windows:**
```cmd
start_nids.bat
```

**Linux:**
```bash
./start_nids.sh
```

### Stopping the NIDS

**Windows:**
```cmd
stop_nids.bat
```

**Linux:**
```bash
./stop_nids.sh
```

### Checking System Status

**Windows:**
```cmd
sc query "Suricata-NIDS"
tasklist | findstr python
```

**Linux:**
```bash
systemctl status suricata
systemctl status nids-monitor
ps aux | grep suricata
```

## Dashboard Usage

### Accessing the Dashboard
Open your web browser and navigate to: `http://localhost:3000`

### Dashboard Components

#### 1. Statistics Overview
- **Total Alerts (24h)**: Number of alerts in the last 24 hours
- **Critical Alerts**: High-priority security events
- **Blocked IPs**: Currently blocked IP addresses
- **Active Threats**: Unique attacking IPs in the last hour

#### 2. Alert Severity Distribution
Pie chart showing the breakdown of alerts by severity:
- **Critical (Red)**: Immediate action required
- **High (Orange)**: Urgent attention needed
- **Medium (Yellow)**: Monitor closely
- **Low (Green)**: Informational

#### 3. Alerts Timeline
Line graph showing alert frequency over the last 24 hours, helping identify attack patterns and peak activity periods.

#### 4. Recent Alerts Table
Real-time list of the most recent security alerts with:
- Timestamp
- Source IP address
- Alert signature/description
- Severity level
- Block IP action button

### Dashboard Actions

#### Blocking IPs
1. In the Recent Alerts table, click "Block IP" next to any alert
2. Confirm the action in the popup dialog
3. The IP will be automatically blocked using firewall rules
4. Blocked IPs counter will update immediately

#### Real-time Updates
The dashboard automatically refreshes every 30 seconds and receives real-time updates via WebSocket connections when new alerts occur.

## Response Management

### Automated Response Actions

The system automatically performs these actions for high-severity alerts:

1. **IP Blocking**: Malicious IPs are blocked using firewall rules
2. **Email Notifications**: Critical alerts trigger email notifications
3. **Incident Logging**: All responses are logged for audit purposes

### Manual Response Actions

#### Blocking Additional IPs
```python
python scripts/response_handler.py
# Follow prompts to block specific IPs
```

#### Unblocking IPs
```python
from scripts.response_handler import ResponseHandler
handler = ResponseHandler()
handler.unblock_ip("192.168.1.100")
```

#### Emergency Unblock All
```python
from scripts.response_handler import ResponseHandler
handler = ResponseHandler()
handler.emergency_unblock_all()
```

## Log Management

### Log Locations

**Windows:**
- Suricata logs: `C:\Program Files\Suricata\log\`
- NIDS logs: `logs\`
- Dashboard logs: `logs\dashboard.db`

**Linux:**
- Suricata logs: `/var/log/suricata/`
- NIDS logs: `/opt/nids/logs/`
- System logs: `/var/log/syslog`

### Log Types

#### 1. EVE JSON Log (`eve.json`)
Structured JSON format containing detailed alert information:
```json
{
  "timestamp": "2024-01-15T10:30:45.123456+0000",
  "event_type": "alert",
  "src_ip": "192.168.1.100",
  "dest_ip": "192.168.1.10",
  "alert": {
    "signature": "NIDS: Port Scan Detected",
    "severity": 2,
    "category": "Attempted Information Leak"
  }
}
```

#### 2. Fast Log (`fast.log`)
Human-readable alert format:
```
01/15/2024-10:30:45.123456  [**] [1:1000001:1] NIDS: Port Scan Detected [**] [Classification: Attempted Information Leak] [Priority: 2] {TCP} 192.168.1.100:54321 -> 192.168.1.10:80
```

#### 3. Incident Log (`incidents.json`)
Processed incidents with response actions:
```json
{
  "timestamp": "2024-01-15T10:30:45.123456",
  "src_ip": "192.168.1.100",
  "signature": "NIDS: Port Scan Detected",
  "response_actions": ["ip_blocked", "email_sent"],
  "status": "active"
}
```

### Log Rotation

Logs are automatically rotated to prevent disk space issues:
- Daily rotation for text logs
- Size-based rotation for JSON logs (32MB limit)
- Compressed archives kept for 7 days

## Testing and Validation

### Testing Detection Capabilities

Use the included test script to validate your NIDS:

```bash
python scripts/test_attacks.py
```

**Available Test Attacks:**
1. **Port Scan**: SYN and Connect scans
2. **SSH Brute Force**: Multiple login attempts
3. **DoS Attack**: SYN flood and UDP flood
4. **Malicious Payloads**: SQL injection, XSS, command injection
5. **Reconnaissance**: ICMP sweeps, DNS enumeration
6. **Lateral Movement**: SMB enumeration
7. **Data Exfiltration**: Large data transfers

### Verifying Detection

After running tests:
1. Check the dashboard for new alerts
2. Review `logs/eve.json` for detailed events
3. Verify blocked IPs in the dashboard
4. Check email notifications (if configured)

## Troubleshooting

### Common Issues

#### 1. No Alerts Appearing
**Possible Causes:**
- Incorrect network interface configuration
- No network traffic on monitored interface
- Rules not loading properly

**Solutions:**
```bash
# Check Suricata status
systemctl status suricata  # Linux
sc query "Suricata-NIDS"   # Windows

# Test configuration
suricata -T -c config/suricata.yaml

# Check interface traffic
tcpdump -i YOUR_INTERFACE -c 10
```

#### 2. High CPU Usage
**Solutions:**
- Reduce active rules
- Adjust threading configuration
- Increase system resources
- Optimize rule performance

#### 3. Dashboard Not Accessible
**Solutions:**
```bash
# Check if dashboard is running
netstat -an | grep 3000

# Restart dashboard
python dashboard/web_dashboard.py

# Check firewall settings
```

#### 4. Email Notifications Not Working
**Solutions:**
- Verify SMTP settings
- Check email credentials
- Test with Gmail app passwords
- Review firewall rules for SMTP ports

### Performance Optimization

#### 1. Rule Optimization
- Disable unused rule categories
- Use specific IP ranges instead of "any"
- Optimize regular expressions
- Use fast pattern matching

#### 2. System Tuning
```yaml
# In suricata.yaml
threading:
  detect-thread-ratio: 1.5
  
detect-engine:
  - sgh-mpm-context: single
  - inspection-recursion-limit: 3000
```

#### 3. Network Interface Tuning
```bash
# Linux - increase buffer sizes
echo 'net.core.rmem_max = 134217728' >> /etc/sysctl.conf
echo 'net.core.netdev_max_backlog = 5000' >> /etc/sysctl.conf
sysctl -p
```

## Maintenance

### Regular Maintenance Tasks

#### Daily
- Review dashboard alerts
- Check system performance
- Verify log rotation

#### Weekly
- Update threat intelligence rules
- Review blocked IP list
- Analyze attack trends
- Test backup procedures

#### Monthly
- Update Suricata version
- Review and tune rules
- System performance analysis
- Security assessment

### Rule Updates

#### Automatic Updates (Linux)
```bash
# Add to crontab for daily updates
0 2 * * * /opt/nids/scripts/update_rules.sh
```

#### Manual Updates
```bash
# Download latest Emerging Threats rules
wget https://rules.emergingthreats.net/open/suricata/emerging.rules.tar.gz
tar -xzf emerging.rules.tar.gz
cp rules/*.rules /etc/suricata/rules/
systemctl reload suricata
```

### Backup Procedures

#### Configuration Backup
```bash
# Create backup
tar -czf nids_config_backup_$(date +%Y%m%d).tar.gz config/ rules/

# Restore backup
tar -xzf nids_config_backup_YYYYMMDD.tar.gz
```

#### Log Backup
```bash
# Compress and archive old logs
gzip logs/*.log
mv logs/*.gz /backup/location/
```

## Advanced Configuration

### Custom Rule Development

#### Rule Testing
```bash
# Test single rule
suricata -T -S "alert tcp any any -> any any (msg:\"Test Rule\"; sid:999999;)"

# Test rule file
suricata -T -S rules/test.rules
```

#### Performance Testing
```bash
# Monitor rule performance
suricata --engine-analysis
```

### Integration with SIEM

#### Splunk Integration
```bash
# Configure Splunk Universal Forwarder
[monitor://logs/eve.json]
sourcetype = suricata
index = security
```

#### ELK Stack Integration
```yaml
# Logstash configuration
input {
  file {
    path => "/var/log/suricata/eve.json"
    codec => "json"
  }
}
```

This user guide provides comprehensive information for operating and maintaining your NIDS deployment. For additional support, consult the project documentation or community resources.