`#!/usr/bin/env python3
"""Cortex 4.x Prometheus Exporter.

Uses POST /_search canonical pattern for Cortex 4.
Author: Jochy Mendez
"""
import os
import time
import logging
import requests
from prometheus_client import start_http_server, Gauge, Counter

CORTEX_URL = os.getenv('CORTEX_URL', 'http://host.docker.internal:9001/cortex').rstrip('/')
CORTEX_API_KEY = os.getenv('CORTEX_API_KEY', '')
SCRAPE_INTERVAL = int(os.getenv('SCRAPE_INTERVAL', '30'))
EXPORTER_PORT = int(os.getenv('EXPORTER_PORT', '9193'))

up = Gauge('cortex_up', 'Is the Cortex API reachable (1=up, 0=down)')
jobs_by_status = Gauge('cortex_jobs_by_status', 'Cortex jobs by status', ['status'])
jobs_by_analyzer = Gauge('cortex_jobs_by_analyzer', 'Cortex jobs by analyzer name', ['analyzer'])
jobs_total = Gauge('cortex_jobs_total_count', 'Total count of jobs')
analyzers_enabled = Gauge('cortex_analyzers_enabled_count', 'Number of enabled analyzers')
responders_enabled = Gauge('cortex_responders_enabled_count', 'Number of enabled responders')
scrape_duration = Gauge('cortex_scrape_duration_seconds', 'Last scrape duration')
scrape_errors = Counter('cortex_scrape_errors_total', 'Total scrape errors')


def session():
    s = requests.Session()
    s.headers.update({
        'Authorization': f'Bearer {CORTEX_API_KEY}',
        'Content-Type': 'application/json',
    })
    return s


def scrape_jobs(s):
    r = s.post(f'{CORTEX_URL}/api/job/_search',
               params={'range': '0-500'}, json={}, timeout=15)
    r.raise_for_status()
    jobs = r.json() if isinstance(r.json(), list) else r.json().get('data', [])

    status_counts = {}
    analyzer_counts = {}
    for j in jobs:
        status = (j.get('status') or 'unknown').lower()
        status_counts[status] = status_counts.get(status, 0) + 1
        analyzer_name = (j.get('workerName') or j.get('analyzerName') or 'unknown')
        analyzer_counts[analyzer_name] = analyzer_counts.get(analyzer_name, 0) + 1

    for k, v in status_counts.items():
        jobs_by_status.labels(status=k).set(v)
    for k, v in analyzer_counts.items():
        jobs_by_analyzer.labels(analyzer=k).set(v)

    jobs_total.set(len(jobs))
    return len(jobs)


def scrape_analyzers(s):
    r = s.post(f'{CORTEX_URL}/api/analyzer/_search',
               params={'range': '0-200'}, json={}, timeout=15)
    r.raise_for_status()
    analyzers = r.json() if isinstance(r.json(), list) else r.json().get('data', [])
    analyzers_enabled.set(len(analyzers))
    return len(analyzers)


def scrape_responders(s):
    r = s.post(f'{CORTEX_URL}/api/responder/_search',
               params={'range': '0-200'}, json={}, timeout=15)
    r.raise_for_status()
    responders = r.json() if isinstance(r.json(), list) else r.json().get('data', [])
    responders_enabled.set(len(responders))
    return len(responders)


def scrape():
    start = time.time()
    try:
        s = session()
        n_jobs = scrape_jobs(s)
        n_a = scrape_analyzers(s)
        n_r = scrape_responders(s)
        up.set(1)
        logging.info(f"Scrape OK: {n_jobs} jobs, {n_a} analyzers, {n_r} responders")
    except Exception as e:
        logging.error(f"Scrape failed: {type(e).__name__}: {e}")
        up.set(0)
        scrape_errors.inc()
    finally:
        scrape_duration.set(time.time() - start)


def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    if not CORTEX_API_KEY:
        logging.error("CORTEX_API_KEY not set — refusing to start.")
        raise SystemExit(1)
    logging.info(f"Cortex exporter starting on :{EXPORTER_PORT}  target={CORTEX_URL}")
    start_http_server(EXPORTER_PORT)
    while True:
        scrape()
        time.sleep(SCRAPE_INTERVAL)


if __name__ == '__main__':
    main()`
