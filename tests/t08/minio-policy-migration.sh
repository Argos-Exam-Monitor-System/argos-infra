#!/bin/sh
# Run only on the isolated T08 instance with synthetic data.
set -eu
mc alias set local http://minio:9000 "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD" >/dev/null
mc admin policy info --json local argos-relatorios-read-write |
  jq -e '.policyInfo.Policy' >/tmp/t48-expected-report-policy.json
expect_init_failure() {
  expected="$1"
  if sh /usr/local/bin/provision-minio.sh >/tmp/t08-init-result 2>&1; then
    echo 'FAIL: incompatible permissions were accepted' >&2; exit 1
  fi
  if ! grep -Fq "$expected" /tmp/t08-init-result; then
    cat /tmp/t08-init-result >&2
    exit 1
  fi
  printf 'PASS: provisioning refused %s\n' "$expected"
}
# Install the scoped T08 write policy and record a report written with it.
jq '(.Statement[] | select(.Resource == ["arn:aws:s3:::argos-relatorios/relatorios/*"]) | .Action) -= ["s3:GetObject"]' \
  /policies/relatorios-read-write.json >/tmp/t08-scoped-report-policy.json
mc admin policy create local argos-relatorios-read-write /tmp/t08-scoped-report-policy.json >/dev/null
mc alias set reports http://minio:9000 "$MINIO_RELATORIOS_ACCESS_KEY" "$MINIO_RELATORIOS_SECRET_KEY" >/dev/null
report_key='argos-relatorios/relatorios/t48-migration/preexisting.pdf'
{
  cat <<'PDF'
%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 72 72] >>
endobj
xref
0 4
PDF
  printf '%010d %05d %s \n' 0 65535 f 9 0 n 58 0 n 115 0 n
  printf 'trailer\n<< /Size 4 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' 184
} >/tmp/t48-report.pdf
mc cp /tmp/t48-report.pdf "reports/$report_key" >/dev/null
report_metadata() {
  mc stat --json "local/$report_key" |
    jq -ec 'select(.versionID != null) | {etag,versionID,size,metadata}'
}
report_before="$(report_metadata)"
if ! mc --debug cat "reports/$report_key" 2>&1 | grep -Fq 'HTTP/1.1 403 Forbidden'; then
  echo 'FAIL: scoped T08 policy unexpectedly allowed report GET' >&2
  exit 1
fi
sh /usr/local/bin/provision-minio.sh >/tmp/t48-migration-result
mc cat "reports/$report_key" >/tmp/t48-report-download.pdf
cmp /tmp/t48-report.pdf /tmp/t48-report-download.pdf
test "$report_before" = "$(report_metadata)"
echo 'PASS: scoped T08 write policy migrated; existing report bytes, version and retention preserved'

# Simulate precisely the formerly approved v1.0 policies, with an existing object.
for item in evidencias-write relatorios-read-write; do
  source="/policies/$item.json"
  if [ "$item" = relatorios-read-write ]; then
    source=/tmp/t08-scoped-report-policy.json
  fi
  jq 'walk(if type == "string" then
    if . == "arn:aws:s3:::argos-evidence/sessoes/*" then "arn:aws:s3:::argos-evidence/*"
    elif . == "arn:aws:s3:::argos-relatorios/relatorios/*" then "arn:aws:s3:::argos-relatorios/*"
    else . end else . end)' "$source" >/tmp/t08-legacy-policy.json
  mc admin policy create local "argos-$item" /tmp/t08-legacy-policy.json >/dev/null
done
printf 'synthetic preexisting object\n' >/tmp/t08-preserved.txt
mc cp /tmp/t08-preserved.txt local/argos-evidence/legacy-outside-prefix.txt >/dev/null
before="$(mc stat --json local/argos-evidence/legacy-outside-prefix.txt | jq -c '{etag,versionID,size}')"
sh /usr/local/bin/provision-minio.sh >/tmp/t08-migration-result
for item in api-read evidencias-write relatorios-read-write; do
  expected="/policies/$item.json"
  if [ "$item" = relatorios-read-write ]; then
    expected=/tmp/t48-expected-report-policy.json
  fi
  mc admin policy info --json local "argos-$item" >/tmp/t08-policy.json
  jq -e --slurpfile expected "$expected" 'def canonical: walk(if type == "array" then sort else . end); (.policyInfo.Policy | canonical) == ($expected[0] | canonical)' /tmp/t08-policy.json >/dev/null
done
after="$(mc stat --json local/argos-evidence/legacy-outside-prefix.txt | jq -c '{etag,versionID,size}')"
test "$before" = "$after"
echo 'PASS: exact legacy policies narrowed; preexisting object/version preserved'

# A custom policy is never silently overwritten, even when its name is managed.
jq '.Statement[1].Action += ["s3:DeleteObject"]' /policies/evidencias-write.json >/tmp/t08-unexpected-policy.json
mc admin policy create local argos-evidencias-write /tmp/t08-unexpected-policy.json >/dev/null
expect_init_failure 'differs from the approved versions'
mc admin policy create local argos-evidencias-write /policies/evidencias-write.json >/dev/null

jq '.Statement[-1].Action += ["s3:DeleteObject"]' /tmp/t08-scoped-report-policy.json >/tmp/t48-custom-policy.json
mc admin policy create local argos-relatorios-read-write /tmp/t48-custom-policy.json >/dev/null
expect_init_failure 'MinIO policy argos-relatorios-read-write differs from the approved versions'
mc admin policy info --json local argos-relatorios-read-write |
  jq -e 'any(.policyInfo.Policy.Statement[]; .Action | index("s3:DeleteObject"))' >/dev/null
mc admin policy create local argos-relatorios-read-write /tmp/t48-expected-report-policy.json >/dev/null

mc admin policy attach local argos-api-read --user "$MINIO_EVIDENCIAS_ACCESS_KEY" >/dev/null
expect_init_failure 'has other policies or groups'
mc admin policy detach local argos-api-read --user "$MINIO_EVIDENCIAS_ACCESS_KEY" >/dev/null
mc admin group add local t08-prefix-fixture "$MINIO_EVIDENCIAS_ACCESS_KEY" >/dev/null
mc admin policy attach local argos-api-read --group t08-prefix-fixture >/dev/null
expect_init_failure 'has other policies or groups'
mc admin policy detach local argos-api-read --group t08-prefix-fixture >/dev/null
mc admin group remove local t08-prefix-fixture "$MINIO_EVIDENCIAS_ACCESS_KEY" >/dev/null

before="$(mc ilm export local/argos-evidence)"
sh /usr/local/bin/provision-minio.sh >/tmp/t08-idempotent-result
after="$(mc ilm export local/argos-evidence)"
test "$before" = "$after"
echo 'PASS: provisioning repeated without lifecycle duplication'
