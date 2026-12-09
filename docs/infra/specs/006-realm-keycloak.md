# SPEC-006 — Realm versionado do Keycloak

## Metadados

| Campo | Valor |
|---|---|
| Repositório | argos-infra |
| Issue | #6 |
| Tarefa | T02 |
| Tipo | Feature |
| Status | APROVADA |
| Progresso da implementação | EM TESTES — incompleta |
| Versão | 1.0 |
| Responsável | @vix-git |
| Sprint | Sprint 4 |
| Estimativa | 3 SP |
| Dificuldade | Média |
| Dependências | Nenhuma |
| Branch | `feature/realm-keycloak` |
| Branch de destino | `develop` |
| Data planejada | 01/12/2026 |

**Issue de referência:** https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/6

> **Atualização de 05/12/2026 (`INF-I8`).** O arquivo `keycloak/realm-argos.json` foi movido para `keycloak/realms/argos-dev.json`, sem mudança de conteúdo, e é montado pelo `compose.override.yaml` no mesmo caminho do contêiner. As menções abaixo ao caminho antigo registram a implementação original.

## 1. Contexto

O ARGOS utiliza Keycloak como mecanismo de gerenciamento de identidade e acesso (IAM).

A infraestrutura de desenvolvimento deverá disponibilizar uma configuração versionada do Keycloak, permitindo que os integrantes da equipe inicializem ambientes equivalentes sem configurar manualmente realms, clients, papéis ou usuários.

Esta entrega estabelece a base de autenticação para o desenvolvimento do backend, da dashboard e do cliente ARGOS.

A autenticação institucional efetiva por meio do SUAP será implementada posteriormente na T33.

## 2. Objetivo

Disponibilizar o realm `argos-dev` de maneira declarativa, reproduzível e versionada no Git, garantindo sua importação automática durante a inicialização da infraestrutura com Docker Compose.

O ambiente deverá possuir os clients, papéis e usuários fictícios necessários para o desenvolvimento e os testes de autenticação e autorização.

## 3. Escopo

- Criar `keycloak/realm-argos.json`.
- Configurar a importação automática do realm no Docker Compose.
- Configurar o client público `argos-dashboard`.
- Configurar o client público `argos-client`.
- Configurar Authorization Code Flow com PKCE.
- Criar os papéis de realm `professor`, `coordenador` e `participante`.
- Criar seis usuários fictícios de desenvolvimento.
- Configurar o atributo matrícula e sua disponibilização no token.
- Garantir que o papel de coordenador seja atribuído exclusivamente por administrador autorizado.
- Documentar os usuários e procedimentos de autenticação no README de desenvolvimento.
- Validar a inicialização da infraestrutura.
- Registrar os resultados dos casos de teste aplicáveis.

## 4. Fora do escopo

- Federação do Keycloak com o SUAP (T33).
- Autenticação utilizando contas institucionais reais.
- Implementação da segurança do backend (T07).
- Implementação da autenticação na dashboard.
- Implementação da autenticação no cliente Rust.
- Implementação das regras de autorização do domínio.
- Provisionamento de usuários reais.
- Configuração de um ambiente de produção.
- Alterações em serviços de infraestrutura não relacionadas à issue.

## 5. Rastreabilidade

### Requisitos funcionais

| Requisito | Relação com a entrega |
|---|---|
| RF-01 | Base de autenticação do professor e coordenador |
| RF-02 | Base de autenticação do participante |
| RF-03 | Infraestrutura de identidade e acesso |
| RF-04 | Disponibilização da identidade do participante |
| RF-49 | Base de identificação do papel de coordenador |

### Requisitos não funcionais

| Requisito | Relação com a entrega |
|---|---|
| RNF-01 | Proteção das comunicações de autenticação |
| RNF-02 | Base de controle de acesso por perfil |

### Regras de negócio

| Regra | Relação com a entrega |
|---|---|
| RN-05 | Autenticação institucional obrigatória — cobertura parcial |
| RN-11 | Distinção entre professor e coordenador — infraestrutura |
| RN-12 | Restrições de atuação do coordenador — infraestrutura |
| RN-23 | Atribuição administrativa do papel de coordenador |

### Casos de teste indicados na issue

| Caso | Cenário | Cobertura nesta entrega |
|---|---|---|
| CT-001 | Professor autentica via SUAP | Parcial — autenticação local no Keycloak |
| CT-003 | Participante autentica via SUAP | Parcial — autenticação local com OIDC e PKCE |
| CT-070 | Papel de coordenador | Configuração e validação dos papéis |
| TRN-23 | Papel de coordenador atribuído pelo administrador | Controle administrativo da atribuição |

A cobertura completa de CT-001 e CT-003 depende da implementação da T33.

A validação do acesso efetivo aos recursos do ARGOS depende também das aplicações consumidoras e de suas regras de autorização.

Não considerar um requisito integralmente atendido apenas porque sua infraestrutura de autenticação está disponível.

Os resultados deverão servir como evidência para o Relatório de Resumo de Teste (T42).

## 6. Regras de negócio

### RN-T02-01 — Papéis do realm

O realm deverá disponibilizar exatamente os papéis de negócio solicitados:

- `professor`
- `coordenador`
- `participante`

Papéis internos do Keycloak poderão permanecer quando necessários ao seu funcionamento.

### RN-T02-02 — Coordenador

O papel de coordenador deverá ser atribuído exclusivamente por administrador autorizado.

O coordenador possui também as capacidades de professor, conforme RN-23.

A representação dessa herança por papel composto ou atribuição de ambos os papéis deverá respeitar os contratos estabelecidos pelos consumidores do token.

### RN-T02-03 — Privilégio mínimo

Usuários comuns não deverão possuir permissões administrativas sobre o realm.

O papel de coordenador não representa um papel administrativo do Keycloak.

### RN-T02-04 — Identidade

Cada usuário de teste deverá possuir um atributo matrícula único, utilizando valores fictícios.

O atributo deverá ser disponibilizado no token conforme o contrato acordado entre os componentes.

### RN-T02-05 — Ambiente de desenvolvimento

As contas fictícias e configurações locais destinam-se exclusivamente ao desenvolvimento e aos testes.

Não utilizar credenciais institucionais ou dados reais de alunos e servidores.

## 7. Requisitos técnicos

### RT-01 — Realm versionado

Criar o arquivo:

`keycloak/realm-argos.json`

O arquivo deverá:

- Definir o realm `argos-dev`.
- Possuir formato JSON válido.
- Ser compatível com a versão do Keycloak utilizada no Compose.
- Conter as configurações necessárias de clients, papéis e usuários.
- Ser reproduzível em instalações novas.
- Não conter senhas em texto claro, tokens, chaves privadas ou segredos reais.
- Evitar configurações desnecessárias provenientes de exportações completas.

### RT-02 — Importação automática

Adequar o serviço do Keycloak no Docker Compose para utilizar `--import-realm`.

Disponibilizar o arquivo JSON no diretório de importação do contêiner.

Respeitar a convenção de nomenclatura exigida pela versão instalada do Keycloak.

Caso necessário, manter o arquivo no repositório como `keycloak/realm-argos.json` e montá-lo no contêiner com o nome `argos-dev-realm.json`, em `/opt/keycloak/data/import/`.

A importação deverá ocorrer automaticamente quando o realm ainda não existir.

Não realizar alterações destrutivas em realms existentes durante inicializações normais.

Documentar que a importação na inicialização não substitui automaticamente um realm previamente criado.

### RT-03 — Client argos-dashboard

Configurar:

| Propriedade | Valor |
|---|---|
| Client ID | `argos-dashboard` |
| Protocolo | OpenID Connect |
| Tipo | Público |
| Client authentication | Desabilitada |
| Standard Flow | Habilitado |
| PKCE | Obrigatório, S256 |
| Implicit Flow | Desabilitado |
| Direct Access Grants | Desabilitado |

Permitir redirecionamento para:

- Dashboard local em `http://localhost:5173`.
- URL pública oficial da dashboard.

Identificar a URL pública a partir das configurações existentes ou informações fornecidas pela equipe.

Utilizar os caminhos de callback reais da aplicação.

Restringir Web Origins às origens autorizadas.

Não utilizar `*` como permissão global de redirecionamento ou origem.

### RT-04 — Client argos-client

Configurar:

| Propriedade | Valor |
|---|---|
| Client ID | `argos-client` |
| Protocolo | OpenID Connect |
| Tipo | Público |
| Client authentication | Desabilitada |
| Standard Flow | Habilitado |
| PKCE | Obrigatório, S256 |
| Implicit Flow | Desabilitado |
| Direct Access Grants | Desabilitado |

Configurar o redirecionamento loopback em:

`http://127.0.0.1/*`

Validar a compatibilidade desse redirecionamento com a versão do Keycloak utilizada e com o callback do cliente Rust, incluindo a porta dinâmica, quando aplicável.

Não ampliar a permissão para endereços externos.

### RT-05 — Papéis

Criar os seguintes papéis de realm:

| Papel | Finalidade |
|---|---|
| `professor` | Identificação do professor |
| `coordenador` | Identificação do coordenador |
| `participante` | Identificação do participante |

Garantir que os papéis sejam disponibilizados nos tokens segundo o contrato do projeto.

Verificar se o backend espera a estrutura padrão `realm_access.roles` ou uma configuração específica.

Não modificar o backend para acomodar a configuração nesta issue.

### RT-06 — Usuários de teste

Disponibilizar seis usuários fictícios.

Sugestão de identificadores:

| Usuário | Perfil | Matrícula fictícia |
|---|---|---|
| `professor-a` | Professor | 90000001 |
| `professor-b` | Professor | 90000002 |
| `coordenador` | Coordenador e professor | 90000003 |
| `participante-1` | Participante | 90000004 |
| `participante-2` | Participante | 90000005 |
| `participante-3` | Participante | 90000006 |

Caso o projeto já possua uma convenção de usuários de teste, preservar essa convenção.

Os usuários deverão estar habilitados para autenticação de desenvolvimento.

Nenhum deles deverá receber privilégios administrativos do Keycloak.

### RT-07 — Atributo matrícula

Configurar um atributo de usuário para representar a matrícula.

Configurar o mapeamento para disponibilizar a matrícula no access token emitido para os dois clients.

Confirmar o nome do atributo e da claim com os contratos existentes.

Na ausência de contrato definido, propor `matricula` como nome técnico e registrar essa decisão para revisão.

A matrícula deverá ser tratada como identificador textual.

Não utilizar dados reais.

### RT-08 — Credenciais

As senhas fictícias de teste deverão ser documentadas exclusivamente no README de desenvolvimento, conforme solicitado na issue.

Não duplicar senhas em texto claro no JSON do realm ou em outros arquivos de configuração.

Avaliar um mecanismo compatível com a versão do Keycloak que permita inicialização automática utilizando valores externos ou credenciais de teste armazenadas de maneira adequada.

O mecanismo escolhido deverá:

- Permitir provisionamento automático.
- Não exigir criação manual dos seis usuários.
- Não expor credenciais administrativas reais.
- Ser restrito ao ambiente de desenvolvimento.
- Preservar a reprodutibilidade.

Caso o formato de importação não permita atender simultaneamente a todos esses requisitos, registrar o conflito e solicitar uma decisão da equipe antes de alterar o modelo de credenciais.

### RT-09 — Docker Compose

Preservar as configurações existentes de:

- PostgreSQL.
- RabbitMQ.
- MinIO.
- Redes.
- Volumes.
- Health checks.
- Variáveis de ambiente.
- Demais serviços existentes.

Alterar somente os elementos necessários ao provisionamento do Keycloak.

Não atualizar a versão do Keycloak sem necessidade técnica justificada.

### RT-10 — Documentação

Atualizar o README de desenvolvimento com:

- Nome do realm.
- URL local do Keycloak.
- Clients disponíveis.
- Papéis existentes.
- Contas fictícias de teste.
- Procedimento de inicialização.
- Procedimento de autenticação.
- Procedimento seguro de recriação do ambiente descartável.
- Limitações desta entrega.
- Referência à futura integração com o SUAP.

### RT-11 — Integração contínua

Preservar os workflows existentes.

Executar as verificações aplicáveis à infraestrutura, incluindo validação do JSON e do Docker Compose.

Não desabilitar verificações para obter aprovação artificial do CI.

## 8. Critérios de aceitação

### CA-01 — Importação automática

**Dado** um ambiente de desenvolvimento novo,

**Quando** a infraestrutura for inicializada pelo Docker Compose,

**Então** o realm `argos-dev` deverá ser disponibilizado automaticamente, sem configuração manual no painel administrativo.

### CA-02 — Reprodutibilidade

**Dado** dois ambientes independentes inicializados a partir do mesmo commit,

**Quando** o realm for inspecionado,

**Então** ambos deverão apresentar configurações equivalentes de clients, papéis e usuários fictícios.

### CA-03 — Client da dashboard

**Dado** o client `argos-dashboard`,

**Quando** um professor realizar uma autenticação válida pelo fluxo Authorization Code com PKCE S256,

**Então** o Keycloak deverá emitir os tokens esperados.

### CA-04 — Client nativo

**Dado** o client `argos-client`,

**Quando** um participante realizar uma autenticação válida com PKCE,

**Então** o Keycloak deverá permitir o retorno pelo callback loopback autorizado e emitir os tokens esperados.

### CA-05 — Atributo matrícula

**Dado** qualquer um dos seis usuários fictícios,

**Quando** ele obtiver um access token válido,

**Então** o token deverá apresentar a matrícula correspondente.

### CA-06 — Papéis corretos

**Dado** um usuário autenticado,

**Quando** seus papéis de negócio forem inspecionados,

**Então** deverão corresponder ao perfil configurado.

### CA-07 — Coordenador

**Dado** um administrador autorizado,

**Quando** atribuir ou retirar o papel de coordenador de um usuário fictício,

**Então** os novos tokens deverão refletir a alteração.

### CA-08 — Proteção contra elevação de privilégios

**Dado** um usuário comum,

**Quando** tentar atribuir a si mesmo o papel de coordenador por interfaces administrativas,

**Então** a operação deverá ser recusada.

### CA-09 — Redirecionamento não autorizado

**Dado** um client configurado,

**Quando** uma solicitação de autenticação utilizar um endereço de retorno não autorizado,

**Então** o Keycloak deverá rejeitar a solicitação.

### CA-10 — PKCE

**Dado** um client que exige PKCE S256,

**Quando** uma solicitação não fornecer os parâmetros obrigatórios ou utilizar um método não permitido,

**Então** a autenticação deverá ser recusada.

### CA-11 — Reinicialização

**Dado** um realm previamente importado,

**Quando** a infraestrutura for reiniciada sem remoção de volumes,

**Então** o realm deverá permanecer disponível, sem duplicação ou perda de configuração.

### CA-12 — Preservação da infraestrutura

**Dado** o ambiente atualizado,

**Quando** os serviços existentes forem inicializados,

**Então** não deverão ocorrer regressões causadas pelas mudanças desta issue.

### CA-13 — Documentação

**Dado** um integrante da equipe com acesso ao repositório,

**Quando** seguir o README de desenvolvimento,

**Então** deverá conseguir inicializar e validar o ambiente sem configurar manualmente o realm.

### CA-14 — CI

**Dado** um pull request direcionado ao develop,

**Quando** o pipeline executar,

**Então** as verificações aplicáveis deverão ser aprovadas.

## 9. Estratégia de testes

### Testes técnicos da spec

| ID | Cenário | Resultado esperado |
|---|---|---|
| VT-001 | Validar JSON do realm | JSON válido |
| VT-002 | Validar Docker Compose | Configuração válida |
| VT-003 | Inicializar ambiente novo | Realm importado automaticamente |
| VT-004 | Consultar metadados OIDC | Realm disponível |
| VT-005 | Autenticar professores A e B | Tokens emitidos |
| VT-006 | Autenticar coordenador | Token com papéis corretos |
| VT-007 | Autenticar três participantes | Tokens emitidos |
| VT-008 | Inspecionar matrícula | Claim presente e correta |
| VT-009 | Validar PKCE | S256 exigido |
| VT-010 | Testar redirect URI inválida | Solicitação recusada |
| VT-011 | Testar atribuição administrativa | Papel atualizado corretamente |
| VT-012 | Testar usuário sem privilégios administrativos | Operação administrativa recusada |
| VT-013 | Reiniciar infraestrutura | Realm preservado |
| VT-014 | Revisar credenciais versionadas | Nenhuma credencial real ou senha em texto claro fora do README |
| VT-015 | Verificar serviços existentes | Sem regressão |
| VT-016 | Executar verificações do CI | Pipeline aprovado |
| VT-017 | Validar login pela dashboard | Integração funcional, se disponível |
| VT-018 | Validar login pelo cliente Rust | Integração funcional, se disponível |

Os identificadores VT pertencem exclusivamente a esta spec.

### Comandos iniciais de validação

```bash
docker compose config --quiet
docker compose up -d
docker compose ps
```

Consultar os logs utilizando o nome real do serviço Keycloak definido no Compose.

### Validação em ambiente novo

Criar um ambiente descartável e isolado, com projeto Compose, volumes e portas apropriados.

Validar a importação automática nesse ambiente.

A operação `docker compose down -v` remove volumes e poderá eliminar dados de todos os serviços persistentes do projeto.

Não executar essa operação no ambiente habitual, compartilhado ou de produção.

A remoção de volumes existentes depende de autorização explícita.

### Validação OIDC

Consultar os metadados de descoberta do realm:

`/realms/argos-dev/.well-known/openid-configuration`

Utilizar a URL e a porta reais do serviço.

Validar os fluxos de autenticação por Authorization Code com PKCE.

Não habilitar Direct Access Grants apenas para facilitar testes automatizados.

### Registro dos testes oficiais

| Caso | Validação da base | Resultado integral |
|---|---|---|
| CT-001 | PASS — login local dos dois professores | BLOCKED — T33/SUAP |
| CT-003 | PASS — login local dos três participantes com PKCE | BLOCKED — T33/SUAP e cliente Rust |
| CT-070 | PASS parcial — papéis do coordenador no token | BLOCKED — integração com consumidores e alteração administrativa não testadas |
| TRN-23 | BLOCKED — atribuição administrativa não testada | BLOCKED |

Somente registrar PASS após execução e obtenção de evidência.

Quando dashboard ou cliente não estiverem disponíveis, registrar os testes de integração correspondentes como BLOCKED.

Não utilizar um teste isolado do Keycloak como comprovação de integração completa das aplicações.

## 10. Plano de implementação

### Etapa 1 — Diagnóstico

- [x] Ler AGENTS.md.
- [x] Analisar a estrutura do argos-infra.
- [x] Inspecionar o Docker Compose.
- [x] Identificar a versão atual do Keycloak.
- [x] Verificar variáveis de ambiente e configuração de rede.
- [x] Identificar os contratos existentes de autenticação.
- [ ] Identificar a URL pública da dashboard. O planejamento atribui a definição do domínio à T50.
- [ ] Identificar o callback do cliente Rust.
- [x] Verificar os workflows do CI.

### Etapa 2 — Configuração do realm

- [x] Criar o arquivo realm-argos.json.
- [x] Configurar o realm argos-dev.
- [x] Criar os papéis de negócio.
- [ ] Configurar argos-dashboard.
- [x] Configurar argos-client.
- [x] Configurar PKCE S256.
- [ ] Configurar redirects e origens autorizadas.
- [x] Configurar usuários fictícios.
- [x] Configurar o atributo matrícula.
- [x] Configurar o mapeamento da claim.
- [ ] Validar a atribuição administrativa de papéis.

### Etapa 3 — Docker Compose

- [x] Configurar a montagem do JSON.
- [x] Configurar --import-realm.
- [x] Validar a nomenclatura do arquivo importado.
- [x] Preservar os volumes e serviços existentes.
- [x] Validar a configuração do Compose.

### Etapa 4 — Testes

- [x] Inicializar ambiente descartável.
- [x] Confirmar a importação automática.
- [ ] Validar os dois clients.
- [x] Validar os seis usuários.
- [x] Verificar os papéis nos tokens.
- [x] Verificar a matrícula nos tokens.
- [ ] Executar testes negativos de autenticação e autorização.
- [x] Validar reinicialização.
- [ ] Validar dashboard e cliente, quando disponíveis.
- [ ] Executar regressão da infraestrutura.
- [x] Registrar evidências.

### Etapa 5 — Documentação

- [x] Atualizar o README de desenvolvimento.
- [x] Documentar as contas fictícias.
- [x] Documentar o processo de inicialização.
- [x] Documentar as limitações da importação.
- [x] Atualizar resultados dos casos oficiais.
- [x] Registrar pendências para T33 e T42.
- [x] Atualizar o índice das specs.

### Etapa 6 — Revisão humana

- [ ] Abrir PR para develop.
- [ ] Confirmar aprovação do CI.
- [ ] Obter revisão de outro integrante.
- [ ] Integrar ao develop.
- [ ] Atualizar o status da spec.

## 11. Dependências e decisões pendentes

### Dependências de implementação

Nenhuma dependência formal indicada na issue.

### Informações a confirmar

- Versão atual do Keycloak.
- URL pública da dashboard.
- Callback e comportamento da porta loopback do cliente Rust.
- Contrato de papéis no token.
- Nome definitivo da claim matrícula.
- Mecanismo de provisionamento das credenciais fictícias.
- Disponibilidade da dashboard e do cliente para testes integrados.
- Disponibilidade do Plano de Testes v5.5.

### Trabalhos relacionados

- T07 — Segurança do backend.
- T33 — Federação com SUAP.
- T42 — Relatório de Resumo de Teste.

Nenhuma dessas tarefas deverá ser implementada antecipadamente nesta issue.

## 12. Registro de implementação e validação

### Configuração adotada

| Item | Valor |
|---|---|
| Keycloak | 26.0.7 |
| Realm | argos-dev |
| Client dashboard | argos-dashboard |
| Client nativo | argos-client |
| PKCE | S256 |
| Claim matrícula | `matricula`, textual; proposta sujeita a revisão |
| URL pública | Pendente T50; planejamento define um domínio, mas não seu nome |
| Usuários fictícios | 6 |

### Resultados

| Caso | Status | Evidência |
|---|---|---|
| VT-001 | PASS | `jq -e . keycloak/realm-argos.json` |
| VT-002 | PASS | `ARGOS_DEV_PASSWORD=test-only docker compose --env-file .env.example config --quiet` |
| VT-003 | PASS | Dois projetos isolados iniciaram e importaram o realm; o segundo usou o JSON corrigido. |
| VT-004 | PASS | Endpoint de descoberta do primeiro projeto respondeu HTTP 200. |
| VT-005 | PASS | Authorization Code + S256 dos dois professores no segundo projeto. |
| VT-006 | PASS | Coordenador autenticou com ambos os papéis no access token. |
| VT-007 | PASS | Três participantes autenticaram via client nativo, callback loopback com porta 18123. |
| VT-008 | PASS | As seis matrículas textuais conferidas nos access tokens, sem registrá-los. |
| VT-009 | PASS | Os dois clients rejeitaram pedidos sem PKCE e com `plain`. |
| VT-010 | PASS | Os dois clients rejeitaram redirect externo não autorizado. |
| VT-011 | BLOCKED | Atribuição e remoção administrativa não executadas. |
| VT-012 | BLOCKED | Tentativa de elevação não executada. |
| VT-013 | PASS parcial | Após `docker restart argos-t02-isolated-2-keycloak-1`, os seis logins e verificações de claims e rejeições passaram novamente. Não foi feita inspeção de duplicação. |
| VT-014 | A EXECUTAR | Revisão completa de credenciais não realizada. |
| VT-015 | BLOCKED | Somente PostgreSQL e Keycloak iniciados; regressão dos demais serviços não executada. |
| VT-016 | BLOCKED | Nenhum workflow de CI encontrado neste repositório. |
| VT-017 | BLOCKED | Dashboard disponível no workspace, mas login integrado não executado. |
| VT-018 | BLOCKED | Cliente Rust não disponível no workspace. |

Em 01/12/2026, ambiente local isolado com Compose v5.5.1, Keycloak 26.0.7 e
PostgreSQL 16.6. Os projetos `argos-t02-isolated` e `argos-t02-isolated-2`
usaram redes próprias, volumes novos, portas 18081/18082 e credenciais fictícias.
O segundo teste usou um script temporário de Authorization Code com PKCE S256;
verificou os valores esperados sem imprimir tokens ou senhas. Falhas negativas
foram identificadas por HTTP 400 ou redirecionamento com parâmetro de erro.
O script temporário não é uma suíte versionada. A segunda execução após
`docker restart argos-t02-isolated-2-keycloak-1` repetiu os mesmos resultados.
Os quatro contêineres de teste foram parados; seus volumes foram preservados.
Não se trata de evidência de SUAP ou de autorização do backend. Guardar este
registro para T42 e complementar os casos bloqueados antes do relatório final.

### Arquivos modificados

`compose.yaml`, `.env.example`, `README.md`, `docs/infra/specs/README.md`, esta spec;
criado `keycloak/realm-argos.json`. A aprovação existente na spec foi preservada.

### Defeitos encontrados

No primeiro ambiente, o Keycloak exigiu atualização do perfil devido a campos
ausentes. Foram adicionados nomes e e-mails sintéticos ao JSON; o segundo ambiente
novo autenticou os seis usuários. O primeiro realm não foi sobrescrito ou apagado.

### Limitações

URL pública não informada no planejamento: T50 define o domínio. Não há contrato
de papéis ou audiência aprovado no backend; usa-se a representação padrão do
Keycloak, sem presumir compatibilidade. O callback real do cliente Rust e a
integração dashboard permanecem a validar. Não houve teste de regressão completo,
CI, verificação de atribuição administrativa ou integração SUAP.
O planejamento `ARGOS — Planejamento do argos-infra.pdf`, páginas 3 e 5,
prevê dashboard na raiz de um domínio único, mas não informa o domínio. A
dashboard local usa `/sessoes` para login e `/login` para logout. A conta local
de coordenador recebe ambos os papéis diretamente; quando um administrador
atribuir `coordenador` a outro usuário, deverá também atribuir `professor`.
Não foi comprovada a atribuição administrativa nem a proteção contra elevação.

Fonte específica da versão: [importação Keycloak 26.0.7](https://raw.githubusercontent.com/keycloak/keycloak/26.0.7/docs/guides/server/importExport.adoc).

As evidências não deverão conter tokens completos, credenciais administrativas ou dados pessoais reais.

## 13. Definition of Done

- [x] Realm argos-dev versionado.
- [x] Importação automática pelo Compose.
- [x] Ambiente novo inicializado com sucesso.
- [ ] Client argos-dashboard configurado.
- [x] Client argos-client configurado.
- [x] PKCE S256 validado.
- [x] Três papéis de negócio configurados.
- [x] Seis usuários fictícios disponíveis.
- [x] Matrícula disponibilizada nos tokens.
- [ ] Atribuição administrativa do papel coordenador validada.
- [ ] Login integrado na dashboard validado.
- [ ] Login integrado no cliente validado.
- [x] README de desenvolvimento atualizado.
- [x] Casos de teste registrados com cobertura real.
- [x] Evidências disponíveis para T42.
- [ ] CI aprovado.
- [x] Nenhuma implementação antecipada da T33.
- [ ] PR revisado por outro integrante.
- [ ] Alterações integradas ao develop.

Não marcar a issue como CONCLUÍDA se critérios obrigatórios permanecerem sem validação, salvo aceite formal da equipe.

### Evolução T55 — 05/12/2026

A [SPEC-029](029-realms-validade-tokens-producao.md) evolui esta base sem alterar
o registro histórico acima: configura o token do `argos-client` para 18000 s,
SSO Idle/Max 18000/36000 s, preserva o padrão da dashboard e adiciona o realm
`argos` sem usuários, com URLs parametrizadas. O workflow T40-infra já integrado
passa a validar os dois JSONs. Contratos e decisões unificados estão disponíveis
em `docs/project`; o nome técnico `matricula`/String no access token é preservado
da T02, pois o contrato de identidade não detalha sua representação técnica.
Roteiro e resultados atuais em [tests/t55](../../../tests/t55/README.md), incluindo
as limitações para CT-098, CT-099, T42, T50 e o Compose definitivo da T34.
Os resultados históricos desta SPEC-006 não são reclassificados retroativamente.

## 14. Referências

- Issue #6 do argos-infra.
- Declaração de Escopo do ARGOS.
- Documento de Requisitos do ARGOS.
- Arquitetura C4.
- Estratégia de Testes do ARGOS.
- Plano de Testes v5.5, conforme referenciado pela issue.
- https://www.keycloak.org/server/importExport
- https://www.keycloak.org/docs/latest/server_admin/
- https://www.keycloak.org/securing-apps/oidc-layers
