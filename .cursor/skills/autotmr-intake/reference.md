# autoTMR Intake — Reference

## Spec quality checklist

Each functional requirement should include:

- Unique ID (FR-N)
- Description
- Priority (Must / Should / Could)
- At least one acceptance criterion (checkbox)

## AskQuestion examples

- "Default diversity count for all leaf components?" → 2 / 3 / configurable per component
- "Primary external interface?" → CLI / HTTP API / library module
- "Is FR-3 in scope for v1?" → yes / no / defer

## CLI

```bash
autotmr init --spec path/to/spec.md
autotmr status -C .
```
