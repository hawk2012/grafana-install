#!/bin/bash

# Main monitoring stack installation script
# This script coordinates the installation of Grafana, Prometheus, and Loki

set -e  # Exit immediately if a command exits with a non-zero status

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

# Main function
main() {
    print_status "Starting Grafana installation with Prometheus and Loki..."

    # Get the directory where this script is located
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

    # List of child scripts to execute
    CHILD_SCRIPTS=(
        "install_prerequisites.sh"
        "install_grafana.sh"
        "install_prometheus.sh"
        "install_loki.sh"
        "create_service_files.sh"
        "configure_grafana.sh"
    )

    # Make all child scripts executable and run them
    for script in "${CHILD_SCRIPTS[@]}"; do
        SCRIPT_PATH="$SCRIPT_DIR/$script"
        
        if [[ -f "$SCRIPT_PATH" ]]; then
            print_status "Setting executable permission for $script"
            chmod +x "$SCRIPT_PATH"
            
            print_status "Running $script"
            if bash "$SCRIPT_PATH"; then
                print_status "$script completed successfully"
            else
                print_error "$script failed"
                exit 1
            fi
        else
            print_error "Child script $script not found at $SCRIPT_PATH"
            exit 1
        fi
    done

    print_status "All monitoring components installed successfully!"
    print_status "Services are ready to start using the start_monitoring_stack.sh script"
}

# Run main function
main "$@"