# Basic Network Sniffer

A Python program that captures and analyzes network traffic packets.

## Features
- Captures network traffic packets using raw sockets
- Analyzes packet structure (Ethernet, IP, TCP/UDP headers)
- Displays source/destination IPs, protocols, ports, and payload previews
- Shows data flow patterns through the network

## Usage

**Windows (Run as Administrator):**
```cmd
python network_sniffer.py
```

**Linux/Mac (Run with sudo):**
```bash
sudo python3 network_sniffer.py
```

## Requirements
- Python 3.x
- Administrator/root privileges (required for raw socket access)
- Built-in `socket` library (no external dependencies)

## Output
The sniffer displays captured packets in real-time showing:
- Protocol (TCP, UDP, ICMP, etc.)
- Source and destination IP addresses
- Source and destination ports
- Payload preview (first 20 bytes)

Press Ctrl+C to stop the sniffer.