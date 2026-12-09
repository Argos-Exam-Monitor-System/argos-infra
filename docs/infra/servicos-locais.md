# Desenvolvimento local

Use um diretório de trabalho com o clone de `argos-infra` e os clones dos componentes que pretende executar. Mantenha as versões compatíveis com os contratos da [fonte de verdade](../project/README.md). Os [repositórios de cada aplicação](../../README.md#arquitetura) documentam suas ferramentas e seus builds.

## Preparar e iniciar

1. Use Git, Docker Engine e Docker Compose 2.24.4 ou posterior. Confirme que as portas locais estão livres.
2. Na raiz do clone, execute `cp -n .env.example .env`. Configure `ARGOS_DEV_PASSWORD` e substitua as senhas e chaves de exemplo. Empregue credenciais distintas para serviços distintos e use os mesmos valores em cada cliente que depende deles. Deixe `SUAP_ENABLED=false` para testes com o realm local. O override de desenvolvimento carrega automaticamente com a base.
3. Execute os comandos a seguir.

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps -a
```

PostgreSQL, RabbitMQ, MinIO, Keycloak, Prometheus e Grafana devem ficar saudáveis. Os coletores sobem por padrão. Consulte as [credenciais, a rede do host e os destinos de scrape](observability.md#desenvolvimento). `rabbitmq-init` e `minio-init` devem terminar com código 0. Consulte a [tabela de serviços e portas](../../README.md#desenvolvimento).

## Conectar as aplicações

| Aplicação | Configuração local |
| --- | --- |
| Backend | Perfil `local`. Use `DB_HOST=127.0.0.1` e mapeie `DB_PORT`, `DB_NAME`, `DB_USERNAME` e `DB_PASSWORD` para `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER` e `POSTGRES_PASSWORD`. Use `http://localhost:8081/realms/argos-dev` como issuer padrão. [README](https://github.com/Argos-Exam-Monitor-System/argos-backend/blob/develop/README.md) |
| Dashboard | Abra `http://localhost:5173/login`. Configure `VITE_DATA_SOURCE=api` para consultar o Backend, pois o modo padrão usa demonstração. [README](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/blob/develop/README.md) |
| Cliente | No Windows, configure `ARGOS_API_BASE_URL=http://localhost:8080/api/v1` para uma API acessível nesse endereço. Em máquinas distintas, use os endereços autorizados da API e do emissor, respeitando o issuer OIDC e a exigência de HTTPS fora do loopback. [README](https://github.com/Argos-Exam-Monitor-System/argos-client/blob/develop/README.md) |
| Evidências | Use a URL do JWKS da API, as credenciais de Evidências para S3 e AMQP e um diretório de estado persistente para o journal SQLite. [README](https://github.com/Argos-Exam-Monitor-System/argos-evidence/blob/develop/README.md) |
| Relatórios | Use as credenciais de Relatórios, as chaves distintas de dados e reserva e os buckets configurados na infra. Para executar junto à API no host, o roteiro usa a porta 8083. [README](https://github.com/Argos-Exam-Monitor-System/argos-report/blob/develop/README.md) |

Processos no host usam as portas publicadas em loopback. Contêineres na rede `argos-local` usam os nomes DNS do Compose, como `postgres:5432`, `rabbitmq:5672` e `minio:9000`. Os nomes DNS do Docker só resolvem nas redes correspondentes. Se o Cliente Windows estiver em outra máquina, o loopback dele aponta para o próprio Windows.

## Realm de desenvolvimento

O Compose usa a imagem oficial Keycloak 26.8.2, fixada por digest. O Keycloak importa `keycloak/realms/argos-dev.json` na criação do realm. Os clients públicos usam Authorization Code com PKCE S256. O Dashboard exige a origem `localhost:5173`; preserve o mesmo host do emissor configurado no Backend. As contas fictícias abaixo compartilham o valor local de `ARGOS_DEV_PASSWORD` definido antes da primeira importação.

| Conta | Matrícula fictícia | Papéis |
| --- | --- | --- |
| `professor-a` | `90000001` | professor |
| `professor-b` | `90000002` | professor |
| `coordenador` | `90000003` | coordenador, professor |
| `participante-1` | `90000004` | participante |
| `participante-2` | `90000005` | participante |
| `participante-3` | `90000006` | participante |

O console em `http://localhost:8081/admin/` usa `KEYCLOAK_ADMIN` e `KEYCLOAK_ADMIN_PASSWORD`. O Keycloak mantém um realm existente ao reiniciar. Para ajustar senhas ou selecionar o tema `argos`, use o console autorizado. [Tema](tema-login-keycloak.md) · [Contrato de identidade](../project/contratos/identidade.md) · [Realms e validade de sessões](specs/029-realms-validade-tokens-producao.md)

Para provisionar a federação no realm habitual depois da subida, siga a [homologação da T33](../../tests/t33/HOMOLOGACAO.md).

## Saúde e diagnóstico

```bash
docker compose ps -a
docker compose logs --tail=100 keycloak rabbitmq-init minio-init
curl -fsS http://127.0.0.1:9000/minio/health/live
curl -fsS http://localhost:8081/realms/argos-dev/.well-known/openid-configuration
```

Ajuste as URLs se tiver mudado as portas no `.env`. Para Prometheus e Grafana, consulte o [procedimento de desenvolvimento](observability.md#desenvolvimento).

| Sintoma | Verificação |
| --- | --- |
| Porta ocupada | Ajuste a variável de porta e os endereços dos consumidores. Para Keycloak, mantenha o mesmo issuer em todos os componentes. |
| API devolve 401 | Compare issuer, realm e host do login, incluindo `localhost` versus `127.0.0.1`. |
| Job de provisionamento falhou | Consulte os logs e verifique credenciais, nomes dos buckets e compatibilidade do estado persistido. [Operação](operacao.md) |
| Falta o banco do Keycloak em um volume existente | Após conferir o `.env`, execute a inicialização idempotente abaixo. A inicialização automática do PostgreSQL ocorre apenas em um volume novo. |

```bash
docker compose up -d --force-recreate --wait postgres
docker compose exec -T postgres sh /docker-entrypoint-initdb.d/10-create-keycloak-database.sh
docker compose up -d keycloak
```

Encerre com `docker compose stop` para preservar contêineres e volumes, ou `docker compose down` para remover contêineres e rede e manter os volumes nomeados.

[Validação no CI](specs/016-validacao-compose-ci.md#14-procedimentos-atuais) · [T33 e federação SUAP](../../tests/t33/README.md)
