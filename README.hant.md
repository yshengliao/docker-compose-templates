# Docker Compose 模板

[English](README.md) | [繁體中文](README.hant.md)

![AI-assisted maintenance](https://img.shields.io/badge/AI--assisted-maintenance-blue) ![Scope: local development](https://img.shields.io/badge/scope-local%20development-green)

供本機開發與測試使用的通用 Compose 模板，包含 AI 知識檢索服務。採用通用服務名稱、專案隔離的 named volume、僅綁定 loopback 的 Host port。AI 標籤代表 AI 輔助維護，不代表資安認證。

## 模板索引

| 模板 | 說明 | 主要 image | Host port |
|---|---|---|---|
| [awsdynamodb_local](./awsdynamodb_local/) | DynamoDB Local（持久化） | `amazon/dynamodb-local:3.1.0` + build | 8000 |
| [clickhouse_4.8](./clickhouse_4.8/) | ClickHouse 24.8 相容性範例 | `clickhouse/clickhouse-server:24.8.14.39` | 8123, 9000 |
| [clickhouse_5.3](./clickhouse_5.3/) | ClickHouse 25.3 相容性範例 | `clickhouse/clickhouse-server:25.3.14.14` | 8123, 9000 |
| [jaeger](./jaeger/) | Jaeger v2 記憶體追蹤 | `jaegertracing/jaeger:2.15.0` | 16686, 4317, 4318 |
| [kafka_7.7.0](./kafka_7.7.0/) | Kafka KRaft、Schema Registry 與 UI（7.7 相容性範例） | `confluentinc/cp-kafka:7.7.13` | 9092, 8081, 8080 |
| [mysql_8.3](./mysql_8.3/) | MySQL 8.4 LTS（保留舊路徑） | `mysql:8.4.13` | 3306 |
| [nsq](./nsq/) | NSQ 分散式訊息佇列 | `nsqio/nsq:v1.3.0` | 4150, 4151, 4160, 4161, 4171 |
| [postgres_16.1](./postgres_16.1/) | PostgreSQL 16 與 Adminer | `postgres:16.16` | 5432, 18080 |
| [qdrant_mcp_hybrid](./qdrant_mcp_hybrid/) | AI／MCP／多語系 Dense + Sparse 檢索 | `qdrant/qdrant:v1.20.4` + MCP build | 6333, 8800 |
| [redis_6](./redis_6/) | Redis 6.2 相容性範例 | `redis:6.2.24-alpine` | 6379 |
| [redis_7.0.11](./redis_7.0.11/) | Redis 7.2（保留舊路徑） | `redis:7.2.17-alpine` | 6379 |

## 快速開始

需 Docker 或相容的本機 VM（例如 OrbStack）、近期的 `docker compose` CLI（v2 或 v5），以及產生憑證時使用的 OpenSSL。預設範例不需雲端帳號。

```sh
# 請在含有 scripts/init-env.sh 的專案根目錄執行
./scripts/init-env.sh postgres_16.1
cd postgres_16.1
docker compose up -d
docker compose ps
```

`init-env.sh` 依模板需求建立權限為 `0600` 的 `.env`，隨機產生資料庫密碼或 Kafka cluster ID，不覆寫既有 `.env`。未提供環境檔的模板不需初始化。若要同時執行數組模板，請使用不同 Compose project 名稱和 Host port。各模板 README 列出可調整項目。Shell 匯出的變數優先於 `.env`，請用 `docker compose config -q` 檢查設定，避免印出憑證。

使用 `docker compose down` 停止服務，named volume 資料仍會保留。`docker compose down -v` 會移除資料，只適用於可捨棄的測試環境。

## AI 知識檢索

參考 [Qdrant + MCP Hybrid](qdrant_mcp_hybrid/README.md)。預設使用本機多語系 Embedding，第一次需下載公開模型；遠端 Gemini 必須自行選擇與設定。範例展示通用資料、metadata 篩選及 Hybrid Search，不提供多租戶權限隔離。

## 測試

```sh
python3 scripts/smoke.py --config-only
python3 scripts/smoke.py --context orbstack
python3 scripts/smoke.py --context orbstack qdrant_mcp_hybrid
python3 scripts/smoke.py --context orbstack --control-center kafka_7.7.0
```

測試工具使用暫存複本、獨立 project、隨機 loopback port、自動產生的測試憑證與可捨棄的 volume。只清除自己建立的測試資源，不接觸其他正在運作的 project。首次下載 image 或建置 MCP 可能需要數分鐘。版本驗證範圍見 [TESTING.md](TESTING.md)。

## 安全與相容性

- 所有 Host port 預設綁定 `127.0.0.1`。請勿對外開放，容器間預設仍以明文傳輸。Redis、Qdrant、MCP、Jaeger、NSQ 和 Kafka 相關服務預設都未啟用身分驗證。Adminer 使用資料庫帳密登入，沒有額外的存取限制。PostgreSQL 初始化時即使將 `POSTGRES_USER` 命名為 `app`，仍會建立超級使用者。
- `.env`、本機備份、資料庫檔、匯出的知識與模型快取不得提交。既有 volume 的資料庫密碼不會因修改 `.env` 自動輪換。
- 即使指定 patch 版本，image tag 仍可能變動。需重現同一份 image 時，請固定 digest。ClickHouse 24.8／25.3、Redis 6.2 和 Confluent Platform 7.7 僅供相容性測試，使用前請查閱[支援期限與授權](TESTING.md#upstream-notes)。Control Center 為選配。
- 僅供本機開發。未包含正式環境的 TLS、多租戶權限、備援及備份保證。中文檢索效果必須用實際語料驗證。

## 授權

CC0 1.0 Universal，見 [LICENSE](LICENSE)。第三方 image、模型及上游程式碼適用各自授權，改寫的 MCP 模組見 [Apache-2.0 授權](qdrant_mcp_hybrid/patches/LICENSE)。
