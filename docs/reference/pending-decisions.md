# Decisões e divergências pendentes

Fonte: [Plano v5.4, seção 15](README.md), 30/11/2026, e [issue #9](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/9), consultada em 01/12/2026. Os PD oficiais e seus requisitos, casos e dependências completos permanecem na fonte; não os renumere. A #9 relata decisões de 01/12 para PD-01, PD-07, PD-08, PD-09 e PD-18 e solicita registrá-las no plano; a incorporação e revisão permanecem pendentes. Ela lista PD-04, PD-05, PD-06, PD-10, PD-13, PD-14, PD-15, PD-17 e PD-19 para tratamento. PD-12 é citado no plano para navegadores não suportados. Confirme o estado com a equipe e relacione os casos e requisitos da fonte antes de aprovar specs.

Na tabela, a situação corresponde ao plano v5.4; “relatada na #9” significa que a issue registra uma decisão posterior, ainda a incorporar e revisar no plano. As referências RF/RNF/RN também são a origem documentada; DER significa modelo de dados. Os casos permanecem planejados.

| Item | Descrição | Requisitos/origem | Casos afetados | Situação e dependências |
| --- | --- | --- | --- | --- |
| PD-01 | Representação de alertas e interrupções | RF-05, RF-22, RF-34–36, RF-39, RNF-21, RNF-31, RN-13; DER | CT-030, CT-052, CT-062, CT-104, CT-105, NFR-21 | Decisão relatada na #9; depende de atualizar plano e modelo. |
| PD-02 | Envio de evidência pendente após encerramento | RNF-14, RNF-23, RN-18 | EVD-013, EVD-016, TRN-18 | Resolvida em 30/11 segundo plano. |
| PD-03 | Registro de título de janela | RF-29, RNF-04 | CT-045, NFR-04 | Resolvida em 30/11 segundo plano. |
| PD-04 | Divisão da verificação de hash | RNF-22 | EVD-012, EVD-020, NFR-22, NFR-22B | Proposta no plano; #9 pede registro. |
| PD-05 | Sair da sessão antes do fim | RF-24, RF-41 | CT-079 | Pendente; #9 prioriza decisão. |
| PD-06 | Entrega e guarda de chave HMAC; reinício sem rede | RNF-21 | CT-089, CT-097 | Pendente; #9 pede registro. |
| PD-07 | Hash e cardinalidade de evidência em recaptura | RNF-26; DER | DER-008, EVD-018, EVD-021, EVD-022 | Decisão relatada na #9; depende de atualizar plano e modelo. |
| PD-08 | Edição e exclusão de preset em uso | RF-08, RF-09, RF-25; DER | CT-109, CT-110 | Decisão relatada na #9; depende de atualizar plano. |
| PD-09 | Novo pedido após recusa | RF-21; DER | CT-108, DER-004 | Decisão relatada na #9; depende de atualizar plano. |
| PD-10 | Cliente offline e mudança de horário-limite | RF-14, RNF-24 | CT-100 | Pendente; #9 pede registro. |
| PD-11 | Consulta do coordenador em sessão alheia | RN-11, RF-49 | CT-111 | Resolvida em 30/11 segundo plano. |
| PD-12 | Navegadores não suportados | RF-31, RF-32 | CT-096 | Parcialmente resolvida; tratamento de navegadores pendente. |
| PD-13 | Lista após rejeição de assinatura | RNF-29 | NFR-29 | Pendente; #9 pede registro. |
| PD-14 | SUAP/Keycloak indisponível ou token vencido | RF-03 | CT-098, CT-099 | Pendente; #9 prioriza decisão. |
| PD-15 | Latência da dashboard | RNF-09 | NFR-09, LOAD-001 | Pendente; depende de definição da equipe. |
| PD-16 | Sites esperados e DNS do laboratório no escopo | RF-50, RF-51 | CT-071, CT-072 | Resolvida em 30/11 segundo plano. |
| PD-17 | Legibilidade com dois monitores | RNF-28 | NFR-28 | Pendente; critério no plano é proposta. |
| PD-18 | Unicidade do código de ingresso | DER | DER-003 | Decisão relatada na #9; depende de atualizar plano e modelo. |
| PD-19 | Driver, DNS cifrado e ECH | RF-52, RF-53 | CT-117 | Pendente; depende de viabilidade institucional. |

Outras lacunas:

| Item | Situação e dependências |
| --- | --- |
| #3 / #6 | #3 fechada sem realm versionado visível nesta árvore; #6 aberta aguarda spec do responsável. |
| #5 | Issue fechada descreve arquitetura antiga e contratos não localizados nesta árvore; comparar com fontes atuais antes de uso. |
| Plano 5.5 | Não localizado; necessário recuperar versão e revisar rastreabilidade. |

Os identificadores PD usados em documentação do backend para lacunas de SDD não são necessariamente os PD oficiais do Plano; não os equipare.
