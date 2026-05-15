# AWS DynamoDB Local

Local development instance of Amazon DynamoDB using the official `amazon/dynamodb-local` image.

## Services

| Service | Image | Port |
|---|---|---|
| DynamoDB Local | `amazon/dynamodb-local` | `8000` |

## Usage

```bash
docker compose up -d
```

Data is persisted via the `dynamodb-local-data` named volume.
