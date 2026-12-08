#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."

image=$(docker compose --env-file .env.example -f compose.yaml --profile observabilidade \
  config --format json | jq -er '.services.prometheus.image')
dashboard=observability/grafana/dashboards/argos.json
rules=$(mktemp)
trap 'rm -f "$rules"' EXIT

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

docker run --rm --network none --entrypoint /bin/promtool \
  -v "$PWD/observability/prometheus/prometheus.yml:/etc/prometheus/prometheus.yml:ro" \
  "$image" check config --syntax-only /etc/prometheus/prometheus.yml
docker run --rm --network none --entrypoint /bin/promtool \
  -v "$rules:/etc/prometheus/dashboard-rules.json:ro" \
  "$image" check rules /etc/prometheus/dashboard-rules.json
