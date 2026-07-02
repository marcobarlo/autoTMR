# Version 2 — token-validator/signature-checker

## Diversity choices

- Libraries: third-party JWT/crypto library
- Algorithm: library verify path
- Design: functional pipeline (parse → verify → format)

## Run

```bash
./run.sh --token "..." --secret "my-secret"
```
