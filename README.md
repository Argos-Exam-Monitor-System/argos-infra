# Infraestrutura local do ARGOS

Este repositório fornece os serviços locais e reproduzíveis usados pelo ARGOS: PostgreSQL,
RabbitMQ, MinIO e Keycloak. Eles se comunicam pela rede Docker interna `argos-local` e todas as
portas de desenvolvimento são vinculadas somente a `127.0.0.1`.

Os quatro serviços permanentes são PostgreSQL, RabbitMQ, MinIO e Keycloak. O `minio-init` é um
job temporário: ele configura o bucket de evidências e encerra com sucesso. Nenhuma conta externa
precisa ser criada; todas as credenciais deste repositório existem apenas na máquina local.

## Pré-requisitos

- Docker Engine com Docker Compose v2 ou mais recente.
- Uma porta local livre para cada serviço listado abaixo.
- Um clone do [`argos-backend`](../argos-backend) para usar o PostgreSQL com o Spring Boot.

## Configurar e iniciar

Na raiz deste repositório, crie a configuração local, edite as senhas de exemplo e inicie os
serviços:

```bash
cp .env.example .env
# Edite .env e substitua todas as senhas de exemplo.
# Preencha ARGOS_DEV_PASSWORD conforme a seção Realm de desenvolvimento.
chmod +x postgres/init-keycloak-db.sh
docker compose config --quiet
docker compose up -d --build
docker compose ps -a
```

`docker compose config --quiet` valida a resolução das variáveis sem imprimir a configuração nem
as senhas. Depois da inicialização, os quatro serviços permanentes devem aparecer como `healthy`;
`minio-init` deve aparecer como `Exited (0)` depois de criar ou confirmar o bucket.

### Variáveis do `.env`

Copie `.env.example` para `.env`. Os valores de senha abaixo precisam ser substituídos antes do
primeiro uso: `POSTGRES_PASSWORD`, `KEYCLOAK_DB_PASSWORD`, `KEYCLOAK_ADMIN_PASSWORD`,
`RABBITMQ_DEFAULT_PASS` e `MINIO_ROOT_PASSWORD`. Os nomes de usuário, bancos, bucket e portas
possuem valores locais utilizáveis, mas podem ser alterados quando necessário.

| Variáveis | Finalidade | Preenchimento necessário |
| --- | --- | --- |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_PORT` | Banco, usuário e porta usados pelo backend. | Troque `POSTGRES_PASSWORD`; se alterar os demais, replique os valores no backend. |
| `KEYCLOAK_DB_NAME`, `KEYCLOAK_DB_USER`, `KEYCLOAK_DB_PASSWORD` | Banco e credencial exclusivos do Keycloak no mesmo PostgreSQL. | Troque `KEYCLOAK_DB_PASSWORD`; mantenha nome do banco e usuário diferentes dos valores `POSTGRES_*`. |
| `KEYCLOAK_ADMIN`, `KEYCLOAK_ADMIN_PASSWORD`, `KEYCLOAK_PORT` | Administrador inicial e porta do console do Keycloak. | Troque a senha; altere a porta apenas se `8081` estiver ocupada. |
| `ARGOS_DEV_PASSWORD` | Senha inicial das contas fictícias do realm de desenvolvimento. | Preencha conforme a seção abaixo; não use senha real. |
| `RABBITMQ_DEFAULT_USER`, `RABBITMQ_DEFAULT_PASS`, `RABBITMQ_PORT`, `RABBITMQ_MANAGEMENT_PORT` | Credencial e portas do RabbitMQ. | Troque a senha; altere portas somente em caso de conflito. |
| `MINIO_ROOT_USER`, `MINIO_ROOT_PASSWORD`, `MINIO_API_PORT`, `MINIO_CONSOLE_PORT`, `MINIO_EVIDENCE_BUCKET` | Credencial, portas e bucket de evidências do MinIO. | Troque a senha; o bucket pode manter `argos-evidence`. |

O `.env` é ignorado pelo Git e não deve ser versionado. Use senhas locais diferentes por serviço;
elas não são contas do PostgreSQL gerenciado, MinIO Cloud, Keycloak hospedado ou qualquer serviço
externo.

## Endereços locais e consoles

| Serviço | Endereço | Autenticação |
| --- | --- | --- |
| PostgreSQL | `127.0.0.1:${POSTGRES_PORT}` | `POSTGRES_USER` e `POSTGRES_PASSWORD` no banco `POSTGRES_DB`. |
| RabbitMQ AMQP | `amqp://127.0.0.1:${RABBITMQ_PORT}` | `RABBITMQ_DEFAULT_USER` e `RABBITMQ_DEFAULT_PASS`. |
| RabbitMQ Management | `http://127.0.0.1:${RABBITMQ_MANAGEMENT_PORT}` | `RABBITMQ_DEFAULT_USER` e `RABBITMQ_DEFAULT_PASS`. |
| MinIO S3 API | `http://127.0.0.1:${MINIO_API_PORT}` | `MINIO_ROOT_USER` e `MINIO_ROOT_PASSWORD`. |
| MinIO Console | `http://127.0.0.1:${MINIO_CONSOLE_PORT}` | `MINIO_ROOT_USER` e `MINIO_ROOT_PASSWORD`. |
| Keycloak | `http://127.0.0.1:${KEYCLOAK_PORT}/admin/` | `KEYCLOAK_ADMIN` e `KEYCLOAK_ADMIN_PASSWORD`. |

Os valores padrão das portas são `5432`, `5672`, `15672`, `9000`, `9001` e `8081`, nessa ordem.
O backend usa `8080` por padrão, portanto não há conflito com o Keycloak em `8081`.

## Usar PostgreSQL no backend

O backend deve usar exatamente a credencial `POSTGRES_*`, e não a credencial `KEYCLOAK_DB_*`.
Configure as variáveis do profile `local` do `argos-backend` conforme este mapeamento:

| Variável do backend | Variável da infraestrutura |
| --- | --- |
| `DB_HOST` | `127.0.0.1` |
| `DB_PORT` | `POSTGRES_PORT` |
| `DB_NAME` | `POSTGRES_DB` |
| `DB_USERNAME` | `POSTGRES_USER` |
| `DB_PASSWORD` | `POSTGRES_PASSWORD` |

Por exemplo, mantendo os nomes e portas padrão, defina no shell usado para iniciar o backend:

```bash
export DB_HOST=127.0.0.1
export DB_PORT=5432
export DB_NAME=argos
export DB_USERNAME=argos
export DB_PASSWORD='<o valor local de POSTGRES_PASSWORD>'
```

Consulte também a seção de execução local do [README do backend](../argos-backend/README.md).

## PostgreSQL e Keycloak

O script `postgres/init-keycloak-db.sh` cria o banco `KEYCLOAK_DB_NAME`, o usuário
`KEYCLOAK_DB_USER`, sua senha e as permissões necessárias. Esse usuário não é superusuário e é
proprietário somente do banco e do schema público usados pelo Keycloak. O backend continua usando
`POSTGRES_USER` e `POSTGRES_PASSWORD`.

Scripts em `/docker-entrypoint-initdb.d` são executados automaticamente somente durante a criação
inicial do diretório de dados do PostgreSQL. Reiniciar, recriar o contêiner ou executar `docker
compose up` com um volume existente não os executa novamente. Os volumes existentes não devem ser
apagados para aplicar esta atualização. Depois de incluir as novas variáveis `KEYCLOAK_DB_USER` e
`KEYCLOAK_DB_PASSWORD` em um `.env` já existente, execute uma única vez:

```bash
docker compose up -d --force-recreate postgres
docker compose exec -T postgres sh /docker-entrypoint-initdb.d/10-create-keycloak-database.sh
docker compose up -d keycloak
```

O script é idempotente: esse procedimento pode ser repetido sem criar outro banco ou outro usuário.

### Realm de desenvolvimento

O Keycloak 26.0.7 importa `keycloak/realm-argos.json` como `argos-dev` na primeira
inicialização. Antes de iniciar, configure no `.env` a senha fictícia comum
`ARGOS_DEV_PASSWORD=ArgosDev-2026` para as seguintes contas exclusivamente locais:

| Usuário | Papéis | Matrícula fictícia |
| --- | --- | --- |
| `professor-a` | professor | `90000001` |
| `professor-b` | professor | `90000002` |
| `coordenador` | coordenador, professor | `90000003` |
| `participante-1` | participante | `90000004` |
| `participante-2` | participante | `90000005` |
| `participante-3` | participante | `90000006` |

O arquivo JSON usa um placeholder resolvido pelo Keycloak durante a importação;
a senha não é uma credencial institucional. Não use estas contas fora de testes
locais. O administrador do realm controla os papéis; coordenador não é administrador.
Ao atribuir `coordenador`, o administrador deve atribuir também `professor`: os
papéis são separados, não compostos.
Alterar a variável posteriormente não altera senhas já importadas. A importação
na inicialização ignora um realm existente: atualizações do JSON não são aplicadas
automaticamente e não se deve apagar volumes existentes para forçar a importação.

O endereço local é `http://localhost:8081` com a porta padrão. O client público
`argos-dashboard` usa Authorization Code com PKCE S256; inicie a dashboard e abra
`http://localhost:5173/login`, entre com uma conta da tabela e retorne a `/sessoes`.
O client público `argos-client` usa o mesmo fluxo e callback loopback; o caminho e
a porta reais ainda precisam ser confirmados com o cliente Rust. Direct Access
Grants e Implicit Flow estão desabilitados. `matricula` é uma claim textual
provisória no access token; o contrato definitivo de claims e papéis com o backend
está pendente. A URL pública da dashboard depende do domínio da T50 e não está
configurada. SUAP pertence à T33; estes logins são locais, não institucionais.

Para uma instalação limpa de teste de PostgreSQL e Keycloak, use um projeto Compose
diferente, portas livres e um arquivo `compose.teste.yaml` fora do repositório, por
exemplo em `/tmp`, contendo (confira a disponibilidade da porta e dos nomes):

```yaml
services:
  postgres:
    ports: !reset []
  keycloak:
    ports: !override
      - "127.0.0.1:18082:8080"
networks:
  argos:
    name: argos-teste-realm-network
```

Com Compose que suporte `!reset` e `!override`, execute na raiz da infra:

```bash
docker compose -p argos-teste-realm --env-file .env -f compose.yaml -f /tmp/compose.teste.yaml config --quiet
docker compose -p argos-teste-realm --env-file .env -f compose.yaml -f /tmp/compose.teste.yaml up -d keycloak
curl --fail http://127.0.0.1:18082/realms/argos-dev/.well-known/openid-configuration
docker compose -p argos-teste-realm --env-file .env -f compose.yaml -f /tmp/compose.teste.yaml stop
```

O projeto cria volumes próprios; confira que projeto, rede, volumes e porta não
existem antes de iniciar. Ele testa apenas PostgreSQL e Keycloak. A rede é nomeada
no override porque `argos-local` possui nome fixo. Preserve os volumes existentes;
`stop` preserva também os volumes de teste. Não execute `down -v` no ambiente habitual.

## MinIO e bucket de evidências

Os estágios `server` e `client` em `minio/Dockerfile` compilam, respectivamente, o MinIO e o MinIO
Client (`mc`) a partir de releases oficiais fixadas no código-fonte. Essa compilação é necessária
porque as imagens públicas comunitárias do MinIO e do cliente não estão mais disponíveis. O release
do servidor requer Go 1.24.2 e o do cliente requer Go 1.22; a imagem de compilação fixa Go 1.24.6,
compatível com ambos.

`minio-init` espera o MinIO ficar saudável, executa `mc mb --ignore-existing` e aplica
explicitamente a política anônima `private` a `MINIO_EVIDENCE_BUCKET`. Como é um job com
`restart: "no"`, ele termina após a configuração; a operação é idempotente e não remove objetos
nem torna o bucket público.

## Verificar saúde, consoles e persistência

Carregue as portas do `.env` sem mostrá-las e execute as verificações:

```bash
set -a
. ./.env
set +a

docker compose ps -a
docker compose exec -T postgres sh -ec 'pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
curl --fail "http://127.0.0.1:${MINIO_API_PORT}/minio/health/live"
curl --fail --location "http://127.0.0.1:${KEYCLOAK_PORT}/admin/"
docker compose run --rm --no-deps --entrypoint /bin/sh minio-init -ec 'mc alias set local http://minio:9000 "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD" >/dev/null; mc anonymous get "local/$MINIO_EVIDENCE_BUCKET"'
docker compose stop
docker compose start
docker compose ps -a
```

O último comando do `mc` deve informar que o acesso do bucket é `private`. `docker compose ps -a`
informa os healthchecks e o estado final do `minio-init`. Os consoles administrativos estão nos
endereços da tabela anterior e usam somente as credenciais locais do `.env`.

`docker compose stop` e `docker compose start` preservam os contêineres e os volumes nomeados. Para
remover somente contêineres e a rede, use `docker compose down`; não acrescente `--volumes`, pois
isso removeria os dados persistidos de PostgreSQL, RabbitMQ, MinIO e Keycloak.
