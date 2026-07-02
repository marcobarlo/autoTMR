# autoTMR Diversify — Reference

## Diversity triple examples (JWT parser)

| Version | Libraries | Algorithm | Design |
|---------|-----------|-----------|--------|
| v1 | stdlib `base64`, `json` | split-on-dot | procedural |
| v2 | `pyjwt` | library decode | thin wrapper |
| v3 | stdlib only | character scanner | state machine |

## Version README template

```markdown
# Version N — <component-id>

## Diversity choices
- Libraries: ...
- Algorithm: ...
- Design: ...

## Build
...

## Run
...

## Interface
Must match spec.md: ...
```

## Per-component diversity_count

Override in manifest:

```yaml
components:
  token-validator/signature-checker:
    diversity_count: 2
```
