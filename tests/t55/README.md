# Roteiro reproduzível — T55

Executar na raiz de `argos-infra`, na branch `feature/realms-dev-producao`.
Requer Python 3, `jq`, Docker Engine e Compose v2+. A suíte de execução precisa
de `cryptography` (validada localmente com 46.0.5) para verificar RSA/RS256,
assinatura e expiração; é dependência exclusiva de teste, não do Keycloak.
Se faltar, instalar em um virtualenv temporário:

```bash
python3 -m venv /tmp/argos-t55-venv
/tmp/argos-t55-venv/bin/pip install 'cryptography==46.0.5'
```

Usar `/tmp/argos-t55-venv/bin/python` nos comandos seguintes nesse caso.
Os comandos não precisam do `.env` habitual. A imagem padrão do teste é `quay.io/keycloak/keycloak:26.0.7`; PostgreSQL é
`16.6-alpine`. Para regressão da versão de produção T33:
`T55_KEYCLOAK_IMAGE=quay.io/keycloak/keycloak:26.8.2 python3 tests/t55/runtime.py`.
Não exige build ou extensão. Isso não muda o ambiente habitual.
Resultados/evidências anteriores permanecem em tests/t33.

## Verificações estáticas

```bash
python3 tests/t55/check_realms.py
jq -se 'length == 1 and (.[0] | type == "object")' keycloak/realms/argos-dev.json >/dev/null
jq -se 'length == 1 and (.[0] | type == "object")' keycloak/realms/argos.json >/dev/null
env -i PATH="$PATH" HOME="$HOME" docker compose --env-file .env.example -f compose.yaml config --quiet
env -i PATH="$PATH" HOME="$HOME" ARGOS_DEV_PASSWORD=t55-fake docker compose --env-file .env.example -f compose.yaml -f compose.override.yaml config --quiet
git diff --check
```

Esperado: cinco testes `OK`; demais comandos com saída 0. A seleção de dev é
conferida na combinação real `compose.yaml` + `compose.override.yaml` usando `config --format json`, sem iniciar serviços.
A base isolada também é conferida sem portas ou importação de realm. O teste de regressão
compara o JSON dev ao commit `e2b2c30`, removendo somente os três campos da T55.
Em clone raso sem esse commit, obter seu histórico antes de executar essa parte.
A aprovação do CI remoto só pode ser registrada após execução no GitHub.

## Importação e autenticação em instalação limpa

```bash
python3 tests/t55/runtime.py
```

Esperado: linhas JSON sem segredos e `{"test":"suite","status":"PASS",...}`.
O código de saída é 0 somente quando todas as verificações rápidas passam.
A inatividade aparece separadamente como `A EXECUTAR`, nunca como PASS implícito.

O executor cria dois projetos aleatórios `argos-t55-argos-dev-<id>` e
`argos-t55-argos-<id>`, com redes/volumes próprios, credenciais aleatórias e portas
loopback atribuídas pelo Docker. Usa **somente** `tests/compose.t55-isolated.yaml`,
independente de `compose.yaml`, e `--env-file /dev/null`. Os arquivos `keycloak/realms/argos-dev.json` e `keycloak/realms/argos.json` são
selecionados por ambiente; cada arquivo é montado individualmente como
`/opt/keycloak/data/import/<realm>-realm.json`; a lista administrativa inicial deve conter apenas
`master` e o realm esperado. Produção deve ter zero usuários de aplicação.

A origem HTTPS `https://dashboard.t55.example.invalid` é uma fixture reservada,
não um domínio de produção. O teste intercepta o redirect HTTP sem conectar ao
callback público. Consulta pela Admin API os redirects, origem e logout já
resolvidos e testa login real por ambos os clients. Para verificar outro valor
de parametrização em um projeto novo, sem acessar esse domínio:

```bash
python3 tests/t55/runtime.py --dashboard-origin https://outra-origem.t55.example.invalid
```

Esperado: as três propriedades usam a nova origem; mesma cobertura rápida.
O executor rejeita origem HTTP, localhost, credenciais, caminho, query,
fragmento e wildcard. No deploy, o responsável precisa fornecer a origem HTTPS
**oficialmente autorizada** no ambiente do contêiner; o JSON não define um default.

O fluxo é Authorization Code com S256, cookies e `state` verificado; não se
habilita Direct Access Grants em nenhum client funcional. O `admin-cli` do
`master` usa o mecanismo administrativo já existente para a suíte e o migrador.
Tokens, codes, refresh tokens e senhas não são impressos nem gravados em arquivo.
As evidências do token exibem somente `iat`, `exp`, diferença e resultados.
O simulador aceita cookies Secure em HTTP somente em `127.0.0.1`, reproduzindo
o contexto loopback confiável do navegador; o comportamento estrito permanece
para qualquer outro host. A configuração de cookies dos realms não é alterada.

Após comprovar produção vazia, o executor cria ali um usuário sintético
**somente nesse projeto descartável**, para testar emissão de tokens 18000/300 s,
claims, preservação e reinicialização. Essa conta não entra no JSON versionado.
A fixture usa importação parcial com política `FAIL`, preservando o atributo
como na importação de desenvolvimento. No 26.0.7, criar esse usuário pelo endpoint
Users com User Profile padrão descartou a matrícula não declarada no perfil.
O contrato futuro de provisionamento/perfil da T33 deverá considerar isso;
a T55 não altera o User Profile nem define federação.

Ao terminar, inclusive em falhas tratadas, o executor salva logs sintéticos em
arquivo privado temporário e executa `down` **somente nos projetos aleatórios que
criou**, sem `-v`: remove contêineres e redes e preserva os volumes de evidência.
SIGTERM/SIGINT entram na finalização. A saída registra projeto e caminho dos logs.
Não usar limpeza global. Em SIGKILL/reinício do host, inspecionar pelo project name
impresso e remover somente os contêineres/redes próprios após preservar evidências.
A mudança de finalização pertence à T33; os resultados históricos da T55 não foram
reescritos como novas execuções. Volumes antigos continuam dependendo de autorização
específica para remoção.

## Mais de 30 minutos de inatividade — CT-099

```bash
python3 tests/t55/runtime.py --idle-seconds 1860
```

Esperado: após os testes rápidos, `inatividade-inicio` informa início UTC e 1860 s.
O processo guarda em memória token, refresh e JWKS obtido antes da espera,
e não faz nenhuma chamada à sessão durante os 31 minutos. Depois valida
criptograficamente o **token original** com expiração real, renova uma vez e
confere o mesmo `sid`. `CT-099-inatividade` informa começo, fim e duração
monotônica efetivamente transcorrida (>1800 s), token original válido e refresh
PASS. Não suspender a máquina ou o processo durante o teste.

Valores até 1800 s são rejeitados; não há substituição silenciosa por teste curto.
O teste não altera relógios, realms definitivos ou a validade de seus tokens.
Sem essa execução completa, VT-07/08 e CA-04 continuam `A EXECUTAR`.

## CT-098 e expiração complementar do CT-099

O comando rápido emite um token de 18000 s e obtém JWKS antes de parar somente
o Keycloak isolado de desenvolvimento. Confirma indisponibilidade, verifica a
assinatura RSA, `iss`, `azp`, `iat`, `nbf`, `exp`, matrícula e papéis offline e
rejeita payload adulterado. Depois reinicia o serviço. Esperado:
`CT-098-infra=PASS`. Não demonstra monitoramento, envio/fila de eventos, SUAP,
avisos de novo login ou continuidade de todos os componentes do ARGOS.

Para expiração, a suíte cria um terceiro realm exclusivamente descartável,
`argos-t55-expiration`, com prazo de 3 s, no Keycloak de teste. Espera a expiração
real e exige rejeição tanto pelo verificador criptográfico local quanto pelo
endpoint UserInfo do Keycloak (401). Esperado:
`CT-099-expiracao-complementar=PASS`. A verificação de expiração permanece ativa.
Isso complementa a cobertura; não substitui o teste de inatividade ou o CT-099
integrado. O realm descartável e seus dados são preservados com o volume parado.

## Atualização segura de realm existente

`--import-realm` não atualiza realms existentes. Não apagar o realm ou os volumes,
nem reimportar por cima. Na suíte, o migrador é exercitado nos dois realms após
simular os parâmetros anteriores. Confere dry-run sem escrita, bloqueio de
overrides curtos, aplicação idempotente, preservação de IDs/usuários, metadados
de credenciais, atribuições, papéis, clients, mappers, atributos e chaves; testa
novamente o login com a mesma senha e a persistência após restart. Um marcador
administrativo ausente no JSON importado deve sobreviver ao reinício.

No ambiente habitual, executar somente pelo responsável autorizado. Preparar
backup consistente do banco conforme o processo operacional existente, registrar
os valores atuais e evitar alterações administrativas concorrentes durante a
operação. O script usa dois PUTs e não é uma transação entre recursos: numa falha
parcial, conferir ambos os valores no painel antes de repetir. Repetição é
idempotente. Para reversão dos tempos, usar os valores do dry-run no painel;
se o override era ausente, selecionar novamente o padrão herdado do realm.
Esse procedimento não altera senhas, papéis, URLs ou dados de usuários.

```bash
# Apenas consulta; senha administrativa solicitada sem eco e mantida em memória.
python3 tools/keycloak_t55_update.py --url http://localhost:8081 --realm argos-dev --username argos-admin
# Aplicação pelo responsável, após conferir o dry-run e o backup.
python3 tools/keycloak_t55_update.py --url http://localhost:8081 --realm argos-dev --username argos-admin --apply
```

Esperado: primeiro `DRY-RUN` com `before` e destino 18000/36000/"18000"; segundo
`APPLIED`, read-back correto. Não executar automaticamente no ambiente habitual.
Em produção, substituir a URL pela origem oficial do Keycloak com `/auth`, realm
`argos` e administrador autorizado; HTTPS é obrigatório fora do loopback.
Overlays Client Session Idle/Max inferiores a 18000 bloqueiam o migrador **antes**
de qualquer escrita, para revisão administrativa. O script não eleva esses
overrides silenciosamente. Suas mensagens de erro não incluem respostas/tokens;
consultar os campos no painel quando houver bloqueio.

Procedimento equivalente no Keycloak 26.0.7:

1. Selecionar o realm correto; em **Realm settings → Sessions**, registrar valores
   anteriores, definir **SSO Session Idle = 5 Hours**, **SSO Session Max = 10 Hours**,
   salvar e conferir Client Session Idle/Max (herdados, ou no mínimo 5 h).
2. Em **Clients → argos-client → Advanced → Advanced settings**, definir
   **Access Token Lifespan = 5 Hours** e salvar. Conferir Client Session Idle/Max
   sem limites menores. Não alterar o **Access Token Lifespan** global em Tokens.
3. Em **argos-dashboard**, conferir ausência de override e padrão 5 Minutes do
   realm. Conferir Standard Flow ligado, Implicit/Direct Access Grants desligados
   e PKCE S256 nos dois clients.
4. Em **Clients → argos-dashboard → Settings**, conferir redirects `/sessoes` e
   `/login`, Web Origins só com a origem e logout `/login`, locais apenas em dev.
   Em produção, usar a origem HTTPS aprovada; editar manualmente estes campos
   quando o realm já existir, pois nem mudar variável nem reiniciar o atualizará.
5. Conferir IDs, usuários e papéis preservados, abrir uma sessão nova, autenticar
   e verificar os tempos emitidos. Uma sessão antiga perto do máximo pode reduzir
   o prazo do novo token. Não interpretar isso como teste de sessão nova.

## Inspecionar exp e iat manualmente

Autenticar por Authorization Code + PKCE S256 na dashboard real ou cliente desktop,
em sessão nova (os fluxos desses componentes têm testes próprios). Para inspecionar
apenas os tempos sem colocar token em argumento, histórico ou saída:

```bash
python3 - <<'PY'
import base64, getpass, json
token = getpass.getpass('Access token (não será exibido): ')
body = token.split('.')[1]
claims = json.loads(base64.urlsafe_b64decode(body + '=' * (-len(body) % 4)))
print(json.dumps({k: claims[k] for k in ('iat', 'exp')}))
print('exp - iat =', claims['exp'] - claims['iat'])
PY
```

Esperado: 18000 para `argos-client`, 300 para `argos-dashboard` sem customização
prévia. **Decodificar não valida assinatura ou validade**; a suíte faz a validação
criptográfica e a rejeição de expirados. Não compartilhar o token ou capturas
que mostrem sua resposta completa.

## Ausência de usuários em produção

No realm `argos` recém-importado, antes de qualquer provisionamento T33, abrir
**Users → View all users**: esperado zero usuários. `master` é outro realm e seus
administradores não entram nessa contagem; os clients internos não são usuários.
O teste automatizado consulta `/admin/realms/argos/users?max=100`, exige lista
vazia antes da fixture sintética e registra somente a contagem 0. O teste
estático exige ausência de `users`, credenciais de desenvolvimento e federação
no arquivo de produção. Não inferir produção limpa pela tela do realm errado.

## Referências e limites

- [Issue #29](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/29),
  [SPEC-029](../../docs/infra/specs/029-realms-validade-tokens-producao.md),
  [SPEC-006](../../docs/infra/specs/006-realm-keycloak.md).
- [Contrato de identidade](../../docs/project/contratos/identidade.md),
  [decisões](../../docs/project/decisoes.md),
  [Plano v5.6](../../docs/project/testes/plano-de-testes.md): CT-098 e CT-099 ainda
  descrevem PD-14 como pendente; o registro de decisões atualizado prevalece.
- [Importação 26.0.7: placeholders e realm existente](https://raw.githubusercontent.com/keycloak/keycloak/26.0.7/docs/guides/server/importExport.adoc).
- [RealmRepresentation 26.0.7: campos numéricos de sessão](https://raw.githubusercontent.com/keycloak/keycloak/26.0.7/core/src/main/java/org/keycloak/representations/idm/RealmRepresentation.java).
- [TokenManager 26.0.7: lifespan específico e limites de sessão](https://raw.githubusercontent.com/keycloak/keycloak/26.0.7/services/src/main/java/org/keycloak/protocol/oidc/TokenManager.java).

Resultados e pendências para T42: [RESULTADOS.md](RESULTADOS.md). O Compose do
sistema (`compose.prod.yaml`, antigo `compose.sistema.yaml`) ainda não existe; sua importação não foi executada. SUAP, aplicações,
proxy/deploy, regras administrativas do GitHub e CI remoto estão fora desta execução.

A execução anterior à resolução está preservada em [RESULTADOS.md](RESULTADOS.md) e
[evidencias.jsonl](evidencias.jsonl). A revalidação da resolução está em
[RESULTADOS-POS-MERGE.md](RESULTADOS-POS-MERGE.md); não reutilizar resultados antigos
como comprovação de execução com os novos caminhos.
