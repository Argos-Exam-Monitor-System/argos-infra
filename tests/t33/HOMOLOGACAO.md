# T33 — Login real no SUAP em localhost

Use a raiz de **argos-infra**, Docker/Compose local e Python 3. O ensaio reutiliza
as ferramentas e os JSON existentes: imagem oficial Keycloak **26.8.2 por digest**,
PostgreSQL separado e dados em **tmpfs**. Não usa Java próprio, Maven, SPI, build,
certificados, hosts, proxy ou o banco habitual. Produção permanece OFF.

O callback abaixo precisa constar entre as URIs autorizadas da aplicação SUAP:

`http://localhost:8081/realms/argos-dev/broker/suap/endpoint`

Sem essa autorização, o SUAP pode recusar o retorno; não mudar o callback para
um domínio de produção nem alterar as configurações habituais para contornar.

## 1. Completar o .env existente

Preservar as variáveis de desenvolvimento já preenchidas. Adicionar ou preencher
somente estas duas entradas, com os valores do cadastro institucional:

```dotenv
SUAP_CLIENT_ID='seu_client_id_cadastrado'
SUAP_CLIENT_SECRET='seu_client_secret'
```

Usar aspas simples e valores literais em uma linha. Se `SUAP_ENABLED` já existe,
manter **false**; se ausente, o padrão é false. A flag do comando abaixo habilita
somente este ensaio. Proteger o arquivo antes de executar:

```bash
chmod 600 .env
```

O Compose reutiliza KEYCLOAK_DB_NAME/USER/PASSWORD e KEYCLOAK_ADMIN/PASSWORD do
.env para **outro** banco e outro contêiner. As credenciais SUAP não são passadas
como variáveis aos contêineres nem aparecem nos argumentos. Não usar `.env.prod`,
`source .env`, exportar tokens, imprimir `docker inspect/config` ou enviar dados
privados pelo chat. Não é necessário criar outro arquivo de ambiente ou contrato.

## 2. Subir e aplicar: dois comandos

A porta **8081** deve estar livre. Se o Keycloak habitual estiver ocupando essa
porta, pausá-lo com `docker compose stop keycloak`; seu banco e volumes ficam
preservados. Não iniciar as duas versões contra o mesmo PostgreSQL.

```bash
docker compose --env-file .env -p argos-suap-local -f tests/compose.t33-homologation.yaml up -d
python3 tools/keycloak_t33_homologation.py --env-file .env --enable-for-test
```

Não combinar esse arquivo `-f` com os Compose habituais. O segundo comando aguarda
o Keycloak e termina ao concluir a aplicação; não exige terminal aberto ou senha
adicional. Esperado: `homologation-ready`, `status=PASS`, `provider_enabled=true`,
`email_claim=email_academico`, `automatic_argos_roles=true`, `native_only=true`.
Sem `--enable-for-test`, o mesmo comando aplica a configuração e deixa SUAP OFF.

A ferramenta confere projeto/rede/montagens descartáveis/imagem, cria `argos-dev`
a partir do JSON sem as seis contas fictícias e aplica os fluxos/provider nativos
já implementados e os dois grupos de roles. Um realm existente sem a marca do ensaio é recusado. É possível
reaplicar o comando no ensaio: usuários, vínculos, IDs e chaves são preservados.
O administrador master vem de KEYCLOAK_ADMIN/KEYCLOAK_ADMIN_PASSWORD do .env.

Configuração selecionada automaticamente, sem preencher campos no painel:

| Campo | Valor |
| --- | --- |
| Realm / alias / providerId | argos-dev / suap / oauth2 |
| Authorization URL | https://suap.ifrn.edu.br/o/authorize/ |
| Token URL | https://suap.ifrn.edu.br/o/token/ |
| User Info URL | https://suap.ifrn.edu.br/api/rh/eu/ |
| ID / username | identificacao / identificacao |
| Nome | nome; primeiro_nome e ultimo_nome |
| E-mail deste ensaio | email_academico |
| Escopos solicitados | identificacao email, conforme contrato existente |
| Método confidencial | client_secret_post, conforme contrato existente |
| Trust Email / Store Token / read-token role | OFF / OFF / OFF |
| Aluno → grupo → role | /suap-alunos → participante |
| Docente → grupo → role | /suap-docentes → professor |
| Comparação / sincronização | igualdade, regex false / FORCE |
| Coordenador | somente administrativo |

Escopos/método continuam sujeitos à aceitação do cadastro no Code real. A seleção
fixa de email_academico foi pedida para este ensaio e não implementa fallback de
emails. Campo vazio não gera endereço inventado ou verificação automática.
`tipo_usuario` é String: Aluno recebe participante; Docente recebe professor;
valor desconhecido/ausente não recebe concessão automática. Não selecionar vínculos.
Os grupos SUAP são exclusivos da federação; administrar roles diretas ou outros
grupos para concessões manuais que precisam sobreviver ao FORCE.

**Limitações:** mapper OIDC não é anunciado compatível com OAuth2 genérico;
instalado via API e testado nesta versão fixa. Arrays violam o contrato e podem
conceder papéis; não são seguros. A leitura também aplica trim: "Aluno " pode
corresponder a Aluno, logo a igualdade literal com o JSON bruto não é garantida.
[Detalhes e fontes](REVISAO-NATIVA.md).

## 3. Fazer o login no navegador

Abrir **http://localhost:8081/realms/argos-dev/account/**, preferencialmente em
janela privada **nova**, depois de reaplicar a configuração. É necessário novo
retorno do broker para executar FORCE; tokens antigos não mudam. Se a tela inicial da conta mostrar Entrar, clicar nela. O fluxo
redireciona à página oficial **https://suap.ifrn.edu.br/**. O próprio usuário
informa as credenciais somente nessa página e autoriza os escopos do cadastro.

Após concluir, deve retornar pelo callback local e mostrar a conta autenticada
no Keycloak. O agente não executa esse login e não recebe senha, Code, token ou
perfil real. Se houver erro, registrar apenas a etapa/mensagem sem parâmetros
sensíveis. Conta autenticada no SUAP isoladamente não basta: é preciso completar
o retorno ao Keycloak.

## 4. Conferir autenticação e dados recebidos

Abrir **http://localhost:8081/admin/master/console/** e entrar com o administrador
do .env. Selecionar o realm **argos-dev**, depois **Users** e procurar sua matrícula.

- **Details:** username igual à `identificacao`, preservando zeros iniciais;
  primeiro nome/sobrenome conforme os campos SUAP; email igual a `email_academico`.
  Email verified deve permanecer false.
- **Identity provider links** (ou Federated identities): deve existir vínculo
  `suap` com a identidade institucional. **Sessions:** sessão de acesso à conta.
- **Groups:** para tipo_usuario=Aluno, deve existir /suap-alunos; para Docente,
  /suap-docentes. Ao mudar o vínculo e autenticar novamente, FORCE remove a
  associação anterior e adiciona a correspondente. Não usar esses grupos para
  atribuição manual.
- **Role mapping:** conferir roles herdadas: participante para Aluno, professor
  para Docente. Roles administrativas diretas permanecem; coordenador nunca é
  concedido pelos mappers SUAP. Roles padrão técnicas do Keycloak podem existir.
- Sair da conta e entrar novamente pela mesma URL: mesmo ID do usuário, sem
  duplicação. Não usar logout all do administrador, para não encerrar outras abas.

Em **Identity providers → suap**, o User Info URL deve ser `/api/rh/eu/` e o
emailClaim, `email_academico`. A consulta do perfil ocorre **do Keycloak para o
SUAP**, depois da troca do Code: não aparece como fetch do navegador. O retorno
bem sucedido, vínculo e campos importados confirmam o processamento do perfil
pelo broker configurado; não é necessário capturar a resposta integral ou tokens.

**Matrícula:** o username armazena a matrícula; o mapper nativo a emite como
claim `matricula` String no access token, mantendo `sub` como UUID do Keycloak.
Não se espera uma cópia em Attributes. Para conferir a claim sem outro aplicativo,
abrir **Clients → argos-client → Client scopes → Evaluate**, escolher o próprio usuário,
selecionar `openid profile` se solicitado e visualizar **Generated access token**.
Conferir `matricula` igual ao username e `realm_access.roles` contendo
`participante` para sua conta Aluno. Essa tela gera uma amostra de avaliação do
client, não o token obtido na sessão Code do navegador. Não copiar para serviços externos.
`tipo_usuario` e endereços alternativos não são importados como atributos extras.

### Access token real do argos-client

Para obter um token pelo fluxo real, pode usar o cliente ARGOS já existente ou o
Insomnia com OAuth2 Authorization Code + PKCE SHA-256. Sem client secret:

| Campo | Valor local |
| --- | --- |
| Authorization URL | http://localhost:8081/realms/argos-dev/protocol/openid-connect/auth?prompt=login |
| Access Token URL | http://localhost:8081/realms/argos-dev/protocol/openid-connect/token |
| Client ID | argos-client |
| Redirect URL | http://127.0.0.1:18123/callback |
| Scope Keycloak | openid profile |

No Insomnia usar a janela interna (Use Default Browser desligado), como no
[roteiro existente](README-CONSOLIDACAO.md#testes-reais-e-insomnia--a-executar-depois-do-plano-a).
Não adicionar callback externo. Autenticar pessoalmente no SUAP e obter um token
novo. Não usar o token da conta administrativa/account-console: seu azp é diferente.

Para verificar **assinatura, issuer, azp, validade e papel participante** em uma
conta Aluno sem outras roles ARGOS administrativas, reutilizar o verificador de
testes existente, em terminal privado na raiz (requer cryptography
46.0.5 já usado pelos testes):

```bash
python3 - <<'PY'
import getpass, json, sys, urllib.request
sys.path.insert(0, 'tests/t55')
from runtime import verify
issuer = 'http://localhost:8081/realms/argos-dev'
with urllib.request.urlopen(issuer + '/protocol/openid-connect/certs', timeout=15) as response:
    keys = json.load(response)
token = getpass.getpass('Access token do argos-client (entrada oculta): ')
claims = verify(token, keys, issuer, 'argos-client', roles=('participante',))
assert isinstance(claims.get('matricula'), str) and claims['matricula']
assert claims['sub'] != claims['matricula']
print('PASS: token válido, participante presente e matrícula String.')
PY
```

O comando não imprime o token ou dados pessoais. Sem capturas/exports/chat. O
secret SUAP continua exclusivamente no broker, nunca no client público.

## 5. Encerrar

```bash
docker compose --env-file .env -p argos-suap-local -f tests/compose.t33-homologation.yaml down
```

Remove somente os dois contêineres e a rede do ensaio. Os dados em tmpfs são
**descartáveis**, inclusive o usuário autenticado. Não usar `down -v` ou prune.
Se pausou o Keycloak habitual, retomar com `docker compose start keycloak`.
O banco/volumes habituais permanecem na versão original e não são migrados.

## Validação automática sem conta institucional

```bash
python3 tools/keycloak_t33_homologation.py --smoke-test
```

Usa projeto aleatório, porta aleatória, credenciais sintéticas e nenhum .env real.
Confere issuer, callback localhost gerado, instalação/reaplicação dos grupos
FORCE e ausência de grants ARGOS incondicionais. Intercepta o redirect **antes de acessar SUAP**. Encerra
sozinho, deixando provider OFF e cleanup PASS, zero contêineres/redes/volumes
persistentes próprios. Não comprova login institucional real ou papéis da issue.

## Servidor — fora deste ensaio

Para o servidor: a imagem proposta é a oficial 26.8.2 por digest. Não habilitar
federação em produção nesta entrega. Homologar papéis no SUAP real, aplicações,
limitações de arrays/trim, ID estável e transição antes de uma ativação autorizada. Seguir backup, perfil protegido antes do upgrade, restore ensaiado e
migração no [README](README.md#servidor--somente-administrador-autorizado).
A base nativa parcial pode ser preparada sobre Plano B OFF com:

```bash
python3 tools/keycloak_t33_native.py --url https://argos.murlok.dev/auth --username argos-admin
python3 tools/keycloak_t33_native.py --url https://argos.murlok.dev/auth --username argos-admin \
  --apply --backup /caminho/privado/native-before.json
```

Esperado DRY-RUN/APPLIED e provider_enabled=false, com limitações explícitas. Recusa
qualquer mapper de broker diferente dos dois mappers gerenciados; a migração de configuração antiga deve
ser revisada antes da troca de imagem. **Não é
comando de ativação.** Só após homologação aprovada, análise das limitações e testes completos,
Code/escopos/ID estável e autorização da equipe poderá ocorrer ativação separada,
com manutenção/transição de tokens antigos. A seleção nativa continua limitada a um campo; não há ativador de produção nem
extensão de fallback neste caminho.

Rollback: provider OFF/manutenção; restaurar configuração pelos backups mantendo
IDs/usuários/links/keys. Para voltar 26.8.2→26.0.7 é preciso restaurar só o banco
Keycloak e a imagem correspondentes; não iniciar versão antiga sobre schema migrado.

### Instalações que chegaram a carregar a extensão removida

Nenhuma migração de servidor foi executada pelo agente. Se uma instalação local
ou servidor tiver usado o candidato anterior, não basta trocar a imagem enquanto
o IdP referencia a classe removida. Em manutenção e com SUAP OFF, guardar backup
do banco/configuração; remover **somente o mapper complementar** do IdP pelo
painel/API autorizados, mantendo o alias suap e seus vínculos. Restaurar também o
modelo original de full name no scope profile, se ele tiver sido migrado para
suap_nome; o backup anterior contém fullNameMapper. Preservar IDs/flags/demais
mappers. Revisar concessões dos grupos antigos e sessões/tokens sem apagar
indiscriminadamente roles administrativas, usuários, identidades ou atributos.
O instalador nativo recusa mappers de broker alheios/divergentes para exigir essa revisão.

## Registro do teste institucional já realizado

Registrado em 07/12/2026: o responsável informou que realizou o login local e
conseguiu acessar seus dados. Nenhum token/perfil foi armazenado ou enviado ao
agente. Esse relato precede a configuração de grupos desta revisão; repetir o
login para conferir participante. Não comprova Docente real ou casos integrados.
