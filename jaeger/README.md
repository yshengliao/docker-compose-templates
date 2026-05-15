# Jaeger

All-in-one Jaeger distributed tracing platform using `jaegertracing/all-in-one:latest`. Includes agent, collector, query service, and UI.

## Services

| Service | Image | Key Ports |
|---|---|---|
| Jaeger All-in-One | `jaegertracing/all-in-one:latest` | `16686` (UI), `4317` (OTLP gRPC), `4318` (OTLP HTTP) |

## Usage

```bash
docker compose up -d
```

Access the UI at `http://localhost:16686`.

Supports OpenTelemetry (OTLP) and Zipkin-compatible trace ingestion.
