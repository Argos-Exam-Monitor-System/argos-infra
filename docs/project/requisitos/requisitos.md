# Documento de Requisitos

**Projeto:** ARGOS - Sistema de Monitoramento de Sessões de Avaliação

**Documento:** Requisitos Funcionais e Não Funcionais

> **Origem.** Convertido em 03/12/2026 da "ARGOS - Declaração de Requisitos (01-12)" (Drive). A partir desta conversão, este arquivo é o original; o Drive guarda só exportações.
>
> **Decisões posteriores.** Algumas questões da seção 9 já foram decididas depois de 01/12 (por exemplo, as questões 3, 5 e 9) e outras ficaram fora desta entrega. Vale o [registro de decisões](../decisoes.md) até a próxima revisão deste documento.

## 1. Finalidade

Este documento registra os requisitos do ARGOS em nível funcional e de qualidade, servindo como base para casos de uso, arquitetura, implementação e testes.

Os requisitos são descritos de forma objetiva e identificável. Decisões detalhadas de implementação permanecem documentadas na arquitetura, enquanto este documento registra as capacidades e restrições que essas decisões devem atender.

## 2. Escopo de Referência

Os requisitos deste documento estão subordinados à **Declaração do Escopo do ARGOS**.

O sistema tem como finalidade auxiliar o acompanhamento de avaliações presenciais realizadas nos computadores dos laboratórios da instituição, registrando e apresentando eventos relevantes ocorridos durante uma sessão autorizada, preservando evidências associadas aos itens da blacklist da sessão e mantendo os registros disponíveis para análise posterior. O ARGOS monitora e registra; não bloqueia programas, sites ou ações do participante.

## 3. Atores

### 3.1 Professor

Responsável por autenticar-se obrigatoriamente por meio do SUAP para acessar a dashboard do ARGOS e, após a autenticação, manter presets de blacklist, criar, preparar, iniciar, acompanhar e finalizar sessões de avaliação, aprovar ingressos, analisar alertas e evidências, solicitar relatórios e consultar o histórico das sessões sob sua responsabilidade. O professor não acessa sessões de outros professores.

### 3.2 Participante

Aluno que realiza a avaliação presencial em um computador de laboratório da instituição, no qual entra com sua matrícula e senha do SUAP e não possui privilégios de administrador. Deve autenticar-se no cliente ARGOS por meio do SUAP e aceitar o aviso de monitoramento antes de solicitar ingresso em uma sessão.

### 3.3 Coordenador

Professor com permissão de supervisão e auditoria institucional, atribuída pelo administrador do sistema. Possui todas as funções do professor e, além disso, acompanha em modo consulta as sessões em andamento e consulta os eventos, alertas, evidências e relatórios de todas as sessões, independentemente do professor responsável, sem conduzir sessões de outros professores nem alterar os registros históricos.

## 4. Prioridade dos Requisitos

| Prioridade | Significado |
| --- | --- |
| Essencial | Sem o requisito, uma capacidade fundamental ou o objetivo principal do sistema fica comprometido. |
| Importante | O requisito agrega valor significativo e é esperado no produto, mas sua ausência temporária não inviabiliza o conceito central. |
| Desejável | O requisito representa melhoria ou evolução que pode ser postergada sem comprometer as capacidades centrais. |

A prioridade representa a importância relativa do requisito e não um prazo de implementação.

## 5. Requisitos Funcionais

| ID | Ator relacionado | Requisito | Prioridade |
| --- | --- | --- | --- |
| RF-01 | Professor e Coordenador | O sistema deverá exigir autenticação válida do professor e do coordenador por meio do SUAP antes de permitir acesso à dashboard do ARGOS. | Essencial |
| RF-02 | Participante | O cliente ARGOS deverá exigir autenticação válida do participante por meio do SUAP antes de permitir a solicitação de ingresso em uma sessão. | Essencial |
| RF-03 | Professor, Coordenador e Participante | O sistema deverá integrar-se ao SUAP, por meio do serviço de identidade e acesso do ARGOS, como mecanismo institucional obrigatório de autenticação. | Essencial |
| RF-04 | Participante | O sistema deverá identificar o participante associado à sessão a partir da identidade institucional autenticada via SUAP. | Essencial |
| RF-05 | Participante | O cliente ARGOS deverá comparar o usuário autenticado no Windows com a identidade autenticada via SUAP e sinalizar como alerta qualquer divergência. | Importante |
| RF-06 | Participante | O sistema deverá identificar o computador do laboratório utilizado pelo participante e manter a associação entre sessão, participante e computador. | Essencial |
| RF-07 | Professor | O sistema deverá disponibilizar um catálogo de itens de blacklist, no qual cada item define as características usadas para reconhecê-lo, como nome, nome original e assinatura digital do programa, trechos de linha de comando, domínios e URLs, identificadores de extensão e títulos de janela. | Essencial |
| RF-08 | Professor | O sistema deverá permitir que o professor crie presets de blacklist compostos por itens do catálogo e por itens livres, informados como nome de programa ou como domínio ou URL. | Essencial |
| RF-09 | Professor | O sistema deverá registrar o autor de cada preset, sistema ou professor, e permitir que qualquer professor ou coordenador utilize presets criados por outros autores. | Importante |
| RF-10 | Professor | Ao editar um preset de outro autor, o sistema deverá criar uma cópia pertencente ao professor, preservando o preset original e registrando a origem da cópia. | Importante |
| RF-11 | Professor | O sistema deverá permitir que o professor crie uma sessão de avaliação informando título, turma, descrição, horário-limite e preset de blacklist, podendo usar, editar ou criar um preset nesse momento. | Essencial |
| RF-12 | Professor | O sistema deverá gerar um código de ingresso válido até o encerramento da sessão e permitir que o professor gere um novo código, invalidando o anterior. | Essencial |
| RF-13 | Professor | O sistema deverá permitir que o professor inicie a sessão de avaliação. | Essencial |
| RF-14 | Professor | O sistema deverá permitir que o professor altere o horário-limite de uma sessão em andamento e comunicar o novo horário aos clientes conectados. | Importante |
| RF-15 | Professor | O sistema deverá permitir que o professor encerre a sessão e deverá encerrá-la automaticamente ao atingir o horário-limite, caso ainda esteja em andamento. | Essencial |
| RF-16 | Participante | O cliente ARGOS deverá iniciar com o login do Windows, permanecer em segundo plano com ícone na área de notificação e indicar se há sessão em andamento, com ícone em preto e branco fora da sessão e colorido durante a sessão. | Essencial |
| RF-17 | Participante | O cliente ARGOS deverá apresentar, antes do ingresso, um aviso sobre os dados coletados e sobre quem poderá consultá-los e exigir o aceite do participante, registrando a data e a hora do aceite; sem o aceite, o ingresso não poderá ser solicitado. | Essencial |
| RF-18 | Participante | O cliente ARGOS deverá permitir que o participante solicite ingresso em uma sessão informando o código disponibilizado pelo professor. | Essencial |
| RF-19 | Participante | Ao solicitar ingresso, o cliente ARGOS deverá enviar a situação inicial do ambiente, incluindo programas abertos, extensões instaladas no navegador e no VS Code, monitores conectados e configuração de rede e de proxy. | Importante |
| RF-20 | Professor | O sistema deverá apresentar ao professor cada pedido de ingresso, com participante, computador e situação inicial do ambiente, antes da aprovação. | Essencial |
| RF-21 | Professor | O sistema deverá permitir que o professor aprove ou recuse cada pedido de ingresso, inclusive após o início da sessão. | Essencial |
| RF-22 | Participante | Após interrupção de comunicação ou reinício do computador durante a sessão, o cliente ARGOS deverá retornar automaticamente à mesma sessão, sem novo código e sem nova aprovação, e o sistema deverá registrar o intervalo da interrupção. | Importante |
| RF-23 | Professor | O sistema deverá permitir que o professor autorize a troca de computador de um participante durante a sessão, mantendo um histórico único do participante que abranja os computadores utilizados. | Importante |
| RF-24 | Participante | O cliente ARGOS deverá iniciar o monitoramento quando a sessão for iniciada, ou quando o ingresso for aprovado após o início, e encerrá-lo no encerramento da sessão, no horário-limite ou no fim da participação. | Essencial |
| RF-25 | Participante | O cliente ARGOS deverá obter do sistema central a blacklist da sessão, composta pelo preset escolhido e pelos sinais gerais definidos pelo sistema, e obtê-la novamente sempre que a versão informada na sinalização periódica de presença mudar. | Essencial |
| RF-26 | Participante | O cliente ARGOS deverá identificar a abertura e o encerramento de processos, registrando nome, caminho, linha de comando, nome original e assinatura digital do executável, e reconhecer os itens da blacklist, inclusive programas renomeados, ferramentas de IA executadas em terminal, acesso remoto, máquinas virtuais e aplicativos de comunicação. | Essencial |
| RF-27 | Participante | O cliente ARGOS deverá identificar a URL da aba ativa de cada janela dos navegadores suportados e reconhecer os sites e URLs incluídos na blacklist. | Essencial |
| RF-28 | Participante | O cliente ARGOS deverá identificar painel lateral de assistente de IA aberto nos navegadores suportados. | Importante |
| RF-29 | Participante | O cliente ARGOS deverá identificar janelas ocultas da captura de tela e registrar o título da janela em foco. | Essencial |
| RF-30 | Participante | O cliente ARGOS deverá identificar extensões de navegador e do VS Code incluídas na blacklist, no ingresso e durante a sessão. | Importante |
| RF-31 | Participante | O cliente ARGOS deverá identificar a conexão de monitor adicional e de dispositivo de armazenamento removível durante a sessão. | Importante |
| RF-32 | Participante | O cliente ARGOS deverá identificar a troca de rede e a ativação ou alteração de proxy durante a sessão. | Importante |
| RF-33 | Participante | O cliente ARGOS deverá registrar as conexões de rede de processos com endereços associados a domínios da blacklist, como informação complementar aos demais registros. | Desejável |
| RF-34 | Professor, Coordenador e Participante | O sistema deverá identificar e sinalizar como alerta o encerramento ou a interrupção do cliente ARGOS, a ausência de sinalização de presença acima do limite definido, depurador anexado ao cliente, alteração do relógio do sistema, troca ou bloqueio da sessão do Windows e conexão simultânea do mesmo participante em mais de um cliente. | Essencial |
| RF-35 | Professor | O sistema deverá classificar cada evento como registro ou alerta, sendo alerta todo evento que corresponda a um item da blacklist da sessão, incluindo os sinais gerais. | Essencial |
| RF-36 | Participante | Ao registrar um alerta durante uma sessão autorizada e iniciada, o cliente ARGOS deverá capturar uma imagem da tela como evidência associada ao evento. | Essencial |
| RF-37 | Professor, Coordenador e Participante | O sistema deverá transmitir e armazenar os eventos registrados durante a sessão. | Essencial |
| RF-38 | Participante | O cliente ARGOS deverá preservar temporariamente eventos e evidências ainda não enviados quando ocorrer interrupção de comunicação e sincronizá-los após o restabelecimento, mantendo a associação de cada evidência com o evento original. | Importante |
| RF-39 | Professor | O sistema central deverá reaplicar a blacklist da sessão a cada evento recebido e sinalizar como alerta a divergência entre a classificação feita pelo cliente e a do sistema central. | Importante |
| RF-40 | Professor | O sistema deverá armazenar cada evidência com referência que permita associá-la de forma inequívoca ao evento, à sessão, ao participante e ao computador correspondentes. | Essencial |
| RF-41 | Professor | O sistema deverá apresentar ao professor, durante a sessão, os participantes, os computadores e o estado de cada participação (aguardando aprovação, em prova, desconectado ou encerrada). | Essencial |
| RF-42 | Professor | O sistema deverá apresentar ao professor os eventos recebidos durante a sessão, com destaque visual e sinal sonoro para alertas. | Essencial |
| RF-43 | Professor e Coordenador | O sistema deverá permitir que o professor visualize as evidências associadas aos eventos das suas sessões, e o coordenador as de todas as sessões, para fins de análise. | Essencial |
| RF-44 | Professor | O sistema deverá permitir que o professor marque alertas como analisados. | Importante |
| RF-45 | Professor e Coordenador | O sistema deverá permitir que o professor, nas suas sessões, e o coordenador, em qualquer sessão, solicitem um relatório geral da sessão, em PDF, com visão objetiva dos participantes e dos alertas. | Importante |
| RF-46 | Professor e Coordenador | O sistema deverá permitir que o professor, nas suas sessões, e o coordenador, em qualquer sessão, solicitem, para cada participante, um relatório individual detalhado em PDF. | Importante |
| RF-47 | Professor e Coordenador | O sistema deverá responder imediatamente à solicitação de um relatório, informar o estado da sua geração e disponibilizá-lo quando o processamento for concluído. | Importante |
| RF-48 | Professor | O sistema deverá manter o histórico das sessões finalizadas, com seus eventos, alertas, evidências e relatórios, e permitir que o professor consulte o histórico das sessões sob sua responsabilidade. | Essencial |
| RF-49 | Coordenador | O sistema deverá permitir que o coordenador acompanhe, em modo consulta, as sessões em andamento e consulte o histórico, os relatórios e as evidências de todas as sessões, independentemente do professor responsável, sem conduzi-las nem alterar os registros históricos. | Essencial |
| RF-50 | Professor | O sistema deverá permitir que o professor informe, na sessão, uma lista opcional de sites esperados, sinalizando como alerta o acesso a site fora dessa lista. | Desejável |
| RF-51 | Professor | O sistema deverá permitir integrar os registros de consultas de DNS da rede do laboratório, associando-os às sessões e aos computadores correspondentes. | Desejável |
| RF-52 | Professor | Quando o serviço auxiliar de rede estiver instalado, o sistema deverá identificar, durante a sessão, o nome do servidor (SNI) e o IP de destino das conexões de rede do computador, sem inspecionar o conteúdo, e reconhecer os domínios incluídos na blacklist. | Desejável |
| RF-53 | Professor | Quando o serviço auxiliar de rede estiver instalado, o sistema deverá registrar, durante a sessão, os domínios consultados por DNS no computador, com o processo de origem, e reconhecer os domínios incluídos na blacklist. | Desejável |

## 6. Requisitos Não Funcionais

Nos requisitos não funcionais, a coluna **Ator relacionado** indica quem é diretamente afetado pela qualidade esperada. Quando a qualidade afeta mais de um ator, os atores relacionados são indicados conjuntamente.

| ID | Ator relacionado | Requisito | Prioridade |
| --- | --- | --- | --- |
| RNF-01 | Professor, Coordenador e Participante | O sistema deverá proteger as comunicações que transportem dados de autenticação, sessão, monitoramento, evidências ou relatórios. | Essencial |
| RNF-02 | Professor, Coordenador e Participante | O sistema deverá restringir o acesso às sessões, aos seus registros, evidências e relatórios conforme o perfil e as permissões do usuário autenticado. | Essencial |
| RNF-03 | Participante | O sistema deverá limitar a coleta de eventos e evidências ao período autorizado da sessão. | Essencial |
| RNF-04 | Participante | O sistema deverá coletar somente as informações necessárias à blacklist e aos sinais gerais da sessão, sem gravação contínua da tela, com captura de tela apenas em alertas e com registro de sites somente quando corresponderem à blacklist ou, quando houver, à lista de sites esperados. | Essencial |
| RNF-05 | Participante | O cliente ARGOS deverá operar sem comprometer a utilização normal do computador, com consumo médio de até 2% de CPU e 150 MB de memória durante a sessão. | Essencial |
| RNF-06 | Professor, Coordenador e Participante | O sistema deverá tolerar interrupções temporárias de comunicação sem descartar imediatamente eventos ou evidências ainda não sincronizados. | Importante |
| RNF-07 | Professor | O sistema deverá evitar a criação de eventos duplicados quando houver retransmissão de registros pendentes, por meio de identificador único gerado pelo cliente para cada evento. | Importante |
| RNF-08 | Professor | O sistema deverá preservar informações suficientes para ordenar cronologicamente os eventos de uma sessão, por meio do número de sequência e do horário de ocorrência calculado a partir do horário do sistema central, de forma independente do relógio do computador. | Essencial |
| RNF-09 | Professor | O sistema deverá apresentar ao professor alterações relevantes da sessão em tempo compatível com o acompanhamento da avaliação. | Importante |
| RNF-10 | Professor e Coordenador | O sistema deverá manter registros históricos protegidos contra alteração não autorizada e disponíveis para consulta de auditoria conforme as permissões de acesso. | Importante |
| RNF-11 | Participante | O cliente deverá apresentar de forma compreensível seu estado de conexão e participação na sessão, inclusive pelo ícone na área de notificação. | Importante |
| RNF-12 | Professor, Coordenador e Participante | A arquitetura do cliente deverá isolar as chamadas específicas do Windows das regras gerais de sessão, classificação e comunicação. | Desejável |
| RNF-13 | Professor, Coordenador e Participante | As evidências capturadas deverão ser protegidas contra acesso não autorizado durante transmissão, armazenamento e consulta. | Essencial |
| RNF-14 | Participante | O cliente ARGOS não deverá armazenar credenciais de acesso ao armazenamento de objetos nem acessá-lo diretamente; o envio de evidências deverá ocorrer por serviço dedicado de recebimento, mediante autorização limitada à conexão do participante e ao período da sessão, estendida por 10 minutos após o encerramento somente para evidências pendentes. | Essencial |
| RNF-15 | Professor | O sistema deverá preservar a associação entre cada evidência e o evento que motivou sua captura, inclusive após sincronizações ou reprocessamentos. | Essencial |
| RNF-16 | Professor | A geração de relatórios deverá ocorrer sem bloquear as operações interativas essenciais de acompanhamento e gerenciamento das sessões. | Importante |
| RNF-17 | Professor e Coordenador | Arquivos de evidência e relatórios deverão ser armazenados de forma apropriada para objetos binários, mantendo no repositório transacional apenas os metadados e referências necessários à sua localização e controle de acesso. | Importante |
| RNF-18 | Professor, Coordenador e Participante | O cliente ARGOS deverá impedir que usuário sem privilégios de administrador encerre ou suspenda seu processo, leia ou altere sua memória ou nele injete código, e qualquer interrupção do cliente deverá ser sinalizada ao professor. | Essencial |
| RNF-19 | Professor, Coordenador e Participante | O recebimento de eventos pelo sistema central deverá permitir desacoplamento entre a aceitação do evento e seu processamento posterior, de modo a tolerar variações temporárias de volume. | Importante |
| RNF-20 | Participante | O cliente ARGOS deverá enviar eventos de monitoramento ao sistema central por interface autenticada e autorizada, sem depender de acesso direto do cliente aos componentes internos de mensageria. | Essencial |
| RNF-21 | Professor | O sistema deverá verificar a integridade e a continuidade dos eventos recebidos de cada computador, por meio de identificador único, número de sequência e assinatura criptográfica encadeada com chave mantida apenas em memória, sinalizando ao professor indícios de remoção ou alteração de registros, inclusive na fila local do cliente. | Essencial |
| RNF-22 | Professor | O sistema deverá verificar a integridade de cada evidência recebida comparando seu resumo criptográfico (hash) com o informado no evento correspondente, rejeitando ou sinalizando como inconsistente o arquivo divergente. | Essencial |
| RNF-23 | Professor | O sistema deverá informar ao professor o estado de cada evidência associada a um evento (pendente, recebida, inconsistente ou não recebida), considerando não recebida a evidência que não chegar até 10 minutos após o encerramento da sessão. | Importante |
| RNF-24 | Participante | O cliente ARGOS deverá encerrar a coleta ao atingir o horário-limite informado para a sessão, mesmo sem comunicação com o sistema central, e o sistema central deverá recusar eventos com ocorrência posterior ao encerramento da sessão. | Essencial |
| RNF-25 | Professor | As evidências e os relatórios armazenados deverão ser protegidos contra alteração e exclusão durante o período de retenção. | Importante |
| RNF-26 | Participante | O cliente ARGOS deverá respeitar intervalo mínimo de 2 minutos entre capturas de tela para a mesma ocorrência contínua de um item da blacklist. | Importante |
| RNF-27 | Participante | O cliente ARGOS deverá remover do computador os eventos e evidências locais após a confirmação de seu recebimento e o encerramento da sessão. | Importante |
| RNF-28 | Professor, Coordenador e Participante | As evidências de tela deverão abranger todos os monitores do computador e ser enviadas em formato JPEG, com largura máxima de 1920 pixels e tamanho máximo de 2 MB por arquivo. | Importante |
| RNF-29 | Participante | A blacklist da sessão deverá ser entregue ao cliente assinada pelo sistema central e identificada por versão; o cliente deverá rejeitar lista com assinatura inválida e sinalizar a rejeição como alerta. | Essencial |
| RNF-30 | Professor | O sistema deverá suportar sessões com até 50 participantes e até 3 sessões simultâneas. | Importante |
| RNF-31 | Professor, Coordenador e Participante | O cliente ARGOS deverá enviar sinalização periódica de presença a cada 3 a 5 segundos, e o sistema deverá apresentar como desconectado, com alerta, o participante sem sinalização por mais de 15 segundos. | Essencial |
| RNF-32 | Professor | Eventos, evidências e relatórios deverão ser mantidos por 180 dias e removidos automaticamente após esse período. | Importante |
| RNF-33 | Participante | O cliente ARGOS deverá operar sem privilégios de administrador e ser instalado somente por administrador, em diretório protegido contra alteração por usuários comuns. | Essencial |
| RNF-34 | Participante | O serviço auxiliar de rede, quando instalado, deverá ser opcional para o funcionamento do ARGOS, executar como serviço do Windows com privilégios de sistema instalado somente por administrador, coletar apenas durante sessão iniciada, enviar ao cliente somente domínios, IPs e processos por canal local restrito e não gravar o conteúdo dos pacotes. | Desejável |
| RNF-35 | Professor e Coordenador | A geração de relatórios deverá ser executada por um componente independente dos serviços centrais, que consome as solicitações publicadas por eles, pode operar com várias instâncias ao mesmo tempo, não gera o mesmo relatório mais de uma vez e encaminha para tratamento separado as solicitações que falharem repetidamente. | Essencial |
| RNF-36 | Professor e Coordenador | O ganho de desempenho ao aumentar o número de instâncias do componente de relatórios deverá ser comprovado por teste de carga, com tempo de resposta, vazão, taxa de erro, profundidade e tempo de drenagem da fila e consumo de recursos. | Essencial |

> *Os limites quantitativos definidos nesta versão (RNF-05, RNF-26, RNF-30, RNF-31 e RNF-32) deverão ser confirmados nos testes. A latência de atualização da dashboard ainda deverá ser definida quando houver dados suficientes sobre o ambiente operacional.*

## 7. Regras de Negócio

| ID | Regra |
| --- | --- |
| RN-01 | As sessões monitoradas pelo ARGOS são presenciais e realizadas exclusivamente nos computadores dos laboratórios da instituição. |
| RN-02 | O código da sessão somente poderá ser utilizado por participante previamente autenticado via SUAP; o código identifica a sessão, mas não substitui a autenticação institucional nem comprova presença física. |
| RN-03 | A identidade do participante e a identidade do computador são conceitos distintos. |
| RN-04 | O professor é responsável pela conferência presencial dos participantes e dos computadores utilizados. |
| RN-05 | A autenticação via SUAP é obrigatória para professores, coordenadores e participantes antes do acesso às funcionalidades correspondentes aos seus perfis. |
| RN-05A | A conta do Windows é utilizada como informação auxiliar e não substitui a identidade institucional autenticada via SUAP; a divergência entre ambas é sinalizada como alerta. |
| RN-06 | O monitoramento somente poderá ocorrer durante uma sessão autorizada e iniciada. |
| RN-07 | A finalização da sessão, pelo professor ou pelo horário-limite, encerra a autorização de monitoramento daquela sessão. |
| RN-08 | Um evento representa um fato observado e não uma conclusão de fraude. |
| RN-09 | Um alerta representa uma ocorrência para análise do professor e não uma decisão disciplinar. |
| RN-10 | Uma interrupção de conectividade é sinalizada para verificação, mas não deverá, isoladamente, ser interpretada como irregularidade. |
| RN-11 | O professor acessa somente as sessões sob sua responsabilidade; o coordenador acompanha em modo consulta as sessões em andamento e consulta as sessões, relatórios e evidências de todas as sessões, para fins de supervisão e auditoria. |
| RN-12 | A consulta pelo coordenador não altera a responsabilidade do professor responsável pela condução da sessão nem autoriza a modificação dos registros históricos. |
| RN-13 | Todo evento que corresponda a um item da blacklist da sessão é um alerta e aciona a captura de uma evidência de tela; os demais eventos são registros. |
| RN-14 | A evidência de tela associada a um alerta constitui elemento para análise humana e não comprovação automática de fraude. |
| RN-15 | A captura de evidências somente poderá ocorrer durante o período autorizado de uma sessão e conforme a blacklist da sessão. |
| RN-16 | O ARGOS monitora e registra; não bloqueia programas, sites ou ações do participante. |
| RN-17 | Uma lacuna na sequência de eventos, uma assinatura inválida, uma evidência inconsistente ou uma divergência de classificação representa indício de manipulação para análise do professor, e não conclusão de fraude. |
| RN-18 | Uma evidência capturada durante o período autorizado poderá ser recebida até 10 minutos após o encerramento da sessão, desde que o evento correspondente tenha ocorrido antes do encerramento; depois desse prazo, a autorização de envio expira. |
| RN-19 | A blacklist de uma sessão é composta pelo preset escolhido pelo professor e pelos sinais gerais definidos pelo sistema, que estão sempre ativos: janela oculta da captura de tela, acesso remoto, máquina virtual, troca de rede, proxy, monitor adicional, cliente encerrado ou sem sinal de presença por mais de 15 segundos, adulteração do cliente ou da fila local, alteração do relógio, bloqueio ou troca da sessão do Windows, depurador, usuário do Windows diferente do usuário SUAP e conexão simultânea do mesmo participante. |
| RN-20 | Presets de blacklist são compartilhados entre professores e coordenadores; a edição de um preset de outro autor gera uma cópia. |
| RN-21 | O participante que não aceitar o aviso de monitoramento não poderá ingressar na sessão. |
| RN-22 | O ingresso após o início da sessão e a troca de computador dependem de autorização do professor. |
| RN-23 | O papel de coordenador é atribuído a um usuário pelo administrador do sistema no serviço de identidade e acesso do ARGOS; o coordenador mantém todas as funções do professor. |

## 8. Premissas e Restrições

### 8.1 Premissas

- existe um professor presente no laboratório durante a avaliação;

- professores, coordenadores e participantes possuem credenciais institucionais válidas e utilizáveis no SUAP;

- o administrador do sistema define quais usuários possuem o papel de coordenador;

- o serviço de autenticação do SUAP está disponível para validar o acesso ao ARGOS;

- as avaliações ocorrem em computadores dos laboratórios da instituição com Windows 10 ou 11, nos quais o participante entra com sua matrícula e senha do SUAP, sem privilégios de administrador;

- o cliente ARGOS é instalado e mantido por administrador nos computadores do laboratório e configurado para iniciar com o login do Windows;

- os navegadores suportados, Google Chrome e Microsoft Edge, estão instalados nos computadores do laboratório;

- existe comunicação entre o cliente e os serviços centrais do ARGOS durante condições normais de operação;

- o catálogo de itens de blacklist e os presets estão disponíveis antes da avaliação;

- o sistema dispõe de mecanismo de armazenamento de objetos para relatórios e evidências.

### 8.2 Restrições

- a primeira versão do cliente ARGOS oferece suporte apenas ao Windows;

- o cliente ARGOS opera sem privilégios de administrador; o registro de DNS do computador e a identificação das conexões de rede dependem de um serviço auxiliar de rede opcional, instalado por administrador e tratado como desejável (RF-52, RF-53 e RNF-34);

- o cliente ARGOS é executado em computador operado pelo participante, o que impede garantir a integridade absoluta dos dados coletados localmente; o sistema detecta e sinaliza indícios de manipulação, e a decisão permanece com o professor;

- não são cobertos pelo monitoramento: o uso de celular ou de outro dispositivo, cuja fiscalização cabe ao professor presente; sites cujo servidor acessa serviços de IA sem que o site esteja na blacklist; recursos de IA embutidos em sites não incluídos na blacklist; e participante que obtenha credenciais de administrador do computador;

- o sistema deve respeitar os limites de coleta definidos para a avaliação;

- a autenticação no ARGOS depende da disponibilidade do serviço de autenticação do SUAP, e demais integrações institucionais dependem da disponibilidade de sistemas externos;

- evidências e relatórios podem demandar capacidade de armazenamento significativamente superior à dos registros estruturados de eventos.

## 9. Questões em Aberto

Os seguintes itens ainda exigem definição ou refinamento:

1.  sistemas operacionais a suportar além do Windows;

2.  detalhes técnicos da federação de autenticação entre o mecanismo de IAM do ARGOS e o SUAP, incluindo protocolo, claims, expiração e tratamento de indisponibilidade;

3.  composição inicial do catálogo de itens de blacklist, processo de atualização desse catálogo e tratamento de navegadores não suportados (por exemplo, Firefox e Opera);

4.  texto do aviso de monitoramento apresentado ao participante e respectiva base legal;

5.  latência aceitável para atualização da dashboard;

6.  confirmação em teste dos limites de desempenho e capacidade definidos nesta versão;

7.  validação técnica, nos navegadores suportados, da leitura do painel lateral de IA e do custo da leitura da URL;

8.  acesso, junto à equipe de TI, aos registros de DNS da rede do laboratório;

9.  possibilidade de o participante encerrar a própria participação antes do fim da sessão (caso de uso Sair de uma Sessão);

10. integrações institucionais adicionais que serão efetivamente adotadas;

11. viabilidade de instalar o serviço auxiliar de rede e o driver de captura de pacotes nos computadores do laboratório, e tratamento de DNS cifrado (DoH) e de Encrypted Client Hello, que ocultam o domínio.

## 10. Refinamento dos Requisitos

Os requisitos deste documento poderão ser detalhados progressivamente por meio de:

- casos de uso e fluxos alternativos;

- critérios de aceitação específicos;

- requisitos quantitativos;

- cenários de teste;

- decisões arquiteturais;

- histórias de usuário no backlog de desenvolvimento, quando úteis ao processo de implementação.

Histórias de usuário não substituem os requisitos registrados neste documento.

## 11. Referências Metodológicas

- ISO/IEC/IEEE 29148:2018. *Systems and software engineering — Life cycle processes — Requirements engineering*.

- Systems Engineering Body of Knowledge (SEBoK). Conteúdos relacionados a necessidades de stakeholders e definição de requisitos.

- Project Management Institute (PMI). *A Guide to the Project Management Body of Knowledge (PMBOK Guide)*.
