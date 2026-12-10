# T33 — Homologar o login SUAP no ambiente habitual

Use a raiz de `argos-infra`, o `.env` habitual, Compose e Python 3. O realm local é
`argos-dev`, servido pelo Keycloak em `http://localhost:8081`. O cadastro OAuth2
institucional precisa autorizar este callback exato.

```text
http://localhost:8081/realms/argos-dev/broker/suap/endpoint
```

A T33 registrou um login real informado pelo responsável com esse retorno. A
autorização depende do cadastro usado. Se o SUAP recusar a URI, solicite ao
responsável pelo cadastro que registre esse endereço para o cliente local.

## Subir ou atualizar o Keycloak local

Para uma instalação nova ou já em 26.8.2:

```bash
docker compose up -d --wait keycloak
```

Se o contêiner habitual ainda usa 26.0.7, execute os passos abaixo **antes** de
recriá-lo. Use uma única janela de terminal para preservar a variável do backup.
Se os contêineres existentes estiverem parados, inicie-os com
`docker compose start postgres keycloak`. O comando `docker compose ps -a` mostra a
imagem que está no contêiner. O backup contém dados privados do banco do Keycloak.

```bash
backup_dir=$(mktemp -d)
(umask 077
 docker compose exec -T postgres sh -ec '
   PGPASSWORD="$KEYCLOAK_DB_PASSWORD" exec pg_dump -Fc -h 127.0.0.1 \
     -U "$KEYCLOAK_DB_USER" "$KEYCLOAK_DB_NAME"
 ' > "$backup_dir/keycloak-dev-before-26.8.2.dump")
python3 tools/keycloak_t33_update.py --url http://localhost:8081 --realm argos-dev \
  --username argos-admin --prepare-profile --apply --backup "$backup_dir/profile-before.json"
docker compose up -d --wait keycloak
```

Prossiga com a subida após o dump e a preparação de perfil concluírem com sucesso.
O Compose atualiza o contêiner para 26.8.2 e o Keycloak migra seu banco no mesmo
PostgreSQL. Para voltar à versão antiga, restaure o backup do banco com o schema
anterior. Substitua
`argos-admin` pelo administrador master configurado, quando for diferente. Os
scripts pedem a senha administrativa local com entrada oculta.

## Atualizar a matrícula no provedor SUAP

Abra [o console administrativo local](http://localhost:8081/admin/master/console/),
selecione **argos-dev → Identity providers** e procure **suap**.

- **Se o provedor já está configurado**, execute o dry-run, a aplicação e a
  verificação. Use a mesma raiz e o mesmo `.env` do Compose habitual.

  ```bash
  backup_dir=$(mktemp -d) &&
  python3 tools/keycloak_t33_native.py --url http://localhost:8081 --realm argos-dev \
    --username argos-admin --matricula-only &&
  python3 tools/keycloak_t33_native.py --url http://localhost:8081 --realm argos-dev \
    --username argos-admin --matricula-only --apply --backup "$backup_dir/matricula-before.json" &&
  python3 tools/keycloak_t33_native.py --url http://localhost:8081 --realm argos-dev \
    --username argos-admin --matricula-only --verify
  ```

- **Se o provedor precisa ser configurado**, edite o mesmo `.env` e preencha
  `SUAP_CLIENT_ID` e `SUAP_CLIENT_SECRET` com os valores do cadastro do callback
  local. Use aspas simples e uma linha por valor. Mantenha `SUAP_ENABLED=false`
  para a preparação. O arquivo é lido diretamente pelo script.

  ```bash
  chmod 600 .env
  backup_dir=$(mktemp -d)
  python3 tools/keycloak_t33_native.py --url http://localhost:8081 --realm argos-dev \
    --username argos-admin --prepare-local .env
  python3 tools/keycloak_t33_native.py --url http://localhost:8081 --realm argos-dev \
    --username argos-admin --prepare-local .env --apply --backup "$backup_dir/suap-before.json"
  ```

  A preparação cadastra o OAuth v2 nativo com a configuração versionada em
  [provider.json](../../keycloak/suap/provider.json). Ela instala o fluxo T33 de
  primeiro login, os grupos, os mappers e a importação da matrícula para o
  atributo já usado pelas contas fictícias. Em **Identity providers → suap**,
  confira o callback, o endereço de perfil `https://suap.ifrn.edu.br/api/rh/eu/`
  e, com as credenciais locais cadastradas, habilite o provedor. O binding de
  login local continua disponível para as contas fictícias.

A verificação da matrícula deve retornar `VERIFIED`, `profile_changed: false`
e `mappers_to_update: []`. `provider_enabled: true` indica que o provedor está
ativo para o teste. Em **Identity providers → suap → Mappers**, confira
`t33-suap-matricula` com `identificacao`, `matricula` e `FORCE`. Os mappers
de grupos usam `FORCE` e leem `tipo_usuario`. Se a correção anterior de papéis
ainda não tiver sido aplicada neste realm, use `--roles-only` em uma execução
separada, com o [procedimento de papéis](../../docs/infra/deploy.md#atualizar-os-papéis-suap)
e a URL e o realm locais.

## Autenticar com a conta institucional

Abra [a conta do Keycloak](http://localhost:8081/realms/argos-dev/account/) em
uma janela privada nova e escolha **Logar com SUAP**. Digite suas credenciais
somente na página oficial do SUAP. O retorno deve passar por `localhost:8081`.
Um novo login pelo broker carrega o atributo e reavalia os grupos da conta.
PostgreSQL e Keycloak bastam para verificar o cadastro e os mappers no console.

## Iniciar as aplicações para ensaios com contas fictícias

Inicie as dependências que a API local usa, a partir de `argos-infra`:

```bash
docker compose up -d postgres keycloak rabbitmq rabbitmq-init
```

No diretório irmão `argos-backend`, com Java 21:

```bash
set -a
source <(rg '^(POSTGRES_(DB|USER|PASSWORD|PORT)|RABBITMQ_(PORT|API_USER|API_PASSWORD))=' ../argos-infra/.env)
set +a
export DB_HOST=127.0.0.1 DB_PORT="$POSTGRES_PORT" DB_NAME="$POSTGRES_DB"
export DB_USERNAME="$POSTGRES_USER" DB_PASSWORD="$POSTGRES_PASSWORD"
./mvnw -pl application -am -DskipTests package
java -jar application/target/application-0.0.1-SNAPSHOT.jar --spring.profiles.active=local
```

Em outro terminal, confira `curl --fail http://127.0.0.1:8080/actuator/health`.
Para a dashboard, no diretório irmão `argos-dashboard`:

```bash
npm ci
VITE_DATA_SOURCE=api npm run dev
```

Na [dashboard local](http://localhost:5173/login), use as contas fictícias
do realm para criar sessões e conferir autorização. Para ingresso, use a conta
fictícia de participante no cliente ARGOS. O [README do cliente desktop](https://github.com/Argos-Exam-Monitor-System/argos-client/blob/998b1d950a9efd8637b9d08281128e270953488f/README.md#rodar-o-cliente-com-o-keycloak-local)
descreve como apontá-lo para o Keycloak de desenvolvimento.

## Conferir o usuário e o access token

No console administrativo local, selecione **argos-dev → Users** e procure sua
matrícula. Em **Details**, o campo `matricula` deve repetir o **Username**,
incluindo eventuais zeros à esquerda. Em **Identity provider links**, confira
o vínculo `suap`. Em **Groups**,
Aluno tem `/suap-alunos` e Docente tem `/suap-docentes`. Em **Role mapping**, mostre
também as atribuições herdadas. Aluno recebe `participante` do grupo e Docente
recebe `professor`. Atribuições administrativas existentes continuam efetivas.
Vínculos String desconhecidos ou ausentes ficam sem papel automático.

Use **Clients → Client scopes → Evaluate → Generated access token** para cada
client, `argos-client` e `argos-dashboard`, selecionando seu usuário. Confira
`matricula` como String e o papel em `realm_access.roles`.

Para conferir o access token real de `argos-dashboard`, inicie apenas o
frontend a partir de `argos-dashboard`, com Keycloak já em execução.

```bash
npm ci
VITE_DATA_SOURCE=mock npm run dev
```

Em janela privada nova, abra [http://localhost:5173/login](http://localhost:5173/login),
abra **Network**, habilite **Preserve log** e autentique pelo SUAP. Confira o
`access_token` na resposta da primeira chamada `/protocol/openid-connect/token`.
Professor entra em **Sessões**. Participante autenticado recebe **Acesso negado**
na dashboard de professores. Com a conta real, faça somente a conferência do
login e da identificação. Para testar o client público `argos-client`, o
Insomnia local também pode obter o access token com Authorization Code e PKCE
SHA-256, sem client secret, usando estes parâmetros:

| Campo | Valor |
| --- | --- |
| Authorization URL | `http://localhost:8081/realms/argos-dev/protocol/openid-connect/auth?kc_idp_hint=suap&prompt=login` |
| Access Token URL | `http://localhost:8081/realms/argos-dev/protocol/openid-connect/token` |
| Client ID | `argos-client` |
| Redirect URL | `http://127.0.0.1:18123/callback` |
| Scope | `openid profile` |

Em um terminal privado, cole o token e digite a matrícula esperada nas entradas
ocultas. Repita para cada client. O comando decodifica o payload localmente e
exibe somente o client, a conferência de igualdade e os papéis ARGOS. A API faz
a validação criptográfica e confere o emissor, a validade e o client.

```bash
python3 - <<'PY'
import base64, getpass, json

token = getpass.getpass("Access token (entrada oculta): ")
expected = getpass.getpass("Username do Keycloak (entrada oculta): ")
payload = token.split(".")[1]
claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
roles = set(claims.get("realm_access", {}).get("roles", []))
registration = claims.get("matricula")
print("Client", claims.get("azp"))
print("Matrícula textual presente e igual ao username", isinstance(registration, str) and registration == expected)
print("Papéis ARGOS", ", ".join(sorted(roles & {"participante", "professor", "coordenador"})))
PY
```

Mantenha o token apenas no ambiente local. A API usa `realm_access.roles` para
autorizar a conta. Para uma conta só com `participante`, a API permite as rotas
de participante e retorna 403 nas rotas de professor. O acesso a essas rotas é
testado com as contas fictícias.

## Validação automatizada

A T33 usa fixtures sintéticas, um PostgreSQL em tmpfs e um Keycloak por vez.
Os dois comandos testam a mesma política de grupos e mappers em realms separados
do ambiente habitual. O teste de desenvolvimento passa primeiro pela atualização
do Keycloak de 26.0.7 para 26.8.2 no mesmo banco de teste.

```bash
python3 tests/t33/runtime.py
python3 tests/t33/runtime.py --realm argos-dev
```

O ensaio descartável anterior continua disponível para conferir a geração do
callback local sem usar o SUAP real com
`python3 tools/keycloak_t33_homologation.py --smoke-test`. O procedimento para o
realm publicado está no [guia de deploy](../../docs/infra/deploy.md#atualizar-o-preenchimento-da-matrícula-suap).
