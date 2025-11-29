# Network Intrusion Detection System (NIDS)

## Project Overview
A complete Network Intrusion Detection System built with Suricata, featuring real-time monitoring, automated response mechanisms, and visualization dashboards.

## Why Suricata?
- **Multi-threading**: Better performance on multi-core systems
- **Built-in JSON logging**: Native support for structured logs
- **Modern architecture**: More efficient packet processing
- **Active development**: Regular updates and community support

## Features
1. Real-time network traffic monitoring
2. Custom detection rules for various attack types
3. Automated response mechanisms (IP blocking, notifications)
4. Visual dashboards and reporting
5. Cross-platform compatibility (Windows/Linux)

## Project Structure
```
Network_Intrusion/
├── config/                 # Configuration files
├── rules/                  # Custom Suricata rules
├── scripts/               # Automation and response scripts
├── dashboard/             # Visualization components
├── logs/                  # Log files and outputs
├── docs/                  # Documentation and diagrams
└── install/               # Installation scripts
```

## Quick Start
1. Run the installation script for your OS
2. Configure network interfaces
3. Start the monitoring system
4. Access the dashboard at http://localhost:3000

## Requirements
- Python 3.8+
- Suricata 6.0+
- Elasticsearch (for logging)
- Grafana (for visualization)
- Administrative privileges