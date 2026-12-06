#!/bin/sh
# Run after minio-validate.sh, on the isolated instance with synthetic credentials.
set -eu

bucket='http://minio:9000/argos-relatorios'

s3() {
  credentials="$1"
  shift
  printf 'user = "%s"\n' "$credentials" |
    curl --config - --silent --show-error --aws-sigv4 'aws:amz:us-east-1:s3' "$@"
}

outside='relatorios-invalido/t48-read-probe.pdf'
printf 'synthetic out-of-prefix object\n' >/tmp/t48-outside.pdf
s3 "$MINIO_ROOT_USER:$MINIO_ROOT_PASSWORD" --fail --upload-file /tmp/t48-outside.pdf "$bucket/$outside"

check_status() {
  expected="$1"
  operation="$2"
  key="$3"
  shift 3
  status="$(s3 "$MINIO_RELATORIOS_ACCESS_KEY:$MINIO_RELATORIOS_SECRET_KEY" \
    --output /tmp/t48-response --write-out '%{http_code}' "$@" "$bucket/$key")"
  if [ "$status" != "$expected" ]; then
    echo "FAIL: $operation $key returned HTTP $status, expected $expected" >&2
    exit 1
  fi
  echo "PASS: $operation $key returned HTTP $status"
}

inside="${1:-relatorios/teste.pdf}"
missing='relatorios/t48-read-probe/absent.pdf'
check_status 200 HeadObject "$inside" --head
check_status 200 GetObject "$inside"
test -s /tmp/t48-response
check_status 403 HeadObject "$outside" --head
check_status 403 GetObject "$outside"
grep -Fq '<Code>AccessDenied</Code>' /tmp/t48-response
check_status 404 HeadObject "$missing" --head
check_status 404 GetObject "$missing"
grep -Fq '<Code>NoSuchKey</Code>' /tmp/t48-response
check_status 403 ListObjectsV2 '?list-type=2&prefix=relatorios%2F'
