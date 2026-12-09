# SPEC-015 — Observabilidade: Prometheus e Grafana

## 1. Identificação

| Campo | Valor |
|---|---|
| Issue | argos-infra#15 |
| Tarefa | T35-infra |
| Repositório responsável | argos-infra |
| Sprint | 7 |
| Estimativa | 3 SP |
| Dificuldade | Média |
| Status | EM TESTES |
| Branch original | feature/observabilidade-prometheus-grafana |
| Revisão 1.2 | fix/observabilidade-dev-prod |
| Dependência formal | argos-infra#12 — T34 |
| Integração técnica | argos-backend#20 — T35-backend |

## 2. Contexto

O ARGOS é composto por serviços responsáveis pela API, armazenamento de evidências, geração de relatórios, mensageria e demais funcionalidades de infraestrutura.

Atualmente, a observação isolada dos serviços dificulta a identificação de indisponibilidades, erros, aumento de latência, acúmulo de mensagens e comportamento do processamento de relatórios.

A T35-infra estabelece a configuração integrada de observabilidade utilizando Prometheus, Grafana e logs estruturados em JSON.

A implementação poderá exigir alterações pontuais nos repositórios dos serviços, mantendo esta especificação como referência central.

## 3. Objetivo

Disponibilizar métricas dos quatro componentes previstos na issue em uma infraestrutura centralizada de coleta, com painel Grafana provisionado automaticamente.

Padronizar os logs dos serviços em JSON, utilizando mecanismos nativos sempre que possível.

## 4. Referências

- Issue argos-infra#15.
- Issue argos-infra#12 — T34.
- Issue argos-backend#20 — T35-backend.
- SPEC-020 do backend.
- Decisão 0312-Q10, de 03/12/2026.
- AGENTS.md dos repositórios envolvidos.
- Contratos oficiais de mensagens e relatórios.
- Plano de Testes vigente.
- Estratégia de Testes vigente.
- Documentação de arquitetura C4.
- Configurações vigentes de Docker Compose.
- Documentação oficial do Prometheus.
- Documentação oficial do Grafana.
- Documentação oficial do RabbitMQ.

## 5. Escopo

### 5.1. Infraestrutura

- Serviço Prometheus.
- Serviço Grafana.
- Configuração dos alvos de coleta.
- Persistência dos dados de observabilidade.
- Provisionamento automático da fonte de dados.
- Provisionamento automático do painel ARGOS.
- Coleta de métricas por fila do RabbitMQ.
- Configuração para ambientes de desenvolvimento, homologação e produção, respeitando a arquitetura vigente.
- Configuração de segurança e acesso administrativo.
- Validações automatizadas no CI.

### 5.2. Serviços monitorados

- API ARGOS.
- Serviço de Evidências.
- Serviço de Relatórios.
- RabbitMQ.

### 5.3. Logs

- Produção de logs estruturados em JSON pelos serviços.
- Configuração nativa dos componentes de infraestrutura quando suportada.
- Identificação da origem, horário, severidade e mensagem dos registros.
- Proteção de informações sensíveis.
- Rotação e retenção adequadas.

## 6. Fora do escopo

- Testes de carga das tarefas T38 e T39.
- Plataforma de agregação de logs como Loki ou Elasticsearch.
- Rastreamento distribuído completo.
- Implantação de ferramentas adicionais de APM.
- Redesenho dos serviços.
- Alteração dos contratos de negócio exclusivamente para transportar métricas.
- Alterações funcionais no cliente desktop ou dashboard sem relação direta com os logs exigidos.
- Substituição da implementação de resiliência da T35-backend.
- Deploy automático em produção.

## 7. Estratégia multirrepositório

A especificação será mantida exclusivamente em argos-infra.

Os demais repositórios receberão somente alterações necessárias para cumprir esta especificação.

| Componente | Base de implementação |
|---|---|
| argos-infra | develop |
| argos-backend | develop |
| Serviço de Evidências | develop |
| Serviço de Relatórios | main |
| Dashboard | develop, se necessário |

Branch proposta nos repositórios modificados:

feature/observabilidade-prometheus-grafana

Antes de realizar alterações, identificar:

- Estado do repositório.
- Branch atual.
- Commit utilizado como base.
- Alterações locais pendentes.
- Funcionalidades já implementadas.
- Dependências entre PRs.

Não modificar diretamente main ou develop.

Não criar especificações duplicadas nos repositórios auxiliares.

Cada repositório alterado deverá possuir testes próprios, evidências e PR independente referenciando argos-infra#15.

## 8. Requisitos funcionais

### RF-T35I-01 — Prometheus

Disponibilizar Prometheus na infraestrutura ARGOS utilizando imagem oficial e versão fixa.

A configuração deverá estar versionada.

O serviço deverá realizar coletas periódicas dos quatro componentes previstos.

Não utilizar endereços localhost para acessar outros containers.

Em produção, utilizar DNS e portas internas do Compose. No desenvolvimento, a configuração
de coleta usa a rede do host para acessar as aplicações locais em loopback. Os dois coletores
iniciam por padrão em ambos os ambientes.

### RF-T35I-02 — API

Coletar métricas da API pelo endpoint disponibilizado na T35-backend.

Endpoint esperado:

GET /actuator/prometheus

Reaproveitar métricas existentes, incluindo:

- Requisições HTTP.
- Erros HTTP.
- Latência.
- Eventos aceitos.
- Alertas gerados.
- Lotes recusados.
- Circuit Breakers.
- Retries.

Não duplicar os contadores da T35-backend.

### RF-T35I-03 — Serviço de Evidências

Coletar métricas pelo endpoint:

GET /metrics

Identificar as métricas existentes antes de adicionar instrumentação.

Expor métricas operacionais adequadas ao funcionamento real do serviço, incluindo requisições HTTP quando aplicável e indicadores de processamento, falhas e duração das operações relevantes.

A coleta não deverá executar processamento de negócio.

### RF-T35I-04 — Serviço de Relatórios

Coletar métricas do Serviço de Relatórios pelo endpoint existente ou disponibilizar um endpoint interno compatível com Prometheus quando ausente.

Contabilizar relatórios efetivamente gerados.

Disponibilizar métricas relacionadas ao tamanho e à duração da geração dos relatórios.

O incremento deverá ocorrer no ponto de sucesso definido pelo contrato vigente, evitando contabilização duplicada por reprocessamentos idempotentes.

Não modificar mensagens de negócio para incluir métricas de tamanho ou duração.

Respeitar integralmente a decisão 0312-Q10.

### RF-T35I-05 — RabbitMQ

Habilitar o plugin rabbitmq_prometheus.

Coletar métricas individualizadas das filas ARGOS.

A coleta deverá permitir identificar:

- Nome da fila.
- Virtual host, quando aplicável.
- Mensagens prontas.
- Mensagens não confirmadas.
- Profundidade total.
- DLQs.

Preservar definições, exchanges, bindings, tipos de fila e políticas de entrega existentes.

Não utilizar as métricas do cliente RabbitMQ da API como substituição das métricas do broker.

### RF-T35I-06 — Grafana

Disponibilizar Grafana utilizando imagem oficial e versão fixa.

Provisionar automaticamente:

- Fonte de dados Prometheus.
- Dashboard ARGOS.
- Identificadores estáveis dos recursos.

O painel deverá estar disponível após uma instalação limpa, sem importação manual.

### RF-T35I-07 — Painel

O dashboard deverá apresentar:

- Disponibilidade dos quatro componentes.
- Volume e taxa de requisições.
- Erros HTTP ou falhas de processamento.
- Latência das operações monitoradas.
- Profundidade das filas.
- Relatórios gerados.

Incluir, quando disponíveis, métricas complementares da T35-backend:

- Eventos aceitos.
- Alertas gerados.
- Lotes recusados.
- Estados dos Circuit Breakers.

A apresentação das métricas de tamanho e duração dos relatórios deverá respeitar a interpretação confirmada da decisão 0312-Q10. Em qualquer caso, essas métricas deverão estar disponíveis no Prometheus.

Não apresentar valores fictícios para serviços sem coleta disponível.

### RF-T35I-08 — Logs JSON

Identificar todos os serviços permanentes e componentes auxiliares presentes no Compose.

Configurar logs estruturados JSON nas aplicações e componentes de infraestrutura que possuam suporte adequado.

Cada formato deverá permitir identificar, diretamente ou por metadados associados:

- Timestamp.
- Serviço de origem.
- Severidade.
- Mensagem.

Preservar identificadores de correlação existentes quando permitidos pelos contratos de segurança e privacidade.

Caso algum componente não possua suporte nativo a JSON, documentar a limitação e a alternativa de menor complexidade.

A utilização exclusiva do driver json-file do Docker não comprova que a aplicação produz logs estruturados.

### RF-T35I-09 — Persistência

Preservar as séries temporais do Prometheus e os dados necessários do Grafana durante reinicializações comuns.

Versionar os dashboards e configurações de provisioning.

Definir política de retenção e rotação compatível com os recursos do ambiente.

### RF-T35I-10 — Recuperação e indisponibilidade

A indisponibilidade de um serviço monitorado não deverá impedir a coleta dos demais.

O painel deverá indicar a indisponibilidade sem interpretar ausência de dados como funcionamento normal.

Após recuperação, a coleta deverá retornar automaticamente.

A indisponibilidade do Prometheus ou Grafana não deverá interromper as funcionalidades de negócio do ARGOS.

## 9. Contrato de métricas

### 9.1. Métricas existentes da API

| Métrica | Tipo | Finalidade |
|---|---|---|
| argos_events_accepted_total | Counter | Eventos aceitos |
| argos_alerts_generated_total | Counter | Alertas gerados |
| argos_batches_rejected_total | Counter | Lotes recusados |
| http_server_requests_seconds_count | Counter | Requisições HTTP |
| http_server_requests_seconds_sum | Counter | Duração acumulada das requisições |
| resilience4j_circuitbreaker_state | Gauge | Estado dos circuitos |
| resilience4j_retry_calls_total | Counter | Operações classificadas por resultado de retry |

Confirmar os nomes na versão integrada do backend.

### 9.2. Métricas propostas de Relatórios

| Métrica | Tipo | Unidade |
|---|---|---|
| argos_reports_generated_total | Counter | Relatório |
| argos_reports_generation_seconds | Histogram | Segundos |
| argos_reports_pdf_size_bytes | Histogram | Bytes |

O contador é emitido no worker após a autorização `ready` da API na T48, com PDF
definitivo verificado. A republicação de um recibo concluído não incrementa.
As distribuições reutilizam os nomes existentes e expõem contagem, soma e buckets.
O tamanho é o do PDF definitivo. A duração monotônica cobre consulta dos dados,
resolução das evidências e renderização. O sucesso é observado após autorização
da finalização, quando houve renderização nessa entrega.

A decisão 0312-Q10 é aplicada literalmente. Tamanho e duração ficam disponíveis
em Prometheus, sem painéis provisionados no Grafana e sem campos novos na mensagem.

Não incluir identificadores de relatório, sessão ou usuário como labels.

### 9.3. Métricas de Evidências

Reutilizar os nomes existentes.

Se houver necessidade de complementação, disponibilizar métricas que representem sucesso, falha e duração do processamento efetivo de evidências.

Não criar uma métrica de requisições HTTP fictícia para operações que aconteçam exclusivamente por mensageria.

### 9.4. Métricas do RabbitMQ

Utilizar as métricas oficiais do plugin.

Para RabbitMQ 3.13, avaliar a coleta detalhada da família queue_coarse_metrics.

Métricas esperadas:

- rabbitmq_detailed_queue_messages.
- rabbitmq_detailed_queue_messages_ready.
- rabbitmq_detailed_queue_messages_unacked.

Confirmar compatibilidade com a versão efetivamente utilizada pelo projeto.

### 9.5. Métrica de disponibilidade

Utilizar a métrica up gerada pelo Prometheus.

O valor 1 indica sucesso de coleta e o valor 0 indica falha de coleta.

Essa métrica não substitui os health checks funcionais das aplicações.

## 10. Configuração inicial proposta

| Parâmetro | Valor inicial |
|---|---|
| Intervalo de coleta | 15 segundos |
| Timeout de coleta | 5 segundos |
| Atualização do painel | 15 segundos |
| Retenção Prometheus | 7 dias |
| Limite de armazenamento Prometheus | 2 GB, sujeito a dimensionamento |
| Porta interna Prometheus | 9090 |
| Porta interna Grafana | 3000 |
| Porta interna RabbitMQ Prometheus | 15692 |

Os valores constituem proposta inicial para o ambiente atual.

Validar recursos disponíveis, portas ocupadas, configuração do proxy e convenções vigentes antes de adotá-los.

Utilizar volumes persistentes e prever margem de espaço em disco além do limite de retenção.

## 11. Requisitos não funcionais

### RNF-T35I-01 — Segurança

Prometheus, Grafana e endpoints internos de métricas não deverão ser expostos publicamente sem mecanismo autorizado de acesso.

Não utilizar credenciais padrão em produção.

Não versionar segredos.

Preferir arquivos de segredo ou mecanismos já adotados pelo projeto.

Não depender exclusivamente do Keycloak para coleta de métricas necessárias durante sua indisponibilidade.

### RNF-T35I-02 — Privacidade

Não registrar:

- Senhas.
- Tokens.
- Client secrets.
- Chaves HMAC.
- Cabeçalhos Authorization.
- Dados pessoais desnecessários.
- Conteúdo de evidências.
- Relatórios individuais.
- Informações sensíveis das sessões.

### RNF-T35I-03 — Cardinalidade

Utilizar labels com conjuntos limitados de valores.

Não utilizar identificadores individuais, matrículas, URLs assinadas, UUIDs ou nomes de arquivos como labels de métricas.

### RNF-T35I-04 — Compatibilidade

Preservar a arquitetura, versões estruturais, políticas de mensageria, identidade e segurança existentes.

Não introduzir dependências desnecessárias.

### RNF-T35I-05 — Réplicas

Quando um serviço possuir múltiplas réplicas, o Prometheus deverá coletar cada instância adequadamente.

Não utilizar apenas um endereço balanceado que alterne entre processos e produza contadores inconsistentes.

Preferir descoberta DNS ou mecanismo já adotado pela infraestrutura.

### RNF-T35I-06 — Independência

O sistema de observabilidade não poderá tornar-se dependência obrigatória de inicialização das aplicações monitoradas.

### RNF-T35I-07 — Reprodutibilidade

As configurações deverão ser reproduzíveis em instalação limpa, sem etapas administrativas manuais desnecessárias.

### RNF-T35I-08 — Qualidade

Preservar os testes e análises estáticas existentes em todos os repositórios modificados.

Não reduzir critérios de qualidade.

## 12. Critérios de aceitação

| ID | Critério |
|---|---|
| CA-01 | Prometheus inicia com configuração válida |
| CA-02 | Coleta real da API funciona |
| CA-03 | Coleta real de Evidências funciona |
| CA-04 | Coleta real de Relatórios funciona |
| CA-05 | Coleta real do RabbitMQ funciona |
| CA-06 | Grafana inicia com fonte de dados provisionada |
| CA-07 | Dashboard ARGOS provisionado automaticamente |
| CA-08 | Painel apresenta os quatro componentes |
| CA-09 | Painéis de requisições, erros e latência utilizam dados reais |
| CA-10 | Profundidade das filas exibida individualmente |
| CA-11 | Relatórios efetivamente gerados contabilizados |
| CA-12 | Métricas de tamanho e duração disponíveis no Prometheus |
| CA-13 | Contrato da mensagem preservado conforme 0312-Q10 |
| CA-14 | Logs JSON validados nos serviços do escopo |
| CA-15 | Ausência de dados sensíveis nas métricas e logs |
| CA-16 | Persistência após reinicialização |
| CA-17 | Falha de um alvo não impede coleta dos demais |
| CA-18 | Recuperação automática da coleta |
| CA-19 | Segurança dos endpoints e interfaces administrativas |
| CA-20 | Coleta adequada das réplicas existentes |
| CA-21 | Compose, Prometheus e provisioning validados |
| CA-22 | Testes e análises estáticas locais aprovados |
| CA-23 | Evidências e documentação disponíveis |
| CA-24 | CI remoto aprovado nos repositórios modificados |
| CA-25 | PRs revisados e integração final ao develop da infraestrutura |

## 13. Estratégia de testes

### 13.1. Testes estáticos

- Validação dos arquivos Compose.
- Validação do YAML do Prometheus com promtool.
- Validação do provisioning.
- Validação do JSON do dashboard.
- Validação das expressões PromQL.
- Verificação de portas, redes e imagens.
- Verificação de credenciais indevidamente versionadas.
- Verificação da configuração do RabbitMQ.
- Validação das configurações de logging.

### 13.2. Testes dos serviços

- Exposição de métricas.
- Incremento correto dos contadores.
- Observações de histogramas.
- Preservação da idempotência.
- Logs JSON válidos.
- Ausência de informações sensíveis.
- Regressões dos testes existentes.

### 13.3. Testes de integração

Subir os serviços reais utilizando imagens correspondentes aos commits testados.

Verificar:

- Quatro componentes monitorados.
- Alvos UP no Prometheus.
- Grafana provisionado.
- Requisições HTTP e erros.
- Processamento de evidências.
- Geração real de relatório.
- Tamanho e duração de geração.
- Profundidade das filas e DLQs.
- Persistência.
- Indisponibilidade e recuperação.
- Logs JSON.
- Segurança dos acessos.

Testes com serviços simulados poderão complementar a validação, mas não substituirão a comprovação integrada dos quatro componentes reais.

### 13.4. Testes manuais

Utilizar Insomnia para tráfego da API e operações de negócio.

Utilizar Prometheus para consulta direta das métricas.

Utilizar Grafana para avaliação visual do painel.

Utilizar Docker Compose e RabbitMQ CLI para verificações operacionais.

Não executar testes de carga nesta tarefa.

## 14. Evidências

Registrar:

- Repositório, branch e commit de cada componente.
- Imagens e versões utilizadas.
- Comandos executados.
- Resultado de cada critério.
- Alvos do Prometheus.
- Consultas PromQL.
- Métricas antes e depois de operações reais.
- Capturas do dashboard.
- Profundidade das filas.
- Métricas de relatórios.
- Amostras sanitizadas de logs JSON.
- Resultados dos testes e análises estáticas.
- Pendências e limitações.

Não incluir credenciais, tokens ou dados pessoais nas evidências.

Utilizar os estados PASS, FAIL, BLOCKED e A EXECUTAR.

## 15. Critério de pronto

- Painel apresenta API, Evidências, Relatórios e RabbitMQ.
- Filas individuais são monitoradas.
- Métricas exigidas estão disponíveis.
- Decisão 0312-Q10 respeitada.
- Logs JSON validados.
- Testes e análise estática aprovados.
- CI remoto aprovado.
- PRs auxiliares revisados quando necessários.
- PR da infraestrutura revisado por outra pessoa.
- Integração ao develop da infraestrutura.
- Documentação e evidências atualizadas.

## 16. Histórico

| Versão | Alteração |
|---|---|
| 1.0 | Especificação inicial da T35-infra |
| 1.1 | Entrega local de Compose, painel, métricas de Relatórios e logs documentados |
| 1.2 | Subida padrão em desenvolvimento e produção. Coleta da T22, Grafana via HTTPS, estados explícitos dos alvos e validação em CI. |

## 17. Registro de implementação e validação

- [Contrato de observabilidade, acesso, retenção e logs](../observability.md)
- [Roteiro único de homologação e Insomnia](../../../tests/t35/README.md)
- [Resultados por critério, evidências T42 e ordem de PRs](../../../tests/t35/RESULTADOS.md)

Na entrega histórica 1.1 (PR #59), o ensaio local comprovou scrape de API, RabbitMQ e duas réplicas de Relatórios.
Evidências depende da T22. O fluxo de Relatórios pela interface pública depende
da T27, enquanto a autorização da geração real foi verificada com pedido
sintético válido no projeto isolado. Revisão, CI remoto da T35-infra e integração
estavam pendentes no registro original.

Na revisão 1.2, a API, a T22/T23, a T27 e a T48 foram exercitadas com tráfego
sintético no Compose habitual. O proxy HTTPS e o provisionamento foram validados
em teste automatizado com certificado sintético. O acesso ao servidor publicado e o
aceite do CI remoto são etapas de revisão. [Resultados da revisão](../../../tests/t35/RESULTADOS.md#revisão-12--09122026)
