#!/bin/bash

# Script to configure Grafana and enable services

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

# Configure Grafana and enable services
configure_grafana() {
    print_status "Configuring Grafana..."
    
    # Enable and start Grafana service
    systemctl enable grafana-server
    systemctl start grafana-server
    
    # Enable and start Prometheus service
    systemctl enable prometheus
    systemctl start prometheus
    
    # Enable and start Loki service
    systemctl enable loki
    systemctl start loki
    
    print_status "Grafana, Prometheus, and Loki services configured and started"
    print_status "Grafana is available at http://localhost:3000 (default login: admin/admin)"
    print_status "Prometheus is available at http://localhost:9090"
    print_status "Loki is available at http://localhost:3100"
}

# Run configuration
configure_grafana