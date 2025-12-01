#!/bin/bash

# Script to install Grafana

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

# Install Grafana
install_grafana() {
    print_status "Installing Grafana version 12.3.0..."
    
    # Install required dependencies
    apt-get install -y adduser libfontconfig1 musl
    
    # Download Grafana 12.3.0 .deb package
    cd /tmp
    wget https://dl.grafana.com/grafana/release/12.3.0/grafana_12.3.0_19497075765_linux_amd64.deb
    
    # Install Grafana using the downloaded package
    dpkg -i grafana_12.3.0_19497075765_linux_amd64.deb
    
    print_status "Grafana 12.3.0 installed successfully"
}

# Run installation
install_grafana