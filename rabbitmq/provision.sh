#!/bin/sh

set -eu

log() {
  jq -cn --arg timestamp "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --arg level "$1" --arg message "$2" \
    '{timestamp: $timestamp, service: "rabbitmq-init", level: $level, message: $message}'
}

: "${RABBITMQ_DEFAULT_USER:?RABBITMQ_DEFAULT_USER is required}"
: "${RABBITMQ_DEFAULT_PASS:?RABBITMQ_DEFAULT_PASS is required}"
: "${RABBITMQ_API_USER:?RABBITMQ_API_USER is required}"
: "${RABBITMQ_API_PASSWORD:?RABBITMQ_API_PASSWORD is required}"
: "${RABBITMQ_EVIDENCIAS_USER:?RABBITMQ_EVIDENCIAS_USER is required}"
: "${RABBITMQ_EVIDENCIAS_PASSWORD:?RABBITMQ_EVIDENCIAS_PASSWORD is required}"
: "${RABBITMQ_RELATORIOS_USER:?RABBITMQ_RELATORIOS_USER is required}"
: "${RABBITMQ_RELATORIOS_PASSWORD:?RABBITMQ_RELATORIOS_PASSWORD is required}"

# Do not overwrite the administrator or conflate service identities.
for name in "$RABBITMQ_API_USER" "$RABBITMQ_EVIDENCIAS_USER" "$RABBITMQ_RELATORIOS_USER"; do
  if [ "$name" = "$RABBITMQ_DEFAULT_USER" ]; then
    log error 'RabbitMQ service usernames must differ from the administrator.' >&2
    exit 1
  fi
done
if [ "$RABBITMQ_API_USER" = "$RABBITMQ_EVIDENCIAS_USER" ] ||
   [ "$RABBITMQ_API_USER" = "$RABBITMQ_RELATORIOS_USER" ] ||
   [ "$RABBITMQ_EVIDENCIAS_USER" = "$RABBITMQ_RELATORIOS_USER" ]; then
  log error 'RabbitMQ service usernames must be distinct.' >&2
  exit 1
fi

readonly management_url="http://rabbitmq:15672"
readonly definitions_path="/etc/rabbitmq/definitions.json"

api() {
  curl --fail --silent --show-error \
    --user "${RABBITMQ_DEFAULT_USER}:${RABBITMQ_DEFAULT_PASS}" \
    -H 'content-type: application/json' "$@"
}

urlencode() {
  jq -rn --arg value "$1" '$value | @uri'
}

wait_for_management_api() {
  attempt=0
  until api "${management_url}/api/overview" >/dev/null; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 30 ]; then
      log error 'RabbitMQ Management API did not become available after 30 seconds.' >&2
      exit 1
    fi
    sleep 1
  done
}

put_user() {
  user="$1"
  password="$2"
  encoded_user="$(urlencode "$user")"
  status="$(curl --silent --show-error --user "${RABBITMQ_DEFAULT_USER}:${RABBITMQ_DEFAULT_PASS}" \
    --output /tmp/argos-rabbit-user.json --write-out '%{http_code}' \
    "${management_url}/api/users/${encoded_user}")"
  case "$status" in
    404) ;;
    200)
      if ! jq -e '(.tags == [] or .tags == "")' /tmp/argos-rabbit-user.json >/dev/null; then
        log error "Refusing to modify a RabbitMQ service identity with management tags." >&2
        exit 1
      fi
      api "${management_url}/api/users/${encoded_user}/permissions" >/tmp/argos-rabbit-permissions.json
      if ! jq -e 'all(.[]; .vhost == "/")' /tmp/argos-rabbit-permissions.json >/dev/null; then
        log error "RabbitMQ service identity has permissions in other vhosts; review required." >&2
        exit 1
      fi
      ;;
    *) log error "Unable to inspect RabbitMQ service identity (HTTP $status)." >&2; exit 1 ;;
  esac
  payload="$(jq -cn --arg password "$password" '{password: $password, tags: ""}')"
  api -X PUT --data "$payload" "${management_url}/api/users/${encoded_user}" >/dev/null
}

put_permissions() {
  user="$1"
  configure="$2"
  write="$3"
  read="$4"
  encoded_user="$(urlencode "$user")"
  payload="$(jq -cn \
    --arg configure "$configure" \
    --arg write "$write" \
    --arg read "$read" \
    '{configure: $configure, write: $write, read: $read}')"
  api -X PUT --data "$payload" "${management_url}/api/permissions/%2F/${encoded_user}" >/dev/null
}

wait_for_management_api

# Queue type is immutable. Refuse before mutating identities or importing anything.
api "${management_url}/api/queues/%2F" >/tmp/argos-rabbit-queues.json
if ! jq -ne --slurpfile expected "$definitions_path" --slurpfile actual /tmp/argos-rabbit-queues.json '
  all($expected[0].queues[]; . as $q |
    all($actual[0][] | select(.name == $q.name);
      .type == ($q.arguments["x-queue-type"] // "classic")))
' >/dev/null; then
  log error 'RabbitMQ queue type conflict (Classic/Quorum); stop and follow the README migration procedure. No queues were deleted.' >&2
  exit 1
fi

put_user "$RABBITMQ_API_USER" "$RABBITMQ_API_PASSWORD"
put_user "$RABBITMQ_EVIDENCIAS_USER" "$RABBITMQ_EVIDENCIAS_PASSWORD"
put_user "$RABBITMQ_RELATORIOS_USER" "$RABBITMQ_RELATORIOS_PASSWORD"

put_permissions "$RABBITMQ_API_USER" \
  '^$' \
  '^argos\.api$' \
  '^(api\.eventos\.processar|api\.evidencias\.recebidas|api\.relatorios\.concluidos)$'
put_permissions "$RABBITMQ_EVIDENCIAS_USER" \
  '^$' \
  '^argos\.evidencias$' \
  '^$'
put_permissions "$RABBITMQ_RELATORIOS_USER" \
  '^$' \
  '^argos\.relatorios$' \
  '^api\.relatorios\.gerar$'

api -X POST --data-binary "@${definitions_path}" "${management_url}/api/definitions" >/dev/null

# Imports do not overwrite existing entities. Fail visibly if a same-named
# queue, exchange, or binding is incompatible with the versioned contract.
api "${management_url}/api/definitions" >/tmp/argos-rabbit-definitions.json
if ! jq -ne --slurpfile expected "$definitions_path" --slurpfile actual /tmp/argos-rabbit-definitions.json '
  all($expected[0].queues[]; . as $q |
    any($actual[0].queues[]; .name == $q.name and .vhost == $q.vhost and
      .durable == $q.durable and .auto_delete == $q.auto_delete and .arguments == $q.arguments)) and
  all($expected[0].exchanges[]; . as $e |
    any($actual[0].exchanges[]; .name == $e.name and .vhost == $e.vhost and
      .type == $e.type and .durable == $e.durable and .auto_delete == $e.auto_delete and .internal == $e.internal)) and
  all($expected[0].bindings[]; . as $b |
    any($actual[0].bindings[]; .source == $b.source and .vhost == $b.vhost and
      .destination == $b.destination and .destination_type == $b.destination_type and
      .routing_key == $b.routing_key and .arguments == $b.arguments))
' >/dev/null; then
  log error 'Imported RabbitMQ topology conflicts with existing resources; review migration without deleting queues.' >&2
  exit 1
fi

# Check runtime type/exclusivity and effective policy overrides as well as definitions.
api "${management_url}/api/queues/%2F" >/tmp/argos-rabbit-queues.json
if ! jq -ne --slurpfile expected "$definitions_path" --slurpfile actual /tmp/argos-rabbit-queues.json '
  all($expected[0].queues[]; . as $q |
    any($actual[0][]; .name == $q.name and
      .type == ($q.arguments["x-queue-type"] // "classic") and .exclusive == false and
      (if .type == "quorum" then
        ((.effective_policy_definition // {}) as $p |
          ($p["delivery-limit"] // 2) == 2 and
          ($p["dead-letter-exchange"] // "argos.dlx") == "argos.dlx" and
          ($p["dead-letter-routing-key"] // $q.arguments["x-dead-letter-routing-key"]) == $q.arguments["x-dead-letter-routing-key"] and
          ($p["dead-letter-strategy"] // "at-most-once") == "at-most-once")
       else true end)))
' >/dev/null; then
  log error 'RabbitMQ runtime queue type or effective policy conflicts with the versioned contract; review required.' >&2
  exit 1
fi

log info 'RabbitMQ topology and least-privilege service identities provisioned.'
