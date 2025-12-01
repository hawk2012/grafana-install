# Grafana, Prometheus, and Loki Monitoring Stack

This project provides a complete installation solution for a Grafana monitoring stack with Prometheus and Loki, including automatic configuration and dashboard creation.

## Features

- Installs Grafana with Prometheus (metrics) and Loki (logs)
- Configures all components to run as systemd services
- Creates an "Uzbekistan Product Metrics" dashboard with panels for all specified services
- Integrates with Zabbix monitoring system
- Provides modular shell scripts for flexible installation and management

## Services Monitored

The installer creates monitoring panels for these services:
- Beeline
- Billing
- CreditBureau
- DataCollection
- Email
- ExternalService
- FlexFin
- Hamkor
- HamkorMIB
- KATM
- LMS
- MyId
- Notification
- Order
- Payments
- Plum
- PlumTech
- Scoring
- SMS
- Ucell
- UniAccess

## Requirements

- Ubuntu/Debian-based Linux system
- Root/sudo access
- Internet connection for downloading packages

## Installation

1. Make the scripts executable:
   ```bash
   chmod +x *.sh
   ```

2. Run the main installation script:
   ```bash
   sudo ./main_monitoring.sh
   ```

3. After installation, start the services:
   ```bash
   sudo ./start_monitoring_stack.sh
   ```

## Post-Installation

After installation:
- Grafana is available at http://localhost:3000 (admin/admin)
- Prometheus is available at http://localhost:9090
- Loki is available at http://localhost:3100
- The "Uzbekistan Product Metrics" dashboard will be automatically created

## Management Options

The system provides these shell scripts for management:
- `main_monitoring.sh` - Install Grafana with Prometheus and Loki
- `start_monitoring_stack.sh` - Start all services
- `uninstall_monitoring_stack.sh` - Uninstall all monitoring components
- `install_prerequisites.sh` - Install system prerequisites
- `install_grafana.sh` - Install Grafana only
- `install_prometheus.sh` - Install Prometheus only
- `install_loki.sh` - Install Loki only
- `create_service_files.sh` - Create systemd service files
- `configure_grafana.sh` - Configure Grafana with data sources and dashboards

## Zabbix Integration

The system is configured with:
- Zabbix Token: 5e7ad1fcd8024668d23d7196537f1452bc13df39ecb8200ba9c2df375bfe9725
- Zabbix Host: http://172.31.32.251
- Monitoring Node: "Uzbekistan Monitoring"

## Configuration Files

- Prometheus: `/opt/prometheus/prometheus.yml`
- Loki: `/opt/loki/config.yml`
- Service files: `/etc/systemd/system/`

## Troubleshooting

If services fail to start, check their status:
```bash
systemctl status grafana-server
systemctl status prometheus
systemctl status loki
```

For Grafana logs:
```bash
journalctl -u grafana-server -f
```

For Prometheus logs:
```bash
journalctl -u prometheus -f
```

For Loki logs:
```bash
journalctl -u loki -f
```
