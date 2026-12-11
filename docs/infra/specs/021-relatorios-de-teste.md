# SPEC-021 — Relatório de incidentes e relatório de resumo de teste

## Metadados

| Campo | Valor |
|---|---|
| Repositório / issue | [argos-infra #21](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/21) |
| Tarefa | T42 |
| Tipo | Documentação |
| Status | RASCUNHO — consolidação documental para revisão, sem aprovação formal da SPEC |
| Versão | 1.0 — 11/12/2026 |
| Responsável previsto | @AyrtonCav |
| Sprint | 9 — prazo original 06/12/2026 |
| Estimativa / dificuldade | 3 SP / baixa |
| Dependências | T41-backend (#24), T41-client (#16), T41-dashboard (#15), T41-evidence (#4), T41-report (#4); insumos T38 e T39 |
| Branch proposta | docs/t42-relatorios-de-teste → develop |
| Fontes | Plano de Testes v5.6, Estratégia v5.5, issues, SPECs, PRs, CI, dados locais fornecidos |

## 1. Contexto e objetivo

Consolidar o resultado do ciclo de testes e os incidentes de integração com rastreabilidade, sem substituir a execução original. T36/T37 foram removidas no replanejamento de 01/12; a evidência deve ser registrada por issue.

## 2. Escopo

- Relatório de resumo de testes: famílias CT, MQ, EVD, RPT, DER, NFR, TRN e LOAD; cobertura estrutural por repositório, mutação, regressão e carga.
- Relatório de incidentes: issue de bug, PRs de correção identificados separadamente, impacto, severidade proposta, causa, correção, reteste, frente responsável e limitações.
- Matriz auxiliar de marcações documentais por ID único do plano.
- PDFs e Markdown para revisão e versionamento.

## 3. Fora do escopo

Não executar novos testes, alterar código, requisitos, decisões, issues, checklists remotos ou ambiente. Não declarar PASS ou homologação sem evidência. Não alterar o Plano de Testes em `docs/project` nesta entrega.

## 4. Rastreabilidade

| Fonte | Relação |
|---|---|
| Plano v5.6, seções 7–14, 17–21 | Famílias, critérios de saída, registro e defeitos |
| T41 nos cinco serviços | Mutação e regressão |
| T38 #18 / T39 #19 / T32 client #15 | LOAD-001 a LOAD-007 |
| Report #13 | Defeito formal e reteste no PR #14 |
| T45 #9 / T55 #29 | PDs e restrições de autenticação |

## 5. Critérios de aceitação

| ID | Critério | Resultado documental |
|---|---|---|
| CA-01 | Dois relatórios com dados e referências identificáveis | Entregues para revisão |
| CA-02 | Contagem por família sem duplicar IDs ou confundir checkboxes com execução | Matriz de 242 casos; lacuna de resultados explícita |
| CA-03 | Cobertura e mutação com recorte, ferramenta e fonte | Mutação consolidada; percentuais de cobertura Client/Evidence pendentes |
| CA-04 | Carga T38/T39 e Client/Evidence com resultados e limitações | T39 consolidada; T38 sem resultados finais recuperados; dados Rust informados |
| CA-05 | Incidentes com severidade, causa, correção e reteste quando conhecidos | Seis registros; severidades propostas; revisão pendente |
| CA-06 | Regressão com quantidade e percentual quando disponíveis | Backend: 4/978 = 0,41%; demais limites explícitos |
| CA-07 | Revisão pela equipe e por outra pessoa | Pendente |

## 6. Estratégia de validação documental

Conferir a issue e os IDs do plano; verificar os resultados nas fontes originais; recalcular percentuais a partir das contagens; distinguir escopo de mock, real, local informado e CI; validar integridade dos PDFs e da matriz. Resultados originais não são novas execuções. Não usar o encerramento da issue como equivalente a PASS.

## 7. Plano e registro de execução

- [x] Ler issue #21, fontes e padrões AGENTS.md em modo somente leitura.
- [x] Consolidar relatórios de mutação, cobertura, carga e incidentes.
- [x] Produzir PDFs, fontes Markdown e matriz CSV.
- [x] Conferir números, contagem de IDs e renderização dos PDFs.
- [ ] Obter percentuais de cobertura Rust, relatórios brutos da mutação Rust, medidas numéricas do Client e resultados finais T38.
- [ ] Atualizar os resultados formais por caso com os responsáveis, sem alterar o critério de saída.
- [ ] Aprovar a SPEC e revisar os relatórios por outro integrante; integrar somente após revisão humana.

## 8. Dependências e decisões pendentes

- Client/Evidence: resultados de mutação declarados, sem relatório bruto ou commit; confirmar com o responsável.
- Infra: obter resultados finais T38; repetir LOAD-007 para avaliação formal do NFR-36 quando viável.
- Equipe: confirmar severidades e critérios de saída, aprovar a SPEC e a revisão dos documentos.
- Local de entrega proposto (não alterado no GitHub): `docs/infra/testes/t42/` para relatórios e matriz e `docs/infra/specs/021-relatorios-de-teste.md` para a SPEC. Confirmar convenção com a equipe; não modificar as fontes comuns em `docs/project`.

## 9. Definition of Done

- [x] Relatórios elaborados e evidências vinculadas às fontes disponíveis.
- [ ] Lacunas documentais resolvidas ou aceitas formalmente.
- [ ] Revisão da equipe e de outro integrante concluída.
- [ ] PR revisado e documentação integrada.
