# SPEC-029 — Realm: validade dos tokens e realm de produção

## Metadados

| Campo | Valor |
|---|---|
| Repositório | argos-infra |
| Issue | #29 |
| Tarefa | T55 |
| Tipo | Feature |
| Status | APROVADA |
| Progresso da implementação | EM TESTES — pendências temporais e de integração |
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

> **Adequação à develop em 05/12/2026:** `INF-I8` define os caminhos e a composição vigentes abaixo. O registro da execução anterior na seção 11 permanece histórico; a revalidação está em [RESULTADOS-POS-MERGE.md](../../../tests/t55/RESULTADOS-POS-MERGE.md).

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
- Existência e estrutura do compose.prod.yaml (antigo compose.sistema.yaml).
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

Atualizar o arquivo existente keycloak/realms/argos-dev.json, caminho oficial conforme INF-I8.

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

Caminho oficial conforme INF-I8:

keycloak/realms/argos.json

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

Conforme INF-I8, compose.yaml é a base sem portas e compose.override.yaml é o desenvolvimento. O futuro compose.prod.yaml (antigo compose.sistema.yaml) complementará a base, selecionado explicitamente sem o override local.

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

- [x] Ler AGENTS.md.
- [x] Consultar issue #29 e dependência #6 (fechada).
- [x] Consultar decisões PD-14 e 0312-Q13.
- [x] Consultar contrato de identidade.
- [x] Consultar casos oficiais CT-098 e CT-099.
- [x] Inspecionar realm e Compose existentes.
- [x] Configurar validade dos tokens.
- [x] Configurar timeouts SSO.
- [x] Atualizar realm argos-dev.
- [x] Criar realm argos.
- [x] Parametrizar URLs públicas (origem definitiva pendente T50).
- [ ] Integrar seleção de realm ao Compose.
- [x] Validar equivalência funcional.
- [x] Validar ausência de usuários fictícios em produção recém-importada no ambiente isolado.
- [x] Executar autenticação real com PKCE.
- [ ] Validar sessão ociosa.
- [x] Executar testes de regressão da configuração e autenticação (componentes integrados pendentes).
- [x] Atualizar README.
- [x] Atualizar validações do CI existente; execução remota pendente.
- [x] Registrar evidências para T42.
- [ ] Abrir PR.
- [ ] Obter revisão.
- [ ] Integrar à develop.

## 11. Registro de implementação — execução anterior à resolução

Os caminhos, comandos e resultados desta seção descrevem a execução anterior à resolução de conflitos. Para o estado atual, consultar a seção 11.1 abaixo.

| Item | Valor |
|---|---|
| Versão do Keycloak | 26.0.7; confirmado por kc.sh --version no contêiner isolado |
| Arquivo realm argos-dev | keycloak/realm-argos.json, caminho preservado |
| Arquivo realm argos | keycloak/argos-realm.json |
| Access token argos-client | 18000 segundos |
| Access token argos-dashboard | Padrão anterior preservado: 300 s, confirmado em tokens reais |
| SSO Session Idle | 18000 segundos |
| SSO Session Max | 36000 s conforme SPEC aprovada; decisões atuais não definem outro máximo SSO |
| URL pública da dashboard | Domínio pendente T50; placeholder ARGOS_DASHBOARD_ORIGIN, HTTPS, sem barra final |
| Estratégia de importação | Dev: montagem única preservada; produção: importação isolada comprovada, Compose definitivo pendente T34 |
| Estratégia de atualização | Admin API com dry-run e PUT restrito, sem reimportar/excluir; tools/keycloak_t55_update.py |

### Resultados

Execução local em 05/12/2026. [Roteiro e comandos](../../../tests/t55/README.md),
[relatório completo e comparação com a issue](../../../tests/t55/RESULTADOS.md).
Saída original: [34 registros JSONL](../../../tests/t55/evidencias.jsonl).
`python3 tests/t55/runtime.py` terminou com código 0 e PASS na suíte rápida.
Os resultados abaixo são da infraestrutura isolada; não representam integração
das aplicações nem o CI remoto. Aprovação da spec foi preservada.

| ID | Resultado observado | Status |
| --- | --- | --- |
| VT-01 | Dois JSONs válidos e equivalência/regressão estática | PASS |
| VT-02 | compose.yaml válido; Compose isolado válido nos dois ambientes | PASS; sistema definitivo BLOCKED/T34 |
| VT-03 | argos-dev importado em projeto novo, seis usuários fictícios | PASS |
| VT-04 | Admin API: Idle 18000, Max 36000; Client Session Idle/Max herdados (0) | PASS |
| VT-05 | Seis usuários dev e fixture isolada de produção por Code + S256 | PASS |
| VT-06 | JWTs reais do argos-client: exp - iat = 18000 nos dois realms | PASS |
| VT-07 | Script --idle-seconds 1860 pronto, não executado integralmente | A EXECUTAR |
| VT-08 | Renovação após >30 min depende da execução temporal; refresh de sessão após migração validado separadamente | A EXECUTAR |
| VT-09 | argos-dashboard por Authorization Code + S256 nos dois realms | PASS na infraestrutura; aplicação não exercitada |
| VT-10 | JWTs da dashboard: exp - iat = 300; sem override do client/global | PASS |
| VT-11 | argos importado em Compose independente isolado | PASS isolado; Compose do sistema BLOCKED/T34 |
| VT-12 | Consulta administrativa inicial: zero usuários em argos, antes de criar fixture de teste | PASS |
| VT-13 | Clients funcionais e papéis equivalentes, incluindo seis perfis dev nos tokens | PASS |
| VT-14 | Mappers equivalentes (exceto IDs gerados); matrícula string no access token | PASS |
| VT-15 | Redirects, Web Origins e logout interpolados com origem HTTPS .invalid de teste | PASS parametrização; origem oficial BLOCKED/T50 |
| VT-16 | Lista inicial de realms: somente master + realm esperado em cada projeto | PASS |
| VT-17 | Reinicialização preservou usuários, clients, mappers, tempos e marcador administrativo | PASS |
| VT-18 | Dry-run, bloqueio de limite curto, atualização idempotente; usuários, credenciais, papéis, clients, mappers, chaves e sessão preservados | PASS |
| VT-19 | Etapa JSON original adaptada executada localmente; válidos passam e inválidos/ausentes/array falham | PASS local; remoto A EXECUTAR |
| VT-20 | Parada isolada, JWKS prévio, assinatura/claims/exp offline e rejeição de adulteração | PASS parcial CT-098 |
| VT-21 | Expiração real de token 3 s em realm exclusivamente descartável: rejeitado localmente e UserInfo HTTP 401 | PASS complementar; não substitui o teste temporal |
| VT-22 | JSON de produção sem usuários/credenciais; saída de testes sem tokens/codes/senhas | PASS |

Os únicos campos alterados no JSON dev são SSO Idle, SSO Max e lifespan do
argos-client. Os demais serviços e compose.yaml ficaram inalterados. O teste
estático compara ao commit e2b2c30 e verifica a montagem real renderizada pelo
Compose. Testes negativos rejeitam PKCE ausente/plain, verifier incorreto e
redirect externo. O tempo global não foi aumentado para cinco horas.

Representação 26.0.7 confirmada por importação/Admin API e emissão real:
campos SSO inteiros no realm, `access.token.lifespan` string nos atributos do
client. O User Profile padrão ignora atributos não gerenciados criados pelo
endpoint Users; a fixture de produção usa importação parcial isolada como o
dev, sem alterar perfis definitivos ou antecipar T33. O contrato oficial não
detalha nome/tipo da claim: preservados `matricula`/String e papéis padrão da T02.

### Casos oficiais

| Caso | Cobertura da T55 | Status integral |
| --- | --- | --- |
| CT-098 | PASS — validade e validação criptográfica durante parada isolada | BLOCKED — aplicações/SUAP/monitoramento/fila não exercitados |
| CT-099 | PASS parcial — emissão 18000 s e rejeição de expirado com 401; inatividade A EXECUTAR | BLOCKED — execução temporal e cenário integrado pendentes |

O texto histórico do Plano v5.6 ainda marca PD-14 como pendente; prevalece a
decisão unificada de 03/12. Nenhum teste de infraestrutura comprova sozinho
monitoramento contínuo, fila local, bandeja ou ausência de perda de eventos.

### Arquivos modificados

README.md, esta spec, docs/infra/specs/README.md, referência de evolução em SPEC-006,
keycloak/realm-argos.json e etapa JSON do workflow Infra CI. Criados
keycloak/argos-realm.json, tools/keycloak_t55_update.py,
tests/compose.t55-isolated.yaml e testes/roteiro/relatório em tests/t55.

### Pendências

Executar `python3 tests/t55/runtime.py --idle-seconds 1860` sem encurtar o
intervalo; definir origem HTTPS oficial com T50; integrar e executar seleção
no Compose definitivo quando a #12/T34 o criar; confirmar contrato técnico de
matrícula e provisionamento/perfil na T33; testar os cenários integrados;
confirmar CI remoto, abrir PR, obter revisão e integrar. Nenhuma alteração foi
aplicada no ambiente habitual, nem foram removidos volumes ou realms.

### 11.1 Adequação à develop — 05/12/2026

- Conflitos de README e Infra CI resolvidos preservando T40-infra e T55.
- Caminhos atuais: `keycloak/realms/argos-dev.json` e `keycloak/realms/argos.json`;
  conteúdo dos realms preservado, sem duplicação.
- Base sem portas/importação; desenvolvimento combina base e override e importa
  exclusivamente argos-dev. Volumes e bancos mantidos.
- `INF-I8` substitui as referências anteriores a compose.sistema.yaml por
  compose.prod.yaml + base; nenhum dos dois arquivos de produção existe nesta
  resolução. Seleção definitiva de produção continua BLOCKED pela #12/T34.
- CI exige ambos os JSONs e valida todos os realms da pasta e definitions.json;
  preserva validações base/dev/prod, aviso de ausência e proteção contra remoção.
- `PT-PD-14` confirma token/SSO Idle 18000 s; não fixa máximo SSO diferente.
  Mantido 36000 s da SPEC aprovada, distinto do limite de avaliação de 4 h.
- Contrato atualizado não altera a representação técnica da matrícula:
  mantido `matricula`/String somente no access token e os dois papéis do coordenador.
- Origem HTTPS definitiva continua pendente T50; placeholder sem default preservado.
- Resultados novos, cobertura CT-098/099 e limitações em
  [RESULTADOS-POS-MERGE.md](../../../tests/t55/RESULTADOS-POS-MERGE.md).
  Evidências anteriores e status de integração não são reclassificados.

## 12. Definition of Done

- [x] Access token do argos-client válido por cinco horas.
- [x] SSO Session Idle de cinco horas.
- [x] SSO Session Max conforme decisão oficial e SPEC aprovada.
- [x] Duração padrão da dashboard preservada.
- [x] Realm argos-dev atualizado.
- [ ] Realm argos criado e importado no Compose do sistema.
- [x] Realm de produção sem usuários fictícios (JSON e importação inicial isolada).
- [ ] URLs públicas autorizadas.
- [x] Papéis, clients e mapper equivalentes.
- [ ] Ambientes corretamente separados.
- [x] Testes de autenticação aprovados na infraestrutura isolada.
- [ ] Teste de inatividade superior a 30 minutos executado.
- [x] CT-098 e CT-099 registrados conforme cobertura real.
- [x] README atualizado.
- [x] Validações existentes do CI preservadas; remoto pendente.
- [x] Evidências registradas para T42.
- [ ] PR revisado por outra pessoa.
- [ ] PR integrado à develop.

## 13. Referências técnicas

- https://raw.githubusercontent.com/keycloak/keycloak/26.0.7/core/src/main/java/org/keycloak/representations/idm/RealmRepresentation.java
- https://raw.githubusercontent.com/keycloak/keycloak/26.0.7/services/src/main/java/org/keycloak/protocol/oidc/TokenManager.java
- https://raw.githubusercontent.com/keycloak/keycloak/26.0.7/docs/guides/server/importExport.adoc
- https://www.keycloak.org/server/importExport
- https://www.keycloak.org/server/hostname

Compatibilidade confirmada experimentalmente com Keycloak 26.0.7; as referências
versionadas acima prevalecem sobre orientações da versão mais recente.
