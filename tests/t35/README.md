# Homologação de observabilidade no ambiente habitual

Use os clones irmãos, o projeto Docker local existente, o `.env` habitual e o
realm `argos-dev`. Use somente contas e arquivos sintéticos. O
[preparo histórico da T35](https://github.com/Argos-Exam-Monitor-System/argos-infra/blob/b4791e8c9bfe5e9671be920b08d80ce4e31619e9/tests/t35/README.md)
reproduz o ensaio isolado original.

## 1. Subir a infraestrutura

Na raiz de `argos-infra`, acrescente estas variáveis se ainda não existirem.
Use um editor para corrigir valores vazios ou de exemplo. Preserve o restante do
`.env`, inclusive o banco e as credenciais do realm local.

```bash
umask 077
grep -q '^ARGOS_METRICS_API_KEY=' .env || printf 'ARGOS_METRICS_API_KEY=%s\n' "$(openssl rand -hex 24)" >> .env
grep -q '^GRAFANA_ADMIN_USER=' .env || printf 'GRAFANA_ADMIN_USER=argos-observabilidade\n' >> .env
grep -q '^GRAFANA_ADMIN_PASSWORD=' .env || printf 'GRAFANA_ADMIN_PASSWORD=%s\n' "$(openssl rand -hex 24)" >> .env
grep -q '^ARGOS_REPORT_DATA_API_KEY=' .env || printf 'ARGOS_REPORT_DATA_API_KEY=%s\n' "$(openssl rand -hex 24)" >> .env
grep -q '^ARGOS_REPORT_RESERVATION_API_KEY=' .env || printf 'ARGOS_REPORT_RESERVATION_API_KEY=%s\n' "$(openssl rand -hex 24)" >> .env
chmod 600 .env
docker compose up -d --build
docker compose ps -a
```

Prometheus, Grafana, PostgreSQL, Keycloak, RabbitMQ e MinIO devem ficar
`healthy`. Os jobs `rabbitmq-init` e `minio-init` devem terminar com código 0.
Endereços de gestão locais incluem Keycloak `http://localhost:8081`, RabbitMQ
`http://localhost:15672` e MinIO `http://localhost:9001`.

## 2. Iniciar os serviços locais

Nos três terminais de aplicações, comece na raiz de `argos-infra` com:

```bash
set -a
source .env
set +a
```

**API** (JDK 21):

```bash
cd ../argos-backend
export DB_HOST=127.0.0.1 DB_PORT="$POSTGRES_PORT" DB_NAME="$POSTGRES_DB"
export DB_USERNAME="$POSTGRES_USER" DB_PASSWORD="$POSTGRES_PASSWORD" RABBITMQ_HOST=127.0.0.1
export KEYCLOAK_ISSUER_URI="http://localhost:${KEYCLOAK_PORT}/realms/argos-dev"
export MINIO_ENDPOINT="http://127.0.0.1:$MINIO_API_PORT"
export LOGGING_STRUCTURED_FORMAT_CONSOLE=ecs
./mvnw -B -ntp -DskipTests package
java -jar application/target/application-0.0.1-SNAPSHOT.jar \
  --spring.profiles.active=local --argos.metrics.allow-loopback=false
```

**Evidências**:

```bash
cd ../argos-evidence
export ARGOS_EVIDENCE_LISTEN=127.0.0.1:8082
export ARGOS_EVIDENCE_STATE_DIR="${ARGOS_EVIDENCE_STATE_DIR:-$PWD/.state}"
export ARGOS_EVIDENCE_JWKS_URL=http://127.0.0.1:8080/.well-known/jwks.json
export MINIO_ENDPOINT="http://127.0.0.1:$MINIO_API_PORT" MINIO_BUCKET="$MINIO_EVIDENCE_BUCKET"
export MINIO_ACCESS_KEY="$MINIO_EVIDENCIAS_ACCESS_KEY" MINIO_SECRET_KEY="$MINIO_EVIDENCIAS_SECRET_KEY"
export RABBITMQ_HOST=127.0.0.1
export RABBITMQ_USER="$RABBITMQ_EVIDENCIAS_USER" RABBITMQ_PASSWORD="$RABBITMQ_EVIDENCIAS_PASSWORD"
cargo run --locked --bin argos-evidence
```

**Relatórios** (JDK 21):

```bash
cd ../argos-report
export ARGOS_REPORT_CONSUMER_ENABLED=true ARGOS_API_URL=http://127.0.0.1:8080
export SPRING_RABBITMQ_HOST=127.0.0.1 SPRING_RABBITMQ_PORT="$RABBITMQ_PORT"
export SPRING_RABBITMQ_USERNAME="$RABBITMQ_RELATORIOS_USER"
export SPRING_RABBITMQ_PASSWORD="$RABBITMQ_RELATORIOS_PASSWORD"
export MINIO_ENDPOINT="http://127.0.0.1:$MINIO_API_PORT"
export MINIO_ACCESS_KEY="$MINIO_RELATORIOS_ACCESS_KEY" MINIO_SECRET_KEY="$MINIO_RELATORIOS_SECRET_KEY"
./mvnw -B -ntp -DskipTests package
java -jar target/argos-report-0.0.1-SNAPSHOT.jar --server.address=127.0.0.1 --server.port=8083
```

**Dashboard**, em outro terminal:

```bash
cd ../argos-dashboard
npm ci
VITE_DATA_SOURCE=api VITE_API_BASE_URL=http://localhost:8080 \
  VITE_KEYCLOAK_URL=http://localhost:8081 VITE_KEYCLOAK_REALM=argos-dev \
  VITE_KEYCLOAK_CLIENT_ID=argos-dashboard npm run dev
```

Abra `http://localhost:5173`. API, Evidências e Relatórios respondem
respectivamente em `http://127.0.0.1:8080/actuator/health`,
`http://127.0.0.1:8082/health` e `http://127.0.0.1:8083/actuator/health`.
Com os argumentos acima, o Actuator de métricas da API retorna 403 para chave
ausente/incorreta e 200 com a chave privada do `.env` no header `X-API-Key`.

## 3. Conferir coleta e painéis

Abra `http://localhost:9090/targets`. Em até 30 segundos os quatro jobs devem
aparecer como **UP**. Abra `http://localhost:3000/d/argos-overview`, entre com
a conta definida no `.env` e selecione **Últimos 15 minutos**. Os quatro cartões
devem indicar **UP** e as filas devem mostrar as séries do vhost `/`. Para
consultar o mesmo datasource pelo Grafana, use **Explore → Prometheus**.

```bash
prom=http://127.0.0.1:9090
query() {
  curl -fsSG "$prom/api/v1/query" --data-urlencode "query=$1" | jq '.data.result'
}
curl -fsS "$prom/api/v1/targets" |
  jq '.data.activeTargets[] | {job:.labels.job,instance:.labels.instance,health,lastError}'
query 'up'
query 'argos_events_accepted_total'
query 'argos_alerts_generated_total'
query 'argos_batches_rejected_total'
query 'sum by (status) (rate(http_server_requests_seconds_count{job="api"}[1m]))'
query 'argos_evidence_receipts'
query 'argos_evidence_http_requests_total'
query 'count(rabbitmq_detailed_queue_messages{vhost="/"})'
query 'rabbitmq_detailed_queue_messages_ready{vhost="/"}'
query 'rabbitmq_detailed_queue_messages_unacked{vhost="/"}'
query 'rabbitmq_detailed_queue_messages{vhost="/",queue=~".*[.]dlq"}'
query 'rabbitmq_detailed_queue_consumers{vhost="/"}'
query 'argos_reports_generated_total'
query 'argos_reports_stored_total'
query 'argos_reports_processing_failures_total'
query 'argos_reports_pdf_size_bytes_count'
query 'argos_reports_generation_seconds_count'
```

A contagem das filas deve ser 8, com 4 DLQs. Aguarde pelo menos duas amostras
para taxas e aumentos no intervalo. Em um gráfico vazio, consulte `up` primeiro
e então a série sem `rate`. Consulte [os estados e as ações de diagnóstico](../../docs/infra/observability.md#consultas-e-diagnóstico).

## 4. Gerar tráfego sintético no Insomnia

1. Configure OAuth 2.0 Authorization Code com PKCE S256 pelo
   [roteiro da API T35](https://github.com/Argos-Exam-Monitor-System/argos-backend/blob/5d99acd3c70a3e8510603ad75285d299cba0996d/docs/testing/020-insomnia.md#2-obter-tokens-antes-de-interromper-keycloak).
   Use `base_url=http://127.0.0.1:8080` e
   `issuer=http://localhost:8081/realms/argos-dev`. Obtenha access tokens para
   `professor-a` e `participante-1` com a senha fictícia de `ARGOS_DEV_PASSWORD`.
   Sem Bearer, `GET {{base_url}}/api/v1/sessions` deve retornar 401.
2. Antes de enviar o lote, registre os contadores brutos para API e Relatórios.
   Siga os [bodies e etapas de sessão, heartbeat, HMAC e lote](https://github.com/Argos-Exam-Monitor-System/argos-backend/blob/5d99acd3c70a3e8510603ad75285d299cba0996d/docs/testing/020-insomnia.md#4-criar-sessão-participação-e-chave).
   Espere 202 para o lote válido e para seu reenvio idempotente. Um lote vazio retorna
   400. Nas métricas, espere +2 eventos aceitos e +1 lote recusado quando executar
   exatamente esse caso. A contagem de alertas pode incluir outros eventos da sessão.
3. Para testar também o upload associado, use o
   [gerador de evento assinado da T23](https://github.com/Argos-Exam-Monitor-System/argos-backend/blob/5d99acd3c70a3e8510603ad75285d299cba0996d/docs/testing/015-insomnia.md).
   Use `argos-infra/carga/synthetic.jpg`, gere o SHA-256 com `sha256sum carga/synthetic.jpg`
   e associe `evidence_id` e `evidence_sha256` ao evento assinado pelo cliente de
   teste. Envie `POST http://127.0.0.1:8082/evidence/{{evidence_id}}` com Bearer do
   **token da prova**, `Content-Type: image/jpeg`, `X-Argos-Sha256` e body binário.
   Espere 201 no primeiro envio e 200 na repetição do mesmo ID/hash. Confira uma
   entrada adicional em `argos_evidence_receipts{state="ready"}`. A série HTTP
   de Evidências inclui também sondas e scrapes.
4. Encerre a sessão com o professor e envie
   `POST {{base_url}}/api/v1/sessions/{{session_id}}/reports` com
   `{"type":"general"}`. Espere 202, consulte
   `GET {{base_url}}/api/v1/reports/{{report_id}}` até `ready` e confirme
   `GET {{base_url}}/api/v1/reports/{{report_id}}/download` com 200 e PDF.
5. Após dois scrapes, confira o aumento dos contadores no Grafana. Espere +1
   relatório geral gerado e +1 armazenado. Bytes e duração estão disponíveis só
   no Prometheus, conforme 0312-Q10.

## 5. Indisponibilidade, persistência e logs

- Encerre Evidências com Ctrl+C no seu terminal e aguarde até dois scrapes.
  `up{job="evidence"}` deve atingir 0, com os demais alvos intactos. Retome pelo
  mesmo comando e diretório de estado, aguarde dois scrapes e espere 1.
- Execute `docker compose restart prometheus grafana`. Depois da prontidão,
  `query 'up{job="rabbitmq"}[5m]'` deve incluir amostras anteriores ao reinício.
  Reabra o dashboard de UID `argos-overview`.
- Use `docker compose logs --tail=30 prometheus grafana rabbitmq keycloak`.
  Confira os arquivos do PostgreSQL com
  `docker compose exec -T postgres sh -c 'cat "$PGDATA/current_logfiles"'`.
  Confira o JSON nos terminais de API, Evidências e Relatórios. Revise localmente
  os registros antes de compartilhar trechos sanitizados. [Formatos de logs](../../docs/infra/observability.md#logs)
- Ao terminar, pare os processos locais com Ctrl+C e use `docker compose stop`
  se a infraestrutura também tiver sido iniciada para o teste. Os volumes e o
  estado da T22 continuam disponíveis para a próxima subida.

## Validação automatizada da configuração de produção

```bash
docker compose --env-file .env.prod.example -f compose.yaml -f compose.prod.yaml --profile '*' config --quiet
bash tests/t35/check-config.sh
T35_TEST_DOMAIN=argos.murlok.dev bash tests/t35/check-provisioning.sh
```

O smoke HTTPS usa certificado sintético e uma porta descartável em loopback
com `curl --connect-to`. O domínio é usado para validar a configuração do
proxy, DNS interno e SNI no ensaio. [Roteiro para o operador](../../docs/infra/deploy.md#atualizar-a-observabilidade-de-produção)
