# Tema de login ARGOS no Keycloak — escopo aprovado

## Metadados

| Campo | Valor |
| --- | --- |
| Repositório | argos-infra |
| Issue / identificador | Aguardando associação pela equipe; não atribuir número fictício |
| Status | EM REVISÃO |
| Aprovação do escopo | APROVADA em 08/12/2026 pelo Murilo: “arroche”, após proposta de login local exclusivo do desenvolvimento |
| Versão | 1.1 — continuação aprovada em 09/12/2026 para escolha também em produção |
| Dependências | SPEC-006, SPEC-014 e SPEC-029; alternativa local limitada ao desenvolvimento pela aprovação |
| Branch / destino | `feat/tema-login-keycloak` / revisão humana; origem `docs/registrar-decisoes-t11` preservada |

Este arquivo será renomeado para `NNN-tema-login-keycloak.md` após a associação
à issue, ainda pendente para revisão humana. O escopo de interface foi aprovado
na conversa; não amplia a política de autenticação da SPEC-014.

## 1. Contexto e objetivo

Personalizar a página de autenticação hospedada pelo Keycloak com o design já
existente na dashboard, oferecendo a ação principal **Logar com SUAP** e, abaixo,
**Entrar com email e senha**, que revela o formulário tradicional do Keycloak.

A referência local é `argos-dashboard/src/pages/LoginPage.tsx`, com os estilos
em `argos-dashboard/src/layouts/MainLayout.css` e os assets em
`argos-dashboard/src/assets/`.

## 2. Escopo aprovado

- Criar tema em `keycloak/themes/argos/login/`, com templates, CSS, mensagens e
  assets locais, sem dependência de CDN ou novo build da imagem.
- Reproduzir a composição de duas áreas: apresentação escura com a marca ARGOS
  e painel claro de autenticação. Em telas pequenas, empilhar as áreas.
- Usar Outfit e a paleta existente: papiro `#f2e6c9`, tinta `#3a2716`,
  pergaminho `#e6d2a3` e ouro `#edc25a`.
- Mostrar **Logar com SUAP** como ação principal, usando o endereço do provedor
  `suap` fornecido pelo Keycloak quando ele estiver disponível para login.
- Abaixo, mostrar **Entrar com email e senha** nos ambientes em que login local
  estiver autorizado. A ação revela os campos rotulados **Email** e **Senha**,
  o botão **Entrar** e uma ação para retornar à escolha de login institucional.
- Submeter credenciais ao formulário nativo do Keycloak, preservando o contexto
  de autenticação, as mensagens de erro, a recuperação de senha quando habilitada
  e o retorno ao client que iniciou o login. Não coletar senhas na dashboard.
- Manter o formulário local aberto após falha de autenticação. Garantir foco
  visível, teclado, autocomplete e funcionamento acessível da alternância.
- Se o SUAP estiver desabilitado, informar sua indisponibilidade sem criar URL
  fictícia ou ativar automaticamente a federação. Manter o acesso local quando
  autorizado; oferecer formulário utilizável também sem JavaScript.
- Montar os arquivos do tema como somente leitura e configurar `loginTheme`
  nos realms autorizados. Documentar atualização de realms já existentes, pois
  `--import-realm` não os atualiza automaticamente.

## 3. Regras e divergências

O RT-10 e o CA-14 da SPEC-014 exigem SUAP em produção e impedem contorno por
formulário local. A aprovação desta personalização mantém essa política:
a alternativa por email e senha é exclusiva do desenvolvimento.

Escopo aprovado: aplicar a identidade visual nos dois ambientes e
restringir a alternativa local ao desenvolvimento. Se o responsável solicitar
login local também em produção, registrar e revisar primeiro a alteração da
política e de suas fontes conforme o protocolo do projeto. A aprovação deste
rascunho não altera silenciosamente os requisitos da SPEC-014.

O realm de desenvolvimento agora configura explicitamente
`loginWithEmailAllowed=true`. O login nativo por email foi exercitado nos dois
clients com contas sintéticas; usernames e contas existentes são preservados.

O fluxo institucional existente redireciona diretamente ao SUAP quando instalado.
Ele foi preservado: não se introduziu uma tela intermediária nesse fluxo.
O botão é mostrado quando o Keycloak renderiza a escolha de login com o provedor
disponível; erros e demais páginas nativas herdam a identidade visual.

Preservar versões atuais do Keycloak (26.0.7 no desenvolvimento e 26.8.2 na
produção), PKCE, clients, roles, tokens, fluxos institucionais e acesso
administrativo. Não alterar os outros repositórios ou ativar provedores reais
como parte desta personalização.

## 4. Critérios de aceitação e verificações

| ID | Critério / verificação | Estado |
| --- | --- | --- |
| CA-01 | Identidade visual comparada à dashboard em desktop e celular | PASS |
| CA-02 | SUAP disponível: botão abre o broker nativo, sem URL fixa | PASS |
| CA-03 | Login local autorizado: alternância revela Email e Senha; teclado e foco funcionam | PASS |
| CA-04 | Credenciais sintéticas válidas autenticam pelo formulário nativo; inválidas exibem erro e mantêm formulário aberto | PASS |
| CA-05 | Provedor indisponível e JavaScript desabilitado têm comportamento utilizável e explícito | PASS |
| CA-06 | Login local indisponível em produção conforme política vigente, inclusive tentativa direta | BLOCKED |
| CA-07 | Templates e recursos funcionam nas duas versões de Keycloak, inclusive telas nativas de erro e recuperação | PASS |
| CA-08 | Compose base, desenvolvimento e produção válidos; JSON dos realms válido | PASS |
| CA-09 | Atualização de realm existente documentada sem excluir usuários ou dados | PASS |

CA-06: o teste técnico isolado passou (tema sem formulário em `argos`, fluxo
institucional REQUIRED redireciona ao broker e hint vazio não libera formulário).
A aplicação/validação da política completa no ambiente real continua com a T33;
o tema não substitui a proteção do fluxo nem resolve essa pendência externa.

Usar somente dados sintéticos em projeto Docker isolado. Login institucional
real depende de configuração autorizada e não deve ser declarado validado com
simulações. Validar Compose com arquivos de exemplo sem imprimir segredos.

## 5. Plano e progresso

- [x] Identificar referência visual, configuração atual e divergência de política.
- [x] Registrar proposta e pendências para revisão.
- [x] Obter aprovação explícita do escopo desta spec em 08/12/2026.
- [ ] Associar à issue com a equipe (identificador não informado).
- [x] Confirmar ambientes autorizados: alternativa local apenas no desenvolvimento.
- [x] Implementar tema e configuração conforme escopo aprovado.
- [x] Executar verificações, registrar evidências e limitações.
- [x] Preparar alterações para revisão humana, sem commit ou push automático.

## 6. Registro de implementação e validação — 08/12/2026

Tema em `keycloak/themes/argos/login/`, montagem somente leitura na base e nos
Composes isolados T33/T55/homologação, seleção de tema e idioma nos dois realms.
Preservados clients, usuários, credenciais, mappers, papéis, tokens, imagens,
redes e volumes persistentes. A comparação com o HEAD confirmou que os JSONs
mudaram somente nas propriedades de tema, idioma e login por email autorizado.

| Comando / procedimento | Observado | Estado |
| --- | --- | --- |
| `python -X utf8 tests/keycloak-theme/runtime.py --browser-channel msedge --screenshots tests/keycloak-theme/screenshots/26.0.7` | Recursos, PKCE/email nos dois clients, navegador, fluxo institucional sintético e cleanup | PASS |
| Mesmo comando com `--image quay.io/keycloak/keycloak:26.8.2@sha256:7e66a96e4739239070aeaf72e4c5decf0f7f682cfc725b9f7ea2b336eaba38b3` e capturas em `26.8.2` | Mesmos cenários e tempos 300/18000 s preservados | PASS |
| `docker compose --env-file .env.example -f compose.yaml config --quiet` | Base válida | PASS |
| Base + override com `.env.example` e `ARGOS_DEV_PASSWORD` sintética no processo | Desenvolvimento válido | PASS |
| Base + produção com `.env.prod.example` e todos os perfis | Produção válida | PASS |
| Compose de homologação com `.env.example` | Configuração válida | PASS |
| `tests/t33/check_config.py` em `python:3.13-slim`, workspace somente leitura, sem rede | 8 testes | PASS |
| `tests/t33/test_contract_tools.py` no mesmo ambiente Linux | 19 testes, incluindo bind exato somente leitura e rejeição de montagens divergentes | PASS |
| `tests/t55/check_realms.py`: timeouts, equivalência, separação e regressão do desenvolvimento | 4 testes direcionados | PASS |
| Sintaxe Python por AST, YAML por parser, `node --check` do script e `git diff --check` | Sem erros | PASS |
| Workflow Infra CI remoto e revisão humana | Não executados; novos testes do tema incorporados ao check existente | A EXECUTAR |

Limitações e ajustes de verificação:

- As primeiras tentativas do executor precisaram resolver URLs relativas dos
  recursos, distinguir rejeição segura de `kc_idp_hint` vazio e substituir o
  placeholder de logout da fixture administrativa 26.8.2. As repetições finais
  passaram nas duas versões; essas correções não alteraram o realm de produção.
- A suíte auxiliar completa executada inicialmente no Windows encontrou ausência
  de `HOME`, semântica POSIX de permissões e OpenSSL fora do PATH. T33 foi repetida
  integralmente em Linux com sucesso; quatro verificações estáticas T55 passaram
  no host. A suíte runtime completa T33/T55 e o check Compose da suíte estática
  T55 ficam para o CI Linux; não são declarados executados nesta alteração.
- O primeiro comando Compose dev sem senha fictícia foi rejeitado, como esperado
  pela configuração; a repetição com variável sintética passou sem expor valores.
- Os ambientes do tema usaram H2/tmpfs e nomes exclusivos. Contêineres parados
  preexistentes foram preservados; não houve limpeza global ou remoção de volumes.
- Não houve login SUAP real, atualização administrativa do ambiente habitual,
  deploy, alteração de `docs/project`, commit, push ou merge.
- Associação à issue e revisão humana continuam pendentes; o nome provisório do
  arquivo não inventa identificador de issue.

Evidências: [26.0.7](../../../tests/keycloak-theme/evidencias-26.0.7.jsonl),
[26.8.2](../../../tests/keycloak-theme/evidencias-26.8.2.jsonl),
[desktop](../../../tests/keycloak-theme/screenshots/26.8.2/login-desktop.png),
[formulário em celular](../../../tests/keycloak-theme/screenshots/26.8.2/login-email-mobile.png).
Procedimento de atualização e rollback em
[tema de login](../tema-login-keycloak.md).

### Continuação local solicitada pelo usuário — 08/12/2026

Após o usuário informar que não conseguia visualizar, executado
`docker compose config --quiet` e `docker compose up -d keycloak`.
PostgreSQL e Keycloak locais saudáveis; montagem do tema somente leitura já
presente. A leitura administrativa confirmou que `argos-dev` ainda não tinha
`loginTheme` selecionado. A dashboard em `localhost:5173` estava indisponível.

Aplicado PUT restrito em `/admin/realms/argos-dev` para selecionar `argos`,
português do Brasil e login por email, preservando os demais campos. Configurações
anteriores desses cinco campos, sem credenciais, salvas em
`%TEMP%/argos-login-theme-before-local.json`. Nenhum outro realm ou fluxo foi
alterado; SUAP não foi provisionado ou habilitado.

Verificações: página OIDC retorna HTTP 200 com o tema e a alternância; navegação
Playwright/Edge em contexto isolado para
`http://localhost:8081/realms/argos-dev/account/` mostrou o login personalizado e
o link de email/senha. Estado: PASS. Serviços locais mantidos em execução para
o usuário visualizar. A atualização local desta continuação sucede o registro
anterior, que não havia alterado o ambiente habitual.

## 7. Escolha de login em produção — autorização de 09/12/2026

Murilo solicitou explicitamente que o acesso sem sessão abra o tema do Keycloak
com **Logar com SUAP** e **Entrar com email e senha**, inclusive em produção,
para demonstrar uma conta de professor na apresentação. A instrução define esse
comportamento para o ambiente publicado e substitui a restrição ao desenvolvimento
das seções anteriores. Escopo desta continuação: **APROVADO pelo responsável**.

A decisão diverge de RT-10/CA-14 da SPEC-014 e da regra de contas fictícias apenas
em `argos-dev` do contrato comum. A divergência fica registrada; `docs/project`
permanece preservado, pois sua atualização exige PR próprio com revisão do Murilo.
Não declarar os casos oficiais de SUAP obrigatório PASS com login de demonstração.

Plano técnico e critérios desta continuação:

- [x] Permitir o formulário nativo no tema dos realms `argos` e `argos-dev`.
- [x] Preparar atualização do realm existente pelo Admin REST API, com dry-run, backup e
  read-back, para usar o fluxo nativo `browser`, sem redirecionamento automático
  ao SUAP. Preservar IdP, usuários, vínculos, senhas, mappers, papéis e PKCE.
- [x] Documentar aplicação e rollback no servidor e cadastro administrativo da
  conta sintética de professor, sem senha fixa ou criação automática de usuários.
- [x] Testar escolha, login local de professor nos dois clients e link SUAP,
  rejeição de senha incorreta, reaplicação e preservação em Keycloak isolado.
- [x] Conferir visualmente o tema em desktop e celular.
- [ ] Aplicar no servidor pelo administrador autorizado e homologar a conta da apresentação.

O logout já corrigido na dashboard continua retornando à confirmação de saída;
**Entrar novamente** abre a escolha do Keycloak. A conta local precisa existir no
realm `argos`, ter matrícula sintética e papel `professor`. Contas do `argos-dev`
não são copiadas para produção. O acesso por senha continua sendo Authorization
Code com PKCE pelo navegador; Direct Access Grants e autocadastro seguem desligados.

### Validação desta continuação

- `python -X utf8 tests/keycloak-theme/test_login_options.py`: 5 testes PASS;
  prévia sem escrita, PUT de somente três campos, reaplicação sem escrita,
  recusa de fluxo/override/grant incompatível, de provedor padrão e de backup existente.
- `python -X utf8 tests/keycloak-theme/runtime.py --image
  quay.io/keycloak/keycloak:26.8.2@sha256:7e66a96e4739239070aeaf72e4c5decf0f7f682cfc725b9f7ea2b336eaba38b3
  --browser-channel msedge --screenshots tests/keycloak-theme/screenshots/login-options-26.8.2`:
  PASS. Migração do binding institucional para escolha, dry-run e reaplicação,
  preservação de usuários/provedor/chaves/clients/roles; professor com matrícula
  sintética e Code/PKCE nos dois clients, tempos 300/18000. Playwright validou
  teclado, alternância, link nativo SUAP, senha inválida/válida, sem JavaScript e
  recuperação nativa nos dois realms. Desktop 1440×900 e celular 390×844, sem
  overflow ou erros JavaScript. Capturas de `argos` inspecionadas visualmente.
- `python -X utf8 tests/keycloak-theme/runtime.py`: PASS em 26.0.7, sem navegador;
  recursos e escolha nos dois realms, email/Code/PKCE e tempos preservados.
  O migrador administrativo é validado e permitido somente em 26.8.2.
- Quatro testes T55 de timeouts/flows, equivalência, separação e regressão local:
  PASS. Compose base/dev/prod com exemplos: PASS. Sintaxe Python/JSON e
  `git diff --check`: PASS. A CI inclui os cinco testes novos e o runtime existente.
- Cleanup das duas execuções: PASS, contêineres preexistentes preservados,
  somente H2/tmpfs e nenhum volume persistente de teste. Sem contato com SUAP real.

A primeira execução detectou um problema da fixture administrativa: criar um
usuário via Users REST não atribui automaticamente as realm roles do JSON de
importação. A fixture passou a declarar o perfil e atribuir `professor` pela rota
própria; os critérios de matrícula, papel e tempos foram preservados. A repetição
final passou. Não houve mudança na política de autorização para acomodar o teste.

As alterações para revisão estão na branch `feat/login-keycloak-producao`,
separada das edições locais anteriores. Em 09/12/2026, Murilo solicitou abrir
o PR, autorizando o commit e o push desta mudança. Não houve deploy, alteração
do realm habitual ou de `docs/project`. A aplicação remota e a homologação da
conta da apresentação permanecem pendentes de verificação pelo administrador.

## 8. Referências

- [AGENTS.md](../../../AGENTS.md), protocolo obrigatório, itens 1 a 5.
- [SPEC-014](014-federacao-keycloak-suap.md), RT-10 e CA-14.
- [Registro de decisões](../../project/decisoes.md), `0312-Q13`, `INF-I2`, `INF-I3` e `INF-I8`.
- [Contrato de identidade](../../project/contratos/identidade.md).
- [SPEC-006](006-realm-keycloak.md) e [SPEC-029](029-realms-validade-tokens-producao.md).
