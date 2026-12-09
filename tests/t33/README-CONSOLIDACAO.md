> Roteiro histórico anterior à revisão nativa. Os comandos da SPI antiga não
> implementam a política atual de email. Consulte README.md e HOMOLOGACAO.md.

> **Registro histórico.** O [roteiro T33](README.md) contém o procedimento atual com o broker nativo. Esta consolidação registra as versões e abordagens avaliadas durante a implementação.

# T33 — Testes, administração e Insomnia

**SPI complementar implementada e testada; federação institucional real BLOCKED.**
Cadastro ativo, Confidential/Code, **No OIDC support** e callback exato estão
confirmados pelo responsável. Configuração candidata segue `/api/rh/eu/`, scopes `identificacao email` e os
campos do Swagger. Sua aceitação OAuth2, método confidencial e ID estável serão
validados na homologação; isso não impede executar os componentes técnicos. Instalação permanece OFF; ativação tem
comando separado e exige contrato validado e autorização explícita da equipe.
A simulação não aprova casos oficiais. Executar na raiz de `argos-infra`.

[Auditoria](AUDITORIA.md), [resultados](RESULTADOS.md),
[relatório](RELATORIO.md), [homologação em 19 etapas](HOMOLOGACAO.md),
[contrato/coleta controlada](CONTRATO-SUAP.md),
`../../keycloak/suap-mapper/README.md` (removido; referência histórica),
[SPEC-014](../../docs/infra/specs/014-federacao-keycloak-suap.md).

## Validação local sem credenciais reais

```bash
python3 tests/t33/check_config.py
python3 tests/t33/test_contract_tools.py
python3 tests/t55/check_realms.py
env -i PATH="$PATH" HOME="$HOME" docker compose --env-file .env.example -f compose.yaml config --quiet
env -i PATH="$PATH" HOME="$HOME" ARGOS_DEV_PASSWORD=ci-only-fake-password docker compose --env-file .env.example -f compose.yaml -f compose.override.yaml config --quiet
env -i PATH="$PATH" HOME="$HOME" docker compose --env-file .env.prod.example -f compose.yaml -f compose.prod.yaml --profile '*' config --quiet
for file in keycloak/realms/*.json keycloak/suap/*.json rabbitmq/definitions.json; do
  jq -se 'length == 1 and (.[0] | type == "object")' "$file" >/dev/null || exit 1
done
bash -n scripts/deploy.sh
if command -v shellcheck >/dev/null 2>&1; then
  shellcheck scripts/*.sh
else
  docker run --rm -v "$PWD/scripts:/scripts:ro" koalaman/shellcheck:v0.11.0 /scripts/deploy.sh
fi
git diff --check
```

Esperado: 8 testes de preparação T33, 15 de contrato/coletor/isolamento e 5 T55 `OK`;
demais comandos retornam 0. O teste do coletor usa TLS em loopback, respostas
sintéticas e OpenSSL; não acessa SUAP nem altera DNS/CA do sistema.
`check_realms.py` usa o commit `e2b2c30`: obter esse histórico em clones rasos.
Compose não inicia serviços nem lê o `.env` habitual. O bloco `Validar configuração
do Nginx` do workflow reproduz `nginx -t` com certificados fictícios.

Runtime requer Docker/Compose, Python 3 e `cryptography==46.0.5` (já usado pela T55).
Se faltar, criar virtualenv fora do repositório:

```bash
python3 -m venv /tmp/argos-t33-venv
/tmp/argos-t33-venv/bin/pip install 'cryptography==46.0.5'
docker build --tag argos-keycloak:26.8.2-t33.3 keycloak
/tmp/argos-t33-venv/bin/python tests/t33/runtime.py
T55_KEYCLOAK_IMAGE=argos-keycloak:26.8.2-t33.3 /tmp/argos-t33-venv/bin/python tests/t55/runtime.py
# Baseline sem SPI, preservada:
/tmp/argos-t33-venv/bin/python tests/t55/runtime.py
```

Build esperado: nove testes Java aprovados e imagem local fixa. Dependências e
bases por digest estão no Dockerfile/POM; build reproduzível e SHA em
[consolidacao-build-final.json](consolidacao-build-final.json).
Esperado T33: `mapper-spi-oauth2-sintetico=PASS`, `suite-t33=PASS`,
`official_tests=BLOCKED`, `activation=BLOCKED`.
T55: `suite=PASS`; inatividade continua `A EXECUTAR` sem `--idle-seconds 1860`.
Regressões na versão nova podem revelar diferenças de perfil: consultar resultados,
sem reutilizar a execução histórica como evidência nova.

```bash
python3 tests/t33/runtime.py --fail-after-start
```

Esperado: **retorno 1**, falha controlada, `limpeza=PASS` e nenhum contêiner/rede
próprios. Não é aprovação da suíte funcional. O executor usa nome aleatório,
credenciais sintéticas, portas loopback, `--env-file /dev/null` e tmpfs, sem volumes
persistentes. Testa upgrade no mesmo banco isolado. Salva logs privados antes de
`down`, sem `-v` ou prune. SIGTERM/SIGINT entram na finalização; SIGKILL/reinício do
host exigem inspeção manual pelo project name impresso. T55 remove contêineres/rede
e preserva seus volumes. CI guarda somente JSONL anonimizado no artefato
`t33-runtime-evidence`; nunca usa contas SUAP reais.

## Desenvolvimento e demonstração

Se não existir `.env`, prepará-lo conforme README e preencher `ARGOS_DEV_PASSWORD`
com a senha fictícia documentada lá. Não sobrescrever um `.env` existente:

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps -a
```

Esperado: serviços locais saudáveis, jobs `Exited (0)`, realm `argos-dev` em
`http://localhost:8081/realms/argos-dev`, versão 26.0.7 e seis contas fictícias.
SUAP não é instalado nesse realm. A demonstração não comprova autenticação
institucional. Ao terminar, `docker compose stop` preserva o ambiente habitual.

## Cadastro institucional — responsável T50

O formulário de edição confirmado pelo responsável mostra ARGOS **ativo**,
**Confidential / Authorization Code**, Algorithm **No OIDC support** e o callback
exato abaixo. Essas pendências estão resolvidas; não repetir o cadastro nem
alterar o protocolo para contornar mappers. O formulário não exibe os escopos;
contrato de perfil e login real continuam sem comprovação.

Manter o Client Secret somente no ambiente privado do servidor. Abrir a edição
do cadastro existente em [Minhas Aplicações SUAP](https://suap.ifrn.edu.br/api/)
somente para consultar parâmetros pendentes, sem compartilhar credenciais:

| Campo | Valor/ação |
| --- | --- |
| Nome | ARGOS |
| Ativo / Client Type / Grant | Confirmados na captura: ativo / Confidential / Authorization Code |
| Algorithm | Confirmado: **No OIDC support**; broker OAuth2 nativo |
| Redirect URI | Confirmada: `https://argos.murlok.dev/auth/realms/argos/broker/suap/endpoint`, exata, sem wildcard |
| Authorization URL | Confirmar `https://suap.ifrn.edu.br/o/authorize/` |
| Token URL | Confirmar `https://suap.ifrn.edu.br/o/token/` |
| Perfil | Candidato consolidado: `/api/rh/eu/`, sem parâmetros, OAuth2TokenAuth Bearer documentado; aceitação do token Code desta aplicação a validar |
| Escopos | Candidatos configuráveis `identificacao email`; autorização/mínimo efetivo a comprovar no ensaio |
| Autenticação confidencial | Confirmar `client_secret_post` ou `client_secret_basic`; post no template é preparatório, não confirmação do cadastro |
| ID institucional | Confirmar campo imutável/não reutilizado; cliente antigo usa `identificacao`, sem garantia documentada de estabilidade |
| Vínculos | Confirmar nomes/tipos JSON, enumerações e campo institucional de atuação; a instituição indica a atuação em vínculos simultâneos |

OpenAPI inclui dados pessoais desnecessários: não copiar perfil completo para
atributos/logs. Guardar somente esquema e fixture inteiramente sintética revisada.
HTTP 401/403 ou documentação pública não comprovam autorização de escopos.
O [procedimento controlado](CONTRATO-SUAP.md) detalha confirmação institucional e
coletor local Code+state com callback exato e TLS, imprimindo somente estrutura e
enums conhecidos. Esse ensaio real não foi executado pelo agente.

Endereços ARGOS confirmados pelo proxy/discovery em 06/12/2026:

```text
Issuer:    https://argos.murlok.dev/auth/realms/argos
Discovery: https://argos.murlok.dev/auth/realms/argos/.well-known/openid-configuration
Callback:  https://argos.murlok.dev/auth/realms/argos/broker/suap/endpoint
Dashboard: https://argos.murlok.dev/login
```

```bash
curl --fail --silent --show-error https://argos.murlok.dev/auth/realms/argos/.well-known/openid-configuration | jq '{issuer,authorization_endpoint,token_endpoint,jwks_uri}'
```

Esperado: 200 e issuer exato acima. Não comprova login ou saída do servidor ao SUAP.

## Servidor — somente administrador autorizado

**Não executado na produção.** Trabalhar em manutenção, com versão revisada do
infra e acesso master comprovado. Se o PR #50 restringir administração por túnel,
usar o acesso desse procedimento; não reabrir o proxy. Não confundir URL
administrativa com issuer público. Nos comandos, substituir a URL administrativa
se o acesso autorizado exigir túnel.

`--import-realm` ignora `argos` existente. `keycloak/suap/` contém patches, não um
terceiro realm. Em instalação nova, aplicar o mesmo roteiro antes de liberar as
aplicações: importação T55 sozinha não exige SUAP.

### Backup e perfil antes do upgrade

Manter aplicações em manutenção. Encerrar somente Keycloak para backup consistente;
PostgreSQL também atende outros serviços. Com Compose de produção selecionado:

```bash
cd /opt/argos/argos-infra
umask 077
backup_dir="/opt/argos/backup-t33-$(date +%Y%m%d-%H%M%S)"
mkdir "$backup_dir"
docker compose stop keycloak
docker compose exec -T postgres sh -ec 'pg_dump -U "$POSTGRES_USER" -d "$KEYCLOAK_DB_NAME" -Fc' > "$backup_dir/keycloak.dump"
test -s "$backup_dir/keycloak.dump"
docker compose start keycloak
```

Esperado: dump não vazio e retorno 0; validar restauração em banco isolado antes
da mudança. Guardar imagem/infra anterior, `.env`, temas/extensões com acesso
restrito. `pg_dump` não inclui roles PostgreSQL: preservá-las no backup operacional.

Ainda em 26.0.7, preparar o User Profile, sem criar provider/fluxos:

```bash
python3 tools/keycloak_t33_update.py --url https://argos.murlok.dev/auth --username argos-admin --prepare-profile
python3 tools/keycloak_t33_update.py --url https://argos.murlok.dev/auth --username argos-admin --prepare-profile --apply --backup "$backup_dir/profile-before.json"
```

Esperado: `DRY-RUN` e depois `APPLIED`. Matrícula declarada; identidade, nome e
email editáveis somente por admin; atributos/grupos/validações não relacionados
preservados. Senha master solicitada sem eco. Não habilitar atributos livres.

Após conferir backup e perfil, instalar a versão revisada do infra e recriar
somente Keycloak na imagem ARGOS com SPI e base fixa 26.8.2:

```bash
docker compose --env-file .env -f compose.yaml -f compose.prod.yaml config --quiet
docker compose --env-file .env -f compose.yaml -f compose.prod.yaml build keycloak
docker compose --env-file .env -f compose.yaml -f compose.prod.yaml up -d --no-deps keycloak
docker compose ps keycloak
```

Esperado: migração completa/saúde, discovery correto, usuários/vínculos/roles/
credenciais/clients/chaves/matrícula preservados. Desenvolvimento continua 26.0.7.

### Credenciais e aplicação idempotente do Plano B

Somente no servidor, no `.env` privado (`chmod 600`):

```dotenv
SUAP_ENABLED=false
SUAP_CLIENT_ID=
SUAP_CLIENT_SECRET=
```

Deixar ambos vazios enquanto não disponíveis. O Client ID recebido deve ser
configurado com o Client Secret somente no servidor, em uma linha, opcionalmente
entre aspas simples; não preencher os exemplos versionados. O script lê
só `SUAP_*` literalmente, sem executar shell nem expandir `$`. O secret fica na
configuração administrativa do IdP/banco Keycloak, não nos clients públicos.
Proteger banco e backups: isso não equivale a criptografia do secret ou cofre.

```bash
python3 tools/keycloak_t33_update.py --url https://argos.murlok.dev/auth --username argos-admin --env-file .env
python3 tools/keycloak_t33_update.py --url https://argos.murlok.dev/auth --username argos-admin --env-file .env --apply --backup "$backup_dir/realm-before-t33.json"
```

Esperado: `DRY-RUN` / `APPLIED`, `provider_enabled=false`, `activation=BLOCKED`.
Cada aplicação exige backup novo e nunca sobrescreve evidência. Repetição com
outro caminho preserva IDs e não duplica provider/fluxos. Se SUAP_* não forem
fornecidas na repetição, credenciais previamente aplicadas são preservadas. Alias
sem o marcador de gerenciamento da ferramenta nunca é sobrescrito. Alias ocupado, client
com override, outro IdP ativo ou provider/mappers existentes divergentes provocam
recusa para revisão humana. Operação não é transação entre recursos: inspecionar
estado parcial antes de repetir. O script não reimporta nem apaga realms.

No painel **argos → Identity providers → SUAP**, conferir OAuth v2, alias `suap`,
Enabled OFF, Trust Email OFF, Store Tokens OFF, First Login Flow
`t33-primeiro-login`, callback exato. Browser flow `t33-institucional`: somente
redirector REQUIRED para SUAP, sem cookie/formulário local. Primeiro login: Create
User If Unique REQUIRED, sem auto-link por email. Master permanece separado.

**Sessões antigas:** trocar browser flow não invalida tokens/refresh existentes.
Na transição aprovada, revogar sessões online/offline e definir Not Before. A API
valida JWT offline e não consulta esse Not Before. Manter aplicações em manutenção
por pelo menos o maior prazo de access token antigo ainda válido (5 h na T55,
mais tolerância de relógio efetiva), ou aprovar bloqueio/revogação nos consumidores
em tarefa própria. Inventariar overrides maiores antes de calcular a janela.
Trocar fluxo/desativar usuário não basta para declarar TRN-05 PASS.

## Plano A — SPI complementar instalada separadamente, ainda OFF

O broker OAuth2 nativo executa o fluxo Code/state e obtém o perfil sem ID token.
A SPI `argos-suap-profile-v1` valida ID/matrícula/nome/email antes da criação,
protege a identidade e sincroniza matrícula/nome/email/vínculo. O protocol mapper
existente emite `matricula` String. Ver `../../keycloak/suap-mapper/README.md` (removido; referência histórica).

Aluno recebe participante e servidor recebe professor por grupos reservados da
federação. Mudança/ausência/desconhecimento de vínculo remove somente essas
associações; roles administrativas diretas e outros grupos são preservados.
Coordenador vem exclusivamente do administrador. Para vínculo simultâneo, **a
instituição indica o vínculo de atuação** por campo do perfil institucional;
sem indicação válida, nenhuma concessão automática. Parâmetros do cliente e campos
arbitrários de roles não concedem privilégios. O nome real desse campo é pendente.

Após preparar o Plano B, usar `tools/keycloak_t33_federation.py` conforme o
[roteiro de instalação e ativação](README.md#servidor--somente-administrador-autorizado).
Ele instala grupos/mapper e configuração revisada mantendo OFF, com dry-run e
backup. Provisório/sintético nunca satisfaz a ativação: o comando separado exige
contrato institucional, evidências, `--activate`, referência de autorização e
`SUAP_ENABLED=true` privado. Nenhuma ativação institucional foi executada.
O preparador `keycloak_t33_update.py` mantém sua recusa de ativação e não deve ser
reaplicado sobre o provider com mapper; usar o novo instalador nessa etapa.

Plano A: solução técnica passou com Keycloak real/perfil sintético. Compatibilidade
com a resposta autorizada do SUAP só poderá ser afirmada após contrato real e
ensaio controlado. Se o formato confirmado exigir alteração, revisar mapper,
contrato e fixtures antes de ativar. Não preencher confirmações fictícias. O [roteiro de homologação](HOMOLOGACAO.md)
permite executar o ensaio isolado com candidatos e sem habilitar produção.
Plano B preservado: demonstração em `argos-dev` e provider preparado/OFF. Depois
de aplicar o fluxo na produção, novos logins ficam indisponíveis enquanto SUAP
está OFF, sem fallback local. Planejar manutenção e transição de sessões antigas.

## Testes reais e Insomnia — A EXECUTAR depois do Plano A

Dashboard: abrir `https://argos.murlok.dev/login` em sessão nova. Professor deve
ir ao SUAP e voltar a `/sessoes`; participante não ganha acesso à dashboard.
Desktop: configurar `ARGOS_KEYCLOAK_ISSUER=https://argos.murlok.dev/auth/realms/argos`,
login no navegador do sistema e callback loopback dinâmico. Esperado: token apenas
em memória, aviso de monitoramento/ingresso liberados (CT-003).

Insomnia usa Authorization Code + PKCE S256, **Client Secret vazio**. O secret
confidencial pertence apenas ao broker→SUAP. O roteiro local do backend
`docs/testing/027-auditoria-insomnia.md` (somente leitura) já descreve captura na
janela interna do Insomnia 12.5, com **Use Default Browser desligado** para manter
o redirect cadastrado. Sua execução manual segue A EXECUTAR.

| Campo | Professor/coordenador | Participante |
| --- | --- | --- |
| Grant | Authorization Code, PKCE SHA-256 | igual |
| Authorization URL | `https://argos.murlok.dev/auth/realms/argos/protocol/openid-connect/auth?prompt=login` | igual |
| Access Token URL | `https://argos.murlok.dev/auth/realms/argos/protocol/openid-connect/token` | igual |
| Client ID | `argos-dashboard` | `argos-client` |
| Redirect URL | `https://argos.murlok.dev/sessoes` | `http://127.0.0.1:18123/callback` |
| Scope Keycloak | `openid profile` (não são escopos SUAP) | igual |
| Secret | vazio | vazio |

Clicar **Fetch Tokens**, autenticar no SUAP e inspecionar localmente o access token.
Não cadastrar callback externo do Insomnia nem ampliar Redirect URIs. Se política
SUAP/versão do Insomnia impedir janela interna, registrar BLOCKED e usar tokens
obtidos pelos clients aprovados, sem alterar autenticação para facilitar teste.
Guardar tokens somente no ambiente privado/local durante o ensaio, sem sincronizar
ou exportar valores; limpar ao terminar. Não usar decodificadores públicos.

Conferir assinatura no JWKS, issuer, `azp`, `sub`, `matricula` String e
`realm_access.roles`. Nome/email apenas no ambiente autorizado. Em sessão nova,
`exp-iat` esperado 18000 no desktop e 300 na dashboard sem override. Decodificar
Base64 não valida assinatura. Coordenador recebe também professor pelo administrador.

No Insomnia: `base_url=https://argos.murlok.dev`, variáveis privadas de token por
papel e IDs da sessão/participação/conexão obtidos das respostas. Auth Bearer
Token; nunca token na URL. Caminhos conferidos no OpenAPI local do backend:

| Requisição | Token | Esperado |
| --- | --- | --- |
| `GET {{base_url}}/api/v1/sessions` | nenhum | 401 |
| `GET {{base_url}}/api/v1/sessions` | professor | 200, sessões próprias |
| `GET {{base_url}}/api/v1/sessions` | participante | 403 |
| `GET {{base_url}}/api/v1/coordination/sessions` | professor | 403 |
| `GET {{base_url}}/api/v1/coordination/sessions` | coordenador administrativo | 200, consulta institucional |
| `POST {{base_url}}/api/v1/enrollments` | participante | 201, pending e IDs retornados |
| `GET {{base_url}}/api/v1/sessions/{{session_id}}/participations` | professor dono | 200, identidade associada |

Criar sessão de ensaio autorizada na dashboard e usar o código real, sem inventar
IDs. Corpo de ingresso `application/json` no Insomnia:

```json
{
  "code": "SUBSTITUIR_PELO_CODIGO_DA_SESSAO",
  "computer_id_hash": "5f2b9c8e4a1d7f3b6e0c9a8d2f4b1e7c3a6d9f0b2e5c8a1d4f7b0e3c6a9d2f5b",
  "hostname": "LAB-T33-ENSAIO",
  "os": "Windows 11",
  "windows_user": "SUBSTITUIR_PELA_MATRICULA_AUTORIZADA",
  "notice_accepted_at": "SUBSTITUIR_PELO_INSTANTE_ATUAL_ISO8601",
  "initial_state": {
    "programs": [], "browser_extensions": [], "vscode_extensions": [],
    "monitors": [], "network": {"interfaces": []}, "proxy": {"enabled": false}
  }
}
```

Identidade vem do JWT, não de campo no corpo. Conferir matrícula/nome da identidade
institucional na participação, anonimizando a evidência. Não iniciar monitoramento
para validar só identidade. Código inválido/finalizado: 422; sem token: 401; papel
errado: 403. CT-005 integral exige cliente real + ingresso + associação no backend.

## Rollback administrativo

Manter manutenção e provider desligado. Usar backups de configuração para restaurar
no painel somente binding/campos de perfil/provider alterados. O backup do
instalador inclui `fullNameMapper`: restaurar também o modelo original de `full name`
no client scope `profile` pela Admin API autorizada, preservando seu ID e os demais
mappers. Não remover atributos/grupos/identidades para desfazer a imagem. Preservar alias e
identidades mesmo se criados nesta operação: não excluir provider, usuário,
client ou realm. Restaurar o fluxo local anterior reabre a política anterior e
exige decisão administrativa explícita; não há fallback automático.

Se o upgrade de banco falhar: parar apenas Keycloak, restaurar **somente seu banco**
do dump validado e imagem/configuração anteriores pelo procedimento operacional
aprovado. Preservar os demais bancos/volumes. Não iniciar 26.0.7 sobre schema
migrado. [Guia oficial](https://www.keycloak.org/docs/26.8.2/upgrading/): não há
downgrade de schema suportado; trocar só a tag não é rollback.

Após reversão: conferir discovery, usuários, vínculos, roles, claims e aplicações;
registrar versão, horário, responsável, resultado e limites para T42.
