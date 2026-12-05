# SPEC-029 — Realm: validade dos tokens e realm de produção

## Metadados

| Campo | Valor |
|---|---|
| Repositório | argos-infra |
| Issue | #29 |
| Tarefa | T55 |
| Tipo | Feature |
| Status | APROVADA |
| Versão | 1.0 |
| Responsável | @vix-git |
| Sprint | Sprint 7 |
| Estimativa | 2 SP |
| Dificuldade | Baixa |
| Frente | Infra |
| Dependência | #6 — T02 |
| Branch | feature/realms-dev-producao |
| Destino | develop |

Issue oficial: https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/29

## 1. Contexto

A T02 estabeleceu o realm versionado argos-dev, contendo os clients, papéis, usuários fictícios e mapeadores necessários ao desenvolvimento local do ARGOS.

A T55 complementa essa configuração conforme as decisões PD-14 e 0312-Q13, registradas em 03/12/2026.

O sistema necessita de uma configuração de autenticação adequada para avaliações longas, além da separação entre os ambientes de desenvolvimento e produção.

## 2. Objetivo

Configurar o Keycloak para emitir access tokens com validade de cinco horas para o argos-client, ampliar os limites da sessão SSO e disponibilizar um realm específico para produção, preservando a configuração de desenvolvimento.

## 3. Referências obrigatórias

- Issue #29 — T55.
- Issue #6 — T02.
- SPEC-006.
- PD-14 — decisão de 03/12.
- 0312-Q13 — decisão de 03/12.
- docs/project/contratos/identidade.md.
- docs/project/decisoes.md.
- Plano de Testes v5.6.
- CT-098.
- CT-099.
- T42 — Relatório de resumo de teste.
- AGENTS.md.

Consultar os documentos oficiais atualizados antes da implementação.

Caso algum documento não esteja disponível no repositório, registrar essa limitação e não inventar decisões, URLs ou critérios de teste.

## 4. Escopo

- Configurar o access token do argos-client para cinco horas.
- Configurar SSO Session Idle para cinco horas.
- Configurar SSO Session Max para pelo menos cinco horas, adotando dez horas conforme o alinhamento anterior da PD-14, salvo decisão oficial atualizada.
- Preservar a duração padrão dos access tokens do argos-dashboard.
- Atualizar o realm argos-dev.
- Criar o realm argos para produção.
- Configurar URLs públicas autorizadas da dashboard no realm de produção.
- Preservar clients, papéis e mapeador de matrícula nos dois realms.
- Manter usuários fictícios exclusivamente no desenvolvimento.
- Configurar a importação do realm correspondente em cada ambiente.
- Validar instalação limpa e atualização segura de ambientes existentes.
- Atualizar README e especificações.
- Registrar evidências para CT-098, CT-099 e T42.

## 5. Fora do escopo

- Federação com o SUAP — T33.
- Deploy em servidor de produção — T34.
- Configuração do proxy reverso de produção.
- Implementação de funcionalidades no backend, dashboard ou cliente Rust.
- Alteração de outros repositórios.
- Atualização desnecessária da versão do Keycloak.
- Criação de usuários reais de produção.
- Reimplementação integral do Compose do sistema.
- Exclusão de realms, bancos ou volumes existentes.

## 6. Requisitos técnicos

### RT-01 — Diagnóstico

Identificar:

- Versão efetiva do Keycloak.
- Configuração atual do realm argos-dev.
- Configurações de duração de tokens e sessões.
- Clients e configurações de autenticação existentes.
- Protocol mappers e client scopes.
- Papéis e composição de papéis.
- Usuários fictícios.
- Mecanismo de importação utilizado pelo Compose.
- Existência e estrutura do compose.sistema.yaml.
- URLs públicas oficialmente definidas.
- Contrato de identidade atualizado.

Preservar as configurações aprovadas anteriormente.

### RT-02 — Access token do argos-client

Configurar nos dois realms:

- Client: argos-client.
- Access Token Lifespan: 18000 segundos.

Representação JSON esperada, a confirmar na versão utilizada:

```json
"access.token.lifespan": "18000"
```

Preservar a configuração anterior do PKCE S256 e do Authorization Code Flow.

Não aumentar globalmente o access token lifespan do realm para cinco horas.

### RT-03 — Sessões SSO

Configurar nos dois realms:

```json
"ssoSessionIdleTimeout": 18000,
"ssoSessionMaxLifespan": 36000
```

A duração máxima de dez horas deverá ser conferida com a decisão oficial atualizada.

Verificar se Client Session Idle, Client Session Max ou outras configurações específicas podem reduzir indevidamente a duração efetiva da sessão do argos-client.

Não modificar outros timeouts sem necessidade comprovada.

### RT-04 — Dashboard

Preservar o access token lifespan padrão anteriormente utilizado pelo argos-dashboard.

Não aplicar ao argos-dashboard a sobrescrita de 18000 segundos.

Preservar:

- Authorization Code Flow.
- PKCE S256.
- Client público, conforme contrato existente.
- Redirect URIs.
- Web Origins.
- Post Logout Redirect URIs.
- Papéis e claims existentes.

Considerar que os novos limites gerais de SSO também se aplicam à dashboard, salvo configuração específica aprovada.

### RT-05 — Realm de desenvolvimento

Atualizar o arquivo existente keycloak/realm-argos.json ou preservar o caminho efetivamente adotado pelo projeto.

O realm deverá continuar identificado como argos-dev.

Preservar:

- URLs de desenvolvimento.
- Usuários fictícios existentes.
- Matrículas fictícias.
- Papéis.
- Clients.
- Protocol mappers.
- Configurações de autenticação.
- Permissões e composição de papéis.

Não inserir informações reais de alunos.

### RT-06 — Realm de produção

Criar um arquivo versionado de configuração para o realm argos.

Caminho sugerido:

keycloak/argos-realm.json

O nome final deverá seguir as convenções do projeto e os requisitos de importação do Keycloak.

O realm de produção deverá:

- Possuir identificador argos.
- Estar habilitado.
- Possuir os clients argos-client e argos-dashboard.
- Possuir os papéis professor, coordenador e participante.
- Possuir o mapeador de matrícula conforme o contrato de identidade.
- Possuir as mesmas configurações de validade de tokens e sessões estabelecidas nesta especificação.
- Preservar a política de autenticação aprovada.
- Não possuir usuários fictícios.
- Não possuir senhas de teste.
- Não possuir credenciais reais versionadas.
- Não copiar chaves privadas ou material criptográfico do ambiente de desenvolvimento.
- Não importar configurações específicas de federação com o SUAP.

Os identificadores internos dos recursos não precisam ser iguais entre os realms, desde que os contratos funcionais sejam equivalentes.

### RT-07 — URLs públicas da dashboard

Configurar no realm argos:

- Valid Redirect URIs.
- Web Origins.
- Valid Post Logout Redirect URIs.

Utilizar as URLs públicas HTTPS oficialmente definidas.

Caso o domínio definitivo ainda não esteja disponível, utilizar uma estratégia de configuração parametrizada compatível com a versão instalada e documentar as variáveis exigidas.

Não inventar o domínio de produção.

Não utilizar wildcard global para redirect URIs ou Web Origins.

Não permitir URLs localhost da dashboard no realm de produção.

Preservar o callback loopback do argos-client conforme o contrato de autenticação do cliente desktop.

Validar que eventuais variáveis de configuração são efetivamente resolvidas durante a importação.

### RT-08 — Equivalência dos contratos

Os dois realms deverão manter equivalência funcional quanto a:

- Papéis professor, coordenador e participante.
- Clients argos-client e argos-dashboard.
- Mapeador de matrícula.
- Nome e tipo da claim de matrícula.
- Disponibilidade da claim nos tokens previstos pelo contrato.
- PKCE S256.
- Configurações de autenticação autorizadas.
- Composição de papéis, quando aplicável.

Diferenças esperadas:

- Nome do realm.
- URLs da dashboard.
- Usuários fictícios.
- Configurações específicas de ambiente.
- Chaves criptográficas geradas individualmente.

### RT-09 — Importação por ambiente

O Compose de desenvolvimento deverá importar exclusivamente argos-dev como realm da aplicação.

O Compose do sistema deverá importar exclusivamente argos como realm da aplicação.

O realm administrativo master, criado pelo próprio Keycloak, não representa violação deste requisito.

Evitar montar simultaneamente os dois arquivos de realm no diretório de importação de um único ambiente.

Confirmar se compose.sistema.yaml é independente ou complementar ao compose.yaml.

Se o arquivo existir, implementar a seleção do realm de produção de forma compatível com sua arquitetura.

Se ainda não existir, preparar o arquivo de realm e comprovar sua importação em ambiente isolado, registrando que a integração com o Compose definitivo permanece pendente.

Não implementar toda a issue responsável pelo Compose do sistema como parte da T55.

### RT-10 — Ambientes existentes

Considerar que --import-realm não atualiza automaticamente realms existentes.

Documentar procedimento seguro para aplicar as novas configurações aos ambientes já provisionados.

Preservar:

- Usuários.
- Papéis.
- Clients.
- Protocol mappers.
- Dados existentes.
- Credenciais.

Utilizar atualização administrativa controlada, quando necessária.

Não executar docker compose down -v.

Não excluir realms, bancos ou volumes.

Não aplicar alterações no ambiente habitual sem autorização.

### RT-11 — CI

Preservar o workflow existente.

Garantir a validação JSON dos dois arquivos de realm.

Caso a T40-infra esteja integrada, adaptar a validação existente somente no necessário para contemplar o novo realm.

Não criar um workflow concorrente sem justificativa.

Não mascarar erros ou arquivos obrigatórios ausentes.

### RT-12 — Segurança

Preservar o princípio de privilégio mínimo.

Não habilitar Direct Access Grants apenas para facilitar testes.

Não desabilitar PKCE.

Não criar clients com permissões administrativas indevidas.

Não versionar tokens, senhas, secrets ou arquivos .env reais.

Não desabilitar a validação de expiração de tokens.

Não aceitar tokens expirados como mecanismo para manter uma prova em andamento.

### RT-13 — Documentação

Atualizar o README explicando:

- Diferença entre argos-dev e argos.
- Qual Compose utiliza cada realm.
- Caminhos dos arquivos.
- Configuração dos tempos de sessão.
- Configuração das URLs públicas.
- Como executar uma instalação limpa isolada.
- Como atualizar um realm existente.
- Como autenticar um usuário de teste.
- Como inspecionar exp e iat de um access token.
- Como testar uma sessão ociosa.
- Como verificar que o realm argos não possui usuários fictícios.

Atualizar esta especificação e seu índice.

## 7. Critérios de aceitação

### CA-01 — Access token

Dado um usuário fictício autenticado em uma sessão nova pelo argos-client,

Quando um access token for emitido,

Então a diferença entre exp e iat deverá corresponder a 18000 segundos, respeitados os limites efetivos da sessão.

### CA-02 — SSO Session Idle

Dado um realm provisionado,

Quando sua configuração for consultada,

Então SSO Session Idle deverá ser igual a cinco horas.

### CA-03 — Duração máxima

SSO Session Max deverá ser de pelo menos cinco horas, adotando dez horas conforme a decisão confirmada.

### CA-04 — Sessão ociosa

Dada uma sessão autenticada pelo argos-client,

Quando permanecer ociosa por mais de 30 minutos, sem renovação automática,

Então deverá continuar válida e permitir renovação autorizada após esse período.

### CA-05 — Dashboard

O argos-dashboard deverá continuar emitindo access tokens com sua duração padrão, sem receber indevidamente o prazo de cinco horas.

### CA-06 — Desenvolvimento

O Compose de desenvolvimento deverá importar argos-dev, mantendo os usuários fictícios e as configurações locais.

### CA-07 — Produção

O Compose do sistema deverá importar argos, sem importar argos-dev ou usuários fictícios.

### CA-08 — Equivalência

Os dois realms deverão possuir os mesmos clients funcionais, papéis do ARGOS e contrato de matrícula.

### CA-09 — URLs

O realm de produção deverá utilizar URLs públicas autorizadas e não conter URLs locais da dashboard.

### CA-10 — Regressão

As configurações de segurança e autenticação anteriores deverão permanecer funcionais.

### CA-11 — Integração

O PR deverá ser revisado por outra pessoa e integrado à develop.

## 8. Estratégia de testes

| ID | Cenário | Resultado esperado |
|---|---|---|
| VT-01 | Validar JSON dos realms | Válidos |
| VT-02 | Validar Docker Compose | Sucesso |
| VT-03 | Importar desenvolvimento em ambiente limpo | argos-dev disponível |
| VT-04 | Consultar timeout SSO | Idle 18000; Max conforme decisão |
| VT-05 | Login real pelo argos-client com PKCE | Sucesso |
| VT-06 | Inspecionar exp e iat | 18000 segundos em sessão nova |
| VT-07 | Sessão ociosa por mais de 30 minutos | Continua válida |
| VT-08 | Renovar token após período ocioso | Sucesso |
| VT-09 | Login pelo argos-dashboard | Sucesso |
| VT-10 | Verificar duração padrão da dashboard | Preservada |
| VT-11 | Importar realm de produção | argos disponível |
| VT-12 | Consultar usuários do realm argos recém-importado | Nenhum usuário fictício; nenhum usuário de aplicação pré-provisionado |
| VT-13 | Comparar papéis e clients | Equivalentes |
| VT-14 | Comparar mapeador de matrícula | Equivalente |
| VT-15 | Verificar URLs de produção | URLs autorizadas |
| VT-16 | Verificar separação dos realms | Sem importação cruzada |
| VT-17 | Reiniciar ambientes | Configurações preservadas |
| VT-18 | Atualizar realm existente em ambiente isolado | Sem perda de dados |
| VT-19 | Validar CI existente | Sucesso |
| VT-20 | Validar JWT já emitido durante indisponibilidade isolada do Keycloak | Conforme validade e validação criptográfica |
| VT-21 | Validar rejeição de token expirado | Rejeitado |
| VT-22 | Inspecionar arquivos e evidências | Sem exposição de credenciais |

Os identificadores VT são locais desta especificação e não substituem os casos oficiais do Plano de Testes.

## 9. Casos oficiais — Plano de Testes v5.6

### CT-098 — Keycloak indisponível durante a prova

Escopo da T55: parte referente à validade do token.

Verificações:

- Emissão de access token com cinco horas.
- Token permanece dentro do período de validade durante indisponibilidade temporária do Keycloak.
- Quando possível, validação criptográfica offline com chave pública obtida previamente.
- Registro das limitações do teste.

Não declarar que a aplicação completa permanece operacional sem executar o cenário integrado exigido pelo Plano de Testes.

### CT-099 — Token do aluno expira durante a prova

Verificações:

- Duração configurada do access token.
- Duração efetiva do token emitido em sessão nova.
- Continuidade da sessão após mais de 30 minutos de inatividade.
- Renovação autorizada após o período de inatividade.
- Rejeição de tokens efetivamente expirados.

A infraestrutura não deverá aceitar tokens expirados.

Consultar o procedimento e os resultados esperados oficiais do CT-099 antes de definir seu status integral.

### Registro para T42

Registrar separadamente:

- Caso oficial.
- Parte coberta pela T55.
- Procedimento executado.
- Resultado esperado.
- Resultado observado.
- Evidência.
- Status.
- Limitações e cobertura restante.

Status permitidos: PASS, FAIL, BLOCKED e A EXECUTAR.

Não declarar PASS integral quando apenas parte do cenário tiver sido executada.

## 10. Plano de implementação

- [ ] Ler AGENTS.md.
- [ ] Consultar issue #29.
- [ ] Consultar decisões PD-14 e 0312-Q13.
- [ ] Consultar contrato de identidade.
- [ ] Consultar casos oficiais CT-098 e CT-099.
- [ ] Inspecionar realm e Compose existentes.
- [ ] Configurar validade dos tokens.
- [ ] Configurar timeouts SSO.
- [ ] Atualizar realm argos-dev.
- [ ] Criar realm argos.
- [ ] Configurar URLs públicas.
- [ ] Integrar seleção de realm ao Compose.
- [ ] Validar equivalência funcional.
- [ ] Validar ausência de usuários fictícios em produção.
- [ ] Executar autenticação real com PKCE.
- [ ] Validar sessão ociosa.
- [ ] Executar testes de regressão.
- [ ] Atualizar README.
- [ ] Atualizar validações do CI, quando aplicável.
- [ ] Registrar evidências para T42.
- [ ] Abrir PR.
- [ ] Obter revisão.
- [ ] Integrar à develop.

## 11. Registro de implementação

| Item | Valor |
|---|---|
| Versão do Keycloak | A confirmar |
| Arquivo realm argos-dev | A confirmar |
| Arquivo realm argos | A definir |
| Access token argos-client | 18000 segundos |
| Access token argos-dashboard | Padrão anterior |
| SSO Session Idle | 18000 segundos |
| SSO Session Max | 36000 segundos, a confirmar |
| URL pública da dashboard | A confirmar no contrato |
| Estratégia de importação | A definir |
| Estratégia de atualização | A definir |

### Resultados

Preencher com os resultados efetivamente observados dos testes VT-01 a VT-22.

### Casos oficiais

| Caso | Status inicial |
|---|---|
| CT-098 | A EXECUTAR |
| CT-099 | A EXECUTAR |

### Arquivos modificados

A preencher durante a implementação.

### Pendências

A preencher durante a implementação.

## 12. Definition of Done

- [ ] Access token do argos-client válido por cinco horas.
- [ ] SSO Session Idle de cinco horas.
- [ ] SSO Session Max conforme decisão oficial.
- [ ] Duração padrão da dashboard preservada.
- [ ] Realm argos-dev atualizado.
- [ ] Realm argos criado e importado no Compose do sistema.
- [ ] Realm de produção sem usuários fictícios.
- [ ] URLs públicas autorizadas.
- [ ] Papéis, clients e mapper equivalentes.
- [ ] Ambientes corretamente separados.
- [ ] Testes de autenticação aprovados.
- [ ] Teste de inatividade superior a 30 minutos executado.
- [ ] CT-098 e CT-099 registrados conforme cobertura real.
- [ ] README atualizado.
- [ ] Validações existentes do CI preservadas.
- [ ] Evidências registradas para T42.
- [ ] PR revisado por outra pessoa.
- [ ] PR integrado à develop.

## 13. Referências técnicas

- https://www.keycloak.org/docs/26.0.8/server_admin/
- https://www.keycloak.org/server/importExport
- https://www.keycloak.org/server/hostname

Confirmar a compatibilidade das orientações com a versão efetivamente utilizada pelo projeto.