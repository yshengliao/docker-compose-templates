# Changelog

## v0.1.2 (unreleased)

- Fixed BM25 query weighting and added an unfiltered retrieval check before testing the metadata filter. MCP readiness retries no longer repeat document writes.
- Pinned the MCP Python base by digest and runtime packages by version, checked installed dependencies and included the upstream Apache-2.0 licence for adapted modules.
- Selected exact ClickHouse 24.8.14.39, ClickHouse 25.3.14.14 and Redis 6.2.24 patch tags matching the previously tested images. Disabled DynamoDB Local telemetry.
- Isolated smoke tests from inherited Compose settings and private files. Failures report their phase without printing raw logs. Documented compatibility limits, PostgreSQL privileges and the optional Kafka profile.

## v0.1.1

- Sanitised defaults: generic service and collection names, generated local database credentials, project-scoped named volumes, loopback-only published ports.
- Replaced copied ClickHouse account/server configuration with the official image's environment-based initialisation; retained legacy template paths.
- Refreshed MySQL 8.4 LTS, PostgreSQL 16 maintenance, Redis 7.2, Jaeger v2, Confluent patch releases, DynamoDB Local, NSQ, and Qdrant/MCP examples. ClickHouse/Redis 6 compatibility tags remain opt-in legacy examples; image overrides are documented.
- Kafka uses separate internal/external listeners, generated cluster ID and official image startup. Control Center moved to an optional profile.
- Qdrant MCP defaults to a multilingual local embedding model; upstream source pinned, sensitive content debug logging removed and filtering occurs before branch fusion. Remote Gemini is opt-in; no multi-tenant ACL claim.
- Added an environment generator, isolated Compose configuration/runtime smoke harness, AI-assisted maintenance label and bilingual index.
- Migration notes: existing volumes, legacy bind mounts and old Qdrant vector schemas need explicit migration; no automatic data copying or destructive operation.
