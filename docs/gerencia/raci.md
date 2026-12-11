# Matriz RACI

Projeto Integrador ARGOS · T44 · 09/12/2026

**R** executa. **A** responde pelo aceite da entrega. **C** é consultado antes do fechamento. **I** recebe a atualização. **R/A** acumula execução e responsabilidade pelo aceite. A aprovação formal do PR segue a revisão por outro integrante.

Distribuímos a execução conforme a Proposta A (`PL-D6`), o Plano de Tarefas e as mudanças que fizemos durante a entrega. O asterisco indica os papéis de aceite, consulta e informação que propomos com base na frente responsável e nas dependências de cada entrega.

| Entrega e tarefas | Murilo | Nathan | Vitor | Ayrton |
| --- | --- | --- | --- | --- |
| Cliente e captura (T01, T10, T11, T18, T19, T24, T25, T31, T32) | R/A* | C* | I* | C* |
| Núcleo da API, participação e eventos (T05, T07, T12–T15, T20, T21, T27, T28, T54) | C* | R/A* | C* | C* |
| Stack, persistência, módulo de evidências, rotinas e auditoria (T49, T06, T23, T29, T52) | C* | C* | R/A* | I* |
| Serviço de Evidências (T22) | R/A* | I* | C* | C* |
| Dashboard e integração visual (T09, T17, T26, T30, T53) | C* | C* | I* | R/A* |
| Serviço de Relatórios e escala (T48, T51, T39) | I* | C* | C* | R/A* |
| Realm, filas, retenção, federação e observabilidade (T02, T08, T33, T35-backend, T35-infra) | C* | C* | R/A* | C* |
| Publicação, domínio, VPS e pedido ao SUAP (T34, T50) | R/A* | I* | C* | I* |
| Vetor HMAC entre cliente e API (T16-client, T16-backend) | R | R/A* | C* | I* |
| Proteção de branches e CI (T03, T40) | R | R | R/A* | R |
| Plano de Testes (T45) | C* | C* | C* | R/A* |
| Carga de infraestrutura LOAD-001 a LOAD-004 (T38) | C* | C* | R/A* | C* |
| Mutação, regressão e consolidação dos resultados (T41, T42) | R (T41) | R (T41) | C* | R/A* |
| Artefatos de gerência (T44) | C* | C* | C* | R/A* |
| Kanban, diário de bordo e retrospectiva (rotina T46) | R | R | R | R/A* |
| Documentação e tag da entrega (T43, T47) | R (T43) | R (T43) | R/A* | R (T43) |

## Aplicação da matriz

- **T34 e T50.** Murilo assume a execução das duas tarefas. Consultamos Vitor pelo trabalho inicial na frente de infraestrutura.
- **T03 e T40.** Cada integrante cuida das próprias issues. Vitor é nosso ponto de aceite conjunto para CI e infraestrutura.
- **T45 e T38.** Ayrton consolida o Plano de Testes. Vitor conduz os ensaios LOAD-001 a LOAD-004 e consulta as frentes para validar as dependências e as evidências.
- **T43 e T47.** Cada frente entrega sua documentação. Vitor responde pela tag conforme o Plano de Tarefas. A lista de pacotes e repositórios está na [EAP](eap.md).

## Fontes

- ARGOS — Plano de tarefas até 06/12, 01/12/2026, pp. 7–16. ARGOS — Cronograma Individual, dezembro/2026, pp. 4–5.
- [Divisão da equipe, PL-D6](../project/decisoes.md#equipe-e-prazos), [T34](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/12), [T50](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/10) e [T46](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/23).
