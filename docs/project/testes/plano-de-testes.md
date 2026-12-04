# Plano de Testes do Projeto

Casos, dados, critérios e rastreabilidade · **Versão 5.6 — 01 dez. 2026**

> **Origem.** Convertido em 03/12/2026 do `ARGOS_Plano_de_Testes_v5.6.docx` (Drive, pasta "Documentos atualizados (01-12)"). A partir desta conversão, este arquivo é o original; o Drive guarda só exportações.
>
> **Decisões posteriores.** Itens marcados como pendentes na seção 15 podem já ter sido decididos depois de 01/12. Vale o [registro de decisões](../decisoes.md); a atualização dos casos afetados é da T45.

## Controle de versão

**Tabela 1 — Controle de versão**

| Versão | Data | Status | Descrição |
| --- | --- | --- | --- |
| 4.0 | 29 set. 2026 | Atualizada — em refinamento | Atualização da estratégia/plano para o conjunto atual de requisitos, casos de uso, arquitetura e DER. |
| 4.1 | 16 nov. 2026 | Atualizada — em refinamento | Incorporação das decisões de arquitetura: Serviço de Evidências como microsserviço, relatórios assíncronos gerados pela API, integridade de eventos e evidências, filas de mensageria e novos casos de teste. |
| 5.0 | 26 nov. 2026 | Atualizada — em refinamento | Revisão completa a partir das decisões de 26/11: perfis Professor, Coordenador e Participante, uso exclusivo nos laboratórios, presets de blacklist, cliente protegido, modos de captura, alertas com evidência, relatórios PDF geral e individual e nova numeração dos requisitos. |
| 5.1 | 26 nov. 2026 | Atualizada — em refinamento | Conferência com o Documento de Requisitos: novos casos CT-075 a CT-111, EVD-020 a EVD-022 e NFR-22B; divisão de casos compostos; seção de itens pendentes de decisão (PD-01 a PD-18); regra de prioridade e critérios de saída mensuráveis; prefixo TRN para os testes de regras de negócio; rastreabilidade alinhada entre as tabelas; numeração sequencial das tabelas. |
| 5.2 | 30 nov. 2026 | Atualizada — em refinamento | Fechamento de itens pendentes: PD-02 (envio de evidências até 10 minutos após o encerramento), PD-03 (título da janela gravado como registro), PD-11 (coordenador acompanha sessões em andamento em modo consulta), PD-12 reduzido a navegadores não suportados (sinais gerais listados na RN-19) e PD-16 (RF-50 e RF-51 incluídos no Escopo como desejáveis). |
| 5.3 | 30 nov. 2026 | Atualizada — em refinamento | Inclusão do serviço auxiliar de rede como desejável (RF-52, RF-53 e RNF-34): consultas DNS e SNI das conexões do computador, com casos CT-112 a CT-117, NFR-34 e item pendente PD-19 (DNS cifrado, Encrypted Client Hello e instalação do driver). O serviço não é representado na arquitetura desta entrega. |
| 5.4 | 30 nov. 2026 | Atualizada — em refinamento | Serviço de Relatórios como microsserviço (Java/Spring Boot com JasperReports): consome api.relatorios.gerar, gera os PDFs, grava no MinIO, publica a conclusão e escala em várias instâncias (RNF-35 e RNF-36). Novos casos MQ-012, MQ-013, RPT-008, RPT-009, NFR-35, NFR-36 e LOAD-007. |
| 5.5 | 01 dez. 2026 | Atualizada — em refinamento | Serviço de Relatórios passa a buscar os dados da sessão na API, com chave dedicada, sem acesso ao banco; prints e PDFs chegam à dashboard pela API, sem expor o MinIO. Novo caso CT-118. |
| 5.6 | 01 dez. 2026 | Atualizada — em refinamento | Fechamento de itens pendentes com o DER rev. 3: PD-01 (alertas do sistema central na tabela Eventos, com origem e classificação; intervalo de interrupção como eventos de desconexão e de retorno), PD-07 (uma evidência por evento; nova captura gera novo evento; sha256 não é único), PD-08 (editar preset não altera sessão já criada; exclusão lógica de preset em uso), PD-09 (recusado pode pedir de novo na mesma participação) e PD-18 (código único apenas entre sessões não finalizadas). Casos afetados atualizados. |

_Fonte: Elaborado pela equipe (2026)._

Este documento deve ser atualizado sempre que ocorrer alteração relevante nos requisitos, casos de uso, arquitetura, modelo de dados ou no fluxo de mensageria que afete a abordagem de testes.

## 1 Introdução

Este Plano de Testes detalha a execução da estratégia de testes do ARGOS, transformando requisitos, casos de uso, arquitetura e modelo de dados em cenários verificáveis. O plano organiza casos de teste, dados, ambientes, critérios e rastreabilidade para a versão atual do projeto.

Esta versão considera os perfis Professor, Coordenador e Participante, o uso exclusivo do ARGOS nos computadores dos laboratórios, a integração institucional via SUAP, o uso de Keycloak, RabbitMQ, PostgreSQL, MinIO, do Serviço de Evidências e do Serviço de Relatórios, a blacklist da sessão formada por presets e sinais gerais, a geração assíncrona de relatórios em PDF pelo Serviço de Relatórios e a numeração RF-01 a RF-53, RNF-01 a RNF-36 e RN-01 a RN-23 do Documento de Requisitos.

A versão 5.1 resulta da conferência do plano com o Documento de Requisitos. Foram incluídos casos para os trechos de requisitos que ainda não tinham teste e para cenários de segurança e resiliência, e foram separados os casos que reuniam mais de um cenário. Os pontos que dependem de decisão da equipe estão reunidos na seção 15 e identificados nos casos pelo código PD.

## 2 Objetivos do plano

Validar os requisitos funcionais RF-01 a RF-53.

Validar os requisitos não funcionais RNF-01 a RNF-36 conforme aplicabilidade.

Validar as regras de negócio RN-01 a RN-23.

Cobrir os casos de uso do diagrama atual sem criar associações não documentadas.

Validar as integrações da arquitetura C2.

Verificar persistência e integridade do modelo de dados.

Validar os modos de captura do cliente em computador com a configuração do laboratório, com apoio do programa provocador.

Validar evidências, relatórios, mensageria e resiliência.

Manter rastreabilidade entre requisito, caso de uso e caso de teste e registrar o que depende de decisão da equipe.

## 3 Itens de teste

**Tabela 2 — Itens de software sob teste**

| Item | Tecnologia / integração | Foco |
| --- | --- | --- |
| Cliente ARGOS | Rust / Windows / REST / HTTPS / SQLite / UI Automation | Inicialização com o Windows, proteção do processo, autenticação, aviso de monitoramento, ingresso, modos de captura, classificação pela blacklist, assinatura HMAC, fila local e envio de eventos à API e de evidências ao Serviço de Evidências. |
| Dashboard Web | React / HTTPS / OIDC / SSE | Professor e Coordenador; presets, sessões, aprovação de ingressos, acompanhamento com destaque e som para alertas, evidências, relatórios e histórico de todas as sessões. |
| API / Serviços Centrais | Java / Spring Boot / REST / SSE / AMQP / TLS | Regras de negócio, catálogo e presets, blacklist assinada e versionada, ingestão, reaplicação da blacklist, verificação de integridade, alertas, autorização e publicação dos pedidos de relatório. |
| Serviço de Relatórios | Java / Spring Boot / JasperReports / AMQP / S3 API | Consumo de api.relatorios.gerar, busca dos dados da sessão na API com chave dedicada, PDFs geral e individual, idempotência por relatório, DLQ, gravação no MinIO, publicação da conclusão e operação com várias instâncias. |
| Serviço de Evidências | Rust / Axum / REST / AMQP / S3 API | Recebimento de prints, validação de token, tamanho, tipo e resumo SHA-256, gravação no MinIO e aviso de recebimento. |
| Keycloak | OIDC / OAuth2 / HTTPS | IAM, emissão/validação de tokens, papéis Professor e Coordenador e controle de acesso. |
| RabbitMQ | AMQP / AMQPS / TLS | Filas internas de eventos de monitoramento, avisos de evidência recebida e solicitações de relatório. |
| PostgreSQL | SQL / TLS | Sessões, presets, catálogo, usuários, participações, computadores, conexões, eventos, evidências e relatórios. |
| MinIO | S3 API / HTTPS | Evidências e relatórios, com proteção contra alteração e retenção de 180 dias; sem acesso direto do cliente. |
| SUAP | Serviço institucional | Autenticação institucional integrada ao IAM. |

_Fonte: Baseado na arquitetura e no escopo atuais._

## 4 Cobertura dos casos de uso

**Tabela 3 — Cobertura dos casos de uso**

| Ator | Caso de Uso | Casos de teste |
| --- | --- | --- |
| Participante | Autenticar-se via Sistema Institucional | CT-003, CT-004, CT-098\*, CT-099\* |
| Participante | Aceitar Aviso de Monitoramento | CT-022, CT-023, CT-077 |
| Participante | Ingressar em uma Sessão | CT-005, CT-006, CT-007, CT-020, CT-021, CT-024, CT-025, CT-026, CT-030, CT-031, CT-078, CT-097 |
| Participante | Sair de uma Sessão | CT-079\* — sem RF próprio (Questão em aberto 9; PD-05) |
| Professor | Autenticar-se via Sistema Institucional | CT-001, CT-002, CT-091 |
| Professor | Gerenciar Presets de Blacklist | CT-008, CT-009, CT-010, CT-011, CT-075, CT-109, CT-110 |
| Professor | Criar e Gerenciar Sessão de Avaliação | CT-012, CT-013, CT-014, CT-015, CT-016, CT-017, CT-018, CT-019, CT-075, CT-076, CT-100\* |
| Professor | Selecionar Preset de Blacklist da Sessão | CT-012, CT-013, CT-075, CT-076 |
| Professor | Conferir e Aprovar Participantes | CT-026, CT-027, CT-028, CT-029, CT-032, CT-078, CT-108 |
| Professor | Acompanhar Eventos e Alertas da Sessão | CT-033, CT-036, CT-037, CT-038, CT-039, CT-040, CT-041, CT-042, CT-043, CT-044, CT-045, CT-046, CT-047, CT-048, CT-049, CT-050, CT-051, CT-052, CT-053, CT-054, CT-055, CT-056, CT-057, CT-058, CT-059, CT-060, CT-061, CT-071, CT-072, CT-079\*, CT-080, CT-081, CT-082, CT-083, CT-084, CT-095, CT-096\*, CT-101, CT-102, CT-103, CT-104, CT-105, CT-106, CT-107, MQ-001, MQ-002, MQ-004, MQ-008, MQ-011, EVD-001, EVD-002, EVD-003, EVD-004, EVD-005, EVD-006, EVD-008, EVD-019, EVD-021, EVD-022, CT-112, CT-113, CT-114, CT-115, CT-116, CT-117\* |
| Professor | Marcar Alerta como Analisado | CT-062 |
| Professor | Solicitar e Consultar Relatórios | CT-063, CT-064, CT-065, CT-085, CT-086, CT-087, MQ-006, RPT-001, RPT-002, RPT-005 |
| Professor | Consultar Histórico das Próprias Sessões | CT-066, CT-069, EVD-009, RPT-007 |
| Coordenador | Consultar Histórico de Todas as Sessões | CT-061, CT-067, CT-068, CT-070, CT-092, CT-093, CT-111, EVD-004, EVD-008, RPT-006 |
| Coordenador | Casos de uso herdados do Professor | Mesmos casos do Professor, executados com usuário coordenador |
| — | Sem caso de uso específico (comportamento do Cliente) | CT-034, CT-035, CT-109 |

_Fonte: Derivada da matriz de rastreabilidade (seção 18). Casos marcados com \* dependem de decisão da equipe (seção 15)._

O Coordenador é uma especialização do Professor: herda seus casos de uso e, além deles, consulta o histórico, os relatórios e as evidências de todas as sessões, sem alterar os registros históricos nem conduzir sessões de outros professores. O Professor acessa somente as próprias sessões. O papel de Coordenador é atribuído pelo administrador do sistema no Keycloak (RN-23).

O RF-25 (obtenção da blacklist pelo cliente) descreve um comportamento do Cliente que não corresponde a nenhum caso de uso do diagrama; por isso aparece como “sem caso de uso específico”, sem associação inventada.

## 5 Ambiente e topologia de testes

O ambiente deverá reproduzir a topologia da arquitetura atual e permitir isolar falhas de comunicação, autenticação, mensageria, persistência e armazenamento de objetos.

Os testes do cliente são executados em computador com a mesma configuração do laboratório: Windows 10 ou 11, conta de participante sem privilégios de administrador, Google Chrome e Microsoft Edge instalados e o programa provocador, que simula os cenários de cada modo de captura.

Fluxo funcional de referência: Participante → Cliente ARGOS → REST/HTTPS → API Central; eventos aceitos → RabbitMQ → processamento; Cliente → Serviço de Evidências → MinIO, com aviso pelo RabbitMQ; Dashboard → API Central (REST + SSE); API → RabbitMQ → Serviço de Relatórios, que busca os dados da sessão na API com chave dedicada e lê os prints no MinIO → PDF no MinIO, com conclusão pelo RabbitMQ; API ↔ Keycloak ↔ SUAP; API ↔ PostgreSQL; API ↔ MinIO para entregar evidências e relatórios à dashboard.

Premissa (RN-01): o uso exclusivo nos computadores dos laboratórios é garantido pela instalação do cliente feita por administrador. O sistema não mantém cadastro de computadores do laboratório, por isso essa regra não é verificada por caso de teste.

## 6 Massas e dados de teste

**Tabela 4 — Massas de teste**

| Massa | Dados previstos | Uso |
| --- | --- | --- |
| Usuários | Professores A e B, coordenador, participantes; contas válidas e inválidas; usuário do Windows diferente do usuário SUAP; token válido de participante usado na Dashboard; token expirado. | Autenticação, RBAC e divergência de identidade. |
| Computadores | Computadores com a configuração do laboratório (Windows 10 e 11), identificadores distintos, um e dois monitores Full HD. | Identificação, troca de computador e captura. |
| Catálogo e presets | Itens de programa, site, extensão de navegador, extensão do VS Code, aplicativo de comunicação e sinal geral; presets do sistema e de professores; cópias de presets; preset em uso por sessão. | Blacklist da sessão. |
| Sessões | Estados criada, em\_andamento e finalizada; horário-limite curto; código válido, trocado e de sessão finalizada; sessão mais longa que a validade do token. | Ciclo de vida e ingresso. |
| Participações e conexões | Pendente, confirmado, rejeitado e encerrado; online, offline e encerrada; ingresso tardio. | Aprovação e estado operacional. |
| Eventos | Registros e alertas, sequências com lacunas, fim da fila local removido, assinaturas inválidas, divergência de classificação, relógio e fuso alterados, eventos ocorridos antes do fim e enviados depois. | Registro, integridade, ordenação e classificação. |
| Cenários do provocador | Programa renomeado, CLI de IA, janela oculta da captura, overlay, URL da blacklist em janela com e sem foco, painel lateral, extensão, proxy e conexão TCP. | Modos de captura. |
| Ataques ao cliente | Gerenciador de Tarefas, taskkill, Stop-Process, suspensão, depurador, leitura e escrita de memória, injeção de DLL, alteração do diretório de instalação, logoff e desligamento. | Proteção do processo e sinalização. |
| Navegadores e aplicativos | Firefox e Opera (inclusive portáteis); WhatsApp Desktop, Discord e Telegram; extensões de IA do navegador e do VS Code. | Detecção fora do caminho principal. |
| Evidências | Arquivos válidos, acima de 2 MB, de tipo inválido, com hash divergente do envio e do evento, reenviados e idênticos entre dois alertas; condições de indisponibilidade de rede. | Captura, envio, validação, armazenamento e consulta. |
| Relatórios | Sessões com dados consolidados; relatórios geral e individual; estados de geração; solicitação pelo coordenador. | Processamento assíncrono pelo Serviço de Relatórios e armazenamento no MinIO; sessões com 50 participantes, eventos e prints para o teste de carga. |

_Fonte: Elaborado pela equipe (2026)._

## 7 Casos de teste funcionais

Os casos abaixo representam a suíte detalhada. Os status permanecem “A executar” até que a equipe realize a execução e registre as evidências.

Regra de prioridade: a prioridade do caso segue a do requisito no Documento de Requisitos — Essencial → Alta, Importante → Média e Desejável → Baixa. Quando o risco (Estratégia de Testes, seção 8) justifica prioridade maior, a exceção é indicada com asterisco na tabela de requisitos não funcionais.

Casos pendentes de decisão: o resultado esperado indica o código PD correspondente (seção 15). Quando há proposta, ela é registrada para orientar a decisão, mas o caso só é executado depois que a decisão for formalizada.

**Tabela 5 — Casos de teste funcionais e integrados**

| ID | Req./UC | Cenário | Entrada / condição | Resultado esperado | Prior. |
| --- | --- | --- | --- | --- | --- |
| CT-001 | RF-01/RF-03 / UC Autenticar-se | Professor autentica via SUAP | Identidade institucional válida | Acesso autorizado à Dashboard Web. | Alta |
| CT-002 | RF-01 | Professor sem autenticação válida | Token inválido ou ausente | Acesso à Dashboard negado. | Alta |
| CT-003 | RF-02/RF-03 / UC Autenticar-se | Participante autentica no cliente via SUAP | Login SUAP no navegador (OIDC + PKCE) | Cliente recebe o token e libera o aviso de monitoramento e o código. | Alta |
| CT-004 | RF-02 | Ingresso sem autenticação | Cliente não autenticado | Solicitação de ingresso indisponível. | Alta |
| CT-005 | RF-04 / UC Ingressar | Identificar participante pela identidade SUAP | Participante autenticado | Participação associada à identidade institucional. | Alta |
| CT-006 | RF-05/RN-05A / UC Ingressar | Usuário do Windows diferente do SUAP | Windows com matrícula A e SUAP com matrícula B | Alerta de divergência exibido no pedido de ingresso. | Média |
| CT-007 | RF-06 / UC Ingressar | Identificar computador do laboratório | Cliente em computador do laboratório | Computador identificado e associado à sessão e ao participante. | Alta |
| CT-008 | RF-07 / UC Gerenciar Presets | Consultar catálogo da blacklist | Catálogo com programas, sites, extensões e sinais gerais | Itens exibidos com suas características de reconhecimento. | Alta |
| CT-009 | RF-08 / UC Gerenciar Presets | Criar preset com itens do catálogo e livres | Itens do catálogo, um programa .exe e um domínio | Preset salvo com todos os itens. | Alta |
| CT-010 | RF-09 | Usar preset de outro professor | Preset criado pelo professor A | Professor B seleciona o preset; autor exibido. | Média |
| CT-011 | RF-10/RN-20 | Editar preset de outro autor | Professor B edita preset de A | Cópia de B criada com origem registrada; original inalterado. | Média |
| CT-012 | RF-11 / UC Gerenciar Sessão | Criar sessão válida | Título, turma, descrição, horário-limite e preset | Sessão criada no estado criada. | Alta |
| CT-013 | RF-11 | Criar sessão sem campo obrigatório | Sem horário-limite ou sem preset | Criação impedida e erro apresentado. | Alta |
| CT-014 | RF-12 | Validade do código de ingresso | Sessão criada, em andamento e finalizada | Código aceito até o encerramento e recusado depois. | Alta |
| CT-015 | RF-12 | Trocar código de ingresso | Professor gera novo código | Novo código aceito; código anterior recusado. | Alta |
| CT-016 | RF-13 / UC Gerenciar Sessão | Iniciar sessão | Sessão criada | Estado passa para em\_andamento. | Alta |
| CT-017 | RF-14 | Alterar horário-limite durante a sessão | Sessão em andamento com clientes conectados | Novo horário gravado e recebido pelos clientes no heartbeat seguinte. | Média |
| CT-018 | RF-15 | Encerrar sessão pelo professor | Sessão em andamento | Estado finalizada e monitoramento encerrado nos clientes. | Alta |
| CT-019 | RF-15/RN-07 | Encerramento automático | Horário-limite atingido sem encerramento | Sessão finalizada automaticamente. | Alta |
| CT-020 | RF-16 | Cliente inicia com o login do Windows | Login de participante no computador | Cliente em segundo plano; ícone em preto e branco na área de notificação. | Alta |
| CT-021 | RF-16 | Ícone durante a sessão | Participação aprovada e sessão em andamento | Ícone colorido; volta ao preto e branco ao fim. | Alta |
| CT-022 | RF-17/RN-21 / UC Aceitar Aviso | Recusar aviso de monitoramento | Participante não aceita | Pedido de ingresso não é enviado. | Alta |
| CT-023 | RF-17 / UC Aceitar Aviso | Aceitar aviso de monitoramento | Participante aceita | Aceite registrado com data e hora. | Alta |
| CT-024 | RF-18 / UC Ingressar | Ingresso com código válido | SUAP, aceite e código válido | Pedido registrado como pendente. | Alta |
| CT-025 | RF-18/RN-02 | Ingresso com código inválido | Código inexistente ou de sessão finalizada | Ingresso negado. | Alta |
| CT-026 | RF-19/RF-20 / UC Conferir e Aprovar | Situação inicial do ambiente | Extensão de IA e programa da blacklist abertos | Professor vê participante, computador e itens do ambiente antes de aprovar. | Alta |
| CT-027 | RF-21 / UC Conferir e Aprovar | Aprovar participante | Pedido pendente | Status confirmado; monitoramento inicia se a sessão estiver em andamento. | Alta |
| CT-028 | RF-21 | Recusar participante | Pedido pendente | Status rejeitado e recusa informada no cliente. | Alta |
| CT-029 | RF-21/RN-22 | Ingresso após o início | Sessão em andamento | Pedido aprovado pelo professor; monitoramento inicia na aprovação. | Alta |
| CT-030 | RF-22 | Retorno após queda de rede | Rede interrompida por 1 minuto | Cliente volta à mesma sessão sem código; o intervalo fica registrado como eventos de desconexão e de retorno gerados pelo sistema central (PD-01, resolvido). | Média |
| CT-031 | RF-22 | Retorno após reinício do computador | Reinício durante a sessão | Cliente reabre no login e volta à sessão sem nova aprovação, sem falso alerta de lacuna na sequência. | Média |
| CT-032 | RF-23 / UC Conferir e Aprovar | Trocar de computador | Professor autoriza a troca | Nova conexão na mesma participação; histórico único. | Média |
| CT-033 | RF-24/RN-06 | Monitoramento antes do início | Participante aprovado e sessão criada | Nenhum evento de monitoramento é coletado. | Alta |
| CT-034 | RF-25/RNF-29 | Obter blacklist assinada e versionada | Sessão iniciada | Cliente obtém a lista e valida a assinatura. | Alta |
| CT-035 | RF-25 | Atualizar blacklist por versão | Professor edita o preset da própria sessão | Versão muda no heartbeat e o cliente baixa a nova lista. | Alta |
| CT-036 | RF-26 / UC Acompanhar | Programa da blacklist aberto | Executável do catálogo aberto | Alerta com nome, caminho, assinatura e print. | Alta |
| CT-037 | RF-26 | Programa renomeado | Executável da blacklist renomeado | Alerta pelo nome original ou pela assinatura. | Alta |
| CT-038 | RF-26 | Ferramenta de IA em terminal | CLI de IA executada via node ou python | Alerta pela linha de comando. | Alta |
| CT-039 | RF-26 | Acesso remoto e máquina virtual | AnyDesk e VirtualBox abertos | Alertas dos sinais gerais correspondentes. | Alta |
| CT-040 | RF-27 | Site da blacklist na aba ativa | chatgpt.com no Chrome e no Edge | Alerta com a URL e print. | Alta |
| CT-041 | RF-27 | URL da blacklist em site liberado | Modo IA da busca do Google | Alerta pela regra de URL. | Alta |
| CT-042 | RF-27 | Janela anônima | Site da blacklist em janela anônima | Alerta gerado normalmente. | Alta |
| CT-043 | RF-28 | Painel lateral de IA | Gemini no Chrome ou Copilot no Edge aberto | Alerta de painel lateral com print. | Média |
| CT-044 | RF-29 | Janela oculta da captura | Janela com WDA\_EXCLUDEFROMCAPTURE (provocador) | Alerta com processo, assinatura e posição da janela. | Alta |
| CT-045 | RF-29 | Título da janela em foco | Troca de janela | Título gravado como registro, inclusive em janelas de navegador. | Alta |
| CT-046 | RF-30 | Extensão de IA no navegador | Extensão do catálogo instalada antes e durante a sessão | Item exibido no ambiente inicial; instalação durante a sessão gera alerta. | Média |
| CT-047 | RF-31 | Monitor adicional e pendrive | Monitor e pendrive conectados durante a sessão | Monitor adicional gera alerta (sinal geral); pendrive gera registro. | Média |
| CT-048 | RF-32 | Troca de rede e proxy | Gateway trocado e proxy ligado | Alertas de troca de rede e de proxy (sinais gerais). | Média |
| CT-049 | RF-33 | Conexão com domínio da blacklist | Processo conecta a IP de domínio da blacklist | Registro complementar com processo e destino. | Baixa |
| CT-050 | RF-34/RNF-18 | Encerrar o cliente pelo Gerenciador de Tarefas | Usuário comum usa “Finalizar tarefa” no processo do cliente | Encerramento negado; cliente continua em execução. | Alta |
| CT-051 | RF-34/RNF-18 | Depurador anexado ao cliente | Usuário comum tenta anexar um depurador (ex.: x64dbg) ao processo | Anexação negada; se houver depurador anexado, alerta gerado. | Alta |
| CT-052 | RF-34 | Conexão simultânea | Mesmo participante em dois clientes | Alerta de conexão simultânea registrado como evento do sistema central (PD-01, resolvido). | Alta |
| CT-053 | RF-35/RN-13 | Classificação registro ou alerta | Eventos com e sem correspondência na blacklist | Somente os correspondentes viram alerta. | Alta |
| CT-054 | RF-36/RN-15 | Print do alerta | Alerta em sessão ativa | Captura de todos os monitores associada ao evento. | Alta |
| CT-055 | RF-37 / MQ-001 | Transmitir e armazenar eventos | Lote enviado pelo cliente | Lote aceito (202), publicado e persistido. | Alta |
| CT-056 | RF-38/RNF-06 | Fila local durante interrupção | Rede interrompida com eventos e print pendentes | Itens preservados e sincronizados na reconexão, com vínculo mantido. | Média |
| CT-057 | RF-39 | Divergência de classificação | Evento da blacklist enviado como registro | Sistema central gera alerta de divergência. | Média |
| CT-058 | RF-40/RNF-15 | Vínculo da evidência | Evidência armazenada | Referência ao evento, sessão, participante e computador. | Alta |
| CT-059 | RF-41 / UC Acompanhar | Estado das participações | Participantes em estados diferentes | Aguardando, em prova, desconectado e encerrada exibidos corretamente. | Alta |
| CT-060 | RF-42 / UC Acompanhar | Destaque e som do alerta | Alerta recebido | Alerta destacado com sinal sonoro. | Alta |
| CT-061 | RF-43 | Visualizar evidência | Alerta com evidência recebida | Professor abre a imagem. | Alta |
| CT-062 | RF-44 / UC Marcar Alerta | Marcar alerta como analisado | Alerta pendente | Alerta sai dos pendentes e a marcação é registrada, inclusive para alertas gerados pelo sistema central (PD-01, resolvido). | Média |
| CT-063 | RF-45 / UC Relatórios | Relatório geral | Sessão finalizada | PDF geral gerado de forma assíncrona. | Média |
| CT-064 | RF-46 / UC Relatórios | Relatório individual | Participante da sessão | PDF individual detalhado gerado. | Média |
| CT-065 | RF-47 | Estado do relatório | Relatório solicitado | Estados pendente, processando, pronto e falhou exibidos. | Média |
| CT-066 | RF-48 / UC Consultar Histórico | Histórico de sessão finalizada | Professor consulta sessão própria finalizada | Eventos, alertas, evidências e relatórios disponíveis. | Alta |
| CT-067 | RF-49/RN-11 / UC Histórico de Todas | Coordenador consulta sessão de outro professor | Coordenador consulta sessão do professor A | Acesso permitido em modo consulta. | Alta |
| CT-068 | RF-49/RN-12 | Consulta não altera o histórico | Coordenador tenta alterar registro histórico | Operação indisponível ou recusada. | Alta |
| CT-069 | RF-48/RN-11/RNF-02 | Professor consulta sessão de outro professor | Professor B acessa sessão, evidência ou relatório de A | Acesso negado. | Alta |
| CT-070 | RF-49/RN-23 | Papel de coordenador | Administrador atribui e retira o papel no Keycloak | Consulta de todas as sessões disponível somente com o papel atribuído. | Alta |
| CT-071 | RF-50 | Lista de sites esperados | Acesso a site fora da lista | Alerta gerado (quando implementado). Requisito desejável. | Baixa |
| CT-072 | RF-51 | Registros de DNS do laboratório | Registro de DNS importado | Consulta associada à sessão e ao computador (quando implementado). Requisito desejável. | Baixa |
| CT-073 | RNF-14 | Cliente não acessa o MinIO | Cliente em operação | Evidências enviadas só ao Serviço de Evidências; cliente sem credencial de armazenamento. | Alta |
| CT-074 | RNF-20 | Cliente não acessa o RabbitMQ | Envio de eventos | Eventos enviados somente pela API. | Alta |
| CT-075 | RF-11/RF-10 / UC Selecionar Preset | Editar preset de outro autor durante a criação da sessão | Professor B escolhe preset de A e o edita na tela de criação da sessão | Cópia de B criada e associada à sessão; preset de A inalterado. | Alta |
| CT-076 | RF-11 / UC Selecionar Preset | Criar preset durante a criação da sessão | Professor cria preset novo na tela de criação da sessão | Preset salvo com o professor como autor e associado à sessão. | Alta |
| CT-077 | RF-17 / UC Aceitar Aviso | Conteúdo do aviso de monitoramento | Cliente apresenta o aviso antes do ingresso | Aviso informa os dados coletados e quem poderá consultá-los. Texto final depende da Questão em aberto 4 do Documento de Requisitos. | Alta |
| CT-078 | RF-19/RF-20 / UC Conferir e Aprovar | Situação inicial completa | Dois monitores, proxy ativo, programa aberto, extensão de navegador e extensão do VS Code instaladas | Pedido apresenta ao professor programas, extensões do navegador e do VS Code, monitores, rede e proxy. | Alta |
| CT-079 | RF-24 / UC Sair de uma Sessão | Fim da participação | Participação encerrada antes do fim da sessão | Pendente de decisão (PD-05). Proposta: monitoramento encerrado no cliente, ícone em preto e branco e estado “encerrada” na dashboard, sem alerta de desconexão. | Alta |
| CT-080 | RF-26 | Encerramento de processo | Programa aberto e depois fechado durante a sessão | Encerramento registrado com nome, caminho e horário. | Alta |
| CT-081 | RF-26 | Aplicativo de comunicação | WhatsApp Desktop, Discord ou Telegram (itens da blacklist) abertos | Alerta com print para cada aplicativo. | Alta |
| CT-082 | RF-27 | Site da blacklist em janela sem foco | Duas janelas do navegador; chatgpt.com na aba ativa da janela de trás | Alerta gerado mesmo sem a janela estar em foco. | Alta |
| CT-083 | RF-30 | Extensão do VS Code | Extensão do catálogo (ex.: GitHub Copilot) instalada antes e durante a sessão | Item exibido no ambiente inicial; instalação durante a sessão gera alerta. | Média |
| CT-084 | RF-34 | Troca de usuário do Windows | Troca rápida de usuário durante a sessão | Alerta de troca de sessão do Windows. | Alta |
| CT-085 | RF-45/RF-46/RN-11 / UC Relatórios | Coordenador solicita relatório de sessão de outro professor | Coordenador pede relatório geral e individual de sessão do professor A | Solicitação aceita; relatórios gerados com o coordenador como solicitante. | Média |
| CT-086 | RF-45 / UC Relatórios | Conteúdo do relatório geral | Sessão com participantes e alertas | PDF apresenta os participantes e os alertas da sessão. Leiaute detalhado a definir. | Média |
| CT-087 | RF-46 / UC Relatórios | Conteúdo do relatório individual | Participante com eventos, alertas, evidências e troca de computador | PDF apresenta eventos, alertas e evidências do participante e os computadores utilizados. | Média |
| CT-088 | RNF-18 | Leitura, escrita de memória e injeção de código | Usuário comum tenta ler e alterar a memória do cliente e injetar DLL no processo | Operações negadas; cliente continua em execução. | Alta |
| CT-089 | RNF-21 | Chave HMAC fora do disco | Busca pela chave no SQLite, nos arquivos do cliente, no registro do Windows e em arquivos temporários durante a sessão | Chave não encontrada em nenhum local persistente. Entrega e guarda da chave pendentes de decisão (PD-06). | Alta |
| CT-090 | RNF-33 | Trocar o executável do cliente | Usuário comum tenta substituir, renomear ou apagar arquivos no diretório de instalação | Acesso negado; arquivos inalterados. | Alta |
| CT-091 | RF-01/RNF-02 | Aluno tenta usar a Dashboard | Token SUAP válido de participante na Dashboard e nos endpoints de professor | Acesso negado (403); nenhuma ação executada. | Alta |
| CT-092 | RF-49/RN-12/RNF-02 | Coordenador tenta conduzir sessão de outro professor | Coordenador tenta aprovar ou recusar participante, autorizar troca de computador, trocar código, alterar horário-limite ou encerrar sessão do professor A | Todas as operações negadas. | Alta |
| CT-093 | RF-49/RN-12/RNF-02 | Coordenador tenta marcar alerta em sessão de outro professor | Alerta pendente em sessão do professor A | Marcação negada; alerta inalterado. | Alta |
| CT-094 | RNF-20 | Lote de eventos sem autorização | Token ausente, inválido, de outra conexão, ou participação pendente ou rejeitada | Lote recusado (401/403); nada publicado no RabbitMQ nem persistido. | Alta |
| CT-095 | RNF-24/RNF-08/RF-38 | Evento ocorrido antes do fim e enviado depois | Rede cai 2 minutos antes do encerramento e volta depois dele | Eventos com ocorrência anterior ao encerramento aceitos e persistidos. | Alta |
| CT-096 | RF-27 | Navegador não suportado | Firefox ou Opera (inclusive portátil) aberto durante a sessão | Pendente de decisão (PD-12). Proposta: alerta por sinal geral ou item do catálogo. | Média |
| CT-097 | RNF-21/RF-22 | Reinício e remoção do fim da fila local | Computador reiniciado e últimos eventos não enviados apagados do SQLite | Lacuna detectada pela última sequência informada no heartbeat antes do reinício e sinalizada ao professor. Assinatura após reinício sem rede depende de PD-06. | Alta |
| CT-098 | RF-03 | Keycloak indisponível durante a prova | Keycloak ou SUAP fora do ar com sessão em andamento | Pendente de decisão (PD-14). Proposta: clientes já autenticados continuam monitorando e enviando; novos logins informam a indisponibilidade. | Alta |
| CT-099 | RF-03 | Token do aluno expira durante a prova | Sessão mais longa que a validade do token | Pendente de decisão (PD-14). Proposta: renovação sem interromper o monitoramento e sem perda de eventos. | Alta |
| CT-100 | RF-14/RNF-24 | Horário-limite alterado com o cliente offline | Professor estende ou antecipa o horário-limite enquanto o cliente está sem rede | Pendente de decisão (PD-10). | Média |
| CT-101 | RF-34/RNF-18 | Encerrar o cliente por linha de comando | Usuário comum executa taskkill /f no processo do cliente | Encerramento negado; cliente continua em execução. | Alta |
| CT-102 | RF-34/RNF-18 | Encerrar o cliente pelo PowerShell | Usuário comum executa Stop-Process -Force no processo do cliente | Encerramento negado; cliente continua em execução. | Alta |
| CT-103 | RF-34/RNF-18 | Suspender o processo do cliente | Usuário comum tenta suspender o processo (Process Explorer ou Monitor de Recursos) | Suspensão negada; se ocorrer, ausência de presença sinalizada em 15 segundos. | Alta |
| CT-104 | RF-34/RNF-31 | Logoff, reinício ou desligamento | Participante faz logoff ou desliga o computador durante a sessão | Ausência de presença sinalizada ao professor após 15 segundos, com alerta registrado como evento do sistema central (PD-01, resolvido); no retorno, volta automática à sessão (RF-22). | Alta |
| CT-105 | RF-34/RNF-31 | Cliente sem sinal de presença | Rede do cliente desligada por mais de 15 segundos | Participante exibido como desconectado, com alerta registrado como evento do sistema central (PD-01, resolvido). | Alta |
| CT-106 | RF-34/RNF-08 | Relógio e fuso horário alterados | Fuso horário alterado pela conta comum; relógio alterado pelo testador com conta de administrador | Alerta de alteração de relógio; ordem e horário preservados pelo horário central. | Alta |
| CT-107 | RF-34 | Sessão do Windows bloqueada | Bloqueio da sessão (Win + L) durante a prova | Alerta de bloqueio da sessão do Windows. | Alta |
| CT-108 | RF-21 | Participante recusado pede ingresso de novo | Pedido recusado e novo pedido do mesmo participante | Novo pedido aceito como pendente na mesma participação; a recusa anterior permanece na auditoria (PD-09, resolvido). | Média |
| CT-109 | RF-09/RF-25 | Preset em uso editado pelo autor | Professor A edita preset usado em sessão em andamento do professor B | A sessão em andamento mantém a cópia das regras feita na sua criação; a edição vale só para sessões criadas depois (PD-08, resolvido). | Média |
| CT-110 | RF-08 | Exclusão de preset em uso | Professor tenta excluir preset referenciado por sessão | Exclusão lógica: o preset deixa de aparecer para novas sessões, e as sessões que o usaram mantêm suas regras (PD-08, resolvido). | Média |
| CT-111 | RF-49/RN-11 | Coordenador acompanha sessão em andamento | Coordenador abre sessão em andamento do professor A | Estado dos participantes, eventos e alertas exibidos em tempo real em modo consulta; ações de condução indisponíveis (ver CT-092 e CT-093). | Alta |
| CT-112 | RF-52 | Conexão com domínio da blacklist | Serviço instalado; chatgpt.com acessado pelo navegador e por uma CLI de IA | Alerta com domínio (SNI), IP de destino e processo de origem. | Baixa |
| CT-113 | RF-53 | Consulta DNS de domínio da blacklist | Serviço instalado; processo qualquer resolve domínio da blacklist | Consulta registrada com o processo de origem e reconhecida como item da blacklist. | Baixa |
| CT-114 | RNF-34 | Coleta fora da sessão | Serviço instalado; navegação antes do início e depois do fim da sessão | Nenhum domínio ou conexão registrado fora do período autorizado. | Baixa |
| CT-115 | RNF-34 | Serviço auxiliar ausente | Computador sem o serviço instalado ou com o serviço parado | Demais funções do ARGOS operam normalmente; ausência do serviço informada na situação inicial do ambiente. | Baixa |
| CT-116 | RNF-34 | Canal local protegido | Usuário comum tenta conectar-se ao pipe do serviço ou enviar dados falsos ao cliente | Conexão recusada; cliente aceita dados somente do serviço auxiliar. | Baixa |
| CT-117 | RF-52/RF-53 | DNS cifrado no navegador | DNS sobre HTTPS ativo no navegador; com e sem Encrypted Client Hello | Domínio identificado pelo SNI quando não houver Encrypted Client Hello; limitação registrada no relatório do ciclo. Pendente de decisão (PD-19). | Baixa |
| CT-118 | RNF-02/RNF-35 | Rotas internas de dados de relatório | Chamada às rotas internas sem a chave do Serviço de Relatórios, com chave inválida ou com token de professor | Acesso negado (401 ou 403); com a chave válida, só as rotas internas de dados respondem | Alta |

_Fonte: Elaborado pela equipe (2026)._

## 8 Testes de mensageria

**Tabela 6 — Suíte de mensageria**

| ID | Cenário | Condição | Resultado esperado | Cobertura |
| --- | --- | --- | --- | --- |
| MQ-001 | Publicação de evento | Lote aceito pelos serviços centrais | Eventos publicados em api.eventos.processar com confirmação do broker antes da resposta ao cliente. | RF-37, RNF-19 |
| MQ-002 | Consumo e processamento | Mensagem disponível para consumidor | Mensagem consumida e processada uma única vez por evento. | RF-42, RNF-07 |
| MQ-003 | Interrupção do consumidor | Consumidor temporariamente indisponível | Mensagens permanecem na fila durável e são processadas na volta. | RNF-06, RNF-19 |
| MQ-004 | Retransmissão | Mesmo evento reapresentado | Não resulta em duplicidade persistida. | RF-38, RNF-07 |
| MQ-005 | Ordem | Eventos chegam fora de ordem | Ordenação possível pela sequência e pelo horário de ocorrência. | RNF-08 |
| MQ-006 | Relatório assíncrono | Solicitação de relatório geral ou individual | Solicitação enfileirada em api.relatorios.gerar, com resposta imediata da API, e consumida pelo Serviço de Relatórios. | RF-45, RF-46, RF-47, RNF-16, RNF-35 |
| MQ-007 | Falha de mensageria | Broker indisponível | API recusa a aceitação e o cliente mantém os eventos na fila local. | RNF-06, RNF-19 |
| MQ-008 | Aviso de evidência recebida | Serviço de Evidências grava o arquivo no MinIO | Mensagem publicada em api.evidencias.recebidas e estado da evidência atualizado pela API. | RF-40, RNF-23 |
| MQ-009 | Falha repetida de processamento | Mensagem falha três vezes no consumidor | Mensagem encaminhada à fila de falhas (DLQ) sem bloquear a fila principal. | RNF-06, RNF-19 |
| MQ-010 | Publicação sem confirmação | Broker não confirma a publicação do lote | API não confirma o lote ao cliente, que mantém os eventos para reenvio. | RNF-06, RNF-07 |
| MQ-011 | Reaplicação da blacklist | Evento consumido | Consumidor aplica a versão da blacklist indicada no evento e registra divergência de classificação. | RF-39 |
| MQ-012 | Conclusão do relatório | Serviço de Relatórios grava o PDF no MinIO | Conclusão publicada em api.relatorios.concluidos; API atualiza o estado e avisa a dashboard. | RF-47, RNF-35 |
| MQ-013 | Consumidores concorrentes | 3 instâncias do Serviço de Relatórios com 30 pedidos na fila | Cada pedido gerado uma única vez e repartido entre as instâncias. | RNF-35 |

_Fonte: Filas definidas na arquitetura: api.eventos.processar, api.evidencias.recebidas, api.relatorios.gerar e api.relatorios.concluidos; filas duráveis, confirmação de publicação, ack manual após persistência, até três tentativas e DLQ._

## 9 Testes de evidências e armazenamento de objetos

**Tabela 7 — Suíte de evidências e MinIO**

| ID | Tipo | Cenário | Resultado esperado | Req. |
| --- | --- | --- | --- | --- |
| EVD-001 | Detecção | Item da blacklist detectado | Alerta criado e captura acionada em sessão autorizada. | RF-35, RF-36, RN-13 |
| EVD-002 | Captura | Alerta em sessão ativa | Imagem de todos os monitores produzida como evidência. | RF-36, RNF-28 |
| EVD-003 | Vínculo | Evidência armazenada | Referência inequívoca ao evento, sessão, participante e computador. | RF-40, RNF-15 |
| EVD-004 | Consulta do professor | Evidência disponível | Professor visualiza a evidência. | RF-43 |
| EVD-005 | Interrupção | Rede indisponível após captura | Evidência pendente preservada. | RF-38, RNF-06 |
| EVD-006 | Reconexão | Rede restaurada | Evidência sincronizada sem perder o vínculo original. | RF-38 |
| EVD-007 | Sem acesso ao MinIO | Cliente envia evidência | Envio somente ao Serviço de Evidências; sem credencial de armazenamento no cliente. | RNF-14 |
| EVD-008 | Consulta do coordenador | Sessão de outro professor | Evidência acessível ao coordenador em modo consulta. | RF-43, RF-49, RN-11 |
| EVD-009 | Proteção | Professor tenta consultar evidência de sessão de outro professor | Acesso negado. | RNF-02, RNF-13, RN-11 |
| EVD-010 | Tamanho | Arquivo acima de 2 MB | Envio rejeitado pelo Serviço de Evidências. | RNF-28 |
| EVD-011 | Tipo | Arquivo que não é JPEG | Envio rejeitado pelo Serviço de Evidências. | RNF-28 |
| EVD-012 | Integridade no recebimento | Arquivo diferente do hash informado no próprio envio | Serviço de Evidências rejeita o envio; nada é gravado no MinIO. Divisão de responsabilidades a confirmar (PD-04). | RNF-22, RN-17 |
| EVD-013 | Autorização | Token da prova vencido ou de outra conexão | Envio rejeitado. Após o encerramento, a autorização vale por 10 minutos e somente para evidências pendentes. | RNF-02, RNF-14 |
| EVD-014 | Ordem | Aviso de recebimento processado antes do evento | Registro completado sem perda do vínculo com o evento. | RNF-15 |
| EVD-015 | Não recebida | Evidência não chega até 10 minutos após o encerramento | Evidência sinalizada ao professor como não recebida. | RNF-23 |
| EVD-016 | Pós-encerramento | Evidência de evento anterior ao fim enviada depois | Evidência enviada até 10 minutos após o encerramento aceita e associada ao evento original; após esse prazo, envio rejeitado e evidência marcada como não recebida. | RN-18, RNF-14, RNF-23 |
| EVD-017 | Imutabilidade e retenção | Alterar ou excluir evidência durante os 180 dias | Operação impedida; remoção automática após a retenção. | RNF-25, RNF-32 |
| EVD-018 | Repetição | Item da blacklist permanece ativo | Nova captura somente após 2 minutos, registrada como novo evento com sua própria evidência (PD-07, resolvido). | RNF-26 |
| EVD-019 | Janela oculta | Alerta de janela oculta da captura | Print registrado e evento com processo e posição da janela, que não aparece na imagem. | RF-29, RN-14 |
| EVD-020 | Consistência com o evento | Arquivo íntegro, mas com hash diferente do informado no evento | API marca a evidência como inconsistente e sinaliza ao professor. Divisão de responsabilidades a confirmar (PD-04). | RNF-22, RNF-23, RN-17 |
| EVD-021 | Reenvio | Cliente reenvia evidência já gravada (resposta anterior perdida por timeout) | Resposta de sucesso idempotente; um único objeto e um único registro, com uma evidência por evento (PD-07, resolvido). | RNF-07, RF-38 |
| EVD-022 | Alertas simultâneos | Dois alertas no mesmo instante geram imagens idênticas | Cada alerta mantém sua evidência associada; imagens idênticas são aceitas porque o sha256 não é único (PD-07, resolvido). | RF-36, RF-40 |

_Fonte: Elaborado pela equipe (2026)._

## 10 Testes de relatórios

**Tabela 8 — Suíte de relatórios**

| ID | Tipo | Cenário | Resultado esperado | Req. |
| --- | --- | --- | --- | --- |
| RPT-001 | Relatório geral | Sessão finalizada | PDF geral solicitado e gerado de forma assíncrona. | RF-45 |
| RPT-002 | Relatório individual | Participante da sessão | PDF individual detalhado gerado. | RF-46 |
| RPT-003 | Processamento | Serviço de Relatórios disponível | Relatório gerado pelo Serviço de Relatórios sem bloquear operações interativas essenciais. | RNF-16, RNF-35 |
| RPT-004 | Armazenamento | Relatório finalizado | Arquivo armazenado no MinIO e referência registrada no sistema. | RNF-17 |
| RPT-005 | Status | Relatório em diferentes estados | Estado da geração corretamente informado. | RF-47 |
| RPT-006 | Acesso | Coordenador consulta relatório de sessão de outro professor | Acesso permitido em modo consulta. | RF-49, RNF-02 |
| RPT-007 | Restrição | Professor consulta relatório de sessão de outro professor | Acesso negado. | RNF-02, RN-11 |
| RPT-008 | Falha | Geração falha três vezes (modelo inválido ou objeto ausente) | Pedido encaminhado à DLQ, estado falhou exibido e reprocessamento possível. | RF-47, RNF-35 |
| RPT-009 | Indisponibilidade | Serviço de Relatórios parado durante uma sessão em andamento | Sessão segue normalmente; pedidos aguardam na fila e são gerados quando o serviço volta. | RNF-16, RNF-35 |

_Fonte: Elaborado pela equipe (2026)._

O conteúdo dos relatórios é verificado nos casos CT-086 e CT-087, e a solicitação pelo coordenador no CT-085.

## 11 Testes do DER e integridade dos dados

**Tabela 9 — Testes de integridade do modelo de dados**

| ID | Entidade | Regra | Cenário | Resultado esperado |
| --- | --- | --- | --- | --- |
| DER-001 | Usuarios | Matrícula e identity\_subject únicos | Tentativa de duplicidade | Restrição de unicidade preservada. |
| DER-002 | Computadores | identificador\_hash único | Mesmo identificador em dois registros | Duplicidade impedida. |
| DER-003 | SessoesAvaliacao | Código único e horário-limite obrigatório | Conflito de código ou sessão sem horário-limite | Operação impedida. O código é único apenas entre sessões não finalizadas (PD-18, resolvido). |
| DER-004 | Participacoes | Uma participação por participante e sessão | Segundo pedido do mesmo participante | Duplicidade impedida. Novo pedido após recusa reabre a mesma participação como pendente (PD-09, resolvido). |
| DER-005 | Conexoes | Vínculo a participação e computador | Troca de computador | Nova conexão na mesma participação. |
| DER-006 | Eventos | (conexao\_id, numero\_sequencia) único | Mesma sequência reenviada | Duplicidade impedida. |
| DER-007 | Eventos | Identificador gerado pelo cliente | Mesmo id reenviado | Evento persistido uma única vez. |
| DER-008 | Evidencias | Vínculo obrigatório ao evento; uma evidência por evento | Evidência sem evento ou segunda evidência para o mesmo evento | Evidência sem evento e segunda evidência do mesmo evento impedidas. O sha256 não é único (PD-07, resolvido). |
| DER-009 | VersoesBlacklistSessao | (sessao\_id, versao) único | Versão repetida para a sessão | Duplicidade impedida. |
| DER-010 | ItensPreset | Item do catálogo ou valor livre | Item sem nenhum dos dois | Inserção inválida impedida. |
| DER-011 | Relatorios | Relatório individual exige participação | Relatório individual sem participação | Inserção inválida impedida. |
| DER-012 | Integridade referencial | Registros históricos não são excluídos em cascata | Excluir sessão com participações, preset usado por sessão ou evento com evidência | Exclusão recusada pelo banco (restrição de chave estrangeira); nenhum registro dependente removido. |

_Fonte: Baseado no DER atual do ARGOS._

## 12 Testes dos requisitos não funcionais

**Tabela 10 — Cobertura dos requisitos não funcionais**

| ID | Req. | Aspecto | Cenário | Resultado esperado | Prior. |
| --- | --- | --- | --- | --- | --- |
| NFR-01 | RNF-01 | Proteção de comunicação | Inspeção do tráfego em ambiente de teste | Dados protegidos por TLS. | Alta |
| NFR-02 | RNF-02 | Controle de acesso por perfil | Usuário acessa recurso fora de sua permissão | Acesso negado. | Alta |
| NFR-03 | RNF-03 | Limite temporal da coleta | Evento antes e depois da autorização | Coleta não ocorre fora do período autorizado. | Alta |
| NFR-04 | RNF-04 | Minimização | Navegação em sites fora da blacklist, com e sem lista de sites esperados | Sites registrados somente quando correspondem à blacklist ou, quando houver, à lista de sites esperados; sem gravação contínua; print só em alertas. Título da janela em foco gravado como registro. | Alta |
| NFR-05 | RNF-05 | Impacto no computador | Sessão de 1 hora | Média de até 2% de CPU e 150 MB de memória. | Alta |
| NFR-06 | RNF-06 | Resiliência de comunicação | Queda e retorno da rede | Eventos e evidências pendentes preservados e sincronizados. | Alta\* |
| NFR-07 | RNF-07 | Idempotência | Retransmissão do mesmo evento | Não há duplicidade persistida. | Alta\* |
| NFR-08 | RNF-08 | Ordenação | Relógio do computador alterado | Ordem e horário preservados pela sequência e pelo horário do servidor. | Alta |
| NFR-09 | RNF-09 | Atualização do acompanhamento | Alteração relevante de sessão ou evento | Tempo entre o recebimento do evento pela API e a exibição na dashboard medido e comparado ao limite definido (PD-15). | Média |
| NFR-10 | RNF-10 | Integridade histórica | Tentativa de alteração não autorizada | Alteração impedida e consulta preservada. | Alta\* |
| NFR-11 | RNF-11 | Estado do cliente | Cliente fora e dentro da sessão | Ícone e estado apresentados de forma compreensível. | Média |
| NFR-12 | RNF-12 | Isolamento das chamadas do Windows | Revisão do código e testes com dados falsos | Regras gerais testáveis sem o Windows. | Baixa |
| NFR-13 | RNF-13 | Proteção da evidência | Acesso indevido | Evidência protegida em transmissão, armazenamento e consulta. | Alta |
| NFR-14 | RNF-14 | Sem acesso ao armazenamento | Cliente envia evidência | Sem credencial de armazenamento; envio somente ao Serviço de Evidências. | Alta |
| NFR-15 | RNF-15 | Vínculo evidência-evento | Sincronização ou reprocessamento | Associação original preservada. | Alta |
| NFR-16 | RNF-16 | Relatório não bloqueante | Solicitação durante uso da dashboard | Operações interativas essenciais permanecem disponíveis. | Alta\* |
| NFR-17 | RNF-17 | Armazenamento de objetos | Consulta de relatório ou evidência | Objeto no MinIO e metadados no repositório transacional. | Média |
| NFR-18 | RNF-18 | Proteção do processo | Usuário comum tenta encerrar, suspender, ler ou alterar a memória ou injetar código no cliente (CT-050, CT-051, CT-088, CT-101 a CT-103) | Operações negadas e interrupção sinalizada ao professor. | Alta |
| NFR-19 | RNF-19 | Desacoplamento | Variação temporária de volume | Aceitação do evento não depende do processamento imediato. | Alta\* |
| NFR-20 | RNF-20 | Cliente sem acesso ao broker | Inspeção da comunicação e envio sem autorização (CT-094) | Cliente envia somente por interface autenticada e autorizada. | Alta |
| NFR-21 | RNF-21 | Integridade dos eventos | Evento removido ou alterado na fila local, inclusive após reinício (CT-097) | Lacuna ou assinatura inválida sinalizada ao professor, com alerta registrado como evento do sistema central (PD-01, resolvido). | Alta |
| NFR-22 | RNF-22 | Integridade da evidência no recebimento | Arquivo diferente do hash informado no envio | Serviço de Evidências rejeita o arquivo (PD-04). | Alta |
| NFR-22B | RNF-22 | Consistência da evidência com o evento | Hash do arquivo diferente do informado no evento | API marca a evidência como inconsistente, com alerta ao professor (PD-04). | Alta |
| NFR-23 | RNF-23 | Estado da evidência | Evidência pendente, recebida, inconsistente e não recebida | Estado correto; ausência 10 minutos após o fim sinalizada. | Média |
| NFR-24 | RNF-24 | Horário-limite | Cliente sem rede no fim; evento com ocorrência posterior ao fim; evento anterior enviado depois (CT-095) | Coleta encerrada no horário-limite; evento posterior recusado; evento anterior aceito. | Alta |
| NFR-25 | RNF-25 | Imutabilidade | Alterar ou excluir evidência ou relatório na retenção | Operação impedida. | Média |
| NFR-26 | RNF-26 | Capturas repetidas | Item da blacklist permanece ativo | Nova captura somente após 2 minutos. | Média |
| NFR-27 | RNF-27 | Limpeza local | Sessão encerrada e registros confirmados | Eventos e evidências locais removidos do computador. | Média |
| NFR-28 | RNF-28 | Formato e legibilidade da evidência | Computador com dois monitores Full HD | JPEG com ambos os monitores, até 1920 px de largura e 2 MB; texto em tamanho padrão do Windows (escala 100%) legível ao abrir a imagem em tamanho real (critério proposto, PD-17). | Média |
| NFR-29 | RNF-29 | Blacklist assinada | Lista com assinatura alterada | Cliente rejeita a lista e gera alerta. Lista usada após a rejeição pendente (PD-13). | Alta |
| NFR-30 | RNF-30 | Capacidade | 3 sessões simultâneas com 50 participantes | Funcionamento sem perda de eventos (LOAD-001, LOAD-002). | Média |
| NFR-31 | RNF-31 | Sinal de presença | Rede do cliente interrompida | Participante desconectado, com alerta, após 15 segundos. | Alta |
| NFR-32 | RNF-32 | Retenção | Registros com mais de 180 dias | Eventos, evidências e relatórios removidos automaticamente. | Média |
| NFR-33 | RNF-33 | Sem privilégios de administrador | Instalação e execução pelo participante; alteração do diretório de instalação (CT-090) | Cliente funciona na conta comum; só administrador instala ou altera. | Alta |
| NFR-34 | RNF-34 | Serviço auxiliar de rede | Serviço instalado em sessão de 1 hora | Executa como serviço do Windows instalado por administrador; coleta somente durante a sessão; nenhum conteúdo de pacote gravado; ARGOS funciona sem ele. | Baixa |
| NFR-35 | RNF-35 | Componente de relatórios independente | Pedidos com 1 e com 3 instâncias; falha repetida de um pedido | Pedidos consumidos sem duplicidade; falhas encaminhadas à DLQ; API responde de imediato. | Alta |
| NFR-36 | RNF-36 | Escalabilidade comprovada | Teste de carga LOAD-007 | Ganho ao escalar medido e gargalo identificado no relatório de carga. | Alta |

_Fonte: Elaborado pela equipe (2026). \* Prioridade elevada por risco: requisito classificado como Importante no Documento de Requisitos._

## 13 Testes das regras de negócio

Os testes desta seção usam o prefixo TRN para não se confundirem com o identificador da regra (RN) na rastreabilidade.

**Tabela 11 — Testes das regras de negócio**

| ID | Regra | Descrição | Cenário | Resultado esperado |
| --- | --- | --- | --- | --- |
| TRN-01 | RN-01 | Sessões presenciais nos laboratórios | — | Tratada como premissa (seção 5); não há caso executável. |
| TRN-02 | RN-02 | Código não substitui identidade | Código sem autenticação | Ingresso não permitido sem identidade institucional válida. |
| TRN-03 | RN-03 | Identidade distinta do computador | Dois conceitos comparados | Participante e computador identificados separadamente. |
| TRN-04 | RN-04 | Conferência presencial | Participante pendente | Professor aprova ou recusa. |
| TRN-05 | RN-05 | SUAP obrigatório | Perfil sem autenticação | Funcionalidades correspondentes não são acessadas. |
| TRN-05A | RN-05A | Conta do Windows é auxiliar | Conta do Windows diferente do SUAP | Identidade SUAP mantida e divergência sinalizada. |
| TRN-06 | RN-06 | Monitoramento somente em sessão iniciada | Sessão criada | Coleta não é autorizada. |
| TRN-07 | RN-07 | Finalização encerra autorização | Sessão finalizada ou horário-limite | Monitoramento interrompido. |
| TRN-08 | RN-08 | Evento é fato observado | Evento com ocorrência | Sistema não o converte em fraude. |
| TRN-09 | RN-09 | Alerta é elemento de análise | Alerta gerado | Alerta não produz sanção automática. |
| TRN-10 | RN-10 | Conectividade não implica irregularidade | Rede indisponível | Interrupção sinalizada para verificação, sem irregularidade automática. |
| TRN-11 | RN-11 | Professor só nas próprias sessões; coordenador em todas | Professor e coordenador consultam sessão de outro professor | Professor recebe acesso negado; coordenador acessa em modo consulta. |
| TRN-12 | RN-12 | Consulta não altera histórico nem a condução | Coordenador tenta alterar registro ou conduzir sessão de outro professor | Registros inalterados e operações de condução negadas (CT-092, CT-093). |
| TRN-13 | RN-13 | Blacklist gera alerta e evidência | Item da blacklist em sessão ativa | Alerta e captura produzidos; demais eventos são registros. |
| TRN-14 | RN-14 | Evidência apoia análise humana | Evidência vinculada | Não representa conclusão automática de fraude. |
| TRN-15 | RN-15 | Evidência apenas no período autorizado | Evento fora do período | Captura não ocorre. |
| TRN-16 | RN-16 | ARGOS não bloqueia | Item da blacklist aberto | Programa ou site continua acessível; apenas registrado. |
| TRN-17 | RN-17 | Indício de manipulação não é fraude | Lacuna, assinatura inválida, evidência inconsistente ou divergência | Ocorrência sinalizada para análise. |
| TRN-18 | RN-18 | Evidência após o encerramento | Evento anterior ao fim com evidência enviada depois | Evidência aceita até 10 minutos após o encerramento e associada ao evento original. |
| TRN-19 | RN-19 | Blacklist = preset + sinais gerais | Preset sem itens de acesso remoto | Acesso remoto ainda gera alerta pelos sinais gerais. |
| TRN-20 | RN-20 | Presets compartilhados | Edição de preset de outro autor | Cópia criada; original preservado. |
| TRN-21 | RN-21 | Aceite obrigatório | Aviso recusado | Ingresso não solicitado. |
| TRN-22 | RN-22 | Atraso e troca dependem do professor | Ingresso tardio ou troca de computador | Operação concluída só com autorização. |
| TRN-23 | RN-23 | Papel de coordenador atribuído pelo administrador | Usuário sem o papel atribuído | Sem acesso às sessões de outros professores. |

_Fonte: Baseado no Documento de Requisitos atual._

## 14 Teste de desempenho e carga

Será executado um cenário de carga sobre os serviços centrais, considerando múltiplos participantes e múltiplos eventos durante uma sessão ativa. Também serão observados o comportamento do RabbitMQ e do Serviço de Evidências sob variação de volume. O Serviço de Relatórios tem cenário próprio (LOAD-007), com k6, comparando 1 e 3 instâncias, como pede a especificação do Projeto Integrador.

Os critérios quantitativos desta versão vêm do Documento de Requisitos: até 50 participantes por sessão e 3 sessões simultâneas, sinal de presença a cada 3 a 5 segundos, desconexão em 15 segundos e consumo médio do cliente de até 2% de CPU e 150 MB de memória. A latência da dashboard ainda será definida (PD-15).

**Tabela 12 — Cenários de desempenho e carga**

| ID | Cenário | Condição | Critério | Prior. |
| --- | --- | --- | --- | --- |
| LOAD-001 | Sessão cheia | 50 clientes com eventos e heartbeats por 30 minutos | Sem perda de eventos; dashboard atualizada dentro da latência definida (PD-15). | Alta |
| LOAD-002 | Sessões simultâneas | 3 sessões com 50 participantes | Sem perda de eventos nem atraso de desconexão. | Alta |
| LOAD-003 | Pico de alertas | Todos os participantes abrem item da blacklist ao mesmo tempo | Fila absorve o pico; eventos e evidências persistidos. | Alta |
| LOAD-004 | Relatórios concorrentes | 50 relatórios individuais e 1 geral | Dashboard responsiva; relatórios gerados em segundo plano pelo Serviço de Relatórios. | Média |
| LOAD-005 | Recursos do cliente | Sessão de 1 hora | Média de até 2% de CPU e 150 MB de memória. | Alta |
| LOAD-006 | Custo no navegador | Leitura de URL e painel com Chrome e Edge abertos | Sem degradação perceptível; CPU e memória medidas com e sem o cliente. | Média |
| LOAD-007 | Escala do Serviço de Relatórios | Pedidos de relatório sustentados pelo k6 até a fila crescer, com 1 e depois 3 instâncias | Comparação de tempo de resposta da API (média e p95), vazão, taxa de erro, profundidade e drenagem da fila e CPU e memória dos contêineres; relatório de 3 a 5 páginas. | Alta |

_Fonte: Metas do Documento de Requisitos (RNF-05, RNF-30 e RNF-31)._

## 15 Itens pendentes de decisão

Os itens abaixo dependem de decisão da equipe sobre requisitos, modelo de dados ou escopo. Enquanto não forem decididos, os casos afetados permanecem planejados, mas não entram no cálculo dos critérios de saída. Cada decisão deve ser registrada no documento de origem e, em seguida, refletida nos casos afetados. Os itens já decididos permanecem na tabela, marcados como “Resolvido”, para manter a rastreabilidade.

**Tabela 13 — Itens pendentes de decisão**

| ID | Decisão necessária | Origem | Casos afetados |
| --- | --- | --- | --- |
| PD-01 | Resolvido em 01/12: os alertas gerados pelo sistema central ficam na tabela Eventos, com origem (cliente ou servidor) e classificação (registro ou alerta); eventos do servidor não têm sequência nem assinatura do cliente. O intervalo de interrupção é registrado como eventos de desconexão e de retorno. Alertas de blacklist têm print; alertas de integridade não. | RF-05, RF-22, RF-34, RF-35, RF-36, RF-39, RNF-21, RNF-31, RN-13; DER | CT-030, CT-052, CT-062, CT-104, CT-105, NFR-21 |
| PD-02 | Resolvido em 30/11: a autorização de envio vale até 10 minutos após o encerramento, somente para evidências pendentes (RN-18 e RNF-14 atualizadas). | RNF-14 × RN-18 e RNF-23 | EVD-013, EVD-016, TRN-18 |
| PD-03 | Resolvido em 30/11: o título da janela em foco é gravado como registro, inclusive em janelas de navegador; o aviso de monitoramento informa essa coleta. | RF-29 × RNF-04 | CT-045, NFR-04 |
| PD-04 | Divisão da verificação de hash. Proposta: o Serviço de Evidências rejeita o arquivo que não bate com o hash do envio; a API marca como inconsistente o que não bate com o hash do evento. | RNF-22 | EVD-012, EVD-020, NFR-22, NFR-22B |
| PD-05 | Encerramento da participação antes do fim da sessão (caso de uso Sair de uma Sessão). O RF-24 e o RF-41 já pressupõem o fim da participação. | Questão em aberto 9; RF-24; RF-41 | CT-079 |
| PD-06 | Entrega da chave HMAC ao cliente, guarda pela API e assinatura de eventos após reinício sem rede (a chave fica só em memória). | RNF-21 | CT-089, CT-097 |
| PD-07 | Resolvido em 01/12: uma evidência por evento (imagem única com todos os monitores); a nova captura a cada 2 minutos gera novo evento; Evidencias.sha256 não é único. | DER; RNF-26 | DER-008, EVD-018, EVD-021, EVD-022 |
| PD-08 | Resolvido em 01/12: a edição de um preset não altera sessões já criadas, que guardam a cópia das regras; a exclusão de preset em uso é lógica e preserva o histórico. | RF-08, RF-09, RF-25; DER | CT-109, CT-110 |
| PD-09 | Resolvido em 01/12: o participante recusado pode pedir ingresso de novo; a mesma participação volta a pendente, mantendo a unicidade por sessão. | RF-21; DER (participação única por sessão) | CT-108, DER-004 |
| PD-10 | Comportamento do cliente offline quando o horário-limite é alterado. | RF-14 × RNF-24 | CT-100 |
| PD-11 | Resolvido em 30/11: o coordenador acompanha sessões em andamento de outros professores em modo consulta, sem ações de condução (RF-49 e RN-11 atualizados). | RN-11; RF-49 | CT-111 |
| PD-12 | Tratamento de navegadores não suportados (Firefox, Opera, inclusive portáteis). Resolvido em 30/11: monitor adicional, troca de rede e proxy são sinais gerais, listados na RN-19. | Questão em aberto 3; RF-31; RF-32 | CT-096 |
| PD-13 | Lista usada pelo cliente depois de rejeitar uma blacklist com assinatura inválida. | RNF-29 | NFR-29 |
| PD-14 | Comportamento com SUAP ou Keycloak indisponível e com expiração de token durante a sessão. | Questão em aberto 2; RF-03 | CT-098, CT-099 |
| PD-15 | Latência aceitável da dashboard. | Questão em aberto 5; RNF-09 | NFR-09, LOAD-001 |
| PD-16 | Resolvido em 30/11: a lista de sites esperados (RF-50) e a integração com o DNS do laboratório (RF-51) foram incluídas na Declaração de Escopo como funcionalidades desejáveis. | Declaração de Escopo × RF-50, RF-51 | CT-071, CT-072 |
| PD-17 | Critério de legibilidade da evidência com dois monitores reduzidos a 1920 px. | RNF-28 | NFR-28 |
| PD-18 | Resolvido em 01/12: o código de ingresso é único apenas entre sessões não finalizadas (índice único parcial). | DER (codigo\_acesso\_hash) | DER-003 |
| PD-19 | Viabilidade de instalar o serviço auxiliar e o driver de captura nos laboratórios, e tratamento de DNS cifrado (DoH) e de Encrypted Client Hello, que ocultam o domínio. | Questão em aberto 11; RF-52; RF-53 | CT-117 |

_Fonte: Elaborado pela equipe (2026)._

## 16 Critérios de entrada

Requisito/caso de uso identificado.

Funcionalidade disponível em versão testável.

Ambiente e dependências configurados.

Dados e perfis de teste preparados.

Pré-condições atendidas.

Versão do sistema registrada.

Para casos marcados com PD, decisão correspondente formalizada.

## 17 Critérios de saída

Todos os casos de prioridade Alta do ciclo executados com resultado PASS ou com defeito formalmente aceito.

Pelo menos 90% dos casos de prioridade Média do ciclo com resultado PASS.

Nenhum defeito de severidade crítica ou alta aberto sem aceite formal.

Casos restantes executados ou classificados como BLOCKED, com o motivo registrado.

Casos pendentes de decisão e de cobertura condicional listados no relatório do ciclo, fora do cálculo acima.

Resultados e evidências registrados conforme a seção 20.

Regressão aplicável executada.

Os percentuais acima são uma proposta inicial e devem ser confirmados pela equipe.

## 18 Matriz de rastreabilidade

**Tabela 14 — Matriz de rastreabilidade dos requisitos funcionais**

| Requisito | Casos | Caso de uso principal | Situação |
| --- | --- | --- | --- |
| RF-01 | CT-001, CT-002, CT-091 | Autenticar-se via Sistema Institucional | Cobertura planejada |
| RF-02 | CT-003, CT-004 | Autenticar-se via Sistema Institucional | Cobertura planejada |
| RF-03 | CT-001, CT-003, CT-098, CT-099 | Autenticar-se via Sistema Institucional | Cobertura planejada; parte pendente (PD-14) |
| RF-04 | CT-005 | Ingressar em uma Sessão | Cobertura planejada |
| RF-05 | CT-006 | Ingressar em uma Sessão | Cobertura planejada |
| RF-06 | CT-007 | Ingressar em uma Sessão | Cobertura planejada |
| RF-07 | CT-008 | Gerenciar Presets de Blacklist | Cobertura planejada |
| RF-08 | CT-009, CT-110 | Gerenciar Presets de Blacklist | Cobertura planejada |
| RF-09 | CT-010, CT-109 | Gerenciar Presets de Blacklist | Cobertura planejada |
| RF-10 | CT-011, CT-075 | Gerenciar Presets de Blacklist | Cobertura planejada |
| RF-11 | CT-012, CT-013, CT-075, CT-076 | Criar e Gerenciar Sessão de Avaliação; Selecionar Preset de Blacklist da Sessão | Cobertura planejada |
| RF-12 | CT-014, CT-015 | Criar e Gerenciar Sessão de Avaliação | Cobertura planejada |
| RF-13 | CT-016 | Criar e Gerenciar Sessão de Avaliação | Cobertura planejada |
| RF-14 | CT-017, CT-100 | Criar e Gerenciar Sessão de Avaliação | Cobertura planejada; parte pendente (PD-10) |
| RF-15 | CT-018, CT-019 | Criar e Gerenciar Sessão de Avaliação | Cobertura planejada |
| RF-16 | CT-020, CT-021 | Ingressar em uma Sessão | Cobertura planejada |
| RF-17 | CT-022, CT-023, CT-077 | Aceitar Aviso de Monitoramento | Cobertura planejada |
| RF-18 | CT-024, CT-025 | Ingressar em uma Sessão | Cobertura planejada |
| RF-19 | CT-026, CT-078 | Ingressar em uma Sessão | Cobertura planejada |
| RF-20 | CT-026, CT-078 | Conferir e Aprovar Participantes | Cobertura planejada |
| RF-21 | CT-027, CT-028, CT-029, CT-108 | Conferir e Aprovar Participantes | Cobertura planejada |
| RF-22 | CT-030, CT-031, CT-097 | Ingressar em uma Sessão | Cobertura planejada |
| RF-23 | CT-032 | Conferir e Aprovar Participantes | Cobertura planejada |
| RF-24 | CT-033, CT-079 | Acompanhar Eventos e Alertas da Sessão; Sair de uma Sessão | Cobertura planejada; parte pendente (PD-05) |
| RF-25 | CT-034, CT-035, CT-109 | Sem caso de uso específico (comportamento do Cliente) | Cobertura planejada |
| RF-26 | CT-036, CT-037, CT-038, CT-039, CT-080, CT-081 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-27 | CT-040, CT-041, CT-042, CT-082, CT-096 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada; parte pendente (PD-12) |
| RF-28 | CT-043 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-29 | CT-044, CT-045, EVD-019 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-30 | CT-046, CT-083 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-31 | CT-047 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-32 | CT-048 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-33 | CT-049 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-34 | CT-050, CT-051, CT-052, CT-084, CT-101, CT-102, CT-103, CT-104, CT-105, CT-106, CT-107 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-35 | CT-053, EVD-001 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-36 | CT-054, EVD-001, EVD-002, EVD-022 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-37 | CT-055, MQ-001 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-38 | CT-056, CT-095, EVD-005, EVD-006, EVD-021, MQ-004 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-39 | CT-057, MQ-011 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-40 | CT-058, EVD-003, EVD-022, MQ-008 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-41 | CT-059 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-42 | CT-060, MQ-002 | Acompanhar Eventos e Alertas da Sessão | Cobertura planejada |
| RF-43 | CT-061, EVD-004, EVD-008 | Acompanhar Eventos e Alertas da Sessão; Consultar Histórico de Todas as Sessões | Cobertura planejada |
| RF-44 | CT-062 | Marcar Alerta como Analisado | Cobertura planejada |
| RF-45 | CT-063, CT-085, CT-086, RPT-001, MQ-006 | Solicitar e Consultar Relatórios | Cobertura planejada |
| RF-46 | CT-064, CT-085, CT-087, RPT-002, MQ-006 | Solicitar e Consultar Relatórios | Cobertura planejada |
| RF-47 | CT-065, RPT-005, MQ-006 | Solicitar e Consultar Relatórios | Cobertura planejada |
| RF-48 | CT-066, CT-069, EVD-009, RPT-007 | Consultar Histórico das Próprias Sessões | Cobertura planejada |
| RF-49 | CT-067, CT-068, CT-070, CT-092, CT-093, CT-111, EVD-008, RPT-006 | Consultar Histórico de Todas as Sessões | Cobertura planejada |
| RF-50 | CT-071 | Acompanhar Eventos e Alertas da Sessão | Cobertura condicional (Desejável) |
| RF-51 | CT-072 | Acompanhar Eventos e Alertas da Sessão | Cobertura condicional (Desejável) |
| RF-52 | CT-112, CT-117 | Acompanhar Eventos e Alertas da Sessão | Cobertura condicional (Desejável); parte pendente (PD-19) |
| RF-53 | CT-113, CT-117 | Acompanhar Eventos e Alertas da Sessão | Cobertura condicional (Desejável); parte pendente (PD-19) |

_Fonte: Elaborado pela equipe (2026)._

## 19 Rastreabilidade dos requisitos não funcionais

**Tabela 15 — Matriz dos requisitos não funcionais**

| Requisito | Cobertura | Situação |
| --- | --- | --- |
| RNF-01 | NFR-01 | Cobertura planejada |
| RNF-02 | NFR-02, CT-069, CT-091, CT-092, CT-093, EVD-009, RPT-007, CT-118 | Cobertura planejada |
| RNF-03 | NFR-03 | Cobertura planejada |
| RNF-04 | NFR-04 | Cobertura planejada |
| RNF-05 | NFR-05, LOAD-005, LOAD-006 | Cobertura planejada |
| RNF-06 | NFR-06, MQ-003, MQ-007, MQ-009, MQ-010 | Cobertura planejada |
| RNF-07 | NFR-07, MQ-004, DER-007, EVD-021 | Cobertura planejada |
| RNF-08 | NFR-08, MQ-005, CT-106 | Cobertura planejada |
| RNF-09 | NFR-09 | Cobertura planejada; parte pendente (PD-15) |
| RNF-10 | NFR-10 | Cobertura planejada |
| RNF-11 | NFR-11 | Cobertura planejada |
| RNF-12 | NFR-12 | Cobertura planejada |
| RNF-13 | NFR-13, EVD-009 | Cobertura planejada |
| RNF-14 | NFR-14, CT-073, EVD-007, EVD-013 | Cobertura planejada |
| RNF-15 | NFR-15, EVD-014 | Cobertura planejada |
| RNF-16 | NFR-16, RPT-003, LOAD-004 | Cobertura planejada |
| RNF-17 | NFR-17, RPT-004 | Cobertura planejada |
| RNF-18 | NFR-18, CT-050, CT-051, CT-088, CT-101, CT-102, CT-103 | Cobertura planejada |
| RNF-19 | NFR-19, MQ-001, MQ-003 | Cobertura planejada |
| RNF-20 | NFR-20, CT-074, CT-094 | Cobertura planejada |
| RNF-21 | NFR-21, CT-089, CT-097 | Cobertura planejada; parte pendente (PD-06) |
| RNF-22 | NFR-22, NFR-22B, EVD-012, EVD-020 | Cobertura planejada; parte pendente (PD-04) |
| RNF-23 | NFR-23, EVD-015, EVD-020 | Cobertura planejada |
| RNF-24 | NFR-24, CT-095, CT-100 | Cobertura planejada; parte pendente (PD-10) |
| RNF-25 | NFR-25, EVD-017 | Cobertura planejada |
| RNF-26 | NFR-26, EVD-018 | Cobertura planejada |
| RNF-27 | NFR-27 | Cobertura planejada |
| RNF-28 | NFR-28, EVD-010, EVD-011 | Cobertura planejada; parte pendente (PD-17) |
| RNF-29 | NFR-29, CT-034 | Cobertura planejada; parte pendente (PD-13) |
| RNF-30 | NFR-30, LOAD-001, LOAD-002 | Cobertura planejada |
| RNF-31 | NFR-31, CT-104, CT-105 | Cobertura planejada |
| RNF-32 | NFR-32, EVD-017 | Cobertura planejada |
| RNF-33 | NFR-33, CT-090 | Cobertura planejada |
| RNF-34 | NFR-34, CT-114, CT-115, CT-116 | Cobertura condicional (Desejável) |
| RNF-35 | NFR-35, MQ-006, MQ-012, MQ-013, RPT-003, RPT-008, RPT-009, CT-118 | Cobertura planejada |
| RNF-36 | NFR-36, LOAD-007 | Cobertura planejada |

_Fonte: O caso detalhado correspondente consta nas tabelas das seções 7 a 14._

## 20 Registro dos resultados

**Tabela 16 — Situações de execução dos testes**

| Status | Significado |
| --- | --- |
| PASS | Resultado observado atende ao resultado esperado. |
| FAIL | Resultado observado não atende ao resultado esperado. |
| BLOCKED | Execução impedida por dependência, indisponibilidade ou defeito bloqueador. |
| A EXECUTAR | Caso planejado, ainda sem execução registrada. |

_Fonte: Elaborado pela equipe (2026)._

**Tabela 17 — Estrutura mínima do registro de execução**

| Campo | Descrição |
| --- | --- |
| ID | Identificador do caso de teste. |
| Data | Data da execução. |
| Executor | Pessoa responsável pela execução. |
| Entrada | Dados e condições utilizados. |
| Resultado esperado | Comportamento especificado. |
| Resultado obtido | Comportamento observado. |
| Status | PASS, FAIL, BLOCKED ou A EXECUTAR. |
| Evidência | Arquivo, screenshot, log, resposta ou relatório. |
| Defeito | ID do defeito relacionado, quando existente. |

_Fonte: Elaborado pela equipe (2026)._

## 21 Gestão de defeitos

Todo defeito deve ser registrado com identificação, descrição, requisito e caso de teste relacionados, passos de reprodução, resultado esperado, resultado obtido, severidade, prioridade, evidência, responsável e status. Após correção, o teste original deve ser repetido. Testes de regressão devem ser executados quando houver risco de impacto sobre outras funcionalidades.

## 22 Pontos de refinamento

Resolver os itens pendentes de decisão da seção 15 e atualizar os casos afetados.

Formalizar em documento próprio a especificação de mensageria definida e manter MQ-001 a MQ-011 alinhados a ela.

Definir a composição inicial do catálogo de itens de blacklist e o tratamento de navegadores não suportados (Questão em aberto 3; PD-12).

Detalhar a federação entre o Keycloak e o SUAP: protocolo, claims, expiração e indisponibilidade (Questão em aberto 2; PD-14).

Definir o texto do aviso de monitoramento e sua base legal (Questão em aberto 4; CT-077).

Validar no Chrome e no Edge a leitura do painel lateral de IA e o custo da leitura da URL (Questão em aberto 7; LOAD-006).

Definir a latência aceitável da dashboard (Questão em aberto 5; PD-15).

Confirmar em teste os limites de desempenho e capacidade (Questão em aberto 6; LOAD-001 a LOAD-005).

Definir o leiaute dos relatórios geral e individual (CT-086, CT-087).

Montar a massa de dados do LOAD-007 (sessões de 50 participantes com eventos e prints) e definir o critério de aceitação antes de rodar o teste.

Confirmar os percentuais dos critérios de saída (seção 17).

Montar um computador de testes com a configuração do laboratório e o programa provocador.

Confirmar com a equipe de TI a instalação do serviço auxiliar de rede e do driver de captura nos laboratórios (Questão em aberto 11; PD-19).

Confirmar as ferramentas de teste propostas e registrar as escolhas no documento de estratégia.

## 23 Conclusão

O Plano de Testes estabelece uma suíte rastreável para o ARGOS, cobrindo os perfis de Professor, Coordenador e Participante, os presets de blacklist, o ciclo de vida das sessões, a autenticação institucional, os modos de captura do cliente, a proteção do cliente e a integridade dos eventos, a mensageria, as evidências de tela, o armazenamento de objetos, os relatórios, a consulta histórica e a integridade do modelo de dados.

Os casos estão planejados para execução. Os que dependem de decisão da equipe estão identificados na seção 15 e serão ajustados assim que as decisões forem formalizadas.

## Referências

ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. NBR 14724:2024: informação e documentação — trabalhos acadêmicos — apresentação. Rio de Janeiro: ABNT, 2024.

ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. NBR 6023:2018: informação e documentação — referências — elaboração. Rio de Janeiro: ABNT, 2018.

ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. NBR 6024:2012: informação e documentação — numeração progressiva das seções de um documento — apresentação. Rio de Janeiro: ABNT, 2012.

ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. NBR 10520:2023: informação e documentação — citações em documentos — apresentação. Rio de Janeiro: ABNT, 2023.

ARGOS. Declaração de Escopo. Projeto ARGOS — Sistema de Monitoramento de Sessões de Avaliação. 2026.

ARGOS. Documento de Requisitos. Projeto ARGOS — Requisitos Funcionais e Não Funcionais. 2026.

ARGOS. Arquitetura de software. Projeto Integrador 2026.2. 2026.

ARGOS. Modelo de Entidade-Relacionamento do Banco de Dados. Versão atual. 2026.

ARGOS. Casos de Uso. Versão atual. 2026.
