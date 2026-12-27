# Docker Compose Templates

[English](README.md) | [繁體中文](README.hant.md)

![AI-assisted maintenance](https://img.shields.io/badge/AI--assisted-maintenance-blue) ![Scope: local development](https://img.shields.io/badge/scope-local%20development-green)

Reusable Docker Compose examples for local development and testing, including an AI knowledge-retrieval stack. Templates use generic names, scoped named volumes and loopback-only host ports. The AI label describes AI-assisted maintenance, not a security certification.

## Templates

| Template | Description | Primary image | Host ports |
|---|---|---|---|
| [awsdynamodb_local](./awsdynamodb_local/) | DynamoDB Local (persistent local database) | `amazon/dynamodb-local:3.1.0` + build | 8000 |
| [clickhouse_4.8](./clickhouse_4.8/) | ClickHouse 24.8 compatibility example | `clickhouse/clickhouse-server:24.8.14.39` | 8123, 9000 |
| [clickhouse_5.3](./clickhouse_5.3/) | ClickHouse 25.3 compatibility example | `clickhouse/clickhouse-server:25.3.14.14` | 8123, 9000 |
| [jaeger](./jaeger/) | Jaeger v2 in-memory tracing | `jaegertracing/jaeger:2.15.0` | 16686, 4317, 4318 |
| [kafka_7.7.0](./kafka_7.7.0/) | Kafka KRaft + Schema Registry + UI (7.7 compatibility) | `confluentinc/cp-kafka:7.7.13` | 9092, 8081, 8080 |
| [mysql_8.3](./mysql_8.3/) | MySQL 8.4 LTS (historical path retained) | `mysql:8.4.13` | 3306 |
| [nsq](./nsq/) | NSQ distributed messaging | `nsqio/nsq:v1.3.0` | 4150, 4151, 4160, 4161, 4171 |
| [postgres_16.1](./postgres_16.1/) | PostgreSQL 16 + Adminer | `postgres:16.16` | 5432, 18080 |
| [qdrant_mcp_hybrid](./qdrant_mcp_hybrid/) | AI / MCP / multilingual dense + sparse retrieval | `qdrant/qdrant:v1.20.4` + MCP build | 6333, 8800 |
| [redis_6](./redis_6/) | Redis 6.2 compatibility example | `redis:6.2.24-alpine` | 6379 |
| [redis_7.0.11](./redis_7.0.11/) | Redis 7.2 (historical path retained) | `redis:7.2.17-alpine` | 6379 |

## Quick start

Requires Docker Engine or a compatible local VM (including OrbStack), a recent `docker compose` CLI (v2 or v5), and OpenSSL for generating credentials. No cloud account is required for the default examples.

```sh
# From the root of a checkout containing scripts/init-env.sh
./scripts/init-env.sh postgres_16.1
cd postgres_16.1
docker compose up -d
docker compose ps
```

`init-env.sh` writes a private `.env` (mode `0600`) with random database passwords or a Kafka cluster ID where required. It never overwrites an existing `.env`. Templates without an environment file need no initialisation. To change a port or image, use the environment variable documented in that template. Exported shell variables take precedence over `.env`. Use `docker compose config -q` for validation to avoid printing credentials. Compose project names isolate containers and named volumes. Choose distinct host ports if running several examples together.

Stop services with `docker compose down`. It preserves named volume data. `docker compose down -v` removes the data and is only appropriate for disposable environments.

## AI / retrieval example

See [Qdrant + MCP Hybrid](qdrant_mcp_hybrid/README.md). The default multilingual model runs locally after the first public model download; remote Gemini is explicitly opt-in. The example demonstrates storing and retrieving synthetic documents using metadata filtering, not multi-tenant authorization.

## Validation

```sh
python3 scripts/smoke.py --config-only
python3 scripts/smoke.py --context orbstack
python3 scripts/smoke.py --context orbstack qdrant_mcp_hybrid
python3 scripts/smoke.py --context orbstack --control-center kafka_7.7.0
```

The smoke harness uses a temporary copy, a fresh project name, random loopback ports, generated credentials, and disposable volumes. It performs scoped runtime probes and tears down only its own project. It never attaches to a running user project. Image pulls and the MCP build may take several minutes. See [TESTING.md](TESTING.md) for the release verification scope. A passed smoke test is not a production security audit.

## Security and compatibility

- Published ports bind `127.0.0.1` by default. Keep these endpoints off untrusted networks. Redis, Qdrant, MCP, Jaeger, NSQ and the Kafka endpoints have no authentication by default. Adminer accepts database credentials and has no separate access gate. PostgreSQL creates `POSTGRES_USER` as a superuser, even when named `app`. Container-to-container traffic is still plaintext and trusted within the project.
- Do not commit `.env`, local dumps, exported memories, database data or model caches. Example passwords are generated locally; the application database account is not a production credential. Changing `.env` does not rotate credentials in existing persisted databases.
- Image tags can change even at a fixed patch version. Use digests for exact image identity. ClickHouse 24.8/25.3, Redis 6.2 and Confluent Platform 7.7 are compatibility examples. Check [support and licence notes](TESTING.md#upstream-notes) before use. Control Center is optional.
- The defaults are for local development, not production. No public port, TLS termination, multi-tenant access control, backups or HA guarantee is supplied. Model-dependent retrieval quality must be evaluated with representative documents.

## License

Original template material is dedicated under [CC0 1.0 Universal](LICENSE). Third-party images, models and source retain their own terms, including the [Apache-2.0 licence for the adapted MCP modules](qdrant_mcp_hybrid/patches/LICENSE).
