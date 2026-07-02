# Diversity Matrix: token-validator/parser

Target diversity count: **3**

| Version | Language | Library stack | Algorithm | Design pattern | Rationale |
|---------|----------|---------------|-----------|----------------|-----------|
| v1 | any | stdlib only | split-on-dot + decode | procedural | Baseline |
| v2 | any | third-party JWT/base64 lib | library decode | thin wrapper | Different library |
| v3 | any | stdlib only | character scanner FSM | state machine | Different algorithm and design |

## Differentiation Checklist

- [x] v1 vs v2: libraries differ
- [x] v1 vs v3: algorithm differs
- [x] v2 vs v3: algorithm and design differ
- [x] All triples unique
