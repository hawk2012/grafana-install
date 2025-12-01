#!/bin/bash

# Script to create systemd service files for Grafana, Prometheus, and Loki

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Create service files
create_service_files() {
    print_status "Creating service files..."
    
    # Create Grafana service file
    cat << EOF > /etc/systemd/system/grafana-server.service
[Unit]
Description=Grafana
Documentation=https://grafana.com/docs/grafana/latest/
After=network-online.target
Wants=network-online.target

[Service]
Type=notify
User=grafana
Group=grafana
ExecStart=/usr/sbin/grafana-server \
  --config=/etc/grafana/grafana.ini  \
  --homepath=/usr/share/grafana  \
  --packaging=deb \
  cfg:default.paths.logs=/var/log/grafana \
  cfg:default.paths.data=/var/lib/grafana \
  cfg:default.paths.plugins=/var/lib/grafana/plugins
ExecReload=/bin/kill -HUP \$MAINPID
Restart=always
RestartSec=10
LimitNOFILE=10000
TimeoutStopSec=20s
WorkingDirectory=/usr/share/grafana
StandardOutput=journal
StandardError=journal
SyslogIdentifier=grafana-server
TimeoutStartSec=0
EnvironmentFile=/etc/default/grafana-server
StartLimitIntervalSec=60
StartLimitBurst=3

[Install]
WantedBy=multi-user.target
EOF

    # Create Prometheus service file
    cat << EOF > /etc/systemd/system/prometheus.service
[Unit]
Description=Prometheus
Wants=network-online.target
After=network-online.target

[Service]
User=prometheus
Group=prometheus
Type=simple
ExecStart=/usr/local/bin/prometheus \
    --config.file /etc/prometheus/prometheus.yml \
    --storage.tsdb.path /opt/prometheus/ \
    --web.console.templates=/etc/prometheus/consoles \
    --web.console.libraries=/etc/prometheus/console_libraries

[Install]
WantedBy=multi-user.target
EOF

    # Create Loki service file
    cat << EOF > /etc/systemd/system/loki.service
[Unit]
Description=Loki
Wants=network-online.target
After=network-online.target

[Service]
User=loki
Group=loki
Type=simple
ExecStart=/usr/local/bin/loki -config.file=/opt/loki/config.yml

[Install]
WantedBy=multi-user.target
EOF

    # Reload systemd to recognize new services
    systemctl daemon-reload
    
    print_status "Service files created successfully"
}

# Run creation
create_service_files