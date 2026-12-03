# SPEC-011 — Filas com DLQ e buckets com Object Lock e retenção

## Metadados

| Campo | Valor |
|---|---|
| Repositório | argos-infra |
| Issue | #11 |
| Tarefa | T08 |
| Tipo | Feature |
| Status | RASCUNHO |
| Versão | 1.0 |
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

A configuração da topologia de falhas faz parte desta entrega. A implementação das tentativas de processamento nos consumidores deverá ser tratada nas respectivas tarefas, conforme os contratos aprovados.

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
| MQ-009 | Falha repetida de processamento | Topologia de encaminhamento para DLQ |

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

As filas deverão ser duráveis.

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
| Evidências | Escrita | Sem acesso |
| Relatórios | Leitura | Escrita |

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
| EVD-017 | A EXECUTAR | Pendente |
| NFR-25 | A EXECUTAR | Pendente |
| NFR-32 | A EXECUTAR | Pendente |
| MQ-009 | A EXECUTAR | Pendente |

Registrar separadamente o resultado da cobertura de infraestrutura e o resultado integral do caso oficial.

A presença de uma DLQ não comprova a execução de três tentativas pelo consumidor.

A existência de uma regra de lifecycle não comprova que a remoção temporal já foi executada.

## 10. Plano de implementação

### Etapa 1 — Diagnóstico

- [ ] Ler AGENTS.md.
- [ ] Ler os documentos oficiais aplicáveis.
- [ ] Conferir a issue #11.
- [ ] Inspecionar Docker Compose.
- [ ] Identificar versão do RabbitMQ.
- [ ] Identificar versão do MinIO.
- [ ] Identificar versão do mc.
- [ ] Analisar mecanismos existentes de inicialização.
- [ ] Verificar contratos de mensageria.
- [ ] Inspecionar workflows de CI.
- [ ] Verificar situação dos buckets existentes.

### Etapa 2 — RabbitMQ

- [ ] Criar definitions.json.
- [ ] Configurar importação automática.
- [ ] Criar filas principais.
- [ ] Criar DLQs.
- [ ] Configurar exchanges.
- [ ] Configurar bindings.
- [ ] Configurar dead-letter routing.
- [ ] Provisionar usuários individuais.
- [ ] Aplicar permissões mínimas.
- [ ] Documentar topologia.

### Etapa 3 — MinIO

- [ ] Adaptar provisionamento automático.
- [ ] Configurar argos-evidence.
- [ ] Configurar argos-relatorios.
- [ ] Habilitar Object Lock.
- [ ] Configurar GOVERNANCE.
- [ ] Configurar retenção de 180 dias.
- [ ] Configurar lifecycle.
- [ ] Provisionar usuários individuais.
- [ ] Aplicar políticas mínimas.
- [ ] Validar proteção contra acesso anônimo.
- [ ] Documentar migração segura de buckets existentes.

### Etapa 4 — Testes

- [ ] Criar ambiente de teste isolado.
- [ ] Validar importação de definições.
- [ ] Validar as quatro DLQs.
- [ ] Validar usuários RabbitMQ.
- [ ] Executar testes negativos de permissões.
- [ ] Validar criação dos buckets.
- [ ] Validar retenção padrão.
- [ ] Validar retenção efetiva dos objetos.
- [ ] Testar exclusão de versões protegidas.
- [ ] Validar regras de lifecycle.
- [ ] Testar expiração efetiva quando possível.
- [ ] Validar credenciais MinIO.
- [ ] Validar operações não autorizadas.
- [ ] Validar reinicialização e idempotência.
- [ ] Executar regressão da infraestrutura.
- [ ] Executar verificações de qualidade.

### Etapa 5 — Documentação

- [ ] Atualizar README.
- [ ] Atualizar .env.example.
- [ ] Registrar decisões técnicas.
- [ ] Atualizar SPEC-011.
- [ ] Atualizar índice de specs.
- [ ] Registrar casos oficiais para T42.
- [ ] Preparar evidências de teste.

### Etapa 6 — Revisão

- [ ] Abrir PR para develop.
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
| RabbitMQ | A verificar |
| MinIO Server | A verificar |
| MinIO Client (mc) | A verificar |
| Docker Compose | A verificar |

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

Registrar individualmente:

- Identificador do teste.
- Ambiente.
- Comando executado.
- Resultado esperado.
- Resultado observado.
- Status.
- Evidência.
- Limitações.

Status permitidos: PASS, FAIL, BLOCKED e A EXECUTAR.

Não registrar PASS para testes não realizados.

### Arquivos modificados

A preencher durante a implementação.

### Defeitos encontrados

A preencher durante a implementação.

### Limitações

A preencher durante a implementação.

## 13. Definition of Done

- [ ] definitions.json versionado.
- [ ] Importação automática validada.
- [ ] Quatro filas principais disponíveis.
- [ ] Quatro DLQs disponíveis.
- [ ] Exchanges e bindings configurados.
- [ ] Mensagens rejeitadas encaminhadas às DLQs corretas.
- [ ] Usuários individuais RabbitMQ configurados.
- [ ] Permissões RabbitMQ validadas.
- [ ] Dois buckets provisionados.
- [ ] Object Lock GOVERNANCE habilitado.
- [ ] Retenção de 180 dias configurada.
- [ ] Exclusão antecipada de versão protegida recusada.
- [ ] Regras de lifecycle configuradas.
- [ ] Cobertura da expiração efetiva registrada.
- [ ] Credenciais individuais MinIO configuradas.
- [ ] Permissões MinIO validadas.
- [ ] Nenhum segredo real versionado.
- [ ] Nenhum dado existente removido sem autorização.
- [ ] Regressão executada.
- [ ] README atualizado.
- [ ] Casos oficiais registrados com resultados reais.
- [ ] Evidências disponíveis para T42.
- [ ] CI aprovado.
- [ ] PR revisado por outro integrante.
- [ ] Alterações integradas ao develop.

Não marcar a issue como concluída enquanto existirem critérios obrigatórios não atendidos, salvo aceite formal da equipe.

## 14. Referências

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
- https://github.com/minio/minio/blob/master/docs/bucket/retention/README.md
- https://github.com/minio/minio/blob/master/docs/bucket/versioning/README.md

Utilizar documentação compatível com as versões efetivamente instaladas.