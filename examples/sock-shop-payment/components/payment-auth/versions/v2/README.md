# payment-auth v2

Bash + awk table-driven implementation (no Python).

## Diversity

- **Language:** Bash + awk
- **Library:** POSIX shell, awk
- **Algorithm:** table-driven category classification
- **Design:** functional shell pipeline

## Run

```bash
./run.sh --amount 40
```

## Manual test outputs

| Amount | Output |
|--------|--------|
| 40 | `{"authorised": true, "message": "Payment authorised"}` |
| 102 | `{"authorised": true, "message": "Payment authorised"}` |
| 110 | `{"authorised": false, "message": "Amount exceeds Sock Shop checkout limit of $104.95"}` |
