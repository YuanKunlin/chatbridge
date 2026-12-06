#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PY="${PYTHON:-python3}"
if [[ -x "$ROOT/engine/.venv/bin/python" ]]; then
  PY="$ROOT/engine/.venv/bin/python"
fi

if ! "$PY" -c "import pytest" >/dev/null 2>&1; then
  echo "pytest not installed in $PY; run: $PY -m pip install pytest" >&2
  exit 1
fi

echo "== export-only CLI =="
"$PY" "$ROOT/chatbridge/export_history.py" --help >/dev/null

echo "== engine tests =="
PYTHONPATH="$ROOT/engine/src" "$PY" -m pytest -q "$ROOT/engine/tests"

echo "== chatbridge tests =="
cd "$ROOT/chatbridge"
"$PY" -m unittest discover -s tests -p 'test_*.py'

echo "== adapter tests =="
for suite in adapters/wechat/tests adapters/qq/tests adapters/email/tests; do
  PYTHONPATH="$ROOT/chatbridge" "$PY" -m unittest discover -s "$ROOT/chatbridge/$suite" -p 'test_*.py'
done

echo "== sample contract =="
"$PY" core/validate_spool.py spool-dev/sample --strict
