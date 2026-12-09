# Observabilidade do ARGOS

O perfil `observabilidade` acrescenta Prometheus e Grafana ao Compose. Os serviços monitorados têm ciclo de vida independente dos coletores. A imagem oficial do Prometheus é `prom/prometheus:v3.5.5`. A do Grafana é `grafana/grafana:12.4.16`. As duas publicam imagens Linux AMD64 e ARM64.

| Job | Endpoint interno | Acesso e descoberta |
| --- | --- | --- |
| `api` | `api:8080/actuator/prometheus` | GET autenticado com `X-API-Key`. O Prometheus lê o segredo do arquivo montado pelo Compose a partir de `ARGOS_METRICS_API_KEY`. A API usa a mesma variável e continua independente do Keycloak para o scrape. |
| `evidence` | `evidence:8082/metrics` | HTTP interno previsto pela T22. A base disponível ainda não implementa o serviço. Autenticação e séries dependem da T22. |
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

## Acesso e persistência

- Coleta a cada 15 s e timeout de 5 s. Retenção do Prometheus limitada ao primeiro teto atingido entre 7 dias e 2 GB. Reservar espaço adicional para WAL e compactação.
- Volumes `prometheus_data` e `grafana_data`. O Grafana usa SQLite com WAL, provisiona o datasource `argos-prometheus` com URL `http://prometheus:9090`, e o dashboard `argos-overview`, com atualização a cada 15 s. A autenticação anônima e o cadastro de usuários estão desabilitados.
- Desenvolvimento publica Prometheus e Grafana apenas em `127.0.0.1`, portas padrão 9090 e 3000. A homologação isolada usa 19090 e 13000. Produção mantém os dois sem portas publicadas e Grafana em rede interna separada. Para acesso administrativo autorizado por SSH, obtenha o IP atual do contêiner no servidor e use `ssh -N -L 127.0.0.1:13000:<IP_GRAFANA>:3000 <usuario>@<servidor>`. O IP pode mudar ao recriar o contêiner. Aplique o mesmo procedimento à rede de Prometheus quando precisar de acesso administrativo a ele.
- No servidor, acrescente `observabilidade` a `COMPOSE_PROFILES` e configure `GRAFANA_ADMIN_USER`, `GRAFANA_ADMIN_PASSWORD` e a chave de métricas no `.env` protegido. Use credenciais próprias e gerencie a rotação de senha de uma instalação existente pelo Grafana. A variável só define a senha inicial em um volume novo.
- Quando o perfil `relatorios` é usado em produção, o Nginx recebe `https://${ARGOS_DOMAIN}:8443` por uma rede Docker interna com alias para o domínio e usa o certificado da T34 (`0812-reserva-https`). Só as rotas `/api/v1/internal/` passam por esse listener. As mesmas rotas continuam bloqueadas na entrada pública. A homologação usa o mesmo template Nginx com certificado e truststore sintéticos.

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
| Evidências | O serviço depende da T22 para o formato e a validação de logs. |

O driver `local` do Docker limita stdout/stderr a três arquivos de 10 MB por contêiner. O coletor PostgreSQL e os arquivos do Certbot têm rotação própria. Validar o JSON emitido pelo componente e sanitizar as evidências antes de compartilhar.

- [Roteiro de homologação e Insomnia](../../tests/t35/README.md)
- [Resultados e evidências para a T42](../../tests/t35/RESULTADOS.md)
- [SPEC-015](../specs/015-observabilidade-prometheus-grafana.md)
