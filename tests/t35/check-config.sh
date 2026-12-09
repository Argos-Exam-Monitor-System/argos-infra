#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."

export ARGOS_DEV_PASSWORD=ci-only-fake-password
export COMPOSE_PROFILES=
dev=(docker compose --env-file .env.example -f compose.yaml -f compose.override.yaml)
prod=(docker compose --env-file .env.prod.example -f compose.yaml -f compose.prod.yaml)
image=$(docker compose --env-file .env.example -f compose.yaml \
  config --format json | jq -er '.services.prometheus.image')
dashboard=observability/grafana/dashboards/argos.json
rules=$(mktemp)
trap 'rm -f "$rules"' EXIT

"${dev[@]}" config --format json | jq -e '
  .services as $services |
  all($services.prometheus, $services.grafana;
    .network_mode == "host" and (has("ports") | not) and
    .restart == "unless-stopped" and (.healthcheck.test | length > 0)) and
  all($services[] | .ports[]?; .host_ip == "127.0.0.1") and
  $services.grafana.environment.ARGOS_PROMETHEUS_URL == "http://127.0.0.1:9090" and
  any($services.prometheus.volumes[]; .source | endswith("/prometheus.host.yml")) and
  any($services.rabbitmq.ports[]; .target == 15692)
' >/dev/null

"${prod[@]}" --profile evidencias --profile relatorios config --format json | jq -e '
  .services as $services |
  .networks.observabilidade.internal and
  all($services.prometheus, $services.grafana;
    (.profiles | length == 0) and (.networks | has("observabilidade")) and
    .restart == "unless-stopped" and (.healthcheck.test | length > 0)) and
  all($services | to_entries[] | select(.key != "nginx"); (.value.ports | length == 0)) and
  ($services.nginx.ports | map(.target) | sort == [80, 443]) and
  ($services.nginx.networks | has("observabilidade")) and
  any($services.prometheus.volumes[]; .source == "prometheus_data" and .target == "/prometheus") and
  any($services.grafana.volumes[]; .source == "grafana_data" and .target == "/var/lib/grafana") and
  ($services.prometheus.secrets | map(.source) == ["argos_metrics_api_key"]) and
  ($services.grafana.secrets | map(.source) == ["grafana_admin_password"]) and
  $services.grafana.environment.ARGOS_PROMETHEUS_URL == "http://prometheus:9090" and
  $services.grafana.environment.GF_SECURITY_COOKIE_SECURE == "true" and
  ($services.evidence.healthcheck.test | join(" ") | contains("/health"))
' >/dev/null

jq -e '
  .uid == "argos-overview" and
  ([.panels[].id] | length == (unique | length)) and
  all(.panels[] | select(.targets); .datasource.uid == "argos-prometheus") and
  ([.panels[].targets[]?.expr] | length > 0 and
    all(test("argos_reports_(pdf_size|generation_seconds)") | not))
' "$dashboard" >/dev/null

# O parser de regras valida PromQL real, incluindo as expressões que Grafana interpola.
jq '{groups: [{name: "dashboard", rules:
  ([.panels[].targets[]?.expr] | to_entries | map({
    record: ("argos_dashboard_check_" + (.key | tostring)),
    expr: (.value | gsub("\\$__rate_interval"; "1m") | gsub("\\$__range"; "1h"))
  }))
}]}' "$dashboard" > "$rules"
chmod a+r "$rules"

for config in prometheus.yml prometheus.host.yml; do
  docker run --rm --network none --entrypoint /bin/promtool \
    -v "$PWD/observability/prometheus/$config:/etc/prometheus/prometheus.yml:ro" \
    -v "$PWD/.env.example:/run/secrets/argos_metrics_api_key:ro" \
    "$image" check config /etc/prometheus/prometheus.yml
done
docker run --rm --network none --entrypoint /bin/promtool \
  -v "$rules:/etc/prometheus/dashboard-rules.json:ro" \
  "$image" check rules /etc/prometheus/dashboard-rules.json
