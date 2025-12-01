#!/bin/bash

# Script to uninstall the monitoring stack services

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

# Uninstall monitoring stack
uninstall_stack() {
    print_status "Uninstalling monitoring stack..."
    
    read -p "This will remove Grafana, Prometheus, Loki and all configurations. Continue? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_warning "Uninstallation cancelled."
        exit 0
    fi
    
    # Stop services
    services=("grafana-server" "prometheus" "loki")
    for service in "${services[@]}"; do
        if systemctl is-active --quiet "$service"; then
            print_status "Stopping $service..."
            systemctl stop "$service"
        fi
        if systemctl is-enabled --quiet "$service"; then
            print_status "Disabling $service..."
            systemctl disable "$service"
        fi
    done
    
    # Remove service files
    print_status "Removing service files..."
    rm -f /etc/systemd/system/grafana-server.service
    rm -f /etc/systemd/system/prometheus.service
    rm -f /etc/systemd/system/loki.service
    
    # Reload systemd
    systemctl daemon-reload
    systemctl reset-failed
    
    # Remove installation directories
    print_status "Removing installation directories..."
    rm -rf /opt/grafana
    rm -rf /opt/prometheus
    rm -rf /opt/loki
    
    # Remove Grafana package if installed
    if command -v grafana-server &> /dev/null; then
        print_status "Removing Grafana package..."
        apt-get remove -y grafana grafana-enterprise
        apt-get autoremove -y
    fi
    
    # Remove Grafana repository
    rm -f /etc/apt/sources.list.d/grafana.list
    
    # Remove any downloaded files in /tmp
    rm -f /tmp/prometheus-*.tar.gz
    rm -f /tmp/loki-linux-amd64*
    rm -rf /tmp/prometheus-*
    
    print_status "Uninstallation completed!"
}

# Run uninstall function
uninstall_stack