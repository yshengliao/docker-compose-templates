# NSQ

NSQ real-time distributed messaging platform with lookup daemon, message daemon, and admin UI.

## Services

| Service | Image | Key Ports |
|---|---|---|
| nsqlookupd | `nsqio/nsq` | `4160` (TCP), `4161` (HTTP) |
| nsqd | `nsqio/nsq` | `4150` (TCP), `4151` (HTTP) |
| nsqadmin | `nsqio/nsq` | `4171` (Web UI) |

## Usage

```bash
docker compose up -d
```

Access the admin UI at `http://localhost:4171`.
