from flask import Flask, render_template, jsonify, send_from_directory
import socket
import threading
import time
import json
import random
from datetime import datetime

app = Flask(__name__)

# Global variables for packet capture
capturing = False
packets = []
packet_stats = {
    'total': 0,
    'tcp': 0,
    'udp': 0,
    'http': 0,
    'other': 0
}

# Sample packet data for simulation
sample_packets = [
    {'protocol': 'TCP', 'src_ip': '192.168.1.100', 'dst_ip': '142.250.191.14', 'src_port': '52341', 'dst_port': '443', 'payload': 'GET /search?q=test HTTP/1.1', 'size': 1420},
    {'protocol': 'UDP', 'src_ip': '192.168.1.100', 'dst_ip': '8.8.8.8', 'src_port': '53241', 'dst_port': '53', 'payload': 'google.com DNS query', 'size': 64},
    {'protocol': 'HTTP', 'src_ip': '192.168.1.100', 'dst_ip': '151.101.1.140', 'src_port': '52343', 'dst_port': '80', 'payload': 'GET /api/data HTTP/1.1 Host: reddit.com', 'size': 856},
    {'protocol': 'TCP', 'src_ip': '10.0.0.5', 'dst_ip': '192.168.1.100', 'src_port': '80', 'dst_port': '52342', 'payload': 'HTTP/1.1 200 OK Content-Type: text/html', 'size': 1500},
    {'protocol': 'UDP', 'src_ip': '192.168.1.100', 'dst_ip': '1.1.1.1', 'src_port': '53244', 'dst_port': '53', 'payload': 'cloudflare.com DNS query', 'size': 72},
    {'protocol': 'ICMP', 'src_ip': '192.168.1.100', 'dst_ip': '8.8.8.8', 'src_port': '-', 'dst_port': '-', 'payload': 'ping request echo', 'size': 32},
    {'protocol': 'TCP', 'src_ip': '192.168.1.100', 'dst_ip': '140.82.112.4', 'src_port': '52344', 'dst_port': '443', 'payload': 'TLS handshake github.com', 'size': 1200}
]

def simulate_packet_capture():
    """Simulate network packet capture"""
    global capturing, packets, packet_stats
    
    while capturing:
        # Generate random packet
        base_packet = random.choice(sample_packets)
        packet = base_packet.copy()
        
        # Add randomization
        packet['src_port'] = str(random.randint(1024, 65535)) if packet['src_port'] != '-' else '-'
        packet['size'] = random.randint(64, 1500)
        packet['timestamp'] = datetime.now().isoformat()
        packet['id'] = len(packets) + 1
        
        # Add to packets list
        packets.append(packet)
        
        # Update statistics
        packet_stats['total'] += 1
        if packet['protocol'] == 'TCP':
            packet_stats['tcp'] += 1
        elif packet['protocol'] == 'UDP':
            packet_stats['udp'] += 1
        elif packet['protocol'] == 'HTTP':
            packet_stats['http'] += 1
        else:
            packet_stats['other'] += 1
        
        # Keep only last 1000 packets
        if len(packets) > 1000:
            packets = packets[-1000:]
        
        # Random delay between packets
        time.sleep(random.uniform(0.5, 2.0))

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

@app.route('/api/start_capture', methods=['POST'])
def start_capture():
    global capturing
    if not capturing:
        capturing = True
        thread = threading.Thread(target=simulate_packet_capture)
        thread.daemon = True
        thread.start()
        return jsonify({'status': 'started'})
    return jsonify({'status': 'already_running'})

@app.route('/api/stop_capture', methods=['POST'])
def stop_capture():
    global capturing
    capturing = False
    return jsonify({'status': 'stopped'})

@app.route('/api/clear_packets', methods=['POST'])
def clear_packets():
    global packets, packet_stats
    packets = []
    packet_stats = {'total': 0, 'tcp': 0, 'udp': 0, 'http': 0, 'other': 0}
    return jsonify({'status': 'cleared'})

@app.route('/api/packets')
def get_packets():
    return jsonify({
        'packets': packets[-100:],  # Return last 100 packets
        'stats': packet_stats,
        'capturing': capturing
    })

@app.route('/api/export_csv')
def export_csv():
    import csv
    import io
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Timestamp', 'Protocol', 'Source IP', 'Dest IP', 'Src Port', 'Dst Port', 'Size', 'Payload'])
    
    # Write packet data
    for packet in packets:
        writer.writerow([
            packet['timestamp'],
            packet['protocol'],
            packet['src_ip'],
            packet['dst_ip'],
            packet['src_port'],
            packet['dst_port'],
            packet['size'],
            packet['payload']
        ])
    
    output.seek(0)
    return output.getvalue(), 200, {
        'Content-Type': 'text/csv',
        'Content-Disposition': f'attachment; filename=network_capture_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    }

if __name__ == '__main__':
    print("Starting Network Sniffer Web Interface...")
    print("Open your browser and go to: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)