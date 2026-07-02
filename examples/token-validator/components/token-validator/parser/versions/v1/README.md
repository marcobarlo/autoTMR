# Version 1 — token-validator/parser

## Diversity choices

- Libraries: standard library only (base64, json)
- Algorithm: split on `.` then decode
- Design: procedural script

## Run

```bash
# Implement: read --token arg, print JSON to stdout
./run.sh --token "eyJhbGci.a.b"
```

Interface must match `spec.md`.
