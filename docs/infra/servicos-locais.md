# Infraestrutura local

Documento interno da infraestrutura. A visão do sistema inteiro (componentes, comunicação e produção) está em [docs/project/arquitetura](../project/arquitetura/README.md).

Conteúdo trazido de `docs/reference/architecture.md`, que saiu na unificação da documentação em 03/12/2026.

## Serviços do Compose local

| Serviço | Imagem/build | Porta interna; variável de porta no host | Persistência/saúde |
| --- | --- | --- | --- |
| PostgreSQL | `postgres:16.6-alpine` | 5432; `POSTGRES_PORT` | `postgres_data`; `pg_isready` |
| RabbitMQ | `rabbitmq:3.13.7-management-alpine` | 5672/15672/15692; `RABBITMQ_PORT`, `RABBITMQ_MANAGEMENT_PORT`, métricas em 15692 | `rabbitmq_data`; diagnostics ping |
| MinIO | build local release `RELEASE.2025-09-06T17-38-46Z` | 9000/9001; `MINIO_API_PORT`, `MINIO_CONSOLE_PORT` | `minio_data`; HTTP live |
| minio-init | build mc `RELEASE.2024-10-29T15-34-59Z` | sem porta | job aguarda MinIO saudável; cria bucket privado |
| Keycloak | `quay.io/keycloak/keycloak:26.8.2` fixada por digest | 8080; `KEYCLOAK_PORT` | `keycloak_data`; HTTP readiness na 9000; aguarda PostgreSQL |
| Prometheus | `prom/prometheus:v3.5.5` | Loopback do host, `PROMETHEUS_PORT` (9090) | `prometheus_data`; `/-/ready` |
| Grafana | `grafana/grafana:12.4.16` | Loopback do host, `GRAFANA_PORT` (3000) | `grafana_data`; `/api/health` |

Prometheus e Grafana iniciam no comando padrão. Consulte os destinos de scrape, as credenciais e o acesso pelo domínio no [guia de observabilidade](observability.md).

O Compose é dividido conforme a decisão `INF-I8`: `compose.yaml` traz a base comum, sem portas, e `compose.override.yaml` traz o desenvolvimento local, carregado automaticamente; a produção fica em `compose.prod.yaml` (issue #12). Todas as portas publicadas em desenvolvimento são vinculadas a `127.0.0.1`. A rede Compose de desenvolvimento é `argos-local`. O script de inicialização cria banco e usuário separados para Keycloak no PostgreSQL; é executado automaticamente apenas na inicialização de um diretório novo. Variáveis e padrões locais estão em `.env.example` e README. O Keycloak usa `start-dev` e importa o realm de `keycloak/realms/argos-dev.json`. Para aplicar a [federação SUAP da T33 no realm habitual](../../tests/t33/HOMOLOGACAO.md), use a ferramenta de provisionamento após a subida do Compose. API, dashboard, cliente, serviços de evidências e relatórios são executados separadamente no desenvolvimento.
