# SOC Operations Overview — NIST CSF 2.0 Compliance Mapping

**Dashboard:** SOC Operations Overview v1.0
**Framework:** NIST Cybersecurity Framework 2.0 (Released Feb 2024)
**Mapped by:** Jochy Mendez
**Last updated:** 2026-11-30

## Executive summary

This document maps each panel of the SOC Operations Overview dashboard
to specific NIST CSF 2.0 subcategories, providing auditor-ready
evidence of continuous monitoring and response capabilities.

Each panel produces live metrics that serve as **operational evidence**
for the referenced control, backed by Prometheus time-series data
scraped from Wazuh, TheHive, and Cortex via custom Python exporters.

## NIST CSF 2.0 functions covered

| Function | Coverage in dashboard |
|----------|----------------------|
| **GV** Govern (new in 2.0) | Partial — SOC operational posture reflects governance decisions |
| **ID** Identify | Asset inventory (agents), capability inventory (analyzers, responders) |
| **PR** Protect | Audit logging daemons, response capabilities operational |
| **DE** Detect | Alert correlation, severity triage, continuous monitoring coverage |
| **RS** Respond | Case management, forensic analysis, enrichment and containment |
| **RC** Recover | Not covered in this dashboard (requires BC/DR metrics) |

## Panel-to-control mapping

### Row 1 — Executive KPIs

| Panel | Metric | NIST CSF 2.0 Control | Rationale |
|-------|--------|---------------------|-----------|
| Active agents | `wazuh_agents_by_status{status="active"}` | **ID.AM-01** Inventories of hardware managed by the organization are maintained | Wazuh agents installed on endpoints establish authoritative asset inventory for monitored systems |
| Open cases | `sum(thehive_cases_by_status{status=~"new\|inprogress"})` | **RS.AN-01** Notifications from detection systems are investigated | Open case counter represents active investigations in the SIRP workflow |
| Total alerts | `thehive_alerts_total_count` | **DE.AE-02** Potentially adverse events are analyzed | Alert volume reflects the detection pipeline output under continuous analysis |
| SOC stack health | `(sum(wazuh_up) + sum(thehive_up) + sum(cortex_up)) / 3 * 100` | **PR.DS-06** Integrity checking mechanisms are used; **ID.AM-05** Resources are prioritized based on classification | Stack availability monitoring ensures SOC capability continuity |

### Row 2 — DETECT (NIST CSF 2.0 · DE.*)

| Panel | Metric | NIST CSF 2.0 Control | Rationale |
|-------|--------|---------------------|-----------|
| Alerts by severity | `thehive_alerts_by_severity` | **DE.AE-02** Adverse events analyzed; **DE.AE-04** Impact of events is estimated | Severity distribution enables prioritization of investigation resources |
| Wazuh agents by status | `wazuh_agents_by_status` | **DE.CM-01** Networks are monitored; **DE.CM-07** Monitoring for unauthorized personnel/connections; **ID.AM-01** | Agent status ensures monitoring coverage is uninterrupted across the asset inventory |

### Row 3 — RESPOND (NIST CSF 2.0 · RS.*)

| Panel | Metric | NIST CSF 2.0 Control | Rationale |
|-------|--------|---------------------|-----------|
| Cases by status | `thehive_cases_by_status` | **RS.MA-01** Response plan is executed during or after an incident; **RS.AN-01** Notifications investigated | Case workflow progress tracks response plan execution |
| Cortex jobs by status | `cortex_jobs_by_status` | **RS.AN-03** Forensics are performed | Analyzer jobs represent forensic/triage analysis outcomes |
| Jobs by analyzer | `cortex_jobs_by_analyzer` | **RS.AN-03** Forensics performed; **RS.AN-05** Processes exist to receive, analyze, and act on vulnerability disclosures | Per-analyzer utilization shows which enrichment capabilities are used in investigations |

### Row 4 — SOC Health & Posture

| Panel | Metric | NIST CSF 2.0 Control | Rationale |
|-------|--------|---------------------|-----------|
| Wazuh manager daemons | `wazuh_manager_daemon_status` | **PR.PT-01** Audit/log records are determined, documented, implemented, and reviewed | Daemon health ensures audit logging infrastructure is operational |
| Wazuh rules loaded | `wazuh_rules_total_count` | **DE.CM-01** Networks are monitored to detect adverse events; **PR.IP-12** Vulnerability management plan is implemented | Rule inventory represents detection coverage footprint |
| Cortex analyzers + responders | `cortex_analyzers_enabled_count`, `cortex_responders_enabled_count` | **DE.AE-07** Cyber threat intelligence integration; **PR.PT-04** Communications and control networks protection | Enabled capabilities represent operational enrichment and containment readiness |

## How to use this mapping

### For internal SOC audits
Export the dashboard JSON + this mapping document. Reviewers can
correlate metric values at any point in time to NIST control evidence.

### For external audits (ISO 27001, SOC 2, HIPAA, PCI-DSS)
NIST CSF 2.0 crosswalks exist for all major frameworks:
- ISO 27001:2022 Annex A controls
- SOC 2 Trust Services Criteria
- HIPAA Security Rule 45 CFR §164.308
- PCI-DSS v4 Requirements 10, 11, 12

See NIST's informative references for detailed crosswalks.

### For compliance posture reporting
Daily/weekly export of panel values gives a quantified compliance
posture score suitable for CISO or Board reporting.

## Limitations and future work

- **Recover (RC) function not covered** — requires BC/DR and recovery metrics not currently exported
- **Govern (GV) function partial** — operational metrics only; policy & governance docs not reflected
- **MTTR/MTTC metrics pending** — require time-to-resolution calculation from TheHive case data (planned for v2 of this dashboard)
- **MITRE ATT&CK coverage mapping** — separate document to come, mapping Wazuh rules to techniques

## References

- NIST CSF 2.0: https://doi.org/10.6028/NIST.CSWP.29
- NIST Informative References (Crosswalks): https://www.nist.gov/cyberframework/informative-references
- Wazuh Rules Documentation: https://documentation.wazuh.com/current/user-manual/ruleset/index.html
- TheHive 5 API: https://docs.strangebee.com/thehive/api-docs/
- Cortex 4 API: https://docs.strangebee.com/cortex/
