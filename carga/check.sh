#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
for script in ./*.sh; do
  bash -n "$script"
done
if command -v shellcheck >/dev/null; then
  shellcheck ./*.sh
fi
python3 -B -m unittest discover -s tests -v
env -i PATH="$PATH" K6_NO_USAGE_REPORT=true k6 inspect workload.js > /dev/null
env -i PATH="$PATH" K6_NO_USAGE_REPORT=true k6 run --quiet tests/vector.js
