# Declaração do Escopo

**Projeto:** ARGOS - Sistema de Monitoramento de Sessões de Avaliação

**Documento:** Declaração do Escopo

> **Origem.** Convertido em 03/12/2026 da "ARGOS - Declaração de Escopo (Visão geral) (01-12)" (Drive). A partir desta conversão, este arquivo é o original; o Drive guarda só exportações. Mudanças de escopo seguem a seção 13 e entram por PR neste repositório.

## 1. Finalidade

Este documento define o escopo do projeto ARGOS, estabelecendo seu propósito, objetivos, limites, principais entregas, premissas, restrições e critérios gerais de aceitação.

A declaração do escopo serve como referência para o levantamento e refinamento de requisitos, elaboração dos casos de uso, definição da arquitetura, planejamento dos testes e controle de mudanças do projeto.

## 2. Justificativa

Avaliações presenciais realizadas nos computadores dos laboratórios apresentam uma limitação de fiscalização: o professor não consegue acompanhar simultaneamente, de forma contínua e detalhada, as atividades digitais executadas por todos os participantes.

A observação exclusivamente presencial dificulta a identificação e a reconstrução posterior de eventos relevantes ocorridos durante a prova, como abertura de aplicações, uso de ferramentas de inteligência artificial, acesso a sites ou mudança entre janelas.

O ARGOS é proposto como uma ferramenta de apoio à fiscalização presencial, permitindo registrar e centralizar informações relevantes sobre a utilização dos computadores durante uma sessão de avaliação e preservar evidências associadas aos itens da blacklist definida para a sessão.

O sistema não pretende substituir o professor, bloquear ações do participante nem determinar automaticamente a ocorrência de fraude. Eventos, alertas, evidências e relatórios devem servir como elementos de apoio à análise humana.

## 3. Objetivo Geral

Desenvolver uma plataforma capaz de auxiliar o acompanhamento de avaliações presenciais realizadas nos computadores dos laboratórios da instituição, registrando, centralizando e apresentando eventos relevantes ocorridos durante o período autorizado da sessão, preservando evidências vinculadas aos itens da blacklist da sessão e disponibilizando informações consolidadas para acompanhamento e auditoria.

## 4. Objetivos Específicos

O projeto tem como objetivos:

- permitir a criação e o gerenciamento de sessões de avaliação;

- exigir autenticação institucional via SUAP para professores, coordenadores e participantes;

- permitir que participantes autenticados, após aceitarem o aviso de monitoramento, ingressem em uma sessão por meio do código da sessão;

- identificar separadamente o participante e o computador utilizado;

- permitir ao professor conferir e aprovar os participantes, os computadores e a situação inicial do ambiente;

- iniciar e encerrar o monitoramento de forma vinculada ao ciclo de vida da sessão e ao seu horário-limite;

- permitir ao professor definir a blacklist da sessão a partir de presets compartilhados, formados por itens de um catálogo do sistema e por itens livres;

- registrar eventos relevantes ocorridos nos computadores durante a avaliação, incluindo processos, sites, janelas ocultas, extensões, dispositivos, rede e integridade do próprio cliente;

- classificar como alerta, com captura de evidência de tela, todo evento que corresponda à blacklist da sessão;

- disponibilizar eventos, alertas e evidências ao professor durante e após a sessão;

- preservar um histórico das atividades registradas;

- destacar ocorrências relevantes para análise do professor, sem determinar fraude automaticamente;

- possibilitar a geração assíncrona de relatórios em PDF, geral da sessão e individual por participante;

- permitir ao professor consultar o histórico das suas sessões e ao coordenador acompanhar em modo consulta as sessões em andamento e consultar o histórico, os relatórios e as evidências de todas as sessões;

- detectar e sinalizar indícios de manipulação do cliente e dos registros;

- manter o monitoramento restrito ao contexto e ao período autorizado da avaliação.

## 5. Atores do Sistema

### 5.1 Professor

Pessoa responsável pela condução da avaliação.

Compete ao professor autenticar-se obrigatoriamente por meio do SUAP para acessar a dashboard do ARGOS, manter presets de blacklist, criar e configurar a sessão, disponibilizar o código de ingresso, conferir e aprovar os participantes, iniciar a avaliação, acompanhar eventos, alertas e evidências, marcar alertas como analisados, solicitar relatórios e finalizar a sessão. O professor acessa somente as sessões sob sua responsabilidade, inclusive no histórico.

### 5.2 Participante

Aluno que realiza a avaliação presencial em um computador de laboratório da instituição com o cliente ARGOS instalado.

O participante entra no Windows com sua matrícula e senha do SUAP, sem privilégios de administrador. Antes de solicitar ingresso na sessão disponibilizada pelo professor, deve autenticar-se no cliente ARGOS por meio do SUAP e aceitar o aviso de monitoramento. Após a autenticação, o participante solicita ingresso utilizando o código da sessão, e o computador é associado à sua identidade institucional para conferência e aprovação pelo professor.

### 5.3 Coordenador

Professor com permissão de supervisão e auditoria institucional das avaliações monitoradas pelo ARGOS.

O papel de coordenador é atribuído pelo administrador do sistema. O coordenador mantém todas as funções do professor e, além delas, acompanha em modo consulta as sessões em andamento e consulta as sessões, eventos, alertas, evidências e relatórios de todas as sessões, independentemente do professor responsável. O acesso do coordenador tem finalidade de supervisão e auditoria e não autoriza a alteração dos registros históricos nem a condução de sessões de outros professores.

## 6. Descrição do Escopo do Produto

O ARGOS compreenderá uma solução formada por um cliente nativo executado nos computadores dos laboratórios, uma dashboard web utilizada por professores e coordenadores, serviços centrais responsáveis pelo domínio da aplicação, um serviço dedicado à geração assíncrona de relatórios, um serviço dedicado ao recebimento de evidências de tela, infraestrutura de mensageria assíncrona, persistência transacional e armazenamento de objetos para relatórios e evidências.

O funcionamento geral será baseado em sessões de avaliação.

O cliente ARGOS inicia com o login do Windows e permanece em segundo plano. O participante autentica-se institucionalmente, aceita o aviso de monitoramento e informa o código da sessão; o cliente envia aos serviços centrais o token de acesso, o código, a identificação do computador e a situação inicial do ambiente. Os serviços centrais validam a identidade e as regras de ingresso e apresentam o pedido ao professor para aprovação.

Após o início da sessão, o cliente obtém a blacklist da sessão, assinada e versionada pelos serviços centrais, e envia eventos de monitoramento por uma interface autenticada, mantendo-os em armazenamento local até a confirmação de recebimento. Eventos aceitos são encaminhados para processamento assíncrono por infraestrutura interna de mensageria, sem que o cliente acesse diretamente o broker de mensagens. A sinalização periódica de presença informa ao cliente o estado da sessão, o horário-limite e a versão vigente da blacklist, e o cliente encerra a coleta ao atingir o horário-limite mesmo sem comunicação.

Quando um evento corresponde a um item da blacklist, formada pelo preset escolhido pelo professor e pelos sinais gerais definidos pelo sistema, o cliente o classifica como alerta e captura uma imagem da tela como evidência. O arquivo é enviado a um serviço dedicado de recebimento de evidências, que valida a autorização e a integridade do arquivo antes de armazená-lo; o cliente não acessa diretamente o armazenamento de objetos nem recebe credenciais desse armazenamento. Os serviços centrais reaplicam a blacklist a cada evento recebido e sinalizam divergências de classificação.

Cada evento possui identificador único, número de sequência e assinatura criptográfica encadeada, o que permite aos serviços centrais identificar registros ausentes ou alterados. O cliente protege o próprio processo contra encerramento, suspensão e acesso à memória por usuários sem privilégios de administrador. Como é executado em computador operado pelo participante, o sistema detecta e sinaliza indícios de manipulação, cabendo ao professor a análise e a decisão.

A geração de relatórios, geral da sessão e individual por participante, em PDF, é executada por um serviço dedicado, desacoplado dos serviços centrais e do fluxo interativo da dashboard. Os serviços centrais publicam a solicitação na infraestrutura de mensageria e respondem de imediato; o serviço de relatórios, que pode operar com várias instâncias, consome a solicitação, gera o arquivo, armazena-o no armazenamento de objetos e informa a conclusão, cuja referência é mantida pelo sistema central.

A arquitetura vigente, detalhada no modelo C4 do projeto, adota atualmente Keycloak para IAM, RabbitMQ para mensageria assíncrona, PostgreSQL para persistência transacional, MinIO como armazenamento de objetos, serviços centrais em Java/Spring Boot, um microsserviço de relatórios em Java/Spring Boot com JasperReports, cliente nativo em Rust para Windows e um microsserviço em Rust para recebimento de evidências. Essas tecnologias constituem decisões arquiteturais atuais e não alteram, por si só, os limites funcionais estabelecidos neste documento.

## 7. Escopo Incluído

### 7.1 Sessões de avaliação

- manutenção de presets de blacklist compartilhados entre professores e coordenadores, formados por itens de um catálogo do sistema e por itens livres;

- criação de sessões com título, turma, descrição, horário-limite e preset de blacklist;

- geração de código de ingresso válido até o encerramento da sessão, com possibilidade de troca;

- controle do início e término da sessão, com encerramento automático no horário-limite;

- consulta de sessões realizadas.

### 7.2 Participantes e computadores

- autenticação obrigatória do participante por meio do SUAP antes do ingresso em uma sessão;

- aceite obrigatório do aviso de monitoramento antes do ingresso;

- solicitação de ingresso do participante autenticado mediante o código da sessão;

- identificação do participante e do computador utilizado, com comparação ao usuário do Windows;

- envio da situação inicial do ambiente e sua apresentação ao professor;

- aprovação do ingresso pelo professor, inclusive após o início da sessão;

- retorno automático à sessão após interrupção e troca de computador autorizada pelo professor.

### 7.3 Monitoramento e eventos

- ativação do monitoramento após aprovação do ingresso e início da sessão;

- cliente que inicia com o login do Windows, permanece em segundo plano e protege o próprio processo;

- obtenção, pelo cliente, da blacklist assinada e versionada da sessão;

- identificação de processos, de URLs e de painéis de IA nos navegadores suportados, de janelas ocultas da captura, de extensões de navegador e do VS Code, de dispositivos conectados e de mudanças de rede e de proxy;

- classificação dos eventos em registro ou alerta conforme a blacklist, com reaplicação da blacklist pelos serviços centrais;

- envio autenticado dos eventos aos serviços centrais e processamento assíncrono após sua aceitação;

- verificação da integridade e da sequência dos eventos e sinalização de interrupções e de manipulações do cliente;

- tratamento de interrupções temporárias de comunicação;

- encerramento da coleta ao final da sessão ou no horário-limite;

- como funcionalidades desejáveis, lista de sites esperados por sessão, integração com os registros de DNS da rede do laboratório e serviço auxiliar de rede, instalado por administrador, que registra os domínios consultados por DNS e os servidores de destino das conexões do computador, implementadas conforme a disponibilidade da equipe.

### 7.4 Evidências de tela

- captura de tela de todos os monitores acionada por alerta;

- associação da evidência ao evento, sessão, participante e computador correspondentes;

- envio das evidências ao serviço dedicado de recebimento, com verificação de hash e sem acesso direto do cliente ao armazenamento de objetos;

- armazenamento das evidências em armazenamento de objetos, protegidas contra alteração e exclusão durante a retenção de 180 dias;

- preservação temporária e posterior sincronização de evidências quando ocorrer indisponibilidade de comunicação;

- consulta das evidências pelos professores;

- proteção das evidências contra acesso não autorizado.

### 7.5 Acompanhamento

- visualização dos participantes, dos computadores e do estado de cada participação;

- acompanhamento dos eventos e alertas registrados, com destaque visual e sinal sonoro para alertas;

- apresentação das evidências associadas aos alertas e do estado de cada evidência;

- organização dos registros em ordem temporal;

- sinalização de desconexão do participante após 15 segundos sem sinal de presença;

- marcação de alertas como analisados.

### 7.6 Histórico e relatórios

- armazenamento dos registros associados à sessão;

- consulta posterior ao histórico;

- geração assíncrona de relatórios em PDF, geral da sessão e individual por participante, por um serviço dedicado que pode operar com várias instâncias;

- armazenamento dos arquivos de relatório em armazenamento de objetos;

- manutenção de metadados e referências dos relatórios no sistema central;

- consulta e acesso aos relatórios conforme as permissões do usuário.

### 7.7 Coordenação e auditoria

- autenticação do coordenador por meio do SUAP;

- atribuição do papel de coordenador pelo administrador do sistema;

- acompanhamento, em modo consulta, das sessões em andamento e consulta, pelo coordenador, de todas as sessões, independentemente do professor responsável;

- acesso aos relatórios e evidências dessas sessões;

- utilização das informações preservadas para supervisão e auditoria sem alteração dos registros históricos por meio das funções de consulta.

## 8. Fora do Escopo

Não fazem parte do escopo atual do ARGOS:

- aplicação de avaliações remotas ou fora dos laboratórios da instituição;

- uso do cliente ARGOS em dispositivos pessoais;

- comprovação automática de presença física;

- monitoramento permanente do computador;

- coleta de atividades ou evidências fora do período autorizado da sessão;

- bloqueio de programas, sites ou ações do participante;

- determinação automática de fraude;

- aplicação automática de penalidades ou sanções;

- tomada autônoma de decisões acadêmicas ou disciplinares;

- substituição da fiscalização presencial, inclusive quanto ao uso de celulares e outros dispositivos;

- controle remoto do computador;

- gravação audiovisual contínua do participante;

- gravação contínua ou visualização em tempo real da tela do participante;

- inspeção do conteúdo dos pacotes de rede e execução do cliente ARGOS com privilégios de administrador.

A visualização de tela em tempo quase real poderá ser considerada como evolução futura. Capturas persistidas como evidência permanecem limitadas aos alertas da sessão.

Recursos adicionais poderão ser considerados futuramente mediante revisão formal do escopo.

## 9. Principais Entregas

### E01 — Cliente ARGOS

Aplicação nativa para Windows, instalada por administrador nos computadores dos laboratórios, que inicia com o login do Windows e protege o próprio processo. É responsável pela autenticação institucional, pelo aceite do aviso de monitoramento, pela solicitação de ingresso, pela identificação do computador, pela coleta e classificação de eventos conforme a blacklist da sessão, pela captura de evidências nos alertas, pela fila local com envio assinado e pela comunicação com os serviços centrais e com o serviço de recebimento de evidências.

### E02 — Sistema Central ARGOS

Conjunto de serviços responsável pelo gerenciamento das sessões, participantes, computadores, autorizações, catálogo e presets de blacklist, eventos, alertas, histórico, metadados de evidências e relatórios e demais regras do domínio. Também é responsável por entregar a blacklist assinada aos clientes, receber e validar os eventos, reaplicar a blacklist, encaminhar trabalhos assíncronos à infraestrutura interna de mensageria e solicitar a geração dos relatórios.

### E03 — Dashboard Web

Interface utilizada por professores e coordenadores, conforme seus perfis, para manutenção de presets, criação e controle de sessões, aprovação de ingressos, acompanhamento em tempo real com destaque e sinal sonoro para alertas, análise de evidências, consulta histórica e acesso a relatórios.

### E04 — Serviço de Recebimento de Evidências

Microsserviço independente responsável por receber as evidências de tela enviadas pelo cliente, validar a autorização da conexão e o hash do arquivo, armazená-las no armazenamento de objetos e informar o recebimento aos serviços centrais por meio da mensageria.

### E05 — Serviço de Geração de Relatórios

Microsserviço independente responsável por consumir as solicitações de relatório publicadas pelos serviços centrais, gerar os relatórios geral e individual em PDF, armazená-los no armazenamento de objetos e informar a conclusão por meio da mensageria. Pode operar com várias instâncias, e o ganho dessa escala é comprovado por teste de carga.

### E06 — Infraestrutura de Mensageria Assíncrona

Mecanismo interno responsável por desacoplar o recebimento de eventos de seu processamento posterior e por distribuir solicitações assíncronas, incluindo a geração de relatórios e o aviso de evidências recebidas.

### E07 — Armazenamento de Objetos

Mecanismo destinado ao armazenamento de arquivos de relatório e evidências de tela, com proteção contra alteração e exclusão durante o período de retenção. Os clientes não acessam diretamente esse armazenamento.

### E08 — Persistência Transacional

Mecanismos responsáveis pela preservação das informações estruturadas de sessão, presets, participantes, computadores, eventos, alertas, estados e metadados ou referências de evidências e relatórios.

### E09 — Integração de Identidade e Acesso

Mecanismo de IAM responsável pela autenticação do acesso ao ARGOS e integração com o serviço institucional do SUAP, incluindo emissão e validação de tokens e aplicação de papéis gerais de acesso.

### E10 — Documentação do Projeto

Documentação necessária para apoiar o desenvolvimento, incluindo, no mínimo:

- declaração do escopo;

- documento de requisitos;

- casos de uso;

- arquitetura do sistema;

- modelo de dados;

- fluxo de mensageria;

- política de armazenamento e retenção de evidências;

- plano e estratégia de testes.

## 10. Premissas

O projeto considera que:

- as avaliações monitoradas ocorrerão presencialmente nos laboratórios da instituição;

- haverá um professor responsável no laboratório;

- os computadores do laboratório utilizarão Windows 10 ou 11 e possuirão o cliente ARGOS instalado e mantido por administrador;

- os participantes entrarão no Windows com matrícula e senha do SUAP, sem privilégios de administrador;

- participantes deverão autenticar-se no cliente ARGOS por meio do SUAP e aceitar o aviso de monitoramento antes de ingressar em qualquer sessão;

- professores e coordenadores deverão autenticar-se por meio do SUAP antes de acessar a dashboard;

- o administrador do sistema definirá quais usuários possuem o papel de coordenador;

- a identidade institucional autenticada e a identidade do computador serão tratadas separadamente;

- o professor será responsável pela conferência presencial e pela aprovação dos participantes;

- a conta do Windows auxiliará na identificação do contexto de uso, mas não substituirá a identidade institucional autenticada;

- o catálogo de itens de blacklist e os sinais gerais serão definidos antes da avaliação;

- os navegadores suportados serão o Google Chrome e o Microsoft Edge;

- os computadores permitirão a captura de tela pelo cliente executado na conta do participante;

- decisões sobre possíveis irregularidades permanecerão sob responsabilidade humana.

## 11. Restrições

O projeto deverá considerar que:

- a primeira versão do cliente ARGOS oferece suporte apenas ao Windows;

- o cliente opera sem privilégios de administrador; o registro de DNS do computador e a identificação das conexões de rede dependem do serviço auxiliar de rede, opcional e instalado por administrador;

- o cliente é executado em computador operado pelo participante, o que impede garantir a integridade absoluta dos dados coletados localmente;

- o monitoramento não deve comprometer significativamente a utilização do computador durante a avaliação;

- interrupções temporárias de rede podem ocorrer;

- a coleta deverá ser limitada aos dados e evidências necessários para a finalidade da sessão;

- a autenticação obrigatória via SUAP depende da disponibilidade e dos serviços de autenticação fornecidos pelo sistema institucional;

- demais integrações institucionais dependem de serviços externos ao ARGOS;

- evidências de tela e relatórios exigem capacidade de armazenamento de objetos compatível com a retenção de 180 dias.

## 12. Critérios Gerais de Aceitação

O produto será considerado aderente ao escopo quando for possível demonstrar que:

1.  o professor somente consegue acessar a dashboard após autenticação institucional válida;

2.  o professor autenticado consegue definir a blacklist da sessão a partir de presets e criar e controlar uma sessão de avaliação;

3.  participantes somente conseguem solicitar ingresso após autenticação institucional válida, aceite do aviso de monitoramento e informação do código;

4.  participante autenticado e computador são identificados separadamente, e a divergência com o usuário do Windows é sinalizada;

5.  o professor consegue conferir e aprovar os participantes, com a situação inicial do ambiente, antes da participação efetiva na sessão;

6.  o monitoramento é iniciado somente após a aprovação do ingresso e o início da sessão;

7.  eventos previstos podem ser registrados e enviados de forma autenticada aos serviços centrais;

8.  os eventos aceitos podem ser processados de forma desacoplada do envio realizado pelo cliente;

9.  o professor consegue acompanhar os registros produzidos durante a sessão, com destaque visual e sinal sonoro para alertas;

10. todo evento que corresponda à blacklist da sessão produz alerta e captura de evidência de tela durante uma sessão autorizada;

11. a evidência capturada é armazenada e permanece associada ao evento, participante, computador e sessão correspondentes;

12. o professor consegue consultar a evidência produzida por um alerta;

13. o monitoramento e a captura de evidências são encerrados juntamente com a autorização da sessão ou no horário-limite;

14. eventos e evidências pendentes podem ser preservados temporariamente diante de interrupções de comunicação e posteriormente sincronizados;

15. os registros permanecem disponíveis para consulta posterior durante a retenção de 180 dias;

16. a geração de relatório ocorre sem bloquear as operações interativas essenciais da aplicação;

17. os relatórios geral e individual são gerados em PDF, armazenados, referenciados pelo sistema central e disponibilizados a professores e coordenadores conforme seus perfis;

18. o serviço de relatórios opera com várias instâncias consumindo as mesmas solicitações, e o ganho de desempenho é comprovado por teste de carga;

19. eventos, alertas, evidências e relatórios permanecem elementos de apoio à análise humana, sem decisão automática sobre fraude;

20. usuário sem privilégios de administrador não consegue encerrar o cliente ARGOS, e a interrupção do cliente ou a ausência de sinal de presença por mais de 15 segundos é sinalizada ao professor;

21. o professor acessa somente as suas sessões, e o coordenador consegue acompanhar em modo consulta as sessões em andamento e consultar as sessões, relatórios e evidências de todos os professores, sem alterar os registros;

22. credenciais do armazenamento de objetos não são distribuídas ao cliente, e a evidência com hash divergente é rejeitada ou marcada como inconsistente;

23. lacunas na sequência de eventos, alterações de registros, blacklist com assinatura inválida e divergências de classificação são detectadas e sinalizadas ao professor.

Critérios técnicos e quantitativos deverão ser detalhados e refinados nos requisitos, casos de uso, arquitetura e plano de testes.

## 13. Controle de Alterações de Escopo

Funcionalidades que alterem os objetivos, as entregas, os limites ou as exclusões descritas neste documento deverão ser avaliadas como mudança de escopo.

Mudanças aprovadas deverão resultar na atualização da documentação correspondente, mantendo coerência entre escopo, requisitos, arquitetura e testes.

## 14. Referências Metodológicas

- Project Management Institute (PMI). *A Guide to the Project Management Body of Knowledge (PMBOK Guide)*.

- ISO/IEC/IEEE 29148:2018. *Systems and software engineering — Life cycle processes — Requirements engineering*.

- Systems Engineering Body of Knowledge (SEBoK). Conteúdos relacionados a necessidades de stakeholders e definição de requisitos.
