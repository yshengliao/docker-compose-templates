# Confluent Kafka 7.7.0

Confluent Platform Kafka stack (KRaft mode, no ZooKeeper) with Schema Registry, Control Center, and Kafka UI.

## Services

| Service | Image | Port |
|---|---|---|
| Kafka Broker | `confluentinc/cp-kafka:7.7.0` | `9092` |
| Control Center | `confluentinc/cp-enterprise-control-center:7.7.0` | `9021` |
| Schema Registry | `confluentinc/cp-schema-registry:7.7.0` | `8081` |
| Kafka UI | `provectuslabs/kafka-ui:latest` | `8080` |

## Usage

```bash
docker compose up -d
```

Access Kafka UI at `http://localhost:8080` or Control Center at `http://localhost:9021`.
