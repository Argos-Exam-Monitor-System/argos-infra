# Deploy em produção

Passo a passo do servidor do ARGOS. A organização está na decisão `INF-I8` de [docs/project/decisoes.md](../project/decisoes.md), e os requisitos na [SPEC-012](../specs/012-compose-producao-deploy.md).

## Como o servidor está organizado

```
/opt/argos/
├── argos-infra/   clone deste repositório, na versão do deploy (dono: deploy)
│   └── .env       segredos, domínio e versões (chmod 600, fora do Git)
├── deploy.log     registro de cada deploy
└── .deploy.lock   trava para um deploy esperar o outro
```

- Só o `.env` é editado à mão; o resto vem do Git.
- O código dos serviços não é clonado: o Compose constrói cada imagem direto da URL do Git, na versão do `.env` (`BACKEND_REF`, `DASHBOARD_REF`, `EVIDENCE_REF`, `REPORT_REF`).
- Os dados ficam em volumes do Docker: banco, filas, objetos, Keycloak e certificados.
- Só o Nginx publica portas (80 e 443). O firewall libera 22, 80 e 443.
- Tudo é feito como o usuário `deploy`: `sudo -iu deploy`, depois `cd /opt/argos/argos-infra`.

Os comandos abaixo usam `bash scripts/deploy.sh`, porque o arquivo foi criado pela web e ainda não tem o bit de execução.

## Primeira subida

Antes, é preciso ter:

- o domínio apontando para o IP da máquina (registro A, T50);
- os `Dockerfile`s integrados no `develop` (ou na tag) do argos-backend e do argos-dashboard;
- o realm `argos` integrado (`keycloak/realms/argos.json`, T55).

1. **Criar o `.env` a partir do exemplo e gerar as senhas no próprio servidor.** O comando troca cada valor `troque-...` por um segredo aleatório diferente, sem mostrá-lo na tela. Isso inclui as duas API keys das rotas internas:

   ```bash
   cp .env.prod.example .env && chmod 600 .env
   sed -i 's/=troque-.*/=GERAR/' .env
   while grep -q '=GERAR$' .env; do sed -i "0,/=GERAR$/s//=$(openssl rand -hex 24)/" .env; done
   ```

2. **Gerar a chave de assinatura e o segredo HMAC da API**, também no servidor e sem mostrá-los. Os dois têm formato próprio, por isso não saem do comando anterior (veja [Segredos da API](#segredos-da-api)). A chave vai numa linha só, sem as quebras do PEM, e a API aceita assim:

   ```bash
   sed -i '/=gerar-no-servidor$/d' .env
   printf 'ARGOS_SIGNING_KEY=%s\n' "$(openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 | tr -d '\n')" >> .env
   printf 'ARGOS_HMAC_SECRET=%s\n' "$(openssl rand -base64 32)" >> .env
   ```

3. **Editar o domínio e o e-mail** com `nano .env`: `ARGOS_DOMAIN` e `LETSENCRYPT_EMAIL`. Enquanto não houver tags, as versões ficam em `develop`.

4. **Emitir o certificado.** Ao rodar, você aceita os termos do Let's Encrypt para o domínio:

   ```bash
   bash scripts/deploy.sh certificado
   ```

5. **Subir tudo.** Constrói a API e a dashboard e sobe banco, filas, MinIO, Keycloak, Prometheus, Grafana, Nginx e certbot:

   ```bash
   bash scripts/deploy.sh infra develop
   ```

6. **Conferir.** `bash scripts/deploy.sh status` mostra versões e contêineres. Pelo navegador ou por `curl`:
   - `https://<domínio>/` abre a dashboard;
   - `https://<domínio>/auth/realms/argos/.well-known/openid-configuration` responde o Keycloak;
   - `https://<domínio>/api/v1/...` responde a API (401 sem token).

## Atualizar um serviço

```bash
bash scripts/deploy.sh api v1.3.0
```

Serve para `api`, `dashboard`, `evidence` e `report`. O script troca a versão no `.env`, constrói a imagem e só então recria o contêiner; se o build falhar, a versão anterior volta para o `.env` e nada é reiniciado. Banco, filas, MinIO e Keycloak não são tocados.

Mudanças do próprio infra (Compose, Nginx, Keycloak) entram por PR e sobem com `bash scripts/deploy.sh infra <tag do infra>`. Esse comando recusa rodar se houver arquivos editados à mão no servidor.

## Atualizar os papéis SUAP

O realm `argos` usa o Keycloak 26.8.2 por trás do Nginx em
`https://argos.murlok.dev/auth`. O retorno cadastrado no SUAP é
`https://argos.murlok.dev/auth/realms/argos/broker/suap/endpoint`. A importação na
subida serve para criar o realm na primeira instalação. Em um realm existente,
a atualização usa a API administrativa, com o SUAP ativo ou inativo.

O responsável pelo deploy deve executar os comandos a partir de uma cópia do
`argos-infra` que já contenha a correção, usando a credencial administrativa
autorizada. Substitua `argos-admin` se a conta master tiver outro nome.

```bash
backup_dir=$(mktemp -d)
python3 tools/keycloak_t33_native.py --url https://argos.murlok.dev/auth \
  --realm argos --username argos-admin --roles-only
python3 tools/keycloak_t33_native.py --url https://argos.murlok.dev/auth \
  --realm argos --username argos-admin --roles-only --apply \
  --backup "$backup_dir/argos-suap-roles-before.json"
python3 tools/keycloak_t33_native.py --url https://argos.murlok.dev/auth \
  --realm argos --username argos-admin --roles-only
```

O primeiro comando mostra os grupos e mappers a corrigir. Aplique depois de
conferir o plano. A última execução deve apresentar listas vazias e o mesmo valor
de `provider_enabled`. Guarde o backup privado de configuração; ele só é criado
quando há alterações. Colisões com recursos de mesmo nome que não correspondam à
política da T33 exigem revisão no console antes de aplicar. O script atua nos
grupos `suap-alunos` e `suap-docentes`, suas associações com realm roles, e nos
dois mappers correspondentes. A API do Keycloak aplica essas alterações em
execução, dispensando reinício ou reimportação.

Confirme o resultado depois de um novo login pelo provedor, consultando **Users →
Groups** e **Role mapping** com papéis herdados. Os tokens já emitidos mantêm os
papéis que tinham quando foram emitidos. Em **Clients → argos-client → Client
scopes → Evaluate**, confira `realm_access.roles` no token gerado. Se a role
estiver no usuário mas faltar no token, confira o client scope padrão `roles` e
seu mapper de realm roles antes de mexer no provedor.

Para uma instalação nova, rode primeiro a preparação versionada da T33 com o
SUAP desabilitado. Use a origem acima e a conta master nos três comandos. Preencha
as credenciais institucionais de produção no `.env` privado, com
`SUAP_ENABLED=false` durante a preparação.

```bash
backup_dir=$(mktemp -d)
python3 tools/keycloak_t33_update.py --url https://argos.murlok.dev/auth \
  --username argos-admin --prepare-profile --apply --backup "$backup_dir/profile-before.json"
python3 tools/keycloak_t33_update.py --url https://argos.murlok.dev/auth \
  --username argos-admin --env-file .env --apply --backup "$backup_dir/t33-before.json"
python3 tools/keycloak_t33_native.py --url https://argos.murlok.dev/auth \
  --username argos-admin --apply --backup "$backup_dir/t33-native-before.json"
```

Isso instala os mesmos mappers de papéis. A habilitação institucional da nova
instância segue a [T33](../specs/014-federacao-keycloak-suap.md) e o cadastro da
[T50](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/10).

## Voltar uma versão

O mesmo comando com a versão anterior, que está em `/opt/argos/deploy.log`:

```bash
bash scripts/deploy.sh api v1.2.0
```

A migração do Flyway não é desfeita: se a versão nova da API mudou o banco, voltar pode exigir uma correção para frente.

## Deploy automático por release

Modelo da `0612-deploy-release` (T56, [SPEC-051](../specs/051-deploy-automatico-por-release.md)):

1. O trabalho entra no `develop` por PR. Para publicar, abre-se o PR `develop → main` (correção urgente: `hotfix/x.y.z` a partir da `main`, com merge de volta no `develop`).
2. Na `main`, publica-se a release `vX.Y.Z` (SemVer) no GitHub, com as notas geradas automaticamente.
3. A release dispara o `deploy.yml` do repositório, que pede aprovação no environment `production` e então roda `deploy.sh <serviço> <tag>` no servidor pela chave do Actions.
4. O workflow mostra o `status` e espera até 5 min que a dashboard, o `/auth` e a API respondam; se não responderem, falha e indica como voltar.

| Repositório | Serviço |
| --- | --- |
| argos-backend | `api` |
| argos-dashboard | `dashboard` |
| argos-evidence | `evidence` |
| argos-report | `report` |
| argos-infra | `infra` |

**Voltar uma versão:** publique de novo a release anterior (Re-run do workflow dela) ou rode `bash scripts/deploy.sh <serviço> <tag anterior>` no servidor. A migration do Flyway não é desfeita.

### Configuração (uma vez)

1. **Chave do Actions**, gerada no seu computador, sem senha e só para isto:

   ```bash
   ssh-keygen -t ed25519 -N "" -C argos-deploy -f argos-deploy
   ```

2. **No servidor**, como `deploy`, acrescente a chave pública com o comando forçado (troque `AAAA...` pelo conteúdo de `argos-deploy.pub`):

   ```bash
   install -d -m 700 ~/.ssh
   echo 'command="bash /opt/argos/argos-infra/scripts/deploy-remoto.sh",restrict ssh-ed25519 AAAA... argos-deploy' >> ~/.ssh/authorized_keys
   chmod 600 ~/.ssh/authorized_keys
   ```

   Com `command=` e `restrict`, essa chave não abre shell, não faz túnel e não chega ao `sudo`: só executa o `deploy-remoto.sh`, que aceita `status` ou `<serviço> vX.Y.Z`.

3. **Identidade do servidor**, para o `known_hosts`: rode `ssh-keyscan -t ed25519 <servidor>` no seu computador e confira a impressão digital com `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` no servidor antes de usar.

4. **No GitHub**, na organização (Settings > Secrets and variables > Actions), com acesso aos cinco repositórios:
   - segredos `DEPLOY_SSH_KEY` (conteúdo de `argos-deploy`), `DEPLOY_HOST` (endereço do servidor) e `DEPLOY_KNOWN_HOSTS` (saída do passo 3);
   - variável `ARGOS_DOMAIN` (`argos.murlok.dev`).

   Depois, apague `argos-deploy` do seu computador: a chave privada fica só no GitHub.

5. **Em cada repositório** (Settings > Environments), crie o environment `production` com você como revisor obrigatório e só a `main` e as tags `v*` como origem permitida.

6. **Teste:** `ssh -i argos-deploy deploy@<servidor> status` mostra o status; `ssh -i argos-deploy deploy@<servidor>` sem comando, ou com outro comando, é recusado.

## Segredos da API

| Variável | O que é | Como gerar |
| --- | --- | --- |
| `ARGOS_SIGNING_KEY` | Chave privada EC P-256, em PEM PKCS#8, que assina o token da prova e a blacklist. A chave pública sai no JWKS (`014-Q-11`). | `openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 \| tr -d '\n'` |
| `ARGOS_HMAC_SECRET` | Segredo de onde sai a chave HMAC de cada entrega ao cliente, em base64 com pelo menos 32 bytes (`014-P-01`). | `openssl rand -base64 32` |
| `ARGOS_REPORT_DATA_API_KEY` | API key das rotas de dados da sessão (T51). | `openssl rand -hex 24` |
| `ARGOS_REPORT_RESERVATION_API_KEY` | API key da reserva da geração de relatórios (T48), diferente da anterior. | `openssl rand -hex 24` |
| `ARGOS_METRICS_API_KEY` | Chave do `/actuator/prometheus` da API (T35), enviada pelo coletor no header `X-API-Key`. A rota não passa pelo Nginx. | `openssl rand -hex 24` |

As cinco vão para a API; as duas API keys de relatório também para o Serviço de Relatórios (`0612-chaves-internas`) e a de métricas também para o coletor da T35-infra. Sem a chave ou o segredo, ou com eles inválidos, a API não sobe e o `status` não a mostra saudável. Sem as API keys, ou com as duas iguais, as rotas internas respondem 503.

**Servidor que já está no ar.** Antes do `bash scripts/deploy.sh infra <tag>` que traz estas variáveis, acrescente ao `.env` as que faltam. Cada linha só grava se a variável ainda não existir:

```bash
grep -q '^ARGOS_SIGNING_KEY=' .env || printf 'ARGOS_SIGNING_KEY=%s\n' "$(openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 | tr -d '\n')" >> .env
grep -q '^ARGOS_HMAC_SECRET=' .env || printf 'ARGOS_HMAC_SECRET=%s\n' "$(openssl rand -base64 32)" >> .env
grep -q '^ARGOS_REPORT_DATA_API_KEY=' .env || printf 'ARGOS_REPORT_DATA_API_KEY=%s\n' "$(openssl rand -hex 24)" >> .env
grep -q '^ARGOS_REPORT_RESERVATION_API_KEY=' .env || printf 'ARGOS_REPORT_RESERVATION_API_KEY=%s\n' "$(openssl rand -hex 24)" >> .env
grep -q '^ARGOS_METRICS_API_KEY=' .env || printf 'ARGOS_METRICS_API_KEY=%s\n' "$(openssl rand -hex 24)" >> .env
```

Para conferir sem mostrar os valores, liste só os nomes:

```bash
grep -oE '^ARGOS_(SIGNING_KEY|HMAC_SECRET|REPORT_DATA_API_KEY|REPORT_RESERVATION_API_KEY|METRICS_API_KEY)=' .env
```

**Trocar um segredo:**

- `ARGOS_SIGNING_KEY`: os tokens da prova já entregues deixam de valer no Serviço de Evidências, porque o JWKS passa a ter só a chave nova. A blacklist é assinada de novo na entrega seguinte. Troque sem sessão em andamento.
- `ARGOS_HMAC_SECRET`: a API deixa de conferir os eventos assinados com as chaves já entregues e grava `event_chain_broken`. Troque sem sessão em andamento.
- API keys: troque no `.env` e recrie a API e o Serviço de Relatórios juntos, com `docker compose up -d api report`. A de métricas: rode `docker compose up -d --force-recreate api prometheus` depois da troca.

## Ligar o Serviço de Evidências e o de Relatórios

A T22 e a T48 já têm implementação no `develop`. Para executar os dois serviços, configure as referências de release no `.env` e habilite os perfis da aplicação:

```bash
COMPOSE_PROFILES=evidencias,relatorios
```

Depois, `bash scripts/deploy.sh evidence <versão>` e `bash scripts/deploy.sh report <versão>`. O número de instâncias do Serviço de Relatórios fica em `REPORT_REPLICAS` (`INF-I7`).

## Atualizar a observabilidade de produção

1. Registre a revisão anterior, preserve o nome do projeto `argos` e faça o backup
   dos volumes usados pelo deploy. Para um backup consistente de Grafana/SQLite e da
   TSDB, pare os coletores durante a cópia ou use o snapshot consistente do servidor.
   Guarde o backup fora do clone, em diretório privado.
2. No `.env` do servidor, confirme `COMPOSE_FILE=compose.yaml:compose.prod.yaml`,
   `ARGOS_DOMAIN=argos.murlok.dev` e remova a entrada `observabilidade` da lista de
   `COMPOSE_PROFILES`. Preserve os perfis da aplicação que o servidor usa.
   Confira a presença de `ARGOS_METRICS_API_KEY` conforme o procedimento acima.
   Para uma instalação sem credencial inicial do Grafana, como usuário `deploy`:

   ```bash
   cd /opt/argos/argos-infra
   umask 077
   grep -q '^GRAFANA_ADMIN_USER=' .env || printf 'GRAFANA_ADMIN_USER=argos-observabilidade\n' >> .env
   grep -q '^GRAFANA_ADMIN_PASSWORD=' .env || printf 'GRAFANA_ADMIN_PASSWORD=%s\n' "$(openssl rand -hex 24)" >> .env
   chmod 600 .env
   ```

   Se houver valor vazio ou de exemplo, substitua-o no editor antes da subida.
   Para um Grafana que já usa `grafana_data`, revise as contas existentes e
   troque a senha de administrador pela UI autenticada. Alterar a senha inicial
   no `.env` só vale para a criação do banco do Grafana.

3. Se Evidências já estiver em produção sem volume no diretório de estado,
   migre o registro SQLite **antes** de publicar a release do infra. Verifique o
   mount com `docker inspect --format '{{range .Mounts}}{{println .Name .Destination}}{{end}}' "$(docker compose ps -q evidence)"`.
   Se o volume `argos_evidence_state` já estiver montado nesse caminho, preserve-o.
   Se houver outro volume ou outro diretório configurado, adapte o backup à origem
   efetiva. Para a instalação T22 com estado na camada do contêiner:

   ```bash
   evidence_id=$(docker compose ps -q evidence)
   test -n "$evidence_id" && evidence_image=$(docker inspect --format '{{.Image}}' "$evidence_id")
   backup=$(mktemp -d "$HOME/argos-evidence-state.XXXXXX")
   docker compose stop evidence
   docker cp "$evidence_id:/var/lib/argos-evidence/." "$backup"
   docker volume create argos_evidence_state
   docker run --rm --network none --user root --entrypoint sh \
     --mount type=volume,src=argos_evidence_state,dst=/var/lib/argos-evidence \
     --mount "type=bind,src=$backup,dst=/backup,readonly" "$evidence_image" -ec '
       state=/var/lib/argos-evidence
       test -z "$(ls -A "$state")"
       cp -a /backup/. "$state/"
       chown -R argos:argos "$state"
       chmod 700 "$state"
     '
   ```

   Execute em janela de manutenção. A cópia inclui SQLite e arquivos auxiliares
   e fica como backup privado. Se a cópia ou a importação falhar, interrompa o deploy
   e retome o contêiner anterior com `docker compose start evidence`.
   Em primeira instalação, a imagem inicializa o volume vazio.

4. Depois da revisão e integração, use a release de infra aprovada pelo workflow
   T56 ou execute `bash scripts/deploy.sh infra <tag-revisada>`. Em composições
   explícitas, o equivalente de subida é
   `docker compose --env-file .env -f compose.yaml -f compose.prod.yaml up -d`.
   O arquivo de produção seleciona o Nginx em 80/443 e reaproveita o certificado
   do domínio. A mudança não requer registros DNS ou emissão de certificado.
5. Rode `docker compose config --quiet`, `docker compose ps -a` e
   `docker compose exec -T nginx nginx -t`. Confira os alvos pelo
   [acesso administrativo ao Prometheus](observability.md#produção). No navegador,
   acesse `https://argos.murlok.dev/grafana/`, confira login, dashboard
   `argos-overview`, autorização por conta e ausência de acesso anônimo. Valide as
   rotas anteriores de dashboard, API, Keycloak e SSE com o roteiro da T34.
   `/prometheus/`, `/metrics`, `/actuator/prometheus` e
   `/api/v1/internal/` devem retornar 404 no proxy público. Restrinja o uso ao
   tráfego operacional autorizado.

### Rollback da observabilidade

- Para conter falha nos coletores, execute `docker compose stop grafana prometheus`.
  Os dados permanecem nos volumes. Se o proxy também precisar voltar, publique uma
  revisão de infra que restaure o template Nginx da versão anterior.
- Se Evidências já estiver gravando no novo volume, mantenha o mount
  `evidence_state:/var/lib/argos-evidence` nessa revisão de rollback. Isso preserva
  o registro atualizado mesmo se o deploy recriar o contêiner. Antes da primeira
  migração do registro, pode-se voltar diretamente com
  `bash scripts/deploy.sh infra <tag-anterior>`. Se a versão anterior usa o perfil
  legado de observabilidade e os operadores ainda precisam dos coletores, restaure
  a entrada correspondente no `.env`.
- Em qualquer caminho, mantenha `COMPOSE_PROJECT_NAME=argos` e os volumes. Verifique
  saúde, logs e as rotas da aplicação antes de reabrir a janela de operação.

## Logs e espaço em disco

```bash
docker compose logs -f --tail=100 api
docker system df
```

Os logs dos contêineres são limitados pelo Docker (10 MB por arquivo, 3 arquivos). As imagens antigas ficam para o rollback; para liberar espaço, apague só imagens sem uso e o cache de build, nunca volumes:

```bash
docker image prune -a --filter "until=168h"
docker builder prune --keep-storage 5GB
```

## Segurança

- O `.env` tem `chmod 600` e pertence ao `deploy`. Os segredos são gerados no servidor e não passam por chat, issue ou repositório.
- O root não entra por SSH; o acesso é pelo usuário `argos`, com `sudo`.
- As rotas `/api/v1/internal/` respondem 404 no proxy; só o Serviço de Relatórios as usa, pela rede interna.
- O console de administração do Keycloak fica em `https://<domínio>/auth/admin`. Restringir esse caminho fica para depois do primeiro deploy.
