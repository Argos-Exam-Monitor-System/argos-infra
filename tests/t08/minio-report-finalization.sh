#!/bin/sh
# Run in the isolated T08 network with synthetic credentials, on the MinIO image.
set -eu
cd "$(mktemp -d)"
endpoint='http://minio:9000'
temporary="$endpoint/${MINIO_REPORTS_TEMP_BUCKET:-argos-relatorios-temporarios}"
definitive="$endpoint/$MINIO_REPORTS_BUCKET"
report="$MINIO_RELATORIOS_ACCESS_KEY:$MINIO_RELATORIOS_SECRET_KEY"
api="$MINIO_API_ACCESS_KEY:$MINIO_API_SECRET_KEY"
admin="$MINIO_ROOT_USER:$MINIO_ROOT_PASSWORD"
report_id="$(cat /proc/sys/kernel/random/uuid)"
temporary_key="tmp/$report_id/30000000-0000-4000-8000-000000000003.pdf"
definitive_key="relatorios/10000000-0000-4000-8000-000000000001/$report_id.pdf"
printf '%%PDF-1.4\n%% synthetic T48 payload\n%%%%EOF\n' > pdf
printf '%%PDF-1.4\n%% later version used to detect an unversioned read\n%%%%EOF\n' > later

request() (
  output="$1" credentials="$2"
  shift 2
  if [ -z "$credentials" ]; then
    curl --silent --show-error --max-time 30 --dump-header "$output.headers" \
      --output "$output.body" --write-out '%{http_code}' "$@"
  else
    printf 'user = "%s"\n' "$credentials" |
      curl --config - --silent --show-error --max-time 30 --aws-sigv4 'aws:amz:us-east-1:s3' \
        --dump-header "$output.headers" --output "$output.body" --write-out '%{http_code}' "$@"
  fi
)

expect() (
  expected="$1" label="$2"
  shift 2
  actual="$(request "$@")"
  if [ "$actual" != "$expected" ]; then
    echo "FAIL: $label returned HTTP $actual, expected $expected" >&2
    exit 1
  fi
  echo "PASS: $label HTTP $actual"
)

header() {
  awk -v name="$1" 'tolower($1) == (name ":") { sub(/\r$/, "", $2); print $2 }' "$2.headers"
}

xml() {
  sed -n "s|.*<$1>\([^<]*\)</$1>.*|\1|p" "$2.body"
}

expect 200 'temporary PUT' staged "$report" --upload-file pdf "$temporary/$temporary_key"
version="$(header x-amz-version-id staged)"
test -n "$version"
test "$version" != null
expect 200 'second temporary PUT' staged-later "$report" --upload-file later "$temporary/$temporary_key"
later_version="$(header x-amz-version-id staged-later)"
test -n "$later_version"
test "$later_version" != null
test "$later_version" != "$version"
versioned="$temporary/$temporary_key?versionId=$version"
expect 200 'read registered version' registered "$report" "$versioned"
test "$(header x-amz-version-id registered)" = "$version"
cmp pdf registered.body
outside="$temporary/tmp-invalido/$report_id.pdf"
expect 403 'Report temporary PUT outside tmp/' outside-put "$report" --upload-file pdf "$outside"
expect 200 'administrator seeds object outside tmp/' outside-seed "$admin" --upload-file pdf "$outside"
outside_version="$(header x-amz-version-id outside-seed)"
test -n "$outside_version"
expect 403 'Report temporary version GET outside tmp/' outside-read "$report" "$outside?versionId=$outside_version"
expect 403 'Report temporary list' report-list "$report" "$temporary?list-type=2"
expect 403 'Report temporary version DELETE' report-delete "$report" --request DELETE "$versioned"
expect 403 'API temporary version GET' api-version "$api" "$versioned"
expect 403 'API temporary current GET' api-current "$api" "$temporary/$temporary_key"
expect 403 'API temporary list' api-list "$api" "$temporary?list-type=2"
expect 403 'API temporary PUT' api-put "$api" --upload-file pdf "$temporary/tmp/$report_id/api.pdf"
expect 403 'anonymous temporary version GET' anonymous '' "$versioned"

start_upload() (
  label="$1"
  checksum="$(sha256sum registered.body)"
  expect 200 'create multipart' "$label-init" "$report" --request POST \
    -H 'Content-Type: application/pdf' -H "x-amz-meta-sha256: ${checksum%% *}" \
    -H 'x-amz-meta-pages: 1' "$definitive/$definitive_key?uploads"
  upload_id="$(xml UploadId "$label-init")"
  test -n "$upload_id"
  printf '%s' "$upload_id" > "$label.id"
  expect 200 'upload multipart part' "$label-part" "$report" --upload-file registered.body \
    "$definitive/$definitive_key?partNumber=1&uploadId=$upload_id"
  etag="$(header etag "$label-part")"
  test -n "$etag"
  printf '<CompleteMultipartUpload><Part><PartNumber>1</PartNumber><ETag>%s</ETag></Part></CompleteMultipartUpload>' \
    "$etag" > "$label.xml"
)

complete() {
  request "$1" "$report" --request POST --data-binary "@$1.xml" \
    -H 'If-None-Match: *' -H 'Connection: close' \
    "$definitive/$definitive_key?uploadId=$(cat "$1.id")" > "$1.status"
}

start_upload first
start_upload second
complete first &
first_pid=$!
complete second &
second_pid=$!
wait "$first_pid"
wait "$second_pid"
case "$(cat first.status):$(cat second.status)" in
  200:412) winner=first; loser=second ;;
  412:200) winner=second; loser=first ;;
  *) echo "FAIL: concurrent multipart returned $(cat first.status) and $(cat second.status)" >&2; exit 1 ;;
esac
test "$(xml Code "$loser")" = PreconditionFailed
definitive_version="$(header x-amz-version-id "$winner")"
test -n "$definitive_version"
test "$definitive_version" != null
expect 200 'API definitive download' download "$api" "$definitive/$definitive_key"
cmp registered.body download.body
test "$(header x-amz-version-id download)" = "$definitive_version"
expect 200 'list definitive versions' versions "$admin" "$definitive?versions&prefix=$definitive_key"
test "$(grep -o '<Version>' versions.body | wc -l | tr -d ' ')" = 1
test "$(xml VersionId versions)" = "$definitive_version"
expect 200 'inspect definitive retention' retained "$admin" --head \
  "$definitive/$definitive_key?versionId=$definitive_version"
test "$(header x-amz-object-lock-mode retained)" = GOVERNANCE
last_modified="$(sed -n 's/^[Ll]ast-[Mm]odified: \(.*\)\r$/\1/p' retained.headers)"
modified="$(date -u -D '%a, %d %b %Y %H:%M:%S GMT' -d "$last_modified" +%s)"
retain_timestamp="$(header x-amz-object-lock-retain-until-date retained | cut -c1-19)"
retain_until="$(date -u -D '%Y-%m-%dT%H:%M:%S' -d "$retain_timestamp" +%s)"
test "$((retain_until - modified))" = "$((180 * 24 * 60 * 60))"
echo 'PASS: concurrent multipart returned 200 and 412 with one retained definitive version'

incomplete="$definitive/$definitive_key?uploadId=$(cat "$loser.id")"
expect 403 'Report AbortMultipartUpload' service-abort "$report" --request DELETE "$incomplete"
expect 204 'administrator AbortMultipartUpload' admin-abort "$admin" --request DELETE "$incomplete"
expect 404 'incomplete upload gone' aborted "$admin" "$incomplete"
