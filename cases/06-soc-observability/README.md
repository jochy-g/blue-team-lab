# Case 6 — SOC Observability + Compliance Mapping

**Date:** November 2026
**Author:** Jochy Mendez
**Lab:** Personal VirtualBox blue team lab
**Tags:** `blue-team` `soc` `observability` `metrics` `prometheus` `grafana` `nist-csf-2` `compliance` `detection-engineering`

---

## TL;DR

Cases 1–5 built the detection and response pipeline. **Case 6 measures
it.** A production-grade observability stack (Prometheus + Grafana +
3 custom Python exporters) scrapes real-time metrics from Wazuh,
TheHive, and Cortex, and surfaces them in a 12-panel dashboard with
every panel tagged to a NIST CSF 2.0 control for auditor-ready
compliance evidence.

Zero open-source exporters used — every scrape path is custom Python
code with full API coverage.

![Dashboard](./screenshots/03-bloque2-dashboard-overview-final.png)
cases/06-soc-observability/screenshots/03-bloque2-dashboard-overview-final.png

---

## Why this matters

In the 95% of SOCs I've seen as a consultant, operational metrics
live in a mix of CSVs, Excel sheets, and ad-hoc reports. The CISO
asks "what's our MTTC?" and nobody has a current number.

Case 6 solves this by exposing the SOC itself as an observable system
with first-class metrics — in the same way SRE teams have treated
infrastructure for a decade.

**Business value:**

- Real-time SOC KPIs ready for C-level reporting
- Compliance evidence continuously generated (no manual exports)
- Capacity planning enabled with time-series data
- Post-incident reviews backed by hard numbers

---

## Architecture extension (Case 5 → Case 6)

Case 5 closed the detect → enrich → respond loop. Case 6 adds the
**measurement layer** on top.

```
                 Case 4 pipeline
   Wazuh ──► TheHive ──► Cortex ──► Responders
     │          │           │             │
     ▼          ▼           ▼             ▼
  wazuh-    thehive-    cortex-        (monitored
  exporter  exporter    exporter       via jobs)
     └──────────┴───────────┘
                 ▼
            Prometheus (scrapes every 30s)
                 ▼
             Grafana (12-panel dashboard)
                 ▼
          NIST CSF 2.0 compliance evidence
```

---

## What's new in the lab

| Component | Purpose | Case |
|-----------|---------|------|
| Prometheus 2.54 | Time-series database + scraper | 6 (new) |
| Grafana 11.3 | Dashboarding + visualization | 6 (new) |
| Node Exporter | Host-level metrics | 6 (new) |
| TheHive exporter | Case/alert metrics via Query API | 6 (new) |
| Cortex exporter | Job/analyzer/responder metrics via POST _search | 6 (new) |
| Wazuh exporter | Agent/rule/daemon metrics via JWT auth | 6 (new) |
| SOC Operations dashboard | 12 panels, 4 rows, NIST CSF 2.0 tagged | 6 (new) |

---

## 1. Three custom Python exporters

Rather than adopting off-the-shelf exporters (which exist for Wazuh
but are inconsistent and sparsely maintained), I built all three from
scratch using the `prometheus_client` library. This ensures:

- Consistent metric naming convention across the three stacks
- Defensive error handling (gauges reset on scrape failure)
- Native support for TheHive 5.x Query API (not GET with range —
  which doesn't exist in v5)
- Cortex 4.x `POST /_search` pattern (more reliable than GET range)
- JWT auth with automatic refresh for Wazuh API (15-min token TTL)

### Exporters implemented

| Exporter | Port | Auth | Key metrics |
|----------|------|------|-------------|
| TheHive | 9192 | Static API key | cases/alerts by status/severity/TLP, totals |
| Cortex | 9193 | Static API key | jobs by status/analyzer, enabled analyzers/responders |
| Wazuh | 9194 | JWT (basic auth → token) | agents by status, rules, daemon states |

See [`artifacts/`](./artifacts/) for full source code.

---

## 2. SOC Operations Overview dashboard

12 panels across 4 rows, each tagged with NIST CSF 2.0 controls in the
panel description field (hover for details):

### Row 1 — Executive KPIs
- Active agents (ID.AM-01)
- Open cases (RS.AN-01)
- Total alerts (DE.AE-02)
- SOC stack health (PR.DS-06)

### Row 2 — DETECT (NIST DE.*)
- Alerts by severity (DE.AE-02 / DE.AE-04)
- Wazuh agents by connection status (DE.CM-01 / DE.CM-07)

### Row 3 — RESPOND (NIST RS.*)
- Cases by status (RS.MA-01)
- Cortex jobs by status (RS.AN-03)
- Jobs by analyzer, including LLM OllamaForensics from Case 4 and
  SOAR responders BlockIP_Windows/DisableUser_AD from Case 5

### Row 4 — SOC Health & Posture
- Wazuh manager daemons running (PR.PT-01)
- Wazuh rules loaded (DE.CM-01)
- Cortex analyzers + responders enabled (DE.AE-07 / PR.PT-04)

See [`COMPLIANCE-MAPPING.md`](./COMPLIANCE-MAPPING.md) for the
complete NIST CSF 2.0 crosswalk.

Dashboard JSON exported for re-use at
[`artifacts/soc-operations-dashboard.json`](./artifacts/soc-operations-dashboard.json)
— importable in any Grafana 10+.

---

## 3. NIST CSF 2.0 compliance mapping

Each panel is deliberately tagged with the **NIST CSF 2.0** control it
provides evidence for. This transforms technical operational data into
audit-ready compliance posture.

Framework crosswalks exist from NIST CSF to:
- ISO 27001:2022
- SOC 2 Trust Services Criteria
- HIPAA Security Rule
- PCI-DSS v4
- COBIT

A pharma, healthcare, finance, or any regulated-industry auditor can
follow the mapping directly from panel to their framework of choice.

See [`COMPLIANCE-MAPPING.md`](./COMPLIANCE-MAPPING.md).

---

## 4. Technical challenges solved

Full detail in [`notes/troubleshooting-log.md`](./notes/troubleshooting-log.md).
Highlights:

1. **Docker network isolation across compose files** — exporter in
   `observability` network couldn't reach TheHive/Cortex in
   `testing_default` network. Solved with
   `host.docker.internal:host-gateway`.
2. **TheHive 5.x API ≠ 3.x/4.x** — GET `/case` with `range=` returns 404
   in v5. Canonical path is POST `/api/v1/query` with query DSL
   (`{"_name": "listCase"}`).
3. **Cortex 4 GET /analyzer?range=** returns 400. Switched to POST
   `/_search` pattern — more reliable and universal.
4. **Wazuh VM cross-subnet reachability** — exporter in bridge network
   couldn't reach 10.10.10.50:55000. Solved with `network_mode: host`.
5. **PromQL label matching** — `wazuh_up + thehive_up + cortex_up`
   returns empty because of mismatched labels. Fix: wrap each with
   `sum()` first.
6. **Wazuh API credentials** — `wazuh-wui` user has special chars in
   password that corrupt `.env` parsing. Use heredoc with single-quoted
   EOF to preserve literal `*`, `.`, `/`.

---

## 5. Metrics visible in production dashboard

At time of this write-up, the dashboard shows real data from the lab:

| Metric | Value | Source |
|--------|-------|--------|
| Wazuh agents | 2 (1 active, 1 disconnected) | Case 1-5 infrastructure |
| TheHive cases | 1 | From Case 4-5 investigations |
| TheHive alerts | 128 | Pipeline from Wazuh during AS-REP attack |
| Cortex jobs (success) | 18 | Analyzers from Cases 4-5 |
| Cortex jobs (failure) | 12 | Expected in lab iteration |
| OllamaForensics jobs | 13 | LLM analyzer from Case 4 |
| BlockIP_Windows runs | 6 | SOAR responder from Case 5 |
| DisableUser_AD runs | 3 | SOAR responder from Case 5 |
| VirusTotal lookups | 8 | Enrichment from Case 4 |

**The dashboard proves — in live, continuously-updated numbers — that
Cases 4 and 5 are not demo scenarios but ongoing operational
capabilities.**

---

## 6. What's next

- **Case 7 — Threat Intelligence Pipeline (MISP)** — auto-ingest IOCs
  and correlate with Wazuh alerts
- **Case 8 — LLM Security Guardrails** — prompt injection detection,
  LLM output DLP, audit of LLM decisions in the SIRP workflow
- **Case 9 — Caldera-driven detection coverage measurement** — fire
  MITRE ATT&CK technique set, measure what fraction of attempts are
  detected by current rules

Case 6 is the measurement layer that will instrument all future cases.

---

## References

- Prometheus: https://prometheus.io/docs/
- Grafana dashboards: https://grafana.com/docs/grafana/latest/dashboards/
- NIST CSF 2.0: https://doi.org/10.6028/NIST.CSWP.29
- TheHive 5 Query API: https://docs.strangebee.com/thehive/api-docs/
- Cortex API: https://docs.strangebee.com/cortex/
- Wazuh API reference: https://documentation.wazuh.com/current/user-manual/api/reference.html

---

## Previous cases in this portfolio

- [Case 1 — Kerberoasting Detection](../01-kerberoasting-detection/)
- [Case 2 — BloodHound + GenericAll Escalation](../02-bloodhound-genericall-escalation/)
- [Case 3 — AS-REP Roasting Detection](../03-asrep-roasting-detection/)
- [Case 4 — Modern SOC Pipeline with LLM-Assisted Triage](../04-modern-soc-workflow-llm/)
- [Case 5 — SOAR Automated Containment](../05-soar-responders-automated-containment/)
- **Case 6 — SOC Observability + Compliance Mapping** ()
