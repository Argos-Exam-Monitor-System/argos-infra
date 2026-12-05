#!/bin/sh
# Only a NEW isolated broker, before rabbitmq-init has run. Leaves synthetic data.
set -eu
base='http://rabbitmq:15672/api'
api() { curl --fail --silent --show-error --user "$RABBITMQ_DEFAULT_USER:$RABBITMQ_DEFAULT_PASS" -H 'content-type: application/json' "$@"; }
attempt=0
until api "$base/overview" >/dev/null 2>&1; do
  attempt=$((attempt+1)); test "$attempt" -lt 30; sleep 1
done
api "$base/queues/%2F" | jq -e 'length == 0' >/dev/null
jq '(.queues[] | select(.name | endswith(".dlq") | not) | .arguments) |= del(.["x-queue-type"], .["x-delivery-limit"])' \
  /etc/rabbitmq/definitions.json >/tmp/t08-classic.json
api -X POST --data-binary @/tmp/t08-classic.json "$base/definitions" >/dev/null
api -X POST --data '{"properties":{"delivery_mode":2},"routing_key":"api.eventos.processar","payload":"synthetic-preserved-classic","payload_encoding":"string"}' \
  "$base/exchanges/%2F/argos.api/publish" | jq -e '.routed' >/dev/null
# Observe raw import behavior separately from the fail-fast provisioning guard.
status="$(curl --silent --show-error --user "$RABBITMQ_DEFAULT_USER:$RABBITMQ_DEFAULT_PASS" \
 -H 'content-type: application/json' -X POST --data-binary @/etc/rabbitmq/definitions.json \
 --output /tmp/t08-import-response --write-out '%{http_code}' "$base/definitions")"
printf 'Observed: raw Quorum definitions import over Classic returned HTTP %s\n' "$status"
api "$base/queues/%2F" | jq -e 'length == 8 and all(.[]; .type == "classic")' >/dev/null
if sh /usr/local/bin/provision-rabbitmq.sh >/tmp/t08-classic-init-result 2>&1; then
  echo 'FAIL: provisioner accepted Classic queues' >&2; exit 1
fi
grep -Fq 'queue type conflict' /tmp/t08-classic-init-result
api -X POST --data '{"count":1,"ackmode":"ack_requeue_true","encoding":"auto"}' \
 "$base/queues/%2F/api.eventos.processar/get" | jq -e 'length == 1 and .[0].payload == "synthetic-preserved-classic"' >/dev/null
api "$base/users" | jq -e --arg admin "$RABBITMQ_DEFAULT_USER" 'all(.[]; .name == $admin)' >/dev/null
echo 'PASS: Classic conflict refused before identity changes; all eight queues and synthetic persistent message preserved'
