#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."

# Ensaio automatizado com a composição de produção e uma única porta HTTPS
# descartável em loopback. O teste nunca resolve o domínio em DNS público.
project="argos-t35-provisioning-$$"
proxy="$project-nginx"
work=$(mktemp -d)
chmod 755 "$work"
export ARGOS_DOMAIN="${T35_TEST_DOMAIN:-argos.example.invalid}"
export GRAFANA_ADMIN_USER=argos-t35-ci
export GRAFANA_ADMIN_PASSWORD=ci-only-t35-grafana-password
export COMPOSE_PROFILES=
cat >"$work/compose.network.yaml" <<'YAML'
networks:
  argos:
    name: !reset null
YAML
compose=(docker compose -p "$project" --env-file .env.prod.example -f compose.yaml -f compose.prod.yaml -f "$work/compose.network.yaml")
cleanup() {
  docker rm -f "$proxy" "$project-report-1" "$project-report-2" >/dev/null 2>&1 || true
  "${compose[@]}" down --timeout 10 >/dev/null
  rm -rf "$work"
}
trap cleanup EXIT

certs="$work/tls/live/$ARGOS_DOMAIN"
mkdir -p "$certs"
openssl req -x509 -newkey rsa:2048 -nodes -days 1 -subj "/CN=$ARGOS_DOMAIN" \
  -addext "subjectAltName=DNS:$ARGOS_DOMAIN" \
  -keyout "$certs/privkey.pem" -out "$certs/fullchain.pem" 2>/dev/null

if rejected=$(GRAFANA_ADMIN_PASSWORD='admin' "${compose[@]}" run --rm -T --no-deps grafana 2>&1); then
  printf '%s\n' 'A senha padrão do Grafana foi aceita.' >&2
  exit 1
fi
grep -Fq 'Configure a senha inicial de produção do Grafana' <<<"$rejected"

"${compose[@]}" up -d --no-build --wait --wait-timeout 90 prometheus grafana
"${compose[@]}" run -d -T --no-deps --name "$proxy" -p 127.0.0.1::443 \
  -e ARGOS_DOMAIN -v "$work/tls:/etc/letsencrypt:ro" nginx >/dev/null
docker exec "$proxy" nginx -t
port=$(docker port "$proxy" 443/tcp | cut -d: -f2)

external() {
  local path=$1
  shift
  curl --noproxy '*' --connect-to "$ARGOS_DOMAIN:443:127.0.0.1:$port" \
    --cacert "$certs/fullchain.pem" --silent --show-error "https://$ARGOS_DOMAIN$path" "$@"
}
check_status() {
  local expected=$1 path=$2
  test "$(external "$path" --output /dev/null --write-out '%{http_code}')" = "$expected"
}
grafana() {
  external "/grafana/api/$1" --fail --user "$GRAFANA_ADMIN_USER:$GRAFANA_ADMIN_PASSWORD"
}

external /grafana/ --fail --location --retry 5 --retry-connrefused >"$work/login.html"
grep -Fq '<base href="/grafana/"' "$work/login.html"
for extension in js css; do
  asset=$(grep -oE "public/build/[a-zA-Z0-9._-]+\.$extension" "$work/login.html" | sed -n '1p')
  external "/grafana/$asset" --fail --output /dev/null
done
test "$(external '/grafana?from=now-1h' --output /dev/null --write-out '%{redirect_url}')" \
  = "https://$ARGOS_DOMAIN/grafana/?from=now-1h"
check_status 200 /grafana/api/health
check_status 401 /grafana/api/dashboards/uid/argos-overview
check_status 401 /grafana/api/datasources/uid/argos-prometheus
for blocked in /prometheus /prometheus/ /metrics /metrics/ /health /actuator/prometheus /api/v1/internal/test; do
  check_status 404 "$blocked"
done

grafana datasources/uid/argos-prometheus | jq -e '
  .uid == "argos-prometheus" and .type == "prometheus" and .url == "http://prometheus:9090"
' >/dev/null
grafana datasources/uid/argos-prometheus/health | jq -e '.status == "OK"' >/dev/null
grafana dashboards/uid/argos-overview | jq -e '
  .meta.provisioned and .dashboard.uid == "argos-overview" and (.dashboard.panels | length > 0)
' >/dev/null
printf '%s\n' 'TLS, redirecionamentos, assets, rotas internas, autenticação e provisionamento verificados.'

# Sessão autenticada sob o prefixo HTTPS e upgrade do Grafana Live.
external /grafana/login --fail --dump-header "$work/login.headers" --cookie-jar "$work/cookies" \
  --header 'Content-Type: application/json' \
  --data "$(jq -cn --arg user "$GRAFANA_ADMIN_USER" --arg password "$GRAFANA_ADMIN_PASSWORD" '{user:$user,password:$password}')" \
  >/dev/null
session_cookie=$(grep -Ei '^set-cookie: grafana_session=' "$work/login.headers")
for attribute in 'Path=/grafana/?;' 'Secure;' 'HttpOnly;'; do
  grep -Eqi "; $attribute" <<<"$session_cookie"
done
external /grafana/api/user --fail --cookie "$work/cookies" | jq -e '.isGrafanaAdmin' >/dev/null
external /grafana/api/live/ws --http1.1 --max-time 3 --include --no-buffer \
  --cookie "$work/cookies" --header "Origin: https://$ARGOS_DOMAIN" \
  --header 'Connection: Upgrade' --header 'Upgrade: websocket' \
  --header 'Sec-WebSocket-Version: 13' --header 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' \
  >"$work/live.headers" 2>/dev/null || test "$?" = 28
grep -q '^HTTP/1.1 101 ' "$work/live.headers"
printf '%s\n' 'Cookie HTTPS com Path /grafana/ e Grafana Live verificados.'

# Consulta de todas as expressões no motor do Prometheus usando o datasource provisionado.
dashboard=observability/grafana/dashboards/argos.json
jq -r '.panels[].targets[]?.expr | gsub("\\$__rate_interval"; "1m") | gsub("\\$__range"; "1h") | @uri' "$dashboard" |
  while IFS= read -r query; do
    grafana "datasources/proxy/uid/argos-prometheus/api/v1/query?query=$query" |
      jq -e '.status == "success"' >/dev/null
  done
grafana 'datasources/proxy/uid/argos-prometheus/api/v1/query?query=2%20%2A%20absent(up%7Bjob%3D%22reports%22%7D)' |
  jq -e '.data.result[0].value[1] == "2"' >/dev/null
printf 'Consultas executadas no Prometheus: %s\n' "$(jq '[.panels[].targets[]?.expr] | length' "$dashboard")"

# Duas respostas Prometheus sintéticas com o mesmo alias DNS do serviço escalado.
cat >"$work/report.conf" <<'NGINX'
server {
    listen 8080;
    location = /actuator/prometheus {
        default_type 'text/plain; version=0.0.4';
        return 200 "argos_reports_generated_total{type=\"general\"} 0\n";
    }
}
NGINX
image=$("${compose[@]}" config --format json | jq -er '.services.nginx.image')
for replica in 1 2; do
  docker run -d --rm --name "$project-report-$replica" --network "${project}_argos" \
    --network-alias report -v "$work/report.conf:/etc/nginx/conf.d/default.conf:ro" "$image" >/dev/null
done
reports_ready() {
  grafana 'datasources/proxy/uid/argos-prometheus/api/v1/query?query=argos_reports_generated_total%7Bjob%3D%22reports%22%7D' |
    jq -e '([.data.result[].metric.instance] | unique | length == 2) and
      all(.data.result[]; .value[1] == "0")' >/dev/null
}
for _ in {1..40}; do
  if reports_ready; then break; fi
  sleep 1
done
reports_ready
printf '%s\n' 'Descoberta DNS de duas réplicas e zero numérico verificados.'

for service in prometheus grafana; do
  "${compose[@]}" logs --no-log-prefix "$service" |
    jq -Rse --arg password "$GRAFANA_ADMIN_PASSWORD" '
      (contains($password) | not) and
      (split("\n") | map(fromjson?) |
        any(type == "object" and (.time // .t) != null and .level != null and .msg != null))
    ' >/dev/null
done
marker=synthetic-sensitive-marker-t35
external "/grafana/login?code=$marker" --fail --header "Authorization: Bearer $marker" >/dev/null
docker logs "$proxy" 2>&1 | jq -Rse --arg marker "$marker" '
  (contains($marker) | not) and
  (split("\n") | map(fromjson?) | any(.route == "grafana" and .request_id != null))
' >/dev/null
