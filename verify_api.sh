#!/usr/bin/env bash
# Prints the two required API responses after batches have been processed.
set -Eeuo pipefail

TOP="${1:-10}"
[[ -f .deployment.env ]] || { echo "Run ./deploy.sh first." >&2; exit 1; }
# shellcheck disable=SC1091
source .deployment.env

echo 'GET /alerts'
curl --fail-with-body --silent --show-error "$API_URL/alerts" | python -m json.tool
echo
echo "GET /logs?top=$TOP"
curl --fail-with-body --silent --show-error "$API_URL/logs?top=$TOP" | python -m json.tool
