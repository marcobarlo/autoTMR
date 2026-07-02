# Version 1 — token-validator/signature-checker

## Diversity choices

- Libraries: stdlib `hmac`, `hashlib`
- Algorithm: HMAC-SHA256, constant-time compare
- Design: procedural

## Run

```bash
./run.sh --token "..." --secret "my-secret"
```
