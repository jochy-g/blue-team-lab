```
#!/usr/bin/env python3
"""Wazuh 4.x Prometheus Exporter.

Authenticates with JWT and refreshes automatically.
Author: Jochy Mendez
"""
import os
import time
import logging
import urllib3
import requests
from prometheus_client import start_http_server, Gauge, Counter

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

WAZUH_URL = os.getenv('WAZUH_URL', 'https://10.10.10.50:55000').rstrip('/')
WAZUH_USER = os.getenv('WAZUH_USER', 'wazuh-wui')
WAZUH_PASSWORD = os.getenv('WAZUH_PASSWORD', '')
SCRAPE_INTERVAL = int(os.getenv('SCRAPE_INTERVAL', '30'))
EXPORTER_PORT = int(os.getenv('EXPORTER_PORT', '9194'))

up = Gauge('wazuh_up', 'Is the Wazuh API reachable (1=up, 0=down)')
agents_by_status = Gauge('wazuh_agents_by_status', 'Agents by connection status', ['status'])
agents_total = Gauge('wazuh_agents_total_count', 'Total count of agents')
rules_total = Gauge('wazuh_rules_total_count', 'Total count of loaded rules')
manager_daemon_status = Gauge(
    'wazuh_manager_daemon_status',
    'Manager daemon state (1=running, 0=stopped)',
    ['daemon']
)
scrape_duration = Gauge('wazuh_scrape_duration_seconds', 'Last scrape duration')
scrape_errors = Counter('wazuh_scrape_errors_total', 'Total scrape errors')
auth_attempts = Counter('wazuh_auth_attempts_total', 'Total authentication attempts')

_jwt_token = None
_jwt_expires_at = 0


def authenticate():
    global _jwt_token, _jwt_expires_at
    auth_attempts.inc()
    r = requests.post(
        f'{WAZUH_URL}/security/user/authenticate',
        auth=(WAZUH_USER, WAZUH_PASSWORD),
        verify=False,
        timeout=10,
    )
    r.raise_for_status()
    data = r.json().get('data', {})
    _jwt_token = data.get('token')
    if not _jwt_token:
        raise ValueError("No JWT token in authentication response")
    _jwt_expires_at = time.time() + 800
    logging.info("JWT acquired/refreshed.")


def session():
    if not _jwt_token or time.time() >= _jwt_expires_at:
        authenticate()
    s = requests.Session()
    s.headers.update({'Authorization': f'Bearer {_jwt_token}'})
    s.verify = False
    return s


def scrape_agents(s):
    r = s.get(f'{WAZUH_URL}/agents/summary/status', timeout=10)
    r.raise_for_status()
    data = r.json().get('data', {})
    connection = data.get('connection', {})

    total = 0
    for status, count in connection.items():
        if status == 'total':
            total = count
        else:
            agents_by_status.labels(status=status).set(count)

    agents_total.set(total)
    return total


def scrape_rules(s):
    r = s.get(f'{WAZUH_URL}/rules', params={'limit': 1}, timeout=10)
    r.raise_for_status()
    data = r.json().get('data', {})
    total = data.get('total_affected_items', 0)
    rules_total.set(total)
    return total


def scrape_manager_status(s):
    r = s.get(f'{WAZUH_URL}/manager/status', timeout=10)
    r.raise_for_status()
    data = r.json().get('data', {})
    items = data.get('affected_items', [])
    if items:
        for daemon, state in items[0].items():
            manager_daemon_status.labels(daemon=daemon).set(1 if state == 'running' else 0)


def scrape():
    global _jwt_token
    start = time.time()
    try:
        s = session()
        n_agents = scrape_agents(s)
        n_rules = scrape_rules(s)
        scrape_manager_status(s)
        up.set(1)
        logging.info(f"Scrape OK: {n_agents} agents, {n_rules} rules")
    except Exception as e:
        logging.error(f"Scrape failed: {type(e).__name__}: {e}")
        up.set(0)
        scrape_errors.inc()
        _jwt_token = None
    finally:
        scrape_duration.set(time.time() - start)


def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    if not WAZUH_PASSWORD:
        logging.error("WAZUH_PASSWORD not set — refusing to start.")
        raise SystemExit(1)
    logging.info(f"Wazuh exporter starting on :{EXPORTER_PORT}  target={WAZUH_URL}  user={WAZUH_USER}")
    start_http_server(EXPORTER_PORT)
    while True:
        scrape()
        time.sleep(SCRAPE_INTERVAL)


if __name__ == '__main__':
    main()
```