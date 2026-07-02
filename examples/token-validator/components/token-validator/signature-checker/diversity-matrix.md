# Diversity Matrix: token-validator/signature-checker

Target diversity count: **2**

| Version | Language | Library stack | Algorithm | Design pattern | Rationale |
|---------|----------|---------------|-----------|----------------|-----------|
| v1 | any | stdlib hmac/hashlib | HMAC-SHA256 compare | procedural | Baseline |
| v2 | any | third-party crypto/JWT lib | constant-time verify via library | functional pipeline | Different library and design |

## Differentiation Checklist

- [x] v1 vs v2: libraries differ
- [x] v1 vs v2: design pattern differs
- [x] Triples unique
