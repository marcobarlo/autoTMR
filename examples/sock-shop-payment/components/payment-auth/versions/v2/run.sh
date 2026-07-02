#!/usr/bin/env bash
# v2 — Bash/awk table-driven classification
set -euo pipefail

AMOUNT=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --amount) AMOUNT="${2:-}"; shift 2 ;;
    *) shift ;;
  esac
done

if [[ -z "$AMOUNT" ]]; then
  printf '%s\n' '{"error": "invalid_amount"}'
  exit 1
fi

# Table-driven: awk maps amount to decision category
CATEGORY=$(awk -v amt="$AMOUNT" '
BEGIN {
    if (amt !~ /^-?[0-9]+(\.[0-9]+)?$/) { print "invalid"; exit }
    if (amt + 0 <= 0) { print "invalid"; exit }
    if (amt + 0 <= 104.95) { print "authorised"; exit }
    print "declined"
}
')

case "$CATEGORY" in
  invalid)
    printf '%s\n' '{"error": "invalid_amount"}'
    exit 1
    ;;
  authorised)
    printf '%s\n' '{"authorised": true, "message": "Payment authorised"}'
    exit 0
    ;;
  declined)
    printf '%s\n' '{"authorised": false, "message": "Amount exceeds Sock Shop checkout limit of $104.95"}'
    exit 0
    ;;
esac
