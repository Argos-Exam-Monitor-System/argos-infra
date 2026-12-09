# Observabilidade do ARGOS

No `develop` auditado, o perfil `observabilidade` acrescenta Prometheus e Grafana ao Compose. Os serviços monitorados têm ciclo de vida independente dos coletores. A imagem oficial do Prometheus é `prom/prometheus:v3.5.5`. A do Grafana é `grafana/grafana:12.4.16`. As duas publicam imagens Linux AMD64 e ARM64.

| Job | Endpoint interno | Acesso e descoberta |
| --- | --- | --- |
| `api` | `api:8080/actuator/prometheus` | GET autenticado com `X-API-Key`. O Prometheus lê o segredo do arquivo montado pelo Compose a partir de `ARGOS_METRICS_API_KEY`. A API usa a mesma variável e continua independente do Keycloak para o scrape. |
| `evidence` | `evidence:8082/metrics` | HTTP na rede Docker. A T22 implementa métricas de requisições por classe de status e duração agregada. O scrape não exige o token usado para o upload. |
| `reports` | Porta 8080 de cada IP A do DNS `report`, caminho `/actuator/prometheus` | HTTP pela rede interna. `REPORT_REPLICAS` define o número de instâncias. O listener de gestão usa a porta do processo, sem porta publicada no host. |
| `rabbitmq` | `rabbitmq:15692/metrics/detailed?family=queue_coarse_metrics&vhost=%2F` | Plugin nativo na rede interna. A imagem 3.13.7 já inclui os plugins de gestão e Prometheus, explicitados em `rabbitmq/enabled_plugins`. |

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
| `rabbitmq_detailed_queue_messages`, `_ready`, `_unacked` | Gauges por `vhost` e `queue`, com profundidade total, mensagens prontas e sem confirmação. Inclui as quatro DLQs no vhost `/`. |

A autorização `ready` confirma a finalização do artefato na T48. O estado público atualizado pela T27 é uma etapa posterior. O contador do worker é operacional, por JVM. Uma queda entre a confirmação persistida e a observação do worker ou a perda da resposta pode deixar a série abaixo do total de negócio. O fluxo idempotente evita contar novamente um recibo retornado em `concluded`. O payload RabbitMQ permanece inalterado. Pela leitura literal da decisão **0312-Q10**, bytes e duração de Relatórios ficam disponíveis no Prometheus. O dashboard provisionado omite estes painéis.

Os buckets iniciais de duração são 0,1, 0,25, 0,5, 1, 2, 5, 10, 30 e 60 segundos. Os de tamanho são 32 KiB, 128 KiB, 512 KiB, 2 MiB, 8 MiB e 32 MiB. Ambas as famílias incluem `+Inf`.

## Desenvolvimento

Preencha `ARGOS_METRICS_API_KEY`, `GRAFANA_ADMIN_USER` e `GRAFANA_ADMIN_PASSWORD` no `.env` e inicie os serviços.

```bash
docker compose --profile observabilidade up -d
curl -fsS http://127.0.0.1:9090/-/ready
curl -fsS http://127.0.0.1:3000/api/health
```

O override publica Prometheus e Grafana em loopback. Ajuste as URLs se personalizar as portas. O arquivo montado por padrão contém alvos DNS Docker. No ambiente habitual, o RabbitMQ resolve na rede Docker e as aplicações executadas no host ficam fora dessa descoberta. O [arquivo para alvos no host](../../observability/prometheus/prometheus.host.yml) está versionado, porém o Compose atual não o monta. A correção de descoberta e a inicialização automática fazem parte do [PR #71](https://github.com/Argos-Exam-Monitor-System/argos-infra/pull/71).

## Produção

Acrescente `observabilidade` a `COMPOSE_PROFILES` e configure a chave de métricas e as credenciais próprias do Grafana no `.env` protegido. A senha via Compose inicializa um volume novo. Em instalação existente, gerencie a rotação pelo Grafana.

O Nginx atual não roteia `/grafana/`. Use túnel SSH autorizado para o endereço interno do contêiner Grafana, que pode mudar quando o Compose o recria.

```text
ssh -N -L 127.0.0.1:13000:<endereço-interno-do-grafana>:3000 <operador>@<servidor>
```

Abra `http://127.0.0.1:13000` e autentique-se com a conta do Grafana. A autenticação anônima e o cadastro estão desabilitados. O Prometheus permanece interno. O listener Nginx interno na porta 8443 serve as rotas de dados e reserva para Relatórios via HTTPS, conforme `0812-reserva-https`.

## Persistência e retenção

A coleta ocorre a cada 15 s, com timeout de 5 s. O Prometheus mantém a série até o primeiro limite atingido entre 7 dias e 2 GB. O volume precisa de espaço adicional para WAL e compactação. Os volumes são `prometheus_data` e `grafana_data`. O Grafana usa SQLite com WAL e provisiona o dashboard `argos-overview` e o datasource `argos-prometheus`.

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
| Evidências | JSON do aplicativo, com status, código de erro e duração para requisições. Diagnósticos de recuperação podem incluir identificador da evidência. |

O driver `local` do Docker limita stdout/stderr a três arquivos de 10 MB por contêiner. O coletor PostgreSQL e os arquivos do Certbot têm rotação própria. Validar o JSON emitido pelo componente e sanitizar as evidências antes de compartilhar.

- [Roteiro de homologação e Insomnia](../../tests/t35/README.md)
- [Resultados e evidências para a T42](../../tests/t35/RESULTADOS.md)
- [SPEC-015](specs/015-observabilidade-prometheus-grafana.md)
