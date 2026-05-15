# PostgreSQL 16.1

PostgreSQL relational database with Adminer web UI for database management.

## Services

| Service | Image | Port |
|---|---|---|
| PostgreSQL | `postgres:16.1` | `5432` |
| Adminer | `adminer` | `8080` |

## Usage

```bash
docker compose up -d
```

Access Adminer at `http://localhost:8080`.
