#!/usr/bin/env bash
# Reference replica: upstream microservices-demo/payment logic at commit 791d88d
# (decline default = 100.00). NOT part of autoTMR-generated set — for bug comparison only.
set -euo pipefail
AMOUNT=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --amount) AMOUNT="${2:-}"; shift 2 ;;
    *) shift ;;
  esac
done
exec python3 - "$AMOUNT" <<'PY'
import json, sys
amount = float(sys.argv[1])
DECLINE = 100.0  # upstream default before PR #31
if amount == 0 or amount < 0:
    print(json.dumps({"error": "invalid_amount"}))
    sys.exit(1)
if amount <= DECLINE:
    print(json.dumps({"authorised": True, "message": "Payment authorised"}))
else:
    print(json.dumps({
        "authorised": False,
        "message": f"Payment declined: amount exceeds {DECLINE:.2f}",
    }))
PY
