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

## 安全須知

這些模板以**本地開發**的便利性為優先。在本機以外的任何環境使用前，請先確認以下事項：

- **Port 綁定**：多數服務的 port 都發佈在所有網路介面（`0.0.0.0`）。如需限制存取，請改綁 `127.0.0.1:PORT:PORT` 或以防火牆控管。
- **範例密碼**：如 MySQL 的 `example`/`password`、PostgreSQL 的 `example`、ClickHouse 的 `*1234`（以及 default 使用者的空密碼）都只是佔位值，任何非本地用途前務必更換。
- **預設無認證的服務**：Redis、Qdrant REST API、ClickHouse `default` 使用者（且以 `::/0` 開放任意 IP）、NSQ、Kafka UI / Control Center、Adminer、Jaeger UI、DynamoDB Local（`awsdynamodb_local`，接受任意憑證）皆無認證，切勿暴露於不受信任的網路。
- **`latest` / 未指定 tag 的 image**：qdrant、jaeger、kafka-ui、adminer 使用 `latest`；nsq（`nsqio/nsq`）與 awsdynamodb_local（`amazon/dynamodb-local`）未指定 tag，同樣會解析為 `latest`。正式部署請固定版本以確保可重現。
- **無 TLS**：流量為明文，遠端存取請在前方加反向代理 / TLS 終結。

[`qdrant_mcp_hybrid`](./qdrant_mcp_hybrid/) 模板另有該模板專屬的安全注意事項。

## 授權

CC0 1.0 Universal — 詳見 [LICENSE](./LICENSE)。

## 免責聲明

這些模板為個人開發用途，請自行評估是否適合你的環境，特別是生產環境。
