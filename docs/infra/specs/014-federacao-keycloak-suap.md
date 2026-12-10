# SPEC-014 — Federação do Keycloak com o SUAP

## Metadados

| Campo | Valor |
|---|---|
| Repositório | argos-infra |
| Issue | #14 |
| Tarefa | T33 |
| Status | EM TESTES |
| Aprovação do escopo | APROVADA v1.0, preservada |
| Progresso | Grupos nativos FORCE por tipo_usuario String. Instalação de papéis e atualização de matrícula para argos e argos-dev existentes. Homologação institucional da matrícula pendente. |
| Versão | 1.9 |
| Responsável | @vix-git |
| Sprint | Sprint 7 |
| Estimativa | 5 SP |
| Dificuldade | Alta |
| Dependências | #6, #12, #10 e #29 |
| Branch | feature/federacao-keycloak-suap |
| Destino | develop |

Issue oficial: https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/14

## 1. Contexto

O ARGOS utiliza Keycloak como mecanismo central de identidade e acesso.

As tarefas T02, T34, T50 e T55 estabeleceram ou iniciaram a configuração dos realms, clientes, papéis, infraestrutura de produção, cadastro OAuth2 institucional e validade dos tokens.

A T33 deverá integrar o SUAP como provedor institucional de identidade no realm argos de produção.

O domínio informado pela equipe é argos.murlok.dev.

A configuração definitiva deverá respeitar a arquitetura de deploy efetivamente integrada à develop.

## 2. Objetivo

Permitir a autenticação institucional via SUAP, a criação automática do usuário no primeiro login, o mapeamento dos atributos necessários e a atribuição dos papéis conforme o vínculo institucional.

Preservar o funcionamento do ambiente de desenvolvimento e as decisões anteriores sobre validade de tokens.

## 3. Referências

- Issue #14 — T33.
- Issue #6 — T02.
- Issue #12 — T34.
- Issue #10 — T50.
- Issue #29 — T55.
- Issue #16 — T40-infra.
- PR #35 — revisão da validação de infraestrutura.
- RF-01, RF-02, RF-03, RF-04 e RF-05.
- RN-02, RN-05 e RN-05A.
- PD-14.
- Decisão 0312-Q13.
- Plano de Testes v5.6.
- CT-001, CT-003, CT-005 e TRN-05.
- AGENTS.md.
- docs/project/contratos/identidade.md.
- docs/project/decisoes.md.
- Documentação oficial do SUAP e da versão efetiva do Keycloak.

Consultar as referências atualizadas antes da implementação.

## 4. Escopo

- Configuração do SUAP como provedor de identidade.
- Integração no realm argos de produção.
- Configuração segura das credenciais OAuth2 da T50.
- Definição do callback institucional.
- Mapeamento de matrícula, nome e e-mail.
- Criação automática do usuário no primeiro login.
- Associação segura entre a identidade institucional e o usuário Keycloak.
- Atribuição de participante ao vínculo de aluno.
- Atribuição de professor ao vínculo de servidor.
- Atribuição administrativa de coordenador.
- Obrigatoriedade do SUAP para os usuários da aplicação em produção.
- Preservação do realm argos-dev.
- Preservação dos requisitos da T55.
- Testes automatizados e manuais.
- Documentação do Plano B.
- Conferência e resolução das pendências anteriores diretamente relacionadas à infraestrutura e ao CI.

## 5. Auditoria inicial das dependências

Antes da implementação, verificar:

| Dependência | Evidência necessária |
|---|---|
| T02 — #6 | Clients, roles e mapper de matrícula |
| T34 — #12 | Compose do sistema, proxy, domínio, HTTPS e issuer |
| T50 — #10 | Cadastro institucional ativo, protocolo e callback |
| T55 — #29 | Realms separados e validade dos tokens |
| T40-infra — #16 | Workflow, arquivos validados e Ruleset |

Classificar cada requisito como RESOLVIDO, PENDENTE, BLOCKED ou FORA DO ESCOPO.

Não repetir alterações já realizadas pela equipe.

Não presumir que uma issue fechada comprova todos os seus critérios de aceitação.

## 6. Requisitos técnicos

### RT-01 — Protocolo institucional

Confirmar o protocolo efetivamente disponibilizado pelo SUAP e autorizado no cadastro da T50.

Verificar:

- Authorization endpoint.
- Token endpoint.
- Endpoint de perfil institucional ou UserInfo.
- Escopos autorizados.
- Método de autenticação do cliente confidencial.
- Existência ou ausência de suporte OIDC.
- Identificador institucional estável.
- Formato dos atributos pessoais e vínculo.

Não presumir que OAuth2 e OIDC sejam equivalentes.

Não utilizar fluxos obsoletos apenas para facilitar a integração.

### RT-02 — Compatibilidade do Keycloak

Identificar a versão atualmente utilizada no repositório e no deploy.

O provedor genérico OAuth2 foi introduzido no Keycloak 26.3.0.

Se o SUAP utilizar somente OAuth2 e a versão efetiva não possuir suporte adequado, avaliar uma atualização compatível e suportada.

Qualquer atualização deverá:

- Ser tecnicamente justificada.
- Preservar os contratos existentes.
- Utilizar versão fixa.
- Considerar as correções de segurança disponíveis.
- Testar importação e atualização de realms existentes.
- Validar regressões da T02, T55 e infraestrutura.
- Documentar riscos e procedimento de atualização do banco.

Não atualizar automaticamente a produção sem autorização da equipe.

### RT-03 — Provedor de identidade

Configurar o provedor SUAP no realm argos.

Alias proposto: suap.

Nome de exibição: SUAP.

O tipo técnico deverá corresponder ao protocolo comprovado.

Utilizar os mecanismos nativos do Keycloak sempre que suficientes.

Caso seja necessário um provedor ou mapper customizado, justificar a necessidade antes de introduzir código adicional.

Não utilizar scripts inseguros ou componentes sem manutenção.

### RT-04 — Credenciais

As credenciais OAuth2 deverão permanecer exclusivamente no ambiente autorizado do Keycloak.

Nomes de configuração propostos:

- SUAP_CLIENT_ID.
- SUAP_CLIENT_SECRET.
- SUAP_ENABLED.

Respeitar as convenções existentes caso já existam outros nomes oficiais.

O arquivo .env.example deverá conter somente placeholders e valores não secretos.

Não incluir credenciais reais em:

- Git.
- JSON versionado dos realms.
- Logs.
- CI.
- Capturas de tela.
- Documentação.
- Dashboard.
- Cliente desktop.
- Evidências de teste.

Comprovar que o mecanismo de configuração utilizado realmente resolve as variáveis no runtime.

Não habilitar a federação quando credenciais obrigatórias estiverem ausentes.

### RT-05 — Domínio e callback

Utilizar o domínio público informado pela equipe:

https://argos.murlok.dev

Confirmar o caminho público efetivo do Keycloak.

O callback institucional deverá ser obtido da configuração real do Identity Provider.

Caso o caminho público seja /auth e o alias seja suap:

https://argos.murlok.dev/auth/realms/argos/broker/suap/endpoint

O issuer correspondente será:

https://argos.murlok.dev/auth/realms/argos

Esses endereços são condicionais à configuração efetiva do proxy.

Utilizar HTTPS válido.

Não cadastrar URLs genéricas com wildcard no SUAP.

### RT-06 — Separação dos realms

O realm argos deverá ser destinado à produção.

O realm argos-dev deverá ser destinado ao desenvolvimento.

Preservar usuários fictícios exclusivamente no ambiente de desenvolvimento ou demonstração isolada.

Não introduzir contas de teste na produção.

Confirmar a importação correta no Compose correspondente.

Considerar que a importação de inicialização não atualiza automaticamente um realm já existente.

Disponibilizar procedimento seguro e reproduzível de atualização, sem excluir usuários, identidades vinculadas, chaves ou papéis existentes.

### RT-07 — Primeiro login

O primeiro login institucional válido deverá criar o usuário no Keycloak automaticamente.

O usuário deverá permanecer associado à identidade institucional estável.

Logins posteriores da mesma identidade não deverão criar contas duplicadas.

Não vincular contas automaticamente apenas porque os e-mails coincidem.

Não permitir que o usuário edite atributos institucionais de identidade ou vínculo utilizados para autorização.

O provisionamento do usuário no banco da API deverá respeitar o contrato existente de identidade.

### RT-08 — Mapeamento dos atributos

Mapear os atributos fornecidos pela fonte institucional:

| Atributo | Finalidade |
|---|---|
| Identificador institucional estável | Associação da identidade federada |
| Matrícula | Identificação institucional do usuário |
| Nome | Identificação para exibição |
| E-mail | Informação institucional de contato |
| Vínculo | Atribuição do papel |

Inspecionar a estrutura real do JSON do SUAP.

Não assumir nomes, caminhos JSON ou valores enumerados sem evidência.

Preservar exatamente a representação da claim de matrícula exigida pelo backend.

Preservar matrícula como texto quando definido pelo contrato.

Solicitar somente os escopos necessários.

Não coletar CPF, informações pessoais adicionais ou documentos sem necessidade.

E-mail: decisão de 07/12/2026 mantém seleção nativa fixa de email_academico,
observado no perfil institucional, opcional e não verificado automaticamente.
Não implementar cadeia de fallback personalizada.

### RT-09 — Papéis

Mapear os vínculos institucionais conforme a issue:

- Aluno → participante.
- Docente → professor (String informada pelo SUAP; valor confirmado pela equipe).
- Coordenador → atribuição administrativa.

Não atribuir coordenador por e-mail, nome, matrícula, vínculo genérico ou dados fornecidos pelo cliente.

O coordenador deverá possuir o papel professor quando exigido pelos contratos existentes.

Vínculos desconhecidos, ausentes ou incompatíveis não deverão receber permissões privilegiadas.

Decisão de 07/12/2026: tipo_usuario é String no endpoint /api/rh/eu/. O SUAP
informa o vínculo da identidade autenticada; não se implementa seleção de vínculos
simultâneos. Aluno foi observado em consulta real e Docente informado pela equipe.

Usar exclusivamente /suap-alunos → participante e /suap-docentes → professor,
com oidc-advanced-group-idp-mapper, regex false e syncMode FORCE. Esses grupos são
exclusivos da federação: não atribuir manualmente associações que o FORCE remove.
Roles administrativas diretas e grupos externos a esses dois devem ser preservados.
Não criar mapper direto de role nem concessão automática de coordenador.

O mapper não declara compatibilidade com oauth2 genérico, mas executa via Admin
REST API na imagem oficial 26.8.2 fixada. Arrays são violações do contrato e podem
conceder ambos os grupos: o cenário não é seguro. A extração nativa também aplica
trim a Strings escalares; portanto igualdade literal ao JSON bruto não é garantida
para valores como "Aluno ". Registrar contraexemplos, sem declarar estes formatos
como vínculos legítimos nem ocultar a limitação por uma classificação PASS.

Verificar a atualização dos papéis quando o vínculo institucional mudar.

Remover apenas papéis gerenciados pela federação quando apropriado, preservando atribuições administrativas legítimas.

Testar a ausência de elevação indevida de privilégios.

### RT-10 — Autenticação obrigatória

Em produção, o acesso às funcionalidades da aplicação deverá exigir identidade autenticada pelo SUAP.

Configurar o fluxo institucional de autenticação.

Impedir que formulários locais, Direct Access Grants, autocadastro ou outros mecanismos alternativos permitam contornar a autenticação institucional dos usuários ARGOS.

A mera presença de um botão SUAP não comprova obrigatoriedade.

Preservar acesso administrativo autorizado ao Keycloak sem confundi-lo com a autenticação dos usuários da aplicação.

Tratar usuários e sessões preexistentes durante a transição para produção.

### RT-11 — Preservação da T55

Preservar:

- Access Token Lifespan do argos-client: 18000 segundos.
- SSO Session Idle: 18000 segundos.
- SSO Session Max: 36000 segundos, conforme decisão vigente.
- Duração padrão do token do argos-dashboard.
- Authorization Code Flow com PKCE S256 nos clients ARGOS.
- Redirect URIs e Web Origins autorizadas.
- Separação entre argos e argos-dev.

Testar a emissão real dos tokens.

Não confundir a validade do token emitido pelo SUAP com a validade do token emitido pelo Keycloak.

### RT-12 — Integração com deploy

Verificar:

- compose.yaml.
- compose.override.yaml.
- compose.sistema.yaml, se existente.
- Configuração do proxy reverso.
- Hostname público do Keycloak.
- HTTPS e headers encaminhados.
- KEYCLOAK_ISSUER_URI.
- Configuração dos clients.
- Conectividade do Keycloak com o SUAP.

Preservar a arquitetura aprovada pela T34.

A API deverá validar o issuer público exato dos tokens recebidos.

Não criar exceções inseguras de TLS ou CORS.

Não expor serviços internos desnecessariamente.

### RT-13 — Pendências anteriores do CI

Conferir as sugestões e pendências do PR #35.

Se a issue #12 já estiver entregue:

- Remover a exceção temporária do compose.sistema.yaml, caso ainda exista.
- Remover o aviso relacionado à sua ausência.
- Tornar sua existência e validação obrigatórias.

Conferir também:

- Validação de todos os JSONs de realms.
- Validação das configurações de infraestrutura.
- Nome do check validate-infrastructure.
- Existência de timeout-minutes.
- README objetivo.
- Status sincronizado da SPEC-016 e índice.
- Evidências do CA-07.

O CA-07 deverá ser executado em branch e PR próprios, sem integração do YAML inválido.

Não alterar regras administrativas do GitHub automaticamente.

### RT-14 — Limpeza dos testes Docker

Os testes isolados deverão liberar os contêineres e redes criados.

Utilizar nomes exclusivos e limpeza em caso de sucesso ou falha.

Preservar evidências antes da remoção dos contêineres.

Não executar limpeza global do Docker.

Não remover volumes de desenvolvimento ou produção.

Conferir scripts anteriores da T02, T08 e T55 e registrar eventuais pendências de limpeza.

Aplicar correções relacionadas e proporcionais, sem refatorações amplas.

### RT-15 — Plano B

Caso o cadastro institucional não esteja disponível ou a integração real permaneça bloqueada, documentar o Plano B autorizado pela issue.

A configuração do SUAP deverá permanecer preparada e desabilitada.

A demonstração deverá utilizar usuários fictícios em ambiente isolado de desenvolvimento ou demonstração.

Não habilitar silenciosamente um fallback de usuários fictícios em produção.

Não considerar autenticação fictícia como comprovação dos casos oficiais de autenticação SUAP.

Registrar o impedimento e a cobertura efetivamente alcançada.

## 7. Fora do escopo

- Reimplementação da dashboard.
- Reimplementação do cliente desktop.
- Reimplementação do backend de identidade.
- Alterações não autorizadas em outros repositórios.
- Alterações destrutivas em produção.
- Desenvolvimento de funcionalidades não relacionadas à identidade.
- Gestão indiscriminada de recursos Docker.
- Alterações retroativas em branches já integradas.

## 8. Critérios de aceitação

| ID | Critério |
|---|---|
| CA-01 | Dependências e pendências anteriores verificadas |
| CA-02 | Protocolo SUAP confirmado |
| CA-03 | Keycloak compatível com o provedor |
| CA-04 | Configuração reproduzível do SUAP no realm argos |
| CA-05 | Credenciais externas protegidas |
| CA-06 | Callback HTTPS correto |
| CA-07 | Primeiro login cria usuário vinculado |
| CA-08 | Novo login não duplica usuário |
| CA-09 | Matrícula, nome e e-mail mapeados corretamente |
| CA-10 | Aluno recebe participante |
| CA-11 | Servidor recebe professor |
| CA-12 | Coordenador somente por atribuição administrativa |
| CA-13 | Vínculos desconhecidos não recebem acesso privilegiado |
| CA-14 | SUAP obrigatório em produção |
| CA-15 | argos-dev permanece funcional e separado |
| CA-16 | Configurações de token da T55 preservadas |
| CA-17 | Issuer e proxy corretos |
| CA-18 | Testes e análise estática aprovados |
| CA-19 | Plano B registrado quando necessário |
| CA-20 | Evidências e documentação atualizadas |
| CA-21 | PR revisado e integrado à develop |

Os identificadores CA desta tabela pertencem à SPEC-014 e não substituem o CA-07 da SPEC-016.

## 9. Plano de testes

| Teste | Cenário | Esperado |
|---|---|---|
| VT-01 | Importar realm argos | Importação válida |
| VT-02 | Importar argos-dev | Ambiente local funcional |
| VT-03 | Verificar provider desabilitado | Sem tentativa de autenticação SUAP |
| VT-04 | Habilitar sem credenciais | Configuração rejeitada com segurança |
| VT-05 | Primeiro login federado | Usuário criado e vinculado |
| VT-06 | Segundo login | Mesma identidade, sem duplicação |
| VT-07 | Mapear atributos | Matrícula, nome e e-mail corretos |
| VT-08 | Autenticar aluno | Papel participante |
| VT-09 | Autenticar servidor | Papel professor |
| VT-10 | Autenticar coordenador autorizado | Papel administrativo preservado |
| VT-11 | Vínculo desconhecido | Sem privilégios indevidos |
| VT-12 | Alterar vínculo simulado | Papéis atualizados conforme política |
| VT-13 | Identidade com e-mail coincidente | Sem associação insegura |
| VT-14 | Tentar acesso sem login | Rejeição |
| VT-15 | Tentar acesso alternativo local em produção | Rejeição |
| VT-16 | Verificar issuer | URL pública exata |
| VT-17 | Verificar token do argos-client | 18000 segundos |
| VT-18 | Verificar token da dashboard | Duração padrão preservada |
| VT-19 | SUAP indisponível | Novos logins falham com segurança |
| VT-20 | Validar Compose e JSONs | Configurações válidas |
| VT-21 | Validar configurações inválidas | CI rejeita |
| VT-22 | Limpeza do ambiente isolado | Sem redes ou contêineres abandonados |
| VT-23 | Login institucional real na dashboard | Acesso autorizado |
| VT-24 | Login institucional real no cliente | Token e fluxo de ingresso disponíveis |
| VT-25 | Ingresso com identidade institucional | Participação associada corretamente |

Diferenciar testes simulados, testes reais do broker e testes ponta a ponta com SUAP.

## 10. Casos oficiais para T42

| Caso | Resultado esperado | Status inicial |
|---|---|---|
| CT-001 | Professor acessa dashboard via SUAP | A EXECUTAR |
| CT-003 | Participante autentica no cliente via SUAP | A EXECUTAR |
| CT-005 | Participação vinculada à identidade SUAP | A EXECUTAR |
| TRN-05 | SUAP obrigatório para acesso | A EXECUTAR |

Consultar o Plano de Testes v5.6.

Não marcar PASS com base exclusivamente em inspeção de JSON, provider simulado, usuários fictícios ou teste isolado de token.

## 11. Evidências

Registrar:

- Versão do Keycloak.
- Protocolo utilizado.
- Endpoints e escopos confirmados.
- Configurações não sensíveis.
- Resultados dos testes.
- Claims anonimizadas.
- Resultados de autorização.
- Status de cada dependência.
- Pendências anteriores resolvidas.
- URL do CI.
- Limitações dos testes.
- Ações administrativas ainda necessárias.

Não incluir dados pessoais ou credenciais reais.

## 12. Definition of Done

- [x] Dependências conferidas (sem inferir aprovação institucional de issue fechada).
- [x] Pendências anteriores auditadas; matriz anterior em tests/t33/AUDITORIA.md.
- [ ] SUAP configurado no realm argos.
- [x] Credenciais externas protegidas no mecanismo preparatório; resolução comprovada com secret sintético no runtime.
- [x] Callback de produção confirmado no cadastro e arquitetura; execução institucional ainda pendente.
- [x] Login institucional real local informado pelo responsável; criação automática comprovada com OAuth2 sintético. Produção não validada.
- [ ] Identidade institucional real preservada; segundo login automatizado passou.
- [ ] Mapeamento institucional real; implementação e testes sintéticos passaram.
- [ ] Papéis no SUAP real após esta alteração; mapeamento nativo por grupos implementado, Docente real ainda não ensaiado.
- [ ] Confirmação integrada institucional; restrição e preservação do coordenador passaram na automação.
- [ ] SUAP obrigatório em produção.
- [x] Configurações da T55 preservadas e regressões rápidas executadas nas duas versões.
- [x] Ambiente isolado argos-dev validado pela regressão T55; integração real das aplicações não executada.
- [x] Plano B documentado e produção OFF; login real local informado pelo responsável.
- [x] Casos oficiais registrados como BLOCKED, sem PASS baseado em mock.
- [x] Evidências técnicas anonimizadas disponibilizadas para T42, com casos oficiais BLOCKED.
- [ ] CI verde.
- [x] README objetivo, com procedimentos administrativos T40 na SPEC-016.
- [x] Status da SPEC e índice sincronizados em EM TESTES, com aprovação original preservada.
- [ ] PR revisado por outra pessoa.
- [ ] PR integrado à develop.

## 13. Registro histórico da primeira etapa — 06/12/2026

Esta seção preserva o estado da primeira etapa (Plano B, anterior à confirmação
do formulário e à SPI). As pendências resolvidas posteriormente e o estado atual
estão na seção 17; não interpretar este registro como limitação atual do código.

### Resultado e limites

Implementada **a preparação do Plano B**, não a federação institucional completa.
[AUDITORIA.md](../../../tests/t33/AUDITORIA.md) registra a matriz anterior à mudança;
[RESULTADOS.md](../../../tests/t33/RESULTADOS.md) separa testes reais do Keycloak,
simulação OAuth2 e casos oficiais. [Roteiro administrativo/Insomnia](../../../tests/t33/README.md)
contém comandos exatos, resultados esperados, backup, aplicação e rollback;
[relatório final](../../../tests/t33/RELATORIO.md) cobre os itens solicitados.

- `compose.prod.yaml` fixa Keycloak **26.8.2**, com broker OAuth2 nativo e as
  correções dessa release. Base/desenvolvimento permanecem em **26.0.7**.
  Nenhuma produção foi atualizada. Migração testada em PostgreSQL exclusivo,
  inicialmente criado no 26.0.7, sem excluir dados do realm.
- Realms T55 permanecem byte a byte: `keycloak/realms/argos.json` sem usuários e
  `argos-dev.json` com as seis fixtures. Provider e atributos protegidos são patches
  em `keycloak/suap/`, aplicados apenas ao realm `argos`; não são realms adicionais.
- `tools/keycloak_t33_update.py`: dry-run padrão, preparação anterior do User
  Profile, backup privado sem sobrescrita, preflight, aplicação restrita,
  read-back/idempotência; nenhum delete de realm/usuário/client/chave/vínculo.
  Alias configurado por outro mecanismo é recusado; repetição sem SUAP_* não
  apaga credenciais previamente instaladas.
  `--import-realm` sozinho não instala esses patches em realm existente ou novo.
- `--prepare-profile` declara matrícula e atributos institucionais e restringe
  edição de username/nome/e-mail/identidade ao administrador. Mantém configurações
  de perfil não relacionadas. No teste inicial, sem declaração, a versão nova
  ocultava matrícula na Admin API; a preparação preservou sua visibilidade e claims.
- `SUAP_CLIENT_ID`/`SUAP_CLIENT_SECRET` são resolvidos explicitamente em memória,
  do ambiente ou `--env-file` privado, sem shell/interpolação recursiva. A troca de
  code no mock confirma o secret aplicado, não apenas a presença de placeholders.
  Nenhum valor real foi consultado ou usado; nenhum secret vai a client público.
- Provider `suap`, display SUAP, `oauth2`, Enabled OFF, Trust Email OFF, Store Tokens
  OFF. Nome/e-mail/username e ID externo têm configuração **provisória** baseada
  no cliente oficial histórico; não comprovam contrato autorizado atual.
- Fluxo `t33-institucional` somente com redirector REQUIRED para SUAP, sem cookie
  ou formulário local. Primeiro login somente Create User If Unique REQUIRED;
  conflito de e-mail/username não associa contas automaticamente. Preflight recusa
  outro IdP ativo ou overrides nos clients. Administração master permanece separada.
- Provider OFF depois da aplicação significa **novos logins indisponíveis**, não
  fallback local. Sessões/tokens antigos exigem transição administrativa explícita;
  ver janela de manutenção no roteiro. A API não verifica Not Before remoto de
  forma dinâmica, portanto revogar sessão não invalida sozinho JWT já emitido.
- `SUAP_ENABLED=true` é recusado antes de acessar a Admin API: sem credenciais,
  falta de credenciais; com credenciais, contrato/mappers/política ainda BLOCKED.
  O mock só é ativado pela fixture dentro do projeto descartável.

### Protocolo, endpoints e callback

A captura fornecida posteriormente pelo usuário confirma a aplicação OAuth2
ARGOS **ativa**, com Client type **Confidential** e grant **Authorization Code**.
A consulta inicial à #10 comprovava somente o pedido; o adendo da auditoria
registra a nova evidência sem reescrever a matriz inicial. O Client ID recebido
não foi incluído em arquivos versionados.

A captura não mostra callback, suporte OIDC, escopos, método post/basic ou
contrato de perfil. Não houve acesso autenticado ao SUAP nem troca de code real.
Nenhum endpoint de perfil está confirmado como autorizado para a aplicação atual.

| Fonte | Evidência | O que ainda falta |
| --- | --- | --- |
| Captura do cadastro fornecida pelo usuário | ARGOS ativo, Confidential, Authorization Code | Callback, suporte OIDC, escopos e contrato do perfil |
| Cliente oficial IFRN | `/o/authorize/`, `/o/token/`, `/api/eu/`, `identificacao`, `nome`, `email` | Formato real atual/escopos/método post ou basic |
| OpenAPI SUAP atual | `/api/rh/eu/`, EuSchema com `identificacao`, `nome`, `email`, `tipo_usuario` | Autorização para ARGOS, enumerações, estabilidade do ID e política de múltiplos vínculos |
| Discovery público ARGOS | HTTP 200, issuer público exato | Login institucional real e conectividade servidor→SUAP |

O caminho `/auth` foi confirmado no proxy e discovery. Callback definitivo da
arquitetura: `https://argos.murlok.dev/auth/realms/argos/broker/suap/endpoint`.
Issuer: `https://argos.murlok.dev/auth/realms/argos`. Registrar esse callback no
cadastro externo continua sendo ação do responsável T50. Nginx e headers da T34
foram preservados; não se alterou console/túnel do PR #50.
O log do broker foi limitado a ERROR e o dump de perfil desligado, pois o broker
nativo registra corpo de erro em WARN; os eventos de login continuam disponíveis.

### Lacuna dos mapeadores — decisão pendente antes da ativação

Não foi inventado um perfil institucional. O broker nativo mapeia seus campos
básicos, mas `UserAttributeMapper` e `ClaimToRoleMapper` OIDC declaram compatibilidade
somente `oidc`/`keycloak-oidc`. O mapper JSON base é abstrato e os concretos são
específicos dos providers sociais. Não configurar esses IDs como se fossem
mappers OAuth2 genéricos nem desabilitar verificações OIDC.

Alternativas avaliadas:

1. Se a instituição autorizar OIDC compatível, validar esse contrato e usar os
   mappers OIDC nativos, com os mesmos requisitos de segurança.
2. Para OAuth2 somente, aprovar uma **extensão mínima mantida neste repositório**,
   limitada a mapper sobre o JSON do broker nativo, sem reimplementar OAuth ou
   introduzir plugin externo sem manutenção. Revisar contra a versão fixa.
   Precisa validar campos obrigatórios e tipos antes de provisionar, extrair somente
   matrícula/nome/e-mail/vínculo/ID estável, impedir alteração de identidade e
   sincronizar somente concessões gerenciadas pela federação. Grupos internos
   gerenciados por vínculo podem distinguir essas concessões de roles administrativas
   diretas; isso exige revisão da equipe antes de implementação/ativação.

Não há extensão incluída nesta entrega. Contrato e política de vínculos múltiplos
precisam de confirmação institucional/equipe, e a extensão requer aprovação de
arquitetura/revisão humana. O script permanece bloqueado até uma revisão que
implemente e teste essa decisão. Não atribuir professor/coordenador por dados
provisórios. Aluno→participante e servidor→professor são requisitos preservados,
ainda **não implementados**. Coordenador continua somente administrativo,
com professor atribuído pelo administrador conforme contrato existente.

O backend foi consultado somente para leitura: usa `sub`, `matricula` String,
`name` e `realm_access.roles`, aceita `azp` dos dois clients ARGOS. Nenhum
consumidor foi alterado para acomodar esta preparação.

### Testes e casos oficiais

Keycloak real em projeto aleatório, PostgreSQL próprio e OAuth2 sintético sem
ID token. Testou atualização de banco, preservação de identidade federada e chaves,
preparação, repetição, substituição de credenciais, login básico do broker,
conflito de e-mail, ID ausente, tokens assinados e ausência de autoelevação.
Não comprova matrícula/vínculos do SUAP ou papéis automáticos.

| Caso oficial | Estado desta entrega | Motivo |
| --- | --- | --- |
| CT-001 | BLOCKED | Login SUAP real e papel professor automático não validados |
| CT-003 | BLOCKED | Contrato do perfil/escopos e login SUAP real no desktop pendentes |
| CT-005 | BLOCKED | Identidade institucional real + ingresso + associação no backend não executados |
| TRN-05 | BLOCKED | Fluxo simulado rejeita login local; transição de sessões e aplicações reais não validadas |

A suíte T55 passou em 26.0.7 e 26.8.2. A Admin API nova varia a ordem dos
conjuntos defaultClientScopes/optionalClientScopes; a comparação ordena somente
essas associações, sem remover campos ou ignorar alterações de valores. As
falhas intermediárias foram preservadas. A suíte foi parametrizada para a candidata.
Finalização T55 agora salva logs e usa `down` sem `-v` por projeto próprio, inclusive
em falhas, removendo redes/contêineres e preservando volumes. A T33 usa tmpfs,
portanto não deixa volumes persistentes. Não houve limpeza global de Docker.

### T40 e revisão

A obrigatoriedade do Compose prod/remoção do aviso já vieram do PR #49. Nesta
implementação: README reduzido, procedimentos administrativos movidos à SPEC-016,
status/índice sincronizados, timeout de 20 min, JSONs T33 e testes sintéticos no
mesmo workflow, mantendo `validate-infrastructure`. Ruleset apenas consultado.
CA-07 permanece A EXECUTAR; procedimento de branch/PR separados na SPEC-016.
CI remoto desta branch, revisão, commit/push/merge e deploy não foram executados.

Fontes: [release 26.8.2](https://github.com/keycloak/keycloak/releases/tag/26.8.2),
[upgrade 26.8.2](https://www.keycloak.org/docs/26.8.2/upgrading/),
[OAuth2 nativo](https://github.com/keycloak/keycloak/blob/26.8.2/services/src/main/java/org/keycloak/broker/oauth/OAuth2IdentityProvider.java),
[compatibilidade do mapper de atributos](https://github.com/keycloak/keycloak/blob/26.8.2/services/src/main/java/org/keycloak/broker/oidc/mappers/UserAttributeMapper.java),
[compatibilidade do mapper de roles](https://github.com/keycloak/keycloak/blob/26.8.2/services/src/main/java/org/keycloak/broker/oidc/mappers/ClaimToRoleMapper.java),
[cliente IFRN](https://github.com/ifrn-oficial/cliente_suap_django/blob/master/suap_backend/backends.py),
[OpenAPI SUAP](https://suap.ifrn.edu.br/api/openapi.json).

## 14. Continuação autorizada — cadastro sem OIDC e callback confirmados

O responsável confirmou no formulário de edição: ARGOS ativo, Confidential,
Authorization Code, Algorithm **No OIDC support**, callback exatamente
`https://argos.murlok.dev/auth/realms/argos/broker/suap/endpoint`. Escopos não são
exibidos no formulário. Existência/estado do cadastro, ausência de OIDC e callback
estão resolvidos; autorização dos dados/escopos, perfil e login real continuam
pendentes. Nenhum Client ID/Secret é incluído nesta atualização.

A continuação solicitada autoriza uma extensão Java mínima se necessária. A
avaliação segue a ordem exigida: broker OAuth2 nativo para a troca de code e perfil;
protocol mapper existente para emitir `matricula`; mapper SPI complementar apenas
para validar/importar atributos e sincronizar concessões. Os mappers OIDC não
são configurados em um provider OAuth2 incompatível. O broker não será refeito.

Plano autorizado e executado nesta continuação:

1. Revalidar fontes oficiais IFRN e SPI 26.8.2, documentando o que a documentação
   comprova e o que ainda depende de autenticação institucional controlada.
2. Preparar ferramenta local para observar somente estrutura/tipos e enums não
   identificadores após Code+state, usando callback cadastrado em ambiente
   isolado com TLS válido; sem compartilhar credenciais ou tokens com o agente.
3. Implementar um Identity Provider Mapper sobre a SPI oficial, dependências
   fixadas, build reproduzível e integração na imagem de produção. Contrato de
   teste explicitamente sintético/provisório, sem presumir enums reais do IFRN.
4. Conceder roles por grupos internos exclusivos da federação; sincronizar apenas
   essas associações, preservando roles administrativas diretas e outros grupos.
   Coordenador nunca vem do perfil. Vínculo ausente/desconhecido não concede
   roles automáticas; vínculo múltiplo segue a resposta do responsável:
   **“A instituição deverá indicar o vínculo de atuação.”** Apenas um campo
   institucional confirmado pode selecioná-lo; sem indicação válida não há
   concessão automática. Nenhum parâmetro enviado pelo cliente decide o papel.
5. Validar com Keycloak real, repetir regressões afetadas e preservar evidências
   anteriores. A instalação permanece desligada; qualquer ativação real exige
   contrato validado e autorização explícita da equipe, fora desta execução.

### Resultado da continuação — 06/12/2026

A SPI complementar foi implementada em `keycloak/suap-mapper`, serviço oficial
`IdentityProviderMapper`, ID `argos-suap-profile-v1`, compatível apenas com
`oauth2`, realm `argos` e alias `suap`. Valida ID/matrícula/nome/email antes de
provisionar, recusa mudança de identidade, sincroniza atributos e somente grupos
reservados da federação. Roles administrativas diretas/outros grupos são
preservados. Coordenador nunca vem do perfil; nomes/enums/seleção de atuação do
contrato de teste são **sintéticos**, sem afirmar correspondência ao SUAP real.

A imagem `argos-keycloak:26.8.2-t33.1` em `compose.prod.yaml` acrescenta o JAR à
base oficial 26.8.2 fixada por digest. Build Java 21/Maven 3.9.12, dependências e
plugins fixos, seis testes Java aprovados e dois builds limpos com SHA idêntico.
A SPI usa interfaces/contexto da versão fixa; upgrades exigem revisão e repetição
dos testes. Base/dev e realms T55 permanecem intactos. Nenhum servidor atualizado.

`tools/keycloak_t33_federation.py` instala mapper/grupos/configuração com dry-run,
backup privado e idempotência, mantendo provider OFF. Ativação tem caminho
separado: contrato institucional com evidências de escopos/perfil/ID estável/login
Code, referência de autorização, `--activate` e SUAP_ENABLED=true privado.
Template provisório/fixture sintética são recusados antes da Admin API. Flags,
flows, roles/grupos e configuração instalada são reconferidos antes de ativar.
O preparador do Plano B continua sem habilitar federação e não sobrescreve mapper.

Fontes oficiais não definem o contrato autorizado atual com detalhes suficientes.
Foi preparado `tools/suap_contract_probe.py`, com Code/state/cookie/uso único,
callback cadastrado exato e TLS confiável em VM isolada. Tokens, code, secrets e
valores pessoais não são impressos; saída só de estrutura/tipos e enums
explicitamente conhecidos. Nenhum login SUAP real foi realizado pelo agente.
[Pesquisa e procedimento controlado](../../../tests/t33/CONTRATO-SUAP.md).

[Resultados atuais](../../../tests/t33/RESULTADOS.md): T33 com Keycloak real e perfil
sintético PASS, T55 na nova imagem PASS, tokens 18000/300 s, campos/roles/vínculos/
atuação/conflitos/ausências/idempotência e limpeza aprovados. Estáticos: 8 de
preparação, 11 de contrato/coletor, 5 T02/T55; Java: 6. Falhas intermediárias e
resultados anteriores preservados em arquivos separados. CT-001, CT-003, CT-005 e
TRN-05 continuam **BLOCKED**. Ociosidade de 31 min, CI remoto e CA-07 A EXECUTAR.

Plano A tem solução técnica pronta para revisão, ainda dependente do contrato
real: endpoint de perfil autorizado, escopos mínimos, post/basic, ID estável e
campos/enums de vínculo/atuação. Depois da confirmação, atualizar fixture/contrato
se necessário e repetir testes; ativar só com autorização da equipe e transição de
sessões planejada. Plano B preservado/OFF, demonstração em argos-dev. Não houve
commit/push/merge/deploy. A política de atuação foi registrada nesta spec; eventual
alteração de `docs/project` exige PR próprio/revisão do Murilo, conforme AGENTS.

## 15. Consolidação autorizada — candidato e homologação, 06/12/2026

O responsável consolidou as descobertas manuais: DNS/HTTPS/Nginx/dashboard 200,
realm argos e issuer público `/auth` confirmados; Swagger `/api/rh/eu/`, sem
parâmetros, atributos identificacao/nome/primeiro_nome/ultimo_nome/email/tipo_usuario
e autenticação OAuth2TokenAuth HTTP Bearer documentados. A resposta contém outros
dados pessoais, que não fazem parte do mapeamento. HTTP 200 de `/api/token/pair`
foi informado pelo responsável e não comprova o Code da aplicação ARGOS.

Configuração candidata adotada, externa e ajustável pelo contrato JSON:

| Propriedade técnica | Valor |
| --- | --- |
| providerId / alias / realm | oauth2 / suap / argos |
| authorizationUrl | https://suap.ifrn.edu.br/o/authorize/ |
| tokenUrl | https://suap.ifrn.edu.br/o/token/ |
| userInfoUrl | https://suap.ifrn.edu.br/api/rh/eu/ |
| defaultScope | identificacao email |
| userIDClaim / userNameClaim | identificacao / identificacao |
| givenNameClaim / familyNameClaim | primeiro_nome / ultimo_nome |
| fullNameClaim / emailClaim | nome / email |
| clientAuthMethod | client_secret_post candidato, configurável |

As chaves givenNameClaim/familyNameClaim foram confirmadas no código oficial
OAuth2IdentityProviderConfig 26.8.2. O broker usa nome como fallback quando ambos
os nomes parciais faltam. A SPI preserva nome integral no atributo protegido
suap_nome; o mapper nativo de atributo no scope profile emite esse valor como name,
preservando nomes do meio independentemente de primeiro_nome/ultimo_nome.
Identificacao é ID/matrícula candidato, sujeito à confirmação de semântica e
estabilidade; sub continua sendo o emitido pelo Keycloak. Perfil sem parâmetros,
sem cookie SessionAuth, JWTAuth direto ou TrustedAppAuth como alternativa.

A SPI 1.0.2 passou a importar os nomes parciais e minimizar o JSON no contexto
antes da serialização do primeiro login: só identidade validada e vínculo
canônico prosseguem. Não persistir CPF, passaporte, nascimento, sexo, foto, emails
extras ou perfil integral. A resposta completa é recebida temporariamente para
extrair os campos necessários; dumps/logs de perfil permanecem desabilitados.

Imagem proposta final: argos-keycloak:26.8.2-t33.3, mesma base oficial fixa 26.8.2
por digest e Maven/Java fixos. Nove testes Java e build reproduzível; t33.1 e suas
evidências anteriores preservados. Não houve atualização automática do servidor.

Foi implementado tools/keycloak_t33_homologation.py com Compose exclusivo: Docker
local/socket Unix, projeto aleatório, realm argos novo/vazio, banco em tmpfs,
gateway TLS loopback e logs brutos desativados. --enable-for-test alcança somente
o contêiner criado na execução, validando labels, marcador do realm e origem
loopback; não recebe URL de produção. A ativação de produção mantém seus gates.
Enter/SIGINT/SIGTERM limpam apenas o ensaio. O [roteiro de 19 etapas](../../../tests/t33/HOMOLOGACAO.md)
cobre validação, automação, homologação, conta/atributos/roles, Insomnia, aplicações,
limpeza, servidor/ativação e rollback, com resultados esperados e limites.

Callback definitivo continua exclusivamente o de produção. A opção dev informada
é apenas para ensaio excepcional autorizado; múltiplas URIs no cadastro SUAP são
separadas por espaços, não vírgulas. O roteiro atual não precisa dessa exceção,
pois usa a URI de produção resolvida só na VM isolada. Não altera argos-dev.

As confirmações remanescentes serão feitas na homologação real, sem bloquear os
componentes testáveis: aceitação do access token OAuth2 pelo perfil, escopos
concedidos, método confidencial, ID e valores reais de vínculo/atuação. Template
continua provisório e enums não observados permanecem vazios, sem auto grants.
Plano A tecnicamente preparado; Plano B preservado/OFF. Nenhum caso institucional
integral é aprovado por simulação. Resultados efetivos em [RESULTADOS.md](../../../tests/t33/RESULTADOS.md)
e comparação integral com a issue em [RELATORIO.md](../../../tests/t33/RELATORIO.md).

## 16. Perfil observado e revisão nativa — 06/12/2026

O responsável confirmou resposta autenticada de /api/rh/eu/: identificacao é
matrícula String com zeros; tipo_usuario=Aluno observado; email vazio com
email_academico/email_preferencial preenchidos. Docente é o valor esperado
informado pela equipe com experiência anterior, adotado sem bloquear o código,
a confirmar no ensaio docente. A consulta não comprova token Code do cadastro ARGOS.
Campos extras pessoais não são importados. Fixture nova inteiramente sintética.

O contrato de identidade não exige email; backend consultado apenas para leitura
confirma nullable e ausência de gravação no provisionamento. Configuração nativa
de User Profile declara email opcional e mantém suas permissões/validadores.
Política proposta: email válido, senão email_academico válido, senão
email_preferencial válido; sem todos, ausência permitida; nunca inventar/verificar
endereço ou guardar todos. A SPI 1.0.2 preservada não implementa essa política e
seu instalador/ativador agora recusam o novo contrato antes da Admin API.

Foi executado tests/t33/native_runtime.py em imagem **oficial 26.8.2 por digest**,
verificando zero JAR em providers. Matrícula é emitida de username por
**oidc-usermodel-property-mapper**, mantendo ID e tipo String nos dois clients,
sem alterar sub. Primeiro/segundo login, nome observado, PKCE e tempos passaram.
IdP/flows permanecem nativos; instalador separado tools/keycloak_t33_native.py
oferece dry-run/backup/idempotência e mantém OFF. Não migra nem remove SPI existente.

Correção da análise anterior: mappers OIDC de claims não anunciados compatíveis
com oauth2 executam via API nesta versão, usando o contexto de perfil compartilhado.
Foram testados sem assumir compatibilidade só pela UI. Claim→Role direto remove
professor administrativo; Advanced Claim→Group preserva roles diretas e funciona
para vínculos simples, mas na configuração testada concede os dois grupos em
perfil múltiplo, mesmo com indicação de atuação Aluno. Não foi instalada essa
configuração diagnóstica na produção. EmailClaim seleciona uma única propriedade:
campos alternativos fixos funcionam, prioridade/validação entre eles não.

A [matriz completa](../../../tests/t33/REVISAO-NATIVA.md) registra resultados efetivos,
fontes fixas, tentativas corrigidas e proposta mínima para aprovação. Native-review
PASS significa experimento concluído, não toda a federação atendida. Banco não
continha atributos pessoais extras ou tokens externos; não se afirma sanitização
do contexto transitório bruto nativo. Casos de array/atuação são sintéticos e não
representam uma nova alegação sobre o formato real de vínculos múltiplos do IFRN.

A preferência da equipe por remover Java foi aplicada primeiro na investigação e
nos componentes nativos. A condição para retirar completamente o módulo não foi
satisfeita: Java/POM/Dockerfile e evidências anteriores permanecem preservados,
sem ampliação. Proposta: manter Code/identidade/matrícula/nomes nativos e reduzir a
SPI a seleção segura de email e concessões por vínculo/atuação. O pedido exige
justificativa/aprovação antes de consolidar Java; a aprovação foi solicitada e não
foi presumida. O usuário decidiu **manter apenas a revisão nativa e a proposta,
sem alterar Java**. A proposta remanescente não foi implementada nem promovida.

A homologação recebeu --native-review, usando imagem oficial e sem build Maven;
[roteiro atual de oito etapas](../../../tests/t33/HOMOLOGACAO.md). O CI preserva
validate-infrastructure, timeout 20 min e produção obrigatória, acrescentando a
revisão nativa. A imagem customizada anterior em Compose prod é preservada como
candidata, sem aprovação implícita para email vazio. Dev/base/realms e tarefas dos
colegas permanecem intactos. Plano B OFF, CT-001/003/005/TRN-05 BLOCKED integralmente;
CI remoto/CA-07/ociosidade longa/revisão/merge A EXECUTAR. Nenhum servidor foi alterado.

Decisão final do usuário nesta revisão: “Manter apenas a revisão nativa e a
proposta, sem alterar Java.” Escopo autorizado concluído com evidências e
homologação parcial. Não há aprovação pendente a presumir nem autorização para
ampliar/remover o módulo; eventual implementação exige nova instrução explícita.

## 17. Remoção autorizada da extensão — 06/12/2026

Após a revisão, o usuário determinou remover as complexidades porque utilizará
somente o nativo. Esta instrução substitui a decisão anterior de preservar Java.
Foram removidos módulo keycloak/suap-mapper (fontes, testes, POM e artefatos),
Dockerfile/.dockerignore exclusivos da imagem customizada e instalador Python da
SPI. Compose prod e homologação usam a imagem oficial 26.8.2 por digest, sem build
local. Base/dev e realms T55 não foram alterados. Nenhum servidor foi atualizado.

Validação do contrato, projeção do provider e guardas de fluxo foram mantidas em
keycloak_t33_native.py, sem código de grupos/ativação/SPI. Homologação tem um único
caminho nativo e deixou de exigir --native-review. A suíte canônica runtime.py é
nativa; loader/suíte duplicados e fixture exclusiva da extensão foram removidos.
CI preserva check/timeout/produção obrigatória, sem compilação Java/imagem própria,
com T33/T55 na imagem oficial. Evidências anteriores preservadas como históricas.

User Profile protege username/nome/email/matrícula; os três atributos exclusivos
da extensão não são mais adicionados pela política. Não se apagam dados preexistentes.
A migração administrativa de instalações que usaram a SPI exige backup, IdP OFF,
retirada explícita do mapper antigo e restauração de full name se necessário,
preservando identidades/grants/keys. O roteiro documenta essa etapa; nada foi
executado em ambiente compartilhado.

A remoção não elimina requisitos: seleção de um campo de email e política segura
de papéis permanecem as limitações comprovadas. Provider OFF e casos oficiais
BLOCKED; não houve grant incondicional/fallback local para declarar sucesso.
[Roteiro atual](../../../tests/t33/HOMOLOGACAO.md), [relatório](../../../tests/t33/RELATORIO.md).

## 18. Ensaio localhost autorizado — 06/12/2026

A pedido do usuário, reutilizar o .env dev, somente acrescentando ID/secret SUAP,
sem configuração manual do IdP. Adaptados o Compose e a ferramenta de homologação
existentes para Keycloak oficial 26.8.2, banco próprio tmpfs e realm argos-dev sem
fixtures. Callback http://localhost:8081/realms/argos-dev/broker/suap/endpoint exige
autorização no cadastro SUAP. Não são necessários TLS/hosts/Nginx locais.
Um Compose up e um comando administrativo aplicam/habilitam apenas o ensaio,
selecionando email_academico; o usuário realiza o Code real no navegador.
Helpers existentes de perfil/Plano B/nativo são reutilizados com escopo local.
Não há concessões automáticas ARGOS, upgrade do banco habitual ou ação em produção.
[Roteiro e verificações](../../../tests/t33/HOMOLOGACAO.md). Casos integrais e lacunas
continuam pendentes; nenhum commit/push/merge/deploy autorizado.

Validação local: 29 testes estáticos/contrato PASS; Compose ensaio/base/dev/prod
válidos com exemplos; smoke oficial comprova callback exato e reaplicação, sem
contatar SUAP. Cleanup PASS e recursos Docker existentes preservados por comparação
de IDs. [Evidências](../../../tests/t33/localhost-evidencias.jsonl). Code real e casos
integrais permanecem pendentes; não se declara autenticação institucional concluída.

## 19. Papéis nativos e contrato String — 07/12/2026

Instrução explícita do usuário substitui a seleção hipotética entre múltiplos
vínculos: GET /api/rh/eu/ documenta tipo_usuario String e a consulta real confirmou
o formato. O SUAP indica o vínculo da identidade autenticada. Não há evidência de
array legítimo. Aluno → participante; Docente → professor; demais valores canônicos
String sem concessão automática; coordenador exclusivamente administrativo.

keycloak/suap/roles.json declara dois grupos exclusivos, uma realm role por grupo
e dois Advanced Claim to Group nativos com igualdade (regex false) e FORCE.
keycloak_t33_native.py instala esse fragmento com os helpers existentes, backup,
preflight, read-back e reaplicação idempotente. Refusa grupos alheios/roles compostas
e mappers divergentes; não adota nem apaga grants administrativos. Homologação
reutiliza o mesmo comando local; nenhuma ação executada em produção.

Compatibilidade: mapper declara apenas oidc/keycloak-oidc; oauth2 genérico não o
anuncia no painel. A instalação é via Admin REST API e a execução é testada na
imagem oficial 26.8.2 fixada por digest. Não há garantia declarada para OAuth2 em
outras versões. Testes negativos preservam arrays como violações do contrato;
o mapper pode conceder participante/professor diante deles. Strings com espaços
externos são normalizadas por trim e também podem conceder papel: requisito de
comparação literal bruta não é totalmente atendido. Nenhum desses contraexemplos
é declarado seguro. Não foram introduzidos validadores próprios ou lógica de vínculos.

Email permanece fixo em email_academico, sem fallback personalizado, opcional e
não verificado. O contrato registra origem dos dados: Aluno observado; Docente
informado pela equipe; escopos mínimos e estabilidade institucional do ID não são
inferidos do login local.

**Login real informado pelo responsável:** após o roteiro localhost, o usuário
relatou conseguir autenticar e acessar seus dados. Registro documental em
07/12/2026, sem perfil, senha ou token. Esse relato precede os novos mappers e não
comprova roles desta revisão, login docente ou integração dashboard/desktop/API.
Os testes automatizados continuam inteiramente sintéticos.

[Relatório atual](../../../tests/t33/RELATORIO.md),
[resultados](../../../tests/t33/RESULTADOS.md),
[repetição local e token](../../../tests/t33/HOMOLOGACAO.md).
Seções 13–18 preservam o histórico anterior e não definem o contrato vigente de vínculos.
CI remoto/CA-07 da SPEC-016, longa ociosidade, aplicações e revisão/merge continuam
pendentes. Nenhum commit/push/merge/deploy ou ativação em produção autorizado.

Execução em 07/12/2026: 31 testes estáticos/de contrato PASS; casos canônicos de
papéis/grupos FORCE e preservação administrativa PASS nos dois clients; JWT com
matricula String, assinatura/issuer/azp/tempos válidos. T02/T55 padrão, ensaio
localhost/reaplicação, Compose base/dev/prod/localhost e checks locais do CI
(Actionlint 1.7.7, ShellCheck 0.11.0, Nginx, sintaxe) PASS. Arrays e trim aparecem
como LIMITATION explícita na evidência; não se considera o requisito estrito de
nenhum grant para qualquer valor divergente integralmente satisfeito.
Contêineres/redes anteriores idênticos; volumes habituais e 4 novos próprios T55
preservados. [Conferência final](../../../tests/t33/native-roles-verificacoes.json).

## 20. Correção do provisionamento dos papéis

O fragmento `keycloak/suap/roles.json` já declarava o contrato correto.
Em `tools/keycloak_t33_update.py`, o preflight do Plano B aceitava somente
`argos` com provedor desligado. O instalador nativo dependia desse preflight e
recusava mappers divergentes. O Compose habitual de desenvolvimento ainda usava
26.0.7, anterior ao OAuth2 genérico da T33. Alterar o JSON inicial ou reiniciar
o Keycloak não instalava esses recursos em realms existentes, que são pulados
pelo `--import-realm`. [Importação de realms no Keycloak](https://www.keycloak.org/server/importExport#importing-a-realm-during-startup).

No ensaio antes da correção, o broker autenticou as contas sintéticas e emitiu
tokens. O aluno autenticado sem mapper de aluno e o docente já federado com
mapper em `IMPORT` ficaram sem grupo/papel institucional. Isso localiza a falha
reproduzida na atribuição pelo broker. A leitura pública do issuer em
`https://argos.murlok.dev/auth/realms/argos` confirmou o caminho do Nginx.
O estado dos mappers na instância publicada depende da inspeção administrativa
pelo responsável do deploy.

O modo `--roles-only` do instalador nativo aplica pelo Admin REST API a mesma
política nos dois realms. Cria grupos e associações ausentes, cria mappers que
faltam e atualiza os mappers reconhecidos com desvio sem trocar seus IDs. O
dry-run mostra o plano, a aplicação registra a configuração anterior dos
recursos afetados em backup privado e consulta a API para conferir o resultado.
A execução repetida sem mudança é uma operação de leitura.

| Claim institucional `tipo_usuario` | Grupo do broker em FORCE | Realm role em `realm_access.roles` |
| --- | --- | --- |
| `Aluno` | `/suap-alunos` | `participante` |
| `Docente` | `/suap-docentes` | `professor` |
| Outro valor String ou campo ausente | Nenhum grupo T33 | Nenhum papel automático |

O primeiro login cria a associação e novos logins pelo broker atualizam as
contas existentes. O papel `coordenador` e demais concessões administrativas
continuam gerenciados fora dos dois grupos T33. A versão nativa 26.8.2 aceita
elementos de arrays e normaliza espaços externos, limites registrados na seção
19 para dados fora do contrato String canônico. A observação institucional de
`Aluno` e o relato da equipe sobre `Docente` constam do contrato e das evidências
sanitizadas da T33.

O Compose de desenvolvimento usa o mesmo digest da produção, com o realm,
portas, banco, volumes e contas fictícias do ambiente habitual. A preparação
opcional `--prepare-local .env` registra um provedor local inicialmente
desligado e usa um mapper nativo da claim `identificacao` para preencher o
atributo `matricula` em contas SUAP. Os protocol mappers dos clients locais
continuam emitindo o atributo que as contas fictícias já usam. Em produção, a
instalação T33 mantém a configuração do realm `argos` e seu mapper de matrícula.
As instruções de [homologação](../../../tests/t33/HOMOLOGACAO.md) e
[produção](../deploy.md#atualizar-os-papéis-suap) cobrem instalações novas
e atualização de realms existentes.

### Validação em 09/12/2026

| Comando | Evidência |
| --- | --- |
| `python3 tests/t33/check_config.py` e `python3 tests/t33/test_contract_tools.py` | 27 testes estáticos/de contrato aprovados |
| `python3 tests/t33/runtime.py` | No realm `argos` isolado, a atualização corrigiu os mappers e as associações em um IdP ativo, preservou IDs, usuários, vínculos, sessões e concessões administrativas. Valores desconhecidos e ausentes ficaram sem papel automático. JWTs assinados saíram com os papéis previstos nos dois clients. |
| `python3 tests/t33/runtime.py --realm argos-dev` | A migração de 26.0.7 para 26.8.2 preservou o PostgreSQL, o realm e as seis contas. O login local fictício manteve matrícula e papel. A atualização de grupos/mappers, primeiro login, novo login de usuário federado e reaplicação idempotente passaram. |
| `docker compose --env-file .env -f compose.yaml -f compose.override.yaml config --quiet` e `docker compose --env-file .env.prod.example -f compose.yaml -f compose.prod.yaml --profile '*' config --quiet` | Compose válido em desenvolvimento e produção |
| Backend `./mvnw -o -B -pl application -am -Dtest=CurrentUserTest,SecurityTestJwtTest -Dsurefire.failIfNoSpecifiedTests=false test` | 23 testes passaram. A primeira execução no sandbox bloqueou a inicialização do agente Mockito e a reexecução autorizada passou. |
| Dashboard `npm test -- src/routes/index.test.tsx --maxWorkers=1` | Em `develop`, 20 passaram. Falhou o teste da antiga rota de prévia que esperava o título `Prova 2 · Redes I`. |
| Dashboard `npm test -- src/routes/index.test.tsx --maxWorkers=1 -t 'CT-012\|CT-091\|protege Coordenação\|nega acesso a conta'` | 18 testes de autorização passaram, incluindo o acesso negado para participante. |

O backend converte `realm_access.roles` em authorities e autoriza as operações
do cliente conforme o papel. A dashboard abre a área de sessões para professor
e coordenador. O cliente desktop usa o token emitido pelo Keycloak e deixa
a autorização de ingresso para a API. Os ensaios do Keycloak usaram apenas
contas sintéticas e foram executados em sequência. Pendente a homologação pessoal
no SUAP, a validação das interfaces com login institucional e a aplicação em
produção.

## 21. Regressão da preparação no CI do PR #74 — 09/12/2026

O [PR #69](https://github.com/Argos-Exam-Monitor-System/argos-infra/pull/69)
introduziu `enabled: true` em `keycloak/suap/provider.json` na `main` pelo
commit `cb6af33`. O merge provisório `bdfb71d` do PR #74 incorporou esse valor.
`provider()` copiava `enabled` do JSON depois de validar `SUAP_ENABLED`, que
assume `false` na ausência da variável. Os dois testes falharam em `enabled`,
com e sem credenciais sintéticas. `storeToken`, `trustEmail` e
`addReadTokenRoleOnCreate` estavam em `false`.

A função `provider()` agora define `enabled: false` na configuração em memória
usada para preparar `argos` e cadastrar um novo provedor com `--prepare-local`
em `argos-dev`. As credenciais continuam sendo resolvidas literalmente. A
preparação recusa `SUAP_ENABLED=true` antes de acessar a API administrativa e
a habilitação segue o procedimento institucional. Para realms existentes,
`--roles-only` lê o estado do IdP e atualiza os mappers e grupos gerenciados,
preservando o estado de ativação e as credenciais do provedor.

`check_config.py` reproduziu as duas falhas no checkout usado pelo
[Infra CI](https://github.com/Argos-Exam-Monitor-System/argos-infra/actions/runs/48360812437).
Com a correção aplicada à mesma árvore, passaram 9 testes de configuração,
incluindo a regressão com o template ativo, e 19 testes de contrato. O Compose
base, de desenvolvimento e de produção passou em `config --quiet` com os
arquivos de exemplo. Os JSONs do CI e `git diff --check` também passaram.

`python3 tests/t33/runtime.py` e `python3 tests/t33/runtime.py --realm argos-dev`
passaram em sequência com Keycloak oficial e OAuth2 sintético. Confirmaram o
cadastro inicial desabilitado, os papéis no primeiro login e no retorno de
usuários federados, a preservação do IdP ativo, das contas, dos vínculos e das
sessões durante a atualização e a reaplicação idempotente. O cenário `argos`
também confirmou a preservação das atribuições e grupos administrativos, e
`argos-dev` preservou as seis contas de teste durante a migração para 26.8.2.
Ambos os projetos isolados liberaram seus contêineres e redes.

O smoke de homologação, a regressão T02/T55 e a suíte de temas seguem no check
`validate-infrastructure`. As duas suítes da T33 cobrem a mudança de preparação.
O login institucional real e a configuração do servidor publicado ficaram
fora dos ensaios sintéticos.

## 22. Preenchimento da matrícula no cadastro SUAP

O IdP `suap` usa `identificacao` como ID federado e como username, conforme
`keycloak/suap/provider.json`. O instalador nativo de produção também mapeava
`username` para a claim `matricula` (String) no access token dos dois clients.
O atributo no User Profile já podia existir, mas `tools/keycloak_t33_native.py`
instalava a importação do SUAP somente em `argos-dev`, com o mapper
`t33-suap-matricula-dev`. Por isso a configuração anterior de produção emitia
JWTs com a claim mesmo com o cadastro do usuário sem o atributo.

Os dois realms usam o mapper nativo `t33-suap-matricula`
(`oidc-user-attribute-idp-mapper`), de `identificacao` para o atributo
`matricula`, em `FORCE`. O mapper é declarado para OIDC no Keycloak 26.8.2
e foi exercitado com o OAuth v2 genérico na mesma versão pelo Admin REST API.
As novas instalações da T33 já o incluem. O modo `--matricula-only` atualiza
instalações existentes sem reinício e reaproveita o ID do mapper local
anterior. O atributo fica editável pelo administrador no User Profile, que
preserva as demais regras. A mesma identidade federada recebe o valor no
primeiro login e a cada novo login pelo SUAP, com `sub` e vínculo preservados.
Uma sessão SSO já aberta pode ser reutilizada sem voltar ao broker. Use uma
janela privada nova para testar a sincronização.

Os protocol mappers instalados continuam emitindo `matricula` como String.
Em `argos`, o instalador nativo mantém a origem `username`. Em `argos-dev`,
os dois clients continuam lendo o atributo, que também abastece os tokens das
seis contas fictícias. O backend usa a claim `matricula`, vincula a identidade
pelo `sub` e persiste a matrícula textual na primeira operação que registra o
usuário. A sessão e o ingresso referenciam o ID interno da API, que também
identifica o autor nos eventos de auditoria. No cenário reproduzido, a claim
emitida a partir do username já fornecia a matrícula que essas operações usam.
Registros já vinculados ao mesmo
`sub` continuam sendo reutilizados pela API.

O contrato do SUAP exige `identificacao` como String. No ensaio sem o campo, o
broker rejeitou o login antes do provisionamento. O Keycloak 26.8.2 converteu para texto um
número JSON fornecido pelo mock. A conversão já existe na extração do ID e do
username pelo broker. Zeros à esquerda são preservados quando a origem envia
a String canônica.

O procedimento usa dry-run, backup privado da configuração afetada na
aplicação e verificação idempotente. A aplicação da matrícula pode ocorrer
com o SUAP ativo e preserva a política de grupos, os clients e o IdP. Os
procedimentos estão no [roteiro local](../../../tests/t33/HOMOLOGACAO.md) e
no [guia de produção](../deploy.md#atualizar-o-preenchimento-da-matrícula-suap).

### Validação em 10/12/2026

| Comando | Resultado |
| --- | --- |
| `python3 tests/t33/check_config.py` | 9 testes aprovados. |
| `python3 tests/t33/test_contract_tools.py` | 22 testes aprovados, incluindo o callback TLS em loopback, a detecção de colisão e o reaproveitamento do mapper anterior. |
| `python3 tests/t33/runtime.py` | No realm `argos` isolado, a regressão foi reproduzida com a claim já presente nos dois JWTs. A correção com SUAP ativo preencheu o atributo no primeiro login e no retorno das contas federadas. O ensaio confirmou String com zeros à esquerda, assinatura dos JWTs, backup privado, papéis, vínculos e reaplicação sem escritas. |
| `python3 tests/t33/runtime.py --realm argos-dev` | Passou com o mesmo PostgreSQL ao migrar de 26.0.7 para 26.8.2. Preservou o ID do mapper anterior, as seis contas fictícias, seus atributos e o login local. Cobriu as contas federadas e os dois clients. |
| `python3 tools/keycloak_t33_homologation.py --smoke-test` | Instalação, reaplicação e callback de localhost conferidos com dados sintéticos. Contêineres e rede liberados. |
| `docker compose config --quiet` com os arquivos de desenvolvimento e produção | Os dois modelos passaram. O modelo de produção usou `.env.prod.example`. |
| Maven com os filtros de `CurrentUserTest`, `SecurityTestJwtTest`, `SessionsApiIntegrationTest`, `HistoryAndCoordinationIntegrationTest` e `AuditIntegrationTest` | 27 testes aprovados, incluindo criação e propriedade de sessão, criação pelo coordenador, associação de participante e autoria da auditoria. |

Os dois ensaios de runtime liberaram seus contêineres e redes. A
homologação com conta institucional no ambiente habitual e a aplicação pelo
responsável na VPS seguem pendentes.
