# ARGOS local infrastructure

This repository provides the reproducible local services used by ARGOS: PostgreSQL, RabbitMQ,
MinIO, and Keycloak. They communicate over the internal `argos-local` Docker network; their
development ports are bound only to `127.0.0.1`.

## Prerequisites

- Docker Engine with Docker Compose v2 or newer.
- A free local port for each service listed below.
- An ARGOS backend checkout to use PostgreSQL from Spring Boot.

## Configure and start

From this repository's root, create the local configuration and replace every example password
with credentials that are only used on your development machine:

```bash
cp .env.example .env
docker compose config
docker compose up -d
docker compose ps
docker compose logs
```

`docker compose config` resolves the variables and checks the Compose file before containers are
started. The `minio-init` container is expected to finish successfully after it creates or confirms
the evidence bucket. The four long-running services should report `healthy` in `docker compose ps`.

## Local endpoints

| Service | Address | Notes |
| --- | --- | --- |
| PostgreSQL | `127.0.0.1:${POSTGRES_PORT}` | Application database `${POSTGRES_DB}`. |
| RabbitMQ AMQP | `amqp://127.0.0.1:${RABBITMQ_PORT}` | Uses the configured RabbitMQ credentials. |
| RabbitMQ Management | `http://127.0.0.1:${RABBITMQ_MANAGEMENT_PORT}` | Administrative console. |
| MinIO S3 API | `http://127.0.0.1:${MINIO_API_PORT}` | S3-compatible storage endpoint. |
| MinIO Console | `http://127.0.0.1:${MINIO_CONSOLE_PORT}` | Administrative console. |
| Keycloak | `http://127.0.0.1:${KEYCLOAK_PORT}` | Administrative console at `/admin/`. |

The addresses above use the values in `.env`; the defaults are `5432`, `5672`, `15672`, `9000`,
`9001`, and `8081` respectively. Keycloak uses its own `${KEYCLOAK_DB_NAME}` database on the
shared PostgreSQL instance, so it is logically separate from `${POSTGRES_DB}`.

## Evidence bucket

The MinIO server and temporary client are built from pinned official source releases in `minio/`.
This avoids relying on the withdrawn public MinIO images while retaining a reproducible build.
`minio-init` waits for a healthy server, creates `${MINIO_EVIDENCE_BUCKET}` with
`mc mb --ignore-existing`, and explicitly sets its anonymous policy to `private`. The operation is
idempotent: restarts retain the bucket and its contents, without granting public access.

## Verify health and persistence

```bash
docker compose ps
docker compose logs postgres rabbitmq minio minio-init keycloak
docker compose exec postgres pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"
curl --fail http://127.0.0.1:9000/minio/health/live
curl --fail --location http://127.0.0.1:8081/admin/
docker compose stop
docker compose start
docker compose ps
```

For non-default ports, replace `9000` and `8081` with `MINIO_API_PORT` and `KEYCLOAK_PORT` from
your `.env`. `docker compose ps` reports the container healthchecks, including Keycloak's internal
management health endpoint. `docker compose start` restarts the existing containers and named
volumes; it does not delete persisted PostgreSQL, RabbitMQ, MinIO, or Keycloak data.

## Stop or reset

```bash
docker compose stop
docker compose start
docker compose down
```

`docker compose down` removes containers and the network but keeps named volumes. Do not append
`--volumes` unless you intentionally want to remove all local service data. The `.env` file is
ignored by Git, while `.env.example` remains versioned as the required configuration template.
