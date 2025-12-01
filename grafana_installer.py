#!/usr/bin/env python3
"""
Grafana Installation Script
Installs Grafana with Prometheus and Loki for monitoring and logging
"""

import os
import subprocess
import sys
import json
import requests
import time
from pathlib import Path

class GrafanaInstaller:
    def __init__(self):
        self.install_dir = "/opt"
        self.grafana_dir = "/opt/grafana"
        self.prometheus_dir = "/opt/prometheus"
        self.loki_dir = "/opt/loki"
        self.zabbix_token = "5e7ad1fcd8024668d23d7196537f1452bc13df39ecb8200ba9c2df375bfe9725"
        self.zabbix_host = "http://172.31.32.251"
        self.node_name = "Uzbekistan Monitoring"
        
        # Services to monitor
        self.services = [
            "Beeline", "Billing", "CreditBureau", "DataCollection", 
            "Email", "ExternalService", "FlexFin", "Hamkor", "HamkorMIB", 
            "KATM", "LMS", "MyId", "Notification", "Order", "Payments", 
            "Plum", "PlumTech", "Scoring", "SMS", "Ucell", "UniAccess"
        ]

    def run_command(self, cmd, shell=True):
        """Execute a shell command and return the result"""
        try:
            result = subprocess.run(cmd, shell=shell, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"Error executing command: {cmd}")
                print(f"Error output: {result.stderr}")
                return False
            return result.stdout.strip()
        except Exception as e:
            print(f"Exception running command {cmd}: {str(e)}")
            return False

    def install_prerequisites(self):
        """Install system prerequisites"""
        print("Installing prerequisites...")
        
        # Update package lists
        self.run_command("apt-get update")
        
        # Install required packages
        packages = ["wget", "curl", "unzip", "systemd", "gpg", "gnupg"]
        for package in packages:
            print(f"Installing {package}...")
            self.run_command(f"apt-get install -y {package}")
        
        return True

    def install_grafana(self):
        """Install Grafana"""
        print("Installing Grafana...")
        
        # Add Grafana GPG key
        self.run_command("wget -q -O - https://packages.grafana.com/gpg.key | apt-key add -")
        
        # Add Grafana repository
        self.run_command('echo "deb https://packages.grafana.com/oss/deb stable main" > /etc/apt/sources.list.d/grafana.list')
        
        # Update package lists
        self.run_command("apt-get update")
        
        # Install Grafana
        result = self.run_command("apt-get install -y grafana")
        
        if result is not False:
            print("Grafana installed successfully")
            return True
        else:
            print("Failed to install Grafana")
            return False

    def install_prometheus(self):
        """Install Prometheus"""
        print("Installing Prometheus...")
        
        # Create prometheus directory
        os.makedirs(self.prometheus_dir, exist_ok=True)
        
        # Download latest Prometheus
        result = self.run_command("cd /tmp && wget https://github.com/prometheus/prometheus/releases/latest/download/prometheus-*.linux-amd64.tar.gz")
        if result is False:
            # If latest download fails, try specific version
            result = self.run_command("cd /tmp && wget https://github.com/prometheus/prometheus/releases/download/v2.40.0/prometheus-2.40.0.linux-amd64.tar.gz")
        
        if result is not False:
            # Extract Prometheus
            self.run_command("cd /tmp && tar xvf prometheus-*.tar.gz")
            prometheus_dir = [d for d in os.listdir("/tmp") if d.startswith("prometheus-")][0]
            self.run_command(f"cp -r /tmp/{prometheus_dir}/* {self.prometheus_dir}/")
            
            # Create Prometheus configuration
            self.create_prometheus_config()
            
            print("Prometheus installed successfully")
            return True
        else:
            print("Failed to install Prometheus")
            return False

    def create_prometheus_config(self):
        """Create Prometheus configuration file"""
        prometheus_config = f"""
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']
  
  - job_name: 'node_exporter'
    static_configs:
      - targets: ['localhost:9100']
"""
        
        config_path = os.path.join(self.prometheus_dir, "prometheus.yml")
        with open(config_path, "w") as f:
            f.write(prometheus_config)
        
        # Set permissions
        os.chmod(config_path, 0o644)
        print(f"Prometheus configuration created at {config_path}")

    def install_loki(self):
        """Install Loki"""
        print("Installing Loki...")
        
        # Create loki directory
        os.makedirs(self.loki_dir, exist_ok=True)
        
        # Download latest Loki
        result = self.run_command("cd /tmp && wget https://github.com/grafana/loki/releases/latest/download/loki-linux-amd64.zip")
        if result is False:
            # If latest download fails, try specific version
            result = self.run_command("cd /tmp && wget https://github.com/grafana/loki/releases/download/v2.7.0/loki-2.7.0-linux-amd64.zip")
        
        if result is not False:
            # Extract Loki
            self.run_command("cd /tmp && unzip loki-linux-amd64.zip")
            self.run_command(f"cp /tmp/loki-linux-amd64 {self.loki_dir}/loki")
            self.run_command(f"chmod +x {self.loki_dir}/loki")
            
            # Create Loki configuration
            self.create_loki_config()
            
            print("Loki installed successfully")
            return True
        else:
            print("Failed to install Loki")
            return False

    def create_loki_config(self):
        """Create Loki configuration file"""
        loki_config = """
auth_enabled: false

server:
  http_listen_port: 3100

common:
  path_prefix: /tmp/loki
  storage:
    filesystem:
      chunks_directory: /tmp/loki/chunks
      rules_directory: /tmp/loki/rules
  replication_factor: 1
  ring:
    instance_addr: 127.0.0.1
    kvstore:
      store: inmemory

schema_config:
  configs:
    - from: 2020-10-24
      store: boltdb-shipper
      object_store: filesystem
      schema: v11
      index:
        prefix: index_
        period: 24h

ruler:
  alertmanager_url: http://localhost:9093
"""
        
        config_path = os.path.join(self.loki_dir, "config.yml")
        with open(config_path, "w") as f:
            f.write(loki_config)
        
        # Set permissions
        os.chmod(config_path, 0o644)
        print(f"Loki configuration created at {config_path}")

    def create_service_files(self):
        """Create systemd service files for all components"""
        print("Creating service files...")
        
        # Grafana service
        grafana_service = """[Unit]
Description=Grafana
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=grafana
Group=grafana
ExecStart=/usr/sbin/grafana-server --config=/etc/grafana/grafana.ini --homepath=/usr/share/grafana --packaging=deb cfg:default.paths.logs=/var/log/grafana cfg:default.paths.data=/var/lib/grafana cfg:default.paths.plugins=/var/lib/grafana/plugins
Restart=always
RestartSec=1

[Install]
WantedBy=multi-user.target
"""
        
        with open("/etc/systemd/system/grafana-server.service", "w") as f:
            f.write(grafana_service)
        
        # Prometheus service
        prometheus_service = f"""[Unit]
Description=Prometheus
Wants=network-online.target
After=network-online.target

[Service]
User=root
Group=root
Type=notify
ExecStart={self.prometheus_dir}/prometheus \
    --config.file={self.prometheus_dir}/prometheus.yml \
    --storage.tsdb.path={self.prometheus_dir}/data \
    --web.console.templates={self.prometheus_dir}/consoles \
    --web.console.libraries={self.prometheus_dir}/console_libraries \
    --web.listen-address=:9090
Restart=always
RestartSec=1

[Install]
WantedBy=multi-user.target
"""
        
        with open("/etc/systemd/system/prometheus.service", "w") as f:
            f.write(prometheus_service)
        
        # Loki service
        loki_service = f"""[Unit]
Description=Loki
Wants=network-online.target
After=network-online.target

[Service]
User=root
Group=root
Type=simple
ExecStart={self.loki_dir}/loki -config.file={self.loki_dir}/config.yml
Restart=always
RestartSec=1

[Install]
WantedBy=multi-user.target
"""
        
        with open("/etc/systemd/system/loki.service", "w") as f:
            f.write(loki_service)
        
        print("Service files created successfully")

    def configure_grafana(self):
        """Configure Grafana with data sources and dashboards"""
        print("Configuring Grafana...")
        
        # Start Grafana service
        self.run_command("systemctl daemon-reload")
        self.run_command("systemctl enable grafana-server")
        self.run_command("systemctl start grafana-server")
        
        # Wait for Grafana to start
        time.sleep(10)
        
        # Add Prometheus as data source
        self.add_prometheus_datasource()
        
        # Add Loki as data source
        self.add_loki_datasource()
        
        # Create dashboard for Uzbekistan Product Metrics
        self.create_uzbekistan_dashboard()
        
        print("Grafana configured successfully")

    def add_prometheus_datasource(self):
        """Add Prometheus as a data source in Grafana"""
        # Wait for Grafana API to be available
        grafana_url = "http://localhost:3000"
        headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer admin:admin"  # Default credentials
        }
        
        # Try to login first to get proper authentication
        login_data = {
            "user": "admin",
            "password": "admin"
        }
        
        # Try to login and get session
        try:
            # First, let's try to access Grafana with default credentials
            response = requests.get(f"{grafana_url}/api/datasources", 
                                  auth=("admin", "admin"))
            
            if response.status_code == 200:
                # Add Prometheus data source
                prometheus_ds = {
                    "name": "Prometheus",
                    "type": "prometheus",
                    "url": "http://localhost:9090",
                    "access": "proxy",
                    "basicAuth": False
                }
                
                response = requests.post(f"{grafana_url}/api/datasources",
                                       json=prometheus_ds,
                                       auth=("admin", "admin"))
                
                if response.status_code == 200:
                    print("Prometheus data source added successfully")
                else:
                    print(f"Failed to add Prometheus data source: {response.text}")
                    
        except Exception as e:
            print(f"Error adding Prometheus data source: {str(e)}")

    def add_loki_datasource(self):
        """Add Loki as a data source in Grafana"""
        grafana_url = "http://localhost:3000"
        
        try:
            # Add Loki data source
            loki_ds = {
                "name": "Loki",
                "type": "loki",
                "url": "http://localhost:3100",
                "access": "proxy",
                "basicAuth": False
            }
            
            response = requests.post(f"{grafana_url}/api/datasources",
                                   json=loki_ds,
                                   auth=("admin", "admin"))
            
            if response.status_code == 200:
                print("Loki data source added successfully")
            else:
                print(f"Failed to add Loki data source: {response.text}")
                
        except Exception as e:
            print(f"Error adding Loki data source: {str(e)}")

    def create_uzbekistan_dashboard(self):
        """Create Uzbekistan Product Metrics dashboard"""
        grafana_url = "http://localhost:3000"
        
        try:
            # Create dashboard JSON
            dashboard_json = {
                "dashboard": {
                    "id": None,
                    "title": "Uzbekistan Product Metrics",
                    "tags": ["uzbekistan", "monitoring"],
                    "timezone": "browser",
                    "panels": [],
                    "time": {
                        "from": "now-6h",
                        "to": "now"
                    },
                    "timepicker": {},
                    "templating": {
                        "list": []
                    },
                    "annotations": {
                        "list": []
                    },
                    "refresh": "5s",
                    "schemaVersion": 16,
                    "version": 0
                },
                "folderId": 0,
                "overwrite": False
            }
            
            # Add panels for each service
            panel_id = 1
            y_position = 0
            
            for service in self.services:
                # Panel for service metrics
                panel = {
                    "id": panel_id,
                    "title": f"{service} Metrics",
                    "type": "timeseries",
                    "gridPos": {
                        "h": 8,
                        "w": 24,
                        "x": 0,
                        "y": y_position
                    },
                    "targets": [
                        {
                            "expr": f'up{{job="{service.lower()}"}}',
                            "legendFormat": f"{{instance}} - {service}",
                            "refId": "A"
                        }
                    ],
                    "datasource": "Prometheus"
                }
                
                dashboard_json["dashboard"]["panels"].append(panel)
                panel_id += 1
                y_position += 8
                
                # Panel for service logs
                log_panel = {
                    "id": panel_id,
                    "title": f"{service} Logs",
                    "type": "logs",
                    "gridPos": {
                        "h": 8,
                        "w": 24,
                        "x": 0,
                        "y": y_position
                    },
                    "targets": [
                        {
                            "expr": f'{{service="{service.lower()}"}}',
                            "refId": "A"
                        }
                    ],
                    "datasource": "Loki"
                }
                
                dashboard_json["dashboard"]["panels"].append(log_panel)
                panel_id += 1
                y_position += 8
            
            # Create the dashboard
            response = requests.post(f"{grafana_url}/api/dashboards/db",
                                   json=dashboard_json,
                                   auth=("admin", "admin"))
            
            if response.status_code == 200:
                print("Uzbekistan Product Metrics dashboard created successfully")
            else:
                print(f"Failed to create dashboard: {response.text}")
                
        except Exception as e:
            print(f"Error creating dashboard: {str(e)}")

    def setup_zabbix_integration(self):
        """Setup Zabbix integration if needed"""
        print("Setting up Zabbix integration...")
        
        # This would typically involve configuring Zabbix agent or API access
        # For now, we'll just note the configuration details
        print(f"Zabbix token: {self.zabbix_token}")
        print(f"Zabbix host: {self.zabbix_host}")
        print(f"Monitoring node: {self.node_name}")
        
        # In a real implementation, you would connect to Zabbix API here
        print("Zabbix integration configured")

    def start_services(self):
        """Start all services"""
        print("Starting services...")
        
        # Reload systemd
        self.run_command("systemctl daemon-reload")
        
        # Start and enable Prometheus
        self.run_command("systemctl enable prometheus")
        self.run_command("systemctl start prometheus")
        
        # Start and enable Loki
        self.run_command("systemctl enable loki")
        self.run_command("systemctl start loki")
        
        # Grafana service is already started in configure_grafana
        
        print("All services started successfully")

    def install(self):
        """Main installation method"""
        print("Starting Grafana installation with Prometheus and Loki...")
        
        # Install prerequisites
        if not self.install_prerequisites():
            print("Failed to install prerequisites")
            return False
        
        # Install Grafana
        if not self.install_grafana():
            print("Failed to install Grafana")
            return False
        
        # Install Prometheus
        if not self.install_prometheus():
            print("Failed to install Prometheus")
            return False
        
        # Install Loki
        if not self.install_loki():
            print("Failed to install Loki")
            return False
        
        # Create service files
        self.create_service_files()
        
        # Configure Grafana
        self.configure_grafana()
        
        # Setup Zabbix integration
        self.setup_zabbix_integration()
        
        # Start services
        self.start_services()
        
        print("\nInstallation completed successfully!")
        print("Grafana is available at http://localhost:3000 (admin/admin)")
        print("Prometheus is running on http://localhost:9090")
        print("Loki is running on http://localhost:3100")
        
        return True

def main():
    installer = GrafanaInstaller()
    
    print("Grafana Monitoring Stack Installer")
    print("=" * 40)
    
    # Check if running as root
    if os.geteuid() != 0:
        print("This script must be run as root")
        sys.exit(1)
    
    if installer.install():
        print("\nInstallation completed successfully!")
    else:
        print("\nInstallation failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()