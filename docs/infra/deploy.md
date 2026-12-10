# Deploy e operação em produção

O procedimento segue `INF-I8` e a T34. O servidor precisa de Linux, Git, Docker Engine com Compose 2.24.4 ou posterior, Bash, `flock`, OpenSSL e acesso ao GitHub e aos registries das imagens-base. A decisão `INF-I1` registra pelo menos 4 GB de RAM, com preferência por 8 GB. Reserve capacidade em disco para builds, logs e volumes persistentes. [Decisões](../project/decisoes.md) · [SPEC-012](specs/012-compose-producao-deploy.md)

Em `/opt/argos/argos-infra`, mantenha o clone da versão aprovada, de propriedade do usuário `deploy`. Execute os comandos abaixo nesse diretório como `deploy`, com acesso ao Docker. O script exige `.env` com permissão `600` e usa uma trava em `/opt/argos/.deploy.lock`. O registro de mudanças fica em `/opt/argos/deploy.log`.

## Primeira instalação

1. Aponte o DNS do domínio aprovado na T50 para o servidor. O registro da validação publicada da T34 usa `argos.murlok.dev`. [Evidência NFR-01 na issue #12](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/12) Garanta acesso público às portas 80 e 443 do Nginx para HTTP, HTTPS e o desafio ACME. Mantenha o acesso SSH administrativo conforme as regras do servidor.
2. Use a versão aprovada do clone e crie o `.env`, preservando qualquer configuração preexistente.

   ```bash
   cp -n .env.prod.example .env
   chmod 600 .env
   ```

3. Preencha `ARGOS_DOMAIN` com o nome DNS, sem esquema nem caminho, e `LETSENCRYPT_EMAIL` com a caixa de contato da operação. Mantenha `COMPOSE_FILE=compose.yaml:compose.prod.yaml` e o nome do projeto estável. Defina `BACKEND_REF`, `DASHBOARD_REF`, `EVIDENCE_REF` e `REPORT_REF` com tags aprovadas ou SHAs completos. O Compose constrói as quatro imagens de aplicação no servidor diretamente do Git, conforme os perfis ativos.
4. Substitua as credenciais fictícias de PostgreSQL, Keycloak, RabbitMQ, MinIO e Grafana. Use valores próprios por identidade e preencha os [segredos da API](#segredos-da-api). Configure os [perfis de produção](#perfis-de-produção) de acordo com os serviços aprovados para a instalação.
5. Valide e emita o certificado antes de subir a stack. No último comando, use a tag ou SHA aprovado da infraestrutura.

   ```text
   docker compose config --quiet
   bash scripts/deploy.sh certificado
   bash scripts/deploy.sh infra <ref-aprovada>
   ```

O script usa o Nginx de bootstrap para responder ao desafio HTTP do Certbot via webroot. Depois da emissão, sobe Nginx e Certbot. O proxy redireciona HTTP para HTTPS, com exceção do desafio ACME. O job tenta renovar a cada 12 h e o Nginx recarrega a cada 6 h para ler o certificado renovado. Preserve os volumes `letsencrypt` e `certbot_www`.

## Perfis de produção

| Perfil | Comportamento |
| --- | --- |
| `evidencias` | Inclui o Serviço de Evidências, destino da rota `/evidence` do proxy com limite de 3 MB. O volume `evidence_state` preserva o journal em `/var/lib/argos-evidence`. Para atualizar instalações anteriores, siga a [migração do journal](#atualizar-a-observabilidade-de-produção). |
| `relatorios` | Inclui o Serviço de Relatórios com consumidor ligado e quantidade definida por `REPORT_REPLICAS`. Revise as pendências de limpeza do bucket temporário e recuperação de falhas antes de ativar. |

Prometheus e Grafana iniciam por padrão. Acesse o Grafana autenticado em `https://<domínio>/grafana/` e consulte os procedimentos administrativos no [guia de observabilidade](observability.md#produção).

Configure os perfis aprovados em `COMPOSE_PROFILES`, separados por vírgula. O perfil `certificado` é de uso temporário do script. O realm `argos` de produção é importado sem as contas fictícias de desenvolvimento. A integração SUAP tem instalação e ativação administrativas separadas. [Procedimento T33](../../tests/t33/README.md) · [Operação do armazenamento temporário](operacao.md#finalização-e-limpeza-de-temporários-da-t48)

## Segredos da API

| Variável | Formato e uso |
| --- | --- |
| `ARGOS_SIGNING_KEY` | Chave privada EC P-256 em PEM PKCS#8, em uma linha. Assina o token da prova e a blacklist. Gere com `openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 \| tr -d '\n'`. |
| `ARGOS_HMAC_SECRET` | Base64 com pelo menos 32 bytes, derivação HMAC por entrega. Gere com `openssl rand -base64 32`. |
| `ARGOS_REPORT_DATA_API_KEY`, `ARGOS_REPORT_RESERVATION_API_KEY` | Valores distintos para dados e reserva. Gere cada valor com `openssl rand -hex 24`. O Compose fornece ambos ao Backend e a Relatórios. |
| `ARGOS_METRICS_API_KEY` | Valor próprio para o scrape autenticado da API. Gere com `openssl rand -hex 24`. |

Gere e grave os valores diretamente no arquivo protegido do servidor. Planeje rotação da assinatura ou do HMAC fora das sessões em andamento, pois tokens e chaves em uso dependem deles. Após trocar as chaves das rotas internas, recrie a API e Relatórios juntos com `docker compose up -d api report`. Para trocar a chave de métricas, rode `docker compose up -d --force-recreate api prometheus`.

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

Isso instala os mappers de papéis e de matrícula. A habilitação institucional da nova
instância segue a [T33](specs/014-federacao-keycloak-suap.md) e o cadastro da
[T50](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/10).

## Atualizar o preenchimento da matrícula SUAP

Na raiz do `argos-infra` atualizado na VPS, use a conta master autorizada.
Troque `argos-admin` se a conta tiver outro nome. Cada invocação lê a senha
administrativa com entrada oculta.

```bash
(umask 077 &&
 install -d -m 700 "$HOME/.local/state/argos/keycloak-backups" &&
 backup_dir=$(mktemp -d "$HOME/.local/state/argos/keycloak-backups/suap-matricula.XXXXXXXX") &&
 python3 tools/keycloak_t33_native.py --url https://argos.murlok.dev/auth \
   --realm argos --username argos-admin --matricula-only &&
 python3 tools/keycloak_t33_native.py --url https://argos.murlok.dev/auth \
   --realm argos --username argos-admin --matricula-only --apply \
   --backup "$backup_dir/argos-suap-matricula-before.json" &&
 python3 tools/keycloak_t33_native.py --url https://argos.murlok.dev/auth \
   --realm argos --username argos-admin --matricula-only --verify &&
 printf 'Diretório privado de backup: %s\n' "$backup_dir")
```

O dry-run mostra se o mapper ou o User Profile precisa de atualização. A
aplicação salva a configuração afetada em arquivo `0600` quando há mudanças e
confere o resultado na API. A verificação final deve retornar `VERIFIED`,
`provider_enabled: true`, `profile_changed: false` e `mappers_to_update: []`.
O realm permanece em execução durante a atualização.

No [console administrativo](https://argos.murlok.dev/auth/admin/master/console/),
selecione **argos → Identity providers → suap → Mappers** e confira
`t33-suap-matricula`, com origem `identificacao`, destino `matricula` e
`FORCE`. Em **Realm settings → User profile**, a edição de `matricula` deve
estar reservada ao administrador.

Quem já tem conta federada deve iniciar um novo login pelo SUAP, por exemplo,
em uma janela privada nova. Em **Users → Details** do usuário, confira se o
campo `matricula` contém o mesmo texto do **Username**. Em **Identity provider
links**, confira `suap` e em **Groups** e **Role mapping** os grupos e papéis
herdados. Em **Clients → argos-client** e **Clients → argos-dashboard**, use
**Client scopes → Evaluate → Generated access token** com o usuário selecionado
para conferir `matricula` como String.

## Saúde e logs

```bash
bash scripts/deploy.sh status
docker compose ps -a
docker compose logs --tail=100 api nginx certbot
```

Confirme serviços esperados em execução, healthchecks saudáveis onde definidos e ambos os jobs de provisionamento com código 0. A saúde da API e de Relatórios é verificada na rede do contêiner. Na borda, substitua o domínio e valide o HTTP 301, o HTTPS da Dashboard, o emissor OIDC e a resposta 401 da API sem token. Esses checks reproduzem os alvos públicos do workflow de deploy.

```text
curl -sSI http://<domínio>/
curl -fsS -o /dev/null https://<domínio>/
curl -fsS https://<domínio>/auth/realms/argos/.well-known/openid-configuration
curl -fsS -D - https://<domínio>/.well-known/jwks.json
curl -sS -o /dev/null -w '%{http_code}\n' https://<domínio>/api/v1/sessions
```

O JWKS da API deve responder HTTP 200 sem token, com `Content-Type: application/json`
e um objeto JSON contendo o array `keys` com a chave pública vigente. HTML da
dashboard nesse endereço indica roteamento incorreto. A rota exata
`/.well-known/jwks.json` vai à API sem acrescentar `/api` ao caminho, conforme
[identidade e acesso](../project/contratos/identidade.md#token-da-prova) (`API-Q-07`).
Ela é distinta do JWKS do Keycloak, usado na autenticação OIDC.

Valide também o login e os fluxos dos perfis ativos conforme o [Plano de Testes](../project/testes/plano-de-testes.md). O Nginx reserva a entrada pública às rotas previstas, impede acesso público direto a métricas e rotas internas da API e mantém SSE sem buffer. O console do Keycloak depende da autenticação administrativa. Consulte a [política de logs](observability.md#logs) para rotação e acesso.

## Atualizações e rollback

1. Registre refs ativas, saúde e janela de manutenção. Verifique compatibilidade das migrações e confirme com a operação o backup aplicável.
2. Para atualizar um componente, execute `bash scripts/deploy.sh <api|dashboard|evidence|report> <ref-aprovada>`. O script troca a ref no `.env`, constrói a imagem e recria só o serviço solicitado. Se o build falhar, a ref anterior volta para o arquivo.
3. Para atualizar a própria infraestrutura, execute `bash scripts/deploy.sh infra <ref-aprovada>` a partir de um clone limpo. O script atualiza o checkout e reconcilia a stack. Verifique saúde e logs após cada atualização.
4. Para voltar, use o mesmo comando com a ref anterior registrada em `deploy.log`. Se houve migração Flyway ou mudança incompatível de estado, trate a reversão do banco separadamente com a equipe. Voltar a imagem não reverte a migração.

A T56 descreve a publicação por release semântica e aprovação no environment `production`. O workflow reutilizável encaminha a ordem por SSH restrito, consulta o status e verifica HTTPS. Para configurar uma instalação, use uma chave dedicada com comando forçado, verifique a impressão digital SSH do servidor e registre `DEPLOY_SSH_KEY`, `DEPLOY_HOST` e `DEPLOY_KNOWN_HOSTS` nos segredos autorizados. Configure `ARGOS_DOMAIN` e a aprovação do environment `production`. Confirme a presença do workflow no repositório e na ref da release antes de depender da automação. [SPEC-051](specs/051-deploy-automatico-por-release.md) · [Workflow](../../.github/workflows/deploy-servico.yml)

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

## Backup e volumes

Preserve PostgreSQL, RabbitMQ, MinIO, Keycloak, Prometheus, Grafana e certificados ao operar o Compose. Use `docker compose stop` se precisar interromper a stack sem remover contêineres, ou `docker compose down` para preservar volumes nomeados durante a desmontagem. Mantenha o mesmo nome de projeto para reusar os volumes.

O repositório registra backups administrativos específicos da [T33](../../tests/t33/README.md) e da [T55](../../tests/t55/README.md). A auditoria não encontrou um procedimento versionado completo de backup, periodicidade e restauração da instalação. Valide esses pontos com a operação antes de mudanças de estado.
