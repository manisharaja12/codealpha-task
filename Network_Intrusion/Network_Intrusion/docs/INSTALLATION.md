# NIDS Installation Guide

## Prerequisites

### System Requirements
- **Operating System**: Windows 10/11 or Linux (Ubuntu 18.04+, CentOS 7+)
- **RAM**: Minimum 4GB, Recommended 8GB+
- **Storage**: 10GB free space
- **Network**: Administrative access to configure network interfaces
- **Python**: Version 3.8 or higher

### Required Privileges
- **Windows**: Administrator privileges
- **Linux**: Root access (sudo)

## Installation Methods

### Method 1: Automated Installation (Recommended)

#### Windows
1. Open Command Prompt as Administrator
2. Navigate to the project directory
3. Run the installation script:
```cmd
cd install
install_windows.bat
```

#### Linux
1. Open terminal with sudo privileges
2. Navigate to the project directory
3. Make the script executable and run:
```bash
cd install
chmod +x install_linux.sh
sudo ./install_linux.sh
```

### Method 2: Manual Installation

#### Step 1: Install Suricata

**Windows:**
1. Download Suricata from: https://suricata-ids.org/download/
2. Install the MSI package
3. Add Suricata to system PATH

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo add-apt-repository ppa:oisf/suricata-stable
sudo apt-get update
sudo apt-get install suricata
```

**Linux (CentOS/RHEL):**
```bash
sudo yum install epel-release
sudo yum install suricata
```

#### Step 2: Install Python Dependencies
```bash
pip install -r requirements.txt
```

#### Step 3: Configure Suricata
1. Copy `config/suricata.yaml` to Suricata configuration directory
2. Copy custom rules from `rules/` to Suricata rules directory
3. Update network interface settings in configuration

#### Step 4: Download Rule Sets
```bash
# Download Emerging Threats rules
wget https://rules.emergingthreats.net/open/suricata/emerging.rules.tar.gz
tar -xzf emerging.rules.tar.gz
cp rules/*.rules /etc/suricata/rules/
```

## Configuration

### Network Interface Setup

#### Windows
1. Identify your network interface:
```cmd
ipconfig
```
2. Update `suricata.yaml` with the correct interface name
3. Ensure the interface supports promiscuous mode

#### Linux
1. Identify your network interface:
```bash
ip addr show
```
2. Update `suricata.yaml` with the correct interface name
3. Configure interface for monitoring:
```bash
sudo ip link set dev eth0 promisc on
```

### Firewall Configuration

#### Windows
The installation script automatically configures Windows Firewall.
Manual configuration:
```cmd
netsh advfirewall firewall add rule name="NIDS Suricata" dir=in action=allow program="C:\Program Files\Suricata\suricata.exe"
```

#### Linux
```bash
# UFW (Ubuntu)
sudo ufw allow 22/tcp
sudo ufw allow 3000/tcp
sudo ufw enable

# Firewalld (CentOS)
sudo firewall-cmd --permanent --add-port=22/tcp
sudo firewall-cmd --permanent --add-port=3000/tcp
sudo firewall-cmd --reload
```

## Verification

### Test Suricata Configuration
```bash
# Linux
suricata -T -c /etc/suricata/suricata.yaml

# Windows
"C:\Program Files\Suricata\suricata.exe" -T -c config\suricata.yaml
```

### Start NIDS Services
```bash
# Use provided scripts
./start_nids.sh    # Linux
start_nids.bat     # Windows

# Or manually
systemctl start suricata  # Linux
net start "Suricata-NIDS" # Windows
```

### Check Service Status
```bash
# Linux
systemctl status suricata
systemctl status nids-monitor

# Windows
sc query "Suricata-NIDS"
```

## Troubleshooting

### Common Issues

#### 1. Permission Denied
**Solution**: Ensure running with administrator/root privileges

#### 2. Network Interface Not Found
**Solution**: 
- Check interface name with `ipconfig` (Windows) or `ip addr` (Linux)
- Update `suricata.yaml` with correct interface name

#### 3. Rules Not Loading
**Solution**:
- Verify rules syntax with `suricata -T`
- Check file permissions on rules directory
- Ensure rules files are in correct format

#### 4. High CPU Usage
**Solution**:
- Adjust threading configuration in `suricata.yaml`
- Reduce rule complexity or number of active rules
- Increase system resources

#### 5. Missing Dependencies
**Solution**:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Log Locations

#### Windows
- Suricata logs: `C:\Program Files\Suricata\log\`
- NIDS logs: `logs/`
- Windows Event Log: Event Viewer → Applications and Services Logs

#### Linux
- Suricata logs: `/var/log/suricata/`
- NIDS logs: `/opt/nids/logs/`
- System logs: `/var/log/syslog` or `journalctl -u suricata`

### Performance Tuning

#### Memory Optimization
```yaml
# In suricata.yaml
detect-engine:
  - sgh-mpm-context: single
  - inspection-recursion-limit: 3000

threading:
  detect-thread-ratio: 1.5
```

#### Network Performance
```yaml
# Increase buffer sizes
af-packet:
  - interface: eth0
    buffer-size: 64mb
    ring-size: 2048
```

## Next Steps

After successful installation:

1. **Configure Rules**: Review and customize detection rules in `rules/`
2. **Set Up Monitoring**: Configure email notifications and response actions
3. **Test System**: Generate test traffic to verify detection
4. **Dashboard Setup**: Access visualization dashboard
5. **Maintenance**: Set up log rotation and regular updates

## Support

For additional help:
- Check project documentation in `docs/`
- Review log files for error messages
- Consult Suricata documentation: https://suricata.readthedocs.io/
- Submit issues to project repository