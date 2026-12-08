#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."

# Smoke sem alvos de negócio. O projeto usa nomes exclusivos e nenhuma porta do host.
project="argos-t35-provisioning-$$"
export GRAFANA_ADMIN_USER=argos-t35-ci
export GRAFANA_ADMIN_PASSWORD=ci-only-t35-grafana-password
compose=(docker compose -p "$project" --env-file .env.example -f compose.yaml --profile observabilidade)
cleanup() { "${compose[@]}" down --timeout 10; }
trap cleanup EXIT

"${compose[@]}" up -d --wait --wait-timeout 120 prometheus grafana
auth=$(printf '%s' "$GRAFANA_ADMIN_USER:$GRAFANA_ADMIN_PASSWORD" | base64 -w0)
grafana() {
  "${compose[@]}" exec -T grafana wget -q -O - \
    --header "Authorization: Basic $auth" "http://127.0.0.1:3000/api/$1"
}
grafana datasources/uid/argos-prometheus | jq -e '
  .uid == "argos-prometheus" and .type == "prometheus" and .url == "http://prometheus:9090"
' >/dev/null
grafana datasources/uid/argos-prometheus/health | jq -e '.status == "OK"' >/dev/null
grafana dashboards/uid/argos-overview | jq -e '
  .meta.provisioned and .dashboard.uid == "argos-overview" and
  (.dashboard.panels | length > 0)
' >/dev/null
for service in prometheus grafana; do
  "${compose[@]}" logs --no-log-prefix "$service" |
    jq -Rse --arg password "$GRAFANA_ADMIN_PASSWORD" '
      (contains($password) | not) and
      (split("\n") | map(fromjson?) |
        any(type == "object" and (.time // .t) != null and .level != null and .msg != null))
    ' >/dev/null
done
printf '%s\n' 'Datasource, acesso ao Prometheus e dashboard provisionados.'
