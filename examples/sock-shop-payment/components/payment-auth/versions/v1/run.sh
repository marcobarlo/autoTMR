#!/usr/bin/env bash
# v1 — procedural Python (stdlib only)
set -euo pipefail

AMOUNT=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --amount) AMOUNT="${2:-}"; shift 2 ;;
    *) shift ;;
  esac
done

exec python3 - "$AMOUNT" <<'PY'
import json
import sys

MAX_REALISTIC_ORDER = 104.95

def authorize(amount_raw: str) -> tuple[dict, int]:
    try:
        amount = float(amount_raw)
    except (TypeError, ValueError):
        return {"error": "invalid_amount"}, 1

    if amount <= 0:
        return {"error": "invalid_amount"}, 1

    if amount <= MAX_REALISTIC_ORDER:
        return {"authorised": True, "message": "Payment authorised"}, 0

    return {
        "authorised": False,
        "message": f"Amount exceeds Sock Shop checkout limit of ${MAX_REALISTIC_ORDER:.2f}",
    }, 0

result, code = authorize(sys.argv[1])
print(json.dumps(result))
sys.exit(code)
PY
