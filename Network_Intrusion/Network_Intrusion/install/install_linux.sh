#!/bin/bash

echo "========================================"
echo "Network Intrusion Detection System"
echo "Linux Installation Script"
echo "========================================"

# Check for root privileges
if [[ $EUID -ne 0 ]]; then
   echo "ERROR: This script must be run as root (use sudo)"
   exit 1
fi

# Detect Linux distribution
if [ -f /etc/debian_version ]; then
    DISTRO="debian"
    PKG_MANAGER="apt-get"
elif [ -f /etc/redhat-release ]; then
    DISTRO="redhat"
    PKG_MANAGER="yum"
else
    echo "Unsupported Linux distribution"
    exit 1
fi

echo "Detected distribution: $DISTRO"

# Update package manager
echo "Updating package manager..."
if [ "$DISTRO" = "debian" ]; then
    apt-get update
    apt-get install -y software-properties-common
    add-apt-repository ppa:oisf/suricata-stable -y
    apt-get update
else
    yum update -y
    yum install -y epel-release
fi

# Install Suricata
echo "Installing Suricata..."
if [ "$DISTRO" = "debian" ]; then
    apt-get install -y suricata
else
    yum install -y suricata
fi

# Install Python and dependencies
echo "Installing Python dependencies..."
if [ "$DISTRO" = "debian" ]; then
    apt-get install -y python3 python3-pip python3-dev
else
    yum install -y python3 python3-pip python3-devel
fi

pip3 install --upgrade pip
pip3 install -r requirements.txt

# Install additional tools
echo "Installing additional tools..."
if [ "$DISTRO" = "debian" ]; then
    apt-get install -y tcpdump wireshark-common iptables-persistent
else
    yum install -y tcpdump wireshark iptables-services
fi

# Create directories
echo "Creating directories..."
mkdir -p /var/log/suricata
mkdir -p /etc/suricata/rules
mkdir -p logs

# Download Emerging Threats rules
echo "Downloading Emerging Threats rules..."
cd /tmp
wget https://rules.emergingthreats.net/open/suricata/emerging.rules.tar.gz
tar -xzf emerging.rules.tar.gz
cp rules/*.rules /etc/suricata/rules/
cd -

# Copy configuration files
echo "Copying configuration files..."
cp config/suricata.yaml /etc/suricata/
cp rules/*.rules /etc/suricata/rules/

# Configure network interface
echo "Configuring network interface..."
INTERFACE=$(ip route | grep default | awk '{print $5}' | head -1)
echo "Using interface: $INTERFACE"

# Update suricata.yaml with correct interface
sed -i "s/eth0/$INTERFACE/g" /etc/suricata/suricata.yaml

# Set up Suricata service
echo "Setting up Suricata service..."
systemctl enable suricata
systemctl daemon-reload

# Configure firewall
echo "Configuring firewall..."
if command -v ufw &> /dev/null; then
    ufw allow 22/tcp
    ufw allow 3000/tcp  # For dashboard
    ufw --force enable
elif command -v firewall-cmd &> /dev/null; then
    firewall-cmd --permanent --add-port=22/tcp
    firewall-cmd --permanent --add-port=3000/tcp
    firewall-cmd --reload
fi

# Create startup scripts
echo "Creating startup scripts..."
cat > start_nids.sh << 'EOF'
#!/bin/bash
echo "Starting NIDS..."
systemctl start suricata
python3 scripts/nids_monitor.py &
echo "NIDS started successfully"
EOF

cat > stop_nids.sh << 'EOF'
#!/bin/bash
echo "Stopping NIDS..."
systemctl stop suricata
pkill -f nids_monitor.py
echo "NIDS stopped"
EOF

chmod +x start_nids.sh stop_nids.sh

# Set up log rotation
echo "Setting up log rotation..."
cat > /etc/logrotate.d/suricata << 'EOF'
/var/log/suricata/*.log {
    daily
    missingok
    rotate 7
    compress
    notifempty
    create 640 root root
    postrotate
        systemctl reload suricata
    endscript
}
EOF

# Create systemd service for NIDS monitor
echo "Creating NIDS monitor service..."
cat > /etc/systemd/system/nids-monitor.service << 'EOF'
[Unit]
Description=NIDS Monitor Service
After=network.target suricata.service
Requires=suricata.service

[Service]
Type=simple
User=root
WorkingDirectory=/opt/nids
ExecStart=/usr/bin/python3 scripts/nids_monitor.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Install NIDS to /opt
echo "Installing NIDS to /opt/nids..."
mkdir -p /opt/nids
cp -r . /opt/nids/
chown -R root:root /opt/nids

systemctl enable nids-monitor
systemctl daemon-reload

# Test Suricata configuration
echo "Testing Suricata configuration..."
suricata -T -c /etc/suricata/suricata.yaml

if [ $? -eq 0 ]; then
    echo "========================================"
    echo "Installation completed successfully!"
    echo "========================================"
    echo ""
    echo "Next steps:"
    echo "1. Review configuration in /etc/suricata/suricata.yaml"
    echo "2. Customize rules in /etc/suricata/rules/"
    echo "3. Run './start_nids.sh' to start monitoring"
    echo "4. Check logs in /var/log/suricata/"
    echo ""
    echo "Commands:"
    echo "  Start NIDS: ./start_nids.sh"
    echo "  Stop NIDS:  ./stop_nids.sh"
    echo "  Status:     systemctl status suricata"
    echo "========================================"
else
    echo "ERROR: Suricata configuration test failed!"
    echo "Please check /var/log/suricata/suricata.log for details"
    exit 1
fi