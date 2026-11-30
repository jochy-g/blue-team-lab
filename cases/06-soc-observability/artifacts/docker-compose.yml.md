```
services:
  prometheus:
    image: prom/prometheus:v2.54.1
    container_name: prometheus
    hostname: prometheus
    restart: unless-stopped
    volumes:
      - ./prometheus/prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - prometheus-data:/prometheus
    ports:
      - "9090:9090"
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--storage.tsdb.retention.time=30d'
      - '--web.enable-lifecycle'
    networks:
      - observability
    mem_limit: 600m

  grafana:
    image: grafana/grafana:11.3.0
    container_name: grafana
    hostname: grafana
    restart: unless-stopped
    volumes:
      - grafana-data:/var/lib/grafana
      - ./grafana/provisioning:/etc/grafana/provisioning:ro
      - ./grafana/dashboards:/var/lib/grafana/dashboards:ro
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_USER=jochy
      - GF_SECURITY_ADMIN_PASSWORD=SocLab2026!
      - GF_USERS_ALLOW_SIGN_UP=false
      - GF_INSTALL_PLUGINS=grafana-piechart-panel
    networks:
      - observability
    mem_limit: 400m
    depends_on:
      - prometheus

  node-exporter:
    image: prom/node-exporter:v1.8.2
    container_name: node-exporter
    hostname: node-exporter
    restart: unless-stopped
    volumes:
      - /proc:/host/proc:ro
      - /sys:/host/sys:ro
      - /:/rootfs:ro
    command:
      - '--path.procfs=/host/proc'
      - '--path.sysfs=/host/sys'
      - '--path.rootfs=/rootfs'
      - '--collector.filesystem.mount-points-exclude=^/(sys|proc|dev|host|etc)($$|/)'
    ports:
      - "9100:9100"
    networks:
      - observability
    mem_limit: 100m

  thehive-exporter:
    image: thehive-exporter:1.0
    container_name: thehive-exporter
    hostname: thehive-exporter
    restart: unless-stopped
    environment:
      - THEHIVE_URL=http://host.docker.internal:9000/thehive
      - THEHIVE_API_KEY=${THEHIVE_API_KEY}
      - SCRAPE_INTERVAL=30
      - EXPORTER_PORT=9192
    extra_hosts:
      - "host.docker.internal:host-gateway"
    ports:
      - "9192:9192"
    networks:
      - observability
    mem_limit: 100m

  cortex-exporter:
    image: cortex-exporter:1.0
    container_name: cortex-exporter
    hostname: cortex-exporter
    restart: unless-stopped
    environment:
      - CORTEX_URL=http://host.docker.internal:9001/cortex
      - CORTEX_API_KEY=${CORTEX_API_KEY}
      - SCRAPE_INTERVAL=30
      - EXPORTER_PORT=9193
    extra_hosts:
      - "host.docker.internal:host-gateway"
    ports:
      - "9193:9193"
    networks:
      - observability
    mem_limit: 100m

  wazuh-exporter:
    image: wazuh-exporter:1.0
    container_name: wazuh-exporter
    hostname: wazuh-exporter
    restart: unless-stopped
    environment:
      - WAZUH_URL=https://10.10.10.50:55000
      - WAZUH_USER=wazuh-wui
      - WAZUH_PASSWORD=${WAZUH_PASSWORD}
      - SCRAPE_INTERVAL=30
      - EXPORTER_PORT=9194
    network_mode: host
    mem_limit: 100m

volumes:
  prometheus-data:
  grafana-data:

networks:
  observability:
    driver: bridge
```