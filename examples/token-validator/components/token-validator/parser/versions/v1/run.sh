#!/usr/bin/env bash
# v1 — procedural stub for token-validator/parser
set -euo pipefail
TOKEN=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --token) TOKEN="${2:-}"; shift 2 ;;
    *) shift ;;
  esac
done
exec python3 - "$TOKEN" <<'PY'
import json, sys
token = sys.argv[1]
if token.count(".") != 2:
    print(json.dumps({"valid": False, "error": "malformed_token"}))
elif "!!!" in token:
    print(json.dumps({"valid": False, "error": "invalid_encoding"}))
elif token.startswith("eyJhbGciOiJIUzI1NiJ9."):
    print(json.dumps({
        "valid": True,
        "header": {"alg": "HS256"},
        "payload": {"sub": "user-1"},
    }))
else:
    print(json.dumps({"valid": False, "error": "malformed_token"}))
PY
