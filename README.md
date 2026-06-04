# Docker Compose Templates

[English](README.md) | [繁體中文](README.hant.md)

---

A collection of ready-to-use Docker Compose templates for local development.

## Templates

| Template | Description | Key Image(s) |
|---|---|---|
| [awsdynamodb_local](./awsdynamodb_local/) | AWS DynamoDB Local | `amazon/dynamodb-local` |
| [clickhouse_4.8](./clickhouse_4.8/) | ClickHouse OLAP database | `clickhouse/clickhouse-server:24.8` |
| [clickhouse_5.3](./clickhouse_5.3/) | ClickHouse OLAP database (LTS) | `clickhouse/clickhouse-server:25.3` |
| [jaeger](./jaeger/) | Jaeger distributed tracing | `jaegertracing/all-in-one:latest` |
| [kafka_7.7.0](./kafka_7.7.0/) | Confluent Kafka + Schema Registry + UI | `confluentinc/cp-kafka:7.7.0` |
| [mysql_8.3](./mysql_8.3/) | MySQL relational database | `mysql:8.3` |
| [nsq](./nsq/) | NSQ distributed messaging | `nsqio/nsq` |
| [postgres_16.1](./postgres_16.1/) | PostgreSQL + Adminer | `postgres:16.1` |
| [qdrant_mcp_hybrid](./qdrant_mcp_hybrid/) | Qdrant + MCP Server (Hybrid Search) | `qdrant/qdrant` + custom build |
| [redis_6](./redis_6/) | Redis in-memory store | `redis:6-alpine` |
| [redis_7.0.11](./redis_7.0.11/) | Redis in-memory store | `redis:7.0.11-alpine` |

## Quick Start

```bash
git clone https://github.com/yshengliao/docker-compose-templates.git
cd docker-compose-templates/<template-directory>
docker compose up -d
```

## Docker Compose Version Notice

The `version` attribute in `docker-compose.yml` is no longer required in modern Docker Compose and has been removed from all templates.

## Security Notes

These templates favor convenience for **local development**. Review the following before using them anywhere beyond your local machine:

- **Port binding**: Most services publish their ports on all interfaces (`0.0.0.0`). To restrict access, bind to `127.0.0.1:PORT:PORT` or use a firewall.
- **Example passwords**: Values such as MySQL `example`/`password`, PostgreSQL `example`, and ClickHouse `*1234` (plus the empty default-user password) are placeholders — change them before any non-local use.
- **Services without authentication by default**: Redis, the Qdrant REST API, the ClickHouse `default` user (which also allows any IP via `::/0`), NSQ, Kafka UI / Control Center, Adminer, the Jaeger UI, and DynamoDB Local (`awsdynamodb_local`, which accepts any credentials) ship with no auth. Do not expose them to untrusted networks.
- **`latest` / untagged images**: qdrant, jaeger, kafka-ui, and adminer use `latest`; nsq (`nsqio/nsq`) and awsdynamodb_local (`amazon/dynamodb-local`) are untagged, which also resolves to `latest`. Pin a specific version for reproducible deployments.
- **No TLS**: Traffic is plaintext. Put a reverse proxy / TLS termination in front for any remote access.

The [`qdrant_mcp_hybrid`](./qdrant_mcp_hybrid/) template includes additional, template-specific security notes.

## License

CC0 1.0 Universal — see [LICENSE](./LICENSE).

## Disclaimer

These templates are for personal development use. Evaluate their suitability for your own needs, especially in production environments.
