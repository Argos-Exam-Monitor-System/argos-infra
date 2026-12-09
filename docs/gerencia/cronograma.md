# Cronograma das seis sprints

Projeto Integrador ARGOS · T44 · 09/12/2026

Planejamos as sprints 4 a 9 com um marco por dia. Para cada marco, definimos o resultado que precisamos demonstrar e acompanhamos a execução pelas issues, pelos PRs e pelas evidências de integração.

| Sprint e data | Marco e tarefas da baseline | Dependência e saída observável |
| --- | --- | --- |
| 4 · 01/12/2026 | Base de código, realm, Boot 4.x, contrato da API e segurança. T01, T02, T03, T05, T07, T09, T10, T40-client, T40-dashboard, T45, T49, T50. | Realm disponível, contrato Swagger publicado e permissões básicas conferidas. T07 depende de T02 e T49. T50 estava prevista para liberar domínio e máquina. |
| 5 · 02/12/2026 | Banco e filas, sessões na API e captura de processos e janelas. T06, T08, T11, T12, T13, T16-client, T16-backend, T22, T48 e demais T40. | Banco migrado e serviços de mensageria disponíveis. A API cria uma sessão com código e o cliente reconhece processos e janelas. T48 depende de T06 e T08 para a primeira versão. |
| 6 · 03/12/2026 | Ingresso, aprovação, sala de espera e publicação do sistema. T14, T15, T17, T18, T19, T23, T31, T34, T44 e início da T51. | Participante pede ingresso e o professor aprova no Compose. T17 depende de T12 e T14. O marco de publicação prevê HTTPS e acesso ao sistema. A T44 entra em revisão. |
| 7 · 04/12/2026 | Alerta com print ao vivo, SUAP e observabilidade. T20, T21, T24, T25, T26, T29, T33, T35-backend, T35-infra e entrega da T51. | Cliente envia evento e print, a dashboard mostra a evidência e o ambiente coleta métricas. T26 depende de T21, T25 depende de T22 e a federação depende de T02, T34 e T50. Aplicar a contingência SUAP conforme PL-D5. |
| 8 · 05/12/2026 | Relatórios, coordenação, auditoria, cliente e carga. T27, T28, T30, T32, T38, T39, T52, T53 e T54. | Professor pede e baixa PDF e a coordenação consulta conforme o perfil. T30 depende de T27 e T28. T39 usa T48 e T35-infra, com o fluxo público apoiado em T27. Evidências de carga registradas. |
| 9 · 06/12/2026 | Mutação, relatórios de teste, documentação e tag da entrega. T41, T42, T43 e T47. | Resultados e documentação passam por revisão. T42 consolida a T41 e T47 depende da T43 nos seis repositórios. Retrospectiva prevista pela rotina T46. |

## Correções e apresentação

- **07 a 10/12/2026** · Nossa prioridade é corrigir bloqueios no ingresso, no alerta com print e na solicitação e no download do PDF, reexecutar as regressões afetadas e preparar a demonstração.
- **11/12/2026** · Na apresentação, vamos demonstrar os perfis, a sessão com alerta e evidência, o relatório assíncrono, a mensageria e o armazenamento, a auditoria e a observabilidade. Também vamos apresentar as evidências de testes e CI.

## Marcos que exigem leitura conjunta das fontes

- **T09 e T48.** Prazos de desenvolvimento de 01 e 02/12 na baseline. O Cronograma Individual prevê validação da T09 após T13 em 02/12. Para T48, prevê integração com T51 em 04/12 e verificação do pedido público após T27 em 05/12.
- **T34 e T50.** Transferimos a responsabilidade de Vitor para Murilo e preservamos as datas do plano original. Registramos na [T34](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/12) a evidência de HTTPS em 06/12, depois do marco planejado para 03/12.
- **T31.** Se um atraso comprometer o próximo marco, a T31 é o primeiro adiamento previsto. Registramos o impacto no [registro de riscos](registro-de-riscos.md).

## Fontes

- ARGOS — Plano de tarefas até 06/12, 01/12/2026, pp. 6–13. ARGOS — Cronograma Individual, dezembro/2026, pp. 1–5.
- [Decisões PL-D2 e PL-D5](../project/decisoes.md), [T44](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/13) e [T50](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/10).
