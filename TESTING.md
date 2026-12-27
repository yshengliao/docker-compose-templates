# v0.1.2 local verification

Tested on 2026-12-27 with OrbStack on Apple Silicon, linux/arm64 containers, Docker client and Engine 29.10.2, Compose v5.8.1, host Python 3.9.6, LibreSSL 3.3.6 and Gitleaks 8.30.1. The starting point was v0.1.1 (`a035100`). No live database, cloud account or remote embedding provider was used.

## Results

All 11 templates passed configuration and runtime checks. A separate run enabled the optional Kafka profile. Each run used an isolated project, temporary credentials, randomly selected loopback ports and synthetic data.

| Template | Behaviour observed | Result |
|---|---|---|
| awsdynamodb_local | Signed local `ListTables` with dummy credentials, shared database path and telemetry disabled | Pass |
| clickhouse_4.8 / clickhouse_5.3 | Authenticated `SELECT 1` on 24.8.14.39 and 25.3.14.14 | Both passed |
| jaeger | Submitted an OTLP/HTTP span and retrieved the trace by ID | Pass |
| kafka_7.7.0 | Checked advertised host and port, created a topic, produced and consumed a message, queried Schema Registry and reached Kafka UI | Pass |
| kafka_7.7.0 with control-center | Same probes plus HTTP `/health` on Control Center | Pass |
| mysql_8.3 | Authenticated `SELECT 1` as the generated application user | Pass |
| nsq | Published a message over HTTP, checked its topic count and reached the dashboard | Pass |
| postgres_16.1 | Authenticated `SELECT 1` and reached the Adminer login page | Pass |
| qdrant_mcp_hybrid | Queried collections, initialised MCP, listed tools, stored two multilingual records and retrieved both. Filtering by source returned only the matching record | Pass |
| redis_6 / redis_7.0.11 | Wrote and read a key on 6.2.24 and 7.2.17 | Both passed |

A separate render without project or port overrides confirmed 11 distinct default project names, project-scoped volumes, loopback bindings and no default Control Center. The MCP default was FastEmbed with no Gemini key. The generated database passwords were distinct, the Kafka ID had 22 URL-safe characters and each generated `.env` had mode `0600`. Running initialisation twice preserved the contents and inode. DynamoDB Local accepts dummy SDK credentials. No real cloud credentials are required.

## How to repeat

Run from the checkout root with a local Docker context. The first build and model download need network access. The synthetic environment overrides below exercise the smoke harness's isolation.

```sh
export TMPDIR="$PWD"
COMPOSE_ENV_FILES=/nonexistent/synthetic.env COMPOSE_DISABLE_ENV_FILE=1 \
  COMPOSE_PROJECT_NAME=synthetic COMPOSE_PROFILES=control-center \
  EMBEDDING_PROVIDER=synthetic MYSQL_PORT=1 \
  python3 scripts/smoke.py --context orbstack --config-only
python3 scripts/smoke.py --context orbstack
python3 scripts/smoke.py --context orbstack --control-center kafka_7.7.0
sh -n scripts/init-env.sh
gitleaks dir . --redact --no-banner
git diff --cached --check
```

Python sources also compiled in memory. Checks with synthetic inputs confirmed that unknown template paths and optimised Python were rejected and a failed subprocess did not print its output. An interrupted startup initially masked the interrupt with an uninitialised result message. After initialising it, simulated interrupts propagated after both successful and failed cleanup. A targeted repeat of `python3 scripts/smoke.py --context orbstack redis_6` passed after the fix. Gitleaks reported zero findings in the working tree. The scan excluded Git history. A clean scan cannot establish the absence of all secrets.

## Reproduction and cleanup notes

- `COMPOSE_ENV_FILES` originally allowed a synthetic override to reach the rendered MCP environment. The harness now ignores inherited Compose settings and template variables. It only copies build inputs, and reports the failing phase without dumping command output or container logs. Use `docker compose config -q` to validate a local configuration privately.
- `docker buildx imagetools inspect` confirmed the three new patch tags matched the previously tested series digests and advertised linux/arm64 and linux/amd64. Only arm64 ran. The MCP image used Python 3.12.16, MCP server 0.9.0 and the exact [runtime requirements](qdrant_mcp_hybrid/requirements.txt). An offline comparison with installed metadata matched all 94 pins and `pip check` passed. Image tags, package archives, build tools, OS packages and public model downloads can still change.
- The sandbox initially blocked loopback port allocation. The configuration and runtime runs above passed with local Docker and loopback access. No service probe failed. During a separate version check a shell cleanup loop temporarily removed the local ClickHouse 25.3 tag. It was restored and verified against the original digest `sha256:b627d7a9bc0e0c1bac26cdbe9d2fc6316faa29c5d8a174f28f5abd57d0fa6ba2`.
- Container, network and volume inventories matched before and after the runtime suite. Final checks found no `compose-smoke-` containers, networks, volumes or image tags. Public images and build caches may remain. No pruning was used.

## Upstream notes

These references concern the named components. Bundled software and models have their own terms.

| Components | Compatibility and terms |
|---|---|
| DynamoDB Local | [3.1.0 release history](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DynamoDBLocalHistory.html), [telemetry switch](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DynamoDBLocal.UsageNotes.html) and [AWS licence](https://aws.amazon.com/dynamodb/dynamodblocallicense/). Build locally and do not redistribute the image. |
| ClickHouse | [Apache-2.0](https://github.com/ClickHouse/ClickHouse/blob/master/LICENSE). Both examples are past the [usual LTS window](https://clickhouse.com/docs/resources/support-center/knowledge-base/setup-installation/production). |
| Jaeger / NSQ | [Jaeger 2.15](https://www.jaegertracing.io/docs/2.15/getting-started/) uses [Apache-2.0](https://github.com/jaegertracing/jaeger). [NSQ 1.3.0](https://nsq.io/components/nsqd.html) uses [MIT](https://github.com/nsqio/nsq). |
| Kafka | [Confluent 7.7.13](https://docs.confluent.io/platform/7.7/release-notes/changelog.html) tracks Kafka 3.7. [Community and standard support](https://docs.confluent.io/platform/current/installation/versions-interoperability.html) ended on 26 July 2026. See [component licences](https://docs.confluent.io/platform/current/installation/docker/image-reference.html) for the broker and Schema Registry, [Control Center terms](https://docs.confluent.io/platform/current/installation/license.html) and [Kafka UI](https://github.com/provectus/kafka-ui) (Apache-2.0). |
| MySQL / PostgreSQL | [MySQL 8.4](https://dev.mysql.com/doc/relnotes/mysql/8.4/en/) [Community Edition](https://www.mysql.com/products/community/) uses the GPL. [PostgreSQL 16](https://www.postgresql.org/support/versioning/) uses the [PostgreSQL Licence](https://www.postgresql.org/about/licence/). [Adminer](https://www.adminer.org/) offers Apache or GPL 2 terms. |
| Qdrant / MCP | [Qdrant](https://github.com/qdrant/qdrant), the [MCP server](https://github.com/qdrant/mcp-server-qdrant) and the [dense](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) and [BM25](https://huggingface.co/Qdrant/bm25) model cards specify Apache-2.0. FastEmbed's [BM25 implementation](https://github.com/qdrant/fastembed/blob/main/fastembed/sparse/bm25.py) weights queries differently from documents. |
| Redis | [Redis through 7.2 uses BSD-3-Clause](https://redis.io/legal/licenses/). [Upstream support](https://github.com/redis/redis/blob/unstable/SECURITY.md) excludes 6.2. |

## Not covered

No runtime tests on amd64, Windows, other Linux hosts or Compose v2. No paid API, Gemini, existing-volume migration, restore, load, recovery, production authentication or TLS testing. The UI probes cover HTTP availability only. The retrieval check exercises filtering on synthetic records. It does not assess access control or ranking quality. Review [Docker's localhost publishing caveat for Engine versions before 28](https://docs.docker.com/engine/network/port-publishing/) before using older installations.
