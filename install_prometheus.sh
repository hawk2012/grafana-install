#!/bin/bash

# Script to install Prometheus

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

# Install Prometheus
install_prometheus() {
    print_status "Installing Prometheus..."
    
    # Create prometheus user
    useradd --no-create-home --shell /bin/false prometheus || true
    
    # Create directories
    mkdir -p /opt/prometheus
    chown prometheus:prometheus /opt/prometheus
    
    # Get the latest Prometheus release version
    PROMETHEUS_VERSION=$(curl -s https://api.github.com/repos/prometheus/prometheus/releases/latest | python3 -c "import sys, json; print(json.load(sys.stdin)['tag_name'].lstrip('v'))")
    
    # Download Prometheus
    cd /tmp
    wget https://github.com/prometheus/prometheus/releases/download/v${PROMETHEUS_VERSION}/prometheus-${PROMETHEUS_VERSION}.linux-amd64.tar.gz
    
    # Extract Prometheus
    tar xzf prometheus-${PROMETHEUS_VERSION}.linux-amd64.tar.gz
    
    # Copy binaries
    cp prometheus-${PROMETHEUS_VERSION}.linux-amd64/prometheus /usr/local/bin/
    cp prometheus-${PROMETHEUS_VERSION}.linux-amd64/promtool /usr/local/bin/
    
    # Set ownership
    chown prometheus:prometheus /usr/local/bin/prometheus
    chown prometheus:prometheus /usr/local/bin/promtool
    
    # Create config directory
    mkdir -p /etc/prometheus
    
    # Create Prometheus configuration file
    cat << EOF > /etc/prometheus/prometheus.yml
global:
  scrape_interval: 15s

rule_files:

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']
EOF
    
    chown -R prometheus:prometheus /etc/prometheus
    
    print_status "Prometheus configuration created at /etc/prometheus/prometheus.yml"
    print_status "Prometheus installed successfully"
}

# Run installation
install_prometheus