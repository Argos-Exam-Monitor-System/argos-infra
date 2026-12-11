# Estrutura Analítica do Projeto

Projeto Integrador ARGOS · T44 · 09/12/2026

Organizamos a entrega do ARGOS em três níveis. No **nível 1** está o sistema integrado para acompanhamento de avaliações presenciais. No **nível 2** estão as entregas da equipe. No **nível 3** estão os pacotes de trabalho, vinculados às issues do plano. Acompanhamos os papéis, as datas e as dependências pela [RACI](raci.md) e pelo [cronograma](cronograma.md).

## 1.1 Aplicação

| Pacote | Resultado esperado | Tarefas e issues |
| --- | --- | --- |
| 1.1.1 Cliente para avaliações | Cliente autenticado e instalado, com captura, envio assíncrono e proteção do processo. | [T01](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/4), [T10](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/6), [T11](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/7), [T18](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/9), [T24](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/12), [T25](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/13), [T31](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/11), [T32](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/15) |
| 1.1.2 API de sessões e participação | Contrato publicado, autenticação e autorização por perfil, presets, sessão, ingresso e troca de computador. | [T05](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/6), [T07](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/7), [T12](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/10), [T13](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/11), [T14](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/13), [T54](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/28) |
| 1.1.3 Eventos e supervisão na API | Presença e integridade dos eventos, alertas ao vivo, histórico, auditoria e solicitação de relatórios. | [T15](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/14), [T20](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/17), [T21](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/18), [T27](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/22), [T28](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/23), [T52](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/27) |
| 1.1.4 Dashboard | Telas de sessão, sala de espera, acompanhamento ao vivo, histórico, coordenação e relatórios, com acesso conforme o perfil. | [T09](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/issues/10), [T17](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/issues/11), [T26](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/issues/12), [T30](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/issues/14) |

## 1.2 Infraestrutura e publicação

| Pacote | Resultado esperado | Tarefas e issues |
| --- | --- | --- |
| 1.2.1 Identidade e ambiente público | Realm versionado, domínio e máquina preparados, federação institucional e publicação HTTPS. | [T02](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/6), [T50](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/10), [T34](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/12), [T33](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/14) |
| 1.2.2 Persistência e mensageria | Stack do backend, modelo relacional, filas com DLQ e armazenamento de objetos com retenção. | [T49](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/8), [T06](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/9), [T08](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/11) |
| 1.2.3 Observabilidade | Métricas da API e monitoração de serviços e filas em Prometheus e Grafana. | [T35-backend](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/20), [T35-infra](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/15) |

## 1.3 Integração ponta a ponta

| Pacote | Resultado esperado | Tarefas e issues |
| --- | --- | --- |
| 1.3.1 Integridade e evidências | Vetor HMAC exercitado nos dois lados. Evidências capturadas, armazenadas e associadas ao alerta no fluxo integrado. | [T16-client](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/8), [T16-backend](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/12), [T22](https://github.com/Argos-Exam-Monitor-System/argos-evidence/issues/1), [T23](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/15), [T29](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/19) |
| 1.3.2 Geração assíncrona de PDF | Serviço de Relatórios consome pedidos e gera PDFs com dados da API. O fluxo ponta a ponta une pedido, processamento, consulta e download. | [T48](https://github.com/Argos-Exam-Monitor-System/argos-report/issues/1), [T51](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/16), [T27](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/22), [T30](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/issues/14) |

## 1.4 Qualidade e entrega

| Pacote | Resultado esperado | Tarefas e issues |
| --- | --- | --- |
| 1.4.1 Repositórios e CI | Proteção de branches e verificações automáticas por repositório. | T03 e T40 por repositório. [Cliente T03](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/5) e [T40](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/14), [Backend T03](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/5) e [T40](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/21), [Dashboard T03](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/issues/9) e [T40](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/issues/13), [Evidências T03](https://github.com/Argos-Exam-Monitor-System/argos-evidence/issues/2) e [T40](https://github.com/Argos-Exam-Monitor-System/argos-evidence/issues/3), [Relatórios T03](https://github.com/Argos-Exam-Monitor-System/argos-report/issues/2) e [T40](https://github.com/Argos-Exam-Monitor-System/argos-report/issues/3), [Infra T03](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/7) e [T40](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/16) |
| 1.4.2 Validação | Cenários preparados, validação integrada, testes de sistema, carga, mutação e regressão com evidências. | [T19](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/10), [T45](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/9), [T53](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/issues/17), [T38](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/18), [T39](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/19), [T41-client](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/16), [T41-backend](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/24), [T41-dashboard](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/issues/15), [T41-evidence](https://github.com/Argos-Exam-Monitor-System/argos-evidence/issues/4), [T41-report](https://github.com/Argos-Exam-Monitor-System/argos-report/issues/4), [T42](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/21) |
| 1.4.3 Documentação e publicação | READMEs e ADRs revisados, artefatos de gerência, rotina de registro e tag v1.0 nos seis repositórios. | [T43-client](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/17), [T43-backend](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/25), [T43-dashboard](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/issues/16), [T43-evidence](https://github.com/Argos-Exam-Monitor-System/argos-evidence/issues/5), [T43-report](https://github.com/Argos-Exam-Monitor-System/argos-report/issues/5), [T43-infra](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/22), [T44](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/13), [T46](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/23), [T47](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/24) |

## Limites da entrega

Entregamos os relatórios de incidentes e de resumo de testes pela T42. Para esta versão do ARGOS, seguimos os limites de `PL-fora`, que também se aplicam à T31. O serviço auxiliar de rede e a visualização de tela ao vivo ficam fora da entrega.

## Fontes

- ARGOS — Plano de tarefas até 06/12, 01/12/2026, pp. 5–14.
- [Declaração de Escopo](../project/requisitos/escopo.md), [Arquitetura](../project/arquitetura/README.md) e [Registro de decisões](../project/decisoes.md).
