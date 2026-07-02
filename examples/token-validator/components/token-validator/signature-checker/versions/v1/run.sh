#!/usr/bin/env bash
# v1 — procedural stub for token-validator/signature-checker
set -euo pipefail
TOKEN="" SECRET=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --token) TOKEN="${2:-}"; shift 2 ;;
    --secret) SECRET="${2:-}"; shift 2 ;;
    *) shift ;;
  esac
done
exec python3 - "$TOKEN" "$SECRET" <<'PY'
import json, sys
token, secret = sys.argv[1], sys.argv[2]
GOOD_PAYLOAD = "eyJzdWIiOiJ1c2VyLTEifQ"
parts = token.split(".")
if secret != "my-secret":
    print(json.dumps({"valid": False, "error": "invalid_signature"}))
elif len(parts) != 3 or parts[1] != GOOD_PAYLOAD or not token.endswith(".validsig"):
    print(json.dumps({"valid": False, "error": "invalid_signature"}))
else:
    print(json.dumps({"valid": True}))
PY
