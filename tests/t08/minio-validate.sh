#!/bin/sh

set -eu

readonly endpoint='http://minio:9000'
readonly evidence_bucket='argos-evidence'
readonly reports_bucket='argos-relatorios'
readonly evidence_key='sessoes/teste/evidencia.png'
readonly report_key='relatorios/teste.pdf'

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

expect_denied() {
  description="$1"
  shift
  if "$@" >/tmp/t08-expected-denied.log 2>&1; then
    fail "$description: operation unexpectedly succeeded"
  fi
  if ! grep -Eqi 'access denied|insufficient permissions|not authorized|not allowed|object.*(locked|retention|protected)|w(m|o)rm|forbidden' /tmp/t08-expected-denied.log; then
    printf 'Unexpected error: ' >&2
    cat /tmp/t08-expected-denied.log >&2
    fail "$description did not fail with an authorization or retention error"
  fi
  printf 'PASS: %s was denied\n' "$description"
}

check_retention() {
  metadata="$1"
  printf '%s' "$metadata" | jq -e '
    .metadata["X-Amz-Object-Lock-Mode"] == "GOVERNANCE" and
    ((.metadata["X-Amz-Object-Lock-Retain-Until-Date"] | sub("\\.[0-9]+Z$"; "Z") | fromdateiso8601)
     - (.lastModified | sub("\\.[0-9]+Z$"; "Z") | fromdateiso8601)) == 180 * 86400
  ' >/dev/null || fail 'object does not have GOVERNANCE retention of 180 days'
}

mc alias set root "$endpoint" "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD" >/dev/null
mc alias set api "$endpoint" "$MINIO_API_ACCESS_KEY" "$MINIO_API_SECRET_KEY" >/dev/null
mc alias set evidence "$endpoint" "$MINIO_EVIDENCIAS_ACCESS_KEY" "$MINIO_EVIDENCIAS_SECRET_KEY" >/dev/null
mc alias set reports "$endpoint" "$MINIO_RELATORIOS_ACCESS_KEY" "$MINIO_RELATORIOS_SECRET_KEY" >/dev/null

for bucket in "$evidence_bucket" "$reports_bucket"; do
  mc version info "root/$bucket" | grep -Fq 'versioning is enabled'
  mc retention info "root/$bucket" | grep -Eqi 'governance.*180.*day'
  mc anonymous get "root/$bucket" | grep -Fqi 'private'
  if wget -q -O /dev/null "$endpoint/$bucket" 2>/dev/null; then
    fail "$bucket unexpectedly allowed anonymous access"
  fi
  lifecycle="$(mc ilm export "root/$bucket")"
  printf '%s' "$lifecycle" | grep -Fq '"Days":180'
  printf '%s' "$lifecycle" | grep -Fq '"NoncurrentDays":1'
  printf '%s' "$lifecycle" | grep -Fq '"ExpiredObjectDeleteMarker":true'
  printf 'PASS: %s has private Object Lock, retention, versioning, and lifecycle configuration\n' "$bucket"
done

printf 'first synthetic evidence\n' >/tmp/t08-evidence-v1.txt
mc cp /tmp/t08-evidence-v1.txt "evidence/$evidence_bucket/$evidence_key" >/dev/null
first_metadata="$(mc stat --json "root/$evidence_bucket/$evidence_key")"
first_version="$(printf '%s' "$first_metadata" | sed -n 's/.*"versionID":"\([^"]*\)".*/\1/p')"
test -n "$first_version" || fail 'uploaded evidence did not expose a version ID'
check_retention "$first_metadata"
printf 'PASS: new evidence version inherited GOVERNANCE retention\n'

mc cp "reports/$evidence_bucket/$evidence_key" /tmp/t08-report-read.txt >/dev/null
mc cp "api/$evidence_bucket/$evidence_key" /tmp/t08-api-evidence-read.txt >/dev/null
printf 'synthetic report\n' >/tmp/t08-report.txt
mc cp /tmp/t08-report.txt "reports/$reports_bucket/$report_key" >/dev/null
mc cp "api/$reports_bucket/$report_key" /tmp/t08-api-report-read.txt >/dev/null
mc cat "reports/$reports_bucket/$report_key" >/tmp/t08-report-download.txt
cmp /tmp/t08-report.txt /tmp/t08-report-download.txt
echo 'PASS: Reports can download a report inside relatorios/'
report_metadata="$(mc stat --json "root/$reports_bucket/$report_key")"
check_retention "$report_metadata"
report_version="$(printf '%s' "$report_metadata" | jq -r '.versionID // empty')"
test -n "$report_version" || fail 'uploaded report did not expose a version ID'
printf 'PASS: MinIO positive permission matrix\n'

for key in evidencia.png outros/evidencia.png sessoes-invalido/evidencia.png; do
  expect_denied "Evidence service writing outside sessoes/: $key" \
    mc cp /tmp/t08-evidence-v1.txt "evidence/$evidence_bucket/$key"
done
for key in teste.pdf outros/teste.pdf relatorios-invalido/teste.pdf; do
  expect_denied "Reports service writing outside relatorios/: $key" \
    mc cp /tmp/t08-report.txt "reports/$reports_bucket/$key"
done

expect_denied 'Evidence service writing reports' \
  mc cp /tmp/t08-report.txt "evidence/$reports_bucket/relatorios/forbidden.txt"
expect_denied 'Reports service writing evidence' \
  mc cp /tmp/t08-evidence-v1.txt "reports/$evidence_bucket/sessoes/forbidden.txt"
expect_denied 'API writing evidence' \
  mc cp /tmp/t08-evidence-v1.txt "api/$evidence_bucket/sessoes/forbidden.txt"
expect_denied 'API writing reports' \
  mc cp /tmp/t08-report.txt "api/$reports_bucket/relatorios/forbidden.txt"
# mc may mask HEAD's 403 as "Unable to guess the type of copy operation".
if mc --debug cp "evidence/$evidence_bucket/$evidence_key" /tmp/t08-forbidden-read.txt 2>&1 |
  grep -Fq 'HTTP/1.1 403 Forbidden'; then
  echo 'PASS: Evidence service reading its own object was denied with 403'
else
  fail 'Evidence service reading its own object did not return 403'
fi
expect_denied 'Evidence service deleting evidence' \
  mc rm "evidence/$evidence_bucket/$evidence_key"
expect_denied 'Reports service deleting reports' \
  mc rm "reports/$reports_bucket/$report_key"
expect_denied 'API deleting evidence' \
  mc rm "api/$evidence_bucket/$evidence_key"
expect_denied 'API deleting reports' \
  mc rm "api/$reports_bucket/$report_key"
for target in "$evidence_bucket/$evidence_key" "$reports_bucket/$report_key"; do
  if wget -q -O /dev/null "$endpoint/$target" 2>/dev/null; then
    fail "$target unexpectedly allowed anonymous object access"
  fi
  printf 'PASS: anonymous object access denied: %s\n' "$target"
done
# mc performs a bucket lock check first and masks its 403 as "does not support
# locking". Check the HTTP response without retaining the debug credentials.
if mc --debug retention set governance 1d "evidence/$evidence_bucket/$evidence_key" --version-id "$first_version" 2>&1 |
  grep -Fq 'HTTP/1.1 403 Forbidden'; then
  echo 'PASS: evidence retention command denied at bucket lock check (403); PutObjectRetention not reached'
else
  fail 'retention command did not show the expected 403'
fi
expect_denied 'Root deleting a protected version without bypass' \
  mc rm --version-id "$first_version" "root/$evidence_bucket/$evidence_key"
expect_denied 'Root deleting a protected report version without bypass' \
  mc rm --version-id "$report_version" "root/$reports_bucket/$report_key"

printf 'second synthetic evidence\n' >/tmp/t08-evidence-v2.txt
mc cp /tmp/t08-evidence-v2.txt "evidence/$evidence_bucket/$evidence_key" >/dev/null
version_count="$(mc ls --versions "root/$evidence_bucket/$evidence_key" | wc -l)"
test "$version_count" -ge 2 || fail 'writing the same key did not create a second version'
mc rm "root/$evidence_bucket/$evidence_key" >/dev/null
mc ls --versions "root/$evidence_bucket/$evidence_key" | grep -Fq 'DEL'
printf 'PASS: protected versions were not deleted; a new version and a delete marker were handled separately\n'
