# Evidências de tela

Fluxo do print entre o cliente, o Serviço de Evidências (argos-evidence), o MinIO e a API. Os campos da mensagem `api.evidencias.recebidas` estão no contrato de mensageria do backend.

## Captura

- Um alerta do cliente gera uma captura (RF-36), com intervalo mínimo de 2 min entre capturas da mesma ocorrência contínua. Cada nova captura é um novo evento (RNF-26, `PT-PD-07`).
- Nos alertas de processo, a captura sai quando uma janela do item está em foco. O alerta de abertura, o de encerramento e o de um item que nunca tem janela em foco ficam sem print (`CLI-007-P-11`).
- Uma evidência por evento: imagem única com todos os monitores, em JPEG, com largura máxima de 1920 px e até 2 MB (RNF-28). Os computadores do laboratório têm um monitor só (`PT-PD-17`).
- O evento de alerta que tem print leva `evidence_id` e `evidence_sha256`.

## Envio

- O cliente envia ao Serviço de Evidências, nunca ao MinIO, e não recebe credenciais do armazenamento (RNF-14).
- Autorização: token da prova da conexão (JWT ES256), válido até 10 min depois do fim da sessão, só para evidências pendentes (`PT-PD-02`, `API-Q-07`).
- O hash do arquivo vai no header `X-Argos-Sha256` (`0312-Q1`).
- O Serviço de Evidências limita os envios por minuto de cada conexão (`0312-Q2`); o valor é definido na T22.
- Em produção o serviço responde em `/evidence`, e o proxy aceita corpo de pelo menos 3 MB (`INF-I2`, `INF-I3`).

## Verificação do hash

Dois pontos (`PT-PD-04`):

1. O Serviço de Evidências rejeita o arquivo que não bate com o `X-Argos-Sha256` do envio.
2. A API compara o `sha256` gravado com o `evidence_sha256` do evento. Se for diferente, a evidência fica `inconsistent` e a API gera o evento do servidor `evidence_inconsistent`.

O aviso que chega antes do evento é guardado e completado depois (EVD-014). Print cujo evento não chega vira alerta do servidor; prazo e `type` são definidos na T23 (`0312-Q2`).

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
