# Infraestrutura local do ARGOS

Este repositório fornece os serviços locais e reproduzíveis usados pelo ARGOS: PostgreSQL,
RabbitMQ, MinIO e Keycloak. Eles se comunicam pela rede Docker interna `argos-local` e todas as
portas de desenvolvimento são vinculadas somente a `127.0.0.1`.

Os quatro serviços permanentes são PostgreSQL, RabbitMQ, MinIO e Keycloak. `rabbitmq-init` e
`minio-init` são jobs temporários de provisionamento: importam a topologia/identidades e
configuram armazenamento/identidades, respectivamente, encerrando com sucesso. Nenhuma conta
externa precisa ser criada; todas as credenciais deste repositório existem apenas na máquina local.

## Organização dos arquivos

| Arquivo | Uso |
| --- | --- |
| `compose.yaml` | Base comum: serviços, versões, saúde, provisionamento e volumes; não publica portas |
| `compose.override.yaml` | Desenvolvimento local; o `docker compose` carrega este arquivo junto com a base automaticamente |
| `compose.prod.yaml` | Produção ([issue #12](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/12), T34); no servidor, o `COMPOSE_FILE` do `.env` escolhe a base e este arquivo |
| `.env.prod.example` | Variáveis de produção com valores fictícios; no servidor vira o `.env` |
| `nginx/` | Proxy público (`templates/`) e Nginx temporário do primeiro certificado (`bootstrap/`) |
| `scripts/deploy.sh` | Deploy por serviço, da infraestrutura e do certificado |
| `keycloak/realms/` | `argos-dev.json` no desenvolvimento; `argos.json` em produção (T55) |
| `.gitattributes` | Mantém LF nos scripts `.sh`, que são montados em contêineres Linux |

Sem `-f`, os comandos usam a base e o override de desenvolvimento. Ao combinar arquivos com
`-f`, liste também `compose.yaml` e `compose.override.yaml`, como nos exemplos abaixo. A
organização do repositório, do servidor e do deploy está registrada na decisão `INF-I8` de
[docs/project/decisoes.md](docs/project/decisoes.md). O passo a passo do servidor de produção
está em [docs/infra/deploy.md](docs/infra/deploy.md).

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
`rabbitmq-init` e `minio-init` devem aparecer como `Exited (0)` depois do provisionamento.

### Variáveis do `.env`

Copie `.env.example` para `.env`. Os valores de senha abaixo precisam ser substituídos antes do
primeiro uso: `POSTGRES_PASSWORD`, `KEYCLOAK_DB_PASSWORD`, `KEYCLOAK_ADMIN_PASSWORD`,
`RABBITMQ_DEFAULT_PASS`, as três senhas `RABBITMQ_*_PASSWORD`, `MINIO_ROOT_PASSWORD` e as três
chaves `MINIO_*_SECRET_KEY`. Os nomes de usuário, bancos e portas possuem valores locais
utilizáveis.

| Variáveis | Finalidade | Preenchimento necessário |
| --- | --- | --- |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_PORT` | Banco, usuário e porta usados pelo backend. | Troque `POSTGRES_PASSWORD`; se alterar os demais, replique os valores no backend. |
| `KEYCLOAK_DB_NAME`, `KEYCLOAK_DB_USER`, `KEYCLOAK_DB_PASSWORD` | Banco e credencial exclusivos do Keycloak no mesmo PostgreSQL. | Troque `KEYCLOAK_DB_PASSWORD`; mantenha nome do banco e usuário diferentes dos valores `POSTGRES_*`. |
| `KEYCLOAK_ADMIN`, `KEYCLOAK_ADMIN_PASSWORD`, `KEYCLOAK_PORT` | Administrador inicial e porta do console do Keycloak. | Troque a senha; altere a porta apenas se `8081` estiver ocupada. |
| `ARGOS_DEV_PASSWORD` | Senha inicial das contas fictícias do realm de desenvolvimento. | Preencha conforme a seção abaixo; não use senha real. |
| `RABBITMQ_DEFAULT_USER`, `RABBITMQ_DEFAULT_PASS`, `RABBITMQ_PORT`, `RABBITMQ_MANAGEMENT_PORT` | Administração local e portas do RabbitMQ. | Troque a senha; ela não é para aplicações. |
| `RABBITMQ_API_USER`, `RABBITMQ_API_PASSWORD`, `RABBITMQ_EVIDENCIAS_USER`, `RABBITMQ_EVIDENCIAS_PASSWORD`, `RABBITMQ_RELATORIOS_USER`, `RABBITMQ_RELATORIOS_PASSWORD` | Três identidades AMQP de serviço. | Mantenha nomes distintos e troque todas as senhas. |
| `MINIO_ROOT_USER`, `MINIO_ROOT_PASSWORD`, `MINIO_API_PORT`, `MINIO_CONSOLE_PORT` | Administração e portas do MinIO. | Troque a senha; ela não é para aplicações. |
| `MINIO_EVIDENCE_BUCKET`, `MINIO_REPORTS_BUCKET` | Buckets oficiais `argos-evidence` e `argos-relatorios`. | Preserve os nomes de contrato. |
| `MINIO_REPORTS_TEMP_BUCKET` | Bucket privado da finalização T48. O padrão é `argos-relatorios-temporarios`. | Use o mesmo nome ao configurar `ReservedReportStorage` no Report. |
| `MINIO_API_ACCESS_KEY`, `MINIO_API_SECRET_KEY`, `MINIO_EVIDENCIAS_ACCESS_KEY`, `MINIO_EVIDENCIAS_SECRET_KEY`, `MINIO_RELATORIOS_ACCESS_KEY`, `MINIO_RELATORIOS_SECRET_KEY` | Três identidades S3 de serviço. | Mantenha chaves distintas e troque as três chaves secretas. |

O `.env` é ignorado pelo Git e não deve ser versionado. Use senhas locais diferentes por serviço;
elas não são contas do PostgreSQL gerenciado, MinIO Cloud, Keycloak hospedado ou qualquer serviço
externo.

## Validação de infraestrutura no CI

O workflow `Infra CI` executa em PRs abertos, atualizados ou reabertos para `main` e `develop`, sem filtro de caminhos. O job `validate-infrastructure` verifica a base (`compose.yaml`), o Compose de desenvolvimento (base e `compose.override.yaml`), o de produção (base e `compose.prod.yaml`, com `.env.prod.example`) e todos os objetos JSON em `keycloak/realms/` (exigindo `argos-dev.json` e `argos.json`) e do RabbitMQ, sem iniciar serviços. A verificação JSON é sintática e de tipo de raiz; não comprova a operação dos serviços.

**Exceção temporária da T40-infra:** a criação de `compose.prod.yaml` está prevista na [issue #12](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/12), que será entregue depois da #16. Se o arquivo estiver ausente tanto no commit base do PR quanto no conteúdo validado (merge do PR), a etapa emite `::warning` explícito sobre a #12 e aceita essa ausência. Se estiver presente, `.env.prod.example` com valores fictícios também é obrigatório, a validação com `docker compose config --quiet` é executada e qualquer erro reprova o job. Se existir na base e for removido pelo PR, a etapa emite `::error` e falha. Falhas ao buscar ou inspecionar a base também reprovam o job.

A consulta usa o SHA exato de `github.event.pull_request.base.sha`, buscado com `git fetch --no-tags --depth=1`, pois o checkout padrão contém apenas o merge do PR. O conteúdo do Compose de produção segue a #12; confirme a composição e as variáveis fictícias na entrega. **Após integrar a #12, torne a existência do arquivo obrigatória e retire a exceção de ausência e seu aviso**, preservando a validação e a proteção contra remoção. Não é necessário esperar a #12 para obter CI verde e configurar o check obrigatório da #16.

Para reproduzir na raiz, instale Docker Compose v2 ou mais recente e jq. `.env.example` contém valores fictícios para PostgreSQL, Keycloak, RabbitMQ e MinIO (incluindo identidades de serviço); `ARGOS_DEV_PASSWORD=ci-only-fake-password` preenche o único exemplo vazio. O ambiente isolado evita que variáveis do shell ou o `.env` local interfiram. Em um PR, defina `PR_BASE_SHA` com o SHA base daquele evento; para uma comparação local com a `develop` atual, use:

```bash
git fetch --no-tags origin develop
export PR_BASE_SHA="$(git rev-parse origin/develop)"
bash --noprofile --norc -e -o pipefail <<'BASH'
docker compose version
jq --version
env -i PATH="$PATH" HOME="$HOME" docker compose --env-file .env.example -f compose.yaml config --quiet
env -i PATH="$PATH" HOME="$HOME" ARGOS_DEV_PASSWORD=ci-only-fake-password docker compose --env-file .env.example -f compose.yaml -f compose.override.yaml config --quiet
for required in keycloak/realms/argos-dev.json keycloak/realms/argos.json; do
  [ -f "$required" ] || { echo "::error file=$required::Realm obrigatório ausente."; exit 1; }
done
for realm in keycloak/realms/*.json; do
  jq -se 'length == 1 and (.[0] | type == "object")' "$realm" > /dev/null
done
jq -se 'length == 1 and (.[0] | type == "object")' rabbitmq/definitions.json > /dev/null
if [ -e compose.prod.yaml ] || [ -L compose.prod.yaml ]; then
  [ -e .env.prod.example ] || { echo "::error file=compose.prod.yaml::compose.prod.yaml exige .env.prod.example com valores fictícios."; exit 1; }
  env -i PATH="$PATH" HOME="$HOME" docker compose --env-file .env.prod.example -f compose.yaml -f compose.prod.yaml config --quiet
else
  git fetch --no-tags --depth=1 origin "$PR_BASE_SHA"
  base_entry=$(git ls-tree --name-only "$PR_BASE_SHA" -- compose.prod.yaml)
  if [ -n "$base_entry" ]; then
    echo "::error file=compose.prod.yaml::O arquivo existe na branch base e foi removido pelo PR. Sua validação é obrigatória."
    exit 1
  fi
  echo "::warning file=compose.prod.yaml::Arquivo ausente na branch base e no conteúdo validado pelo PR. Sua criação está prevista na issue #12; ausência temporariamente aceita pela T40-infra. Após integrar a #12, tornar sua existência obrigatória."
fi
BASH
```

Para verificar falhas, use cópias em um diretório temporário: insira `services: [invalid` em uma cópia de um Compose e passe seu caminho com `-f`; insira `{ invalid json` em uma cópia de cada JSON e passe seu caminho ao mesmo comando `jq`. Ambos devem retornar código diferente de zero. Para testar variável ausente, crie uma cópia temporária de `.env.example`, deixe `POSTGRES_PASSWORD=` e use-a em `--env-file` com o mesmo ambiente isolado. Os demais arquivos continuam obrigatórios. Para testar a exceção, simule bases com e sem o arquivo em um repositório Git temporário e execute a etapa do workflow com o respectivo `PR_BASE_SHA`: ausência em ambos aceita com aviso; presença válida aceita; presença inválida ou remoção de arquivo existente na base recusa. Use somente fixtures temporárias enquanto a #12 não existir; não crie o Compose definitivo. Os resultados locais estão na [SPEC-016](docs/specs/016-validacao-compose-ci.md#11-registro-de-implementação-e-validação).

No GitHub, obtenha um PR válido com CI verde, crie um PR de teste separado para `develop` (e repita para `main` se necessário), introduza YAML inválido em um Compose e confirme no Actions que a etapa falha. Com o check obrigatório configurado, verifique que o GitHub impede o merge; corrija o YAML e confirme nova execução verde. Não integre a alteração inválida.

O check esperado é `validate-infrastructure` (workflow `Infra CI`); confirme o contexto efetivamente publicado na aba **Checks** após a primeira execução. Conforme a [issue #16](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/16), um responsável com acesso administrativo deve:

1. Abrir **Settings → Rules → Rulesets → Git Flow: main e develop** ([Ruleset atual, ID 28764453](https://github.com/Argos-Exam-Monitor-System/argos-infra/rules/28764453)).
2. Manter o Ruleset ativo e os alvos `refs/heads/main` e `refs/heads/develop`.
3. Habilitar **Require status checks to pass before merging**, adicionar o check confirmado `validate-infrastructure` e selecionar **GitHub Actions** como origem esperada, quando disponível.
4. Preservar PR obrigatório, uma aprovação de outra pessoa, bloqueio de push direto, de exclusão e de force-push, além das demais regras e restrições de bypass; salvar e comprovar o bloqueio com CI vermelho e a liberação após correção.

Situação em 05/12/2026: o Ruleset exige o check `validate-infrastructure`, com origem GitHub Actions, além das regras anteriores (uma aprovação, descarte de aprovações antigas após novos pushes, resolução de discussões, bloqueio de exclusão e de force-push, e bypass de administradores somente via PR). Falta a comprovação remota do bloqueio com CI vermelho (CA-07 da SPEC-016). Consulte as [regras disponíveis no GitHub](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).

## Endereços locais e consoles

| Serviço | Endereço | Autenticação |
| --- | --- | --- |
| PostgreSQL | `127.0.0.1:${POSTGRES_PORT}` | `POSTGRES_USER` e `POSTGRES_PASSWORD` no banco `POSTGRES_DB`. |
| RabbitMQ AMQP | `amqp://127.0.0.1:${RABBITMQ_PORT}` | Credenciais individuais `RABBITMQ_API_*`, `RABBITMQ_EVIDENCIAS_*` ou `RABBITMQ_RELATORIOS_*`. |
| RabbitMQ Management | `http://127.0.0.1:${RABBITMQ_MANAGEMENT_PORT}` | `RABBITMQ_DEFAULT_USER` e `RABBITMQ_DEFAULT_PASS`. |
| MinIO S3 API | `http://127.0.0.1:${MINIO_API_PORT}` | Credenciais individuais `MINIO_API_*`, `MINIO_EVIDENCIAS_*` ou `MINIO_RELATORIOS_*`. |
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

O Keycloak 26.0.7 importa `keycloak/realms/argos-dev.json` como `argos-dev` na primeira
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
Grants e Implicit Flow estão desabilitados. O mapper preservado emite `matricula`
como string somente no access token e os papéis em `realm_access.roles`.
O contrato de identidade confirma identificação por matrícula, mas não explicita
o nome técnico/tipo da claim; a T55 preserva e testa a representação da T02.
A URL pública depende do domínio da T50; a parametrização de produção está descrita
abaixo. SUAP pertence à T33; estes logins são locais, não institucionais.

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
docker compose -p argos-teste-realm --env-file .env -f compose.yaml -f compose.override.yaml -f /tmp/compose.teste.yaml config --quiet
docker compose -p argos-teste-realm --env-file .env -f compose.yaml -f compose.override.yaml -f /tmp/compose.teste.yaml up -d keycloak
curl --fail http://127.0.0.1:18082/realms/argos-dev/.well-known/openid-configuration
docker compose -p argos-teste-realm --env-file .env -f compose.yaml -f compose.override.yaml -f /tmp/compose.teste.yaml stop
```

O projeto cria volumes próprios; confira que projeto, rede, volumes e porta não
existem antes de iniciar. Ele testa apenas PostgreSQL e Keycloak. A rede é renomeada
no arquivo de teste porque `argos-local`, definida no `compose.override.yaml`, possui nome fixo. Preserve os volumes existentes;
`stop` preserva também os volumes de teste. Não execute `down -v` no ambiente habitual.

### Realms e sessões — T55 / issue #29

| Ambiente | Arquivo versionado | Importação |
| --- | --- | --- |
| Desenvolvimento | `keycloak/realms/argos-dev.json` (`argos-dev`) | `compose.yaml` + `compose.override.yaml`, montagem única em `/opt/keycloak/data/import/argos-dev-realm.json` |
| Produção | `keycloak/realms/argos.json` (`argos`) | Importação comprovada no Compose isolado de teste; integração com `compose.prod.yaml` (nome vigente do antigo `compose.sistema.yaml`) pendente da #12/T34 |

Em ambos, o `argos-client` tem `attributes["access.token.lifespan"]="18000"`,
SSO Session Idle é 18000 s e SSO Session Max é 36000 s. Cinco horas de token/idle
vêm de `PT-PD-14`; dez horas de máximo seguem a SPEC-029 aprovada (o registro
oficial não estabelece outro valor). O máximo SSO não é o horário-limite de uma
avaliação, que é responsabilidade das aplicações. A duração global não foi
alterada: Keycloak 26.0.7 importa o padrão de 300 s, usado pelo `argos-dashboard`.
Novas sessões emitem tokens do cliente com `exp - iat = 18000`; sessões próximas
do máximo podem emitir tokens mais curtos. Client Session Idle/Max são herdados
(0 na API administrativa), sem overrides que reduzam a duração neste JSON.

Os dois realms mantêm os mesmos clients públicos, PKCE S256, papéis, mappers e
callback loopback. No desenvolvimento os seis usuários, senhas parametrizadas,
URLs e logout locais permanecem. Produção não contém usuários, credenciais,
chaves privadas ou federação. O Keycloak gera suas próprias chaves em cada realm.
Coordenador continua com atribuição administrativa de ambos os papéis separados.

Na produção, defina **dentro do contêiner Keycloak** `ARGOS_DASHBOARD_ORIGIN` com
a origem HTTPS aprovada pela T50, sem barra final ou caminho. O Keycloak 26.0.7
resolve `${ARGOS_DASHBOARD_ORIGIN}` durante a importação:

| Campo da dashboard | Valor |
| --- | --- |
| Redirect URIs | `${ARGOS_DASHBOARD_ORIGIN}/sessoes`, `${ARGOS_DASHBOARD_ORIGIN}/login` |
| Web Origins | `${ARGOS_DASHBOARD_ORIGIN}` |
| Post Logout Redirect URIs | `${ARGOS_DASHBOARD_ORIGIN}/login` |

Não existe domínio definitivo nos documentos consultados. A origem `.invalid`
usada pela suíte é somente uma fixture HTTPS sem serviço externo. As rotas são
as já adotadas na T02. A T34 deverá exigir uma origem pública HTTPS autorizada,
repassá-la ao contêiner e montar **somente** `keycloak/realms/argos.json` em
`/opt/keycloak/data/import/argos-realm.json`; não montar o diretório de realms inteiro. Ela também integrará `/auth`, hostname e proxy
conforme `INF-I2/I3`; esta entrega não implementa deploy ou proxy. O callback
`http://127.0.0.1/*` do desktop permanece nos dois realms.

`--import-realm` ignora realms existentes. Para atualização administrativa sem
recriar o realm, use o dry-run e depois `--apply` de
`tools/keycloak_t55_update.py`, ou o painel, conforme o
[procedimento detalhado](tests/t55/README.md). O script altera somente os dois
campos SSO e o lifespan do client, mesclando os atributos existentes. Não aplica
URLs em clients existentes: revisar URLs de produção com o responsável pela T34.

Verificações reproduzíveis, na raiz do repositório:

```bash
python3 tests/t55/check_realms.py
env -i PATH="$PATH" HOME="$HOME" docker compose --env-file .env.example -f compose.yaml config --quiet
env -i PATH="$PATH" HOME="$HOME" ARGOS_DEV_PASSWORD=t55-fake docker compose --env-file .env.example -f compose.yaml -f compose.override.yaml config --quiet
python3 tests/t55/runtime.py
python3 tests/t55/runtime.py --idle-seconds 1860
```

Os dois primeiros comandos esperam cinco testes aprovados e Compose válido.
O terceiro espera importações isoladas, zero usuários em produção antes da fixture,
tokens 18000/300 s, PKCE, regressão, persistência, migração e testes de assinatura/
expiração aprovados; a inatividade fica `A EXECUTAR`. O quarto executa a mesma
suíte e espera realmente 31 minutos sem renovação, verificando o token original
e a renovação posterior na mesma sessão. Requer Docker e Python com `cryptography`;
detalhes, inspeção de `exp`/`iat`, painel e resultados esperados estão no
[roteiro T55](tests/t55/README.md). Cada execução cria projetos aleatórios com
PostgreSQL 16.6 e Keycloak 26.0.7, rede/volumes próprios e portas loopback dinâmicas,
sem ler `.env`; ao terminar para os contêineres e preserva os volumes.

[Resultados anteriores para T42](tests/t55/RESULTADOS.md) e a
[revalidação da resolução](tests/t55/RESULTADOS-POS-MERGE.md) distinguem a cobertura
de infraestrutura dos cenários integrados e preservam as evidências de cada execução. O teste longo não é substituído por
expiração acelerada. O Compose definitivo e o CI remoto permanecem pendentes.

## RabbitMQ: topologia e permissões

`rabbitmq/definitions.json` versiona somente a topologia. Na subida, `rabbitmq-init` aguarda a
Management API, cria ou atualiza as três identidades com senhas vindas do `.env`, aplica suas
permissões e importa esse arquivo pela API de definitions do RabbitMQ 3.13. Isso mantém senhas e
hashes fora do Git. O job é idempotente e não dá tags administrativas às contas de serviço.

Como não há contrato formal versionado para nomes de exchanges e routing keys, a seguinte proposta
é a convenção desta infra: exchanges `direct` por publicador, routing key igual ao nome da fila e
uma exchange interna `argos.dlx` para o broker encaminhar falhas. Qualquer consumidor futuro deve
confirmar esse contrato antes de implementá-lo.

| Responsabilidade | Exchange de publicação | Routing key / fila principal | DLQ |
| --- | --- | --- | --- |
| Eventos | `argos.api` | `api.eventos.processar` | `api.eventos.processar.dlq` |
| Aviso de evidência | `argos.evidencias` | `api.evidencias.recebidas` | `api.evidencias.recebidas.dlq` |
| Pedido de relatório | `argos.api` | `api.relatorios.gerar` | `api.relatorios.gerar.dlq` |
| Conclusão de relatório | `argos.relatorios` | `api.relatorios.concluidos` | `api.relatorios.concluidos.dlq` |

As quatro filas principais são **Quorum**, com `x-queue-type: quorum` e `x-delivery-limit: 2`.
As quatro DLQs continuam Classic. Todas são duráveis, não exclusivas e sem auto-delete, no vhost
`/`. Cada principal declara `argos.dlx` e a routing key exclusiva da sua DLQ.

No RabbitMQ **3.13.7**, o limite é ultrapassado após o terceiro retorno com requeue: foram
observadas exatamente três entregas, com `x-delivery-count` ausente (= 0), 1 e 2; após a terceira
falha, o broker envia à DLQ com `x-death.reason=delivery_limit`, sem quarta entrega. Limite 3
produziu quatro entregas no teste de comparação. Não confundir tentativas totais com reentregas.
As evidências por fila estão em [Resultados da revisão](tests/t08/RESULTADOS-PR28.md).

### Contrato dos consumidores

Usar acknowledgements manuais: sucesso recebe ack após persistir o resultado; falha recuperável
recebe `basic.nack` ou `basic.reject` com `requeue=true`. O broker mantém o contador nativo;
interpretar header ausente como zero, e contador 2 como última tentativa. Antes do `nack`, o
consumidor espera 5 s na primeira falha e 15 s na segunda, decidindo pelo `x-delivery-count`
(`0412-espera`, de 04/12). Não republicar a mensagem para simular retry nem para atrasar a
tentativa: quem espera é o consumidor, antes de devolver a mensagem ao broker. Rejeição
definitiva com `requeue=false` continua enviando imediatamente à DLQ. Quedas de conexão também
podem provocar reentregas e consumir o limite; o contador não comprova que a aplicação executou
três processamentos de negócio.

O futuro consumidor de Relatórios deve requeue nas falhas recuperáveis anteriores à última.
Na última falha, deve publicar `failed` em `argos.relatorios`, routing key
`api.relatorios.concluidos`, conforme o [contrato oficial do backend](../argos-backend/docs/contracts/messaging.md)
(`report_id`, `status`, `error`), e devolver a original com requeue para seguir à DLQ.
A implementação precisa tratar publisher confirms, falhas de publicação e idempotência
(`report_id` + `status`). Um crash entre publicação e nack pode duplicar resultados; uma falha de
publicação precisa de estratégia de recuperação para não perder a notificação. A T08 não
implementa esse consumidor nem valida integralmente o evento `failed`.
Relatórios não recebe permissão para republicar em `api.relatorios.gerar`.

O dead-lettering preserva a estratégia padrão **at-most-once**: o encaminhamento pode perder
mensagens em falhas do broker, da DLX ou da fila destino. Os testes comprovam o caminho normal;
não garantem entrega nem exatamente uma vez. [RabbitMQ 3.13](https://www.rabbitmq.com/docs/3.13/quorum-queues#dead-lettering)
suporta at-least-once com estratégia explícita, `overflow=reject-publish`, DLX e feature flag
`stream_queue`; isso exige avaliar recursos, duplicatas e comportamento de destino indisponível.
Essa estratégia não foi adotada nesta revisão. Um nó único com Quorum não oferece alta
disponibilidade entre servidores.

| Identidade | Configure | Publica em | Consome de |
| --- | --- | --- | --- |
| API | Nenhum recurso | `argos.api` | `api.eventos.processar`, `api.evidencias.recebidas`, `api.relatorios.concluidos` |
| Evidências | Nenhum recurso | `argos.evidencias` | Nenhuma fila |
| Relatórios | Nenhum recurso | `argos.relatorios` | `api.relatorios.gerar` |

O usuário administrativo continua separado. Não use as credenciais administrativas nas aplicações.
Se uma biblioteca tentar declarar exchanges ou filas, ela será recusada deliberadamente; o contrato
deve ser revisado antes de ampliar `configure`.

Para reaplicar explicitamente o job após alterar a topologia ou as variáveis, sem apagar dados:

```bash
docker compose up -d --build --force-recreate rabbitmq-init
docker compose logs rabbitmq-init
```

### Atualização segura de filas Classic existentes

O tipo é imutável. Nesta versão, importar definitions sobre Classic retornou HTTP 204 sem
migrar as filas. `rabbitmq-init` verifica os tipos **antes** de alterar identidades/importar e
falha em caso de conflito; também compara argumentos, recursos e políticas efetivas após a
importação. Não interpretar o HTTP de importação isoladamente como sucesso da migração.

- **Ambiente novo:** usar o init normalmente e confirmar Quorum e argumentos com
  `docker compose exec -T rabbitmq rabbitmqctl list_queues name type durable auto_delete arguments`.
- **Ambiente descartável:** criar outro projeto, rede e volumes, com
  `tests/compose.t08-isolated.yaml`; preservar os antigos para evidência. Não reutilizar o
  projeto habitual nem excluir seus volumes.
- **Ambiente com mensagens:** agendar manutenção e pausar publicadores/consumidores. Inventariar
  filas, DLQs, consumidores, mensagens prontas e não confirmadas. Exportar definições de forma
  protegida (podem conter hashes de usuários); esse export **não contém mensagens**. Drenar com
  processamento confirmado ou transferir para destino temporário durável com publisher confirms,
  conservando corpo, propriedades, identificadores e referências. Registrar duplicatas possíveis
  e manter aplicações idempotentes. Não descartar mensagens para tornar a fila vazia.
- Somente após confirmar `messages_ready=0`, `messages_unacknowledged=0` e ausência de
  consumidores, obter autorização da equipe para remover/recriar **apenas as quatro filas
  principais**. A remoção de fila não tem rollback; se a drenagem não for segura, interromper a
  migração e manter os dados. Reaplicar `rabbitmq-init` para criar Quorum e restaurar bindings,
  validar a topologia e o fluxo de teste, e retomar produtores/consumidores gradualmente.

DLQs, exchanges e demais serviços devem ser preservados. Não executar `down -v`, apagar volumes
ou reinicializar PostgreSQL, Keycloak ou MinIO para migrar RabbitMQ. O init não faz exclusões.

## MinIO: Object Lock, retenção e identidades

Os estágios `server` e `client` em `minio/Dockerfile` compilam, respectivamente, o MinIO e o MinIO
Client (`mc`) a partir de releases oficiais fixadas no código-fonte. Essa compilação é necessária
porque as imagens públicas comunitárias do MinIO e do cliente não estão mais disponíveis. O release
do servidor requer Go 1.24.2 e o do cliente requer Go 1.22; a imagem de compilação fixa Go 1.24.6,
compatível com ambos.

`minio-init` espera o MinIO ficar saudável e provisiona os buckets abaixo. Para evidências e PDFs definitivos,
`mc mb --with-lock` habilita Object Lock e versionamento; a retenção padrão GOVERNANCE de 180 dias
é aplicada a cada nova versão. Todos os buckets são privados.

| Bucket | Object Lock e versionamento | Retenção padrão | Lifecycle |
| --- | --- | --- | --- |
| `argos-evidence` | Habilitados | GOVERNANCE, 180 dias | Expira versão corrente aos 180 dias, versões não correntes após 1 dia de não-corrência e marcadores órfãos. |
| `argos-relatorios` | Habilitados | GOVERNANCE, 180 dias | Igual ao bucket de evidências. |
| `argos-relatorios-temporarios` (padrão) | Versionamento habilitado | Sem retenção padrão definida pelo job | Sem expiração automática. |

Em bucket versionado, expirar a versão corrente cria um delete marker; isso não apaga a versão
protegida. A regra de versão não corrente em um dia permite que o scanner a remova assim que a
retenção de 180 dias deixar de bloqueá-la. A remoção é assíncrona e pode acontecer depois da
elegibilidade. Object Lock protege a versão, não impede que uma escrita na mesma chave crie outra
versão: aplicações devem guardar a referência imutável, incluindo o version ID, quando necessário.

| Identidade | `argos-evidence` | `argos-relatorios` | Bucket temporário |
| --- | --- | --- | --- |
| API | Listar e ler objetos | Listar e ler objetos | Sem acesso |
| Evidências | Gravar somente `sessoes/*` | Sem acesso | Sem acesso |
| Relatórios | Listar e ler objetos | Ler a versão atual e gravar somente em `relatorios/*` | `PutObject` e `GetObjectVersion` em `tmp/*` |

Nenhuma identidade de serviço recebe exclusão, alteração de retenção, administração de bucket,
políticas ou `s3:BypassGovernanceRetention`.

Os `Resource` de `s3:PutObject` são `arn:aws:s3:::argos-evidence/sessoes/*` e
`arn:aws:s3:::argos-relatorios/relatorios/*`. Escrita na raiz, em `outros/` ou em prefixos
parecidos (`sessoes-invalido/`, `relatorios-invalido/`) é recusada. Leituras existentes da API
e de Relatórios são preservadas, inclusive de objetos antigos fora dos prefixos de escrita.

O [contrato do backend](../argos-backend/docs/contracts/messaging.md) define evidências como
`sessoes/{session_id}/{participation_id}/{evidence_id}.jpg`. O subcaminho de relatórios
`relatorios/{sessao}/{relatorio}.pdf` permanece Proposta no contrato. Para os buckets de
evidências e PDFs definitivos, a Infra restringe a escrita aos prefixos `sessoes/` e `relatorios/`.
Serviços escritores devem ajustar
suas storage keys antes da atualização; nenhum objeto antigo é movido ou excluído.

Multipart direto (iniciar, enviar partes, concluir) foi validado com `PutObject` dentro dos
prefixos, e recusado fora deles. Listagem de partes e abort não eram concedidos e continuam
recusados, inclusive dentro do prefixo. Integrações que precisem dessas operações deverão
justificar as permissões adicionais, restritas ao mesmo Resource de objetos.

O provisionamento aceita a política vigente e as versões exatas da T08. A versão
v1.0 tem a escrita restringida ao prefixo. A política de Relatórios da T08,
com escrita no prefixo, recebe também `s3:GetObject` nesse mesmo prefixo.
Políticas personalizadas divergentes exigem
revisão. Antes de atualizar, verifica todas as identidades: políticas adicionais e participação
em grupos causam erro, para impedir que outra associação conceda acesso mais amplo. A política
de leitura da API não é alterada. Confirme o sucesso do job antes de liberar os escritores.

### Finalização e limpeza de temporários da T48

O Report grava em `tmp/<report_id>/<uuid>.pdf` e retoma a finalização pela chave e
pelo `version_id` registrados no backend. Use o mesmo valor de `MINIO_REPORTS_TEMP_BUCKET`
ao configurar o adaptador. O Compose provisiona o bucket e a política, e o consumidor segue desativado.
Defina o nome antes da instalação. Trocar o nome em um ambiente já provisionado requer revisão
da política instalada e das referências persistidas.

O upload definitivo usa `If-None-Match: *` em `CompleteMultipartUpload` no fallback
do Report. Operadores podem abortar uploads multipart incompletos com uma identidade
administrativa identificando a chave e o `uploadId`. Inspecione se a tentativa perdeu
a disputa ou foi abandonada antes de abortar. O aborto afeta apenas as partes do upload
incompleto.

A limpeza de versões temporárias fica pendente da integração com a reserva do backend.
Ela deve excluir por bucket, chave e versão somente após confirmar a conclusão definitiva
ou provar que o temporário ficou órfão e já não pode ser registrado por uma tentativa em curso.
A expiração da concessão permite que outra tentativa retome a finalização e, sozinha, não
autoriza a exclusão. Preserve todas as versões referenciadas por finalizações pendentes.
Até existir essa verificação, mantenha as versões temporárias. O provisionamento recusa
regras de expiração habilitadas nesse bucket.

### Atualização segura de bucket existente

Object Lock não pode ser considerado habilitado em um bucket antigo apenas porque o comando de
criação foi repetido. Antes de iniciar a atualização, inspecione dados e Object Lock com uma
credencial administrativa local. Se um bucket existente não suportar lock, `minio-init` falha de
forma explícita depois de preservá-lo; ele não remove objetos, volumes ou buckets.

Em 02/12/2026, o bucket local `argos-evidence` foi inspecionado, estava vazio e foi recriado com
Object Lock após autorização explícita. Não remova outros buckets ou volumes sem autorização.
O job recusa aplicar lifecycle a um bucket não vazio sem as regras esperadas, pois versões antigas
podem não estar protegidas. Inventarie e migre esses objetos com aprovação da equipe antes de
prosseguir. Não reduza a retenção de 180 dias para testes. Após uma migração aprovada, reexecute:

```bash
docker compose up -d --build --force-recreate minio-init
docker compose logs minio-init
```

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
docker compose exec -T rabbitmq rabbitmqctl list_queues name durable arguments
docker compose exec -T rabbitmq rabbitmqctl list_bindings source_name destination_name routing_key
docker compose run --rm --no-deps --entrypoint /bin/sh minio-init -ec 'mc alias set local http://minio:9000 "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD" >/dev/null; mc retention info "local/$MINIO_EVIDENCE_BUCKET"; mc ilm export "local/$MINIO_EVIDENCE_BUCKET"; mc anonymous get "local/$MINIO_EVIDENCE_BUCKET"'
docker compose stop
docker compose start
docker compose ps -a
```

O comando do `mc` deve informar GOVERNANCE por 180 dias, lifecycle e acesso `private`. `docker
compose ps -a` informa os healthchecks e o estado final dos jobs. Os consoles administrativos estão
nos endereços da tabela anterior e usam somente as credenciais locais do `.env`.

Para repetir a validação de instalação limpa sem tocar no ambiente habitual, use
`tests/compose.t08-isolated.yaml` com um project name e uma rede que ainda não existam.
O arquivo remove as portas publicadas; os volumes recebem o prefixo do projeto. Os exemplos
abaixo usam somente credenciais fictícias de `.env.example` e dados sintéticos:

```bash
export ARGOS_DEV_PASSWORD=ArgosDev-2026 T08_TEST_NETWORK=argos-t08-validation
docker compose -p argos-t08-validation --env-file .env.example -f compose.yaml -f compose.override.yaml -f tests/compose.t08-isolated.yaml up -d --build
docker compose -p argos-t08-validation --env-file .env.example -f compose.yaml -f compose.override.yaml -f tests/compose.t08-isolated.yaml ps -a
docker compose -p argos-t08-validation --env-file .env.example -f compose.yaml -f compose.override.yaml -f tests/compose.t08-isolated.yaml --profile test run --rm rabbitmq-amqp-test
docker compose -p argos-t08-validation --env-file .env.example -f compose.yaml -f compose.override.yaml -f tests/compose.t08-isolated.yaml run --rm --no-deps -v "$PWD/tests/t08/minio-validate.sh:/test.sh:ro" --entrypoint /bin/sh minio-init /test.sh
docker run --rm --network argos-t08-validation --env-file .env.example -v "$PWD/tests/t08/minio-retention-denial.go:/test.go:ro" --entrypoint /bin/sh golang:1.24.6-alpine3.21 -ec 'mkdir /tmp/s3test; cd /tmp/s3test; cp /test.go main.go; go mod init argos-t08-s3 >/dev/null; go get github.com/minio/minio-go/v7@v7.0.91 >/dev/null; go run .'
docker compose -p argos-t08-validation --env-file .env.example -f compose.yaml -f compose.override.yaml -f tests/compose.t08-isolated.yaml run --rm --no-deps -v "$PWD/tests/t08/rabbitmq-dlq-validate.sh:/test.sh:ro" --entrypoint /bin/sh rabbitmq-init /test.sh
docker compose -p argos-t08-validation --env-file .env.example -f compose.yaml -f compose.override.yaml -f tests/compose.t08-isolated.yaml stop
```

Além dos comandos anteriores, a suíte AMQP inclui Quorum, contagem, ack, DLQs e comparação
entre limites 2/3. Para testar persistência, execute as fases abaixo **antes do script de rejeição**. Use a mesma suíte com
`T08_RABBITMQ_PHASE=seed`, reinicie os quatro serviços **do projeto isolado**, aguarde saúde,
reaplique os dois jobs e execute com `T08_RABBITMQ_PHASE=verify`. Essas fases publicam/verificam
mensagens sintéticas persistentes nas quatro principais e nas quatro DLQs.
Use a rejeição por management (`rabbitmq-dlq-validate.sh`) depois das fases de persistência,
pois esse teste deixa mensagens nas DLQs. Em teste interrompido, `T08_RABBITMQ_PHASE=recover`
consome somente fixtures identificadas como `synthetic-t08-*`, recusando corpos desconhecidos;
use exclusivamente no broker descartável.

`minio-policy-migration.sh`, montado como `/test.sh` em `minio-init`, valida redução das políticas
v1.0, preservação de objeto antigo, recusa de políticas extras/grupos e idempotência. Ele simula
permissões antigas temporariamente: execute somente no MinIO isolado e sem testes concorrentes.
`rabbitmq-classic-migration.sh`, montado da mesma forma em `rabbitmq-init`, precisa de **outro
broker novo e vazio**, iniciado sozinho antes do init; reproduz importação sobre Classic e a
recusa segura, deixando a mensagem sintética para inspeção.
Comandos, resultados por critério e limitações estão em
[Resultados da revisão do PR #28](tests/t08/RESULTADOS-PR28.md).

Os testes Go baixam dependências oficiais para contêineres temporários e precisam de rede.
Preserve os volumes de teste para evidência ou remova-os apenas com autorização explícita.
Os testes de remoção temporal precisam de observação posterior ao prazo de uma política
descartável compatível; os comandos acima verificam configuração e proteção, não expiração real.

`docker compose stop` e `docker compose start` preservam os contêineres e os volumes nomeados. Para
remover somente contêineres e a rede, use `docker compose down`; não acrescente `--volumes`, pois
isso removeria os dados persistidos de PostgreSQL, RabbitMQ, MinIO e Keycloak.
