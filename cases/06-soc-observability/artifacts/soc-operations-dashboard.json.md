```

{
  "annotations": {"list": []},
  "editable": true,
  "fiscalYearStartMonth": 0,
  "graphTooltip": 0,
  "id": null,
  "links": [],
  "liveNow": false,
  "panels": [
    {
      "type": "row",
      "title": "Executive KPIs",
      "gridPos": {"h": 1, "w": 24, "x": 0, "y": 0},
      "id": 100,
      "collapsed": false
    },
    {
      "type": "stat",
      "title": "Active agents",
      "description": "NIST CSF 2.0 · ID.AM-01 (Hardware asset inventory)",
      "gridPos": {"h": 4, "w": 6, "x": 0, "y": 1},
      "id": 1,
      "targets": [{"expr": "wazuh_agents_by_status{status=\"active\"}", "refId": "A"}],
      "fieldConfig": {"defaults": {"color": {"mode": "thresholds"}, "thresholds": {"mode": "absolute", "steps": [{"color": "red", "value": null}, {"color": "green", "value": 1}]}, "unit": "short"}},
      "options": {"colorMode": "background", "graphMode": "area", "textMode": "auto", "justifyMode": "center"}
    },
    {
      "type": "stat",
      "title": "Open cases",
      "description": "NIST CSF 2.0 · RS.AN-01 (Investigation notifications)",
      "gridPos": {"h": 4, "w": 6, "x": 6, "y": 1},
      "id": 2,
      "targets": [{"expr": "sum(thehive_cases_by_status{status=~\"new|inprogress\"})", "refId": "A"}],
      "fieldConfig": {"defaults": {"color": {"mode": "thresholds"}, "thresholds": {"mode": "absolute", "steps": [{"color": "green", "value": null}, {"color": "yellow", "value": 10}, {"color": "red", "value": 50}]}, "unit": "short"}},
      "options": {"colorMode": "background", "graphMode": "area", "textMode": "auto", "justifyMode": "center"}
    },
    {
      "type": "stat",
      "title": "Total alerts",
      "description": "NIST CSF 2.0 · DE.AE-02 (Potentially adverse events analyzed)",
      "gridPos": {"h": 4, "w": 6, "x": 12, "y": 1},
      "id": 3,
      "targets": [{"expr": "thehive_alerts_total_count", "refId": "A"}],
      "fieldConfig": {"defaults": {"color": {"mode": "thresholds"}, "thresholds": {"mode": "absolute", "steps": [{"color": "blue", "value": null}]}, "unit": "short"}},
      "options": {"colorMode": "background", "graphMode": "area", "textMode": "auto", "justifyMode": "center"}
    },
    {
      "type": "stat",
      "title": "SOC stack health",
      "description": "Avg uptime of Wazuh/TheHive/Cortex APIs · PR.DS-06",
      "gridPos": {"h": 4, "w": 6, "x": 18, "y": 1},
      "id": 4,
      "targets": [{"expr": "(wazuh_up + thehive_up + cortex_up) / 3 * 100", "refId": "A"}],
      "fieldConfig": {"defaults": {"color": {"mode": "thresholds"}, "thresholds": {"mode": "absolute", "steps": [{"color": "red", "value": null}, {"color": "yellow", "value": 66}, {"color": "green", "value": 100}]}, "unit": "percent", "min": 0, "max": 100}},
      "options": {"colorMode": "background", "graphMode": "area", "textMode": "auto", "justifyMode": "center"}
    },
    {
      "type": "row",
      "title": "DETECT (NIST CSF 2.0 · DE.*)",
      "gridPos": {"h": 1, "w": 24, "x": 0, "y": 5},
      "id": 101,
      "collapsed": false
    },
    {
      "type": "piechart",
      "title": "Alerts by severity",
      "description": "DE.AE-02 · Analyzing event data to understand attack targets",
      "gridPos": {"h": 8, "w": 12, "x": 0, "y": 6},
      "id": 5,
      "targets": [{"expr": "thehive_alerts_by_severity", "refId": "A", "legendFormat": "{{severity}}"}],
      "fieldConfig": {"defaults": {"color": {"mode": "palette-classic"}, "mappings": []}},
      "options": {"pieType": "donut", "displayLabels": ["name", "value"], "legend": {"displayMode": "list", "placement": "right"}}
    },
    {
      "type": "stat",
      "title": "Wazuh agents by status",
      "description": "ID.AM-01 · DE.CM-07 · Asset visibility and continuous monitoring",
      "gridPos": {"h": 8, "w": 12, "x": 12, "y": 6},
      "id": 6,
      "targets": [{"expr": "wazuh_agents_by_status", "refId": "A", "legendFormat": "{{status}}"}],
      "fieldConfig": {"defaults": {"color": {"mode": "thresholds"}, "thresholds": {"mode": "absolute", "steps": [{"color": "red", "value": null}, {"color": "green", "value": 1}]}, "unit": "short"}},
      "options": {"colorMode": "background", "textMode": "value_and_name", "orientation": "horizontal"}
    },
    {
      "type": "row",
      "title": "RESPOND (NIST CSF 2.0 · RS.*)",
      "gridPos": {"h": 1, "w": 24, "x": 0, "y": 14},
      "id": 102,
      "collapsed": false
    },
    {
      "type": "bargauge",
      "title": "Cases by status",
      "description": "RS.AN-01 · Investigation tracking",
      "gridPos": {"h": 8, "w": 8, "x": 0, "y": 15},
      "id": 7,
      "targets": [{"expr": "thehive_cases_by_status", "refId": "A", "legendFormat": "{{status}}"}],
      "fieldConfig": {"defaults": {"color": {"mode": "thresholds"}, "thresholds": {"mode": "absolute", "steps": [{"color": "blue", "value": null}]}, "unit": "short"}},
      "options": {"orientation": "horizontal", "displayMode": "gradient", "showUnfilled": true}
    },
    {
      "type": "piechart",
      "title": "Cortex jobs by status",
      "description": "RS.AN-03 · Forensic/triage analysis outcomes",
      "gridPos": {"h": 8, "w": 8, "x": 8, "y": 15},
      "id": 8,
      "targets": [{"expr": "cortex_jobs_by_status", "refId": "A", "legendFormat": "{{status}}"}],
      "fieldConfig": {"defaults": {"color": {"mode": "palette-classic"}, "mappings": []}},
      "options": {"pieType": "donut", "displayLabels": ["name", "value"], "legend": {"displayMode": "list", "placement": "bottom"}}
    },
    {
      "type": "table",
      "title": "Jobs by analyzer",
      "description": "RS.AN-03 · Enrichment & triage worker usage",
      "gridPos": {"h": 8, "w": 8, "x": 16, "y": 15},
      "id": 9,
      "targets": [{"expr": "cortex_jobs_by_analyzer", "refId": "A", "format": "table", "instant": true}],
      "fieldConfig": {"defaults": {"custom": {"align": "left"}, "color": {"mode": "thresholds"}}},
      "options": {"showHeader": true},
      "transformations": [{"id": "organize", "options": {"excludeByName": {"Time": true, "__name__": true, "instance": true, "job": true}, "renameByName": {"analyzer": "Analyzer", "Value": "Jobs"}}}]
    },
    {
      "type": "row",
      "title": "SOC Health & Posture",
      "gridPos": {"h": 1, "w": 24, "x": 0, "y": 23},
      "id": 103,
      "collapsed": false
    },
    {
      "type": "stat",
      "title": "Wazuh manager daemons",
      "description": "PR.PT-01 · Audit logging capabilities operational",
      "gridPos": {"h": 6, "w": 12, "x": 0, "y": 24},
      "id": 10,
      "targets": [{"expr": "wazuh_manager_daemon_status", "refId": "A", "legendFormat": "{{daemon}}"}],
      "fieldConfig": {"defaults": {"color": {"mode": "thresholds"}, "thresholds": {"mode": "absolute", "steps": [{"color": "red", "value": null}, {"color": "green", "value": 1}]}, "mappings": [{"type": "value", "options": {"0": {"text": "STOPPED", "color": "red"}, "1": {"text": "RUNNING", "color": "green"}}}]}},
      "options": {"colorMode": "background", "textMode": "value_and_name", "orientation": "horizontal"}
    },
    {
      "type": "stat",
      "title": "Wazuh rules loaded",
      "description": "DE.CM-01 · Detection coverage footprint",
      "gridPos": {"h": 6, "w": 6, "x": 12, "y": 24},
      "id": 11,
      "targets": [{"expr": "wazuh_rules_total_count", "refId": "A"}],
      "fieldConfig": {"defaults": {"color": {"mode": "thresholds"}, "thresholds": {"mode": "absolute", "steps": [{"color": "blue", "value": null}]}, "unit": "short"}},
      "options": {"colorMode": "background", "graphMode": "area", "textMode": "auto", "justifyMode": "center"}
    },
    {
      "type": "stat",
      "title": "Cortex analyzers + responders",
      "description": "DE.AE-07 · PR.PT-04 · Enrichment and containment capabilities",
      "gridPos": {"h": 6, "w": 6, "x": 18, "y": 24},
      "id": 12,
      "targets": [
        {"expr": "cortex_analyzers_enabled_count", "refId": "A", "legendFormat": "Analyzers"},
        {"expr": "cortex_responders_enabled_count", "refId": "B", "legendFormat": "Responders"}
      ],
      "fieldConfig": {"defaults": {"color": {"mode": "thresholds"}, "thresholds": {"mode": "absolute", "steps": [{"color": "blue", "value": null}]}, "unit": "short"}},
      "options": {"colorMode": "background", "textMode": "value_and_name", "orientation": "horizontal"}
    }
  ],
  "refresh": "30s",
  "schemaVersion": 39,
  "style": "dark",
  "tags": ["soc", "nist-csf-2", "wazuh", "thehive", "cortex"],
  "templating": {"list": []},
  "time": {"from": "now-24h", "to": "now"},
  "timepicker": {},
  "timezone": "America/Santo_Domingo",
  "title": "SOC Operations Overview",
  "uid": "soc-ops-overview",
  "version": 1,
  "weekStart": ""
}

```