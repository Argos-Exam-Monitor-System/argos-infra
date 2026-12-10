# T38 • Registro inicial para a T42

O diagnóstico foi registrado em 08/12/2026. [Issue #18](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/18) · [SPEC-018](../../docs/infra/specs/018-testes-carga-load-001-004.md) · [T42](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/21).

## Bases conferidas

| Repositório | Checkout inspecionado | Referência observada |
|---|---|---|
| argos-infra | `feature/testes-carga-load-001-004` `d370599` | `develop` e `origin/develop` `3d5364d` |
| argos-backend | `develop` `052572a` | `origin/develop` `052572a` |
| argos-dashboard | `develop` `0fe8b72` | `origin/develop` `0fe8b72` |
| argos-client | `develop` `906dcb4` | `origin/develop` `906dcb4` |
| argos-evidence | `develop` `92eda3c` | `origin/develop` `92eda3c` |
| argos-report | `develop` `b3f1c24` | `main` local `efc14d9`. Referência remota disponível localmente `origin/main` `6fac9e9`, dez commits à frente da `main` local. |

A consulta autenticada à issue #18 foi concluída após o início da implementação. A especificação e o pedido anexado foram consultados antes da edição, e a issue confirmou o escopo usado.

As referências `origin/*` acima são as que estavam armazenadas nos clones. A árvore de trabalho de cada componente continuou em sua branch. O resultado de cada execução identifica o checkout existente na hora e as imagens visíveis no Compose. Os checkouts descrevem as fontes disponíveis. Para vincular um resultado ao processo que atendeu as chamadas, use os serviços iniciados a partir dessas revisões e registre qualquer diferença.

| Dependência | Evidência disponível |
|---|---|
| T34 | Issue #12 fechada. A implementação `de20753` está na história de `develop`. A T38 usa a composição de desenvolvimento. [T34](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/12) |
| T35-backend | Merge `e58ac6e` (#52) integrado ao `develop`. O scraper preserva `X-API-Key`. |
| T35-infra | Merge `cf03623` (#59) integrado. O arquivo padrão de scrape usa nomes da rede Compose. O complemento opcional da T38 coleta dos processos de desenvolvimento em loopback. |
| T16 | Merge backend `5b02d59` (#39). O k6 confere os três casos e os bytes canônicos do [vetor oficial](../../docs/project/contratos/vetor-hmac.json). |
| T22 / T23 | T22 integrada ao `develop` de Evidências em `92eda3c` (#8). T23 continua aberta. [T23](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/15) |
| T27 / T48 | API de Relatórios integrada em `0507084` (#51). Worker e reserva integrados à `main` de Relatórios via `668a519` (#10), incluído em `efc14d9`. A ref `origin/main` `6fac9e9` inclui a correção #14 de tratamento de falhas da reserva. O commit `8070263` com métricas específicas foi integrado ao `develop` por `1832274`. As refs `main` e `origin/main` consultadas não contêm esse commit. |
| T42 | Issue #21 aberta. Os resultados e o consolidado gerado são insumos para o relatório. [T42](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/21) |

## Bloqueios e lacunas externos

| Repositório e ponto | Comportamento e evidência | Caso e encaminhamento |
|---|---|---|
| argos-backend `contract/evidence/EvidenceController.java`, `develop` `052572a` | A rota está anotada com `@ExampleContract` e devolve um JPEG de 1×1. A busca no código não encontrou um consumidor de `api.evidencias.recebidas` na implementação atual. | LOAD-003 mantém resultados do pico. A validação do JPEG persistido fica bloqueada até a T23 ligar o recibo ao evento e expor o objeto real com autorização. |
| argos-backend `Presence.java`, `PresenceScheduler.java` e `ConnectionDisconnector.java`, `develop` `052572a` | O código exige `now.isAfter` do vencimento e agenda a verificação a cada 1 s. O instante declarado no evento é o vencimento teórico. A mudança de estado acontece na transação da verificação. | LOAD-002 mede a mudança efetiva sem usar o instante teórico como prova. Se o ensaio confirmar atraso, a equipe deve alinhar o agendamento da transição ao limite oficial e repetir o cenário. |
| argos-report `pom.xml` e `src/main/resources/application.properties`, refs `main` | Actuator habilitado. O histórico de `main` disponível não contém a instrumentação específica implementada em `8070263`. | LOAD-004 coleta as métricas que estiverem expostas e mede geração, tamanho e falhas pelos estados e PDFs. Para métricas específicas da T35, disponibilize a instrumentação na referência executada e registre o commit. |
| argos-client `crates/argos-client/src/demo.rs`, `develop` `906dcb4` | Cliente observado ainda remete coleta e heartbeat reais à T24. Frequência de lote não encontrada na referência do cliente. | LOAD-001/002/004 usam o perfil finito documentado de 10 s e um evento por lote. Alinhe o perfil quando houver uma cadência oficial no cliente. |
| argos-infra `keycloak/realms/argos-dev.json` | O client já mapeia `matricula`, mas o realm versionado não define esse campo no perfil gerenciado. O Keycloak 26 pode descartar atributos que não constam no perfil. | A preparação verifica a definição gerenciada e orienta configurá-la no realm de desenvolvimento. |
| Serviço local | A consulta autorizada `docker compose ps --all` retornou sem serviços para este projeto. O Chromium via Playwright também não estava disponível no Python local. | Smoke a executar no ambiente habitual depois da reserva, da inicialização dos serviços e da preparação. |

## Evidências e resultados

| Caso | Estado inicial | Registro |
|---|---|---|
| Smoke | A EXECUTAR | Prontidão local indisponível na validação inicial. |
| LOAD-001 | A EXECUTAR | Conferir 50 clientes, 30 min, perda zero e p95 visual ≤ 2 s. |
| LOAD-002 | A EXECUTAR | Conferir 3 × 50, perda zero e desconexão ≤ 15 s. |
| LOAD-003 | A EXECUTAR | O critério de evidências está **BLOCKED** na revisão de backend observada. |
| LOAD-004 | A EXECUTAR | Conferir 51 pedidos distintos, estados assíncronos, PDFs e responsividade durante a geração. |
| NFR-19 | A EXECUTAR | Requer evidência temporal de aceitação anterior à persistência. |
| NFR-30 | A EXECUTAR | Requer quantidade de participantes reais e integridade em LOAD-001 e LOAD-002. |

As verificações abaixo foram executadas em 08/12/2026.

- `bash carga/check.sh` passou com oito testes Python, inspeção estática do workload e um teste k6 com os três casos do vetor T16, sequência, escopo de destinos e associação dos VUs. Os testes fizeram zero requisições.
- `docker compose config --quiet`, a validação da composição com o complemento opcional e o `promtool` v3.5.5 passaram. A execução do promtool usou a imagem local e rede desabilitada.
- `bash carga/resultados.sh` exibiu os casos sem execuções registradas. ShellCheck fica disponível no job de CI e não estava instalado localmente. CI remoto e revisão continuam pendentes.

Para o Relatório de Resumo de Teste, execute `bash carga/resultados.sh` e reúna os IDs das execuções referenciadas. Use os arquivos `resultado.json` para registrar ambiente, critérios, observações e incidentes. Sem execução registrada, mantenha o caso em `A EXECUTAR`. Quando um critério tiver sido medido e falhar, inclua o resultado e a evidência relevante. Quando uma dependência impedir a medição, registre `BLOCKED` e o ponto de integração.

## Proposta de revisão

**Commit sugerido** `test: implementar testes de carga LOAD-001 a LOAD-004`

**Título do PR** `[Testes] Implementar LOAD-001 a LOAD-004 no ambiente local do ARGOS`

**Descrição**

> Entrega os cenários k6 da T38, preparação de identidades com PKCE, validação do HMAC T16, observação visual do Dashboard e reconciliação restrita às sessões sintéticas. Inclui coleta de filas, integração opcional da observabilidade para processos no host Linux e consolidado para T42.
>
> A validação local cobriu os helpers, o vetor oficial e a configuração da infraestrutura. Para o aceite, execute o smoke e os quatro casos conforme o roteiro em `carga/README.md`. O critério de evidências do LOAD-003 depende da implementação da T23 no backend. Relaciona-se a #18 e #21.
