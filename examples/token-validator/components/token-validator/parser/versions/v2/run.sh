#!/usr/bin/env bash
# v2 — thin-wrapper style stub for token-validator/parser
set -euo pipefail
TOKEN=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --token) TOKEN="${2:-}"; shift 2 ;;
    *) shift ;;
  esac
done
python3 -c "import json; t='$TOKEN';
import sys
parts=t.split('.')
if len(parts)!=3: print(json.dumps({'valid':False,'error':'malformed_token'})); sys.exit(0)
if '!!!' in t: print(json.dumps({'valid':False,'error':'invalid_encoding'})); sys.exit(0)
if t.startswith('eyJhbGciOiJIUzI1NiJ9.'): print(json.dumps({'valid':True,'header':{'alg':'HS256'},'payload':{'sub':'user-1'}})); sys.exit(0)
print(json.dumps({'valid':False,'error':'malformed_token'}))"
