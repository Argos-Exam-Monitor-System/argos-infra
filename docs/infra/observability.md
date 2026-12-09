# Observabilidade do ARGOS

Prometheus (`prom/prometheus:v3.5.5`) e Grafana (`grafana/grafana:12.4.16`) iniciam
com `docker compose up -d --build` no desenvolvimento e com a composição oficial
em produção. O ciclo de vida das aplicações monitoradas é independente dos coletores.

| Job | Host no desenvolvimento | Destino na rede de produção | Acesso |
| --- | --- | --- | --- |
| `api` | `127.0.0.1:8080` | `api:8080` | `/actuator/prometheus`, com `X-API-Key` a partir do segredo `ARGOS_METRICS_API_KEY`. |
| `evidence` | `127.0.0.1:8082` | `evidence:8082` | `/metrics`, HTTP privado. Prontidão em `/health`. |
| `reports` | `127.0.0.1:8083` | Cada endereço A de `report:8080` | `/actuator/prometheus`, HTTP privado. Descoberta a cada 15 s, uma série por réplica. |
| `rabbitmq` | `127.0.0.1:15692` | `rabbitmq:15692` | `/metrics/detailed`, famílias `queue_coarse_metrics` e `queue_consumer_count`, vhost `/`. |

| Série | Tipo, unidade e significado |
| --- | --- |
| `up` | Gauge por `job` e `instance`. Valor 0 significa falha de scrape. Alvo ausente é informado pelo painel. |
| `http_server_requests_seconds_count`, `_sum` | Contagem e segundos totais da API, com labels nativos como `method`, `status` e rota normalizada `uri`. A média usa a divisão das taxas de soma e contagem. |
| `argos_events_accepted_total`, `argos_alerts_generated_total`, `argos_batches_rejected_total` | Counters da T35-backend sem labels de negócio. |
| `resilience4j_circuitbreaker_state`, `resilience4j_retry_calls_total` | Gauge de estado por `name` e `state` e contador de retries por `name` e `kind`. |
| `argos_reports_generated_total` | Counter por `type=general\|individual`. Registra a primeira finalização `ready` autorizada no fluxo do worker. Reentrega com recibo concluído só republica o estado. |
| `argos_reports_stored_total` | Counter por tipo de operações de armazenamento. Pode divergir do total de finalizações. |
| `argos_reports_processing_failures_total` | Counter por tipo de falhas de renderização no fluxo com reserva. Falhas de transporte e de inicialização têm diagnóstico nos logs. |
| `argos_reports_generation_seconds_{bucket,count,sum,max}` | Histograma por tipo e `outcome=success\|failure`. Tempo monotônico da consulta de dados até o PDF em memória. A observação bem-sucedida só é registrada após autorização da finalização. Uma retomada que já tem PDF não gera duração nova. |
| `argos_reports_pdf_size_bytes_{bucket,count,sum,max}` | Histograma por tipo. Bytes do PDF definitivo validado, registrados na primeira finalização do worker. |
| `argos_evidence_http_requests_total{status_class}`, `argos_evidence_http_duration_seconds_total` | Contagem HTTP por classe e duração acumulada em segundos. Incluem as sondas de saúde e coleta. |
| `argos_evidence_recovered_notifications_total`, `argos_evidence_receipts{state}` | Notificações recuperadas e recebimentos por estado. Investigue `uncertain` e `collision` pelo procedimento da T22. |
| `rabbitmq_detailed_queue_messages`, `rabbitmq_detailed_queue_messages_ready`, `rabbitmq_detailed_queue_messages_unacked`, `rabbitmq_detailed_queue_consumers` | Gauges por `vhost` e `queue`. Inclui as quatro filas principais e as quatro DLQs no vhost `/`. |

A autorização `ready` confirma a finalização do artefato na T48. O estado público atualizado pela T27 é uma etapa posterior. O contador do worker é operacional, por JVM. Uma queda entre a confirmação persistida e a observação do worker ou a perda da resposta pode deixar a série abaixo do total de negócio. O fluxo idempotente evita contar novamente um recibo retornado em `concluded`. O payload RabbitMQ permanece inalterado. Pela leitura literal da decisão **0312-Q10**, bytes e duração de Relatórios ficam disponíveis no Prometheus. O dashboard provisionado omite estes painéis.

Os buckets iniciais de duração são 0,1, 0,25, 0,5, 1, 2, 5, 10, 30 e 60 segundos. Os de tamanho são 32 KiB, 128 KiB, 512 KiB, 2 MiB, 8 MiB e 32 MiB. Ambas as famílias incluem `+Inf`.

## Desenvolvimento

O Compose carrega `compose.override.yaml` e o `.env` habitual. No Linux, Prometheus e
Grafana usam a rede do host com bind explícito em `127.0.0.1`. Assim, os serviços
Java e Rust continuam em loopback e o RabbitMQ publica sua porta de métricas
também em loopback. `host-gateway` em uma bridge Docker apontaria para um endereço
da interface Docker e não alcançaria os processos vinculados a `127.0.0.1`.

Acesse `http://localhost:9090/targets` e `http://localhost:3000/d/argos-overview`.
`PROMETHEUS_PORT` e `GRAFANA_PORT` podem ser definidos no `.env` em caso de conflito.
Para outros destinos, altere [prometheus.host.yml](../../observability/prometheus/prometheus.host.yml).
Em Docker Desktop 4.34+, a rede do host requer ativação em **Settings → Resources →
Network → Enable host networking**. Confira os binds em loopback antes de usar em
uma máquina compartilhada. [Suporte da rede do host do Docker](https://docs.docker.com/engine/network/drivers/host/)

## Produção

O servidor usa `COMPOSE_FILE=compose.yaml:compose.prod.yaml`, `COMPOSE_PROJECT_NAME=argos`
e o domínio `argos.murlok.dev` documentado pela T34. O template do Nginx e a URL do
Grafana interpolam `ARGOS_DOMAIN`. A subrota `/grafana/` reaproveita o DNS e o
certificado TLS da T34. A regra encaminha o prefixo e o upgrade WebSocket. O Grafana
usa URL canônica HTTPS, cookie seguro, login próprio e contas provisionadas
individualmente por administrador. Cadastro, acesso anônimo e compartilhamento
público de painéis ficam desabilitados. A integração com um cliente no Keycloak
exigiria configuração de identidade e grupos. O login próprio permite operar
durante uma indisponibilidade do Keycloak ou do SUAP.

O Prometheus fica interno em `http://prometheus:9090`, o mesmo endereço usado pelo
datasource do Grafana. Para ler alvos a partir do servidor:

```bash
cd /opt/argos/argos-infra
docker compose exec -T prometheus wget -qO- http://127.0.0.1:9090/api/v1/targets
```

Para consultar a interface, o operador autorizado obtém o IP da rede `argos`
no servidor e usa a conta SSH administrativa que permite encaminhamento.

```bash
docker inspect --format '{{(index .NetworkSettings.Networks "argos").IPAddress}}' "$(docker compose ps -q prometheus)"
# Na máquina do operador, substitua IP_INTERNO e HOST_SSH pelos valores autorizados.
ssh -NT -L 127.0.0.1:9090:IP_INTERNO:9090 argos@HOST_SSH
```

Abra `http://127.0.0.1:9090/targets` com o túnel ativo. O IP pode mudar após
recriar o contêiner. A chave automatizada da T56 usa comando SSH restrito.
`https://argos.murlok.dev/prometheus/` responde 404. [Operação e rollback](deploy.md#atualizar-a-observabilidade-de-produção)

O perfil `relatorios` mantém `https://${ARGOS_DOMAIN}:8443` para o serviço consultar a
API de reserva e T51 por TLS interno. O certificado da T34 e as rotas `/api/v1/internal/`
são os mesmos da configuração da T48.

## Consultas e diagnóstico

1. Em **Status → Targets** do Prometheus, confira os quatro jobs, a última coleta e o
   erro associado. Uma resposta 403 da API pede conferência da chave no mesmo `.env`
   usado pelos dois serviços. Um timeout local pede conferência do listener e da rede
   do host. Na produção, confira o perfil e a resolução de DNS do alvo.
2. Abra **Explore** no Grafana e selecione **Prometheus** (`argos-prometheus`). Teste
   `up` e então a métrica esperada. `up` representa sucesso do scrape. Para verificar
   as dependências do serviço, use seu endpoint de saúde internamente.
3. **UP** vale 1. **DOWN** vale 0 para um alvo configurado cujo scrape falhou.
   **Alvo ausente** aparece em cinza quando o Prometheus não tem série para o
   job, por exemplo quando o DNS de Relatórios não devolve nenhuma réplica.
   **Sem dados** aparece em consultas sem série ou sem amostras suficientes.
   Um **zero** numérico em um contador ou gauge representa o valor medido.
   Proporção de erros igual a zero exige tráfego medido na janela. Sem tráfego
   suficiente, essa divisão deixa o painel sem dados.
4. Adicione alvos em `observability/prometheus/prometheus.host.yml` (host) e
   `observability/prometheus/prometheus.yml` (produção). Declare a porta, caminho e
   autenticação que o componente oferece. Para réplicas no Docker, use descoberta
   DNS e preserve a label `instance`. Mantenha o endpoint interno e use labels de
   cardinalidade limitada. Rode `bash tests/t35/check-config.sh` e
   `docker compose restart prometheus` antes de conferir o alvo em **Targets**.

## Capacidade e persistência

- Scrape a cada 15 s com timeout de 5 s. A retenção da TSDB usa o primeiro limite
  atingido entre 7 dias e 2 GB. Reserve margem para WAL, compactação, SQLite e logs.
  Observe com `docker stats --no-stream $(docker compose ps -q prometheus grafana)` e
  acompanhe `prometheus_tsdb_head_series` e o espaço ocupado no volume.
- Os nomes `prometheus_data` e `grafana_data` são os mesmos da T35. O Grafana usa
  SQLite com WAL e provisiona o datasource `argos-prometheus` e o painel
  `argos-overview`. Para atualizar no mesmo projeto, preserve esses volumes.
- PostgreSQL, Keycloak, MinIO e Nginx continuam com saúde/logs nativos. Os quatro
  jobs cobrem os indicadores atuais sem instalar exporters ou habilitar outras
  superfícies administrativas. Consumo e cardinalidade podem ser
  reavaliadas com medições da operação real.

## Logs

| Serviço | Configuração e acesso |
| --- | --- |
| API, Relatórios | ECS de console do Spring Boot. O banner e mensagens da JVM emitidas antes do logger podem ser texto. |
| Keycloak | `KC_LOG_CONSOLE_OUTPUT=json`. Mensagens de preparação da distribuição podem ser texto. |
| RabbitMQ | JSON de console por `rabbitmq/observability.conf`. Definições e permissões da T08 são preservadas. |
| MinIO | `minio server … --json`. A imagem de desenvolvimento imprime `DEVELOPMENT.GOGET`, pois o Dockerfile compila da tag fixada no Compose. |
| PostgreSQL | `jsonlog` via `logging_collector`. Em `PGDATA/log/`, o arquivo ativo consta em `PGDATA/current_logfiles`. Rotação horária UTC com nomes reutilizados a cada sete dias. O tamanho de cada arquivo depende do tráfego do período. O entrypoint e o script de primeiro provisionamento ainda podem escrever texto no console. |
| Grafana, Prometheus | JSON de console nativo. Mensagens do entrypoint anteriores à aplicação podem ser texto. |
| Proxy, bootstrap e Nginx do Dashboard | Acesso JSON com rota normalizada, sem IP, query string ou headers. O log nativo de erros (nível `error`, que inclui falhas de upstream) e a inicialização do Nginx são textuais. Status 4xx e 5xx ficam visíveis nos eventos de acesso. |
| `rabbitmq-init`, `minio-init`, `certbot` | Eventos do script em JSON. Saída nativa do `mc`, `curl` e Certbot pode ser textual. O arquivo de log próprio do Certbot usa a rotação nativa. |
| Evidências | `tracing` em JSON. A requisição registra status, código de erro quando aplicável e duração em microssegundos. Diagnósticos de recuperação podem incluir o identificador da evidência. Erros fatais antes do logger podem sair em texto. |

A API local pode usar `LOGGING_STRUCTURED_FORMAT_CONSOLE=ecs`; Evidências e Relatórios já emitem JSON. Use `docker compose logs --tail=100 prometheus grafana rabbitmq` para os contêineres. O driver `local` do Docker limita stdout/stderr a três arquivos de 10 MB por contêiner. O coletor PostgreSQL e os arquivos do Certbot têm rotação própria. Validar o JSON emitido pelo componente e sanitizar as evidências antes de compartilhar.

- [Roteiro de homologação e Insomnia](../../tests/t35/README.md)
- [Resultados e evidências para a T42](../../tests/t35/RESULTADOS.md)
- [SPEC-015](specs/015-observabilidade-prometheus-grafana.md)
