# DynamoDB Local (persistent local database)

Local development only. Default image: `amazon/dynamodb-local:3.1.0`. Published host ports: 8000 (loopback only).

## Start

From the repository root:

```sh
cd awsdynamodb_local
docker compose up -d
docker compose ps
```

The shared database persists in a project-scoped volume. The default command disables [DynamoDB Local telemetry](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DynamoDBLocal.UsageNotes.html). A small derived image prepares the volume mount point for the upstream non-root UID 1000. Use dummy local SDK credentials and `http://127.0.0.1:8000` as the endpoint; never send this test to AWS DynamoDB.

## Configuration

Environment overrides: `DYNAMODB_IMAGE`, `DYNAMODB_PORT`. See the Compose file for defaults. No credentials are generated for this template. Build for local use and review the [DynamoDB Local licence](https://aws.amazon.com/dynamodb/dynamodblocallicense/) before use. Do not redistribute the built image.

Stop with `docker compose down`. Use `docker compose down -v` only to discard test data. Templates are not hardened production deployments.
