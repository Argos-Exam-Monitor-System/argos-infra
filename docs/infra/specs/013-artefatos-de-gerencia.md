# SPEC-013 — T44 · Artefatos de gerência do ARGOS

## Metadados

| Campo | Valor |
| --- | --- |
| Issue | [argos-infra #13](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/13) |
| Tipo, versão e status | Documentação de gerência · v1.0 · EM REVISÃO |
| Aprovação da SPEC | Ayrton aprovou o escopo e a entrega nos dois formatos em 09/12/2026. |
| Responsável | Ayrton (@AyrtonCav) |
| Planejamento | Sprint 6 · 03/12/2026 · 3 SP · dificuldade média |
| Branch e destino | `docs/artefatos-de-gerência` → `develop` |
| Dependências | A #13 não lista dependência formal. A estimativa usa a máquina da [T50](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/10). |
| Base consultada | `argos-infra/develop` em `e06fef7`, issues e fontes anexas em 06/12/2026 |

## 1. Contexto e objetivo

Consolidar os documentos de gerência exigidos pelo integrador. Usar a baseline de 01 a 06/12 e as decisões registradas do ARGOS, com os pontos ainda sujeitos a confirmação identificados para a equipe.

## 2. Escopo

| Entregável | Formatos | Conteúdo verificável |
| --- | --- | --- |
| EAP | [Markdown](../../gerencia/eap.md) · [PDF](../../gerencia/eap.pdf) | Hierarquia de entregas e pacotes de trabalho, com vínculo aos IDs das tarefas e às issues dos seis repositórios. |
| Cronograma | [Markdown](../../gerencia/cronograma.md) · [PDF](../../gerencia/cronograma.pdf) | Seis sprints, com data, marco, tarefas, dependências e critério observável de saída. Incluir janela de correções e apresentação. |
| Matriz RACI | [Markdown](../../gerencia/raci.md) · [PDF](../../gerencia/raci.pdf) | Executores identificados a partir dos planos e issues, um A por linha e papéis A/C/I derivados das frentes identificados para revisão. |
| Plano de comunicação | [Markdown](../../gerencia/plano-de-comunicacao.md) · [PDF](../../gerencia/plano-de-comunicacao.pdf) | Público, canal, responsável, cadência, registro e encaminhamento de bloqueios. Validar canal rápido e combinados informais. |
| Registro de riscos | [Markdown](../../gerencia/registro-de-riscos.md) · [PDF](../../gerencia/registro-de-riscos.pdf) | Fonte, impacto, responsável, gatilho, resposta, estado e próxima ação. Preservar contingências e ordem de corte. |
| Estimativa de custos | [Markdown](../../gerencia/estimativa-de-custos.md) · [PDF](../../gerencia/estimativa-de-custos.pdf) | Configuração observada, preços de referência, premissas de uso, horizonte e memória de cálculo. |

Os seis Markdown são os originais. Os seis PDFs são exportações aprovadas para entrega, em `docs/gerencia/`.

## Fora do escopo

Relatórios de incidentes e resumo de testes da [T42](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/21), mudanças de infraestrutura e decisões novas de produto.

## 3. Rastreabilidade e regras

- Usar o Plano de Tarefas para os pacotes, a baseline, as dependências e os riscos. Usar as issues para alterações posteriores e evidências de execução. Manter divergências com as duas fontes e o efeito na entrega.
- Usar [`docs/project`](../../project/README.md) e o [registro de decisões](../../project/decisoes.md) como referências canônicas. São aplicáveis `PL-D2` (datas), `PL-D6` (divisão), `PL-D5` (contingência SUAP), `INF-I1` a `INF-I4` e `INF-I8` (deploy) e `0312-Q16` (originais em Markdown).
- Em 09/12 a equipe confirmou a mudança de responsabilidade de T34 e T50 de Vitor para Murilo. O plano original preserva a atribuição a Vitor. A T34 registra a transferência em 05/12. A T50 mantém Vitor no quadro histórico e Murilo como assignee.
- Na comunicação, manter a T46 como rotina compartilhada. O [comentário de replanejamento](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/23#issuecomment-7319350155) registra essa mudança. O Cronograma Individual prevê atualização diária do Kanban e do diário, vínculo com evidências e validação no Compose real para fechar integrações.
- Para riscos, partir das pp. 12–13 do Plano de Tarefas, incluindo base atrasada, atraso no fluxo de ingresso/eventos, cliente sem código inicial, repositório de Evidências (resolvido no plano), diferença nas máquinas de teste, compatibilidade Chrome/Edge, concentração de commits e dependência T48 → T39. Referenciar a contingência SUAP de `PL-D5` e a T31 como primeiro adiamento possível. Registrar qualquer acionamento somente com evidência.
- Casos do Plano de Testes podem rastrear dependências dos marcos. A T44 é documental e tem critérios de revisão próprios.

### Baseline das seis sprints

| Sprint | Data | Marco planejado na p. 6 do Plano de Tarefas | Tarefas de referência |
| --- | --- | --- | --- |
| 4 | 01/12 | Base de código, realm, Boot 4.x, contrato da API e segurança | T01, T02, T03, T05, T07, T09, T10, T40-client, T40-dashboard, T45, T49, T50 |
| 5 | 02/12 | Banco e filas, sessões na API e captura de processos e janelas | T06, T08, T11, T12, T13, T16-client, T16-backend, T22, T48 e demais T40 |
| 6 | 03/12 | Ingresso e aprovação, sala de espera e publicação do sistema | T14, T15, T17, T18, T19, T23, T31, T34, T44 e início da T51 |
| 7 | 04/12 | Alerta com print ao vivo, SUAP e observabilidade | T20, T21, T24, T25, T26, T29, T33, T35-backend, T35-infra, T51 |
| 8 | 05/12 | Relatórios, coordenação, auditoria, cliente e carga | T27, T28, T30, T32, T38, T39, T52, T53, T54 |
| 9 | 06/12 | Mutação, relatórios de teste, documentação e tag da entrega | T41, T42, T43, T47 |

A meta interna era 06/12, com correções de 07 a 10/12 e apresentação em 11/12. Tratar a tabela como plano, com execução comprovada por evidência quando registrada. O Cronograma Individual distingue o prazo da T09 da validação com a T13 e o prazo da T48 da integração com T51/T27.

## 4. Critérios de aceitação e validação

| ID | Verificação | Esperado | Estado |
| --- | --- | --- | --- |
| CA-01 | Conferir EAP com escopo e lista de tarefas | Hierarquia e pacotes com IDs e referências. | PASS |
| CA-02 | Conferir cronograma com a p. 6, issues e `PL-D2` | Sprints 4–9 e datas, dependências, janela de ajustes e distinção entre plano e execução. | PASS |
| CA-03 | Conferir RACI com `PL-D6`, Plano de Tarefas e issues | Executor identificado, um A por linha e atribuições propostas ou divergentes visíveis. | PASS |
| CA-04 | Conferir comunicação com T46 e revisar com a equipe | Canais, rotina, responsáveis e local de registro claros, com campos informais confirmados. | BLOCKED |
| CA-05 | Comparar riscos com as pp. 12–13 e decisões | Riscos do plano mapeados, contingência SUAP e ordem de corte registradas. | PASS |
| CA-06 | Conferir a referência da T50, as tarifas públicas e refazer o cálculo | Configuração observada, cenário de referência com contas reproduzíveis e indicação dos custos cobertos pela projeção. | PASS |
| CA-07 | Conferir os arquivos, links, diff, CI e revisão | Seis pares Markdown e PDF em `docs/gerencia/`, alterações restritas à T44 e aprovação de outro integrante registrada após consulta à equipe. | A EXECUTAR |

## 5. Plano de execução

1. Após aprovação explícita da SPEC, elaborar EAP, cronograma, RACI e riscos a partir das mesmas tarefas e fontes. Revisar IDs e dependências nos cruzamentos.
2. Consolidar o plano de comunicação com as rotinas documentadas e submeter os combinados em aberto à equipe.
3. Consolidar o inventário da T50 e estimar o custo recorrente com preços públicos, premissas de uso e horizonte definidos. Registrar a memória de cálculo e os itens fora da projeção.
4. Conferir links relativos, consistência entre documentos e `git diff --check`. Registrar resultados da revisão documental, CI aplicável e limites da evidência.
5. Preparar PR `[Docs] Consolidar os artefatos de gerência do ARGOS` para `develop`, vincular a #13 e esta SPEC e solicitar revisão. Pedir validação de datas, papéis, canais, riscos e valores. Registrar os retornos e obter aprovação de outro integrante antes de concluir.

## 6. Pendências para decisão ou confirmação

| Ponto | Estado e encaminhamento |
| --- | --- |
| Comunicação e revisão | O canal rápido e o horário de alinhamento aguardam confirmação. Os papéis da RACI derivados das frentes e marcados com asterisco estão disponíveis para revisão. |

## Registro de implementação e validação

| Verificação | Resultado | Estado |
| --- | --- | --- |
| Leitura dos planos e conferência com `docs/project` e as issues | Seis sprints preservadas, origens da EAP e riscos documentadas, mudanças da T34/T50 registradas. | PASS |
| Python, ReportLab e pypdf | Seis PDFs gerados dos Markdown. Conferidos títulos, texto integral e destinos dos links nos PDFs, além da existência dos destinos locais. | PASS |
| Verificação das tabelas em Python | Seis sprints, 16 linhas RACI com um A e ao menos um R e dez riscos identificados. | PASS |
| `git diff --check` e `git diff --no-index --check` nos Markdown novos | Sem erros de whitespace. O escopo local ficou restrito a documentação da T44. | PASS |
| Estimativa de custos | Tarifas oficiais consultadas e subtotais mensal e anual recalculados para o cenário documentado. | PASS |
| Revisão de comunicação | Pendente a confirmação dos combinados informais. | BLOCKED |
| Infra CI e revisão por outro integrante | Aguardam PR. O workflow roda em PR para `main` ou `develop`. | A EXECUTAR |

## 7. Definition of Done

- [x] SPEC aprovada e seis artefatos produzidos em Markdown e PDF em `docs/gerencia/`.
- [ ] Critérios de aceitação verificados e evidências registradas. Projeção de custos com premissas e fontes verificáveis.
- [ ] Equipe consultada, ajustes registrados, CI aplicável verificado e PR aprovado por outra pessoa.

## 8. Fontes

- ARGOS — Plano de tarefas até 06/12, 01/12/2026, pp. 5–14. Entregas, baseline, tarefas, riscos e divisão.
- ARGOS — Cronograma Individual, dezembro/2026. Atribuições, rotina, precedências e divergências da agenda.
- ARGOS — Planejamento do argos-infra, 01/12/2026, pp. 3–6. Tarefas e decisões de infraestrutura.
- Captura “Resumo da minha VPS” e confirmação de equipe compartilhadas na aprovação da SPEC em 09/12/2026.
- [Escopo canônico](../../project/requisitos/escopo.md), [decisões](../../project/decisoes.md), [deploy](../deploy.md) e [instruções do repositório](../../../AGENTS.md).
- [T44](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/13), [T50](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/10), [T34](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/12), [T33](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/14) e [T46](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/23).
