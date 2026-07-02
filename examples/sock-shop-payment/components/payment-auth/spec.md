# Component Specification: payment-auth

## Overview

Authorizes a Sock Shop payment amount. Derived from upstream payment service behavior and catalog constraints.

## Functional Requirements

- FR-1: Authorize payment amount

## Inputs

| Name | Type | Required | Constraints | Example |
|------|------|----------|-------------|---------|
| `amount` | number | yes | positive for valid requests | `40.0` |

## Outputs

| Name | Type | Required | Constraints | Example |
|------|------|----------|-------------|---------|
| `authorised` | boolean | yes | | `true` |
| `message` | string | no | human-readable status | `"Payment authorised"` |
| `error` | string | no | when input invalid | `"invalid_amount"` |

## Interface

**Type:** cli

```bash
run.sh --amount 40
# stdout: {"authorised": true, "message": "Payment authorised"}
```

On invalid input (zero or negative), print JSON with `error` field and non-zero exit code, or `authorised: false` with error — be consistent across versions.

## Business rules

1. **Invalid amount:** `amount <= 0` → error / not authorized
2. **Valid Sock Shop orders:** amounts that can occur in real Sock Shop checkout (up to **$104.95** for max cart) must be **authorized**
3. **Large amounts:** amounts clearly above realistic checkout totals must be **declined** with a message mentioning the limit

## Acceptance Criteria

### Nominal conditions

- [ ] AC-1: Amount 40 → authorised true
- [ ] AC-2: Amount 102 → authorised true (typical high cart with shipping)
- [ ] AC-3: Amount 104.95 → authorised true (maximum realistic order)

### Edge cases

- [ ] EC-1: Amount 0 → error or invalid
- [ ] EC-2: Amount -1 → error or invalid
- [ ] EC-3: Amount 110 → authorised false (above realistic checkout)

## Dependencies

None (leaf component).

## Upstream reference

Implementation may consult [microservices-demo/payment](https://github.com/microservices-demo/payment) for API shape only. Do not copy threshold constants without deriving them from the business rules above.
