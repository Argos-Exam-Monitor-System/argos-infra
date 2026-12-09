# T08 — Revisão do PR #28 / SPEC-011 v1.1

Data: 03/12/2026 (America/Fortaleza). Branch: `feature/filas-dlq-object-lock`.
Base inspecionada: `efbc9af`. O Git estava limpo. Nenhum commit, push, merge, nova branch,
issue ou PR foi criado. Apenas este repositório foi modificado.

## 1. Diagnóstico e origem

A [issue #11](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/11) e a
[revisão do PR #28](https://github.com/Argos-Exam-Monitor-System/argos-infra/pull/28#pullrequestreview-6173911400)
foram consultadas. AGENTS.md, SPEC-011 completa, Compose, jobs de provisionamento, políticas,
testes T08, referências e contrato de mensageria do backend foram lidos antes da implementação.
A solicitação do usuário autoriza esta revisão da especificação.

Antes: quatro filas Classic com DLQ por rejeição definitiva, sem contagem nativa de retries;
`PutObject` abrangia todo o bucket dos escritores. O init MinIO recusava qualquer política
alterada, inclusive a redução solicitada. Mantidos os nomes, exchanges/bindings, credenciais,
leitura, lock, retenção e lifecycle da implementação anterior.

O contrato `../argos-backend/docs/contracts/messaging.md` define ack manual e três tentativas;
`failed` já possui `report_id`, `status`, `error` e idempotência por `report_id` + `status`.
A chave oficial de evidências está sob `sessoes/`; o subcaminho de relatórios continua Proposta.
Nenhum contrato externo foi alterado.

## 2. Resposta aos comentários

| Pedido | Alteração e evidência |
|---|---|
| Quorum e três tentativas | Quatro principais Quorum; limite 2 validado por AMQP real, contadores 0/1/2, DLQ automática, nenhuma quarta entrega. Comparação com limite 3 produziu quatro entregas. |
| Última tentativa e failed | README/SPEC documentam ack, requeue, header ausente como zero, última tentativa com contador 2 e contrato futuro de Relatórios. Permissões não ampliadas. Consumidor e publicação real de failed continuam fora da T08. |
| Escrita restrita | Resource de PutObject limitado a sessoes/* e relatorios/*; upload simples e multipart positivo/negativo executados com identidades individuais. |
| Instalações antigas | Preflight detecta Classic; importação observada retorna HTTP 204 e preserva Classic. Migração de políticas aceita somente v1.0 conhecida ou política atual, comparando conjuntos sem depender da ordem Action/Resource. Políticas extras/grupos são recusados. |

## 3. Arquivos

Modificados:

- `README.md`, `docs/infra/specs/011-filas-dlq-object-lock-retencao.md`, `docs/infra/specs/README.md`.
- `rabbitmq/definitions.json`, `rabbitmq/provision.sh`.
- `minio/provision.sh`, `minio/policies/evidencias-write.json`, `minio/policies/relatorios-read-write.json`.
- `tests/compose.t08-isolated.yaml`.
- `tests/t08/rabbitmq-amqp-permissions.go`, `tests/t08/rabbitmq-dlq-validate.sh`.
- `tests/t08/minio-validate.sh`, `tests/t08/minio-retention-denial.go`.

Criados:

- `tests/t08/rabbitmq-quorum.go` — cenários AMQP de retries, ack, rejeição, comparação e persistência.
- `tests/t08/rabbitmq-classic-migration.sh` — importação incompatível sobre broker descartável.
- `tests/t08/minio-policy-migration.sh` — atualização conhecida, preservação e permissões extras.
- Este relatório e `tests/t08/evidencias-pr28.txt` — resultados e excertos sem segredos para T42.

## 4. Configuração final RabbitMQ

| Fila principal | Tipo | Limite | DLQ Classic |
|---|---|---|---|
| api.eventos.processar | quorum | 2 | api.eventos.processar.dlq |
| api.evidencias.recebidas | quorum | 2 | api.evidencias.recebidas.dlq |
| api.relatorios.gerar | quorum | 2 | api.relatorios.gerar.dlq |
| api.relatorios.concluidos | quorum | 2 | api.relatorios.concluidos.dlq |

Vhost `/`; oito filas duráveis, não exclusivas, sem auto-delete. Exchanges direct por publicador;
DLX interna `argos.dlx`, com routing key `<fila>.dlq`. Binding de publicação permanece com routing
key igual à principal. Mensagens de teste são persistentes e publicadas com confirms.

## 5. Justificativa do limite

RabbitMQ real: **3.13.7**, confirmado por `rabbitmqctl version`, sem upgrade. O
[código v3.13.7](https://github.com/rabbitmq/rabbitmq-server/blob/v3.13.7/deps/rabbit/src/rabbit_fifo.erl)
compara o contador incrementado com o limite usando `>` no retorno da mensagem.
O teste comparativo confirmou: limite 2 permite entregas 0/1/2; limite 3 permite 0/1/2/3.
Portanto, três tentativas totais exigem **x-delivery-limit = 2** nesta versão.

## 6. Sequência real por fila

`rabbitmq-quorum.go` usa AMQP 0-9-1 com `basic.get(autoAck=false)`, ack/nack/reject manuais e
publisher confirms. Não usa a API Management para demonstrar retries. Cada mensagem percorreu:

| Tentativa | x-delivery-count observado | Ação de falha |
|---|---|---|
| 1 | ausente, interpretado como 0; redelivered=false | nack(requeue=true) |
| 2 | 1; redelivered=true | nack(requeue=true) |
| 3 | 2; redelivered=true | nack(requeue=true) |
| 4 | nenhuma entrega | mensagem recebida na DLQ |

Resultado repetido nas quatro principais. Após o recebimento da DLQ correta, o teste inspeciona
principal e todas as DLQs durante janelas de observação, sem quarta entrega nem roteamento errado.
Também testa ack na primeira, segunda e terceira entrega: nenhuma DLQ; a principal segue
processando mensagens sintéticas posteriores. O contador mede reentregas do broker, inclusive
as provocadas por queda de conexão; não prova três execuções do consumidor de negócio.

## 7. Encaminhamento e garantias

Nas quatro filas, a DLQ correspondente recebeu a mesma mensagem e `x-death` com fila de origem
correta e `reason=delivery_limit`. Rejeição definitiva independente recebeu `reason=rejected`.
O script anterior de quatro DLQs também passou após restart, verificando exchanges/bindings e
contagens exclusivas do destino.

Mantida a estratégia padrão **at-most-once**. Os testes não injetam indisponibilidade da DLX/DLQ
e não demonstram ausência de perdas nesse cenário. Quorum em nó único não oferece HA entre
servidores. A [alternativa em RabbitMQ 3.13](https://www.rabbitmq.com/docs/3.13/quorum-queues#dead-lettering)
exige configuração adicional e avaliação de duplicatas/recursos; não foi adotada nesta revisão.

## 8. Matriz RabbitMQ

| Identidade | Configure | Write (exchange) | Read (filas) |
|---|---|---|---|
| API | `^$` | `^argos\.api$` | eventos.processar, evidencias.recebidas, relatorios.concluidos (todas com prefixo api.) |
| Evidências | `^$` | `^argos\.evidencias$` | `^$` |
| Relatórios | `^$` | `^argos\.relatorios$` | `^api\.relatorios\.gerar$` |

Regex completa de leitura da API:
`^(api\.eventos\.processar|api\.evidencias\.recebidas|api\.relatorios\.concluidos)$`.
Nenhum serviço recebe tags administrativas, configure de recursos nomeados, leitura das DLQs ou
escrita em `argos.dlx`. Administrador separado. Publicações/consumos autorizados passaram;
operações proibidas retornaram AMQP 403. Relatórios publica conclusões em `argos.relatorios`, mas
publicar pedidos em `argos.api` / `api.relatorios.gerar` foi recusado.

## 9. Matriz MinIO

| Identidade | argos-evidence | argos-relatorios |
|---|---|---|
| API | GetBucketLocation, ListBucket; GetObject e GetObjectVersion em /* | Igual |
| Evidências | GetBucketLocation; PutObject apenas sessoes/* | Sem acesso |
| Relatórios | GetBucketLocation, ListBucket; GetObject e GetObjectVersion em /* | GetBucketLocation; PutObject apenas relatorios/* |

Nenhum DeleteObject/DeleteObjectVersion, PutObjectRetention, BypassGovernanceRetention,
administração ou acesso anônimo concedido. ListMultipartUploadParts e AbortMultipartUpload
não são concedidos. O fluxo multipart direto iniciar/enviar/concluir funciona com PutObject.
As operações auxiliares negadas não foram liberadas para facilitar testes.

## 10. Testes por prefixo e segurança

| Identidade/cenário | Resultado |
|---|---|
| Evidências: sessoes/teste/evidencia.png | PASS: upload permitido |
| Evidências: evidencia.png, outros/evidencia.png, sessoes-invalido/evidencia.png | PASS: três recusas |
| Relatórios: leitura de evidência e relatorios/teste.pdf | PASS: leitura/upload permitidos |
| Relatórios: teste.pdf, outros/teste.pdf, relatorios-invalido/teste.pdf | PASS: três recusas |
| Escrita cruzada nos buckets | PASS: recusada para os dois escritores |
| API: leitura de ambos; escrita e exclusão em ambos | PASS: leitura permitida, escrita/exclusão recusadas |
| Escritores: leitura do próprio destino e exclusão | PASS: recusadas |
| Três serviços, dois buckets: alteração de retenção, exclusão de versão com/sem bypass e política de bucket | PASS: AccessDenied por S3 direto |
| Multipart de cada escritor no prefixo | PASS: iniciar, enviar parte e concluir; nova versão com GOVERNANCE 180 dias |
| Multipart na raiz, outros/ e prefixo semelhante | PASS: iniciar/enviar/concluir/listar/abortar recusados; uploads reais preparados com root para evitar falso positivo NoSuchUpload |
| Multipart: listar/abortar dentro do prefixo | PASS: recusados, pois nunca concedidos |
| Acesso anônimo | PASS: buckets e objetos privados |
| Proteção/versionamento | PASS: root sem bypass não exclui versões protegidas; nova escrita cria versão distinta e delete marker não comprova exclusão da versão |
| Migração de políticas | PASS: versão antiga conhecida restringida; etag, versionID e tamanho do objeto antigo preservados |
| Políticas/grupos extras | PASS: política inesperada, associação adicional e grupo causam erro; cenário de teste restaura as políticas aprovadas |
| Idempotência | PASS: init repetido sem duplicar lifecycle; comparação não depende da ordem de conjuntos retornados pelo MinIO |

## 11. Regressão e critérios da revisão

| Critério | Resultado final |
|---|---|
| RV-01 | PASS: runtime Quorum, durabilidade, exclusividade, argumentos, exchanges e bindings |
| RV-02 | PASS: 0/1/2, DLQ correta, delivery_limit e nenhuma quarta entrega nas quatro filas |
| RV-03 | PASS: reject definitivo e sucesso com ack nas tentativas 1/2/3 |
| RV-04 | PASS: 16 operações positivas/negativas AMQP, incluindo proibição de republicar pedidos |
| RV-05 | PASS: comparação limite 3 e persistência de mensagens nas quatro principais e quatro DLQs após restart |
| RV-06 | PASS: Classic mantida pelo import HTTP 204; init recusa antes de criar usuários; mensagem preservada |
| RV-07–08 | PASS: prefixos, leitura anterior e recusas solicitadas |
| RV-09 | PASS: permissões da API, retenção/bypass e administração recusados para três serviços |
| RV-10 | PASS: configuração de lock/versionamento/lifecycle, retenção de objetos simples/multipart e privacidade |
| RV-11 | PASS: migração conhecida, objetos preservados, políticas extras/grupos recusados, init idempotente |
| RV-12 | JSON, Compose, sh -n e diff --check PASS; suítes anteriores adaptadas PASS; quatro serviços healthy após restart. go vet AMQP/S3 PASS. |

Os releases reais de origem dos builds MinIO/mc foram conferidos por
`git -C /src describe --tags --exact-match` nas imagens locais de inspeção dos builders:
`RELEASE.2025-09-06T17-38-46Z` e `RELEASE.2024-10-29T15-34-59Z`. Os binários reportam
`DEVELOPMENT.GOGET` e runtime Go 1.24.6; não atribuir a esse texto um release diferente.
Compose v5.5.1; PostgreSQL 16.6-alpine e Keycloak 26.0.7 preservados. A regressão desses dois
serviços cobre healthchecks e restart; não testa ponta a ponta a aplicação.

## 12. Casos oficiais / evidências individuais T42

| Caso | Evidência de infraestrutura nesta revisão | Status integral |
|---|---|---|
| MQ-009 | PASS parcial: AMQP real comprova três entregas/falhas sintéticas, headers, DLQs, ausência de quarta e progresso após poison message. Ver seção AMQP das evidências. | BLOCKED: consumidor real, falhas de negócio e publicação de failed ainda não implementados/testados. |
| EVD-017 | PASS parcial: ambos os buckets/objetos herdam GOVERNANCE 180d; exclusão de versão e alteração de retenção recusadas; versionamento e lifecycle preservados. Ver MinIO/S3. | BLOCKED: fluxo das aplicações e remoção temporal após retenção não demonstrados. |
| NFR-25 | PASS parcial: proteção de versões de evidência/relatório, operações de exclusão/bypass/retention recusadas para cada serviço. | BLOCKED: integração de todos os fluxos de alteração das aplicações pendente. |
| NFR-32 | PASS parcial: configuração 180d e regras corrente/não corrente/marker verificadas. | BLOCKED: scanner não foi observado removendo objeto elegível; banco pertence à T29. |

A configuração de retenção não comprova expiração temporal. Nenhum dos quatro casos recebe
PASS integral. As fontes integrais locais do Plano são v5.4; v5.5 citado na issue não foi
localizado na infra. O contrato do backend cita v5.6, mas isso não substitui o documento integral.

## 13. Procedimento seguro de atualização

Ver também o [guia de operação](../../docs/infra/operacao.md#atualização-segura-de-filas-classic-existentes).

1. Ambiente novo: init cria Quorum; validar runtime, argumentos, bindings e credenciais.
2. Ambiente descartável: usar projeto/rede/volumes novos e override sem portas. Não excluir os antigos.
3. Ambiente com mensagens: manutenção, pausar aplicações, inventariar ready/unacked/consumidores,
   guardar definições protegidas e plano de recuperação. Export de definitions não inclui mensagens.
4. Drenar com ack ou transferir com confirms, preservando propriedades/IDs e tratando duplicatas.
   Não remover mensagens para zerar contagem. Se não for possível preservar, suspender a migração.
5. Somente após filas vazias, sem unacked/consumidores, obter autorização humana para recriar
   apenas as quatro principais. O init desta revisão não remove filas nem tenta converter tipo.
6. Reaplicar init, verificar Quorum/limite e roteamento, retomar gradualmente. Preservar DLQs e
   demais serviços. Não executar down -v nem remover volumes.
7. MinIO: conferir associações e executar init para restringir políticas conhecidas. Atualização
   não move/exclui objetos. Ajustar novas storage keys para os prefixos; leituras antigas mantidas.

Nenhuma migração destrutiva foi executada no ambiente habitual.

## 14. Pendências, execução reproduzível e limites

[T40-infra #16](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/16) estava aberta em
03/12/2026; a API GitHub informou zero workflows. CI remoto e análise estática remota não foram
executados/aprovados, e nenhum workflow foi criado nesta branch. Restam integração real dos
consumidores/failed, expiração temporal, planos integrais mais recentes, revisão e merge humanos.

Ambientes criados: `argos-t08-pr28-20261203` (quatro serviços) e
`argos-t08-pr28-classic-20261203` (apenas RabbitMQ), cada um com rede/volumes exclusivos e sem
portas publicadas. Os dois projetos foram encerrados com `stop` após os testes, preservando contêineres, redes
e volumes para evidência. Dados exclusivamente sintéticos, credenciais de `.env.example` e senha
fictícia ARGOS_DEV_PASSWORD. Os volumes anteriores não foram montados nem removidos.

Na raiz da infra, os comandos executados equivalem aos abaixo. Escolher outro nome ainda
inexistente para repetir instalação limpa; as imagens locais já estavam construídas. Quando
necessário, construir com os Dockerfiles existentes antes de usar --no-build.

```sh
t08_project=argos-t08-pr28-20261203
export ARGOS_DEV_PASSWORD=ArgosDev-2026 T08_TEST_NETWORK="$t08_project"
t08() {
  docker compose -p "$t08_project" --env-file .env.example \
    -f compose.yaml -f tests/compose.t08-isolated.yaml "$@"
}
t08 config --quiet
t08 up -d --no-build
# Aguardar healthchecks e init Exited(0); não iniciar testes antes.
t08 ps -a
t08 --profile test run --rm rabbitmq-amqp-test
T08_RABBITMQ_PHASE=seed t08 --profile test run --rm rabbitmq-amqp-test
t08 restart postgres rabbitmq minio keycloak
# Aguardar os quatro healthy.
t08 ps -a
T08_RABBITMQ_PHASE=verify t08 --profile test run --rm rabbitmq-amqp-test
t08 run --rm --no-deps rabbitmq-init
# Executar cada teste MinIO até terminar antes do seguinte/restart.
t08 run --rm --no-deps -v "$PWD/tests/t08/minio-policy-migration.sh:/test.sh:ro" --entrypoint /bin/sh minio-init /test.sh
t08 run --rm --no-deps -v "$PWD/tests/t08/minio-validate.sh:/test.sh:ro" --entrypoint /bin/sh minio-init /test.sh
docker run --rm --network "$t08_project" --env-file .env.example \
  -v "$PWD/tests/t08:/tests:ro" --entrypoint /bin/sh golang:1.24.6-alpine3.21 -ec '
    mkdir /tmp/amqpcheck /tmp/s3check
    cd /tmp/amqpcheck
    cp /tests/rabbitmq-amqp-permissions.go main.go
    cp /tests/rabbitmq-quorum.go quorum.go
    go mod init argos-t08-amqp-vet >/dev/null
    go get github.com/rabbitmq/amqp091-go@v1.10.0 >/dev/null
    go vet .
    cd /tmp/s3check
    cp /tests/minio-retention-denial.go main.go
    go mod init argos-t08-s3-vet >/dev/null
    go get github.com/minio/minio-go/v7@v7.0.91 >/dev/null
    go vet .
    go run .'
# A regressão original abaixo deixa uma mensagem sintética em cada DLQ.
t08 run --rm --no-deps -v "$PWD/tests/t08/rabbitmq-dlq-validate.sh:/test.sh:ro" --entrypoint /bin/sh rabbitmq-init /test.sh
t08 stop
```

Para Classic, usar outro projeto vazio antes de rodar qualquer init:

```sh
t08_project=argos-t08-pr28-classic-20261203
export T08_TEST_NETWORK="$t08_project"
t08 up -d --no-build rabbitmq
t08 run --rm --no-deps -v "$PWD/tests/t08/rabbitmq-classic-migration.sh:/test.sh:ro" --entrypoint /bin/sh rabbitmq-init /test.sh
t08 stop rabbitmq
```

Verificações locais adicionais executadas: parse JSON em Python, `sh -n` em todos os scripts,
`git diff --check`, inspeção de Git e saúde Docker. Excertos de saídas positivas/negativas estão
em [evidencias-pr28.txt](evidencias-pr28.txt); logs completos da sessão ficaram em `/tmp/argos-pr28-*.log`.

Durante o desenvolvimento, um teste AMQP bloqueou por registrar múltiplos listeners de confirms;
foi corrigido para um por canal. A limpeza da fila comparativa foi adaptada porque Quorum 3.13
recusa queue.delete com if-unused. A retenção multipart exigiu comparação à precisão de segundos
de Last-Modified, preservando o critério de 180 dias. A comparação de políticas foi normalizada
porque MinIO pode reordenar conjuntos Action/Resource. As suítes afetadas foram repetidas.
Uma rodada de migração de políticas foi interrompida pelo restart do ambiente de teste e não
conta como aprovação; a rodada final foi executada depois dos healthchecks e passou integralmente.

## 15. Sugestão de commit

`fix: ajustar tentativas quorum e restringir prefixos da T08`

## 16. Sugestão de resposta ao revisor

> Apliquei as quatro principais como Quorum, preservando nomes, bindings e permissões.
> No RabbitMQ 3.13.7, validei por AMQP manual que x-delivery-limit=2 produz três tentativas
> totais (header ausente/0, 1, 2), seguidas da DLQ correta com delivery_limit e sem quarta
> entrega; limite 3 produziu quatro entregas. Relatórios continua sem republicar pedidos;
> o contrato de publicação futura de failed está documentado, com confirms e idempotência.
> A escrita MinIO ficou restrita a sessoes/* e relatorios/*, incluindo testes multipart,
> preservando leituras, lock, retenção de 180 dias e lifecycle. Adicionei detecção de Classic
> existente e procedimento seguro de migração; o import sozinho retornava 204 sem converter.
> SPEC-011 v1.1, README e evidências T42 foram atualizados. Integração do consumidor real,
> expiração temporal e CI T40 continuam pendentes, sem declarar PASS integral desses casos.
