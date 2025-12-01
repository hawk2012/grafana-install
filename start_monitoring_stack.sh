#!/bin/bash

# Script to start the monitoring stack services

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

# Start monitoring services
start_services() {
    print_status "Starting monitoring stack services..."
    
    # Start Grafana service
    systemctl start grafana-server
    print_status "Grafana service started"
    
    # Start Prometheus service
    systemctl start prometheus
    print_status "Prometheus service started"
    
    # Start Loki service
    systemctl start loki
    print_status "Loki service started"
    
    print_status "All services started successfully!"
    print_status "Grafana: http://localhost:3000"
    print_status "Prometheus: http://localhost:9090"
    print_status "Loki: http://localhost:3100"
}

# Run start function
start_services