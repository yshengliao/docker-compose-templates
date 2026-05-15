# ClickHouse 25.3

ClickHouse OLAP database using the `clickhouse/clickhouse-server:25.3` LTS image, with custom server and user configuration.

## Services

| Service | Image | Ports |
|---|---|---|
| ClickHouse Server | `clickhouse/clickhouse-server:25.3` | `8123` (HTTP), `9000` (Native) |

## Usage

```bash
docker compose up -d
```

Custom configuration files are mounted from `clickhouse-server/`.
