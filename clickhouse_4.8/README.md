# ClickHouse 24.8

ClickHouse OLAP database using the `clickhouse/clickhouse-server:24.8` image, with custom server and user configuration.

## Services

| Service | Image | Ports |
|---|---|---|
| ClickHouse Server | `clickhouse/clickhouse-server:24.8` | `8123` (HTTP), `9000` (Native) |

## Usage

```bash
docker compose up -d
```

Custom configuration files are mounted from `clickhouse-server/`.
