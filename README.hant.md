# Docker Compose 模板

[English](README.md) | [繁體中文](README.hant.md)

---

可直接使用的 Docker Compose 模板集，用於本地開發環境快速啟動。

## 模板索引

| 模板 | 說明 | 主要 Image |
|---|---|---|
| [awsdynamodb_local](./awsdynamodb_local/) | AWS DynamoDB Local | `amazon/dynamodb-local` |
| [clickhouse_4.8](./clickhouse_4.8/) | ClickHouse OLAP 資料庫 | `clickhouse/clickhouse-server:24.8` |
| [clickhouse_5.3](./clickhouse_5.3/) | ClickHouse OLAP 資料庫 (LTS) | `clickhouse/clickhouse-server:25.3` |
| [jaeger](./jaeger/) | Jaeger 分散式追蹤 | `jaegertracing/all-in-one:latest` |
| [kafka_7.7.0](./kafka_7.7.0/) | Confluent Kafka + Schema Registry + UI | `confluentinc/cp-kafka:7.7.0` |
| [mysql_8.3](./mysql_8.3/) | MySQL 關聯式資料庫 | `mysql:8.3` |
| [nsq](./nsq/) | NSQ 分散式訊息佇列 | `nsqio/nsq` |
| [postgres_16.1](./postgres_16.1/) | PostgreSQL + Adminer | `postgres:16.1` |
| [qdrant_mcp_hybrid](./qdrant_mcp_hybrid/) | Qdrant + MCP Server（Hybrid Search） | `qdrant/qdrant` + 自建 image |
| [redis_6](./redis_6/) | Redis 記憶體資料庫 | `redis:6-alpine` |
| [redis_7.0.11](./redis_7.0.11/) | Redis 記憶體資料庫 | `redis:7.0.11-alpine` |

## 快速開始

```bash
git clone https://github.com/yshengliao/docker-compose-templates.git
cd docker-compose-templates/<template-directory>
docker compose up -d
```

## Docker Compose 版本說明

新版 Docker Compose 已不需要 `docker-compose.yml` 中的 `version` 欄位，所有模板皆已移除。

## 授權

CC0 1.0 Universal — 詳見 [LICENSE](./LICENSE)。

## 免責聲明

這些模板為個人開發用途，請自行評估是否適合你的環境，特別是生產環境。
