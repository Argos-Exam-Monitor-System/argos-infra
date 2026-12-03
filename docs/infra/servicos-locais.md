# Infraestrutura local

Documento interno da infraestrutura. A visão do sistema inteiro (componentes, comunicação e produção) está em [docs/project/arquitetura](../project/arquitetura/README.md).

Conteúdo trazido de `docs/reference/architecture.md`, que saiu na unificação da documentação em 03/12/2026.

## Serviços do Compose local

| Serviço | Imagem/build | Porta interna; variável de porta no host | Persistência/saúde |
| --- | --- | --- | --- |
| PostgreSQL | `postgres:16.6-alpine` | 5432; `POSTGRES_PORT` | `postgres_data`; `pg_isready` |
| RabbitMQ | `rabbitmq:3.13.7-management-alpine` | 5672/15672; `RABBITMQ_PORT`, `RABBITMQ_MANAGEMENT_PORT` | `rabbitmq_data`; diagnostics ping |
| MinIO | build local release `RELEASE.2025-09-06T17-38-46Z` | 9000/9001; `MINIO_API_PORT`, `MINIO_CONSOLE_PORT` | `minio_data`; HTTP live |
| minio-init | build mc `RELEASE.2024-10-29T15-34-59Z` | sem porta | job aguarda MinIO saudável; cria bucket privado |
| Keycloak | `quay.io/keycloak/keycloak:26.0.7` | 8080; `KEYCLOAK_PORT` | `keycloak_data`; HTTP readiness na 9000; aguarda PostgreSQL |

Todas as portas publicadas são vinculadas a `127.0.0.1`. A rede Compose é `argos-local`. O script de inicialização cria banco e usuário separados para Keycloak no PostgreSQL; é executado automaticamente apenas na inicialização de um diretório novo. Variáveis e padrões locais estão em `.env.example` e README. O Keycloak usa `start-dev`: não é configuração de produção. API, dashboard, cliente, serviços de evidências e relatórios, federação SUAP e realm versionado não estão no Compose atual. Uma spec deve detalhar protocolos, fronteiras e configuração aplicáveis sem presumir implementação.
