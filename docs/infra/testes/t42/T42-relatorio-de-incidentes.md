**T42  /  QUALIDADE DE SOFTWARE  /  2026.2**

# Relatório de incidentes de teste

Projeto ARGOS — Sistema de Monitoramento de Sessões de Avaliação

| Identificação | Registro |
| --- | --- |
| Issue | [argos-infra #21 · T42](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/21) |
| Responsável previsto | Ayrton Cavalcante (@AyrtonCav) |
| Ciclo | Sprint 9; consolidação em 11/12/2026 |
| Versão | 1.0 — proposta para revisão da equipe |

## 1. Objetivo e critérios de registro

Consolidar falhas observadas na integração, seu impacto, causa conhecida, correção e reteste. A issue #21 exige partir das issues de bug. Foi localizada uma issue formal com label bug nos seis repositórios consultados: argos-report #13. Para não perder ocorrências relevantes, incluímos também correções documentadas em PRs, identificadas como tais.

A severidade abaixo é proposta nesta consolidação, pois não foi encontrada classificação formal nas fontes dos incidentes. Alta: função relevante indisponível, acesso ou integridade comprometidos; média: degradação ou rastreabilidade incompleta com recuperação/alternativa; baixa: problema localizado de apresentação. Não é um aceite formal da equipe.

| Registro | Ocorrência | Severidade proposta | Situação |
| --- | --- | --- | --- |
| INC-01 | Relatório pending indefinidamente | Alta | Corrigido e retestado |
| INC-02 | Report sem leitura do próprio PDF | Alta | Corrigido e retestado |
| INC-03 | JWKS público retorna HTML | Alta | Corrigido; ver limites |
| INC-04 | Papéis SUAP não atribuídos corretamente | Alta | Corrigido; ver limites |
| INC-05 | Criação de sessão ausente na auditoria | Média | Corrigido; produção pendente na fonte |
| INC-06 | Print pendente não aparece no Ao vivo | Baixa | Corrigido e retestado |

Os códigos INC são identificadores de consolidação, não issues criadas. Merge e fechamento de PR não significam, por si, homologação em produção.


---

## 2. Incidentes de integração e correções

### INC-01 — Relatório permanece pending (Alta)

Fonte formal: [argos-report #13](https://github.com/Argos-Exam-Monitor-System/argos-report/issues/13); correção [PR #14 (integrado)](https://github.com/Argos-Exam-Monitor-System/argos-report/pull/14). Vínculo: T27/T48; RPT-008, MQ-009, CT-065, RF-47.

Reprodução: no Compose local com Report ativo, parar MinIO antes de solicitar um relatório. Após as três entregas (esperas de 5 e 15 s), a mensagem chegava à DLQ, mas o relatório permanecia pending. Esperado: failed visível à API e ao professor.

Causa: HEAD do MinIO antes da reserva lançava exceção; a última tentativa terminava sem publicar failed. Correção: publicar failed antes do início da finalização, com ou sem recibo conforme a fase da reserva; manter reentregas e recuperação de finalização. Reteste: 114 testes sem falhas, 10/10 cenários manuais; MinIO parado antes da reserva → failed em 20,2 s; após concessão → failed em 22,5 s. Responsável pela frente: Report, com Backend. Estado: corrigido e retestado no Compose local; issue fechada.

### INC-02 — Permissão insuficiente no MinIO (Alta)

Fonte: [argos-infra PR #37 (integrado)](https://github.com/Argos-Exam-Monitor-System/argos-infra/pull/37); T08/T48, RPT-004, MQ-013. Na reentrega após upload, o Report precisa consultar PDF já existente para republicar ready sem gerar outro. A política anterior não concedia GetObject no prefixo de relatórios, prejudicando a reconciliação.

Correção: permitir s3:GetObject somente em argos-relatorios/relatorios/*, migrar a política anterior e preservar retenção e escrita. Reteste em MinIO isolado: HEAD/GET 200 no prefixo, 404 para chave ausente, 403 fora do prefixo e na listagem; bytes, versão e retenção preservados. Responsável pela frente: Infra/Report. Estado: corrigido e retestado.

### INC-03 — JWKS público direcionado à SPA (Alta)

Fonte: [argos-infra PR #85 (integrado)](https://github.com/Argos-Exam-Monitor-System/argos-infra/pull/85); T34 e homologação do MSI, contrato API-Q-07. GET /.well-known/jwks.json devolvia 200 com HTML, não JSON com chaves. Causa: fallback do Nginx sem rota exata. Correção: encaminhar somente esse caminho à API, preservando URI/query.

Reteste: HTTPS local com templates reais e serviços sintéticos reproduziu falha antes e passou depois; Nginx, Compose, controles de acesso e log validados. O PR não realizou deploy; a homologação do MSI posteriormente registra o JWKS corrigido, sem substituir validação integral de login/assinatura (argos-client PR #33). Responsável: Infra, com Client.


---

## 3. Identidade, auditoria e interface

### INC-04 — Atribuição automática de papéis SUAP (Alta)

Fonte: [argos-infra PR #73 (integrado)](https://github.com/Argos-Exam-Monitor-System/argos-infra/pull/73); T33, CT-001/003, NFR-02. Problema: provisionamento dos grupos/mappers não atribuía papéis automaticamente como esperado. Correção: mappers nativos, alunos como participante, docentes como professor, sync FORCE e migração idempotente; preservação dos coordenadores.

Reteste: 27 verificações de infra, 23 testes de autorização no backend e 18 no Dashboard aprovados, além da homologação institucional registrada. Produção ainda não marcada como validada no PR. Responsável pela frente: Infra/identidade. Estado: corrigido, com limite de homologação registrado.

### INC-05 — Falta de registro de criação de sessão na auditoria (Média)

Fonte: [argos-backend PR #63 (integrado)](https://github.com/Argos-Exam-Monitor-System/argos-backend/pull/63); T52/NFR-10. Criação de sessão sem registro session.created na trilha. Causa: evento de criação não publicado para o ouvinte de auditoria. Correção: publicar SessaoCriada na transação e persistir após commit, com UUID do responsável, instante original e deduplicação.

Reteste: 571 testes focados aprovados, incluindo rollback, reentrega, filtros e autorização. Homologação em produção ainda não marcada. Responsável pela frente: Backend; apresentação depende da interface correspondente. Estado: corrigido e retestado no escopo informado.

### INC-06 — Print pendente não apresentado na interface (Baixa)

Fonte: [argos-dashboard PR #59 (integrado)](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/pull/59); T26, CT-061/NFR-23. Quando evento chegava antes do JPEG, a área da evidência não aparecia. Causa observada: renderização não reservava área na condição de print pendente. Correção: indicador de carregamento, busca apenas em received/received_late e substituição pela imagem.

Reteste: 249 testes aprovados em 13 arquivos, build/lint/formatação; Playwright/Edge com login real e metadados sintéticos, desktop e 390 px. Responsável pela frente: Dashboard. Estado: corrigido e retestado no escopo informado.

Os vínculos com casos e requisitos acima são associações de rastreabilidade desta consolidação, não novos resultados PASS de casos oficiais.


---

## 4. Desvios de ensaio e riscos residuais

Os itens abaixo não foram contados como defeitos formais de produto. São ocorrências de ambiente, preparação ou lacunas de evidência que afetam a conclusão dos testes.

| Ocorrência | Causa / tratamento | Situação |
| --- | --- | --- |
| T39 — piloto interrompido | Token padrão de 300 s menor que janela potencial de 360 s. Renovação OAuth em memória validada; piloto anterior sem POST. | Resolvido para o ensaio |
| T39 — 61 pedidos em piloto de 60 | Iteração adicional na fronteira do executor k6; limite de submissões pelo índice e coleta de recursos corrigidos. | Retestado; piloto excluído das medianas |
| T39 — NFR-36 inconclusivo | R3/R6 não mantiveram fila mínima de três mensagens prontas. Critérios preservados. | Repetição futura; não é defeito comprovado |
| T26 — primeira tentativa PD-15 | Falha de inicialização RabbitMQ: 150 respostas 503, zero 202. Nova sessão após importação da topologia e quatro consumidores confirmados: 150/150 alertas. | Retestado; tentativa excluída da latência |
| Evidence — 4 entregas atrasadas | 50/50 persistidas, quatro após atraso; causa não informada, sem perda relatada. | Sucesso informado; anexar tempos e logs |
| T38 — execução sem resultados finais | Registro inicial sem serviços locais e bloqueio T23 na revisão de 08/12. Issue encerrada; relatório de execução final não localizado. | Coletar evidências com Infra |
| Backend — build local MinIO | Na T41, build sem BuildKit falhou na imagem do MinIO; ocorreu também no develop puro. CI do PR passou. | Falha de ambiente; não imputar ao produto |

Fontes: [SPEC-019](https://github.com/Argos-Exam-Monitor-System/argos-infra/blob/develop/docs/infra/specs/019-escala-relatorios-load-007.md); [T38](https://github.com/Argos-Exam-Monitor-System/argos-infra/blob/develop/carga/resultados/README.md); [T41 Backend](https://github.com/Argos-Exam-Monitor-System/argos-backend/pull/56); [SPEC-012 / PD-15](https://github.com/Argos-Exam-Monitor-System/argos-dashboard/blob/develop/docs/specs/012-sessao-ao-vivo.md); resultado local Evidence informado.

## 5. Encerramento e ações

Os seis registros principais têm correções documentadas; não se identificou outro bug formal no recorte consultado. Isso não comprova ausência de defeitos abertos fora das fontes analisadas. Priorizar homologação das correções de identidade, JWKS e auditoria no ambiente alvo, validar lacunas de cobertura e obter evidências faltantes. Não declarar aceite formal de severidades altas sem revisão.

O Plano de Testes v5.6, seção 21, exige descrição, requisito/caso, passos, resultado esperado/obtido, severidade, prioridade, evidência, responsável e status. Para INC-02 a INC-06, a reprodução foi reconstituída dos PRs e os responsáveis são frentes técnicas, não novas atribuições pessoais. Priorização sugerida: Alta para INC-01 a INC-04, média para INC-05 e baixa para INC-06.

Revisão da equipe: pendente. Revisão por outra pessoa: pendente. Nenhuma issue foi criada, alterada ou fechada por esta consolidação.
