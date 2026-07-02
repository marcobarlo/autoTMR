#!/usr/bin/env bash
set -euo pipefail
INPUT=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --input) INPUT="${2:-}"; shift 2 ;;
    *) shift ;;
  esac
done
exec python3 - "$INPUT" <<'PY'
import json, sys
print(json.dumps({"output_name": bool(sys.argv[1])}))
PY
