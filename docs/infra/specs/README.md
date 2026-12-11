# Especificações por issue

SDD começa por uma spec revisada e aprovada, que estabelece o escopo verificável antes da implementação. Copie [TEMPLATE.md](TEMPLATE.md) para `NNN-descricao-curta.md`, usando o número da issue de infra com zeros à esquerda (por exemplo `006-realm-keycloak.md`). Consulte a [SPEC-006](006-realm-keycloak.md) para um exemplo preenchido.

Fluxo: identificar issue; criar spec; relacionar requisitos e casos; revisar e aprovar; versionar no Git; solicitar implementação ao agente; elaborar plano técnico; implementar apenas escopo aprovado; testar e registrar evidências; abrir PR; obter revisão de outro integrante; confirmar CI; integrar ao `develop`; atualizar issue e spec. Se fontes divergirem, pedir decisão à equipe. Uma spec retrospectiva documenta evidências posteriores e não comprova aprovação histórica.

Prompt futuro: “Implemente a issue indicada seguindo o AGENTS.md e sua especificação em docs/infra/specs/.” O agente deve verificar a aprovação antes de iniciar. Status de teste (PASS, FAIL, BLOCKED, A EXECUTAR) é independente do status da spec/implementação.

Status permitidos: AGUARDANDO ESPECIFICAÇÃO, RASCUNHO, APROVADA, EM IMPLEMENTAÇÃO, EM TESTES, EM REVISÃO, CONCLUÍDA, BLOQUEADA. A tabela combina registros históricos e atualizações por SPEC. Consulte a SPEC e o guia operacional vigente para os detalhes; issue fechada não prova critérios ou testes. Consultar issue para detalhes e dependências externas completas. `—` significa não informada na issue.

| Issue | Tarefa | Título | Spec | Status | Dependências | Pendências |
| --- | --- | --- | --- | --- | --- | --- |
| [#1](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/1) | — | Provisionar serviços locais | [001](001-servicos-locais.md) | CONCLUÍDA | — | Testes históricos não comprovados |
| [#2](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/2) | — | Variáveis e segredos locais | [002](002-variaveis-locais.md) | CONCLUÍDA | #1 | Testes históricos não comprovados |
| [#3](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/3) | — | Realm e clients para desenvolvimento | — | CONCLUÍDA | #1, #2 | Fechada no GitHub; artefatos não localizados; #6 |
| [#4](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/4) | — | Execução local e troubleshooting | [004](004-documentacao-local.md) | CONCLUÍDA | #1, #2, #3 | Cobertura integral não comprovada |
| [#5](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/5) | — | Arquitetura e contratos semana 1 | — | CONCLUÍDA | Infra #1 e outros repositórios #1 | Artefato não localizado; escopo antigo diverge de fontes atuais |
| [#6](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/6) | T02 | Realm versionado do Keycloak | [SPEC-006](006-realm-keycloak.md) | EM TESTES | — | URL pública T50; contratos e integrações pendentes |
| [#7](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/7) | T03-infra | Merge e proteção do main | — | AGUARDANDO ESPECIFICAÇÃO | — | Aprovação e detalhamento |
| [#8](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/8) | T04 | Reunião divisão | — | CONCLUÍDA | — | Evidência de reunião não localizada |
| [#9](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/9) | T45 | Pendências do Plano de Testes | — | AGUARDANDO ESPECIFICAÇÃO | — | Plano e decisões a revisar |
| [#10](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/10) | T50 | Domínio, máquina e cadastro SUAP | — | AGUARDANDO ESPECIFICAÇÃO | — | Definições externas |
| [#11](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/11) | T08 | Filas com DLQ e buckets com Object Lock e retenção | [SPEC-011](011-filas-dlq-object-lock-retencao.md) | EM TESTES | — | v1.1 — revisão PR #28: Quorum/3 tentativas e prefixos; resultados em tests/t08/RESULTADOS-PR28.md; casos integrais e CI T40 pendentes |
| [#12](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/12) | T34 | Dockerfiles, Compose de produção e deploy | [SPEC-012](012-compose-producao-deploy.md) | EM REVISÃO | #7, #29, #10 | T34 encerrada; procedimento corrente no [guia de deploy](../deploy.md) |
| [#13](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/13) | T44 | Artefatos de gerência | — | AGUARDANDO ESPECIFICAÇÃO | — | Fontes de planejamento |
| [#14](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/14) | T33 | Federação SUAP | [SPEC-014](014-federacao-keycloak-suap.md) | EM TESTES | #6, #12, #10, #29 | Provisionamento dos papéis e preparação com SUAP inicialmente desabilitado validados nos dois realms com OAuth2 sintético. Homologação institucional pendente |
| [#15](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/15) | T35-infra | Observabilidade | [SPEC-015](015-observabilidade-prometheus-grafana.md) | EM TESTES | #12 | Revisão 1.2 com subida padrão, rotas administrativas, coleta da T22 e logs estruturados. Resultados em tests/t35/RESULTADOS.md |
| [#16](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/16) | T40-infra | Validação do Compose no CI | [SPEC-016](016-validacao-compose-ci.md) | EM TESTES | #7 | PRs #35/#49 integrados, produção obrigatória e aviso removido; timeout/README ajustados na T33; Ruleset consultado sem alteração; CA-07 remoto A EXECUTAR |
| [#17](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/17) | T36 | Ensaio 1 | — | CONCLUÍDA | Dashboard #12, client #15, report #1 | Execução não verificada |
| [#18](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/18) | T38 | Testes de carga LOAD-001 a LOAD-004 | [SPEC-018](018-testes-carga-load-001-004.md) | EM TESTES | #12, T16, T22, T23, T27, T35, T48 | Validação estática concluída. Smoke e casos oficiais a executar. Critério de evidências do LOAD-003 depende da T23. CI remoto e revisão pendentes |
| [#19](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/19) | T39 | Escala de relatórios | [SPEC-019](019-escala-relatorios-load-007.md) | EM REVISÃO | report #1, #15, backend #22 e #16 | Seis rodadas e 540 PDFs verificados. Ganho inconclusivo. MQ-013 e NFR-35 passaram. Relatório e evidências prontos para revisão |
| [#20](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/20) | T37 | Executar Plano 5.5 | — | CONCLUÍDA | #17 | Resultados não verificados; plano indisponível |
| [#21](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/21) | T42 | Relatórios de testes | — | AGUARDANDO ESPECIFICAÇÃO | T41 nos outros repositórios | Resultados e relatórios |
| [#22](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/22) | T43-infra | LGPD e README | [SPEC-022](022-lgpd-readme-infra.md) | EM REVISÃO | #12, PR #28 | NFR-04 FAIL na verificação técnica. Revisão humana e integração pendentes |
| [#23](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/23) | T46 | Kanban e diário de bordo | — | CONCLUÍDA | — | Evidências não verificadas |
| [#24](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/24) | T47 | Tag v1.0 nos seis repositórios | — | AGUARDANDO ESPECIFICAÇÃO | #22 e T43 nos outros repositórios | Publicação e revisão |
| [#51](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/51) | T56 | Deploy automático por release | [SPEC-051](051-deploy-automatico-por-release.md) | EM TESTES | #12, #24 | Deploy por release validado na dashboard (`v0.0.0`); faltam CA-03 e CA-05, o `deploy.yml` na `main` do backend e do evidence e o PR #54 |
| [#29](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/29) | T55 | Realm: validade dos tokens e realm de produção | [SPEC-029](029-realms-validade-tokens-producao.md) | EM TESTES | #6 | Realms em keycloak/realms conforme INF-I8, 18000/36000 e URLs parametrizadas; revalidação em tests/t55/RESULTADOS-POS-MERGE.md; inatividade >30 min, domínio T50, Compose definitivo T34, CI remoto e revisão pendentes |

| [#89](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/89) | Correção CI | Regressão do tema Keycloak | [SPEC-089](089-ci-tema-keycloak-login-local.md) | EM TESTES | PR #82, #14 | CI nas duas versões e revisão humana pendentes; divergência de política a conciliar |

Issues abertas não fornecem evidência suficiente para distinguir implementação, testes ou revisão: não se infere progresso da ausência de labels. Fechadas sem evidência técnica suficiente não receberam spec retrospectiva.

Personalização aprovada em 08/12/2026, com issue a associar pela equipe:
[tema de login Keycloak](RASCUNHO-tema-login-keycloak.md), EM REVISÃO. Alternativa
local originalmente exclusiva do desenvolvimento; o PR #82 alterou a condição
do tema. A [SPEC-089](089-ci-tema-keycloak-login-local.md) registra a regressão
e a divergência de política, sem alterar a configuração real.
