# SPEC-014 — Federação do Keycloak com o SUAP

## Metadados

| Campo | Valor |
|---|---|
| Repositório | argos-infra |
| Issue | #14 |
| Tarefa | T33 |
| Status | APROVADA |
| Versão | 1.0 |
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

### RT-09 — Papéis

Mapear os vínculos institucionais conforme a issue:

- Aluno → participante.
- Servidor → professor.
- Coordenador → atribuição administrativa.

Não atribuir coordenador por e-mail, nome, matrícula, vínculo genérico ou dados fornecidos pelo cliente.

O coordenador deverá possuir o papel professor quando exigido pelos contratos existentes.

Vínculos desconhecidos, ausentes ou incompatíveis não deverão receber permissões privilegiadas.

Definir o comportamento de vínculos múltiplos conforme decisão da equipe.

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

- [ ] Dependências conferidas.
- [ ] Pendências anteriores auditadas.
- [ ] SUAP configurado no realm argos.
- [ ] Credenciais protegidas.
- [ ] Callback institucional validado.
- [ ] Primeiro login cria usuário.
- [ ] Identidade preservada em logins seguintes.
- [ ] Matrícula, nome e e-mail corretamente mapeados.
- [ ] Papéis atribuídos conforme vínculo.
- [ ] Coordenador exclusivamente administrativo.
- [ ] SUAP obrigatório em produção.
- [ ] Configurações da T55 preservadas.
- [ ] Ambiente local permanece funcional.
- [ ] Login real validado ou Plano B documentado.
- [ ] Casos oficiais registrados conforme resultados reais.
- [ ] Evidências disponibilizadas para T42.
- [ ] CI verde.
- [ ] README objetivo.
- [ ] Status da SPEC e índice sincronizados.
- [ ] PR revisado por outra pessoa.
- [ ] PR integrado à develop.