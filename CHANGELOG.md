# Changelog

## v0.1.1

- Sanitised defaults: generic service and collection names, generated local database credentials, project-scoped named volumes, loopback-only published ports.
- Replaced copied ClickHouse account/server configuration with the official image's environment-based initialisation; retained legacy template paths.
- Refreshed MySQL 8.4 LTS, PostgreSQL 16 maintenance, Redis 7.2, Jaeger v2, Confluent patch releases, DynamoDB Local, NSQ, and Qdrant/MCP examples. ClickHouse/Redis 6 compatibility tags remain opt-in legacy examples; image overrides are documented.
- Kafka uses separate internal/external listeners, generated cluster ID and official image startup. Control Center moved to an optional profile.
- Qdrant MCP defaults to a multilingual local embedding model; upstream source pinned, sensitive content debug logging removed and filtering occurs before branch fusion. Remote Gemini is opt-in; no multi-tenant ACL claim.
- Added an environment generator, isolated Compose configuration/runtime smoke harness, AI-assisted maintenance label and bilingual index.
- Migration notes: existing volumes, legacy bind mounts and old Qdrant vector schemas need explicit migration; no automatic data copying or destructive operation.
