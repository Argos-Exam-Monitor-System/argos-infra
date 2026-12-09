#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
umask 077
t38_python=python3
if [[ -x .venv/bin/python ]]; then
  t38_python=.venv/bin/python
fi
exec "$t38_python" -B runner.py cleanup "$@"
