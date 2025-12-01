#!/bin/bash

# Script to install Loki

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

# Install Loki
install_loki() {
    print_status "Installing Loki..."
    
    # Create loki user
    useradd --no-create-home --shell /bin/false loki || true
    
    # Create directories
    mkdir -p /opt/loki
    chown loki:loki /opt/loki
    
    # Get the latest Loki release version
    LOKI_VERSION=$(curl -s https://api.github.com/repos/grafana/loki/releases/latest | python3 -c "import sys, json; print(json.load(sys.stdin)['tag_name'].lstrip('v'))")
    
    # Download Loki
    cd /tmp
    wget https://github.com/grafana/loki/releases/download/v${LOKI_VERSION}/loki-linux-amd64.zip
    
    # Extract Loki
    unzip loki-linux-amd64.zip
    
    # Copy binary
    cp loki-linux-amd64 /usr/local/bin/loki
    chown loki:loki /usr/local/bin/loki
    
    # Create Loki configuration file
    cat << EOF > /opt/loki/config.yml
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
EOF
    
    chown loki:loki /opt/loki/config.yml
    
    print_status "Loki configuration created at /opt/loki/config.yml"
    print_status "Loki installed successfully"
}

# Run installation
install_loki