# Eventos e integridade

Regras comuns ao cliente (que gera e assina os eventos), à API (que recebe, confere e reaplica a blacklist) e à dashboard (que mostra). O formato das rotas e dos campos JSON está no OpenAPI do backend; este documento fixa o que precisa ser igual dos dois lados.

Decisões de origem: `PT-PD-01`, `PT-PD-06`, `API-Q-10`, `T16`, `0412-classification` e `0412-HMAC` no [registro de decisões](../decisoes.md).

## Classificação

- Todo evento é registro ou alerta (RF-35, RN-13).
- No JSON das rotas e das filas, o campo `classification` vale `record` para registro e `alert` para alerta, como no esquema `EventClassification` do OpenAPI (`0412-classification`). O banco continua guardando `registro` e `alerta`; a conversão é feita na borda da API.
- A classificação não depende do `type`: é alerta quando o evento bate com a blacklist da sessão. Os sinais gerais (RN-19) são sempre alerta.
- Todo alerta do cliente aciona uma captura de tela (RF-36). O print não é um `type`: vem no evento de alerta que o gerou, com `evidence_id` e `evidence_sha256`.
- A API reaplica a blacklist da versão do evento e sinaliza a divergência de classificação (RF-39).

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

### Eventos gerados pela API

| `type` | Quando | Tarefa |
| --- | --- | --- |
| `participant_disconnected` / `participant_reconnected` | 15 s sem heartbeat; volta | T15, T54 |
| `participant_left` | Saída voluntária confirmada (`PT-PD-05`) | T14 |
| `simultaneous_connection` | O mesmo aluno em dois clientes | T54 |
| `windows_user_mismatch` | Usuário do Windows diferente do usuário do SUAP | T14 |
| `computer_switch_authorized` | Troca de computador aprovada | T54 |
| `hmac_key_reissued` | Chave HMAC entregue de novo | T15 |
| `client_restarted_offline` | Reinício do cliente sem rede, com eventos sem HMAC (`PT-PD-06`) | T20 |
| `event_chain_broken` | Lacuna na sequência ou HMAC inválido | T20 |
| `evidence_inconsistent` | Hash do print diferente do declarado no evento | T23 |

O alerta de print cujo evento não chega (`0312-Q2`) ainda não tem `type` nem prazo; os dois entram nesta tabela na T23.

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

## Chave HMAC

- A chave fica só em memória, no serviço ARGOS do cliente (RNF-21, `PT-PD-06`).
- Cada entrega da chave gera uma chave nova e o evento do servidor `hmac_key_reissued`.
- Depois de reinício do cliente sem rede, os eventos seguem sem HMAC e com a sequência contínua. A API aceita esses eventos e registra `client_restarted_offline` com a quantidade de eventos sem assinatura. Lacuna de sequência continua gerando `event_chain_broken`.

## Recepção

- Idempotência pelo id gerado no cliente e pelo par (conexão, sequência) (RNF-07).
- Evento ocorrido antes do fim e enviado depois é aceito; evento com ocorrência posterior ao encerramento é recusado (RNF-24).
- A ordem segue a sequência e o horário do sistema central (RNF-08).
