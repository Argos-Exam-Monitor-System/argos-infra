# Contratos entre os componentes

Cada contrato tem um lugar só. Os que nascem do código ficam no repositório que os implementa; o que precisa ser igual em mais de um repositório fica aqui.

| Contrato | Onde fica | Quem implementa |
| --- | --- | --- |
| API HTTP (rotas, campos, erros) | `argos-backend/docs/openapi/openapi.json`, gerado do código (spec 006 do backend) | API; consumido por cliente, dashboard e Serviço de Relatórios |
| SSE da dashboard | Spec 006 do backend, seção 7.10, e spec 018 (T21), seções 7.2 a 7.4; decisões `018` no [registro](../decisoes.md#dashboard) | API e dashboard |
| Filas (`api.eventos.processar`, `api.evidencias.recebidas`, `api.relatorios.gerar`, `api.relatorios.concluidos`) | `argos-backend/docs/contracts/messaging.md` | API, Serviço de Evidências e Serviço de Relatórios |
| Topologia das filas e buckets | `rabbitmq/definitions.json` e `minio/` deste repositório (T08) | Infra |
| Realm, papéis e clients | `keycloak/realms/argos-dev.json` deste repositório e [identidade](identidade.md) | Infra |
| Eventos, catálogo de `type` e HMAC | [eventos e integridade](eventos-e-integridade.md) | Cliente, API e argos-evidence |
| Blacklist, catálogo e presets | [blacklist](blacklist.md) | API e cliente |
| Evidências de tela | [evidências](evidencias.md) | Cliente, argos-evidence e API |

Mudança em contrato que afeta outro repositório: abra o PR no repositório dono e avise quem consome. Se a mudança vier de uma decisão nova, registre-a também no [registro de decisões](../decisoes.md).

## Regras comuns das filas

Resumo do contrato de mensageria e das decisões `INF-I5`, `MQ-RT-17`, `MQ-RT-18` e `0412-espera`:

- Filas duráveis, mensagens persistentes, publicação com confirmação do broker e ack manual depois de persistir.
- A topologia vem do `definitions.json`; os serviços não declaram filas.
- Três tentativas por mensagem. As filas principais são quorum com `x-delivery-limit: 2`; na terceira falha o broker manda para `<fila>.dlq`.
- O consumidor lê `x-delivery-count` para saber se está na última tentativa (valor 2). Na última, o Serviço de Relatórios publica `failed`.
- Antes do `nack`, o consumidor espera 5 s na 1ª falha e 15 s na 2ª, decidindo pelo `x-delivery-count` (`0412-espera`). A mensagem nunca é republicada para atrasar a tentativa; quem atrasa é o consumidor, antes de devolver a mensagem ao broker.
- Consumo idempotente pela chave de cada fila: `id` do evento e (`connection_id`, `sequence`); `evidence_id`; `report_id`; `report_id` mais `status`.
- JSON em snake_case, ids UUID e datas ISO-8601 em UTC.
