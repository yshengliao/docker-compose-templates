# Kafka KRaft + Schema Registry + UI

Local development only. Default image: `confluentinc/cp-kafka:7.7.13`. Published host ports: 9092, 8081, 8080 (loopback only).

## Start

From the repository root:

```sh
./scripts/init-env.sh kafka_7.7.0
cd kafka_7.7.0
docker compose up -d
docker compose ps
```

Single-node KRaft with `confluentinc/cp-schema-registry:7.7.13` and `provectuslabs/kafka-ui:v0.7.2`. This is a [7.7 compatibility example](../TESTING.md#upstream-notes). Host clients use localhost:9092; other containers in the project use kafka-broker:29092. Schema Registry is on 8081, UI at http://127.0.0.1:8080. The controller port is internal. Optional `confluentinc/cp-enterprise-control-center:7.7.13` on loopback port 9021: `docker compose --profile control-center up -d` (licence terms/trial restrictions apply; not required for the default example). Do not replace the generated cluster ID for an existing volume.

## Configuration

Environment overrides: `KAFKA_IMAGE`, `KAFKA_CLUSTER_ID`, `KAFKA_PORT`, `KAFKA_ADVERTISED_HOST`, `SCHEMA_REGISTRY_IMAGE`, `SCHEMA_REGISTRY_PORT`, `KAFKA_UI_IMAGE`, `KAFKA_UI_PORT`, `CONTROL_CENTER_IMAGE`, `CONTROL_CENTER_PORT`. See the Compose file for defaults. The cluster ID identifies the cluster. Listeners use plaintext without authentication.

Stop with `docker compose down` or `docker compose --profile control-center down` if you enabled Control Center. Use `docker compose down -v` only to discard test data. Templates are not hardened production deployments.
