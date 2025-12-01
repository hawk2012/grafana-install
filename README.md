# Grafana, Prometheus, and Loki Monitoring Stack

This project provides a complete installation solution for a Grafana monitoring stack with Prometheus and Loki, including automatic configuration and dashboard creation.

## Features

- Installs Grafana with Prometheus (metrics) and Loki (logs)
- Configures all components to run as systemd services
- Creates an "Uzbekistan Product Metrics" dashboard with panels for all specified services
- Integrates with Zabbix monitoring system
- Provides a menu-driven interface for management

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
   chmod +x grafana_installer.py
   chmod +x grafana_menu.py
   ```

2. Run the menu interface:
   ```bash
   python3 grafana_menu.py
   ```

3. Select option 1 to install Grafana with Prometheus and Loki

## Alternative: Direct Installation

You can also run the installer directly:
```bash
sudo python3 grafana_installer.py
```

## Post-Installation

After installation:
- Grafana is available at http://localhost:3000 (admin/admin)
- Prometheus is available at http://localhost:9090
- Loki is available at http://localhost:3100
- The "Uzbekistan Product Metrics" dashboard will be automatically created

## Management Options

The menu interface provides these options:
1. Install Grafana with Prometheus and Loki
2. Start all services
3. Stop all services
4. Restart all services
5. Check service status
6. Reconfigure Grafana
7. Create Uzbekistan Product Metrics Dashboard
8. Show installation info
9. Uninstall Grafana stack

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
