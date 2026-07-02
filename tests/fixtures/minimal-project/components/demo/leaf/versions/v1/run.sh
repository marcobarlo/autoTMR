#!/usr/bin/env bash
set -euo pipefail
INPUT=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --input) INPUT="${2:-}"; shift 2 ;;
    *) shift ;;
  esac
done
python3 -c "import json; i='$INPUT'; print(json.dumps({'output_name': bool(i)}))"
