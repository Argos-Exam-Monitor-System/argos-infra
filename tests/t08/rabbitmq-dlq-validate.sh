#!/bin/sh

set -eu

readonly base='http://rabbitmq:15672/api'
readonly admin_auth="${RABBITMQ_DEFAULT_USER}:${RABBITMQ_DEFAULT_PASS}"

api() {
  curl --fail --silent --show-error --user "$admin_auth" "$@"
}

# Validate actual topology, including immutable type and bindings, before traffic.
api "${base}/definitions" >/tmp/t08-actual-definitions.json
api "${base}/queues/%2F" >/tmp/t08-actual-queues.json
jq -ne --slurpfile expected /etc/rabbitmq/definitions.json \
 --slurpfile actual /tmp/t08-actual-definitions.json --slurpfile queues /tmp/t08-actual-queues.json '
 all($expected[0].queues[]; . as $q |
  any($queues[0][]; .name == $q.name and .durable and (.auto_delete|not) and (.exclusive|not) and
   .type == ($q.arguments["x-queue-type"] // "classic") and .arguments == $q.arguments)) and
 all($expected[0].bindings[]; . as $b | any($actual[0].bindings[]; . == $b)) and
 all($expected[0].exchanges[]; . as $e | any($actual[0].exchanges[];
  .name == $e.name and .type == $e.type and .durable == $e.durable and .internal == $e.internal))
' >/dev/null
printf 'PASS: runtime Quorum/Classic types, delivery-limit=2, durability, exclusivity, exchanges and bindings\n'

exchange_for() {
  case "$1" in
    api.eventos.processar|api.relatorios.gerar) printf '%s' 'argos.api' ;;
    api.evidencias.recebidas) printf '%s' 'argos.evidencias' ;;
    api.relatorios.concluidos) printf '%s' 'argos.relatorios' ;;
    *)
      echo "Unknown main queue: $1" >&2
      exit 2
      ;;
  esac
}

for queue in \
  api.eventos.processar \
  api.evidencias.recebidas \
  api.relatorios.gerar \
  api.relatorios.concluidos; do
  dlq="${queue}.dlq"
  exchange="$(exchange_for "$queue")"
  before="$(api "${base}/queues/%2F" | jq '[.[] | select(.name | endswith(".dlq")) | {key: .name, value: .messages}] | from_entries')"
  initial_messages="$(api "${base}/queues/%2F/${dlq}" | jq -r '.messages')"
  expected_messages=$((initial_messages + 1))
  payload="$(jq -cn --arg routing_key "$queue" \
    '{properties: {delivery_mode: 2}, routing_key: $routing_key, payload: "synthetic-t08", payload_encoding: "string"}')"

  api -H 'content-type: application/json' -X POST --data "$payload" \
    "${base}/exchanges/%2F/${exchange}/publish" >/dev/null

  rejected="$(api -H 'content-type: application/json' -X POST \
    --data '{"count":1,"ackmode":"reject_requeue_false","encoding":"auto","truncate":50000}' \
    "${base}/queues/%2F/${queue}/get")"
  test "$(printf '%s' "$rejected" | jq 'length')" -eq 1

  messages=0
  attempt=0
  while [ "$attempt" -lt 10 ]; do
    messages="$(api "${base}/queues/%2F/${dlq}" | jq -r '.messages')"
    if [ "$messages" -ge "$expected_messages" ]; then
      break
    fi
    attempt=$((attempt + 1))
    sleep 1
  done
  test "$messages" -ge "$expected_messages"
  after="$(api "${base}/queues/%2F" | jq '[.[] | select(.name | endswith(".dlq")) | {key: .name, value: .messages}] | from_entries')"
  if ! jq -ne --argjson before "$before" --argjson after "$after" --arg target "$dlq" \
    'all($before | keys[]; . as $name | if $name == $target then $after[$name] == ($before[$name] + 1) else $after[$name] == $before[$name] end)' >/dev/null; then
    echo "FAIL: unexpected DLQ counts after rejecting $queue" >&2
    exit 1
  fi
  printf 'PASS: %s -> %s (%s message(s))\n' "$queue" "$dlq" "$messages"
done
