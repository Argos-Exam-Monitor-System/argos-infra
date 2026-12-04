# Estratégia de Testes

Abordagem para garantia da qualidade do sistema · **Versão 5.5 — 01 dez. 2026**

> **Origem.** Convertido em 03/12/2026 do `ARGOS_Estrategia_de_Testes_v5.5.docx` (Drive, pasta "Documentos atualizados (01-12)"). A partir desta conversão, este arquivo é o original; o Drive guarda só exportações.
>
> **Decisões posteriores.** Pontos citados como pendentes (por exemplo PD-04, PD-05 e os percentuais dos critérios de saída) podem já ter sido decididos depois de 01/12. Vale o [registro de decisões](../decisoes.md).

## Controle de versão

**Tabela 1 — Controle de versão**

| Versão | Data | Status | Descrição |
| --- | --- | --- | --- |
| 4.0 | 29 set. 2026 | Atualizada — em refinamento | Atualização da estratégia/plano para o conjunto atual de requisitos, casos de uso, arquitetura e DER. |
| 4.1 | 16 nov. 2026 | Atualizada — em refinamento | Incorporação das decisões de arquitetura: Serviço de Evidências como microsserviço, relatórios assíncronos gerados pela API, integridade de eventos e evidências e definição das filas de mensageria. |
| 5.0 | 26 nov. 2026 | Atualizada — em refinamento | Revisão a partir das decisões de 26/11: perfis Professor, Coordenador e Participante, uso exclusivo nos laboratórios, blacklist por presets e sinais gerais, modos de captura do cliente, proteção do processo, programa provocador e nova numeração dos requisitos. |
| 5.1 | 26 nov. 2026 | Atualizada — em refinamento | Conferência com o Documento de Requisitos: vetores concretos de ataque ao cliente, separação de papéis entre professor e coordenador, indisponibilidade de IAM, envio tardio e reenvio idempotente, divisão da verificação de hash, regra de prioridade, critérios de saída mensuráveis, itens pendentes de decisão, “fora do escopo” completado e numeração sequencial das tabelas. |
| 5.2 | 30 nov. 2026 | Atualizada — em refinamento | Fechamento de itens pendentes: PD-02 (envio de evidências até 10 minutos após o encerramento), PD-03 (título da janela gravado como registro), PD-11 (coordenador acompanha sessões em andamento em modo consulta), PD-12 reduzido a navegadores não suportados (sinais gerais listados na RN-19) e PD-16 (RF-50 e RF-51 incluídos no Escopo como desejáveis). |
| 5.3 | 30 nov. 2026 | Atualizada — em refinamento | Inclusão do serviço auxiliar de rede como desejável (RF-52, RF-53 e RNF-34): consultas DNS e SNI das conexões do computador, com casos CT-112 a CT-117, NFR-34 e item pendente PD-19 (DNS cifrado, Encrypted Client Hello e instalação do driver). O serviço não é representado na arquitetura desta entrega. |
| 5.4 | 30 nov. 2026 | Atualizada — em refinamento | Serviço de Relatórios como microsserviço (Java/Spring Boot com JasperReports): consome api.relatorios.gerar, gera os PDFs, grava no MinIO, publica a conclusão e escala em várias instâncias (RNF-35 e RNF-36). Novos casos MQ-012, MQ-013, RPT-008, RPT-009, NFR-35, NFR-36 e LOAD-007. |
| 5.5 | 01 dez. 2026 | Atualizada — em refinamento | Serviço de Relatórios passa a buscar os dados da sessão na API, com chave dedicada, sem acesso ao banco; prints e PDFs chegam à dashboard pela API. Componentes e riscos ajustados. |

_Fonte: Elaborado pela equipe (2026)._

Este documento deve ser atualizado sempre que ocorrer alteração relevante nos requisitos, casos de uso, arquitetura, modelo de dados ou no fluxo de mensageria que afete a abordagem de testes.

## 1 Introdução

A Estratégia de Testes do ARGOS estabelece a abordagem para verificar a conformidade do sistema com os requisitos funcionais e não funcionais, regras de negócio, casos de uso, modelo de dados, arquitetura e critérios de aceitação definidos para o projeto. A estratégia considera o estado atual da solução, formada pelo Cliente ARGOS, Dashboard Web, API/Serviços Centrais, Serviço de Evidências, Keycloak, RabbitMQ, PostgreSQL, MinIO e integração institucional com o SUAP.

A estratégia incorpora os requisitos RF-01 a RF-53, RNF-01 a RNF-36 e as regras RN-01 a RN-23, incluindo autenticação institucional, perfis de Professor e Coordenador, presets de blacklist, modos de captura do cliente (processos, navegador, janelas, extensões, dispositivos, rede e integridade), proteção do processo do cliente, alertas com evidência de tela recebida por serviço dedicado, integridade de eventos e evidências, armazenamento de objetos e relatórios PDF assíncronos gerados por microsserviço escalável.

A versão 5.1 foi revisada após a conferência com o Documento de Requisitos. Os pontos que dependem de decisão da equipe estão listados no Plano de Testes (seção 15) e identificados pelo código PD.

## 2 Objetivos

Verificar o atendimento aos requisitos funcionais e não funcionais vigentes.

Validar os fluxos principais e alternativos representados nos casos de uso disponíveis.

Verificar o ciclo de vida das sessões e o controle do monitoramento.

Validar autenticação institucional via SUAP e autorização conforme perfil e permissões.

Validar registro, transmissão, processamento e persistência de eventos.

Verificar tolerância a interrupções, sincronização e prevenção de duplicidade.

Verificar a detecção dos itens da blacklist em cada modo de captura e a associação das evidências de tela aos alertas.

Verificar a integridade dos eventos (sequência e assinatura HMAC) e das evidências (resumo SHA-256).

Validar a geração assíncrona de relatórios pelo Serviço de Relatórios, o armazenamento no MinIO, a disponibilização aos usuários autorizados e o ganho ao escalar o serviço.

Verificar integridade das relações do DER e proteção do histórico.

Avaliar segurança, privacidade, desempenho e resiliência nos limites definidos pelo projeto.

Validar a proteção do processo do cliente contra encerramento, suspensão, leitura e alteração de memória e injeção de código por usuário sem privilégios de administrador.

## 3 Base documental e referências de teste

A estratégia toma como base os seguintes artefatos do projeto, utilizando sempre a versão mais recente disponível: Declaração de Escopo; Documento de Requisitos; Casos de Uso; Arquitetura C4 (níveis 1 e 2); Modelo de Entidade-Relacionamento; e Fluxo/Especificação de Mensageria, quando formalizado.

A arquitetura atual registra Keycloak para IAM e para os papéis Professor e Coordenador, RabbitMQ para mensageria assíncrona interna, PostgreSQL para persistência transacional, MinIO para armazenamento de objetos, API/Serviços Centrais em Java/Spring Boot, um microsserviço de relatórios em Java/Spring Boot com JasperReports e um microsserviço em Rust para recebimento de evidências. O Cliente ARGOS é um único programa em Rust executado na conta do participante e comunica-se somente com o Keycloak, a API e o Serviço de Evidências.

## 4 Escopo dos testes

### 4.1 Funcionalidades

Autenticação do professor, do coordenador e do participante via SUAP, incluindo a recusa de token de participante na Dashboard.

Catálogo de itens de blacklist e presets compartilhados, com cópia ao editar preset de outro autor, inclusive durante a criação da sessão.

Criação, configuração (horário-limite e preset), início, finalização e consulta de sessões.

Aceite do aviso de monitoramento, conferência do conteúdo do aviso e ingresso do participante com código da sessão.

Identificação do participante e do computador, e divergência entre usuário do Windows e usuário SUAP.

Conferência e aprovação pelo professor com a situação inicial completa do ambiente, ingresso tardio, retorno automático e troca de computador.

Modos de captura do cliente: processos (abertura e encerramento), navegador (URL da aba ativa de cada janela e painel lateral), janelas ocultas da captura, extensões do navegador e do VS Code, dispositivos, rede e integridade.

Serviço auxiliar de rede (desejável): consultas DNS e SNI das conexões do computador durante a sessão.

Classificação em registro ou alerta pela blacklist assinada e reaplicação pelo sistema central.

Preservação e sincronização de eventos e evidências pendentes após interrupções, incluindo eventos ocorridos antes do fim e enviados depois.

Captura, envio ao Serviço de Evidências, validação, armazenamento e consulta de evidências de tela.

Acompanhamento com destaque e sinal sonoro para alertas e marcação de alerta como analisado.

Geração assíncrona dos relatórios PDF geral e individual, inclusive solicitada pelo coordenador, e verificação do conteúdo.

Consulta do histórico: professor nas próprias sessões e coordenador em todas as sessões, inclusive o acompanhamento, em modo consulta, das sessões em andamento, sem conduzir sessões de outros professores.

### 4.2 Requisitos de qualidade

Proteção de comunicações e evidências.

Controle de acesso segundo perfil e permissões.

Limitação temporal e por finalidade da coleta.

Operação do cliente sem comprometer o computador (média de até 2% de CPU e 150 MB de memória).

Tolerância a indisponibilidade temporária de comunicação, inclusive do Keycloak e do SUAP durante a sessão.

Idempotência e ordenação dos eventos, e reenvio idempotente de evidências.

Proteção da integridade do histórico.

Processamento assíncrono de eventos e relatórios.

Envio de evidências exclusivamente pelo Serviço de Evidências, sem acesso do cliente ao armazenamento de objetos.

Integridade de eventos e evidências (sequência, assinatura HMAC-SHA256 com chave mantida apenas em memória e resumo SHA-256).

Desacoplamento entre cliente e componentes internos de mensageria.

Proteção do processo e do diretório de instalação do cliente e sinalização de interrupção ou ausência de sinal de presença por mais de 15 segundos.

### 4.3 Fora do escopo

Avaliações remotas ou em computadores fora dos laboratórios. O uso exclusivo nos laboratórios (RN-01) é premissa garantida pela instalação por administrador e não é verificado por caso de teste.

Comprovação automática de presença física.

Monitoramento permanente do computador fora da sessão.

Coleta fora do período autorizado.

Determinação automática de fraude e aplicação automática de penalidades.

Bloqueio de programas, sites ou ações do participante.

Visualização da tela em tempo real e gravação contínua da tela.

Inspeção do conteúdo dos pacotes de rede. O registro de DNS do computador e a identificação das conexões (RF-52 e RF-53) dependem do serviço auxiliar de rede, desejável, e têm cobertura condicional no Plano de Testes, assim como a integração com os registros de DNS da rede do laboratório (RF-51).

Uso de celular ou de outro dispositivo, cuja fiscalização cabe ao professor presente.

Sites cujo servidor acessa serviços de IA sem que o site esteja na blacklist.

Recursos de IA embutidos em sites não incluídos na blacklist.

Participante que obtenha credenciais de administrador do computador.

## 5 Estratégia por níveis de teste

### 5.1 Testes unitários

Validar regras e componentes isoladamente: estados da sessão, validações, classificação pela blacklist, reconhecimento de itens (nome original, assinatura, linha de comando, URL), processamento de eventos, geração de relatórios, componentes do cliente e da interface. As chamadas do Windows ficam isoladas para que as regras sejam testadas com dados falsos. A assinatura HMAC deve ser verificada com um vetor de teste fixo (mesmo evento, mesma chave e assinatura esperada) executado no cliente (Rust) e na API (Java).

### 5.2 Testes de integração

Validar as integrações entre Cliente ARGOS e API, Cliente ARGOS e Serviço de Evidências, Dashboard e API (REST e SSE), clientes e Keycloak, Keycloak e SUAP, API e RabbitMQ, API e PostgreSQL, API e MinIO, Serviço de Evidências e MinIO/RabbitMQ. Os modos de captura do cliente são validados em computador com a configuração do laboratório (Windows 10 ou 11, conta sem privilégios de administrador, Chrome e Edge), com o programa provocador simulando cada cenário.

### 5.3 Testes de API e contratos

Verificar endpoints, autenticação, autorização, validação de payloads, códigos de resposta e contratos entre consumidores e serviços. Cada endpoint deve ter ao menos um teste negativo de autorização: token ausente, token inválido, token de outro perfil e token de outra conexão ou sessão.

### 5.4 Testes de sistema / E2E

Validar o ARGOS como solução integrada desde autenticação e ingresso até monitoramento, evidências, histórico, relatório e auditoria.

### 5.5 Testes de aceitação

Verificar os critérios de aceitação do escopo e os critérios específicos refinados a partir de requisitos e casos de uso.

## 6 Estratégia por tipo de teste

### 6.1 Funcionais

Derivar cenários dos RFs e casos de uso. Cada requisito deve possuir cobertura explícita de todas as capacidades que descreve, e não apenas do caminho principal.

### 6.2 Regras de negócio

Verificar autenticação, identidade, autorização, ciclo de vida, blacklist, alertas, evidências e consulta do histórico conforme o perfil. Os testes de regras usam o prefixo TRN no Plano de Testes.

### 6.3 Segurança

Testar SUAP/Keycloak, tokens, papéis Professor e Coordenador, acesso a sessões, relatórios e evidências (professor somente nas próprias sessões), recusa de token de participante na Dashboard, impedimento de o coordenador conduzir sessão de outro professor, recusa de lotes de eventos sem autorização, proteção dos registros e assinatura da blacklist.

A proteção do processo do cliente deve ser verificada com vetores concretos, executados pela conta comum: Gerenciador de Tarefas, taskkill, Stop-Process, suspensão do processo, anexação de depurador, leitura e escrita de memória, injeção de DLL e alteração do diretório de instalação. Logoff, reinício e desligamento não podem ser impedidos; para eles verifica-se a sinalização ao professor. Também deve ser verificado que a chave HMAC não é gravada em nenhum local persistente.

### 6.4 Dados

Validar chaves, unicidade, relacionamentos, estados, integridade referencial e associação inequívoca das evidências. Registros históricos não devem ser excluídos em cascata.

### 6.5 Mensageria e resiliência

Verificar publicação com confirmação e consumo pelo RabbitMQ nas filas api.eventos.processar, api.evidencias.recebidas e api.relatorios.gerar, interrupção, retomada, reprocessamento limitado com fila de falhas (DLQ) e idempotência. Incluir eventos ocorridos antes do encerramento e enviados depois, remoção do fim da fila local após reinício do computador, e indisponibilidade do Keycloak ou do SUAP e expiração de token durante a sessão.

### 6.6 Evidências e armazenamento de objetos

Validar captura por alerta da blacklist, intervalo mínimo de 2 minutos entre capturas da mesma ocorrência contínua, referência, envio ao Serviço de Evidências, validação de token, tamanho, tipo e resumo SHA-256, armazenamento protegido contra alteração com retenção de 180 dias, estados da evidência, recebimento após o encerramento, sinalização de evidência não recebida em 10 minutos, reenvio idempotente e legibilidade da imagem.

A verificação de hash é testada em dois pontos: o Serviço de Evidências rejeita o arquivo que não corresponde ao hash informado no envio, e a API marca como inconsistente a evidência cujo hash não corresponde ao informado no evento (divisão a confirmar, PD-04).

### 6.7 Relatórios

Validar a solicitação assíncrona dos relatórios PDF geral e individual pelo professor e pelo coordenador, o conteúdo de cada relatório, os estados de geração, o processamento em segundo plano pelo Serviço de Relatórios, o reprocessamento pela DLQ, a persistência do arquivo, a referência, a disponibilização conforme o perfil e o não bloqueio da dashboard.

### 6.8 Desempenho e carga

Avaliar até 50 participantes por sessão e 3 sessões simultâneas, picos de alertas, relatórios concorrentes e o consumo do cliente (média de até 2% de CPU e 150 MB de memória), inclusive o custo da leitura do navegador. Comprovar com k6 o ganho ao escalar o Serviço de Relatórios de 1 para 3 instâncias, medindo tempo de resposta, vazão, erros, profundidade e drenagem da fila e consumo dos contêineres.

### 6.9 Regressão

Reexecutar os testes afetados por mudanças no código, requisitos, arquitetura ou integrações, e os casos afetados sempre que um item pendente de decisão for resolvido.

## 7 Pirâmide de testes

A estratégia prioriza maior volume de testes unitários, seguido por testes de integração e API, com menor volume de testes de sistema e aceitação. A distribuição não reduz a cobertura dos fluxos críticos; busca reduzir custo de execução e detectar falhas mais cedo.

**Tabela 2 — Distribuição qualitativa da pirâmide de testes**

| Camada | Objetivo | Volume esperado |
| --- | --- | --- |
| Unitários | Regras e componentes isolados | Maior |
| Integração / API | Contratos e comunicação entre componentes | Alto |
| Sistema / E2E | Fluxos completos | Moderado |
| Aceitação | Critérios de negócio e escopo | Menor, porém obrigatório para fluxos críticos |

_Fonte: Elaborado pela equipe (2026)._

## 8 Estratégia baseada em risco

**Tabela 3 — Priorização baseada em risco**

| Área de risco | Risco considerado | Prioridade |
| --- | --- | --- |
| Autenticação e autorização | Acesso indevido a dashboard, sessões, relatórios ou evidências; professor acessando sessão de outro professor; participante usando a Dashboard. | Alta |
| Ciclo de vida da sessão | Monitoramento autorizado em período incorreto ou além do horário-limite. | Alta |
| Eventos e mensageria | Perda, duplicidade, associação incorreta ou processamento inconsistente. | Alta |
| Integridade do cliente e dos eventos | Encerramento do cliente, alteração da fila local ou da blacklist sem detecção, inclusive após reinício do computador. | Alta |
| Modos de captura | Item da blacklist não detectado (programa renomeado, CLI de IA, janela oculta, URL em janela sem foco, navegador não suportado). | Alta |
| Navegador | Leitura da URL ou do painel lateral falhar após atualização do Chrome ou do Edge. | Alta |
| Blacklist e evidências | Falha em capturar, associar ou proteger evidência de alerta. | Alta |
| Participante/computador | Contexto de avaliação atribuído incorretamente. | Alta |
| Persistência | Inconsistência do histórico, vínculos ou metadados. | Alta |
| Identidade e acesso | Keycloak ou SUAP indisponível, ou token expirado, interrompendo o monitoramento durante a prova. | Alta |
| Relatórios | Consolidação, armazenamento ou disponibilização incorretos. | Média/Alta |
| Coordenação/auditoria | Exposição indevida de sessões, relatórios ou evidências; papel de coordenador atribuído indevidamente; coordenador conduzindo sessão de outro professor. | Alta |
| Armazenamento de objetos | Objetos expostos ou alterados indevidamente; acesso direto do cliente ao armazenamento. | Alta |
| Desempenho | Consumo do cliente acima do limite ou degradação com 50 participantes por sessão. | Média |
| Serviço auxiliar de rede | DNS cifrado (DoH) e Encrypted Client Hello ocultarem o domínio; driver de captura indisponível nos laboratórios. | Média |
| Serviço de Relatórios | Teste de carga sem ganho ao escalar, por massa de dados leve ou gargalo na API, no MinIO ou no banco; pedido gerado duas vezes. | Alta |

_Fonte: Elaborado pela equipe (2026)._

Regra de prioridade dos casos de teste: a prioridade do caso segue a do requisito — Essencial → Alta, Importante → Média e Desejável → Baixa. Um caso pode ter prioridade maior quando a área de risco acima o justificar; a exceção é indicada no Plano de Testes.

## 9 Ambiente, componentes e tecnologias de teste

As tecnologias abaixo representam a infraestrutura e a stack atualmente documentadas para o sistema. As ferramentas de teste indicadas como “proposta” deverão ser validadas pela equipe antes de serem tratadas como decisão definitiva.

**Tabela 4 — Componentes sob teste e tecnologias de teste propostas**

| Componente | Tecnologia / protocolo | Foco | Tecnologia de teste |
| --- | --- | --- | --- |
| Cliente ARGOS | Rust / Windows / REST / HTTPS / SQLite / UI Automation | Proteção do processo e do diretório de instalação, autenticação, aviso, ingresso, modos de captura, classificação, assinatura HMAC, fila local e envio de eventos e evidências. | cargo test + programa provocador em computador do laboratório |
| Dashboard Web | React / HTTPS / OIDC / SSE | Autenticação, presets, sessões, aprovação, acompanhamento, evidências, relatórios e histórico por perfil. | Vitest + Playwright (propostos) |
| API / Serviços Centrais | Java / Spring Boot / REST / SSE / AMQP / TLS | Regras, blacklist assinada, ingestão, reaplicação, verificação de integridade, alertas, autorização e publicação dos pedidos de relatório. | JUnit 5 + Mockito + Spring Boot Test (propostos) |
| Serviço de Relatórios | Java / Spring Boot / JasperReports / AMQP / S3 API | Consumo da fila, busca dos dados na API com chave dedicada, PDFs, idempotência, DLQ, conclusão pela fila e escala em várias instâncias. | JUnit 5 + Testcontainers (RabbitMQ e MinIO) + k6 (propostos) |
| Keycloak | OIDC / OAuth2 / HTTPS | IAM, tokens, expiração e papéis Professor e Coordenador. | Testes de integração + Postman/Newman (propostos) |
| RabbitMQ | AMQP / AMQPS / TLS | Eventos e trabalhos assíncronos. | Testcontainers + testes de integração; ferramenta de carga a confirmar. |
| PostgreSQL | SQL / TLS | Persistência e integridade. | Testcontainers + testes automatizados (propostos) |
| Serviço de Evidências | Rust / Axum / REST / AMQP / S3 API | Recebimento de prints, validação de token, tamanho, tipo e hash, reenvio idempotente, gravação e aviso de recebimento. | cargo test + integração com MinIO e RabbitMQ (propostos) |
| MinIO | S3 API / HTTPS | Objetos de evidência e relatórios; proteção contra alteração (Object Lock) e retenção de 180 dias. | Testes de integração + Postman/Newman (propostos) |
| Carga | API/serviços | 50 participantes por sessão e 3 sessões simultâneas. | k6 (proposto) |
| Segurança | Aplicação e APIs | Vulnerabilidades e controles. | OWASP ZAP (proposto) |

_Fonte: Baseado na arquitetura e no escopo atuais; ferramentas de teste são propostas para validação da equipe._

## 10 Critérios de entrada

Requisito, caso de uso ou mudança identificada.

Versão testável da funcionalidade/componente disponível.

Ambiente e dependências configurados.

Dados e contas de teste preparados.

Pré-condições do cenário atendidas.

Versão sob teste identificada e registrada.

Para casos que dependem de decisão da equipe (código PD), decisão formalizada.

## 11 Critérios de saída

Todos os casos de prioridade Alta do ciclo executados com resultado PASS ou com defeito formalmente aceito.

Pelo menos 90% dos casos de prioridade Média do ciclo com resultado PASS.

Nenhum defeito de severidade crítica ou alta aberto sem aceite formal.

Casos restantes executados ou classificados como BLOCKED, com o motivo registrado.

Casos pendentes de decisão e de cobertura condicional listados no relatório do ciclo, fora do cálculo acima.

Resultados e evidências registrados.

Regressão aplicável executada.

Os percentuais acima são uma proposta inicial e devem ser confirmados pela equipe.

## 12 Evidências e gestão de defeitos

Cada execução deve registrar o caso de teste, entrada, resultado esperado, resultado obtido, status e evidência. Para defeitos, deve existir rastreabilidade ao requisito e ao caso de teste afetado.

**Tabela 5 — Situações de execução dos testes**

| Status | Significado |
| --- | --- |
| PASS | Resultado observado atende ao resultado esperado. |
| FAIL | Resultado observado não atende ao resultado esperado. |
| BLOCKED | Execução impedida por dependência, indisponibilidade ou defeito bloqueador. |
| A EXECUTAR | Caso planejado, ainda sem execução registrada. |

_Fonte: Elaborado pela equipe (2026)._

As evidências podem incluir capturas de tela, logs, respostas de API, registros do banco, resultados automatizados e relatórios de ferramentas. Para evidências de tela do próprio ARGOS, o vínculo com o evento, a sessão, o participante e o computador deve ser preservado.

## 13 Rastreabilidade

A rastreabilidade será mantida na forma: Requisito → Caso de Uso → Caso de Teste → Execução → Resultado → Evidência/Defeito. Requisitos sem caso de uso correspondente não devem receber associações inventadas; devem permanecer identificados como “sem caso de uso específico” ou como pendência documental.

A matriz completa de rastreabilidade é mantida no Plano de Testes e deve ser atualizada quando requisitos, casos de uso ou arquitetura forem alterados. A tabela de cobertura dos casos de uso do Plano é derivada dessa matriz, para que as duas permaneçam iguais. Casos que dependem de decisão da equipe recebem o código PD e aparecem na matriz com a situação “parte pendente”.

## 14 Responsabilidades

**Tabela 6 — Responsabilidades relacionadas aos testes**

| Responsável | Responsabilidade |
| --- | --- |
| Desenvolvimento | Disponibilizar versões testáveis, corrigir defeitos e apoiar análise de logs. |
| Responsáveis por testes | Preparar cenários, executar testes, registrar resultados, evidências e defeitos. |
| Equipe | Revisar resultados, validar correções, decidir os itens pendentes (PD) e manter rastreabilidade. |
| Responsáveis pelo ambiente | Manter dependências e integrações necessárias aos testes. |

_Fonte: Elaborado pela equipe (2026)._

## 15 Pontos de refinamento

Resolver os itens pendentes de decisão listados no Plano de Testes (seção 15).

Detalhar os fluxos textuais principais e alternativos dos casos de uso.

Decidir sobre o caso de uso “Sair de uma Sessão”, que não possui requisito funcional próprio (Questão em aberto 9 do Documento de Requisitos). O RF-24 e o RF-41 já pressupõem o fim da participação; a cobertura permanece pendente até a decisão (PD-05).

Formalizar em documento próprio a especificação de mensageria definida (filas api.eventos.processar, api.evidencias.recebidas e api.relatorios.gerar) e alinhar os casos MQ.

Definir a composição inicial do catálogo de itens de blacklist e o tratamento de navegadores não suportados (Questão em aberto 3).

Detalhar a federação entre o Keycloak e o SUAP: protocolo, claims, expiração e tratamento de indisponibilidade (Questão em aberto 2).

Definir o texto do aviso de monitoramento apresentado ao participante e sua base legal (Questão em aberto 4).

Validar no Chrome e no Edge a leitura do painel lateral de IA e o custo da leitura da URL (Questão em aberto 7).

Montar um computador de testes com a configuração do laboratório e o programa provocador.

Confirmar com a equipe de TI a instalação do serviço auxiliar de rede e do driver de captura nos laboratórios (Questão em aberto 11).

Definir a latência aceitável da dashboard (Questão em aberto 5).

Confirmar em teste os limites de desempenho e capacidade definidos no Documento de Requisitos (Questão em aberto 6).

Definir o processo do administrador para atribuir e retirar o papel de coordenador no Keycloak.

Confirmar os percentuais dos critérios de saída.

## 16 Conclusão

A Estratégia de Testes estabelece a abordagem para avaliar o ARGOS de forma incremental e integrada, priorizando os requisitos essenciais, os fluxos críticos e os pontos de maior risco. A estratégia contempla a arquitetura atual, os modos de captura e a proteção do cliente, a mensageria assíncrona, as evidências de tela e o Serviço de Evidências, o Serviço de Relatórios e sua escalabilidade, a integridade dos registros, o armazenamento de objetos, a geração de relatórios e os perfis de Professor, Coordenador e Participante.

Os critérios quantitativos definidos no Documento de Requisitos (consumo do cliente, capacidade, sinal de presença, intervalo entre capturas e retenção) devem ser confirmados nos testes. A estratégia e o Plano de Testes devem ser atualizados sempre que novas definições forem formalizadas.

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
