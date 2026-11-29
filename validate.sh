#!/usr/bin/env bash
# Runs the local checks that do not require an AWS account.
set -Eeuo pipefail

PYTHON_BIN="${PYTHON_BIN:-python3}"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  PYTHON_BIN="python"
fi

"$PYTHON_BIN" -m compileall -q src
"$PYTHON_BIN" tests/test_local.py
grep -q '"Type": "Map"' infra/template.yaml
grep -q '"Type": "Choice"' infra/template.yaml
grep -q 'RecentLogsByLastModified' infra/template.yaml
grep -q 'DynamoDBThrottlingError' infra/template.yaml
echo 'Local validation passed: code, handlers, Map, Choice, GSI and Retry are present.'
