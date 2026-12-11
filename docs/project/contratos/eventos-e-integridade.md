# Eventos e integridade

Regras comuns ao cliente (que gera e assina os eventos), à API (que recebe, confere e reaplica a blacklist) e à dashboard (que mostra). O formato das rotas e dos campos JSON está no OpenAPI do backend; este documento fixa o que precisa ser igual dos dois lados.

Decisões de origem: `PT-PD-01`, `PT-PD-06`, `API-Q-10`, `T16`, `0412-classification`, `0412-HMAC`, as `015-*` (spec 015 do backend, T20), as `028-*` (spec 028 do backend, T54), as `CLI-007-*` (spec 007 do argos-client, T11) e as `CLI-009-*` (spec 009 do argos-client, T18 e T31) no [registro de decisões](../decisoes.md).

## Classificação

- Todo evento é registro ou alerta (RF-35, RN-13).
- No JSON das rotas e das filas, o campo `classification` vale `record` para registro e `alert` para alerta, como no esquema `EventClassification` do OpenAPI (`0412-classification`). O banco continua guardando `registro` e `alerta`; a conversão é feita na borda da API.
- A classificação não depende do `type`: é alerta quando o evento bate com a blacklist da sessão. Os sinais gerais (RN-19) são sempre alerta.
- Todo alerta do cliente aciona uma captura de tela (RF-36). O print não é um `type`: vem em um evento de alerta, com `evidence_id` e `evidence_sha256`.
- Nos alertas de processo, a captura sai quando uma janela do item está em foco, em um evento novo do mesmo `type` com `still_active = true`. O alerta de abertura, o de encerramento e o de um item que nunca tem janela em foco ficam sem print (`CLI-007-P-11`).
- No alerta de endereço (`browser_url_changed`) vale a mesma regra: a captura sai quando a janela daquele endereço está em foco, no próprio evento ou em um evento novo com `still_active = true`. Os alertas de depurador, relógio, extensão e monitor adicional pedem a captura no próprio evento. O bloqueio da sessão do Windows fica sem print (`CLI-009-P-02`, `CLI-009-P-04`).
- A API reaplica a blacklist da versão do evento e sinaliza a divergência de classificação (RF-39).

### Reaplicação e divergência

- A API usa a versão `blacklist_version` do evento; ausente ou inexistente na sessão, usa a vigente (`015-Q-08`).
- Sinais gerais, sempre alerta: `window_hidden_from_capture`, `virtual_machine_detected`, `network_changed`, `proxy_changed`, `monitor_connected`, `client_tampering_detected`, `clock_changed`, `windows_session_locked`, `windows_session_switched` e `debugger_attached`.
- Os demais `type` são alerta quando o `data` bate com as regras (`rules`) de algum item da versão, pelos campos da tabela abaixo; `type` fora da tabela é registro.
- O evento guarda a classificação e o item enviados pelo cliente, que o HMAC protege, e `divergencia_classificacao = true` quando a reaplicação discorda. O evento conta como alerta quando `classificacao = alerta` ou há divergência (`015-P-06`). Exemplo: item da blacklist enviado como registro fica `registro` com divergência e conta como alerta (CT-057).

### Campos de `data` usados na reaplicação

`015-P-03`, com a comparação de `urls` alterada pela `CLI-009-D-03`. Campos de texto; ausentes ou vazios não batem com nenhuma regra.

| `type` | Campos de `data` | Regra e comparação |
| --- | --- | --- |
| `process_started`, `process_ended` | `name`, `original_name`, `signer`, `command_line` (e `path`, só informativo) | `process_names` com `name` e `original_names` com `original_name`, iguais sem diferenciar maiúsculas; `signers` igual; `command_line_contains` como trecho de `command_line`, sem diferenciar maiúsculas |
| `browser_url_changed` | `url` | `domains`: host igual ou subdomínio; `urls`: trecho contido em `url`, em qualquer ponto, sem diferenciar maiúsculas; termo vazio não bate |
| `browser_extension_detected`, `vscode_extension_detected` | `extension_id` | `extension_ids`, igual sem diferenciar maiúsculas |
| `window_focus_changed` | `window_title` | Não reaplicada: o título é registro (`PT-PD-03`) |

O cliente não envia `signer` (`CLI-007-D-06`): a assinatura digital do executável não é lida. A regra `signers` continua valendo para um evento que traga o campo.

### Campos de `data` que mudam a leitura do evento

`CLI-007-P-02`, `CLI-007-P-08` e `CLI-007-P-12`. Valem para `process_started`, `process_ended` e `window_hidden_from_capture`; ausentes quando não se aplicam.

| Campo | Significado |
| --- | --- |
| `still_active` | `true` no evento de captura repetida de uma ocorrência que continua. Não é uma nova abertura |
| `already_running` | `true` quando o programa da blacklist já estava aberto no início do monitoramento ou na troca de versão da blacklist |
| `process_count` | Quantidade de processos da instância do programa, quando há mais de um |

`CLI-009-P-01`. Nos eventos de navegador, integridade, extensões e dispositivos, com o mesmo sentido; ausentes quando não se aplicam.

| Campo | `type` | Significado |
| --- | --- | --- |
| `still_active` | `browser_url_changed` | `true` no evento de captura de um endereço da blacklist já informado: quando a janela ganha o foco e, depois, no máximo a cada 2 min enquanto o endereço continua aberto e a janela em foco. Não é uma nova navegação |
| `already_open` | `browser_url_changed` | `true` para a página que já estava aberta no início do monitoramento e para a que passou a bater com a blacklist na troca de versão |
| `already_installed` | `browser_extension_detected`, `vscode_extension_detected` | `true` para a extensão da blacklist que já estava lá no início do monitoramento ou na troca de versão da blacklist |
| `already_connected` | `monitor_connected`, `removable_storage_connected` | `true` quando já havia mais de um monitor, ou a unidade já estava ligada, no início do monitoramento |
| `already_attached` | `debugger_attached` | `true` quando o depurador já estava ligado no início do monitoramento |

## Origem

- Eventos do cliente têm `sequence` e HMAC.
- Eventos gerados pela API ficam na mesma tabela de eventos, com `origem = servidor`, sem sequência e sem HMAC (`PT-PD-01`). Não existe tabela de alertas.

## Catálogo de `type`

Versão de 03/12 (`API-Q-10`). A API valida o `type` contra esta lista; `type` novo entra por PR neste arquivo.

### Eventos do cliente

| `type` | O que detecta | Origem | Tarefa |
| --- | --- | --- | --- |
| `monitoring_started` / `monitoring_stopped` | Início e fim do monitoramento | RF-24 | T10 |
| `process_started` / `process_ended` | Processo aberto ou fechado (nome, caminho, assinatura) | RF-26 | T11 |
| `window_focus_changed` | Troca da janela em foco, com o título | RF-29 | T11 |
| `window_hidden_from_capture` | Janela oculta da captura de tela | RF-29, RN-19 | T11 |
| `browser_url_changed` | URL da aba ativa | RF-27 | T18 |
| `browser_ai_sidebar_opened` | Painel de IA do navegador aberto | RF-28 | T18 |
| `browser_extension_detected` / `vscode_extension_detected` | Extensão encontrada | RF-30 | T31 |
| `monitor_connected` | Monitor adicional | RF-31 | T31 |
| `removable_storage_connected` | Pendrive ou disco externo | RF-31 | T31 |
| `network_changed` / `proxy_changed` | Troca de rede ou de proxy | RF-32 | T31 |
| `virtual_machine_detected` | Cliente rodando em máquina virtual | RN-19 | T18 |
| `debugger_attached` | Depurador no cliente | RF-34 | T18 |
| `clock_changed` | Relógio do sistema alterado | RF-34 | T18 |
| `windows_session_locked` / `windows_session_switched` | Bloqueio ou troca da sessão do Windows | RF-34 | T18 |
| `client_tampering_detected` | Adulteração do cliente ou da fila local | RN-19 | T32 |

Acesso remoto chega como `process_started` com o item da blacklist. Navegador não suportado também chega como `process_started`, classificado como alerta (`PT-PD-12`).

Nesta entrega o cliente não gera `browser_ai_sidebar_opened` (`CLI-009-D-02`), `network_changed`, `proxy_changed`, `windows_session_switched` (`CLI-009-D-06`) nem `virtual_machine_detected` (`CLI-009-P-09`). Os `type` continuam no catálogo e a API continua aceitando-os.

### Dados dos eventos de navegador, integridade, extensões e dispositivos

Spec 009 do argos-client (`CLI-009-P-01`, `CLI-009-P-03`, `CLI-009-P-05` e `CLI-009-P-06`). Os campos marcados com `*` só aparecem quando valem `true`.

| `type` | Classificação | `data` |
| --- | --- | --- |
| `browser_url_changed` | alerta quando bate com a blacklist; senão, registro | `browser` (`chrome` ou `edge`), `url`, `pid` (processo dono da janela), `focused`\* (a janela estava em foco na leitura), `already_open`\*, `still_active`\* |
| `debugger_attached` | alerta | `already_attached`\* |
| `clock_changed` | alerta | Relógio: `kind` = `clock` e `shift_seconds`, inteiro, positivo quando o relógio foi adiantado. Fuso: `kind` = `timezone`, `from` e `to` (identificadores do fuso no Windows), `offset_minutes_from` e `offset_minutes_to` (minutos a leste de Greenwich) |
| `windows_session_locked` | alerta | `{}` |
| `browser_extension_detected` | alerta quando `extension_id` está na blacklist; senão, registro | `browser`, `extension_id`, `name` e `version` (quando o manifesto traz), `source` (`store`, `developer`, `command_line` ou `external`), `already_installed`\* |
| `vscode_extension_detected` | alerta quando `extension_id` está na blacklist; senão, registro | `extension_id` (no formato `editor.nome`), `name` e `version` (quando o manifesto traz), `already_installed`\* |
| `monitor_connected` | alerta | `monitors` (monitores ativos agora), `previous` (na leitura anterior; ausente com `already_connected`), `already_connected`\* |
| `removable_storage_connected` | registro | `drive` (letra, como `E:`), `kind` (`removable` para pendrive e cartão, `external` para disco externo), `bus` (`usb`, `sd` ou `other`), `already_connected`\* |

- O `url` é o endereço da aba ativa de uma janela do Chrome ou do Edge, inclusive janela atrás de outra, minimizada e anônima. Vai inteiro, com os parâmetros, sem usuário e senha, sem o trecho depois de `#` e cortado em 2.048 caracteres; o cliente completa `https://` quando o navegador esconde o protocolo (`CLI-009-P-03`).
- Sai um `browser_url_changed` por janela quando o endereço muda; trocar de aba conta como mudança. Texto digitado na barra de endereço e fechamento da janela não geram evento.
- Cada sinal gera um evento quando a situação aparece, e não a cada leitura enquanto ela dura. O desbloqueio da sessão e a entrada ou saída do horário de verão não geram evento.
- A extensão do navegador que conta é a habilitada; no VS Code, a instalada (`CLI-009-D-04`). Desabilitar ou remover não gera evento; voltar gera.
- Da unidade de armazenamento o cliente lê só a letra, o tipo e a ligação. Rótulo, número de série, tamanho e conteúdo não são lidos.

### Dados do print recusado

Spec 013 do argos-client (`CLI-013-P-04`). Quando o Serviço de Evidências recusa um print em definitivo (`400`, `403`, `409`, `413`, `415` ou `422`), o cliente apaga a imagem e, com o monitoramento autorizado, gera `client_tampering_detected`, alerta como todo sinal geral.

| `type` | `reason` | `data` |
| --- | --- | --- |
| `client_tampering_detected` | `evidence_refused` | `{"reason", "evidence_id", "status"}`: `evidence_id` do evento cujo print foi recusado e `status`, o código HTTP da recusa. A evidência continua `pending` e vira `not_received` depois do prazo |

### Dados do agente de tela parado

Spec 015 do argos-client (`CLI-015-P-08`), entrega 2 da T32. O agente de tela, na conta do aluno, manda um sinal de vida ao serviço ARGOS pelo pipe a cada segundo. Quando o pipe fecha ou passa 3 s sem sinal, sem aviso do Windows de logoff ou desligamento e com o monitoramento autorizado, o serviço gera `client_tampering_detected`, alerta como todo sinal geral, e para o heartbeat (`CLI-015-P-07`). No logoff e no desligamento não há alerta: vale só a desconexão.

| `type` | `reason` | `data` |
| --- | --- | --- |
| `client_tampering_detected` | `screen_agent_stopped` | `{"reason"}`. Sem print: o agente que captura a tela é o que parou |

### Eventos gerados pela API

| `type` | Quando | Tarefa |
| --- | --- | --- |
| `participant_disconnected` / `participant_reconnected` | 15 s sem heartbeat (alerta, `data` `{"last_seen_at"}`); volta (registro, `data` `{}`) (`014-Q-10`) | T15, T54 |
| `participant_left` | Saída voluntária confirmada (`PT-PD-05`) | T14 |
| `participant_removed` | Retirada manual confirmada pelo professor dono (`1112-retirada`): registro, `data` `{"removed_by": "<id interno do professor>"}`, sem sequência/HMAC. Distingue-se de saída voluntária; SSE `participante`, `kind: removed`, estado `ended` | T14, T21, T26 |
| `simultaneous_connection` | O mesmo aluno em dois clientes | T54 |
| `windows_user_mismatch` | Usuário do Windows diferente do usuário do SUAP | T14 |
| `computer_switch_authorized` | Troca de computador aprovada | T54 |
| `hmac_key_reissued` | Chave HMAC entregue, inclusive a primeira vez (registro, `data` `{"from_sequence"}`; `014-Q-12`) | T15 |
| `client_restarted_offline` | Reinício do cliente sem rede, com eventos sem HMAC (`PT-PD-06`) | T20 |
| `event_chain_broken` | Lacuna na sequência ou HMAC inválido | T20 |
| `evidence_inconsistent` | Hash do print diferente do declarado no evento | T23 |
| `evidence_event_missing` | Evento correspondente ausente 10 min após a primeira persistência do aviso, com conexão de origem comprovada (`0812-T23-P01`) | T23 |

Os dois tipos de evidência são alertas do servidor. O `data` de `evidence_inconsistent`
contém `evidence_id` e `event_id` do evento original. O de `evidence_event_missing`
contém `evidence_id`. A detecção define `ocorrido_em`. A rotina de arquivo sem evento
reavalia a cada 30 s, preserva a primeira observação em duplicatas e conserva o alerta
quando o evento original chega depois. A atribuição do aviso legado sem evento permanece
pendente quando a conexão não pode ser comprovada. A origem verificável vem
do `connection_id` autenticado no recibo da T22, validado contra o escopo da
chave (`0812-T23-P02`). O alerta orienta análise humana.

### Dados dos eventos de integridade

`015-Q-07`. Os dois são alerta, com `ocorrido_em` no horário da detecção (no `client_restarted_offline`, o `occurred_at` do primeiro evento do trecho).

| `type` | `reason` | `data` |
| --- | --- | --- |
| `event_chain_broken` | `invalid_hmac` | `{"reason", "sequence", "event_id"}` |
| `event_chain_broken` | `sequence_gap` | `{"reason", "missing_from", "missing_to"}`: falta continuar aberta 60 s depois de percebida (`015-P-04`) |
| `event_chain_broken` | `sequence_reused` | `{"reason", "sequence", "event_id", "rejected_event_id"}`: mesma sequência com outro `id`; o novo não é gravado (`015-Q-05`) |
| `event_chain_broken` | `sequence_regressed` | `{"reason", "previous_last_sequence", "reported_last_sequence"}`: heartbeat com `last_sequence` menor que o anterior (`015-Q-10`) |
| `client_restarted_offline` | — | `{"unsigned_events", "from_sequence", "to_sequence"}`, um por trecho contínuo sem HMAC em cada lote |

### Dados dos eventos da troca de computador

`028-Q-04` e `028-Q-06`. Sem sequência nem HMAC (`PT-PD-01`); `ocorrido_em` no instante da autorização ou da detecção.

| `type` | Classificação | Conexão | `data` |
| --- | --- | --- | --- |
| `computer_switch_authorized` | registro | a nova, autorizada | `{"previous_connection_id"}`: a conexão encerrada pela troca |
| `simultaneous_connection` | alerta | a que passou a dar sinal | `{"other_connection_id"}`: a outra conexão aberta da participação, que já dava sinal |

## Forma canônica do HMAC

Decisão `T16`, de 03/12. Vale igual no Rust (cliente e argos-evidence) e no Java (API).

1. A mensagem é a junção, nesta ordem e separados por `\n`, de: `hmac_anterior`, `id`, `connection_id`, `sequence`, `occurred_at`, `type`, `classification`, `blacklist_item`, `blacklist_version`, `data`, `evidence_id` e `evidence_sha256` (`0412-HMAC`). Terminar pelos campos do print deixa o hash da evidência protegido pela mesma cadeia.
2. Campo ausente entra como texto vazio. `evidence_id` e `evidence_sha256` entram vazios quando o evento não tem print, o que vale para todo registro e para o alerta cuja captura ainda não saiu.
3. `classification` entra com o valor do JSON, `record` ou `alert`, nunca com o valor guardado no banco (`0412-classification`).
4. `occurred_at` em UTC, com `Z` e sem milissegundos.
5. `data` em JSON canônico (RFC 8785; no Rust, crate `serde_jcs`).
6. A `sequence` começa em 1. No primeiro evento, `hmac_anterior` são 64 zeros.
7. HMAC-SHA256 com a chave decodificada do base64; o resultado vai em hexadecimal minúsculo.

O vetor de teste fica em [vetor-hmac.json](vetor-hmac.json): chave, 3 eventos encadeados, a mensagem canônica de cada um e os HMACs esperados. O cliente, o backend e o argos-evidence guardam uma cópia idêntica em `docs/vetor-hmac.json` e rodam o mesmo teste (T16).

## Cadeia e troca de chave

`015-P-01`. Cada entrega da chave abre uma cadeia nova a partir do `from_sequence` do `hmac_key_reissued` (a `last_sequence` informada no heartbeat mais 1):

- O evento com `sequence` igual ao `from_sequence` usa 64 zeros como `hmac_anterior`.
- Os seguintes usam o `hmac` do evento `sequence − 1`.
- Evento assinado cujo anterior, na mesma chave, chegou sem HMAC não confere e gera `event_chain_broken`.
- O cliente não precisa guardar HMAC entre reinícios: depois de reinício, recebe uma chave nova e começa outra cadeia.
- A API confere quando o evento e o anterior estão gravados, então a chegada fora de ordem não gera alerta falso.

## Chave HMAC

- A chave fica só em memória, no serviço ARGOS do cliente (RNF-21, `PT-PD-06`).
- Cada entrega da chave gera uma chave nova e o evento do servidor `hmac_key_reissued`, com `from_sequence` igual ao `last_sequence` do heartbeat mais 1 (`014-Q-12`).
- A API não grava a chave: deriva cada uma do segredo `ARGOS_HMAC_SECRET`, do `connection_id` e do id do `hmac_key_reissued` da entrega, e a verificação reconstrói a chave pelos eventos da conexão (`014-P-01`).
- Depois de reinício do cliente sem rede, os eventos seguem sem HMAC e com a sequência contínua. A API aceita esses eventos e registra `client_restarted_offline` com a quantidade de eventos sem assinatura. Lacuna de sequência continua gerando `event_chain_broken`. O cliente só retoma a coleta sem rede nas condições da `CLI-015-P-04`: mesmo usuário do Windows, monitoramento autorizado no último heartbeat, relógio no máximo 5 s atrás do último `server_time` e antes do último horário-limite recebido.

## Recepção

- Idempotência pelo id gerado no cliente e pelo par (conexão, sequência) (RNF-07).
- Evento ocorrido antes do fim e enviado depois é aceito; evento com ocorrência posterior ao encerramento é recusado (RNF-24).
- A ordem segue a sequência e o horário do sistema central (RNF-08): `sequence` dentro da conexão; entre conexões, horário de recebimento e depois de ocorrência (`015-Q-11`).
- Janela: do início da sessão ao fim da conexão, com tolerância de 5 s; fora dela, `422` com o erro em `events[i].occurred_at` (`015-Q-02`).
- O `202` só sai depois da confirmação do broker; broker fora ou sem confirmação, `503` com `Retry-After: 10`; sobrecarga, `429` com `Retry-After: 5`. Sem `202`, o cliente mantém o lote e reenvia (`015-Q-03`).
- Evento sem `hmac` é gravado com assinatura vazia (`015-P-02`); `occurred_at` é gravado com a precisão recebida e o HMAC usa o valor truncado ao segundo (`015-Q-14`).
