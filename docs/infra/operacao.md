# Operação do RabbitMQ e do MinIO

Use `docker compose ps -a` para conferir os jobs e `docker compose logs --tail=100 rabbitmq-init minio-init` para diagnosticar o provisionamento. Em produção, execute os comandos no projeto e com a configuração descritos no [guia de deploy](deploy.md). Preserve os volumes e mantenha inventário e evidências em local de acesso restrito.

## RabbitMQ

O job `rabbitmq-init` provisiona quatro filas principais Quorum com DLQ e identidades de aplicação. Consulte as [definições](../../rabbitmq/definitions.json), a [SPEC-011](specs/011-filas-dlq-object-lock-retencao.md) e o [contrato de mensagens](https://github.com/Argos-Exam-Monitor-System/argos-backend/blob/develop/docs/contracts/messaging.md) para bindings, permissões e comportamento de entrega. O limite de entrega do broker e o tratamento do consumidor são verificações distintas.

```bash
docker compose exec -T rabbitmq rabbitmqctl list_queues name type durable auto_delete arguments
docker compose exec -T rabbitmq rabbitmqctl list_bindings source_name destination_name routing_key
```

### Atualização segura de filas Classic existentes

O tipo de fila é imutável. Uma importação HTTP bem-sucedida pode manter filas Classic existentes. O init detecta tipos incompatíveis antes de alterar identidades ou importar e confere a topologia após a importação.

1. Em manutenção autorizada, pare os produtores e consumidores de forma coordenada. Inventarie filas, DLQs, consumidores e mensagens prontas e não confirmadas. Proteja o export de definições, que pode incluir hashes e exclui o conteúdo das mensagens.
2. Drene com processamento confirmado ou transfira para destino durável com confirmação do broker, mantendo corpo, propriedades e identificadores. A drenagem precisa preservar a possibilidade de reentrega.
3. Confirme ausência de consumidores e contadores `messages_ready` e `messages_unacknowledged` zerados. A recriação seletiva das quatro filas principais exige aprovação da equipe e preservação de DLQs e exchanges. Interrompa a migração se houver mensagens sem destino seguro.
4. Aplique o job e valide a topologia e o fluxo antes de retomar o tráfego.

```bash
docker compose up -d --build --force-recreate rabbitmq-init
docker compose logs rabbitmq-init
```

[Resultados da migração e testes T08](../../tests/t08/RESULTADOS-PR28.md)

## MinIO

O job `minio-init` configura buckets privados e credenciais específicas por serviço. Os buckets definitivos têm versionamento, Object Lock Governance e regras de lifecycle. O [registro de retenção](../project/lgpd.md#retenção-e-exclusão) explica prazos e limites. Consulte as [políticas](../../minio/policies) e a [SPEC-011](specs/011-filas-dlq-object-lock-retencao.md) para os prefixos e as operações permitidas.

### Atualização segura de bucket existente

Inventarie versões e confira Object Lock, retenção e lifecycle com acesso administrativo. A repetição da criação não protege retroativamente versões antigas. O init preserva buckets existentes e recusa a migração automática de um bucket povoado com lifecycle divergente. Uma migração autorizada precisa preservar objetos e referências. Ao concluir, reaplique o job e confira logs e configuração.

```bash
docker compose up -d --build --force-recreate minio-init
docker compose logs minio-init
```

### Finalização e limpeza de temporários da T48

Relatórios grava em `tmp/<report_id>/<uuid>.pdf` e usa a chave e a versão registradas para retomar uma finalização. Mantenha `MINIO_REPORTS_TEMP_BUCKET` coerente com a API, o worker e as políticas. Trocar o nome exige conferir políticas e referências existentes.

A limpeza automática das versões segue pendente. Preserve as versões ligadas a reservas em curso ou retomáveis. A remoção por chave e versão exige comprovar a finalização definitiva ou que o objeto está órfão e já não pode ser referenciado por uma tentativa. A expiração da concessão permite retomar a finalização. O provisionamento recusa regras de expiração de versões no bucket temporário. Para um multipart incompleto, o operador autorizado precisa confirmar o abandono da tentativa antes de abortar o upload identificado.

[Validação das políticas e da finalização T48](../../tests/t08/RESULTADOS-T48-MINIO.md)
