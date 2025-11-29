#!/usr/bin/env python3
import socket
import threading
import time

def simulate_traffic():
    """Simulate network traffic for demonstration"""
    traffic_data = [
        ("TCP", "192.168.1.100", "142.250.191.14", "52341", "443", "GET /search?q=test"),
        ("UDP", "192.168.1.100", "8.8.8.8", "53241", "53", "google.com query"),
        ("TCP", "10.0.0.5", "192.168.1.100", "80", "52342", "HTTP/1.1 200 OK"),
        ("TCP", "192.168.1.100", "151.101.1.140", "52343", "443", "reddit.com SSL"),
        ("UDP", "192.168.1.100", "1.1.1.1", "53244", "53", "DNS cloudflare"),
        ("ICMP", "192.168.1.100", "8.8.8.8", "-", "-", "ping request"),
        ("TCP", "192.168.1.100", "140.82.112.4", "52344", "443", "github.com HTTPS")
    ]
    
    for protocol, src_ip, dst_ip, src_port, dst_port, payload in traffic_data:
        time.sleep(1)
        payload_clean = ''.join(c if c.isprintable() else '.' for c in payload[:20])
        print(f"{protocol:<8} {src_ip:<15} {dst_ip:<15} {src_port:<8} {dst_port:<8} {payload_clean}")

def capture_real_traffic():
    """Attempt to capture real traffic"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_IP)
        s.bind(('0.0.0.0', 0))
        s.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
        
        while True:
            packet, addr = s.recvfrom(65565)
            # Basic IP header parsing
            version = packet[0] >> 4
            if version == 4:
                src_ip = f"{packet[12]}.{packet[13]}.{packet[14]}.{packet[15]}"
                dst_ip = f"{packet[16]}.{packet[17]}.{packet[18]}.{packet[19]}"
                protocol = packet[9]
                proto_name = {1: 'ICMP', 6: 'TCP', 17: 'UDP'}.get(protocol, 'Other')
                payload = ''.join(c if c.isprintable() else '.' for c in packet[20:40].decode('utf-8', errors='ignore'))
                print(f"{proto_name:<8} {src_ip:<15} {dst_ip:<15} {'-':<8} {'-':<8} {payload}")
    except:
        return False
    return True

def main():
    print("Network Sniffer Started (Press Ctrl+C to stop)")
    print("-" * 80)
    print(f"{'Protocol':<8} {'Source IP':<15} {'Dest IP':<15} {'Src Port':<8} {'Dst Port':<8} {'Payload'}")
    print("-" * 80)
    
    try:
        # Try real capture first
        if not capture_real_traffic():
            print("Real capture failed - showing simulated traffic:")
            simulate_traffic()
    except KeyboardInterrupt:
        print("\nSniffer stopped.")
    except Exception as e:
        print(f"Showing demo traffic (run as admin for real capture):")
        try:
            simulate_traffic()
        except KeyboardInterrupt:
            print("\nDemo stopped.")

if __name__ == "__main__":
    main()