# System Design: Token Validator

## Architecture Overview

```mermaid
flowchart LR
    Input[token + secret] --> Parser[parser]
    Parser --> SigCheck[signature-checker]
    SigCheck --> Output[valid + metadata]
```

## Component Decomposition

| Component ID | Name | Type | Description |
|--------------|------|------|-------------|
| `token-validator/parser` | Parser | leaf | Split and decode token parts |
| `token-validator/signature-checker` | Signature Checker | leaf | Verify HMAC signature |

## Data Flow

1. Raw token string enters parser
2. Parser outputs header, payload JSON, and parse validity
3. Signature checker receives token + secret, outputs signature validity

## Decomposition Rationale

Parsing and signature verification are independent failure domains — diverse implementations of each reduce correlated defects.
