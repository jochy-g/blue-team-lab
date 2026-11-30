`#!/usr/bin/env python3
"""TheHive 5.x Prometheus Exporter — Query API edition.

Uses TheHive 5 canonical POST /api/v1/query pattern.
Author: Jochy Mendez
"""
import os
import time
import logging
import requests
from prometheus_client import start_http_server, Gauge, Counter

THEHIVE_URL = os.getenv('THEHIVE_URL', 'http://host.docker.internal:9000/thehive').rstrip('/')
THEHIVE_API_KEY = os.getenv('THEHIVE_API_KEY', '')
SCRAPE_INTERVAL = int(os.getenv('SCRAPE_INTERVAL', '30'))
EXPORTER_PORT = int(os.getenv('EXPORTER_PORT', '9192'))

up = Gauge('thehive_up', 'Is the TheHive API reachable (1=up, 0=down)')
cases_by_status = Gauge('thehive_cases_by_status', 'Number of cases by status', ['status'])
cases_by_severity = Gauge('thehive_cases_by_severity', 'Number of cases by severity', ['severity'])
cases_by_tlp = Gauge('thehive_cases_by_tlp', 'Number of cases by TLP', ['tlp'])
alerts_by_status = Gauge('thehive_alerts_by_status', 'Number of alerts by status', ['status'])
alerts_by_severity = Gauge('thehive_alerts_by_severity', 'Number of alerts by severity', ['severity'])
alerts_total = Gauge('thehive_alerts_total_count', 'Total count of alerts')
cases_total = Gauge('thehive_cases_total_count', 'Total count of cases')
scrape_duration = Gauge('thehive_scrape_duration_seconds', 'Last scrape duration')
scrape_errors = Counter('thehive_scrape_errors_total', 'Total scrape errors')

SEVERITY_LABELS = {1: 'low', 2: 'medium', 3: 'high', 4: 'critical'}
TLP_LABELS = {0: 'white', 1: 'green', 2: 'amber', 3: 'red'}


def session():
    s = requests.Session()
    s.headers.update({
        'Authorization': f'Bearer {THEHIVE_API_KEY}',
        'Content-Type': 'application/json',
    })
    return s


def query(s, list_name):
    payload = {"query": [{"_name": list_name}]}
    r = s.post(f'{THEHIVE_URL}/api/v1/query', json=payload, timeout=20)
    r.raise_for_status()
    data = r.json()
    return data if isinstance(data, list) else data.get('data', [])


def scrape_cases(s):
    cases = query(s, "listCase")
    status_counts = {}
    severity_counts = {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}
    tlp_counts = {'white': 0, 'green': 0, 'amber': 0, 'red': 0}

    for c in cases:
        status = (c.get('status') or c.get('stage') or 'unknown').lower()
        status_counts[status] = status_counts.get(status, 0) + 1
        sev = SEVERITY_LABELS.get(c.get('severity', 2), 'unknown')
        severity_counts[sev] = severity_counts.get(sev, 0) + 1
        tlp = TLP_LABELS.get(c.get('tlp', 2), 'unknown')
        tlp_counts[tlp] = tlp_counts.get(tlp, 0) + 1

    for k, v in status_counts.items():
        cases_by_status.labels(status=k).set(v)
    for k, v in severity_counts.items():
        cases_by_severity.labels(severity=k).set(v)
    for k, v in tlp_counts.items():
        cases_by_tlp.labels(tlp=k).set(v)

    cases_total.set(len(cases))
    return len(cases)


def scrape_alerts(s):
    alerts = query(s, "listAlert")
    status_counts = {'new': 0, 'imported': 0, 'ignored': 0}
    severity_counts = {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}

    for a in alerts:
        status = (a.get('status') or ('imported' if a.get('read') else 'new')).lower()
        status_counts[status] = status_counts.get(status, 0) + 1
        sev = SEVERITY_LABELS.get(a.get('severity', 2), 'unknown')
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    for k, v in status_counts.items():
        alerts_by_status.labels(status=k).set(v)
    for k, v in severity_counts.items():
        alerts_by_severity.labels(severity=k).set(v)

    alerts_total.set(len(alerts))
    return len(alerts)


def scrape():
    start = time.time()
    try:
        s = session()
        n_cases = scrape_cases(s)
        n_alerts = scrape_alerts(s)
        up.set(1)
        logging.info(f"Scrape OK: {n_cases} cases, {n_alerts} alerts")
    except Exception as e:
        logging.error(f"Scrape failed: {type(e).__name__}: {e}")
        up.set(0)
        scrape_errors.inc()
    finally:
        scrape_duration.set(time.time() - start)


def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    if not THEHIVE_API_KEY:
        logging.error("THEHIVE_API_KEY not set — refusing to start.")
        raise SystemExit(1)
    logging.info(f"TheHive exporter starting on :{EXPORTER_PORT}  target={THEHIVE_URL}")
    start_http_server(EXPORTER_PORT)
    while True:
        scrape()
        time.sleep(SCRAPE_INTERVAL)


if __name__ == '__main__':
    main()`