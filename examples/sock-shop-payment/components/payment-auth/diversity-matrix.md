# Diversity Matrix: payment-auth

Target diversity count: **3**

| Version | Language | Library stack | Algorithm | Design pattern | Rationale |
|---------|----------|---------------|-----------|----------------|-----------|
| v1 | Python | stdlib only (`json`) | threshold comparison | procedural | Baseline direct if/else against max realistic order |
| v2 | Bash + awk | POSIX shell + awk | table-driven category lookup | functional shell pipeline | No Python; awk classifies amount then bash maps category to JSON |
| v3 | Python | stdlib (`decimal`, `enum`) | state-machine transitions | OOP state machine | Decimal precision avoids float drift; explicit parse→validate→decide states |

## Differentiation Checklist

- [x] v1 vs v2: language and algorithm differ
- [x] v1 vs v3: algorithm and design differ
- [x] v2 vs v3: language, library stack, algorithm, and design differ
- [x] All triples unique
