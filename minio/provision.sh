#!/bin/sh

set -eu

log() {
  jq -cn --arg timestamp "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --arg level "$1" --arg message "$2" \
    '{timestamp: $timestamp, service: "minio-init", level: $level, message: $message}'
}

: "${MINIO_ROOT_USER:?MINIO_ROOT_USER is required}"
: "${MINIO_ROOT_PASSWORD:?MINIO_ROOT_PASSWORD is required}"
: "${MINIO_EVIDENCE_BUCKET:?MINIO_EVIDENCE_BUCKET is required}"
: "${MINIO_REPORTS_BUCKET:?MINIO_REPORTS_BUCKET is required}"
: "${MINIO_REPORTS_TEMP_BUCKET:=argos-relatorios-temporarios}"
: "${MINIO_API_ACCESS_KEY:?MINIO_API_ACCESS_KEY is required}"
: "${MINIO_API_SECRET_KEY:?MINIO_API_SECRET_KEY is required}"
: "${MINIO_EVIDENCIAS_ACCESS_KEY:?MINIO_EVIDENCIAS_ACCESS_KEY is required}"
: "${MINIO_EVIDENCIAS_SECRET_KEY:?MINIO_EVIDENCIAS_SECRET_KEY is required}"
: "${MINIO_RELATORIOS_ACCESS_KEY:?MINIO_RELATORIOS_ACCESS_KEY is required}"
: "${MINIO_RELATORIOS_SECRET_KEY:?MINIO_RELATORIOS_SECRET_KEY is required}"

if [ "$MINIO_EVIDENCE_BUCKET" != argos-evidence ] || [ "$MINIO_REPORTS_BUCKET" != argos-relatorios ]; then
  log error 'Bucket names must match the versioned S3 policies.' >&2
  exit 1
fi
case "$MINIO_REPORTS_TEMP_BUCKET" in
  "$MINIO_EVIDENCE_BUCKET"|"$MINIO_REPORTS_BUCKET"|*[!a-z0-9.-]*)
    log error 'The temporary reports bucket must have a distinct, valid S3 bucket name.' >&2
    exit 1
    ;;
esac
for name in "$MINIO_API_ACCESS_KEY" "$MINIO_EVIDENCIAS_ACCESS_KEY" "$MINIO_RELATORIOS_ACCESS_KEY"; do
  if [ "$name" = "$MINIO_ROOT_USER" ]; then
    log error 'MinIO service identities must differ from root.' >&2
    exit 1
  fi
done
if [ "$MINIO_API_ACCESS_KEY" = "$MINIO_EVIDENCIAS_ACCESS_KEY" ] ||
   [ "$MINIO_API_ACCESS_KEY" = "$MINIO_RELATORIOS_ACCESS_KEY" ] ||
   [ "$MINIO_EVIDENCIAS_ACCESS_KEY" = "$MINIO_RELATORIOS_ACCESS_KEY" ]; then
  log error 'MinIO service identities must be distinct.' >&2
  exit 1
fi

readonly alias_name='local'
readonly endpoint='http://minio:9000'
readonly retention_days='180'

mc alias set "$alias_name" "$endpoint" "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD" >/dev/null

lifecycle_has() {
  # Only enabled, unfiltered, whole-bucket rules count.
  jq -e --arg action "$1" '
    any(.Rules[]?;
      .Status == "Enabled" and ((.Filter // {}) == {}) and ((.Prefix // "") == "") and
      (if $action == "current" then .Expiration.Days == 180
       elif $action == "noncurrent" then .NoncurrentVersionExpiration.NoncurrentDays == 1
       else .Expiration.ExpiredObjectDeleteMarker == true end))
  ' >/dev/null
}

read_lifecycle() {
  # A missing lifecycle is expected for new buckets; other errors are not.
  if mc ilm export "$1" >/tmp/argos-lifecycle.json 2>/tmp/argos-lifecycle-error; then
    return 0
  fi
  if grep -Fq 'The lifecycle configuration does not exist' /tmp/argos-lifecycle-error; then
    printf '{"Rules":[]}\n' >/tmp/argos-lifecycle.json
    return 0
  fi
  cat /tmp/argos-lifecycle-error >&2
  return 1
}

ensure_bucket() {
  bucket="$1"
  target="${alias_name}/${bucket}"

  if mc ls "$target" >/dev/null 2>&1; then
    log info "MinIO bucket ${bucket} already exists; preserving its objects."
    mc ls --recursive --versions "$target" > /tmp/argos-existing-versions
    if [ -s /tmp/argos-existing-versions ]; then
      # Older versions may be unprotected: do not silently add lifecycle.
      if ! read_lifecycle "$target" ||
         ! lifecycle_has current </tmp/argos-lifecycle.json ||
         ! lifecycle_has noncurrent </tmp/argos-lifecycle.json ||
         ! lifecycle_has marker </tmp/argos-lifecycle.json; then
        log error "Bucket ${bucket} has existing versions and an unverified lifecycle; migration review is required." >&2
        exit 1
      fi
    fi
  else
    mc mb --with-lock "$target"
  fi

  # On the pinned server, this fails for an existing bucket created without
  # Object Lock. Do not delete or recreate it here: a human-approved migration
  # is required before this job can continue.
  mc retention set --default governance "${retention_days}d" "$target"
  mc retention info "$target" | grep -Eqi "governance.*${retention_days}.*day"
  mc anonymous set private "$target"
}

ensure_lifecycle() {
  target="$1"

  # Versioned buckets require all three actions. The one-day noncurrent rule
  # makes a version eligible promptly after its 180-day Object Lock expires;
  # the server still refuses deletion while retention is active.
  read_lifecycle "$target"
  if ! lifecycle_has current </tmp/argos-lifecycle.json; then
    mc ilm rule add --expire-days "$retention_days" "$target"
  fi
  if ! lifecycle_has noncurrent </tmp/argos-lifecycle.json; then
    mc ilm rule add --noncurrent-expire-days 1 "$target"
  fi
  if ! lifecycle_has marker </tmp/argos-lifecycle.json; then
    mc ilm rule add --expire-delete-marker "$target"
  fi
}

ensure_temporary_bucket() {
  target="${alias_name}/${MINIO_REPORTS_TEMP_BUCKET}"
  mc mb --ignore-existing "$target"
  read_lifecycle "$target"
  if ! jq -e 'all(.Rules[]?; .Status != "Enabled" or
    (.Expiration == null and .NoncurrentVersionExpiration == null))' /tmp/argos-lifecycle.json >/dev/null; then
    log error 'The temporary reports bucket has expiration rules; review them before use with pending finalizations.' >&2
    exit 1
  fi
  mc anonymous set private "$target"
  mc version enable "$target"
}

# MinIO serializes Action/Resource sets in varying orders; compare canonical
# arrays while preserving every permission, resource and condition.
upsert_policy() {
  policy="$1"
  file="$2"
  if mc admin policy info --json "$alias_name" "$policy" >/tmp/argos-minio-policy.json 2>&1; then
    if ! jq -e --slurpfile desired "$file" 'def canonical: walk(if type == "array" then sort else . end);
      (.policyInfo.Policy | canonical) == ($desired[0] | canonical)' \
      /tmp/argos-minio-policy.json >/dev/null; then
      # Accept only exact historical policies.
      case "$policy" in
        argos-evidencias-write|argos-relatorios-read-write) ;;
        *) log error "Unexpected MinIO policy $policy; review required." >&2; exit 1 ;;
      esac
      if ! jq -e --arg policy "$policy" --slurpfile desired "$file" \
        --slurpfile reports /policies/relatorios-read-write.json '
        def canonical: walk(if type == "array" then sort else . end);
        def t08:
          if $policy == "argos-relatorios-read-write" then
            (.Statement[] | select(.Resource == ["arn:aws:s3:::argos-relatorios/relatorios/*"]) | .Action) -= ["s3:GetObject"]
          else . end;
        def legacy: walk(
          if type == "string" then
            if . == "arn:aws:s3:::argos-evidence/sessoes/*" then "arn:aws:s3:::argos-evidence/*"
            elif . == "arn:aws:s3:::argos-relatorios/relatorios/*" then "arn:aws:s3:::argos-relatorios/*"
            else . end
          else . end);
        (.policyInfo.Policy | canonical) as $installed |
        (if $policy == "argos-relatorios-read-write" then $reports[0] else $desired[0] end) as $previous |
        ($previous | t08) as $t08 |
        ($installed == ($t08 | legacy | canonical)) or
        ($policy == "argos-relatorios-read-write" and
          ($installed == ($t08 | canonical) or $installed == ($previous | canonical)))' \
        /tmp/argos-minio-policy.json >/dev/null; then
        log error "MinIO policy $policy differs from the approved versions; review required." >&2
        exit 1
      fi
      mc admin policy create "$alias_name" "$policy" "$file"
      mc admin policy info --json "$alias_name" "$policy" >/tmp/argos-minio-policy.json
      jq -e --slurpfile desired "$file" 'def canonical: walk(if type == "array" then sort else . end);
      (.policyInfo.Policy | canonical) == ($desired[0] | canonical)' /tmp/argos-minio-policy.json >/dev/null
    fi
    return
  elif ! grep -Fq 'XMinioAdminNoSuchPolicy' /tmp/argos-minio-policy.json; then
    log error "Unable to inspect MinIO policy $policy." >&2
    exit 1
  fi
  mc admin policy create "$alias_name" "$policy" "$file"
}

check_user() {
  access_key="$1"
  policy="$2"
  if mc admin user info --json "$alias_name" "$access_key" >/tmp/argos-minio-user.json 2>&1; then
    if ! jq -e --arg policy "$policy" \
      '(.policyName == "" or .policyName == $policy) and ((.memberOf // []) == []) and ((.groups // []) == [])' \
      /tmp/argos-minio-user.json >/dev/null; then
      log error "MinIO service identity has other policies or groups; review required." >&2
      exit 1
    fi
  elif ! grep -Fq 'XMinioAdminNoSuchUser' /tmp/argos-minio-user.json; then
    log error "Unable to inspect MinIO service identity." >&2
    exit 1
  fi
}

upsert_user() {
  check_user "$1" "$3"
  mc admin user add "$alias_name" "$1" "$2"
  mc admin policy attach "$alias_name" "$policy" --user "$access_key"
}

# Audit all associations before changing any policy used by these identities.
check_user "$MINIO_API_ACCESS_KEY" argos-api-read
check_user "$MINIO_EVIDENCIAS_ACCESS_KEY" argos-evidencias-write
check_user "$MINIO_RELATORIOS_ACCESS_KEY" argos-relatorios-read-write

ensure_bucket "$MINIO_EVIDENCE_BUCKET"
ensure_bucket "$MINIO_REPORTS_BUCKET"
ensure_lifecycle "${alias_name}/${MINIO_EVIDENCE_BUCKET}"
ensure_lifecycle "${alias_name}/${MINIO_REPORTS_BUCKET}"
ensure_temporary_bucket

# Keep the definitive policy as the exact pre-staging migration baseline.
jq --arg resource "arn:aws:s3:::${MINIO_REPORTS_TEMP_BUCKET}/tmp/*" '
  .Statement += [{
    Effect: "Allow",
    Action: ["s3:PutObject", "s3:GetObjectVersion"],
    Resource: [$resource]
  }]
' /policies/relatorios-read-write.json >/tmp/argos-report-policy.json

upsert_policy argos-api-read /policies/api-read.json
upsert_policy argos-evidencias-write /policies/evidencias-write.json
upsert_policy argos-relatorios-read-write /tmp/argos-report-policy.json

upsert_user "$MINIO_API_ACCESS_KEY" "$MINIO_API_SECRET_KEY" argos-api-read
upsert_user "$MINIO_EVIDENCIAS_ACCESS_KEY" "$MINIO_EVIDENCIAS_SECRET_KEY" argos-evidencias-write
upsert_user "$MINIO_RELATORIOS_ACCESS_KEY" "$MINIO_RELATORIOS_SECRET_KEY" argos-relatorios-read-write

log info 'MinIO buckets, Object Lock, lifecycle rules, policies, and service identities provisioned.'
