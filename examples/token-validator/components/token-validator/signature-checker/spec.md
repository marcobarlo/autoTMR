# Component Specification: token-validator/signature-checker

## Overview

Verifies HMAC signature of a JWT-like token against a shared secret.

## Functional Requirements

- FR-2: Verify signature

## Inputs

| Name | Type | Required | Constraints | Example |
|------|------|----------|-------------|---------|
| `token` | string | yes | three dot-separated segments | `"eyJhbG.a.b"` |
| `secret` | string | yes | HMAC key | `"my-secret"` |

## Outputs

| Name | Type | Required | Constraints | Example |
|------|------|----------|-------------|---------|
| `valid` | boolean | yes | | `true` |
| `error` | string | no | when valid=false | `"invalid_signature"` |

## Interface

**Type:** cli

```bash
signature-checker --token "eyJ.a.b" --secret "my-secret"
# stdout: {"valid": true}
```

## Acceptance Criteria

### Nominal conditions

- [ ] AC-1: Correct signature returns valid=true

### Edge cases

- [ ] EC-1: Wrong secret returns valid=false
- [ ] EC-2: Tampered token returns valid=false

## Dependencies

### Upstream

- `token-validator/parser` — optional; checker operates on raw token
