#!/usr/bin/env python3
"""
Grafana Monitoring Stack Menu
Provides a menu interface for managing Grafana installation
"""

import os
import sys
import subprocess
from grafana_installer import GrafanaInstaller

def run_command(cmd, shell=True):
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

def show_menu():
    """Display the main menu"""
    print("\n" + "="*50)
    print("Grafana Monitoring Stack Management Menu")
    print("="*50)
    print("1. Install Grafana with Prometheus and Loki")
    print("2. Start all services")
    print("3. Stop all services") 
    print("4. Restart all services")
    print("5. Check service status")
    print("6. Reconfigure Grafana")
    print("7. Create Uzbekistan Product Metrics Dashboard")
    print("8. Show installation info")
    print("9. Uninstall Grafana stack")
    print("0. Exit")
    print("="*50)

def install_grafana():
    """Run the full installation"""
    print("\nStarting Grafana installation with Prometheus and Loki...")
    installer = GrafanaInstaller()
    
    if os.geteuid() != 0:
        print("This installation requires root privileges.")
        confirm = input("Would you like to run with sudo? (y/n): ")
        if confirm.lower() == 'y':
            # Re-run the script with sudo
            result = run_command(f"sudo python3 {os.path.abspath(__file__)} install_only")
            if result:
                print("Installation completed!")
            else:
                print("Installation failed!")
        else:
            print("Installation cancelled.")
    else:
        if installer.install():
            print("\nInstallation completed successfully!")
        else:
            print("\nInstallation failed!")

def install_only():
    """Run only the installation part (called with sudo)"""
    installer = GrafanaInstaller()
    if installer.install():
        print("\nInstallation completed successfully!")
    else:
        print("\nInstallation failed!")

def start_services():
    """Start all services"""
    print("\nStarting all services...")
    
    # Reload systemd
    run_command("systemctl daemon-reload")
    
    # Start services
    services = ["grafana-server", "prometheus", "loki"]
    for service in services:
        print(f"Starting {service}...")
        run_command(f"systemctl start {service}")
        run_command(f"systemctl enable {service}")  # Enable auto-start on boot
    
    print("All services started.")

def stop_services():
    """Stop all services"""
    print("\nStopping all services...")
    
    services = ["grafana-server", "prometheus", "loki"]
    for service in services:
        print(f"Stopping {service}...")
        run_command(f"systemctl stop {service}")
    
    print("All services stopped.")

def restart_services():
    """Restart all services"""
    print("\nRestarting all services...")
    
    services = ["grafana-server", "prometheus", "loki"]
    for service in services:
        print(f"Restarting {service}...")
        run_command(f"systemctl restart {service}")
    
    print("All services restarted.")

def check_status():
    """Check status of all services"""
    print("\nChecking service status...")
    
    services = ["grafana-server", "prometheus", "loki"]
    for service in services:
        print(f"\nStatus of {service}:")
        run_command(f"systemctl status {service} --no-pager -l")

def reconfigure_grafana():
    """Reconfigure Grafana"""
    print("\nReconfiguring Grafana...")
    
    installer = GrafanaInstaller()
    
    # Start Grafana if not running
    run_command("systemctl start grafana-server")
    
    # Wait for Grafana to start
    import time
    time.sleep(10)
    
    # Reconfigure
    installer.configure_grafana()
    print("Grafana reconfigured.")

def create_dashboard():
    """Create the Uzbekistan Product Metrics dashboard"""
    print("\nCreating Uzbekistan Product Metrics dashboard...")
    
    installer = GrafanaInstaller()
    installer.create_uzbekistan_dashboard()

def show_info():
    """Show installation information"""
    print("\nInstallation Information:")
    print("="*30)
    print("Installed components:")
    print("- Grafana (web interface: http://localhost:3000)")
    print("- Prometheus (metrics: http://localhost:9090)")
    print("- Loki (logs: http://localhost:3100)")
    print("")
    print("Default credentials:")
    print("- Grafana: admin/admin")
    print("")
    print("Configuration files:")
    print(f"- Prometheus: /opt/prometheus/prometheus.yml")
    print(f"- Loki: /opt/loki/config.yml")
    print("")
    print("Service files:")
    print("- /etc/systemd/system/grafana-server.service")
    print("- /etc/systemd/system/prometheus.service")
    print("- /etc/systemd/system/loki.service")
    print("")
    print("Zabbix integration:")
    print(f"- Token: 5e7ad1fcd8024668d23d7196537f1452bc13df39ecb8200ba9c2df375bfe9725")
    print(f"- Host: http://172.31.32.251")
    print(f"- Node: Uzbekistan Monitoring")
    print("")
    print("Monitored services:")
    services = [
        "Beeline", "Billing", "CreditBureau", "DataCollection", 
        "Email", "ExternalService", "FlexFin", "Hamkor", "HamkorMIB", 
        "KATM", "LMS", "MyId", "Notification", "Order", "Payments", 
        "Plum", "PlumTech", "Scoring", "SMS", "Ucell", "UniAccess"
    ]
    for service in services:
        print(f"- {service}")

def uninstall():
    """Uninstall the Grafana stack"""
    print("\nUninstalling Grafana monitoring stack...")
    
    confirm = input("This will remove Grafana, Prometheus, Loki and all configurations. Continue? (y/N): ")
    if confirm.lower() != 'y':
        print("Uninstallation cancelled.")
        return
    
    # Stop services
    services = ["grafana-server", "prometheus", "loki"]
    for service in services:
        print(f"Stopping {service}...")
        run_command(f"systemctl stop {service}")
        run_command(f"systemctl disable {service}")
    
    # Remove service files
    run_command("rm -f /etc/systemd/system/grafana-server.service")
    run_command("rm -f /etc/systemd/system/prometheus.service") 
    run_command("rm -f /etc/systemd/system/loki.service")
    
    # Reload systemd
    run_command("systemctl daemon-reload")
    
    # Remove installation directories
    run_command("rm -rf /opt/grafana")
    run_command("rm -rf /opt/prometheus")
    run_command("rm -rf /opt/loki")
    
    # Remove Grafana package
    run_command("apt-get remove -y grafana")
    
    # Remove repository
    run_command("rm -f /etc/apt/sources.list.d/grafana.list")
    
    print("Uninstallation completed!")

def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'install_only':
        install_only()
        return
    
    while True:
        show_menu()
        try:
            choice = input("\nEnter your choice (0-9): ").strip()
            
            if choice == '1':
                install_grafana()
            elif choice == '2':
                start_services()
            elif choice == '3':
                stop_services()
            elif choice == '4':
                restart_services()
            elif choice == '5':
                check_status()
            elif choice == '6':
                reconfigure_grafana()
            elif choice == '7':
                create_dashboard()
            elif choice == '8':
                show_info()
            elif choice == '9':
                uninstall()
            elif choice == '0':
                print("\nExiting...")
                break
            else:
                print("\nInvalid choice. Please enter a number between 0-9.")
                
            input("\nPress Enter to continue...")
            
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()