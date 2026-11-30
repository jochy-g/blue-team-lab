```
# Prometheus — SOC observability stack
global:
  scrape_interval: 15s
  evaluation_interval: 15s
  external_labels:
    monitor: 'soc-lab'

alerting:
  alertmanagers:
    - static_configs:
        - targets: []

rule_files: []

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  - job_name: 'node'
    static_configs:
      - targets: ['node-exporter:9100']

  - job_name: 'thehive'
    static_configs:
      - targets: ['thehive-exporter:9192']

  - job_name: 'cortex'
    static_configs:
      - targets: ['cortex-exporter:9193']

  - job_name: 'wazuh'
    static_configs:
      - targets: ['10.10.10.60:9194']
```