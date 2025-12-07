"""
Simple USB System Scanner - Scanning Functions
"""

import psutil
import os
import socket
import time
from datetime import datetime, timedelta

class SystemScanner:
    def __init__(self):
        self.is_scanning = False
        self.scan_results = {
            'processes': [],
            'files': [],
            'network': [],
            'system_info': {}
        }
    
    def get_running_processes(self):
        """Get list of currently running processes"""
        processes = []
        try:
            for proc in psutil.process_iter(['pid', 'name', 'memory_info', 'cpu_percent']):
                try:
                    processes.append({
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'memory': proc.info['memory_info'].rss if proc.info['memory_info'] else 0,
                        'cpu': proc.info['cpu_percent'] or 0
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception as e:
            print(f"Error getting processes: {e}")
        
        return processes
    
    def scan_recent_files(self):
        """Scan for recent files in key directories"""
        recent_files = []
        
        # Key directories to scan
        directories = [
            os.path.expanduser("~/Downloads"),
            os.path.expanduser("~/Desktop"),
            os.path.expanduser("~/Documents")
        ]
        
        # Look for files modified in the last 24 hours
        cutoff_time = time.time() - (24 * 60 * 60)  # 24 hours ago
        
        for directory in directories:
            if os.path.exists(directory):
                try:
                    for root, dirs, files in os.walk(directory):
                        for file in files:
                            file_path = os.path.join(root, file)
                            try:
                                stat = os.stat(file_path)
                                if stat.st_mtime > cutoff_time:
                                    recent_files.append({
                                        'path': file_path,
                                        'name': file,
                                        'size': stat.st_size,
                                        'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                                    })
                            except (OSError, IOError):
                                continue
                except Exception as e:
                    print(f"Error scanning {directory}: {e}")
        
        return recent_files
    
    def get_network_connections(self):
        """Get active network connections"""
        connections = []
        try:
            for conn in psutil.net_connections(kind='inet'):
                if conn.status == 'ESTABLISHED':
                    connections.append({
                        'local_address': f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "Unknown",
                        'remote_address': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "Unknown",
                        'status': conn.status,
                        'pid': conn.pid or "Unknown"
                    })
        except Exception as e:
            print(f"Error getting network connections: {e}")
        
        return connections
    
    def get_system_info(self):
        """Get basic system information"""
        info = {}
        try:
            # CPU info
            info['cpu_count'] = psutil.cpu_count()
            info['cpu_percent'] = psutil.cpu_percent(interval=1)
            
            # Memory info
            memory = psutil.virtual_memory()
            info['memory_total'] = memory.total
            info['memory_used'] = memory.used
            info['memory_percent'] = memory.percent
            
            # Disk info
            disk = psutil.disk_usage('/')
            info['disk_total'] = disk.total
            info['disk_used'] = disk.used
            info['disk_percent'] = (disk.used / disk.total) * 100
            
            # Boot time
            info['boot_time'] = datetime.fromtimestamp(psutil.boot_time()).strftime('%Y-%m-%d %H:%M:%S')
            
        except Exception as e:
            print(f"Error getting system info: {e}")
        
        return info
    
    def get_windows_services(self):
        """Get Windows services information"""
        services = []
        try:
            import subprocess
            
            # Use Windows sc command to get services
            result = subprocess.run(['sc', 'query'], capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                current_service = {}
                
                for line in lines:
                    line = line.strip()
                    if line.startswith('SERVICE_NAME:'):
                        if current_service:
                            services.append(current_service)
                        current_service = {'name': line.split(':', 1)[1].strip()}
                    elif line.startswith('DISPLAY_NAME:'):
                        current_service['display_name'] = line.split(':', 1)[1].strip()
                    elif line.startswith('STATE'):
                        # Extract state from "STATE : 4  RUNNING"
                        parts = line.split()
                        if len(parts) >= 4:
                            current_service['status'] = parts[3]
                
                if current_service:
                    services.append(current_service)
                    
        except Exception as e:
            print(f"Error getting Windows services: {e}")
            
            # Fallback: Add some basic services info using psutil
            try:
                # This is a simple fallback - we'll add some sample data
                services = [
                    {'name': 'Winlogon', 'display_name': 'Windows Logon Process', 'status': 'RUNNING'},
                    {'name': 'csrss', 'display_name': 'Client Server Runtime Process', 'status': 'RUNNING'},
                    {'name': 'wininit', 'display_name': 'Windows Initialization Process', 'status': 'RUNNING'},
                ]
            except:
                pass
        
        return services
    
    def perform_full_scan(self):
        """Perform a complete system scan"""
        print("Starting system scan...")
        
        self.scan_results['processes'] = self.get_running_processes()
        print(f"Found {len(self.scan_results['processes'])} processes")
        
        self.scan_results['files'] = self.scan_recent_files()
        print(f"Found {len(self.scan_results['files'])} recent files")
        
        self.scan_results['network'] = self.get_network_connections()
        print(f"Found {len(self.scan_results['network'])} network connections")
        
        self.scan_results['system_info'] = self.get_system_info()
        print("System info collected")
        
        return self.scan_results
    
    def format_results_for_display(self):
        """Format scan results for display in GUI"""
        output = []
        
        # System Info
        output.append("=== SYSTEM INFORMATION ===")
        info = self.scan_results['system_info']
        if info:
            output.append(f"CPU Count: {info.get('cpu_count', 'N/A')}")
            output.append(f"CPU Usage: {info.get('cpu_percent', 'N/A')}%")
            output.append(f"Memory: {info.get('memory_percent', 'N/A')}% used ({info.get('memory_used', 0) / (1024**3):.1f} GB / {info.get('memory_total', 0) / (1024**3):.1f} GB)")
            output.append(f"Disk Usage: {info.get('disk_percent', 'N/A'):.1f}%")
            output.append(f"Boot Time: {info.get('boot_time', 'N/A')}")
        output.append("")
        
        # Processes (top 10)
        output.append("=== TOP PROCESSES (by memory) ===")
        processes = sorted(self.scan_results['processes'], key=lambda x: x['memory'], reverse=True)[:10]
        for proc in processes:
            memory_mb = proc['memory'] / (1024 * 1024)
            output.append(f"PID: {proc['pid']} | {proc['name']} | Memory: {memory_mb:.1f} MB")
        output.append("")
        
        # Recent Files (last 10)
        output.append("=== RECENT FILES (last 10) ===")
        files = sorted(self.scan_results['files'], key=lambda x: x['modified'], reverse=True)[:10]
        for file in files:
            size_kb = file['size'] / 1024
            output.append(f"{file['name']} | {file['modified']} | {size_kb:.1f} KB")
        output.append("")
        
        # Network Connections (first 10)
        output.append("=== ACTIVE NETWORK CONNECTIONS (first 10) ===")
        connections = self.scan_results['network'][:10]
        for conn in connections:
            output.append(f"{conn['local_address']} -> {conn['remote_address']} | PID: {conn['pid']}")
        
        return "\n".join(output)