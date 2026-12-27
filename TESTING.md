# v0.1.1 verification

Tested 2026-12-27 on local OrbStack (`linux/arm64`, Docker Engine 29.10.2, Docker Compose v5.8.1, 12 vCPU, approximately 8.83 GiB assigned memory). Tests were sequential except for an isolated DynamoDB retry, with generated credentials, random loopback ports, unique project names, disposable named volumes, and synthetic data. No production environment or cloud account was contacted.

## Test results

All 11 default Compose configurations passed `docker compose config` (including optional profile configuration). Final runtime result: **11/11 templates passed**, including the DynamoDB retry. An additional Kafka Control Center profile smoke test passed. This is runtime smoke coverage, not load testing or a security certification.

| Template | Functional check | Result |
|---|---|---|
| awsdynamodb_local | Signed local ListTables API with dummy credentials, non-root volume mount | Pass after fix |
| clickhouse_4.8 | Authenticated `SELECT 1` | Pass |
| clickhouse_5.3 | Authenticated `SELECT 1` | Pass |
| jaeger | Synthetic OTLP/HTTP span submitted, trace ID retrieved via query API | Pass |
| kafka_7.7.0 | External advertised listener metadata, broker topic create/produce/consume, Schema Registry and Kafka UI HTTP | Pass |
| kafka_7.7.0 / control-center profile | Above checks plus Control Center `/health` HTTP | Pass |
| mysql_8.3 | Generated application credentials, authenticated `SELECT 1` | Pass |
| nsq | HTTP publish, stats message count and admin UI HTTP | Pass |
| postgres_16.1 | Authenticated `SELECT 1` and Adminer HTTP | Pass |
| qdrant_mcp_hybrid | Qdrant collection API; MCP initialize, tools/list, local multilingual document store, Hybrid Search and metadata filter isolating the requested synthetic record | Pass |
| redis_6 | SET and GET | Pass |
| redis_7.0.11 | SET and GET | Pass |

Initial DynamoDB persistent-storage probe failed with `SQLiteException [14] unable to open database file` because the new named-volume mount point was not writable by the upstream UID 1000. Added a minimal derived image that prepares the mount point before switching to the non-root user. Reran the exact local API probe successfully. No production files were changed.

Additional checks: Python compilation; shell syntax; `.env` generator creates mode 0600, random distinct passwords, a 22-character Kafka cluster ID, and preserves pre-existing `.env`; final `docker compose config` 11/11; `git diff --check`; Gitleaks directory scan with redaction reported zero findings. The history was not scanned or rewritten. A zero-finding scan does not prove absence of all secrets.

## How to repeat

```sh
python3 scripts/smoke.py --context orbstack --config-only
python3 scripts/smoke.py --context orbstack
python3 scripts/smoke.py --context orbstack --control-center kafka_7.7.0
```

The test harness generates credentials only inside temporary directories and removes only its own project, containers, networks and volumes. After the runs, no test-prefixed container, network or named volume remained. Official pulled images and build-layer cache may remain for subsequent development. The original unrelated running container(s) were not deliberately changed.

## Not covered

- Gemini remote embedding and API cost, production authentication, TLS, HA, backup restoration, actual large-corpus multilingual retrieval quality, and performance or failure recovery.
- Intel/AMD64, Linux hosts other than OrbStack and Windows runtime validation. The default branch was tested with Apple Silicon; the optional Control Center check is only an HTTP health probe, not a test of all commercial features.
- Migration of any historical database bind mount or existing vector collection. These are disposable local examples, not automatic migration scripts.
- Historical compatibility image series, image patch availability and upstream support may change; review upstream security support, and pin image digests when strict reproduction is required.
