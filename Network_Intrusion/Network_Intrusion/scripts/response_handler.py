#!/usr/bin/env python3
"""
Automated Response Handler for NIDS
Handles incident response and mitigation
"""

import subprocess
import json
import logging
from datetime import datetime, timedelta
import ipaddress

class ResponseHandler:
    def __init__(self):
        self.setup_logging()
        self.blocked_ips = set()
        self.response_actions = {
            'block_ip': self.block_ip,
            'unblock_ip': self.unblock_ip,
            'quarantine_host': self.quarantine_host,
            'reset_connection': self.reset_connection
        }
    
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def block_ip(self, ip_address, duration_hours=24):
        """Block IP address using Windows firewall"""
        try:
            # Validate IP address
            ipaddress.ip_address(ip_address)
            
            # Create firewall rule
            rule_name = f"NIDS_Block_{ip_address}"
            cmd = [
                'netsh', 'advfirewall', 'firewall', 'add', 'rule',
                f'name={rule_name}',
                'dir=in',
                'action=block',
                f'remoteip={ip_address}'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                self.blocked_ips.add(ip_address)
                self.logger.info(f"Successfully blocked IP: {ip_address}")
                
                # Schedule unblock
                self.schedule_unblock(ip_address, duration_hours)
                return True
            else:
                self.logger.error(f"Failed to block IP {ip_address}: {result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error blocking IP {ip_address}: {e}")
            return False
    
    def unblock_ip(self, ip_address):
        """Unblock IP address"""
        try:
            rule_name = f"NIDS_Block_{ip_address}"
            cmd = [
                'netsh', 'advfirewall', 'firewall', 'delete', 'rule',
                f'name={rule_name}'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                self.blocked_ips.discard(ip_address)
                self.logger.info(f"Successfully unblocked IP: {ip_address}")
                return True
            else:
                self.logger.error(f"Failed to unblock IP {ip_address}: {result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error unblocking IP {ip_address}: {e}")
            return False
    
    def quarantine_host(self, ip_address):
        """Quarantine internal host by blocking all traffic"""
        try:
            # Block outbound traffic
            rule_name_out = f"NIDS_Quarantine_Out_{ip_address}"
            cmd_out = [
                'netsh', 'advfirewall', 'firewall', 'add', 'rule',
                f'name={rule_name_out}',
                'dir=out',
                'action=block',
                f'localip={ip_address}'
            ]
            
            # Block inbound traffic
            rule_name_in = f"NIDS_Quarantine_In_{ip_address}"
            cmd_in = [
                'netsh', 'advfirewall', 'firewall', 'add', 'rule',
                f'name={rule_name_in}',
                'dir=in',
                'action=block',
                f'remoteip={ip_address}'
            ]
            
            result_out = subprocess.run(cmd_out, capture_output=True, text=True)
            result_in = subprocess.run(cmd_in, capture_output=True, text=True)
            
            if result_out.returncode == 0 and result_in.returncode == 0:
                self.logger.info(f"Successfully quarantined host: {ip_address}")
                return True
            else:
                self.logger.error(f"Failed to quarantine host {ip_address}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error quarantining host {ip_address}: {e}")
            return False
    
    def reset_connection(self, src_ip, dest_ip, port):
        """Reset TCP connection (requires additional tools)"""
        self.logger.info(f"Connection reset requested: {src_ip}:{port} -> {dest_ip}")
        # This would require tools like tcpkill or custom packet injection
        return True
    
    def schedule_unblock(self, ip_address, hours):
        """Schedule IP unblocking after specified hours"""
        unblock_time = datetime.now() + timedelta(hours=hours)
        
        # Save scheduled action
        scheduled_actions = self.load_scheduled_actions()
        scheduled_actions.append({
            'action': 'unblock_ip',
            'ip_address': ip_address,
            'scheduled_time': unblock_time.isoformat()
        })
        self.save_scheduled_actions(scheduled_actions)
    
    def load_scheduled_actions(self):
        """Load scheduled actions from file"""
        try:
            with open('logs/scheduled_actions.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []
    
    def save_scheduled_actions(self, actions):
        """Save scheduled actions to file"""
        with open('logs/scheduled_actions.json', 'w') as f:
            json.dump(actions, f, indent=2)
    
    def process_scheduled_actions(self):
        """Process scheduled actions that are due"""
        scheduled_actions = self.load_scheduled_actions()
        current_time = datetime.now()
        remaining_actions = []
        
        for action in scheduled_actions:
            scheduled_time = datetime.fromisoformat(action['scheduled_time'])
            
            if current_time >= scheduled_time:
                # Execute action
                action_func = self.response_actions.get(action['action'])
                if action_func:
                    action_func(action['ip_address'])
            else:
                remaining_actions.append(action)
        
        self.save_scheduled_actions(remaining_actions)
    
    def get_blocked_ips(self):
        """Get list of currently blocked IPs"""
        return list(self.blocked_ips)
    
    def emergency_unblock_all(self):
        """Emergency function to unblock all IPs"""
        for ip in list(self.blocked_ips):
            self.unblock_ip(ip)
        self.logger.info("Emergency unblock completed")

if __name__ == "__main__":
    handler = ResponseHandler()
    
    # Example usage
    test_ip = "192.168.1.100"
    handler.block_ip(test_ip, duration_hours=1)
    
    print(f"Blocked IPs: {handler.get_blocked_ips()}")
    
    # Process any scheduled actions
    handler.process_scheduled_actions()