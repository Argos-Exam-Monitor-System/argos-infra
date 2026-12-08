# Registro de decisões

Este é o registro único das decisões que valem para mais de um repositório do ARGOS. Quando um documento convertido (escopo, requisitos, plano ou estratégia de testes) ainda descrever um item como pendente ou de outro jeito, vale o que está aqui até a próxima revisão daquele documento.

Decisões que só afetam um repositório (por exemplo, a abordagem code-first do backend ou o servidor relativo do Swagger) continuam nos documentos daquele repositório.

## Como ler

Cada decisão mantém o identificador com que nasceu, precedido da origem, para não confundir numerações diferentes (há um D2 no plano de tarefas e outro no planejamento da dashboard, por exemplo).

| Prefixo | Origem |
| --- | --- |
| `PT` | Plano de Testes, seção 15 (itens `PD-xx`) |
| `PL` | Plano de tarefas até 06/12 (decisões `D1` a `D6`) |
| `INF` | Planejamento do argos-infra (decisões `I1` a `I7`) |
| `API` | Spec 006 do backend (perguntas `Q-01` a `Q-12`) e revisão do PR #31 do backend (`R-01` a `R-04`) |
| `BCK`, `CLI` | Planejamentos do backend e do cliente, só as decisões que afetam outros repositórios |
| `0312` | Rodada de decisões de 03/12 com o Murilo (`Q1` a `Q18` e catálogo `C1` a `C8`) |
| `MQ` | Revisão do PR #28 do argos-infra (filas e prefixos do MinIO, `RT-17` a `RT-24`) |
| `0412` | Decisões de 04/12 com o Murilo |
| `0612` | Decisões de 06/12 com o Murilo, registrando o que a T48, a T51 e a T55 já integraram |
| `0812` | Decisões de 08/12 com o Murilo, na revisão do PR #59 do argos-infra (T35-infra) |
| `007` | Spec 007 do backend, revisão 1.1.0 |
| `011` | Spec 011 do backend (T13), propostas aprovadas em 04/12 |
| `013` | Spec 013 do backend (T14), propostas aprovadas em 04/12 |
| `014` | Spec 014 do backend (T15), propostas aprovadas em 05/12 e integradas em 06/12 (PR #42 do backend). Só as que afetam outros repositórios; `Q-01` a `Q-04`, `Q-06`, `Q-13` e `P-02` ficam na spec |
| `015` | Spec 015 do backend (T20), decisões e propostas aprovadas em 05/12 |
| `018` | Spec 018 do backend (T21), decisões e propostas aprovadas em 06/12 |
| `028` | Spec 028 do backend (T54), decisões e propostas aprovadas em 06/12 |
| `022` | Spec 022 do backend (T27), decisões e propostas aprovadas em 06/12. Só as que afetam outros repositórios; as demais ficam na spec |

Para mudar ou acrescentar uma decisão: abra PR no argos-infra alterando este arquivo, com a origem e a data; a revisão do Murilo aprova. Uma decisão substituída fica na tabela com o status "substituída" e a referência da nova.

## Identidade e acesso

| ID | Data | Decisão | Afeta |
| --- | --- | --- | --- |
| `PL-D5` | 30/11 | O Keycloak é federado com o SUAP nesta entrega. Plano B, do planejamento da infra: se o cadastro no SUAP não sair até 04/12, a apresentação usa os usuários de teste do realm e a federação fica configurada esperando o cadastro. | T33, T50 |
| `0312-Q13` | 03/12 | Em produção o realm se chama `argos`. O `argos-dev` existe só no ambiente local. | T02, T33, T34 |
| `PT-PD-14` | 03/12 | O token do client `argos-client` vale 5 h e o SSO fica ocioso por até 5 h. O horário-limite da sessão é de no máximo 4 h depois do início, na criação e na alteração. Se o token vencer e não renovar (inclusive com SUAP ou Keycloak fora), o monitoramento continua, os eventos ficam na fila local e a bandeja pede novo login. | T02, T10, T13, T24 |
| `0612-sso-max` | 06/12 | Nos realms `argos` e `argos-dev`, a sessão SSO dura no máximo 10 h (`ssoSessionMaxLifespan` 36000 s), além das 5 h de ociosidade da `PT-PD-14`. É o limite do login no Keycloak, e não o da avaliação, que continua de no máximo 4 h. Vem da spec 029 do argos-infra (T55, PR #41). | T24, T26, T55 |
| `API-R-01` | 02/12 | Nas rotas de stream, print e PDF, o token vai só no header `Authorization: Bearer`, nunca na URL. A dashboard usa `fetch` (no SSE, `@microsoft/fetch-event-source`) e mostra print e PDF a partir de um blob. | T21, T26, T30 |
| `BCK-B6` / `API-Q-07` | 03/12 | O token da prova é um JWT assinado em ES256, com o `kid` publicado no JWKS (`/.well-known/jwks.json`). Ele vale até 10 min depois do fim da sessão, só para evidências pendentes (`PT-PD-02`). | T15, T22 |
| `014-Q-08` | 05/12 | O token da prova vem em todo heartbeat com monitoramento autorizado, com `exp` no horário-limite vigente mais 10 min; assim acompanha a alteração do horário-limite. Depois do fim, nenhum token novo é entregue, e o último vale até o próprio `exp`. Claims: `iss` `argos-api`, `aud` `argos-evidence`, `jti`, `iat`, `exp`, `session_id`, `participation_id` e `connection_id`. | T15, T22, T23, T24 |
| `014-Q-11` | 05/12 | A chave ES256 da API vem da variável `ARGOS_SIGNING_KEY`: chave privada EC P-256 em PEM PKCS#8, com a chave pública embutida. Fora dos profiles `local` e `test` ela é obrigatória, e a API não sobe sem ela; neles, sem a variável, a API gera uma chave efêmera a cada subida. O `kid` é o thumbprint JWK (RFC 7638) da chave pública, estável enquanto a chave for a mesma. O JWKS publica só a chave vigente; rotação fica fora desta entrega. | T15, T22, T24, T34 |
| `BCK-B5` | 01/12 | O Serviço de Relatórios busca os dados da sessão nas rotas internas da API com uma API key própria e não acessa o banco. Desde a T48 são duas chaves, uma por finalidade (`0612-chaves-internas`). | T48, T51 |
| `0612-chaves-internas` | 06/12 | As rotas internas usam duas API keys no header `X-API-Key`, ambas do Serviço de Relatórios e diferentes entre si: `ARGOS_REPORT_DATA_API_KEY` nos dois `GET .../report-data` (T51) e `ARGOS_REPORT_RESERVATION_API_KEY` nas rotas de `/api/v1/internal/reports/{report_id}/generation-reservation` (T48). Cada chave só vale nas próprias rotas, e o JWT é ignorado nelas. Chave ausente ou errada: `401` com `WWW-Authenticate: ApiKey`. Segredo não configurado (na T51, também quando é igual ao da reserva): `503`. De fora, o Nginx responde `404` em `/api/v1/internal/`. | T34, T48, T51 |
| `007-R-02` | 04/12 | A API só aceita access tokens cujo `azp` seja `argos-dashboard` ou `argos-client`; token de qualquer outro client é recusado. Fora do profile `local`, a variável `KEYCLOAK_ISSUER_URI` é obrigatória e a aplicação não sobe sem ela (spec 007 do backend, revisão 1.1.0, PR #36). | T07, T34, T38, T39 |

## Sessão e participação

| ID | Data | Decisão | Afeta |
| --- | --- | --- | --- |
| `PT-PD-18` | 01/12 e 03/12 | O código de ingresso é único só entre sessões não finalizadas (índice único parcial). Fica guardado como SHA-256 do código normalizado (maiúsculas, sem espaços). O risco de força bruta com uma cópia do banco foi aceito, porque o ingresso depende da aprovação do professor. | T13 |
| `API-Q-12` | 02/12 | O código em texto só aparece na resposta de `POST /sessions` e de `POST /sessions/{id}/code`. Se o professor perder o código, gera outro. | T13, T09 |
| `011-Q-03` | 04/12 | O código de ingresso tem 6 caracteres do alfabeto `ABCDEFGHJKMNPQRSTUVWXYZ23456789`, sem `0`, `O`, `1`, `I` e `L`, sorteados com gerador seguro. Se o código sorteado já estiver em uso numa sessão não finalizada, a API sorteia outro, até 5 vezes; depois responde `503`. A normalização da `PT-PD-18` é feita pela API, então o código digitado em minúsculas ou com espaços é aceito. | T13, T09, T10 |
| `011-Q-04` | 04/12 | Interpretação da `PT-PD-14` para a sessão que ainda não começou: como ela não tem início, o limite de 4 h conta a partir do momento da criação ou da alteração. Na sessão em andamento, conta a partir do início. Assim o horário-limite nunca passa de 4 h depois do início. A alteração do horário-limite vale para sessão criada e em andamento; em sessão finalizada, `409`. Fora do limite, `400` no campo `deadline`. | T13, T09, T17 |
| `011-Q-07` | 04/12 | O encerramento automático roda a cada 10 s e finaliza toda sessão com o horário-limite vencido, inclusive a criada que nunca começou, para liberar o código. O fim gravado é o próprio horário-limite, e não o momento em que a tarefa rodou, porque o cliente para de coletar nesse instante (RNF-24). | T13, T26, T32 |
| `API-Q-05` | 03/12 | Código inexistente ou de sessão finalizada: ingresso negado com `422`, com a mesma mensagem nos dois casos. | T14, T24 |
| `013-Q-14` | 04/12 | O `422` do ingresso (`API-Q-05`) traz a mensagem única "Código de ingresso inválido." como erro de campo (`errors: [{ field: "code", message }]`). O código digitado nunca aparece no log nem na resposta. | T14, T24 |
| `014-Q-05` | 05/12 | Heartbeat (`POST /connections/{id}/heartbeat`): só o participante dono da conexão (`403` para outro). Conexão aberta, ou encerrada e ainda a mais recente da participação (recusa, saída ou fim da sessão): `200` com o estado; é assim que a recusa e o fim chegam ao cliente. Conexão encerrada e substituída por outra da mesma participação (`013-Q-06`): `409`. Refinada por `028-Q-03` em 06/12: a encerrada só recebe o estado quando é a mais recente e não há nenhuma aberta. | T15, T24 |
| `014-Q-07` | 05/12 | A resposta do heartbeat traz sempre `session_status`, `participation_status`, `deadline`, `server_time` e `blacklist_version`. `blacklist`, `proof_token` e `hmac_key` só vêm com monitoramento autorizado: sessão em andamento, participação aprovada e conexão aberta (RN-06, RN-07). A `blacklist` vem só quando a versão do pedido é outra, e a `hmac_key` só com `has_credentials = false`. | T15, T24 |
| `014-Q-14` | 05/12 | Ausência de heartbeat: a API confere a cada 1 s, começando 15 s depois de subir. A conexão fica desconectada quando passam mais de 15 s desde o mais recente entre o último heartbeat, o início da sessão e a aprovação da participação; o alerta sai entre 15 e 16 s. Participação pendente, sessão não iniciada e conexão encerrada não são monitoradas. A participação continua aprovada (RN-10). | T15, T21, T26 |
| `PT-PD-09` | 01/12 | O participante recusado pode pedir ingresso de novo; a mesma participação volta a pendente, e a recusa anterior fica na auditoria. | T14 |
| `PT-PD-05` | 03/12 | O participante pode sair antes do fim. Na bandeja, "Sair da sessão" pede confirmação; o cliente envia os pendentes e chama `POST /participations/{id}/leave`. A API encerra a participação e a conexão sem alerta de desconexão, registra o evento do servidor `participant_left` e avisa a dashboard. O cliente só para de monitorar depois da confirmação; sem rede, continua monitorando. Para voltar, o aluno pede ingresso de novo. | T14, T32, T26 |
| `0312-Q9` | 03/12 | A saída voluntária chega à dashboard no evento SSE `participante` com `kind: left`, e a rota `leave` entra no contrato da API. | T05, T14, T21, T26 |
| `API-Q-04` | 03/12 | Troca de computador: na máquina nova, o aluno faz login e chama `POST /enrollments` com o código; a API encontra a participação existente e cria uma conexão nova aguardando autorização. O professor autoriza em `POST /participations/{id}/connections/{connectionId}/authorize`; a conexão antiga é encerrada e fica o evento do servidor `computer_switch_authorized`. | T54, T24, T26 |
| `013-Q-06` | 04/12 | Resultado de um novo `POST /enrollments` do mesmo participante na mesma sessão, conforme o estado da participação: pendente no mesmo computador repete o pedido e devolve os mesmos ids; pendente em outro computador encerra a conexão anterior e cria outra; recusada ou encerrada volta a pendente na mesma participação (`PT-PD-09`, `PT-PD-05`); aprovada responde `409` até a T54 implementar a troca de computador (`API-Q-04`). Os casos de sucesso respondem `201`. O caso da aprovada foi **substituído** por `028-Q-01` em 06/12. | T14, T24, T54 |
| `028-P-01` | 06/12 | Conexão ativa e conexão aguardando a troca de computador (`API-Q-04`), sem estado novo no DER: numa participação aprovada, a conexão aberta mais antiga é a ativa (a monitorada) e outra aberta aguarda a autorização do professor. Há no máximo duas abertas, porque a aprovação exige uma única, a autorização encerra a ativa e um novo pedido de troca encerra a que aguardava. `status_conexao` continua `online`/`offline`/`encerrada`. | T54, T26 |
| `028-Q-01` | 06/12 | `POST /enrollments` de participação aprovada (substitui o caso da aprovada em `013-Q-06`), sempre `201`: no computador da conexão ativa, devolve a mesma conexão e `approved`, sem nova aprovação (RF-22), não regrava a conexão (só confere a divergência do usuário do Windows, um alerta por conexão) e encerra a conexão que aguardava, se houver; no computador da conexão que aguarda, repete o pedido de troca com os mesmos ids; em outro computador, encerra a que aguardava, se houver, e cria a conexão nova aguardando autorização. A ativa continua monitorada até a autorização. A conexão que aguardava e foi encerrada passa a receber `409` (substituída) no heartbeat e no lote. A resposta `409` de `POST /enrollments` deixa de existir. | T54, T24 |
| `028-Q-02` | 06/12 | No pedido de participação aprovada, `aviso_aceito_em` passa a ser o do pedido mais recente; `ingresso_tardio`, `verificado_por_id` e `verificado_em` não mudam. | T54, T48 |
| `028-P-02` | 06/12 | O cliente da máquina nova vê a conexão que aguarda como `pending`: `EnrollmentResponse.status` e `HeartbeatResponse.participation_status` valem `pending` para ela, e o cliente passa a monitorar quando vier `approved` com credenciais. A listagem da dashboard continua mostrando a participação `approved`. | T54, T24 |
| `028-Q-03` | 06/12 | `POST /participations/{id}/connections/{connectionId}/authorize`, só o professor dono (o coordenador recebe `403`, CT-092): `404` para participação inexistente ou conexão inexistente ou de outra participação; `409` para sessão finalizada, participação não aprovada ou conexão que não aguarda (a ativa ou uma encerrada); `200` com a `Connection` autorizada, inclusive com a sessão ainda não iniciada. Efeitos: a conexão ativa é encerrada, sem `participant_disconnected` nem `participant_left`, e a nova grava `troca_autorizada_por_id`. Depois, o heartbeat e o lote da antiga recebem `409` (substituída), e eventos dela ainda na fila local não entram (`015-Q-01`). Uma conexão encerrada só continua recebendo o estado quando é a mais recente e não há nenhuma aberta (recusa, saída ou fim da sessão), o que refina a `014-Q-05`. | T54, T26 |
| `028-Q-04` | 06/12 | `computer_switch_authorized` é registro, gravado na conexão nova, com `ocorrido_em` no instante da autorização e `data` `{"previous_connection_id"}` ([eventos e integridade](contratos/eventos-e-integridade.md#dados-dos-eventos-da-troca-de-computador)). O professor fica em `troca_autorizada_por_id`. | T54, T26, T48 |
| `028-Q-05` | 06/12 | A conexão que aguarda a troca não é monitorada (RN-06, RN-22), mesmo com a participação aprovada, como exceção à `014-Q-07` e à `014-Q-14`: o heartbeat atualiza a presença e não traz `blacklist`, `proof_token` nem `hmac_key`; ela fica fora da detecção de 15 s (sem `participant_disconnected`/`participant_reconnected`); o lote de eventos dela recebe `403`. | T54, T24 |
| `028-P-03` / `028-Q-06` | 06/12 | Conexão simultânea (RF-34, RN-19, CT-052): só dentro da mesma participação. Uma conexão "dá sinal" quando o último sinal (heartbeat, ou o pedido de ingresso) foi há no máximo 15 s. O alerta `simultaneous_connection` sai quando uma conexão passa a dar sinal com a outra conexão aberta da participação aprovada dando sinal: na criação da conexão que aguarda, ou num heartbeat que chega mais de 15 s depois do sinal anterior. Um alerta por episódio, gravado na conexão que passou a dar sinal, com `data` `{"other_connection_id"}`. Participação pendente não gera alerta (RN-06). Nenhuma ação automática (RN-08). | T54, T21, T26, T48 |
| `028-Q-08` | 06/12 | Saída voluntária com uma conexão aguardando a troca: as duas são encerradas e `participant_left` fica na conexão ativa. | T54, T48 |
| `028-Q-09` | 06/12 | Depois da autorização, a presença da conexão nova conta do último sinal dela; se o cliente novo parou de mandar heartbeat, o `participant_disconnected` sai na detecção seguinte. | T54, T26 |
| `028-Q-10` / `028-Q-11` | 06/12 | No OpenAPI, `Connection` ganha `awaiting_authorization` (booleano, obrigatório; aditivo), para a dashboard saber qual conexão autorizar. A rota `authorize` deixa de ser Proposta. | T54, T26 |
| `028-Q-12` | 06/12 | Para voltar "sem código" depois de reinício (RF-22, CT-031), o cliente guarda `connection_id` e `participation_id` fora da memória e volta a mandar heartbeat na mesma conexão, com `has_credentials = false`. Se não tiver guardado, o pedido com o código no mesmo computador devolve a mesma conexão, também sem nova aprovação (`028-Q-01`). | T54, T24, T32 |
| `013-Q-05` | 04/12 | Para comparar o usuário do Windows com a matrícula do SUAP, a API tira os espaços das pontas, o prefixo de domínio (`LAB\20231234`) e o sufixo de UPN (`20231234@lab.local`) e ignora maiúsculas e minúsculas. Qualquer outra diferença gera o alerta `windows_user_mismatch`. A normalização é feita pela API. | T14, T24 |
| `PT-PD-10` | 03/12 | Cliente sem rede encerra a coleta no último horário-limite que recebeu (RNF-24). A alteração feita pelo professor só chega a ele quando a comunicação volta. | T32, CT-100 |
| `PT-PD-11` | 30/11 | O coordenador acompanha sessões em andamento de outros professores em modo consulta, sem ações de condução. | T28, T30 |
| `PT-PD-08` | 01/12 | Editar um preset não altera as sessões já criadas, que guardam a cópia das regras. Excluir um preset em uso é exclusão lógica e preserva o histórico. | T12, T13, T17 |

## Cliente ARGOS

| ID | Data | Decisão | Afeta |
| --- | --- | --- | --- |
| `PT-PD-06` (arquitetura) | 03/12 | O cliente tem duas partes. O serviço ARGOS roda numa conta virtual de serviço (`NT SERVICE\ArgosAgent`), sem privilégios de administrador e separada da conta do aluno; ele guarda a chave HMAC só em memória, a fila e o envio. A bandeja, o login, o aviso, o código e o agente de tela (print, janelas e navegador) rodam na conta do aluno, com DACL no processo; o encerramento deles gera alerta pelo serviço. A bandeja entrega o token ao serviço por um named pipe local. | T10, T24, T32 |
| `0312-MSI` (substitui `CLI-C4`) | 03/12 | Instalador MSI por máquina (WiX `perMachine`), instalado pelo administrador. O serviço inicia com o Windows e a bandeja abre no login do aluno, que usa o cliente sem administrador. O programa fica em `Program Files` e os dados em `C:\ProgramData\Argos`, com permissão só para a conta do serviço e os administradores. | T32 |
| `CLI-C1` | 01/12 | A interface do cliente (aviso, código e status) é servida pelo servidor local em `127.0.0.1` que recebe o retorno do login, aberta no navegador do sistema, com token aleatório na URL local. | T10 |
| `0312-aviso` | 03/12 | O texto do aviso de monitoramento é provisório nesta entrega e aparece marcado como provisório. O texto definitivo e a base legal continuam pendentes (questão em aberto 4 dos requisitos). | T10, T43 |
| `PT-PD-03` | 30/11 | O título da janela em foco é gravado como registro, inclusive em janelas de navegador; o aviso informa essa coleta. | T11, T10 |
| `PT-PD-12` / `0312-Q4` | 30/11 e 03/12 | Monitor adicional, troca de rede e proxy são sinais gerais (RN-19). Navegador não suportado (Firefox, Opera, inclusive versões portáteis) gera alerta sempre, como sinal geral; deve entrar na lista da RN-19 na próxima revisão dos requisitos. | T18, T31, T12 |
| `PT-PD-17` / `0312-Q6` | 03/12 | Os computadores do laboratório têm um monitor só. A captura mantém a largura máxima de 1920 px (RNF-28); monitor adicional continua sendo sinal geral. | T25, NFR-28 |

## Eventos e integridade

| ID | Data | Decisão | Afeta |
| --- | --- | --- | --- |
| `PT-PD-01` | 01/12 | Alertas gerados pelo sistema central ficam na tabela de eventos, com origem (cliente ou servidor) e classificação (registro ou alerta). Eventos do servidor não têm sequência nem assinatura do cliente. Não há tabela de alertas. | T06, T20 |
| `T16` (forma canônica) | 03/12 | Forma canônica do HMAC encadeado, descrita em [eventos e integridade](contratos/eventos-e-integridade.md#forma-canônica-do-hmac). Desde 04/12 a forma canônica inclui `evidence_id` e `evidence_sha256` no fim da junção (`0412-HMAC`). | T16, T20, T24 |
| `API-Q-10` | 03/12 | Catálogo dos valores de `type` dos eventos, descrito em [eventos e integridade](contratos/eventos-e-integridade.md#catálogo-de-type). A classificação não depende do `type`. | T11, T18, T20, T31 |
| `013-Q-16` | 04/12 | Eventos do servidor da participação: `windows_user_mismatch` é alerta, um por conexão (repetir o pedido na mesma conexão não grava outro), com `dados_evento` `{"windows_user": "<valor recebido>"}`; `participant_left` é registro, com `dados_evento` `{}`. Nenhum dos dois tem sequência nem HMAC (`PT-PD-01`). | T14, T26, T48 |
| `0412-classification` | 04/12 | O campo `classification` dos eventos vai no JSON como `record` ou `alert`, como no OpenAPI. O banco continua guardando `registro` e `alerta`. O HMAC usa o valor do JSON. | T20, T24 |
| `0412-HMAC` | 04/12 | A forma canônica do HMAC termina com `evidence_id` e `evidence_sha256`, depois de `data`, vazios quando o evento não tem print. Assim o hash do print também fica protegido pela cadeia. | T16, T20, T24, T25 |
| `PT-PD-06` (rede) | 03/12 | Cada entrega da chave HMAC gera uma chave nova e o evento do servidor `hmac_key_reissued`. Depois de reinício do cliente sem rede, os eventos seguem sem HMAC, com a sequência contínua; a API aceita e registra `client_restarted_offline` com a quantidade de eventos sem assinatura. Lacuna de sequência continua gerando `event_chain_broken`. | T15, T20, T24, T32 |
| `014-P-01` | 05/12 | A API não grava a chave HMAC: cada entrega é derivada do segredo `ARGOS_HMAC_SECRET` (base64 com pelo menos 32 bytes; obrigatório fora dos profiles `local` e `test`) como HMAC-SHA256(segredo, `argos-hmac-key/v1\n` + `connection_id` + `\n` + id do `hmac_key_reissued` da entrega). A verificação (T20) reconstrói a chave pelos eventos `hmac_key_reissued` da conexão, sem tabela nova no DER. | T15, T20, T34 |
| `014-Q-12` | 05/12 | Toda entrega da chave HMAC, inclusive a primeira depois da aprovação, grava `hmac_key_reissued`: evento do servidor, registro, com `data` `{"from_sequence"}` igual ao `last_sequence` do heartbeat mais 1, a sequência a partir da qual a chave nova vale. A chave nunca vai para log, evento ou resposta de outra rota. | T15, T20, T24 |
| `014-Q-10` | 05/12 | `participant_disconnected` é alerta, com `ocorrido_em` no instante em que os 15 s passaram e `data` `{"last_seen_at"}`; `participant_reconnected` é registro, com `ocorrido_em` no heartbeat da volta e `data` `{}`. O par marca o intervalo da interrupção (`PT-PD-01`, RF-22). Os dois saem sem sequência, HMAC, item e versão da blacklist. | T15, T21, T26, T48 |
| `015-P-01` | 05/12 | Cada entrega da chave HMAC abre uma cadeia nova: o evento cuja `sequence` é o `from_sequence` do `hmac_key_reissued` usa 64 zeros como `hmac_anterior`; os seguintes usam o `hmac` do evento `sequence − 1`. Evento assinado cujo anterior, na mesma chave, chegou sem HMAC não confere e gera `event_chain_broken`. O cliente não precisa guardar HMAC entre reinícios. Detalhes em [eventos e integridade](contratos/eventos-e-integridade.md#cadeia-e-troca-de-chave). | T20, T24 |
| `015-P-02` | 05/12 | O evento do cliente sem HMAC (`PT-PD-06` rede) é gravado com `assinatura` vazia: no banco, o evento do cliente exige só a sequência (migration V4 do backend). No OpenAPI, `hmac` é opcional. | T20, T24 |
| `015-P-03` | 05/12 | Campos de `data` que a API usa para reaplicar a blacklist, por `type`, descritos em [eventos e integridade](contratos/eventos-e-integridade.md#campos-de-data-usados-na-reaplicação). O título da janela não é reaplicado (`PT-PD-03`). | T11, T18, T20, T24, T31 |
| `015-P-04` | 05/12 | Lacuna de sequência vira `event_chain_broken` (`sequence_gap`) quando continua aberta 60 s depois de a API percebê-la, numa tarefa a cada 10 s; um alerta por lacuna, sem repetir. Assim a chegada fora de ordem das retentativas não gera alerta falso (MQ-005). | T20, T21 |
| `015-P-06` | 05/12 | Divergência de classificação (RF-39): o evento guarda a classificação e o item enviados pelo cliente (cobertos pelo HMAC) e `divergencia_classificacao = true` quando a reaplicação discorda. O evento conta como alerta quando `classificacao = alerta` **ou** há divergência; dashboard e relatórios aplicam a mesma regra. Não há `type` de divergência. | T20, T21, T48 |
| `015-P-07` | 05/12 | `eventos` ganha `evidencia_id` e `evidencia_sha256`, opcionais, sempre juntos e só no evento do cliente, para conferir o HMAC depois do consumo e dar à T23 o hash declarado (migration V4 do backend; `der-rev3.dbml` atualizado). | T20, T23, T25 |
| `015-Q-01` / `015-Q-02` | 05/12 | Respostas de `POST /connections/{id}/events`: `202` só depois da confirmação do broker; `400` para `id` ou `sequence` repetidos no lote ou `connection_id` diferente da rota; `401`/`403` sem token, de outro participante ou sem participação aprovada; `404` conexão inexistente; `409` sessão não iniciada ou conexão substituída; `422` para evento fora da janela da sessão, com o erro em `events[i].occurred_at`. A janela vai do início da sessão ao fim da conexão, com tolerância de 5 s; evento ocorrido antes do fim e enviado depois é aceito (RNF-24). | T20, T24 |
| `015-Q-05` | 05/12 | Mesma (conexão, `sequence`) com outro `id`: o evento novo não é gravado e a API grava `event_chain_broken` (`sequence_reused`), porque indica fila local refeita. Mesmo `id` repetido é retransmissão e é ignorado (RNF-07). | T20, T24, T32 |
| `015-Q-07` | 05/12 | `event_chain_broken` e `client_restarted_offline` são alertas, com `data` por motivo descrito em [eventos e integridade](contratos/eventos-e-integridade.md#dados-dos-eventos-de-integridade). `client_restarted_offline` sai um por trecho contínuo de eventos sem HMAC em cada lote. | T20, T21, T48 |
| `015-Q-08` | 05/12 | A reaplicação usa a versão `blacklist_version` do evento; ausente ou inexistente na sessão, usa a vigente. Os sinais gerais (RN-19) são sempre alerta, pelos `type` listados no contrato. | T20, T24 |
| `015-Q-10` | 05/12 | O heartbeat grava o `last_sequence` informado. Se ele vier menor que o anterior, a API grava `event_chain_broken` (`sequence_regressed`) uma vez (CT-097). | T15, T20, T24 |
| `015-Q-11` | 05/12 | Ordem dos eventos: por `sequence` dentro da conexão; entre conexões e para eventos do servidor, horário de recebimento e depois de ocorrência (RNF-08). | T20, T21, T48 |
| `015-Q-14` | 05/12 | `occurred_at` é gravado com a precisão recebida (até microssegundos); o HMAC usa o valor truncado ao segundo, como na forma canônica. Eventos do mesmo segundo ficam ordenados pela sequência. | T16, T20, T24 |

## Blacklist

| ID | Data | Decisão | Afeta |
| --- | --- | --- | --- |
| `API-Q-07` | 03/12 | A blacklist é assinada em ES256 sobre o JSON canônico (RFC 8785) de `{version, items}`, com o `kid` no JWKS. | T15, T24 |
| `014-Q-09` | 05/12 | A assinatura da blacklist é ECDSA P-256 com SHA-256 no formato JWS (RFC 7518, seção 3.4): `R ‖ S`, com 32 bytes cada, em base64url sem `=` (86 caracteres); no Rust, `p256::ecdsa::Signature::from_slice`. O assinado são os bytes UTF-8 do JSON canônico de `{version, items}`, e a resposta devolve `items` exatamente como gravados. A versão é assinada na primeira entrega e de novo se a chave mudar; o `kid` é sempre o da chave vigente. | T15, T24 |
| `PT-PD-13` / `0312-Q3` | 03/12 | Se a assinatura de uma blacklist nova for inválida, o cliente continua usando a última blacklist válida e gera alerta. Se não tiver nenhuma válida, usa só os sinais gerais embutidos nele. | T24 |
| `0312-C1` a `0312-C8` | 03/12 | Composição inicial do catálogo e presets do sistema, em [blacklist](contratos/blacklist.md#catálogo-inicial). | T12 |
| `0412-catalogo` | 04/12 | O catálogo inicial tem só os itens de `0312-C1` a `0312-C7`. Saem GitHub Copilot CLI, Mistral Le Chat, GitHub Copilot (web) e as extensões Claude Code, Codex e Gemini Code Assist do VS Code. As versões web de WhatsApp, Telegram e Discord fazem parte dos itens de comunicação (C4) e ficam no catálogo. | T12 |

## Evidências

| ID | Data | Decisão | Afeta |
| --- | --- | --- | --- |
| `PT-PD-02` | 30/11 | A autorização de envio vale até 10 min depois do encerramento, só para evidências pendentes. | T15, T22, T25 |
| `PT-PD-07` | 01/12 | Uma evidência por evento (imagem única com todos os monitores). A nova captura a cada 2 min gera novo evento. O `sha256` da evidência não é único. | T06, T23, T25 |
| `PT-PD-04` / `0312-Q7` | 03/12 | A verificação de hash fica em dois pontos: o Serviço de Evidências rejeita o arquivo que não bate com o hash do envio; a API marca como inconsistente o que não bate com o hash do evento (`evidence_inconsistent`). | T22, T23 |
| `0312-Q1` | 03/12 | O hash do envio vai no header `X-Argos-Sha256`. | T22, T25 |
| `0312-Q2` | 03/12 | O envio é autorizado pelo token da prova de cada conexão, com limite de envios por minuto por conexão no Serviço de Evidências. A API sinaliza como alerta do servidor o print cujo evento não chega. O aviso que chega antes do evento continua sendo guardado e completado depois (EVD-014); o prazo para considerar o evento ausente e o `type` do alerta entram na T23. | T22, T23 |
| `API-Q-09` | 02/12 | A chave do print no MinIO é `sessoes/{session_id}/{participation_id}/{evidence_id}.jpg`, com o `participation_id` lido das claims do token da prova. | T22, T23 |
| `0312-Q8` | 03/12 | A dashboard mostra a evidência como "atrasada" quando ela está pendente há mais de 2 min. É um estado só de exibição, calculado na dashboard, e não muda o contrato. | T26 |
| `INF-I6` | 01/12 | Object Lock em modo Governance, com retenção de 180 dias, nos buckets `argos-evidence` e `argos-relatorios`. | T08 |
| `MQ-RT-22` | 03/12 | O Serviço de Evidências só grava em `argos-evidence/sessoes/*` e o de Relatórios só em `argos-relatorios/relatorios/*`. Complementada por `0612-bucket-temporario` na finalização da T48. | T08, T22, T48 |
| `0612-bucket-temporario` | 06/12 | Na finalização da T48, o Serviço de Relatórios grava primeiro o PDF em `tmp/*` de um bucket separado, privado e versionado, `argos-relatorios-temporarios` (`MINIO_REPORTS_TEMP_BUCKET`), onde só tem `s3:PutObject` e `s3:GetObjectVersion`. Registra na API a versão temporária, o SHA-256, o tamanho e as páginas, e só então grava o definitivo em `argos-relatorios/relatorios/*`, com criação condicional (`If-None-Match: *`). O bucket temporário não tem regra de expiração; a limpeza das versões, ligada ao estado da reserva, continua pendente (spec 011 do argos-infra, seção 15). | T08, T48 |

## Relatórios

| ID | Data | Decisão | Afeta |
| --- | --- | --- | --- |
| `PL-D1` | 30/11 | O microsserviço da especificação é o Serviço de Relatórios (Spring Boot com JasperReports): consome `api.relatorios.gerar`, gera os PDFs, grava no MinIO, avisa a conclusão por outra fila e escala em várias instâncias. O Serviço de Evidências continua em Rust. | T48, T39 |
| `API-Q-02` | 02/12 | Rota interna e mensagem identificam o participante pelo id da participação (`participation_id`). | T48, T51 |
| `API-Q-03` | 02/12 | `api.relatorios.concluidos` também leva o status `processing`. | T27, T48 |
| `API-R-02` | 02/12 | O status do relatório só anda para frente (`pending` → `processing` → `ready` ou `failed`); mensagem que mandaria para trás é ignorada. A chave de idempotência de `api.relatorios.concluidos` é `report_id` mais `status`. | T27, T48 |
| `0312-Q10` | 03/12 | A T48 segue o contrato de mensageria do backend (campos e status). Tamanho do arquivo e duração da geração ficam só nas métricas do Prometheus, fora da mensagem. | T48, T35 |
| `0612-reservas` | 06/12 | A geração de cada relatório é reservada por `report_id` na tabela `reservas_geracao_relatorio` (V5 do backend), uma linha por relatório. Ela guarda a concessão de 60 s, com token e versão crescente, renovada pelo Serviço de Relatórios e decidida com bloqueio da linha em `relatorios` e o relógio do PostgreSQL; a finalização registrada antes do PUT definitivo (referência temporária, chave definitiva, SHA-256, tamanho e páginas, imutáveis); e a conclusão `ready` ou `failed`, com recibo. Assim, com várias instâncias (`INF-I7`), cada relatório tem uma titular por vez. A T27 continua dona do estado público do pedido. Rotas e respostas na spec `reserva-geracao-relatorio.md` do backend. | T27, T48, T51 |
| `022-Q-01` / `022-Q-02` | 06/12 | `POST /sessions/{id}/reports`, para o professor dono e o coordenador, em qualquer estado da sessão e da participação. `400` para individual sem `participation_id` ou geral com ele; `422` para participação inexistente ou de outra sessão. Cada pedido cria um relatório novo, sem reaproveitar um pendente (pedir de novo depois de `failed` é um pedido novo); quem pede é o usuário autenticado. Resposta `202` com o `Report` em `pending` e `Location: /api/v1/reports/{id}`. | T27, T30 |
| `022-Q-04` / `022-Q-05` | 06/12 | `GET /sessions/{id}/reports` devolve a lista da sessão, do mais novo para o mais antigo; `GET /reports/{id}` devolve um relatório. Mesma regra de acesso do pedido. | T27, T30 |
| `022-Q-06` | 06/12 | Download (`GET /reports/{id}/download`): `409` se o relatório não está `ready`; a API lê o PDF do MinIO e confere o SHA-256 gravado antes de enviar; limite de 50 MB; MinIO fora: `503` com `Retry-After: 10`; objeto ausente ou hash diferente: `500`, sem enviar bytes. | T27, T30 |
| `022-Q-09` | 06/12 | Em cada transição a API grava: `processing` → `processing_started_at`; `ready` → `generated_at`, chave, SHA-256 e páginas; `failed` → `error` (até 500 caracteres; sem `error` na mensagem, "Não foi possível gerar o relatório."). | T27, T48, T30 |

## Mensageria

| ID | Data | Decisão | Afeta |
| --- | --- | --- | --- |
| `INF-I5` | 01/12 | A topologia (filas, DLQs, exchanges e bindings) é carregada pelo `definitions.json` do RabbitMQ. Os serviços não declaram filas; só conferem que existem. | T08 e consumidores |
| `0412-espera` | 04/12 | Antes do `nack`, o consumidor espera 5 s na 1ª falha e 15 s na 2ª, decidindo pelo `x-delivery-count`. Na 3ª falha o broker manda a mensagem para a DLQ (`x-delivery-limit: 2`). Não se republica a mensagem para atrasar a tentativa. | T20, T23, T48 |
| `MQ-RT-17` / `MQ-RT-18` | 03/12 | As quatro filas principais são quorum, com `x-delivery-limit: 2`, o que dá três tentativas no total; na terceira falha o broker manda a mensagem para a DLQ. As DLQs continuam classic. O consumidor lê `x-delivery-count` (ausente vale zero) e sabe que está na última tentativa quando o valor é 2; o Serviço de Relatórios publica `failed` nela. Implementado no PR #28 do argos-infra (T08), integrado em 04/12. | T08, T20, T23, T48 |
| `015-Q-03` | 05/12 | A API publica o lote em `api.eventos.processar` com `mandatory` e espera a confirmação do broker por até 5 s antes do `202`. Sem confirmação, devolvida ou broker fora: `503` com `Retry-After: 10`. Acima de 32 lotes em voo por instância: `429` com `Retry-After: 5`. Sem `202`, o cliente mantém o lote e reenvia. Variáveis `RABBITMQ_HOST`, `RABBITMQ_PORT`, `RABBITMQ_API_USER` e `RABBITMQ_API_PASSWORD`. | T20, T24, T34 |
| `022-P-02` | 06/12 | A conclusão autorizada pela reserva (`0612-reservas`) leva o UUID do recibo no header AMQP `receipt` de `api.relatorios.concluidos`. A API só aplica `ready` com `receipt` igual ao recibo da reserva e chave, SHA-256 e páginas iguais aos da finalização; `failed` com `receipt` confere com o recibo da conclusão `failed`; `failed` sem `receipt` só é aceito se a reserva ainda não começou a finalizar. O resto vai para a DLQ. O header está no `messaging.md` do backend. | T27, T48 |
| `022-P-03` / `022-Q-13` | 06/12 | A API grava o pedido e o evento `RelatorioSolicitado` na mesma transação; depois do commit, um ouvinte publica em `api.relatorios.gerar` com `mandatory`, mensagem persistente, `message_id` igual ao `report_id` e espera da confirmação do broker (5 s). Sem confirmação, a publicação fica incompleta e é reenviada a cada 30 s. Com o broker fora, o pedido responde `202` normalmente e sai quando ele volta (NFR-16). O Serviço de Relatórios pode receber o mesmo `report_id` mais de uma vez. | T27, T48 |
| `022-Q-08` | 06/12 | Consumo de `api.relatorios.concluidos` pela API: concorrência 2, `prefetch` 1, ack manual, esperas da `0412-espera`. Mensagem repetida ou que levaria o estado para trás (`API-R-02`) é confirmada e ignorada; mensagem inválida vai direto para a DLQ. | T27, T48 |

## Dashboard

| ID | Data | Decisão | Afeta |
| --- | --- | --- | --- |
| `PT-PD-15` / `0312-Q11` | 03/12 | Latência aceitável da dashboard: até 2 s (p95) entre o evento aceito pela API e a exibição, com 50 participantes. | T21, T26, LOAD-001 |
| `018-Q-03` / `018-Q-05` | 06/12 | Stream da sessão (`GET /sessions/{id}/stream`), para o professor dono e o coordenador: abre em qualquer estado da sessão e continua aberto depois de `ended`. Ao abrir chega o comentário `: connected` e depois `: keep-alive` a cada 15 s. Cada mensagem tem `event:`, `id:` (UUID aleatório) e `data:` em JSON. Não há reenvio (`Last-Event-ID` é ignorado): ao abrir ou reabrir, a dashboard carrega o estado em `GET /sessions/{id}/participations` e `GET /sessions/{id}/events` e passa a aplicar as mensagens. A API envia depois do commit; cada stream tem uma fila de 1.000 mensagens, e fila cheia ou erro de envio encerram aquele stream. | T21, T26 |
| `018-P-03` | 06/12 | O stream termina no `exp` do access token usado para abri-lo, e a dashboard reabre com o token renovado (no `argos-dev`, a cada 5 min). | T21, T26 |
| `018-Q-01` / `018-Q-02` | 06/12 | Mensagens do stream: `participante` com `kind` `requested` (`status: pending`), `approved`, `rejected` (fora da lista da issue #18), `connected` (só na volta depois de `disconnected`; o primeiro ingresso não gera), `disconnected` (a participação continua `approved`; desconectado é estado da conexão) e `left` (`status: ended`, `0312-Q9`); `evento` para cada registro gravado; `alerta` para cada alerta criado (do cliente, do servidor ou divergência de classificação, `015-P-06`) e para o alerta marcado como analisado, sempre com o `Event` completo; `sessao` com `started` (fora da lista da issue), `deadline_changed`, `code_changed` (sem o código) e `ended`. | T21, T26, T17 |
| `018-P-04` | 06/12 | Troca de computador (T54) no stream: o pedido de troca chega como `participante` com `kind: requested` e `status: approved`, na conexão que aguarda; a autorização chega como `connected`, na conexão nova; a conexão simultânea chega como `alerta`. Essas mensagens entram na primeira tarefa do backend depois da integração da T54. Resolve a pendência do aviso da troca à dashboard, registrada com a T54 (spec 028 do backend). | T21, T54, T26 |
| `018-P-05` | 06/12 | A mensagem `relatorio` fica para a T27, que cria o estado do relatório e decide como ele chega ao stream; o formato continua o da spec 006 do backend. | T27, T26 |
| `018-P-02` / `018-Q-07` | 06/12 | `GET /sessions/{id}/events` entra na T21, para o dono e o coordenador. Filtros: `classification` (`alert` traz os que contam como alerta, inclusive a divergência de classificação; `record`, os demais), `participation_id` (de outra sessão devolve página vazia) e `reviewed` (só alertas: `true` analisados, `false` pendentes). `page` a partir de 0 e `size` de 1 a 200 (padrão 50); fora disso, `400`. Ordem por recebimento, ocorrência, sequência e id (`015-Q-11`). | T21, T26, T28 |
| `018-Q-04` / `018-Q-11` | 06/12 | `POST /events/{id}/reviewed`: só o professor dono (coordenador e outro professor recebem `403`, CT-093) e só para o que conta como alerta, inclusive os do servidor e a divergência de classificação (`015-P-06`); registro sem divergência responde `422` com "O evento não é um alerta.". Grava quem e quando e envia o alerta atualizado pelo stream. Repetir devolve `200` com a marcação original, sem nova mensagem. Vale também com a sessão finalizada. Não há desmarcação. | T21, T26, T52 |
| `018-Q-10` | 06/12 | `evidence` do `Event`: vem do Serviço de Evidências, pela API, quando a evidência existe; enquanto não existe, sai do próprio evento (`evidence_id` e `evidence_sha256` declarados) com `status: pending`; sem print, fica ausente. | T21, T23, T26 |
| `018-Q-12` | 06/12 | A latência da `PT-PD-15` é medida no teste de integração do backend (50 participantes, p95 entre o `202` do lote e a mensagem `alerta`) e no teste manual atrás do Nginx; não há métrica no Prometheus na T21. | T21, T35, T42 |
| `022-Q-10` | 06/12 | Mensagem `relatorio` do stream (`018-P-05`): enviada na criação do pedido (`pending`) e em cada transição aplicada (`processing`, `ready`, `failed`), com o `Report` completo, depois do commit. | T27, T30 |

## Infraestrutura e deploy

| ID | Data | Decisão | Afeta |
| --- | --- | --- | --- |
| `PL-D4` | 30/11 | O deploy fica com a frente de infra. | T34 |
| `INF-I1` | 01/12 | Deploy numa máquina Linux com Docker Compose rodando o sistema inteiro, com pelo menos 4 GB de RAM (de preferência 8). | T34, T50 |
| `INF-I2` | 01/12 | Um domínio só, com caminhos: dashboard em `/`, API em `/api`, Keycloak em `/auth` e Serviço de Evidências em `/evidence`. Um certificado e nenhum CORS em produção. | T34, T33 |
| `INF-I3` | 01/12 | Nginx com certbot. Ajustes obrigatórios: `client_max_body_size` de pelo menos 3 MB em `/evidence`; `proxy_buffering off` e `proxy_read_timeout` longo na rota de SSE; Keycloak com `KC_HTTP_RELATIVE_PATH=/auth`, `KC_HOSTNAME` com a URL pública e `KC_PROXY_HEADERS=xforwarded`. | T34 |
| `INF-I4` | 01/12 | Build das imagens no servidor, com o código de cada repositório fixado na tag ou commit do deploy. | T34 |
| `018-Q-06` | 06/12 | Os streams ficam em memória na instância da API. Vale com uma instância (`INF-I1`); várias instâncias precisariam distribuir as mensagens pelo broker. | T21, T34 |
| `018-Q-13` | 06/12 | A resposta do stream leva `X-Accel-Buffering: no` e `Cache-Control: no-cache`, além do `proxy_buffering off` do Nginx (`INF-I3`). | T21, T34 |
| `INF-I7` | 01/12 | No LOAD-007, o Serviço de Relatórios escala com `docker compose up --scale` no Compose do sistema, sem porta fixa. | T39 |
| `INF-I8` | 05/12 | Organização do Compose, do servidor e do deploy. No repositório: `compose.yaml` é a base comum, sem portas; `compose.override.yaml` é o desenvolvimento, carregado automaticamente pelo `docker compose`; `compose.prod.yaml` é a produção, com `.env.prod.example` de valores fictícios; os realms ficam em `keycloak/realms/` (`argos-dev.json` e `argos.json`). Cada serviço tem o `Dockerfile` na raiz do próprio repositório, e a produção constrói a imagem pela URL do Git na tag indicada no `.env` (por exemplo, `argos-backend.git#${BACKEND_REF:?}`), sem clonar os serviços. No servidor: clone do argos-infra em `/opt/argos/argos-infra`; só o `.env` não vem do Git (`chmod 600`), com segredos, domínio, `COMPOSE_FILE=compose.yaml:compose.prod.yaml` e a tag de cada serviço; os dados ficam em volumes do Docker. Deploy manual com `scripts/deploy.sh <serviço> <tag>`: troca a tag no `.env`, reconstrói e reinicia só aquele serviço, usa trava (`flock`) e registra cada troca; o rollback é o mesmo comando com a tag anterior. O número de instâncias do Serviço de Relatórios fica em `deploy.replicas`, para o deploy não desfazer a escala. Deploy automático (workflow no release, por SSH com chave restrita ao `deploy.sh`) fica para depois da T34; o modelo está na `0612-deploy-release`. | T34, T39, T55 |
| `0612-deploy-release` | 06/12 | Git Flow com a `main` como produção: o trabalho entra no `develop`; publica-se por PR `develop → main` (ou `hotfix/*` a partir da `main`). A release `vX.Y.Z` (SemVer, sem sufixo) é publicada à mão no GitHub, na `main`, com notas automáticas, e dispara o deploy daquele serviço depois da aprovação no environment `production`. O workflow reutilizável do argos-infra entra por SSH com uma chave presa a `scripts/deploy-remoto.sh` (`command=` e `restrict`, sem shell) e confere o sistema publicado. O `develop` não vai para produção; versão calculada pelos commits fica fora (os commits não seguem Conventional Commits). | T56, T47, T34 |
| `022-Q-07` | 06/12 | A API lê os PDFs do MinIO com o AWS SDK v2, só leitura, com o usuário da política `argos-api-read`. Variáveis `MINIO_ENDPOINT`, `MINIO_API_ACCESS_KEY`, `MINIO_API_SECRET_KEY` e `MINIO_REPORTS_BUCKET` (padrão `argos-relatorios`) no serviço `api` do `compose.prod.yaml`. Sem elas, a API sobe e o download responde `503`. | T27, T34 |
| `0812-reserva-https` | 08/12 | Em produção, o Serviço de Relatórios chama a API (reserva da T48 e dados da T51) por `https://${ARGOS_DOMAIN}:8443`, porque o cliente da reserva recusa HTTP fora de loopback. O Nginx abre o listener 8443 só na rede Docker, sem porta publicada no host, com o certificado da T34; o domínio resolve para o Nginx pelo alias na rede interna `report_api`. Esse listener só encaminha `/api/v1/internal/` à API e responde `404` no resto; na entrada pública (443) essas rotas continuam com `404` (`0612-chaves-internas`). | T34, T35, T48, T51 |

## Escopo desta entrega e testes

| ID | Data | Decisão | Afeta |
| --- | --- | --- | --- |
| `PL-fora` | 01/12 | Ficam fora desta entrega os requisitos desejáveis RF-33 (conexões TCP), RF-50 (sites esperados), RF-51 (DNS do laboratório), RF-52 e RF-53 (serviço auxiliar de rede), além da extensão de navegador e da visualização da tela ao vivo. | T45 |
| `0312-Q12` | 03/12 | Critérios de saída confirmados: todos os casos de prioridade Alta com PASS ou defeito formalmente aceito, e pelo menos 90% dos casos de prioridade Média com PASS. | T37, T42 |
| `0312-Q14` | 03/12 | Ficam fora desta entrega: `PT-PD-19` (serviço auxiliar de rede, DNS cifrado e ECH) e as questões em aberto 1, 8, 10 e 11 dos requisitos. | T45 |

## Documentação

| ID | Data | Decisão |
| --- | --- | --- |
| `0312-Q15` | 03/12 | A fonte de verdade universal fica em `argos-infra/docs/project`. O que é só da infraestrutura fica em `argos-infra/docs/infra`, e cada repositório mantém seus documentos internos. Há um único registro de decisões, este, com os IDs de origem. |
| `0312-Q16` | 03/12 | Os originais ficam em markdown no repositório. O Drive guarda só exportações. |
| `0312-Q17` | 03/12 | O `docs/reference` do backend é removido e passa a apontar para `argos-infra/docs/project`. |
| `0312-Q18` | 03/12 | Claude prepara os arquivos da migração; o Murilo revisa e abre o PR. |

## Equipe e prazos

| ID | Data | Decisão |
| --- | --- | --- |
| `PL-D2` | 30/11 | Apresentação em 11/12. Meta interna: tudo pronto em 06/12; de 07 a 10/12, correções. |
| `PL-D3` | 30/11 | O backend sobe para Spring Boot 4.x com Spring Data JPA (T49). A diferença entre o JUnit 6 do Boot 4.x e o JUnit 5 citado na especificação vai num ADR. |
| `PL-D6` | 30/11 | Proposta A: Murilo no cliente e no argos-evidence; Nathan no núcleo da API e na participação; Vitor no backend (stack, persistência, evidências) e na infra; Ayrton na dashboard e no argos-report. Os testes do cliente rodam nas máquinas da equipe, sem o PC do laboratório. |

## Em aberto

| Item | Situação | Onde resolver |
| --- | --- | --- |
| Texto definitivo do aviso de monitoramento e base legal | Questão em aberto 4; o texto provisório está em uso (`0312-aviso`). | T10, T43 |
| Detalhes da federação Keycloak–SUAP (protocolo, claims, expiração) | Questão em aberto 2; depende do cadastro no SUAP. | T33, T50 |
| Confirmação das regras de reconhecimento de 13 itens do catálogo | As regras foram escritas no V3 da T12 (`0412-catalogo`). Faltam conferir, numa instalação real, o nome do executável de 9 itens (Copilot do Windows, LM Studio, GPT4All, Cursor, Windsurf, Aider, Slack, Messenger e Windows Sandbox) e os ids de loja das 4 extensões de navegador (Sider, Monica, Merlin e MaxAI), que entraram no catálogo sem regra e por isso ainda não são reconhecidas. | T12, T24 |
| Arquivo `vetor-hmac.json` | Vetor gerado em [contratos/vetor-hmac.json](contratos/vetor-hmac.json); falta copiá-lo nos três repositórios. | T16 |
| Nomes dos eventos SSE em português (`API-Q-06`), limite de 100 eventos por lote (`API-Q-08`) e formato de `rules` (`API-Q-11`) | Propostas publicadas na spec 006 do backend e em uso; a T21 implementou o stream com esses nomes (spec 018). Falta confirmação formal. | T05, T21 |
| Layout dos relatórios geral e individual | Sem definição. | T48 |
| Saída do participante com pedido pendente | A `PT-PD-05` só cobre quem já participa. Hoje o backend responde `409` ao `leave` de uma participação pendente, e o pedido abandonado fica na Sala de espera até o professor recusar. Falta decidir se o pendente pode sair (encerrando o pedido e a conexão) ou se continua recusado. Apontado na revisão do PR #40 do backend (SPEC-013, P-04). | T14, T17, T24 |
| Recusa da troca de computador | Não há rota para o professor recusar a troca; a conexão que aguarda fica aberta até outro pedido, a saída ou o fim da sessão (spec 028 do backend). Falta decidir se a dashboard precisa recusar. | T54, T26 |
| Contador de sequência do cliente fora da fila local | Se o cliente tirar a próxima `sequence` da própria fila local, apagar o fim da fila e reiniciar sem rede faz a sequência voltar e reaproveitar números nunca enviados; se o primeiro heartbeat depois disso já informar um valor maior, a API não distingue esses eventos de legítimos. O recuo (`015-Q-10`) e o reuso (`015-Q-05`) cobrem os outros casos. Recomendação da spec 015 do backend: guardar o contador fora da fila. | T24, T32 |
