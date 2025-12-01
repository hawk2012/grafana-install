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
    print_status "Installing Grafana..."
    
    # Add Grafana GPG key
    wget -q -O - https://apt.grafana.com/gpg.key | apt-key add -
    
    # Add Grafana APT repository
    echo "deb https://apt.grafana.com/stable/ $(lsb_release -cs) main" | tee -a /etc/apt/sources.list.d/grafana.list
    
    # Update package list
    apt-get update
    
    # Install Grafana
    apt-get install -y grafana
    
    print_status "Grafana installed successfully"
}

# Run installation
install_grafana