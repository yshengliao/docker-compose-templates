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

## License

CC0 1.0 Universal — see [LICENSE](./LICENSE).

## Disclaimer

These templates are for personal development use. Evaluate their suitability for your own needs, especially in production environments.
