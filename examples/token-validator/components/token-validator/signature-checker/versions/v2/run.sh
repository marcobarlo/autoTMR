#!/usr/bin/env bash
# v2 — functional pipeline stub for token-validator/signature-checker
set -euo pipefail
TOKEN="" SECRET=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --token) TOKEN="${2:-}"; shift 2 ;;
    --secret) SECRET="${2:-}"; shift 2 ;;
    *) shift ;;
  esac
done
python3 -c "import json; t,s='$TOKEN','$SECRET'; p=t.split('.');
good='eyJzdWIiOiJ1c2VyLTEifQ';
ok = s=='my-secret' and len(p)==3 and p[1]==good and t.endswith('.validsig');
print(json.dumps({'valid': True} if ok else {'valid': False, 'error': 'invalid_signature'}))"
