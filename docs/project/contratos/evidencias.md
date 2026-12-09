# Evidências de tela

Fluxo do print entre o cliente, o Serviço de Evidências (argos-evidence), o MinIO e a API. Os campos da mensagem `api.evidencias.recebidas` estão no contrato de mensageria do backend.

## Captura

- Um alerta do cliente gera uma captura (RF-36), com intervalo mínimo de 2 min entre capturas da mesma ocorrência contínua. Cada nova captura é um novo evento (RNF-26, `PT-PD-07`).
- Nos alertas de processo, a captura sai quando uma janela do item está em foco. O alerta de abertura, o de encerramento e o de um item que nunca tem janela em foco ficam sem print (`CLI-007-P-11`).
- No alerta de endereço do navegador vale a mesma regra, com a janela daquele endereço em foco. Os alertas de depurador, relógio, extensão e monitor adicional pedem a captura no próprio evento, uma vez. O bloqueio da sessão do Windows fica sem print (`CLI-009-P-02`, `CLI-009-P-04`).
- Uma evidência por evento: imagem única com todos os monitores, em JPEG, com largura máxima de 1920 px e até 2 MB (RNF-28). Os computadores do laboratório têm um monitor só (`PT-PD-17`).
- O evento de alerta que tem print leva `evidence_id` e `evidence_sha256`.
- Vários alertas na mesma varredura dividem uma captura só, cada um com o seu `evidence_id` (`CLI-013-P-08`). O JPEG começa com qualidade 80% e desce até 40% para caber nos 2 MB; se não couber, o alerta segue sem print.

## Envio

- O cliente envia ao Serviço de Evidências, nunca ao MinIO, e não recebe credenciais do armazenamento (RNF-14).
- Autorização: token da prova da conexão (JWT ES256), válido até 10 min depois do fim da sessão, só para evidências pendentes (`PT-PD-02`, `API-Q-07`).
- O hash do arquivo vai no header `X-Argos-Sha256` (`0312-Q1`).
- O Serviço de Evidências limita os envios por minuto de cada conexão (`0312-Q2`); o valor é definido na T22.
- Em produção o serviço responde em `/evidence`, e o proxy aceita corpo de pelo menos 3 MB (`INF-I2`, `INF-I3`). O cliente usa `/evidence/` na mesma origem da API (`CLI-013-P-06`).
- O print sai só depois de a API aceitar o evento (`202`) (`CLI-013-P-07`).
- Respostas do serviço ao cliente (`CLI-013-P-03`, `CLI-013-P-04`, `CLI-013-P-10`):

| Resposta | O cliente |
| --- | --- |
| `201`, ou `200` no reenvio do mesmo print | Apaga a imagem da fila |
| `401` | Espera o token do próximo heartbeat |
| `400`, `403`, `409`, `413`, `415`, `422` | Recusa definitiva: apaga a imagem e, com o monitoramento autorizado, gera `client_tampering_detected` com `reason` `evidence_refused` |
| `429`, `503`, outro `5xx` ou sem rede | Tenta de novo com espera crescente, respeitando `Retry-After` |

- Quando o token da prova vence (horário-limite + 10 min, `014-Q-08`), o cliente apaga as imagens que não saíram e a API as marca `not_received`.

## Verificação do hash

Dois pontos (`PT-PD-04`):

1. O Serviço de Evidências rejeita o arquivo que não bate com o `X-Argos-Sha256` do envio.
2. A API compara o `sha256` gravado com o `evidence_sha256` do evento. Se for diferente, a evidência fica `inconsistent` e a API gera o evento do servidor `evidence_inconsistent`.

O aviso que chega antes do evento é guardado e completado depois (EVD-014). Após 10 min da primeira persistência do aviso pela API, um print cujo evento continua ausente gera o alerta de servidor `evidence_event_missing` quando a conexão de origem é comprovável. A rotina verifica a cada 30 s e conserva o alerta se houver reconciliação posterior (`0312-Q2`, `0812-T23-P01`).

## Aviso de recebimento

A T22 publica `evidence_id`, `storage_key`, `sha256`, `size_bytes`,
`received_at` e `connection_id` em `api.evidencias.recebidas`.
O `connection_id` vem da claim assinada do token da prova e da coluna já
persistida no journal da T22, inclusive ao republicar um aviso pendente
(`0812-T23-P02`). A API valida a conexão contra a sessão e a participação da
chave e contra o evento original, se ele já existir.

Os cinco campos anteriores continuam aceitos para reconciliar um aviso legado
com o evento original inequívoco. A API pode acrescentar uma origem comprovada
a um aviso existente com os mesmos cinco campos, preservando o primeiro
recebimento e a origem já validada. A pendência sem origem verificável conserva
o diagnóstico e pode ser conciliada se o evento chegar.

## Armazenamento

- Bucket `argos-evidence`, chave `sessoes/{session_id}/{participation_id}/{evidence_id}.jpg`, com `session_id` e `participation_id` lidos das claims do token da prova (`API-Q-09`).
- O Serviço de Evidências só grava dentro de `sessoes/` (`MQ-RT-22`).
- Object Lock em Governance com retenção de 180 dias (`INF-I6`, RNF-25, RNF-32).
- A dashboard recebe o print pela API (`GET /evidence/{id}/content`) com o token no header e o mostra a partir de um blob (`API-R-01`). O MinIO não é exposto no proxy.

## Estados

| Estado | Quando |
| --- | --- |
| `pending` | Evento com print declarado, arquivo ainda não recebido |
| `received` | Arquivo recebido com hash igual ao do evento |
| `received_late` | Recebido no prazo extra de 10 min depois do encerramento (RN-18) |
| `inconsistent` | Hash diferente do declarado no evento |
| `not_received` | Não chegou até 10 min depois do encerramento (RNF-23) |

Na dashboard, uma evidência `pending` há mais de 2 min aparece como "atrasada". É só exibição, calculada na dashboard (`0312-Q8`).
