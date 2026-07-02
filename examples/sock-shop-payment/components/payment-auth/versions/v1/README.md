# payment-auth v1

Procedural Python implementation using stdlib only.

## Diversity

- **Language:** Python 3
- **Library:** stdlib (`json`)
- **Algorithm:** direct threshold comparison
- **Design:** procedural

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
