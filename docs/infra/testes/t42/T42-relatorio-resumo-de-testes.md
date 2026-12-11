**T42  /  QUALIDADE DE SOFTWARE  /  2026.2**

# Relatório de resumo de testes

Projeto ARGOS — Sistema de Monitoramento de Sessões de Avaliação

| Identificação | Registro |
| --- | --- |
| Issue | [argos-infra #21 · T42](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/21) |
| Responsável previsto | Ayrton Cavalcante (@AyrtonCav) |
| Ciclo | Sprint 9; consolidação em 11/12/2026 |
| Versão | 1.0 — proposta para revisão da equipe |
| Base | Plano de Testes v5.6 (01/12), Estratégia v5.5, registros GitHub e resultados locais informados |

## 1. Síntese executiva

O conjunto de evidências demonstra execução de testes de unidade, integração, API, sistema, mutação, regressão e desempenho. A geração de relatórios em escala concluiu 540 de 540 pedidos. Os cinco componentes de aplicação possuem resultados de mutação, três documentados no GitHub e dois informados pelo responsável da consolidação.

| Indicador | Resultado observado |
| --- | --- |
| Rastreabilidade do plano | 242 casos; 123 com ao menos uma marcação positiva em issue (50,83%). Não é taxa de aprovação global. |
| Mutação | Backend 24,7% (linha de base); Dashboard 60,68%; Report 93,83%; Client 95,32%; Evidence 95,36%. |
| Carga e resiliência | LOAD-007: conclusão funcional comprovada; ganho formal inconclusivo. LOAD-005/006: sucesso informado. |
| Conclusão do ciclo | Aceite global não demonstrado; revisão e complementação de evidências pendentes. |

Este relatório não declara aprovação integral do sistema. Issues encerradas não substituem registros de execução, e dados locais sem relatório bruto são identificados separadamente.

## 2. Método e fontes

Consulta somente leitura aos seis repositórios, às issues e aos PRs de testes, às SPECs e aos logs/artefatos do CI. Foram preservados o recorte, a revisão e o tipo de evidência de cada medição. Não houve nova execução de testes nesta consolidação.


---

## 3. Rastreabilidade e casos por família

A contagem usa os IDs únicos das tabelas do Plano de Testes v5.6 (incluindo NFR-22B e TRN-05A). Cada ID é contado uma vez, ainda que apareça em vários repositórios. Foram lidas as marcações explícitas de casos nas issues dos seis repositórios, sem inferir PASS pelo estado closed.

| Família | Planejados | Marcados¹ | Só em aberto² | Sem item³ |
| --- | --- | --- | --- | --- |
| CT – Funcionais | 118 | 65 | 44 | 9 |
| MQ – Mensageria | 13 | 11 | 2 | 0 |
| EVD – Evidências | 22 | 1 | 21 | 0 |
| RPT – Relatórios | 9 | 4 | 5 | 0 |
| DER – Dados | 12 | 12 | 0 | 0 |
| NFR – Não funcionais | 37 | 15 | 21 | 1 |
| TRN – Regras de negócio | 24 | 15 | 8 | 1 |
| LOAD – Carga | 7 | 0 | 7 | 0 |
| TOTAL | 242 | 123 | 108 | 11 |

¹ Pelo menos um checkbox [x] para o ID; pode representar apenas a parte de um componente. ² Apenas checkboxes [ ] encontrados. ³ Sem checkbox explícito no formato de caso. Nenhuma dessas classes implica automaticamente PASS, FAIL ou BLOCKED de ponta a ponta.

Dos 242 casos, 123 (50,83%) têm marcação positiva; 108 (44,63%) aparecem apenas sem marcação; 11 (4,55%) não possuem item explícito localizado. A matriz anexa CSV permite reconciliar todos os IDs. As quantidades não se somam às suítes automatizadas, pois estas usam outra unidade de contagem.

### Decisão de execução distribuída

A T37 foi removida do planejamento em 01/12: cada issue deveria marcar os casos cobertos e a T42 consolidaria os resultados. A T36 também foi removida, transferindo a validação real para as issues de integração. A baixa atualização de checklists limita a mensuração do ciclo.

Fontes: [T37 — decisão de consolidação](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/20#issuecomment-7319347273); [T36 — integração distribuída](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/17#issuecomment-7319325526); [Plano versionado](https://github.com/Argos-Exam-Monitor-System/argos-infra/blob/develop/docs/project/testes/plano-de-testes.md).

### Critérios de saída

O Plano v5.6 exige todos os casos de alta prioridade com PASS ou defeito aceito, ≥90% dos casos médios com PASS, ausência de defeitos críticos/altos sem aceite formal, registro dos demais casos e regressão. Os percentuais são proposta a confirmar pela equipe. A documentação disponível não permite demonstrar esses critérios para todo o ciclo.


---

## 4. Evidências complementares por nível e família

| Área / vínculo | Resultado observado e alcance | Fonte |
| --- | --- | --- |
| CT, TRN, DER — backend | CI com 1.048 testes, 0 falhas, 0 erros, 0 ignorados; inclui integração PostgreSQL, contratos e regras. DER-001 a DER-012 marcados na issue #9. | [B1], [B2] |
| CT / NFR — Dashboard | 259 testes Vitest aprovados no CI. T53: 5/5 cenários E2E, 15/15 em três repetições, sem retries; Keycloak real isolado e negócio mockado, PDFs sintéticos. | [D1], [D2] |
| CT, EVD, NFR — Client | T32: 12 PASS em ensaio real (saída, reinício simulado sem rede, sincronização e limite); T25: 11 PASS e 2 BLOCKED em regressão (captura real e recusas cobertas no mock). Não equivale ao total da família. | [C1], [C2] |
| EVD, MQ — Evidence | CI Linux: 19 testes aprovados em uma execução da suíte (1 + 9 + 9); carga local informada: 50/50 evidências persistidas. | [E1], local |
| RPT, MQ, NFR — Report | CI: 119 testes aprovados, sem falhas/erros/ignorados; T39: MQ-013 e NFR-35 PASS, NFR-36 inconclusivo. | [R1], [I2] |
| MQ / EVD / NFR — Infra | T08: retenção e imutabilidade marcadas; política MinIO retestada. CI valida Compose e scripts de carga; não comprova carga executada. | [I3], [I4] |

### Resultados que não podem ser extrapolados

CT-098/099: a issue T55 está fechada, mas os checkboxes de cenário completo estão em aberto; a configuração de validade não comprova indisponibilidade e expiração em prova real. CT-079: há evidência de saída na API e no ensaio T32; a validação manual da bandeja e reboot físico sem rede permanece separada. Os itens condicionais e PDs devem ser reconciliados com T45 e as decisões vigentes.

Os testes de regressão e de carga documentados nas seções seguintes complementam este quadro. Não se atribui um número de casos aprovados por família a partir da contagem de métodos JUnit, Vitest ou cargo test.

Referências [B1]–[I4] na seção 9. A matriz CSV registra apenas a fotografia dos checkboxes; resultados adicionais não sobrescrevem essa fotografia.


---

## 5. Cobertura estrutural e integração contínua

As métricas abaixo não são diretamente equivalentes entre linguagens e ferramentas. Cobertura estrutural mede execução de código; não mede eficácia das asserções nem cobertura de requisitos. Não há limiar mínimo universal aprovado.

| Repositório | Ferramenta / recorte | Linhas | Ramos | Evidência |
| --- | --- | --- | --- | --- |
| Backend | JaCoCo agregado — SPEC-021, última medição documental | 96,14% | 81,13% | [B3]; CI [B1] |
| Dashboard | Vitest V8 — CI 11/12, a56ada32 | 82,72% | 76,55% | [D1] |
| Report | JaCoCo — SPEC T41, clean verify | 87,53% | 65,68% | [R2] |
| Client | cargo-llvm-cov — CI 11/12 | N/D | N/D | [C1] |
| Evidence | cargo-llvm-cov — CI 09/12 | N/D | N/D | [E1] |
| Infra | Validação Compose, JSON e scripts; sem métrica global de código | N/A | N/A | [I4] |

Backend: 4.808/5.001 linhas, 1.092/1.346 ramos e 95,71% de instruções, conforme SPEC-021; CI posterior publica JaCoCo, sem percentual agregado no log consultado. Dashboard: 80,15% de instruções (statements) e 82,08% de funções. Report: 1.249/1.427 linhas e 400/609 ramos; percentuais calculados a partir dos contadores da SPEC T41. N/D = valor não disponível nas fontes inspecionadas; N/A = não aplicável como indicador global.

### Artefatos para completar a cobertura

Client e Evidence publicaram o artefato cobertura (HTML e lcov.info). O log confirma sua geração, mas o valor percentual está no resumo do job/ZIP, não no texto recuperado. Os IDs dos artefatos são 16476696033 e 16274611040. Não substituir os percentuais de cobertura pelo mutation score.

Report: o CI de 10/12 registrou 119 testes e geração do JaCoCo; a cobertura numérica aqui reproduz a medição anterior da SPEC T41, não o resultado do CI posterior. A equipe deve anexar os relatórios dos commits de release para consolidar cobertura comparável do ciclo.

CI: [Backend](https://github.com/Argos-Exam-Monitor-System/argos-backend/actions/runs/48761575473) · [Dashboard](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/actions/runs/48780896697) · [Report](https://github.com/Argos-Exam-Monitor-System/argos-report/actions/runs/48671559725) · [Client](https://github.com/Argos-Exam-Monitor-System/argos-client/actions/runs/48689806894) · [Evidence](https://github.com/Argos-Exam-Monitor-System/argos-evidence/actions/runs/48286313075) · [Infra](https://github.com/Argos-Exam-Monitor-System/argos-infra/actions/runs/48466041500).


---

## 6. Testes de mutação (T41)

| Serviço / ferramenta | Total | Detect. | Sobrev. | Sem cob. / inviáv. | Score |
| --- | --- | --- | --- | --- | --- |
| Backend / PIT | 1.306 | 322¹ | 47 | 937 / — | 24,7% |
| Dashboard / Stryker | 1.063 | 645¹ | 336 | 82 / — | 60,68% |
| Report / PIT | 81 | 76 | 4 | 1 / — | 93,83% |
| Client / cargo-mutants | 2.317 | 2.180 | 107 | — / 30 | 95,32% |
| Evidence / cargo-mutants | 198 | 185 | 9 | — / 4 | 95,36% |

¹ Backend: 320 eliminados + 2 timeouts; Dashboard: 644 eliminados + 1 timeout. Report, Client e Evidence: 0 timeouts. O Backend usa detectados/total, incluindo sem cobertura; Stryker segue a convenção do seu relatório; Rust exclui inviáveis (2.180/2.287 e 185/194). Report = 76/81. Não é metodologicamente válido calcular média geral nem ranquear qualidade dos serviços por estes escores.

### Interpretação dos resultados

Backend: linha de base de 08/12 restrita aos testes unitários em quatro módulos; test strength 87,3%. Dos 473 mutantes de usecases, 463 não foram alcançados. CI posterior de 11/12: 1.466 mutantes, 353 detectados (24% arredondado pelo PIT), 1.046 sem cobertura e test strength 84%; manter separado da linha de base [B1, B4].

Dashboard: 47,98% → 60,68% (+12,70 pontos percentuais) nos mesmos 1.063 mutantes. Lacunas em ações Ao vivo, reconexão e abertura de evidência atrasada; a regra de coordenador dono foi confirmada depois das rodadas arquivadas [D3].

Report: 76/81 no recorte dos renderizadores e formatação; quatro sobreviventes e um não coberto. A SPEC delimita os alvos; geração e integração com serviços permanecem na suíte convencional [R2, R3].

Client e Evidence: valores fornecidos nesta conversa, com totais reconciliados. As issues #16 e #4 ainda abertas; faltam commit, ambiente, comandos e relatório bruto. Os resultados são declarados, não verificados independentemente. Inviáveis não são sobreviventes e não entram no denominador.

Sem meta mínima definida nas medições T41 documentadas. Proposta: fortalecer os casos de uso do Backend, revisar sobreviventes de todos os serviços e versionar os relatórios locais de Rust.


---

## 7. Regressão e carga (T38, T39, T32)

| Regressão | Execução / resultado |
| --- | --- |
| Backend — alteração controlada [B4] | Limite de duração de 4 h para 5 h: 978 testes, 4 falhas esperadas (0,41%); código revertido e 2/2 mutantes da classe detectados após restauração. |
| Dashboard — T41/T53 [D2, D3] | 104 testes aprovados na rodada final T41; 107 após confirmação de regra; falha controlada Playwright retornou código 1. Denominador da falha controlada não informado; não calcular percentual. |
| Report [R2, R4] | 116 testes aprovados na T41; correção #13: 114 testes e 10/10 cenários manuais aprovados. Testes novos detectavam a falha antes da correção. Não há contagem global da suíte deliberadamente alterada. |
| Client / Evidence | Regressão T25: 11 PASS, 2 BLOCKED [C2]. Para Evidence, não localizado ensaio controlado com alteração de funcionalidade e contagem de falhas. |

| Caso | Resultado da consolidação | Evidência / limite |
| --- | --- | --- |
| LOAD-001–004 | A EXECUTAR no registro inicial da T38 | Issue #18 fechada; sem resultados finais no README de resultados consultado. LOAD-003 tinha bloqueio histórico T23; não inferir bloqueio atual. |
| LOAD-005 / 006 | Sucesso informado pelo usuário | 1 h estável, baixo consumo e desempenho satisfatório vs. Chrome/Edge. CPU e RAM numéricas não fornecidas; limite 2%/150 MB não verificável. |
| Evidence — 50 participantes | Sucesso informado: 50/50 armazenadas | 46 imediatas (92%); 4 atrasadas (8%) e recuperadas; sem perda ou falha de integridade relatada. Sem duração exata do atraso. |
| LOAD-007 | PASS funcional; ganho formal inconclusivo | 6 rodadas; 540/540 ready, 0 erros HTTP; R3 e R6 sem fila mínima. [I2] |

LOAD-001: a medição parcial da Dashboard/PD-15 de 50 participantes e 150 alertas, p95 486,8 ms, é registro anterior da T26 e não substitui o ensaio oficial de 30 minutos. Ver [SPEC-012 / T26](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/blob/develop/docs/specs/012-sessao-ao-vivo.md).


---

## 8. LOAD-007: escala e integridade

Perfil oficial congelado: 90 pedidos gerais em 60 s, 90 VUs, massa de 50 participantes, 80 capturas por PDF, polling de 5 s, três rodadas para cada escala; ordem 1, 3, 3, 1, 1, 3. Medianas descritivas, incluindo as janelas inelegíveis.

| Métrica (mediana das rodadas) | 1 instância | 3 instâncias | Variação |
| --- | --- | --- | --- |
| Vazão nominal (rel./s) | 0,800 | 1,367 | +70,8% |
| p95 até observar ready (s) | 55,008 | 10,011 | −81,8% |
| Drenagem da fila (s) | 55,76 | 5,69 | −89,8% |
| POST: média / p95 (ms) | 22,07 / 33 | 20,63 / 35 | Descritivo |
| GET: média / p95 (ms) | 7,70 / 11 | 8,24 / 11 | Descritivo |

Fonte: CSV das rodadas oficiais e SPEC-019 [I2]. Valores de latência HTTP são medianas por escala, arredondados após cálculo. P95 até ready inclui observação periódica.

540 PDFs baixados e verificados quanto a hash, tamanho, páginas, participantes e capturas; uma versão definitiva e uma renderização bem-sucedida por ID. MQ-013: 30 pedidos previamente enfileirados, 10 renderizações por contêiner. NFR-35: parada e retomada, replay idempotente, três tentativas, failed e DLQ em cenário negativo — PASS.

A fila não manteve o mínimo de três mensagens prontas em R3 e R6; por isso a comparação formal com ganho de 20% e NFR-36 ficou inconclusiva. O principal atraso com uma instância foi espera antes da renderização (25–29 s em média, contra cerca de 1 s no renderizador). Não se isolou a contribuição de Jasper, API interna ou MinIO.

### Parecer de qualidade e próximos passos

O resultado sustenta uma demonstração funcional nas condições registradas, não aceite integral. Para fechamento: obter resultados brutos de T38, CPU/RAM e mutação Rust; complementar cobertura Rust; atualizar checklists com PASS/FAIL/BLOCKED e evidência; tratar lacunas altas e repetir LOAD-007 com fila disponível. Encaminhar os dois relatórios para revisão da equipe e de outro integrante, conforme #21.

Relatório original da T39: [PDF oficial (4 páginas)](https://github.com/Argos-Exam-Monitor-System/argos-infra/blob/develop/carga/load-007/relatorio/T39-LOAD-007-relatorio.pdf) · [Dados das seis rodadas](https://github.com/Argos-Exam-Monitor-System/argos-infra/blob/develop/carga/load-007/evidencias/rodadas-oficiais.csv).


---

## 9. Índice de evidências e referências

Os identificadores abaixo são internos ao relatório e apontam para as fontes efetivamente usadas. Os links de branch podem evoluir; IDs de execução do CI são específicos.

| Ref. | Fonte / evidência |
| --- | --- |
| B1 | [CI 11/12 — 1.048 testes, PIT e artefato JaCoCo](https://github.com/Argos-Exam-Monitor-System/argos-backend/actions/runs/48761575473) |
| B2 | [T06 — restrições DER-001 a DER-012](https://github.com/Argos-Exam-Monitor-System/argos-backend/issues/9) |
| B3 | [SPEC-021 — cobertura agregada](https://github.com/Argos-Exam-Monitor-System/argos-backend/blob/develop/docs/specs/021-jacoco-analise-estatica-ci.md) |
| B4 | [T41 — linha de base PIT e regressão](https://github.com/Argos-Exam-Monitor-System/argos-backend/blob/develop/docs/quality/mutation/README.md) |
| D1 | [CI 11/12 — Vitest, V8, Playwright](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/actions/runs/48780896697) |
| D2 | [T53 — Playwright e falha controlada](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/pull/56) |
| D3 | [T41 — comparação Stryker e regressão](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/blob/develop/docs/quality/mutation/README.md) |
| C1 | [CI Windows — artefato cobertura](https://github.com/Argos-Exam-Monitor-System/argos-client/actions/runs/48689806894); [T41-client](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/16) |
| C2 | [T32 — ensaio real e regressão T25](https://github.com/Argos-Exam-Monitor-System/argos-client/pull/32); [issue T32](https://github.com/Argos-Exam-Monitor-System/argos-client/issues/15) |
| E1 | [CI Linux — artefato cobertura](https://github.com/Argos-Exam-Monitor-System/argos-evidence/actions/runs/48286313075); [T41-evidence](https://github.com/Argos-Exam-Monitor-System/argos-evidence/issues/4) |
| R1 | [CI — 119 testes](https://github.com/Argos-Exam-Monitor-System/argos-report/actions/runs/48671559725) |
| R2 | [SPEC T41 — PIT e JaCoCo](https://github.com/Argos-Exam-Monitor-System/argos-report/blob/main/docs/specs/t41-report-spec.md) |
| R3 | [PR de mutação e ZIP do PIT](https://github.com/Argos-Exam-Monitor-System/argos-report/pull/19) |
| R4 | [Regressão do incidente #13](https://github.com/Argos-Exam-Monitor-System/argos-report/pull/14) |
| I1 | [T38 — diagnóstico e estados iniciais](https://github.com/Argos-Exam-Monitor-System/argos-infra/blob/develop/carga/resultados/README.md) |
| I2 | [T39 — resultados e critério inconclusivo](https://github.com/Argos-Exam-Monitor-System/argos-infra/blob/develop/docs/infra/specs/019-escala-relatorios-load-007.md) |
| I3 | [T08/T48 — política MinIO corrigida](https://github.com/Argos-Exam-Monitor-System/argos-infra/pull/37) |
| I4 | [Infra CI — Compose e scripts](https://github.com/Argos-Exam-Monitor-System/argos-infra/actions/runs/48466041500) |
| Local | Dados de mutação Client/Evidence, LOAD-005/006 e ensaio Evidence informados pelo usuário em 11/12; sem arquivos brutos anexados. |

Documentos de referência: ARGOS — Plano de Testes v5.6, seções 7–21; Estratégia de Testes v5.5, seções 5–12; Declaração de Requisitos (01/12); Cronograma Individual, p. 4. Issue [T42 #21](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/21).
