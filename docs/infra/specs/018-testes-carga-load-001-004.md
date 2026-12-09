# SPEC-018 — Testes de carga LOAD-001 a LOAD-004

## 1. Identificação

| Campo | Valor |
|---|---|
| Issue | argos-infra#18 |
| Tarefa | T38 |
| Sprint | 8 |
| Estimativa | 4 SP |
| Frente | Qualidade |
| Status | EM TESTES |
| Branch | feature/testes-carga-load-001-004 |
| Dependência formal | argos-infra#12 — T34 |
| Ferramenta | k6 |
| Diretório | carga/ |
| Evidências | carga/resultados/ |

## 2. Contexto

O ARGOS deve suportar sessões de avaliação com até 50 participantes e três sessões simultâneas, totalizando 150 participantes.

Durante as sessões, os clientes enviam heartbeats e lotes de eventos assinados. A API recebe essas operações, encaminha processamento assíncrono e disponibiliza atualizações ao Dashboard.

Os serviços de Evidências e Relatórios realizam operações especializadas utilizando mensageria e armazenamento.

A T38 estabelece testes reproduzíveis para avaliar o comportamento integrado do sistema sob a carga prevista no Plano de Testes.

## 3. Objetivo

Medir a capacidade, integridade, latência e comportamento assíncrono do ARGOS mediante os cenários LOAD-001, LOAD-002, LOAD-003 e LOAD-004.

Produzir evidências para NFR-19, NFR-30 e para o Relatório de Resumo de Teste da T42.

## 4. Referências

- Issue argos-infra#18.
- Issue argos-infra#12 — T34.
- Plano de Testes ARGOS v5.6.
- Estratégia de Testes vigente.
- T16 — Contrato de eventos assinados e vetor HMAC.
- T35-backend — Métricas e Resilience4j.
- T35-infra — Prometheus e Grafana.
- T22 — Serviço de Evidências.
- T27 — Fluxo de relatórios.
- T48 — Reserva e finalização de relatórios.
- T42 — Relatório de Resumo de Teste.
- PD-15 e decisão 0312-Q11.
- Decisão 007-R-02, de 04/12/2026.
- docs/project/contratos/identidade.md.
- Contratos oficiais de sessões, participações, eventos, evidências e relatórios.
- Documentação oficial do k6.

## 5. Escopo

- Scripts k6 em carga/.
- Provisionamento de identidades fictícias de desenvolvimento.
- Autenticação Authorization Code com PKCE S256.
- Criação de sessões e ingresso de participantes.
- Aprovação de participações conforme contrato.
- Heartbeats e envio de lotes assinados.
- Validação do vetor HMAC da T16.
- Execução dos quatro cenários de carga.
- Medição da latência de atualização do Dashboard.
- Medição de desconexão automática.
- Reconciliação de eventos aceitos e persistidos.
- Monitoramento de filas.
- Validação de alertas e evidências.
- Geração concorrente de relatórios.
- Registro de resultados para a T42.
- Validação estática e testes dos scripts no CI.

## 6. Fora do escopo

- LOAD-005 e LOAD-006 — T32.
- LOAD-007 — T39.
- Comparação de escalabilidade entre uma e três instâncias de Relatórios.
- Testes de carga no ambiente de produção.
- Testes contra o domínio publicado do ARGOS.
- Alterações de autenticação para simplificar a carga.
- Substituição de serviços por mocks no aceite oficial.
- Redesenho dos módulos de negócio.
- Refatorações motivadas exclusivamente por conveniência dos scripts.
- Correção automática de defeitos em outros repositórios.

## 7. Ambiente de execução

### 7.1. Desenvolvimento habitual

Os testes oficiais deverão ser realizados contra o ambiente normal de desenvolvimento do ARGOS.

Utilizar:

- Docker Compose habitual de desenvolvimento.
- PostgreSQL real.
- RabbitMQ real.
- MinIO real.
- Keycloak local com realm argos-dev.
- API real.
- Dashboard real.
- Serviços de Evidências e Relatórios reais.
- Prometheus e Grafana da T35, quando disponíveis.

Não criar um Compose exclusivo de carga como condição obrigatória para executar a T38.

Se a composição habitual ainda não disponibilizar algum serviço necessário, identificar a lacuna e propor integração reutilizável no ambiente de desenvolvimento, preservando a arquitetura vigente.

Não utilizar compose.prod.yaml para iniciar indiscriminadamente serviços ou configurações de produção.

### 7.2. Identificação das versões

Registrar os repositórios, commits, branches, imagens e configurações utilizados.

Bases de referência:

- Infraestrutura: develop.
- Backend: develop.
- Evidências: develop.
- Dashboard: develop.
- Cliente: develop.
- Relatórios: main, enquanto corresponder à versão mais atualizada.

Caso alguma dependência ainda esteja em PR, identificar explicitamente sua versão.

### 7.3. Segurança operacional

Executar carga exclusivamente em ambiente local autorizado.

Restringir os scripts a endpoints locais de desenvolvimento, sem seguir redirecionamentos para ambientes externos.

Não executar cargas automaticamente contra serviços compartilhados.

Utilizar dados fictícios exclusivos de cada execução.

Não modificar sessões preexistentes.

Não apagar bancos, volumes ou filas para preparar os testes.

## 8. Preparação das identidades

Disponibilizar contas fictícias suficientes para os cenários.

- Três professores de carga, ou quantidade compatível com o contrato vigente.
- Cento e cinquenta participantes distintos.
- Matrículas sintéticas únicas.
- Identidades e computadores simulados distintos.

O provisionamento deverá ser idempotente, limitado ao realm argos-dev e ao conjunto de usuários criados pela T38.

Não alterar usuários existentes.

Não importar ou sobrescrever integralmente um realm já inicializado.

Não criar usuários em produção.

## 9. Autenticação

Os participantes simulados deverão obter tokens reais do Keycloak local utilizando:

- Client argos-client.
- Authorization Code.
- PKCE S256.
- Redirect URI autorizada pelo realm vigente.

Os professores utilizarão o client argos-dashboard.

Validar o contrato de identidade, incluindo o emissor, azp, papéis e validade dos tokens.

A obtenção dos tokens poderá ser realizada em uma etapa de preparação anterior à fase medida.

Quando necessário, renovar tokens pelo fluxo permitido e documentado.

Não habilitar Direct Access Grants.

Não utilizar Password Grant, Client Credentials como substituição de identidade de participante ou tokens fabricados.

Armazenar credenciais, tokens, refresh tokens e chaves HMAC somente em arquivos locais privados ou memória.

Não incluir esses dados no Git ou nos resultados.

## 10. Simulação dos clientes

Cada usuário virtual representa um participante específico.

O estado de cada cliente deverá incluir:

- Identidade.
- Sessão.
- Participação.
- Conexão.
- Credenciais da prova.
- Sequência de eventos.
- Chave HMAC.
- Versão da blacklist.

Utilizar as rotas reais do ARGOS.

Executar ingresso, aprovação, heartbeat e envio de eventos conforme o contrato vigente.

A cadência de heartbeat deverá respeitar o intervalo oficial de 3 a 5 segundos, salvo atualização documentada no Plano 5.6.

A frequência dos lotes, quantidade de eventos por lote e composição dos eventos deverão ser extraídas do contrato e do comportamento do cliente real.

Caso algum parâmetro não esteja definido, utilizar valor documentado, configurável e tecnicamente justificado.

Não gerar tráfego ilimitado.

Garantir que atrasos em uma operação não sejam ocultados por redução silenciosa da frequência planejada.

## 11. Assinatura HMAC

Reproduzir exatamente o vetor oficial da T16.

Validar:

- Algoritmo.
- Codificação da chave.
- Serialização canônica.
- Campos assinados.
- Ordem dos campos.
- Representação de timestamps.
- Sequência.
- Codificação da assinatura.

Antes da execução de carga, o script deverá passar no vetor oficial.

Não criar chaves arbitrárias no lugar das credenciais reais retornadas pela API.

Reenvios idempotentes deverão preservar a identidade e assinatura do evento conforme o contrato.

## 12. Cenários

### 12.1. LOAD-001 — Sessão cheia

Preparar uma sessão com 50 participantes aprovados e ativos.

Manter a carga efetiva por 30 minutos, sem contabilizar o provisionamento inicial como parte dessa duração.

Executar heartbeats e lotes de eventos válidos.

Monitorar:

- Clientes efetivamente ativos.
- Heartbeats.
- Eventos produzidos.
- Eventos aceitos.
- Eventos persistidos.
- Falhas.
- Latência HTTP.
- Latência até a atualização visual do Dashboard.
- Profundidade das filas.

Critérios:

- 50 participantes distintos durante a janela prevista.
- Ausência de perda de eventos.
- p95 da latência até a Dashboard menor ou igual a 2 segundos.
- Ausência de falhas de infraestrutura que invalidem a execução.

### 12.2. LOAD-002 — Sessões simultâneas

Preparar três sessões independentes, com 50 participantes em cada sessão.

Manter 150 participantes ativos simultaneamente.

Executar heartbeats e eventos válidos.

Interromper os heartbeats de participantes selecionados, em fase documentada de verificação de desconexão.

Não enviar saída voluntária para simular ausência de heartbeat.

Medir o tempo entre o último heartbeat aceito e a sinalização de desconexão pelo backend.

Registrar separadamente a atualização observada no Dashboard.

Critérios:

- Três sessões simultâneas.
- 50 participantes por sessão durante a fase de carga.
- Ausência de perda de eventos.
- Desconexão automática dentro do limite oficial de 15 segundos.

A duração da fase sustentada deverá seguir o Plano 5.6. Se não estiver definida, adotar parâmetro de ensaio explícito, sem apresentá-lo como requisito oficial.

### 12.3. LOAD-003 — Pico de alertas

Preparar uma sessão com os participantes exigidos pelo Plano de Testes, utilizando inicialmente 50 participantes se não houver outra definição.

Utilizar um item real do catálogo de blacklist em um preset de teste.

Produzir eventos válidos e assinados que representem a abertura simultânea do item pelos clientes simulados.

Não alterar a blacklist de sessões preexistentes.

Utilizar uma barreira de início para coordenar o pico.

Registrar a dispersão temporal efetivamente observada.

Quando o contrato exigir evidência de captura, utilizar arquivo sintético válido e o fluxo real de upload, assinatura, armazenamento e notificação.

Critérios:

- Pico produzido conforme a configuração planejada.
- Fila absorve os eventos.
- Ausência de perda.
- Alertas esperados persistidos.
- Evidências exigidas persistidas e verificáveis.
- Filas drenadas após o processamento.

Não exigir crescimento artificial da fila se os consumidores processarem o pico imediatamente.

### 12.4. LOAD-004 — Relatórios concorrentes

Preparar uma sessão concluída com 50 participantes e dados de monitoramento válidos.

Solicitar:

- 50 relatórios individuais.
- Um relatório geral.

Utilizar a API pública de negócio e as operações autorizadas ao professor.

Registrar a concorrência e a janela de envio efetivas.

Não inserir diretamente pedidos de relatório no banco para substituir a solicitação real.

Não publicar conclusões artificiais no RabbitMQ.

Acompanhar a geração assíncrona até os estados finais previstos pelo contrato.

Verificar cada artefato e sua associação correta.

Medir a responsividade do Dashboard durante a geração.

Critérios:

- 51 solicitações distintas aceitas conforme contrato.
- 50 relatórios individuais e um geral concluídos.
- Relatórios efetivamente gerados e disponíveis.
- Geração em segundo plano.
- Dashboard responsiva.

Caso o Plano 5.6 não estabeleça limite quantitativo de responsividade para este cenário, registrar latência, falhas e critérios operacionais propostos sem inventar requisito oficial.

## 13. Requisitos de medição

### 13.1. Integridade dos eventos

Registrar separadamente:

- Eventos únicos produzidos.
- Eventos submetidos.
- Eventos aceitos.
- Eventos rejeitados.
- Reenvios.
- Duplicatas.
- Eventos persistidos.
- Eventos não reconciliados.

Utilizar identificadores de evento e conexão, ou chave equivalente definida no contrato, para reconciliar os conjuntos.

Não utilizar exclusivamente a quantidade de respostas HTTP 202 como comprovação de persistência.

Consultar os registros de negócio por API autorizada ou consulta de banco somente leitura, restrita às sessões sintéticas da execução.

Após a carga, aguardar a drenagem das filas em uma janela limitada.

Uma execução incompleta ou sem evidência suficiente não poderá ser aprovada apenas porque o k6 terminou.

### 13.2. Latência do Dashboard

Medir o intervalo entre o recebimento do evento pela API e sua representação visual no Dashboard real.

Utilizar correlação verificável e relógios compatíveis.

Registrar:

- Quantidade de amostras válidas.
- Amostras não observadas.
- p50.
- p95.
- p99.
- Máximo.
- Método de cálculo.
- Incerteza de medição.

O p95 deverá ser menor ou igual a 2 segundos no cenário de 50 participantes.

Não excluir silenciosamente eventos atrasados ou nunca exibidos.

Caso apenas o horário de envio pelo cliente esteja disponível, registrar a medição como aproximação conservadora de ponta a ponta, sem confundi-la com o timestamp de recebimento da API.

Latência HTTP, entrega de evento ao navegador e renderização visual são medidas distintas.

### 13.3. Desconexão

Medir o tempo desde o último heartbeat aceito até a sinalização automática de desconexão.

O limite oficial é de 15 segundos.

Registrar separadamente a latência de propagação até o Dashboard.

Não utilizar configurações que desativem ou adiem artificialmente os verificadores de presença.

### 13.4. Filas

Monitorar:

- Mensagens prontas.
- Mensagens não confirmadas.
- Profundidade total.
- Pico por fila.
- Tempo de drenagem.
- DLQs.

Reaproveitar as métricas da T35.

Considerar que o intervalo de scrape pode deixar de observar picos muito curtos. Complementar a análise com coleta autorizada do estado das filas quando necessário.

Não purgar filas.

### 13.5. Relatórios

Monitorar:

- Solicitações aceitas.
- Relatórios distintos concluídos.
- Relatórios com falha.
- Duração da geração.
- Tamanho dos artefatos.
- Profundidade da fila.
- Responsividade da API e Dashboard.

Utilizar as métricas operacionais da T35 como complemento, não como substituição da verificação dos estados persistentes.

### 13.6. Desacoplamento

Comprovar que a aceitação de eventos não depende do processamento imediato.

Utilizar evidência temporal do fluxo assíncrono ou ensaio controlado com o consumidor temporariamente indisponível.

Qualquer interrupção deverá ocorrer somente no ambiente local exclusivo, com autorização explícita e restauração garantida.

Não interromper serviços compartilhados.

## 14. Requisitos não funcionais

- Preservar autenticação e autorização.
- Preservar contratos de mensageria.
- Utilizar carga finita e limites explícitos.
- Impedir execução acidental contra produção.
- Registrar a capacidade real da máquina utilizada.
- Evitar gargalos causados pelo próprio gerador de carga.
- Preservar dados de desenvolvimento não relacionados.
- Não versionar segredos.
- Não coletar imagens ou informações de pessoas reais.
- Garantir reprodução dos resultados.
- Preservar os checks existentes do CI.

## 15. Critérios de aceitação

| ID | Critério |
|---|---|
| CA-01 | Scripts organizados em carga/ |
| CA-02 | Execução no ambiente habitual de desenvolvimento |
| CA-03 | Configuração, versões e dependências registradas |
| CA-04 | Identidades fictícias únicas e suficientes |
| CA-05 | Autenticação Authorization Code com PKCE |
| CA-06 | Vetor HMAC da T16 validado |
| CA-07 | Ingresso, heartbeat e lotes válidos |
| CA-08 | LOAD-001 executado com 50 clientes por 30 minutos |
| CA-09 | Ausência de perda de eventos em LOAD-001 |
| CA-10 | p95 da Dashboard menor ou igual a 2 segundos |
| CA-11 | LOAD-002 executado com três sessões de 50 participantes |
| CA-12 | Ausência de perda em LOAD-002 |
| CA-13 | Desconexão automática dentro de 15 segundos |
| CA-14 | LOAD-003 executado com pico de alertas |
| CA-15 | Eventos, alertas e evidências persistidos |
| CA-16 | LOAD-004 executado com 50 relatórios individuais e um geral |
| CA-17 | Relatórios concluídos e Dashboard responsiva |
| CA-18 | NFR-19 comprovado |
| CA-19 | NFR-30 comprovado |
| CA-20 | Resultados registrados em carga/resultados/ |
| CA-21 | Ausência de segredos nos resultados |
| CA-22 | Testes dos scripts e análise estática aprovados |
| CA-23 | Casos oficiais vinculados à T42 |
| CA-24 | CI remoto aprovado |
| CA-25 | PR revisado e integrado ao develop |

## 16. Estratégia de testes

### Testes dos scripts

- Validação do vetor HMAC.
- Validação de parâmetros.
- Associação de VUs às identidades.
- Controle de sequência.
- Reconciliação de eventos.
- Cálculo de percentis.
- Tratamento de falhas e timeouts.
- Proteção contra execução fora do ambiente local.
- Sanitização dos resultados.

### Smoke test

Executar uma carga reduzida com duas contas e duração curta antes dos cenários oficiais.

O smoke test verifica a preparação, autenticação, assinatura, ingestão e observação.

Não substitui LOAD-001 a LOAD-004.

### Testes oficiais

Executar os quatro cenários com os parâmetros reais do Plano 5.6.

Realizar os testes sequencialmente, salvo concorrência expressamente exigida dentro de um cenário.

Preservar a independência dos resultados.

## 17. CI

Integrar as validações ao workflow vigente de infraestrutura.

Preservar validate-infrastructure.

Executar validações estáticas, testes de helpers, vetor HMAC, verificações de segurança e smoke tests adequados à capacidade do runner.

Não executar automaticamente a carga oficial de 30 minutos em cada PR.

Não utilizar endpoints de produção ou credenciais reais no CI.

Distinguir CI aprovado de aceite de desempenho aprovado.

## 18. Evidências

Registrar em carga/resultados/:

- Identificador da execução.
- Data e ambiente.
- Hardware.
- Versões dos serviços.
- Versão do k6.
- Configuração do cenário.
- Quantidade de participantes ativos.
- Resultados HTTP.
- Reconciliação de eventos.
- Latência do Dashboard.
- Desconexão.
- Estado das filas.
- Relatórios.
- Limitações.
- Resultado de cada caso.
- Referências para a T42.

Não incluir tokens, senhas, chaves HMAC, conteúdo pessoal ou arquivos privados.

Utilizar PASS, FAIL, BLOCKED e A EXECUTAR.

## 19. Critério de pronto

- Scripts executáveis contra o ambiente habitual.
- Casos LOAD-001 a LOAD-004 registrados.
- NFR-19 e NFR-30 avaliados.
- Evidências disponíveis em carga/resultados/.
- Casos marcados somente quando comprovados.
- Testes e análise estática verdes.
- PR revisado por outra pessoa.
- Integração ao develop.

Dependências indisponíveis deverão produzir BLOCKED, não aprovação artificial.

## 20. Implementação e validação inicial

Os comandos, os parâmetros de carga e a configuração habitual estão no [roteiro da T38](../../../carga/README.md). As revisões de referência, os bloqueios e o registro para a T42 estão em [carga/resultados](../../../carga/resultados/README.md).

A validação estática conferiu o vetor oficial da T16, oito testes de helpers, o workload k6 v2.4.0 e a configuração opcional de observabilidade local. A consulta ao Compose local retornou sem serviços. Smoke, LOAD-001 a LOAD-004, NFR-19, NFR-30, CI remoto e revisão continuam pendentes. O critério de evidências do LOAD-003 está bloqueado na revisão consultada do backend pela T23. A issue #18 permanece aberta.

## 21. Histórico

| Versão | Alteração |
|---|---|
| 1.0 | Especificação inicial da T38 |
| 1.1 | Roteiro implementado, validação estática e diagnóstico para a T42 |
