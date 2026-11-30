# Case 6 — Troubleshooting Log

## 1. Docker network isolation between compose files

**Symptom:** TheHive exporter in `observability` docker network can't reach TheHive container in `testing_default` network. Scrape returns connection errors.

**Root cause:** Compose files create isolated networks by default. Services in different compose files cannot resolve each other by service name.

**Fix:** Use `host.docker.internal:host-gateway` in compose:
```yaml
extra_hosts:
  - "host.docker.internal:host-gateway"
environment:
  - THEHIVE_URL=http://host.docker.internal:9000/thehive
```

---

## 2. TheHive 5.x API: GET /case does not exist

**Symptom:** `GET /thehive/api/v1/case?range=0-500` returns `HTTP 404 Not Found`.

**Root cause:** TheHive 5 removed the direct GET list endpoints in favor of a unified Query API.

**Fix:** Use `POST /api/v1/query` with query DSL:
```json
{"query": [{"_name": "listCase"}]}
```

---

## 3. Cortex 4 GET /analyzer?range= returns 400

**Symptom:** `GET /cortex/api/analyzer?range=0-200` returns HTTP 400.

**Fix:** Use `POST /api/analyzer/_search` with empty body `{}`. Same for `/responder/_search` and `/job/_search`.

---

## 4. Wazuh VM unreachable from Docker bridge network

**Symptom:** Wazuh exporter container returns "No route to host" to `10.10.10.50:55000`.

**Root cause:** Docker's default bridge network NAT doesn't handle the LabNet subnet correctly when destination is another VM.

**Fix:** Use `network_mode: host` for Wazuh exporter only. Prometheus scrapes it via `10.10.10.60:9194`.

---

## 5. PromQL label matching for multi-metric expressions

**Symptom:** `wazuh_up + thehive_up + cortex_up` returns empty.

**Root cause:** PromQL binary operators require matching label sets.

**Fix:** Wrap each operand with `sum()`:
```promql
(sum(wazuh_up) + sum(thehive_up) + sum(cortex_up)) / 3 * 100
```

---

## 6. Wazuh API password with special characters

**Symptom:** Exporter returns HTTP 401 despite correct password in `.env`.

**Fix:** Use heredoc with single-quoted EOF to preserve literal values:
```bash
cat >> .env << 'EOF'
WAZUH_PASSWORD=gHdL5wr.tAEfT7YlGI*KguV0Y2Q7lfqq
EOF
```

---

## 7. StrangeBee Community license requires manual approval

**Symptom:** After expired Platinum trial, Community license requires 24-72h approval.

**Fix:** Request new Platinum trial in parallel for continuity. Community arrives via email with challenge-response activation.

---

## 8. YAML duplicate key after editing in nano

**Symptom:** `docker compose up` returns `mapping key "wazuh-exporter" already defined at line X`.

**Fix:** Verify after each edit:
```bash
grep -c "^  wazuh-exporter:" docker-compose.yml
```
Must equal `1`.