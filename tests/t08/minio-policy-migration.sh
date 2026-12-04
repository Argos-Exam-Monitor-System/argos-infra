#!/bin/sh
# Run only on the isolated T08 instance with synthetic data.
set -eu
mc alias set local http://minio:9000 "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD" >/dev/null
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
# Simulate precisely the formerly approved v1.0 policies, with an existing object.
for item in evidencias-write relatorios-read-write; do
  jq 'walk(if type == "string" then
    if . == "arn:aws:s3:::argos-evidence/sessoes/*" then "arn:aws:s3:::argos-evidence/*"
    elif . == "arn:aws:s3:::argos-relatorios/relatorios/*" then "arn:aws:s3:::argos-relatorios/*"
    else . end else . end)' "/policies/$item.json" >/tmp/t08-legacy-policy.json
  mc admin policy create local "argos-$item" /tmp/t08-legacy-policy.json >/dev/null
done
printf 'synthetic preexisting object\n' >/tmp/t08-preserved.txt
mc cp /tmp/t08-preserved.txt local/argos-evidence/legacy-outside-prefix.txt >/dev/null
before="$(mc stat --json local/argos-evidence/legacy-outside-prefix.txt | jq -c '{etag,versionID,size}')"
sh /usr/local/bin/provision-minio.sh >/tmp/t08-migration-result
for item in api-read evidencias-write relatorios-read-write; do
  mc admin policy info --json local "argos-$item" >/tmp/t08-policy.json
  jq -e --slurpfile expected "/policies/$item.json" 'def canonical: walk(if type == "array" then sort else . end); (.policyInfo.Policy | canonical) == ($expected[0] | canonical)' /tmp/t08-policy.json >/dev/null
done
after="$(mc stat --json local/argos-evidence/legacy-outside-prefix.txt | jq -c '{etag,versionID,size}')"
test "$before" = "$after"
echo 'PASS: exact legacy policies narrowed; preexisting object/version preserved'

# A custom policy is never silently overwritten, even when its name is managed.
jq '.Statement[1].Action += ["s3:DeleteObject"]' /policies/evidencias-write.json >/tmp/t08-unexpected-policy.json
mc admin policy create local argos-evidencias-write /tmp/t08-unexpected-policy.json >/dev/null
expect_init_failure 'differs from both approved versions'
mc admin policy create local argos-evidencias-write /policies/evidencias-write.json >/dev/null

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
