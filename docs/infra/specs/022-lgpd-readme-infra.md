# SPEC-022 — T43-infra · LGPD e documentação de produção

## Metadados

| Campo | Valor |
| --- | --- |
| Identificador | SPEC-022 |
| Repositório | argos-infra |
| Issue e tarefa | [#22 — T43-infra](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/22) |
| Tipo | Documentação |
| Status | EM REVISÃO |
| Versão | 1.0 |
| Responsável | @vix-git |
| Sprint | 9 |
| Estimativa | 2 SP |
| Dificuldade | Média |
| Dependências | T34 (#12), PR #28 integrado, decisão 0312-Q15 |
| Branch / destino | `docs/lgpd-documentacao-producao` → `develop` |
| Fontes | Plano de Testes 5.6, requisitos de 01/12/2026, registro de decisões e configurações versionadas |

## 1. Contexto

O README acumulou registros de implementação. A organização prevista pela decisão 0312-Q15 e a documentação do tratamento de dados precisam refletir o sistema atual.

## 2. Objetivo

Dar ao desenvolvedor e ao operador um ponto de entrada e registrar o tratamento de dados e as evidências de minimização para a T42.

## 3. Escopo

Reorganizar SPECs e ADRs com seus links, revisar os índices e manuais de desenvolvimento, produção e observabilidade, documentar LGPD em `docs/project` e registrar a auditoria e o NFR-04.

## 4. Fora do escopo

Deploy, mudança de código funcional, contratos, aviso exibido, autorização, prazos ou mecanismos de retenção.

## 5. Rastreabilidade

| Identificador | Fonte e relação |
| --- | --- |
| 0312-Q15 e INF-I8 | [Decisões](../../project/decisoes.md) · organização e Compose |
| RNF-04, RF-29 e PT-PD-03 | [Requisitos](../../project/requisitos/requisitos.md) e decisões · minimização e janela em foco |
| NFR-04 | [Plano 5.6](../../project/testes/plano-de-testes.md) · validação e registro para T42 |
| RNF-32, RN-15 e questão em aberto 4 | [Requisitos](../../project/requisitos/requisitos.md) · retenção, acesso e aviso |
| T34 e T08 | [SPEC-012](012-compose-producao-deploy.md) e [SPEC-011](011-filas-dlq-object-lock-retencao.md) |

## 6. Regras de negócio

Preservar a precedência do registro de decisões, o critério oficial do NFR-04 e a distinção entre política e implementação. Registrar o aviso provisório e a base legal pendente.

## 7. Requisitos técnicos

Usar o Compose e os scripts do `develop` como referência operacional. Relocar os diretórios via `git mv` e ajustar vínculos relativos e textuais. Consolidar orientações do README nos guias vigentes e manter relatos de execução junto às SPECs e às evidências. Registrar lacunas com evidências versionadas. Preservar identificadores, contratos e evidências históricas.

## 8. Critérios de aceitação

- [x] README orienta o desenvolvimento e o deploy e identifica os dois índices.
- [x] SPECs e ADRs ficam em `docs/infra`, com referências locais válidas.
- [x] LGPD registra dados, tratamento, retenção, acesso e lacunas institucionais.
- [x] O resultado do NFR-04 tem rastreabilidade e evidências para a T42.

## 9. Estratégia de testes

Verificar paths e links, comandos, variáveis, resolução dos Compose e fontes do inventário. Registrar a cobertura do NFR-04 por cenário e as etapas dependentes de execução ou revisão humana.

## 10. Plano de implementação

- [x] Atualizar as referências de base, confirmar a integração do #28 e a disponibilidade de 022.
- [x] Mover os documentos, atualizar a navegação e revisar os guias.
- [x] Documentar o tratamento de dados e verificar o caso NFR-04.
- [x] Registrar os resultados e preparar a revisão.

## 11. Dependências e decisões pendentes

| Frente | Estado observado |
| --- | --- |
| T34 e T08 | Infra #12 e #11 fechadas. PRs #43 e #28 no ancestral do `develop`. NFR-01 da T34 tem registro histórico de produção. |
| T02, T33, T50 e T55 | Infra #6, #14, #10 e #29 fechadas. PRs #26, #57 e #41 integraram realm, broker e configuração. Os PRs #73 e #75 corrigiram o provisionamento de papéis e preservam o estado inicial desabilitado. A ativação institucional continua separada. |
| T35 e T40 | Infra #15 e #16 e Backend #20 fechadas. Infra #59, #35, #49 e #71 e Backend #52 integrados. Prometheus e Grafana iniciam por padrão. |
| T23 e T29 | Backend #15 fechada, PR #54 integrado e recibo com conexão integrado em Evidence #10. Backend #19 continua aberta, com PR #55 integrado. Expurgo parcial e proteção da T20 confirmados. |
| T27, T48 e T52 | Backend #22 e #27 e Report #1 fechadas. Backend #51 e #46 e Report #15 integrados. Temporários T48 e recuperação de falhas seguem como pendências. |
| T25 e T42 | O PR #76 de Infra incorporou as decisões da T25. O ensaio de minimização mantém a versão do Cliente originalmente auditada. A issue #21 de Infra acompanha o resumo de testes e o relatório de incidentes. |
| Questão em aberto 4 | Base legal, aviso definitivo e responsabilidades dependem da equipe e da instituição. |

## 12. Registro de implementação e validação

| Repositório | SHA de `origin/develop` consultado |
| --- | --- |
| Infra | `632372c68ae2cc01e9cbcf1867f5c84110be6b0a` |
| Backend | `5d99acd3c70a3e8510603ad75285d299cba0996d` |
| Dashboard | `0fe8b727a332da5e7f7c6f169c4d92b6d20730ce` |
| Cliente | `998b1d950a9efd8637b9d08281128e270953488f` |
| Evidências | `c9a51a2f5a22cf2b785be145ea54276f11586359` |
| Relatórios | `6a57a370582dc753041f670d780ecd50da11a9cc` |

| Verificação | Resultado |
| --- | --- |
| `git diff HEAD --check`, caminhos e links relativos incluindo âncoras Markdown | PASS |
| `docker compose config --quiet` com arquivos de exemplo | PASS para base, desenvolvimento com e sem perfil, produção com todos os perfis e configurações T33 e T35 do CI |
| `bash -n`, `sh -n`, JSON com `jq`, checks T33 e revisão das variáveis de exemplo | PASS. Valores de configuração de produção idênticos aos da base. |
| Prometheus, PromQL e Nginx | PASS com `tests/t35/check-config.sh`, `promtool check config` do arquivo de alvos do host e `nginx -t` dos dois templates com certificado fictício. |
| NFR-04 | FAIL por URL registrada fora das listas. 15 testes sintéticos do Cliente passaram e confirmaram o comportamento atual. Lista de sites esperados e captura nativa ficaram bloqueadas para o teste completo. [Matriz e comandos](../../project/testes/nfr-04-minimizacao.md) |
| Verificação no servidor e CI remoto | A EXECUTAR pela operação e pela equipe. A tarefa validou a configuração versionada localmente. |

Arquivos da entrega incluem README e AGENTS, índices, guias de desenvolvimento, deploy, observabilidade e operação, SPEC-022, registro de LGPD e matriz NFR-04. A reorganização atualiza referências de carga, testes e tema Keycloak. O exemplo de produção recebeu ajustes nos comentários. Histórico de SPECs e evidências permanece disponível.

### Resolução de conflitos do PR #72

A branch foi atualizada com `develop` em `879783996e7d0fe676300e0c6bf25171a4814b39`. Os guias incorporam a observabilidade padrão e a migração do journal de Evidências (PR #71), o provisionamento de papéis do SUAP (PRs #73 e #75) e as decisões da T25 (PR #76). Os SHAs da auditoria original e o resultado do NFR-04 permanecem registrados acima.

Na árvore resultante, a validação de caminhos e âncoras Markdown passou. `docker compose config --quiet` passou para a base, desenvolvimento, produção com todos os perfis e as composições de homologação T33 e T35. `bash tests/t35/check-config.sh` validou os dois arquivos do Prometheus e as 23 consultas do painel. Os 9 testes de configuração e os 19 testes de contrato da T33 passaram com `python3 -B tests/t33/check_config.py` e `python3 -B tests/t33/test_contract_tools.py`.

## 13. Definition of Done

- [ ] Documentação e rastreabilidade revisadas.
- [x] Verificações locais e limitações registradas.
- [x] Resultado do NFR-04 registrado para a T42.
- [ ] CI e revisão pela equipe e por outra pessoa.
- [ ] Integração ao develop.

## 14. Referências

[Documentação oficial](../../project/README.md) · [Arquitetura](../../project/arquitetura/README.md) · [Estratégia de Testes](../../project/testes/estrategia-de-testes.md).
