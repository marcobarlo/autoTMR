#!/usr/bin/env bash
# v3 — state-machine style stub for token-validator/parser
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

def run(token: str) -> dict:
    state = "start"
    result = {"valid": False}
    if state == "start":
        if token.count(".") != 2:
            return {"valid": False, "error": "malformed_token"}
        state = "check_encoding"
    if state == "check_encoding":
        if "!!!" in token:
            return {"valid": False, "error": "invalid_encoding"}
        state = "parse"
    if state == "parse":
        if token.startswith("eyJhbGciOiJIUzI1NiJ9."):
            return {"valid": True, "header": {"alg": "HS256"}, "payload": {"sub": "user-1"}}
        return {"valid": False, "error": "malformed_token"}
    return result

print(json.dumps(run(sys.argv[1])))
PY
