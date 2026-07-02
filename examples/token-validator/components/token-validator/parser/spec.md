# Component Specification: token-validator/parser

## Overview

Parses a JWT-like token into header and payload components.

## Functional Requirements

- FR-1: Parse token structure

## Inputs

| Name | Type | Required | Constraints | Example |
|------|------|----------|-------------|---------|
| `token` | string | yes | three dot-separated segments | `"eyJhbG.a.b"` |

## Outputs

| Name | Type | Required | Constraints | Example |
|------|------|----------|-------------|---------|
| `header` | object | no | decoded JSON | `{"alg":"HS256"}` |
| `payload` | object | no | decoded JSON | `{"sub":"user-1"}` |
| `valid` | boolean | yes | | `true` |
| `error` | string | no | when valid=false | `"malformed_token"` |

## Interface

**Type:** cli

```bash
parser --token "eyJhbGci.a.b"
# stdout: {"header":{...},"payload":{...},"valid":true}
```

## Acceptance Criteria

### Nominal conditions

- [ ] AC-1: Valid three-part base64url token returns header, payload, valid=true

### Edge cases

- [ ] EC-1: Token with wrong segment count returns valid=false, error set
- [ ] EC-2: Invalid base64 returns valid=false

## Dependencies

### Downstream

- `token-validator/signature-checker` — consumes parsed token context
