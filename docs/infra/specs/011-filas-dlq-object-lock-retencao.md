# SPEC-011 — Filas com DLQ e buckets com Object Lock e retenção

## Metadados

| Campo | Valor |
|---|---|
| Repositório | argos-infra |
| Issue | #11 |
| Tarefa | T08 |
| Tipo | Feature |
| Status | EM TESTES |
| Versão | 1.1 |
| Responsável | @vix-git |
| Sprint | Sprint 5 |
| Estimativa | 3 SP |
| Dificuldade | Média |
| Frente | Infra |
| Dependências formais | Nenhuma |
| Branch | feature/filas-dlq-object-lock |
| Branch de destino | develop |
| Data planejada | 02/12/2026 |

**Issue de referência:** https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/11

## 1. Contexto

O ARGOS utiliza RabbitMQ para mensageria assíncrona entre seus serviços e MinIO para armazenamento de evidências e relatórios.

A infraestrutura existente deverá evoluir para disponibilizar automaticamente as filas, exchanges, bindings, filas de falhas, buckets, políticas de retenção e credenciais necessárias aos componentes do sistema.

A configuração deverá ser declarativa, reproduzível e versionada no Git, eliminando a necessidade de provisionamento manual em ambientes novos.

## 2. Objetivo

Disponibilizar a infraestrutura de mensageria e armazenamento do ARGOS com:

- Filas versionadas.
- Dead Letter Queues individuais.
- Credenciais específicas por serviço.
- Permissões mínimas.
- Object Lock em modo Governance.
- Retenção de 180 dias.
- Remoção automática de objetos após a retenção.
- Testes e evidências rastreáveis.

## 3. Escopo

### RabbitMQ

- Criar `rabbitmq/definitions.json`.
- Configurar o carregamento automático das definições na inicialização.
- Criar as quatro filas principais previstas na arquitetura.
- Criar uma DLQ para cada fila principal.
- Configurar exchanges e bindings.
- Configurar o encaminhamento de mensagens rejeitadas às respectivas DLQs.
- Criar usuários específicos para API, Serviço de Evidências e Serviço de Relatórios.
- Configurar permissões mínimas para cada serviço.

### MinIO

- Provisionar o bucket `argos-evidence`.
- Provisionar o bucket `argos-relatorios`.
- Criar os buckets com Object Lock.
- Configurar retenção padrão de 180 dias em modo Governance.
- Configurar regras de ciclo de vida para remoção automática após a retenção.
- Criar credenciais específicas para API, Evidências e Relatórios.
- Configurar políticas de acesso conforme a issue.
- Manter ambos os buckets privados.

### Documentação e validação

- Atualizar Docker Compose e configurações necessárias.
- Atualizar `.env.example`.
- Atualizar README de desenvolvimento.
- Executar testes positivos e negativos.
- Registrar resultados dos casos oficiais.
- Preparar evidências para a T42.
- Preservar a integração contínua existente.
- Atualizar esta especificação.

## 4. Fora do escopo

- Expurgo de registros no banco de dados (T29).
- Implementação dos consumidores das filas na API.
- Implementação do processamento de eventos.
- Implementação do Serviço de Evidências.
- Implementação da geração de relatórios.
- Implementação das regras de negócio relacionadas aos eventos.
- Implementação de reprocessamento manual de mensagens pelas aplicações.
- Alterações em outros repositórios.
- Alterações na federação SUAP–Keycloak.
- Exclusão não autorizada de dados existentes.
- Criação de funcionalidades não solicitadas pela issue.

A configuração da topologia de falhas faz parte desta entrega. A contagem e o limite das reentregas são do broker Quorum. O processamento real e a publicação de `failed` pelos consumidores continuam nas respectivas tarefas, conforme os contratos aprovados.

## 5. Rastreabilidade

### Requisitos e referências

| Identificador | Relação |
|---|---|
| I5 | Provisionamento das filas RabbitMQ |
| I6 | Provisionamento dos buckets e Object Lock |
| RNF-25 | Imutabilidade de evidências e relatórios |
| RNF-32 | Retenção e remoção automática após 180 dias |
| RNF-19 | Desacoplamento por mensageria |
| RNF-20 | Restrição de acesso ao RabbitMQ |
| RNF-14 | Restrição de acesso ao armazenamento |
| RNF-13 | Proteção das evidências |
| RNF-17 | Armazenamento de objetos |
| RNF-35 | Processamento independente de relatórios |

As associações complementares representam cobertura de infraestrutura, não atendimento integral dos requisitos pelas aplicações.

### Casos oficiais indicados na issue

| Caso | Cenário | Cobertura nesta entrega |
|---|---|---|
| EVD-017 | Imutabilidade e retenção | Proteção da versão do objeto durante a retenção |
| NFR-25 | Imutabilidade | Verificação da proteção de evidências e relatórios |
| NFR-32 | Retenção | Configuração e validação do ciclo de vida no MinIO |
| MQ-009 | Falha repetida de processamento | Broker: três tentativas e DLQ; consumidor real/failed pendentes |

Os resultados deverão ser registrados para o Relatório de Resumo de Teste (T42).

A issue referencia o Plano de Testes v5.5. Utilizar essa versão quando disponível e preservar os identificadores oficiais.

Não declarar cobertura integral de MQ-009 apenas pela existência da DLQ.

Não declarar atendimento integral de RNF-32, pois o expurgo do banco pertence à T29.

## 6. Regras e restrições

- Cada serviço deverá possuir suas próprias credenciais.
- Aplicações não deverão utilizar credenciais administrativas.
- Os buckets deverão permanecer privados.
- O Cliente ARGOS não deverá acessar diretamente RabbitMQ ou MinIO.
- A infraestrutura deverá ser reproduzível.
- A configuração deverá respeitar as versões atualmente adotadas pelo projeto.
- Nenhuma senha real deverá ser versionada.
- Nenhum teste deverá utilizar evidências reais de participantes.
- Não executar operações destrutivas em ambientes existentes.
- Não apagar volumes para aplicar configurações sem autorização.
- Não modificar os critérios de aceitação para acomodar falhas.

## 7. Requisitos técnicos

### RT-01 — Definições RabbitMQ

Criar:

`rabbitmq/definitions.json`

O arquivo deverá definir a topologia necessária:

- Filas.
- Exchanges.
- Bindings.
- Políticas de dead-letter ou argumentos equivalentes.
- Virtual host, conforme convenção existente.

Configurar sua importação automática durante a inicialização do RabbitMQ.

Verificar o comportamento do carregamento inicial e de inicializações posteriores.

Preservar o acesso administrativo necessário ao ambiente local.

Não colocar senhas em texto claro no arquivo de definições.

Caso a importação exija hashes de senhas ou configuração adicional de usuários, utilizar provisionamento seguro com credenciais externas.

Não presumir que o RabbitMQ substitui automaticamente placeholders de variáveis de ambiente dentro de definitions.json.

### RT-02 — Filas principais

Criar exatamente as filas principais solicitadas:

- `api.eventos.processar`
- `api.evidencias.recebidas`
- `api.relatorios.gerar`
- `api.relatorios.concluidos`

As filas deverão ser Quorum (`x-queue-type: quorum`), duráveis, não exclusivas e sem auto-delete.
O limite e o contrato de tentativas são detalhados na revisão 1.1 (seção 12.1).

Preservar os nomes oficiais e os contratos existentes.

### RT-03 — Dead Letter Queues

Criar uma DLQ independente para cada fila principal.

Nomenclatura proposta:

- `api.eventos.processar.dlq`
- `api.evidencias.recebidas.dlq`
- `api.relatorios.gerar.dlq`
- `api.relatorios.concluidos.dlq`

As DLQs deverão ser duráveis.

Configurar dead-letter exchanges e routing keys para encaminhamento inequívoco à fila de falhas correspondente.

Não criar ciclos de roteamento que devolvam indefinidamente mensagens rejeitadas às filas principais.

Validar a nomenclatura com os contratos existentes antes da implementação.

### RT-04 — Exchanges e bindings

Definir exchanges e bindings necessários à publicação e ao encaminhamento das mensagens.

Cada fila deverá receber somente mensagens destinadas à sua responsabilidade.

Cada rejeição definitiva deverá encaminhar a mensagem à DLQ correspondente.

Os nomes de exchanges, tipos e routing keys deverão respeitar contratos existentes.

Na ausência de contrato formal, documentar a proposta e suas consequências para os consumidores.

Não alterar nomes oficiais das filas.

### RT-05 — Usuários do RabbitMQ

Provisionar três identidades independentes de serviço:

- API.
- Serviço de Evidências.
- Serviço de Relatórios.

Os nomes técnicos deverão respeitar convenções existentes.

Os usuários de serviço não deverão receber tags ou privilégios administrativos.

As credenciais deverão ser fornecidas externamente por variáveis de ambiente ou mecanismo de segredos compatível com a infraestrutura.

Preservar uma identidade administrativa separada.

### RT-06 — Permissões RabbitMQ

Aplicar privilégio mínimo segundo os recursos utilizados por cada serviço.

Distribuição funcional proposta:

- API: publicar eventos e solicitações de relatórios; consumir eventos, avisos de evidências e conclusões de relatórios.
- Evidências: publicar avisos de evidências recebidas.
- Relatórios: consumir solicitações de relatórios e publicar conclusões.

Configurar permissões de configure, write e read segundo os exchanges e filas necessários.

Não conceder acesso global a todos os recursos por conveniência.

Não permitir operações administrativas aos serviços.

Validar permissões positivas e negativas.

Se os frameworks consumidores declararem recursos automaticamente, documentar as permissões adicionais estritamente necessárias e validar o contrato antes de ampliá-las.

### RT-07 — Buckets MinIO

Provisionar:

- `argos-evidence`
- `argos-relatorios`

Os buckets deverão possuir:

- Object Lock habilitado.
- Versionamento.
- Acesso privado.
- Retenção padrão.
- Política de ciclo de vida.

Adaptar o mecanismo existente de inicialização do MinIO, preferencialmente preservando o job `minio-init`.

Validar os comandos disponíveis na versão efetivamente utilizada do servidor e do cliente mc.

### RT-08 — Migração de buckets existentes

O escopo solicita a recriação dos buckets com Object Lock.

Antes de qualquer operação:

- Inspecionar se os buckets existentes possuem dados.
- Verificar a compatibilidade da versão instalada com ativação de Object Lock em buckets existentes.
- Identificar o impacto sobre versões e objetos já armazenados.
- Elaborar um procedimento de migração seguro, caso necessário.

Validar o provisionamento inicial em ambiente descartável.

Não apagar buckets, objetos ou volumes existentes automaticamente.

Se a recriação de um bucket existente for indispensável, registrar a necessidade e obter autorização explícita da equipe.

Não considerar um bucket previamente existente e sem Object Lock como corretamente provisionado apenas porque sua criação retornou sucesso.

### RT-09 — Object Lock

Configurar retenção padrão:

- Modo: GOVERNANCE.
- Período: 180 dias.

Aplicar aos dois buckets.

Verificar que objetos recém-enviados recebem efetivamente a retenção esperada.

Não conceder `s3:BypassGovernanceRetention` às aplicações.

Não utilizar COMPLIANCE como substituição automática de GOVERNANCE.

Considerar que Object Lock protege versões de objetos e não impede necessariamente a criação de novas versões com a mesma chave.

Documentar essa característica e preservar a necessidade de referências inequívocas e imutáveis pelas aplicações.

### RT-10 — Ciclo de vida

Configurar regras de expiração automática após 180 dias.

Considerar os efeitos do versionamento e do Object Lock.

A configuração deverá contemplar:

- Expiração de objetos atuais.
- Tratamento das versões não atuais.
- Remoção dos marcadores de exclusão quando aplicável.
- Remoção efetiva dos dados após o período autorizado.
- Respeito à retenção ativa.

Não considerar a criação de um marcador de exclusão como comprovação de remoção definitiva do objeto.

Verificar quais opções estão disponíveis nas versões do servidor e do mc utilizadas pelo projeto.

A remoção poderá ocorrer de forma assíncrona após a elegibilidade.

Não alterar os 180 dias do ambiente principal apenas para facilitar testes.

### RT-11 — Credenciais MinIO

Criar identidades independentes para:

- API.
- Evidências.
- Relatórios.

Não utilizar as credenciais root para operações normais das aplicações.

As credenciais administrativas deverão permanecer restritas ao provisionamento e administração.

### RT-12 — Políticas MinIO

Configurar as seguintes permissões funcionais:

| Serviço | argos-evidence | argos-relatorios |
|---|---|---|
| API | Leitura | Leitura |
| Evidências | Escrita somente `sessoes/*` | Sem acesso |
| Relatórios | Leitura | Escrita somente `relatorios/*` |

Não conceder permissões de exclusão, alteração de retenção, alteração de políticas ou administração dos buckets aos serviços.

Conceder somente operações auxiliares comprovadamente necessárias às integrações S3.

Validar permissões com as credenciais de cada serviço, e não somente com o administrador.

### RT-13 — Docker Compose

Adaptar os serviços e jobs de inicialização necessários.

Preservar:

- PostgreSQL.
- Keycloak.
- Configurações do realm.
- Rede Docker existente.
- Volumes persistentes.
- Portas e health checks não relacionados à mudança.
- Versões existentes das imagens, salvo incompatibilidade comprovada.

Garantir que o provisionamento automático seja repetível e não acumule recursos duplicados nem regras de lifecycle a cada inicialização.

Falhas de provisionamento deverão ser identificáveis e não mascaradas por scripts que retornem sucesso indevidamente.

### RT-14 — Variáveis de ambiente

Atualizar `.env.example` com as variáveis necessárias para:

- Credenciais administrativas existentes.
- Credenciais RabbitMQ por serviço.
- Credenciais MinIO por serviço.
- Configurações de buckets, quando aplicável.

Não versionar o `.env` real.

Documentar o procedimento para ambientes novos e existentes.

Não imprimir segredos em logs ou evidências.

### RT-15 — README

Documentar:

- Topologia RabbitMQ.
- Filas principais e DLQs.
- Exchanges e bindings.
- Responsabilidades dos publicadores e consumidores.
- Usuários de serviço.
- Matriz de permissões.
- Buckets existentes.
- Object Lock e retenção.
- Regras de ciclo de vida.
- Variáveis necessárias.
- Inicialização da infraestrutura.
- Verificação dos recursos.
- Procedimento seguro de atualização de ambientes existentes.
- Limitações e decisões pendentes.

### RT-16 — CI

Verificar os workflows existentes.

Executar as verificações aplicáveis de:

- JSON.
- Docker Compose.
- Scripts.
- Políticas.
- Testes automatizados.
- Análise estática.

Não ignorar falhas.

Caso o CI ainda dependa da T40, registrar a situação como pendência, sem declarar aprovação inexistente.

## 8. Critérios de aceitação

### CA-01 — Importação automática

Dado um ambiente novo,

Quando RabbitMQ for inicializado,

Então as definições deverão ser carregadas sem configuração manual.

### CA-02 — Topologia

Dado o RabbitMQ inicializado,

Quando suas filas forem inspecionadas,

Então deverão existir as quatro filas principais e suas quatro DLQs, com exchanges e bindings correspondentes.

### CA-03 — Encaminhamento para DLQ

Dada uma mensagem publicada em uma fila principal,

Quando ela for rejeitada definitivamente, sem requeue,

Então deverá ser encaminhada exclusivamente para sua DLQ correspondente.

Executar o cenário para as quatro filas.

### CA-04 — Persistência RabbitMQ

Dada uma topologia provisionada,

Quando o RabbitMQ for reiniciado,

Então a configuração deverá permanecer disponível.

Validar também mensagens persistentes em filas duráveis, conforme aplicabilidade.

### CA-05 — Permissões RabbitMQ

Dadas as credenciais de cada serviço,

Quando forem realizadas operações autorizadas e não autorizadas,

Então somente as operações previstas deverão ser permitidas.

### CA-06 — Buckets

Dado um ambiente novo,

Quando o provisionamento do MinIO finalizar,

Então os buckets argos-evidence e argos-relatorios deverão existir com acesso privado, Object Lock e versionamento habilitados.

### CA-07 — Retenção

Dado um objeto fictício enviado a qualquer dos buckets,

Quando suas propriedades forem consultadas,

Então deverá apresentar retenção GOVERNANCE de 180 dias.

### CA-08 — Imutabilidade

Dada uma versão de objeto com retenção ativa,

Quando uma operação não autorizada tentar excluí-la ou alterar sua retenção,

Então a operação deverá ser recusada.

Validar separadamente exclusão de versões protegidas, criação de novas versões e marcadores de exclusão, sem confundir esses comportamentos.

### CA-09 — Lifecycle

Dado um bucket provisionado,

Quando sua configuração de ciclo de vida for consultada,

Então deverão existir regras compatíveis com a remoção dos objetos após os 180 dias, incluindo o tratamento das versões.

### CA-10 — Expiração efetiva

Dado um ambiente descartável com uma política temporária de teste compatível,

Quando objetos atingirem a elegibilidade para expiração e o processamento de lifecycle ocorrer,

Então deverá ser observada sua remoção efetiva.

Não utilizar alterações de relógio ou redução da retenção no ambiente habitual.

Caso a execução temporal não seja viável, registrar a limitação e não declarar PASS para a remoção efetiva.

### CA-11 — Permissões MinIO

Dadas as credenciais individuais,

Quando os serviços tentarem acessar os buckets,

Então as permissões deverão corresponder à matriz definida na issue.

### CA-12 — Inicialização repetida

Dada uma infraestrutura previamente provisionada,

Quando a inicialização for executada novamente,

Então os recursos deverão permanecer consistentes, sem duplicações ou remoções indevidas.

### CA-13 — Regressão

Dada a infraestrutura atualizada,

Quando os serviços existentes forem validados,

Então PostgreSQL, Keycloak, RabbitMQ e MinIO deverão permanecer operacionais.

### CA-14 — Documentação

Dado um integrante da equipe com acesso ao repositório,

Quando seguir o README,

Então deverá conseguir provisionar e verificar os recursos sem configuração manual desnecessária.

### CA-15 — CI

Dado um PR direcionado ao develop,

Quando as verificações de CI estiverem disponíveis e forem executadas,

Então os testes e a análise estática deverão ser aprovados.

## 9. Estratégia de testes

| ID | Cenário | Resultado esperado |
|---|---|---|
| VT-001 | Validar definitions.json | JSON válido |
| VT-002 | Inicializar RabbitMQ limpo | Definições importadas |
| VT-003 | Inspecionar topologia | Quatro filas e quatro DLQs |
| VT-004 | Rejeitar mensagem de eventos | DLQ de eventos |
| VT-005 | Rejeitar mensagem de evidências | DLQ de evidências |
| VT-006 | Rejeitar solicitação de relatório | DLQ de geração |
| VT-007 | Rejeitar conclusão de relatório | DLQ de conclusão |
| VT-008 | Validar usuário RabbitMQ da API | Permissões corretas |
| VT-009 | Validar usuário RabbitMQ de Evidências | Permissões corretas |
| VT-010 | Validar usuário RabbitMQ de Relatórios | Permissões corretas |
| VT-011 | Testar operações RabbitMQ não autorizadas | Acesso recusado |
| VT-012 | Reiniciar RabbitMQ | Topologia preservada |
| VT-013 | Inicializar MinIO | Dois buckets provisionados |
| VT-014 | Verificar acesso anônimo | Buckets privados |
| VT-015 | Verificar Object Lock | Habilitado nos dois buckets |
| VT-016 | Verificar retenção | GOVERNANCE, 180 dias |
| VT-017 | Enviar objetos fictícios | Retenção aplicada |
| VT-018 | Tentar excluir versão protegida | Exclusão recusada |
| VT-019 | Tentar alterar retenção sem autorização | Operação recusada |
| VT-020 | Validar lifecycle | Regras corretas |
| VT-021 | Validar expiração efetiva | Remoção após elegibilidade |
| VT-022 | Validar permissões MinIO da API | Leitura dos dois buckets |
| VT-023 | Validar permissões MinIO de Evidências | Escrita apenas em evidências |
| VT-024 | Validar permissões MinIO de Relatórios | Leitura de evidências e escrita de relatórios |
| VT-025 | Validar acessos MinIO não autorizados | Operações recusadas |
| VT-026 | Reexecutar provisionamento | Sem duplicações |
| VT-027 | Validar Docker Compose | Configuração válida |
| VT-028 | Executar regressão | Serviços existentes operacionais |
| VT-029 | Validar credenciais versionadas | Nenhum segredo real |
| VT-030 | Executar CI | Verificações aprovadas |

### Registro dos casos oficiais

| Caso oficial | Status inicial | Evidência |
|---|---|---|
| EVD-017 | BLOCKED (integral) | Versão sintética protegida contra exclusão; remoção temporal não observada. |
| NFR-25 | BLOCKED (integral) | Proteção de versões demonstrada na infraestrutura; integração das aplicações não testada. |
| NFR-32 | BLOCKED (integral) | Regras configuradas; exclusão temporal não observada e banco pertence à T29. |
| MQ-009 | BLOCKED (integral) | Quatro rejeições chegam às DLQs; três tentativas no consumidor não foram testadas. |

Registrar separadamente o resultado da cobertura de infraestrutura e o resultado integral do caso oficial.

A presença de uma DLQ não comprova a execução de três tentativas pelo consumidor.

A existência de uma regra de lifecycle não comprova que a remoção temporal já foi executada.

## 10. Plano de implementação

### Etapa 1 — Diagnóstico

- [x] Ler AGENTS.md.
- [x] Ler os documentos oficiais aplicáveis disponíveis.
- [x] Conferir a issue #11.
- [x] Inspecionar Docker Compose.
- [x] Identificar versão do RabbitMQ.
- [x] Identificar versão do MinIO.
- [x] Identificar versão do mc.
- [x] Analisar mecanismos existentes de inicialização.
- [x] Verificar contratos de mensageria (nomes de exchanges ainda a confirmar).
- [x] Inspecionar workflows de CI.
- [x] Verificar situação dos buckets existentes.

### Etapa 2 — RabbitMQ

- [x] Criar definitions.json.
- [x] Configurar importação automática.
- [x] Criar filas principais.
- [x] Criar DLQs.
- [x] Configurar exchanges.
- [x] Configurar bindings.
- [x] Configurar dead-letter routing.
- [x] Provisionar usuários individuais.
- [x] Aplicar permissões mínimas.
- [x] Documentar topologia.

### Etapa 3 — MinIO

- [x] Adaptar provisionamento automático.
- [x] Configurar argos-evidence.
- [x] Configurar argos-relatorios.
- [x] Habilitar Object Lock.
- [x] Configurar GOVERNANCE.
- [x] Configurar retenção de 180 dias.
- [x] Configurar lifecycle.
- [x] Provisionar usuários individuais.
- [x] Aplicar políticas mínimas.
- [x] Validar proteção contra acesso anônimo.
- [x] Documentar migração segura de buckets existentes.

### Etapa 4 — Testes

- [x] Criar ambiente de teste isolado.
- [x] Validar importação de definições.
- [x] Validar as quatro DLQs.
- [x] Validar usuários RabbitMQ.
- [x] Executar testes negativos de permissões.
- [x] Validar criação dos buckets.
- [x] Validar retenção padrão.
- [x] Validar retenção efetiva dos objetos.
- [x] Testar exclusão de versões protegidas.
- [x] Validar regras de lifecycle.
- [ ] Testar expiração efetiva quando possível.
- [x] Validar credenciais MinIO.
- [x] Validar operações não autorizadas.
- [x] Validar reinicialização e idempotência.
- [x] Executar regressão da infraestrutura.
- [x] Executar verificações locais de qualidade (JSON, Compose, shell, go vet e diff); CI T40 pendente.

### Etapa 5 — Documentação

- [x] Atualizar README.
- [x] Atualizar .env.example.
- [x] Registrar decisões técnicas.
- [x] Atualizar SPEC-011.
- [x] Atualizar índice de specs.
- [x] Registrar casos oficiais para T42.
- [x] Preparar evidências de teste.

### Etapa 6 — Revisão

- [x] PR #28 aberto para develop (alterações solicitadas na revisão).
- [ ] Confirmar aprovação do CI.
- [ ] Obter revisão de outro integrante.
- [ ] Integrar ao develop.
- [ ] Atualizar status da especificação.

## 11. Dependências e decisões pendentes

### Dependências formais

Nenhuma dependência indicada pela issue.

### Tarefas relacionadas

- T29 — Expurgo de registros no banco de dados.
- T40 — Integração contínua.
- T42 — Relatório de Resumo de Teste.

### Decisões técnicas a confirmar

- Nomes de exchanges e routing keys.
- Nomenclatura das DLQs.
- Virtual host utilizado.
- Provisionamento seguro das credenciais RabbitMQ.
- Permissões necessárias aos frameworks consumidores.
- Compatibilidade do MinIO e do mc com Object Lock e lifecycle.
- Estratégia de migração de buckets existentes.
- Tratamento de versões não atuais e marcadores de exclusão.
- Disponibilidade do Plano de Testes v5.5.

Registrar decisões sem antecipar funcionalidades de outras issues.

## 12. Registro de implementação e validação

### Versões utilizadas

| Tecnologia | Versão |
|---|---|
| RabbitMQ | 3.13.7-management-alpine |
| MinIO Server | `RELEASE.2025-09-06T17-38-46Z` (build local informa `DEVELOPMENT.GOGET`) |
| MinIO Client (mc) | `RELEASE.2024-10-29T15-34-59Z` (build local informa `DEVELOPMENT.GOGET`) |
| Docker Compose | v5.5.1; Docker Engine 29.8.2 |

### Configuração adotada

| Item | Valor |
|---|---|
| Filas principais | 4 |
| DLQs | 4 |
| Usuários de serviço RabbitMQ | 3 |
| Buckets | 2 |
| Usuários de serviço MinIO | 3 |
| Retenção | 180 dias |
| Object Lock | GOVERNANCE |

### Resultados

Em 02/12/2026, testes com dados sintéticos nos projetos isolados `argos-t08` e
`argos-t08-clean3`, redes próprias e sem portas publicadas. Scripts reprodutíveis em
`tests/t08/`. As saídas e os volumes de teste ficaram locais; este registro resume os
resultados sem credenciais.

| Teste | Resultado observado e evidência | Status |
|---|---|---|
| VT-001 | `jq empty rabbitmq/definitions.json minio/policies/*.json`: JSON válido. | PASS |
| VT-002–003 | `docker compose ... up -d` no projeto limpo; job `rabbitmq-init` saiu 0, oito filas duráveis e bindings inspecionados. | PASS |
| VT-004–007 | `tests/t08/rabbitmq-dlq-validate.sh`: quatro publicações e rejeições sem requeue, cada DLQ recebeu mensagem. | PASS |
| VT-008–011 | `tests/t08/rabbitmq-amqp-permissions.go`: operações autorizadas e recusas AMQP 403; configuração recusada. | PASS |
| VT-012 | Reinício do broker isolado; `rabbitmqctl list_queues name messages durable` mostrou filas e mensagens persistentes nas quatro DLQs. | PASS |
| VT-013–016 | `tests/t08/minio-validate.sh`: dois buckets, acesso anônimo recusado, versionamento e GOVERNANCE 180 dias. | PASS |
| VT-017 | Objetos sintéticos nos dois buckets: metadados GOVERNANCE e data de retenção igual a 180 dias após gravação. | PASS |
| VT-018 | `mc rm --version-id` com root, sem bypass, recusado para versões protegidas de evidência e relatório. | PASS |
| VT-019 | `tests/t08/minio-retention-denial.go`: operação S3 `PutObjectRetention` direta com as três identidades retornou `AccessDenied`. O `mc` havia sido recusado antes dessa chamada. | PASS |
| VT-020 | `mc ilm export`: regras habilitadas para versão atual, não corrente e marcador; não prova expiração temporal. | PASS |
| VT-021 | Nenhum objeto atingiu o prazo e foi observado sendo removido pelo scanner. | BLOCKED |
| VT-022–025 | `tests/t08/minio-validate.sh`: leituras e escritas da matriz e recusas de acesso/exclusão; integrações futuras não testadas. | PASS |
| VT-026 | Reexecução dos jobs no ambiente isolado; MinIO reexecutado com objetos sintéticos e sem adicionar regras. | PASS |
| VT-027 | `docker compose ... config --quiet` com variáveis preenchidas: configuração válida. | PASS |
| VT-028 | Após reiniciar os quatro serviços isolados, todos reportaram `healthy`; não é teste ponta a ponta das aplicações. | PASS |
| VT-029 | Inspeção dos arquivos versionados: apenas exemplos fictícios; `.env` ignorado. | PASS |
| VT-030 | Nenhum workflow CI existente; execução e análise estática no CI dependem da T40. | BLOCKED |

### Casos oficiais para T42

| Caso | Cobertura de infraestrutura | Validação integral |
|---|---|---|
| EVD-017 | PASS parcial: retenção e recusa de exclusão de versão; lifecycle configurado. | BLOCKED: exclusão temporal e fluxo da aplicação não demonstrados. |
| NFR-25 | PASS parcial: versões de evidência/relatório herdam GOVERNANCE; exclusão antecipada recusada para ambas. | BLOCKED: falta validar todos os fluxos de alteração/exclusão nas aplicações. |
| NFR-32 | PASS parcial: configuração de retenção e das três ações lifecycle. | BLOCKED: remoção temporal efetiva não observada; expurgo no banco é T29. |
| MQ-009 | PASS parcial: encaminhamento de rejeição definitiva nas quatro filas. | BLOCKED: três falhas/tentativas do consumidor e ausência de bloqueio da fila não foram demonstradas. |

`PASS parcial` descreve somente a evidência de infraestrutura; não altera o status BLOCKED
do caso oficial completo. O Plano v5.5 não foi localizado; a issue e os casos disponíveis
do v5.4 foram conferidos sem extrapolar a versão ausente.

### Divergências e decisões

- A issue pede recriação; a spec exige preservar dados. O bucket local `argos-evidence`
  não tinha versões listadas e o servidor recusou adicionar lock em teste isolado. Após
  autorização explícita do usuário, foi recriado vazio com lock e 180 dias. Nenhum volume
  ou objeto foi removido; outros buckets existentes não foram recriados.
- A topologia usa vhost `/`, exchanges `direct` por publicador, DLX interna e routing key
  igual à fila (sufixo `.dlq` para falhas). Estes nomes adicionais são proposta de contrato.
- Fila durável não comprova três tentativas. O dead-letter de filas clássicas não garante
  entrega em todas as falhas do broker; avaliar garantias adicionais em outra tarefa.
- O `mc` fixado suporta expiração corrente, não corrente e marker. Um dia de não-corrência
  mais retenção GOVERNANCE permite expurgo assíncrono após elegibilidade; isso não comprova
  que o scanner já apagou dados.
- O job usa API de management após healthcheck, pois importar definitions no boot de um
  nó vazio impediria a criação automática do administrador padrão. A topologia e os usuários
  são provisionados sem senhas no JSON.

### Arquivos modificados

`compose.yaml`, `.env.example`, `README.md`, `minio/Dockerfile`, `minio/provision.sh`,
`minio/policies/*.json`, `rabbitmq/Dockerfile`, `rabbitmq/definitions.json`,
`rabbitmq/provision.sh`, `tests/compose.t08-isolated.yaml`, `tests/t08/*`, esta spec e
`docs/infra/specs/README.md`.

### Defeitos encontrados

Um regex RabbitMQ inicialmente tinha escape duplicado: a publicação autorizada retornou 403.
Foi corrigido e os testes AMQP repetidos com sucesso. A primeira verificação imediata de DLQ
observou contagem anterior à atualização assíncrona; o teste passou a aguardar o incremento.
Uma execução de diagnóstico com rastreamento exibiu a credencial administrativa RabbitMQ local
na saída da sessão. A credencial não foi registrada no Git; recomenda-se sua rotação.

### Limitações

Expiração temporal, contratos finais de integração, CI T40, Plano v5.5, revisão e merge
seguem pendentes. O job altera usuários nomeados: confira
colisões e permissões preexistentes antes de aplicá-lo em ambiente compartilhado.

## 12.1 Revisão do PR #28 — versão 1.1

Origem: [revisão de 03/12/2026](https://github.com/Argos-Exam-Monitor-System/argos-infra/pull/28#pullrequestreview-6173911400).
A solicitação explícita desta revisão autoriza as mudanças abaixo. Os resultados da seção 12
são históricos da versão 1.0; não comprovam os novos critérios.

### Requisitos adicionais aprovados

- RT-17: as quatro filas principais serão Quorum, duráveis, não exclusivas e sem auto-delete;
  DLQs continuam Classic. Preservar vhost `/`, exchanges, nomes, bindings e permissões mínimas.
- RT-18: três tentativas totais, com `x-delivery-limit: 2` (candidato inicial confirmado experimentalmente). Validado em AMQP real (resultados abaixo); preservar teste
  no RabbitMQ 3.13.7 a sequência inicial ausente/zero, 1 e 2, três falhas com requeue,
  DLQ correspondente com motivo `delivery_limit` e ausência de quarta entrega. Comparar limite 3
  em fila descartável para demonstrar a diferença, sem atualizar RabbitMQ.
- RT-19: ack manual após sucesso; falha recuperável usa nack/reject com requeue; rejeição
  definitiva sem requeue envia imediatamente à DLQ. O broker mantém `x-delivery-count`;
  ausência significa zero. A última tentativa tem contador 2, se confirmado o candidato.
  Retornos por perda de conexão também podem incrementar o contador; ele mede reentregas,
  não atesta a execução de regras de negócio.
- RT-20: Relatórios deverá, na última falha, publicar `failed` em `api.relatorios.concluidos`
  pelo contrato oficial e devolver a original com requeue para o broker enviá-la à DLQ.
  A implementação futura deverá tratar publisher confirms, falhas de publicação e idempotência.
  Não receberá permissão para republicar em `api.relatorios.gerar`. Não implementar consumidor
  nesta issue nem declarar validada a publicação real de `failed`.
- RT-21: explicitar dead-lettering padrão at-most-once: o encaminhamento observado em condições
  normais não garante entrega em falhas do broker/destino. Não prometer exactly-once.
  A alternativa at-least-once em 3.13 exige estratégia explícita, overflow reject-publish,
  DLX e feature flag stream_queue; altera uso de recursos e permite duplicatas. Não adotada
  nesta revisão para preservar a estratégia existente. Nó único não oferece HA entre servidores.
- RT-22: Evidências escreve só em `arn:aws:s3:::argos-evidence/sessoes/*`; Relatórios só em
  `arn:aws:s3:::argos-relatorios/relatorios/*`, também nas operações auxiliares de escrita
  multipart aplicáveis. Restringir Resource de objetos, sem substituir por condição s3:prefix.
  Preservar leitura da API nos dois buckets e de Relatórios nas evidências; nenhuma leitura
  nova para os escritores, exclusão, retenção, bypass, administração ou acesso anônimo.
- RT-23: atualizar somente as políticas antigas conhecidas para a versão restrita; recusar
  políticas divergentes, associações adicionais e grupos. Não mover nem excluir objetos.
  Preservar lock, versionamento, GOVERNANCE 180 dias, lifecycle e credenciais individuais.
- RT-24: detectar Classic existente antes de provisionar, falhar explicitamente e confirmar a
  topologia importada; nunca apagar filas ou volumes automaticamente. Instalação nova usa
  recursos isolados; ambientes descartáveis usam projeto/rede/volumes novos. Para dados
  persistidos: pausar produtores/consumidores, inventariar ready/unacked e DLQs, exportar
  definições (não exporta mensagens), drenar ou transferir mensagens com confirms e preservar
  propriedades/identificadores; obter autorização para recriar apenas as quatro filas após
  comprovar ausência de mensagens e consumidores. Reaplicar init e testes antes de retomar.
  Não tocar PostgreSQL, Keycloak ou MinIO para migrar RabbitMQ; não executar down -v.

### Contratos e impacto

Fonte lida: `../argos-backend/docs/contracts/messaging.md`, contrato v1 aprovado, com revisão
pendente dos responsáveis de Evidências e Relatórios. Define ack manual, três tentativas,
idempotência por `report_id` + `status`, e `failed` com `report_id`, `status`, `error`.
Evidências usa `sessoes/{session_id}/{participation_id}/{evidence_id}.jpg`; o subcaminho
`relatorios/{sessao}/{relatorio}.pdf` está marcado Proposta. A infra obriga somente `sessoes/`
e `relatorios/`. Escritores futuros devem respeitar esses prefixos; objetos antigos fora deles
continuam legíveis conforme permissões anteriores, mas novas escritas ali serão recusadas.
Nenhum outro repositório será alterado.

### Critérios de aceitação e verificações da revisão

| ID | Critério/teste positivo e negativo | Resultado em 03/12/2026 |
|---|---|---|
| RV-01 | Quatro Quorum, duráveis, não exclusivas, sem auto-delete, bindings/DLX e limite 2 | PASS (infra; evidências no relatório) |
| RV-02 | Cada fila: contadores 0/1/2, três requeues, DLQ certa, delivery_limit, nenhuma quarta entrega nem DLQ errada | PASS (infra; evidências no relatório) |
| RV-03 | Cada fila: rejeição definitiva imediata; ack antes do limite evita DLQ e permite progresso | PASS (infra; evidências no relatório) |
| RV-04 | Permissões AMQP positivas/negativas, Relatórios conclui mas não republica pedidos | PASS (infra; evidências no relatório) |
| RV-05 | Comparação descartável limites 2/3, restart e persistência da topologia/mensagens | PASS (infra; evidências no relatório) |
| RV-06 | Provisionamento recusa Classic visivelmente sem excluir dados; import isolado mantém Classic; instalação nova funciona | PASS (infra; evidências no relatório) |
| RV-07 | Evidências: upload sessoes/teste/evidencia.png; negar raiz, outros/, sessoes-invalido/, outro bucket, leitura e exclusão | PASS (infra; evidências no relatório) |
| RV-08 | Relatórios: ler evidências, upload relatorios/teste.pdf; negar raiz, outros/, relatorios-invalido/, evidências, leitura própria e exclusão | PASS (infra; evidências no relatório) |
| RV-09 | API: ler ambos; negar escrita, exclusão e administração; três serviços sem alteração de retenção/bypass | PASS (infra; evidências no relatório) |
| RV-10 | Novos objetos: lock, GOVERNANCE 180d, versionamento, lifecycle, acesso anônimo negado; multipart dentro/fora dos prefixos | PASS (infra; evidências no relatório) |
| RV-11 | Atualizar políticas v1.0 conhecidas; recusar política inesperada/grupo/permissão adicional; idempotência e objetos preservados | PASS (infra; evidências no relatório) |
| RV-12 | JSON, Compose, scripts, suíte anterior T08, regressão de saúde e git diff --check | PASS (infra; evidências no relatório) |

Novas verificações foram registradas como A EXECUTAR antes de implementar; após execução
em 03/12/2026, RV-01–12 passaram no escopo de infraestrutura. Resultados efetivos, evidências
individuais para T42, comandos e limitações estão em
[RESULTADOS-PR28.md](../../../tests/t08/RESULTADOS-PR28.md) e
[evidencias-pr28.txt](../../../tests/t08/evidencias-pr28.txt). MQ-009 deve distinguir broker de consumidor
real/failed; EVD-017 e NFR-25 distinguem proteção das versões de integração; NFR-32 distingue
configuração de expiração temporal observada. T40-infra #16 continua aberta e sem workflow
remoto em 03/12/2026; não implementar CI nesta branch nem declarar sua aprovação.

### Reavaliação dos casos oficiais em 03/12/2026 — T42

| Caso | Cobertura atual de infraestrutura | Status integral |
|---|---|---|
| MQ-009 | PASS parcial: três falhas sintéticas em AMQP, headers 0/1/2, delivery_limit, DLQ certa, nenhuma quarta entrega e progresso com ack. | BLOCKED: consumidor real, regras de negócio e publicação de failed pendentes. |
| EVD-017 | PASS parcial: objetos simples/multipart recebem GOVERNANCE 180d; exclusão e retenção não autorizadas recusadas; lifecycle configurado. | BLOCKED: integração e remoção temporal não comprovadas. |
| NFR-25 | PASS parcial: versões protegidas nos dois buckets; três identidades sem exclusão, alteração de retenção ou bypass. | BLOCKED: fluxos completos das aplicações pendentes. |
| NFR-32 | PASS parcial: 180d e ações corrente/não corrente/marker preservadas. | BLOCKED: expiração efetiva não observada; banco pertence à T29. |

As seções AMQP, MinIO e S3 de `evidencias-pr28.txt` registram evidências individuais.
Não confundir contagem do broker, execução do consumidor real e publicação de failed,
nem configuração de retenção com expiração temporal efetivamente observada.

## 13. Definition of Done

- [x] definitions.json versionado.
- [x] Importação automática validada.
- [x] Quatro filas principais disponíveis.
- [x] Quatro DLQs disponíveis.
- [x] Exchanges e bindings configurados.
- [x] Mensagens rejeitadas encaminhadas às DLQs corretas.
- [x] Usuários individuais RabbitMQ configurados.
- [x] Permissões RabbitMQ validadas.
- [x] Dois buckets provisionados em ambiente limpo isolado.
- [x] Object Lock GOVERNANCE habilitado.
- [x] Retenção de 180 dias configurada.
- [x] Exclusão antecipada de versão protegida recusada.
- [x] Regras de lifecycle configuradas.
- [x] Cobertura da expiração efetiva registrada como BLOCKED.
- [x] Credenciais individuais MinIO configuradas.
- [x] Permissões MinIO validadas.
- [x] Nenhum segredo real versionado.
- [x] Nenhum dado existente removido sem autorização.
- [x] Regressão de saúde executada.
- [x] README atualizado.
- [x] Casos oficiais registrados com resultados reais.
- [x] Evidências disponíveis para T42.
- [ ] CI aprovado.
- [ ] PR revisado por outro integrante.
- [ ] Alterações integradas ao develop.

Não marcar a issue como concluída enquanto existirem critérios obrigatórios não atendidos, salvo aceite formal da equipe.

## 14. Ajuste de leitura para a T48

A política de Relatórios passa a conceder `s3:GetObject` em
`argos-relatorios/relatorios/*` para a verificação de PDFs já gerados.
A matriz de RT-12 registra a política original da T08. O provisionamento
atualiza as duas versões aprovadas dessa política e rejeita políticas
personalizadas.

A validação em MinIO isolado passou para instalação nova e migração com
PDF existente. Os comandos e a matriz HTTP estão no
[registro de validação da T48](../../../tests/t08/RESULTADOS-T48-MINIO.md).

## 15. Bucket temporário para a finalização T48

A solicitação de implementação autoriza a etapa MinIO prevista na
[spec da reserva do backend](https://github.com/Argos-Exam-Monitor-System/argos-backend/blob/5d99acd3c70a3e8510603ad75285d299cba0996d/docs/specs/reserva-geracao-relatorio.md)
e na [spec da T48](https://github.com/Argos-Exam-Monitor-System/argos-report/blob/6a57a370582dc753041f670d780ecd50da11a9cc/docs/specs/t48-report-spec.md).
O prefixo de escrita da T08 continua valendo para PDFs definitivos conforme
`MQ-RT-22`. A finalização da T48 acrescenta escrita e leitura versionada
em `tmp/*` de um bucket separado. O job reaproveita a política de Relatórios
e aceita para migração as versões exatas usadas pela T08 e pela consulta
de PDFs da seção 14.

- [x] Provisionar bucket privado e versionado com nome configurável.
- [x] Restringir as permissões temporárias ao prefixo previsto e à identidade de Relatórios.
- [x] Definir a estratégia de limpeza preservando referências pendentes.
- [ ] Integrar a limpeza das versões temporárias com o estado da reserva no backend.
- [ ] Revisar a alteração com a equipe.

Os resultados de instalação, atualização e disputa multipart estão no
[registro de validação da T48](../../../tests/t08/RESULTADOS-T48-MINIO.md).

## 16. Referências

- Issue #11 — argos-infra.
- Declaração de Escopo do ARGOS.
- Documento de Requisitos.
- Arquitetura C4.
- Estratégia de Testes.
- Plano de Testes v5.5, quando disponível.
- AGENTS.md.
- https://www.rabbitmq.com/docs/3.13/definitions
- https://www.rabbitmq.com/docs/3.13/dlx
- https://www.rabbitmq.com/docs/3.13/access-control
- https://github.com/minio/minio/blob/RELEASE.2025-09-06T17-38-46Z/docs/bucket/retention/README.md
- https://github.com/minio/minio/blob/RELEASE.2025-09-06T17-38-46Z/docs/bucket/versioning/README.md
- https://github.com/minio/mc/tree/RELEASE.2024-10-29T15-34-59Z
- `mc retention set --help`, `mc ilm rule add --help` e `mc ilm export --help` na imagem local do release fixado.

Utilizar documentação compatível com as versões efetivamente instaladas.
