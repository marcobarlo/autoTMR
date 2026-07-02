# payment-auth v3

OOP state machine using Python `Decimal` for amount handling.

## Diversity

- **Language:** Python 3
- **Library:** stdlib (`decimal`, `enum`, `json`)
- **Algorithm:** state-machine transitions (parse → validate → decide)
- **Design:** OOP state machine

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
