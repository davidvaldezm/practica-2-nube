#!/usr/bin/env bash
# Sends OpenSSH log lines to S3 in approximately 1 KiB batches.
set -Eeuo pipefail

INTERVAL_SECONDS="${1:-}"
LOG_FILE="${LOG_FILE:-logs/OpenSSH-demo.log}"
BATCH_BYTES="${BATCH_BYTES:-1024}"

if [[ ! "$BATCH_BYTES" =~ ^[0-9]+$ ]] || (( BATCH_BYTES < 1 )); then
  echo "BATCH_BYTES must be a positive integer" >&2
  exit 1
fi

if [[ ! "$INTERVAL_SECONDS" =~ ^[0-9]+$ ]] || (( INTERVAL_SECONDS < 30 )); then
  echo "Usage: ./start_logging.sh SECONDS (SECONDS must be at least 30)" >&2
  exit 1
fi
if [[ ! -f .deployment.env ]]; then
  echo "Missing .deployment.env. Run ./deploy.sh first." >&2
  exit 1
fi
if [[ ! -f "$LOG_FILE" ]]; then
  echo "Log file not found: $LOG_FILE" >&2
  exit 1
fi

# shellcheck disable=SC1091
source .deployment.env
TMP_BATCH="$(mktemp)"
trap 'rm -f "$TMP_BATCH"' EXIT
CURRENT_BYTES=0
BATCH_NUMBER=0

send_batch() {
  [[ "$CURRENT_BYTES" -gt 0 ]] || return 0
  BATCH_NUMBER=$((BATCH_NUMBER + 1))
  KEY="batches/$(date -u +%Y%m%dT%H%M%SZ)-$(printf '%03d' "$BATCH_NUMBER").log"
  aws s3 cp "$TMP_BATCH" "s3://$LOG_BUCKET/$KEY" --region "$AWS_REGION"
  echo "Uploaded batch $BATCH_NUMBER (${CURRENT_BYTES} bytes): s3://$LOG_BUCKET/$KEY"
  : > "$TMP_BATCH"
  CURRENT_BYTES=0
}

while IFS= read -r line || [[ -n "$line" ]]; do
  LINE_BYTES="$(printf '%s\n' "$line" | wc -c | tr -d ' ')"
  if (( CURRENT_BYTES > 0 && CURRENT_BYTES + LINE_BYTES > BATCH_BYTES )); then
    send_batch
    echo "Waiting ${INTERVAL_SECONDS}s before next batch..."
    sleep "$INTERVAL_SECONDS"
  fi
  printf '%s\n' "$line" >> "$TMP_BATCH"
  CURRENT_BYTES=$((CURRENT_BYTES + LINE_BYTES))
done < "$LOG_FILE"

send_batch
echo "Finished sending $BATCH_NUMBER batches."
