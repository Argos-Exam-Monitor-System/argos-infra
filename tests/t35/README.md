# Homologação e Insomnia — T35-infra

Execute com Docker Compose 2.24.4 ou mais recente, Java 21, OpenSSL, jq e clones irmãos em suas branches de teste. Use apenas contas, arquivos e segredos sintéticos. A variante de homologação não importa o realm de produção. O Nginx usa um certificado sintético e fica sem portas publicadas. Evidências requer uma imagem real da T22. Para um pedido de relatório pela API, a imagem backend precisa incluir o PR #51 da T27. Registre o SHA exato usado no teste dessa dependência.

## Imagens e configuração isolada

Na raiz de `argos-infra`:

```bash
workspace=$(cd .. && pwd)
build_t35() {
  local name=$1 repo=$2 revision diff
  shift 2
  revision=$(git -C "$workspace/$repo" rev-parse HEAD)
  diff=$(git -C "$workspace/$repo" diff HEAD | sha256sum | cut -c1-12)
  docker build --label "org.opencontainers.image.revision=$revision" \
    --tag "argos-t35-$name:$revision-$diff" "$@" "$workspace/$repo" >&2 || return
  printf '%s\n' "argos-t35-$name:$revision-$diff"
}
T35_API_IMAGE=$(build_t35 api argos-backend) && export T35_API_IMAGE
T35_REPORT_IMAGE=$(build_t35 report argos-report) && export T35_REPORT_IMAGE
T35_DASHBOARD_IMAGE=$(build_t35 dashboard argos-dashboard \
  --build-arg VITE_KEYCLOAK_URL=http://localhost:18081 \
  --build-arg VITE_KEYCLOAK_REALM=argos-dev) && export T35_DASHBOARD_IMAGE
# Após a implementação real da T22:
# T35_EVIDENCE_IMAGE=$(build_t35 evidence argos-evidence) && export T35_EVIDENCE_IMAGE

docker compose --env-file .env.example -f compose.yaml -f compose.override.yaml \
  build rabbitmq-init minio minio-init
run_dir=$(mktemp -d /tmp/argos-t35.XXXXXX)
install -m 600 .env.prod.example "$run_dir/.env"
export T35_TLS_DIR="$run_dir"
domain=argos.example.invalid
tls_cert="$run_dir/live/$domain"
mkdir -p "$tls_cert"
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj "/CN=$domain" \
  -addext "subjectAltName=DNS:$domain" -keyout "$tls_cert/privkey.pem" \
  -out "$tls_cert/fullchain.pem"
keytool -importcert -noprompt -alias t35 -file "$tls_cert/fullchain.pem" \
  -keystore "$run_dir/trust.p12" -storepass changeit
chmod 644 "$run_dir/trust.p12"
ARGOS_SIGNING_KEY=$(openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256)
ARGOS_HMAC_SECRET=$(openssl rand -base64 32)
ARGOS_DEV_PASSWORD=$(openssl rand -hex 16)
GRAFANA_ADMIN_PASSWORD=$(openssl rand -hex 16)
export ARGOS_SIGNING_KEY ARGOS_HMAC_SECRET ARGOS_DEV_PASSWORD GRAFANA_ADMIN_PASSWORD
export REPORT_REPLICAS=2
compose=(docker compose -p "argos-t35-${run_dir##*.}" --env-file "$run_dir/.env" \
  -f compose.yaml -f compose.prod.yaml -f tests/t35/compose.yaml \
  --profile observabilidade --profile relatorios)
"${compose[@]}" config --format json | jq '{networks:[.networks[].name],volumes:[.volumes[].name],ports:[.services[]|.ports[]?.published]}'
ss -ltn '( sport = :18080 or sport = :18081 or sport = :18082 or sport = :18083 or sport = :19090 or sport = :13000 )'
"${compose[@]}" up -d --no-build --wait --wait-timeout 240 \
  keycloak api report dashboard prometheus grafana
# Com a T22 disponível:
# "${compose[@]}" --profile evidencias up -d --no-build --wait --wait-timeout 120 evidence
"${compose[@]}" ps -a
docker image inspect --format '{{index .RepoTags 0}} {{.Id}} {{index .Config.Labels "org.opencontainers.image.revision"}}' \
  "$T35_API_IMAGE" "$T35_REPORT_IMAGE" "$T35_DASHBOARD_IMAGE"
```

Confirme que nenhum nome de rede ou volume do relatório de configuração coincide com um ambiente habitual. Se uma porta estiver ocupada, mude a publicação no overlay local e ajuste as URLs do roteiro. Os exemplos de senha de banco e mensageria são exclusivos do projeto isolado. Guarde valores privados de Grafana e Keycloak no ambiente da sessão do teste. Caso uma imagem use novos arquivos não rastreados, registre também o hash desses arquivos como parte da identificação do build.

## Disponibilidade e consultas

Abra Prometheus em `http://127.0.0.1:19090/targets` e Grafana em `http://127.0.0.1:13000/d/argos-overview`. Use `argos-observabilidade` e a senha local gerada. A API do Grafana retorna o datasource em `GET /api/datasources/uid/argos-prometheus` e o dashboard provisionado em `GET /api/dashboards/uid/argos-overview`, com Basic Auth do administrador local. Sem credencial, o dashboard API retorna 401. Confira os resultados antes e depois das operações.

```bash
prom=http://127.0.0.1:19090
curl --fail "$prom/-/ready"
curl --fail http://127.0.0.1:13000/api/health
curl --fail "$prom/api/v1/targets" | jq '.data.activeTargets[] | {job:.labels.job,instance:.labels.instance,health}'
query() { curl --fail -sSG "$prom/api/v1/query" --data-urlencode "query=$1" | jq '.data.result'; }
query 'up'
query 'sum by (job) (up)'
query 'argos_events_accepted_total'
query 'argos_alerts_generated_total'
query 'argos_batches_rejected_total'
query 'sum by (status) (rate(http_server_requests_seconds_count{job="api"}[1m]))'
query 'sum(rate(http_server_requests_seconds_sum{job="api"}[1m])) / (sum(rate(http_server_requests_seconds_count{job="api"}[1m])) > 0)'
query 'sum by (type) (increase(argos_reports_generated_total[5m]))'
query 'sum by (type) (argos_reports_pdf_size_bytes_count)'
query 'sum by (type) (argos_reports_generation_seconds_count{outcome="success"})'
query 'rabbitmq_detailed_queue_messages{vhost="/"}'
query 'rabbitmq_detailed_queue_messages_ready{queue="api.relatorios.gerar"}'
query 'rabbitmq_detailed_queue_messages_unacked{queue="api.relatorios.gerar"}'
```

`api`, `rabbitmq` e os dois IPs de `reports` devem coletar com valor 1. Após ativar a T22, `evidence` deve passar a 1 e o scrape deve retornar os nomes reais de operações, falhas e duração. Enquanto a T22 estiver ausente, preserve o estado DOWN. No RabbitMQ, confirme as oito filas, as quatro DLQs e o vhost `/`. Os buckets de tamanho e duração de Relatórios podem ser consultados no Prometheus e seguem fora dos painéis provisionados.

## Fluxo Insomnia

Use o [roteiro da API T35](https://github.com/Argos-Exam-Monitor-System/argos-backend/blob/5d99acd3c70a3e8510603ad75285d299cba0996d/docs/testing/020-insomnia.md) para obter os tokens PKCE, os bodies completos de sessão/participação e o helper de lotes. Nesta composição, `base_url=http://127.0.0.1:18080` e `issuer=http://localhost:18081/realms/argos-dev`. No Insomnia use OAuth 2.0 Authorization Code com PKCE SHA-256, `argos-dashboard` com redirect `http://localhost:5173/sessoes` ou `argos-client` com `http://127.0.0.1/`. A URL de autorização é `{{ issuer }}/protocol/openid-connect/auth` e a URL de token é `{{ issuer }}/protocol/openid-connect/token`. Escolha as contas locais fictícias de professor e participante. Configure as credenciais no ambiente privado do Insomnia.

| Operação | Requisição na API | Auth, body e resultado |
| --- | --- | --- |
| Saúde e scrape | `GET /actuator/health`, `GET /actuator/prometheus` | Saúde 200 sem token. No scrape use `X-API-Key` com a chave da homologação, resultado 200, ou 403 com chave ausente/incorreta. |
| Criar e iniciar | `POST /api/v1/sessions`, depois `POST /api/v1/sessions/{{ session_id }}/start` | Bearer professor. JSON inicial com `title`, `class_group`, `deadline` UTC até 4 h e `preset_id` retornado por `GET /api/v1/presets`. Início sem corpo. Esperado 201 e 200. |
| Ingressar e aprovar | `POST /api/v1/enrollments`, `POST /api/v1/participations/{{ participation_id }}/approve` | Bearer participante e JSON do roteiro com código, horário de aceite, hash, máquina e `initial_state`. Depois Bearer professor e corpo vazio. Esperado 201 e 200. |
| Credenciais da prova | `POST /api/v1/connections/{{ connection_id }}/heartbeat` | Bearer participante, JSON `{"last_sequence":0,"blacklist_version":1,"has_credentials":false}`. Esperado 200. Guardar `hmac_key` e `proof_token` privadamente. A blacklist pode ser omitida quando a versão enviada já é a vigente. |
| Tráfego | `POST /api/v1/connections/{{ connection_id }}/events` | Bearer participante e JSON gerado por `python3 ../argos-backend/docs/testing/t35-event-batch.py <connection_id> --blacklist-version 1`, com versão efetiva. Esperado 202. Reenviar o mesmo JSON e conferir que os eventos aceitos não duplicam. Enviar `{"events":[]}` para 400 e uma recusa adicional. |
| Evidência real após T22 | `POST http://127.0.0.1:18082/evidence/{{ evidence_id }}` | Bearer **token da prova**, `Content-Type: image/jpeg`, `X-Argos-Sha256` do comando `sha256sum print-sintetico.jpg`. Usar Body Binary File com JPEG sintético até 2 MiB e o UUID do evento de print real, emitido pelo cliente com `evidence_id` e `evidence_sha256` no HMAC da T16. Esperado 201, mesmo id/hash 200 e hash inválido 422. |
| Encerrar | `POST /api/v1/sessions/{{ session_id }}/end` | Bearer professor, sem corpo, esperado 200. |
| Pedir Relatórios após T27 | `POST /api/v1/sessions/{{ session_id }}/reports` | Bearer professor, `Content-Type: application/json`, `{"type":"general"}` ou `{"type":"individual","participation_id":"{{ participation_id }}"}`. Esperado 202. |
| Acompanhar e baixar | `GET /api/v1/reports/{{ report_id }}`, `GET /api/v1/reports/{{ report_id }}/download` | Bearer professor. Aguardar `ready` em tentativas limitadas e confirmar PDF com 200 e `Content-Type: application/pdf`. |

Use 1 a 2 ciclos de scrape para conferir os counters após as ações e registre o valor bruto por instância. Para validar fila, pare `report` com `"${compose[@]}" stop report` **antes** de um pedido real, confira mensagens prontas, rode `"${compose[@]}" start report` e confira consumo e finalização. O ensaio T35 com base sem T27 usou um pedido válido sintético na fila e no banco isolados para testar o worker real. Essa alternativa não comprova a rota pública da T27.

### Exercitar o worker antes da T27

Somente no projeto isolado, use o UUID da sessão sintética criada e encerrada acima. As variáveis de banco dos comandos abaixo correspondem ao exemplo de homologação. O pedido usa a tabela e o exchange já definidos para Relatórios.

```bash
read -r -p 'UUID da sessão sintética encerrada: ' session_id
if [[ "$session_id" =~ ^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$ ]]; then
  report_id=$(python3 -c 'import uuid; print(uuid.uuid4())')
  requester=$("${compose[@]}" exec -T postgres psql -U argos -d argos -qAt -v ON_ERROR_STOP=1 \
    -c "INSERT INTO relatorios (id,sessao_id,tipo_relatorio,solicitado_por_id,status_geracao,solicitado_em)
        SELECT '$report_id', id, 'geral', professor_id, 'pendente', now()
        FROM sessoes_avaliacao WHERE id='$session_id' RETURNING solicitado_por_id;")
  if test -n "$requester"; then
    jq -cn --arg id "$report_id" --arg session "$session_id" --arg owner "$requester" \
      --arg requested_at "$(date -u +%FT%TZ)" '{
        properties: {content_type:"application/json", delivery_mode:2, message_id:$id},
        routing_key:"api.relatorios.gerar", payload_encoding:"string",
        payload: ({report_id:$id,session_id:$session,type:"general",requested_by:$owner,requested_at:$requested_at}|tojson)
      }' > "$run_dir/report-request.json"
    "${compose[@]}" run --rm --no-deps -T --entrypoint /bin/sh rabbitmq-init -c '
      curl --fail --silent --show-error --user "$RABBITMQ_DEFAULT_USER:$RABBITMQ_DEFAULT_PASS" \
        -H "Content-Type: application/json" --data-binary @- \
        http://rabbitmq:15672/api/exchanges/%2F/argos.api/publish
    ' < "$run_dir/report-request.json" | jq -e '.routed'
  fi
fi
```

Confira a conclusão autorizada no Prometheus com `query 'sum(argos_reports_generated_total{type="general"})'`. Reenvie o mesmo arquivo de pedido e confirme que a contagem permanece no mesmo valor. As tabelas públicas de estado ainda dependem da T27.

### Falha, recuperação e persistência

Para testar perda de alvo, pare `api` ou uma réplica com `"${compose[@]}" stop api` ou `docker stop "$("${compose[@]}" ps -q report | head -1)"`. Confira os demais alvos no Prometheus, restaure com `start` e aguarde até dois scrapes. Pare `keycloak` e confirme em outro ciclo que o scrape autenticado da API continua. Restaure Keycloak antes de novas autenticações. Reinicie ambos os coletores com `"${compose[@]}" restart prometheus grafana`. Confirme a presença de amostras anteriores com `query 'up{job="rabbitmq"}[5m]'` e o mesmo UID de dashboard.

## Logs e encerramento

```bash
"${compose[@]}" logs --no-log-prefix --tail=30 api report rabbitmq keycloak prometheus grafana \
  | jq -Rc 'fromjson? | {timestamp:(.["@timestamp"] // .timestamp // .time // .t),level:(.level // .log.level),message:(.message // .msg)}'
"${compose[@]}" exec -T postgres sh -c 'cat "$PGDATA/current_logfiles"; ls "$PGDATA/log"'
"${compose[@]}" stop
"${compose[@]}" down
```

Confira a origem também pelo serviço do Compose. Revise os registros localmente e anexe apenas trechos sanitizados, sem IDs, tokens, chaves, conteúdo ou URLs assinadas. Confira [as limitações de formato](../../docs/infra/observability.md#logs). O encerramento preserva os volumes, inclusive o banco sintético e o histórico de métricas.
