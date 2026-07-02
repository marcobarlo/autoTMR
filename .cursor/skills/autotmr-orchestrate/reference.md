# autoTMR Orchestrate — Reference

## Project layout

```
<project>/
├── autotmr.yaml
├── spec/system.md
├── design/system-design.md
└── components/
    └── <component-id>/
        ├── spec.md
        ├── design.md
        ├── diversity-matrix.md
        ├── versions/v1..vN/
        └── tests/contract.yaml
```

## Manifest defaults

```yaml
version: "1"
defaults:
  diversity_count: 3
components:
  my/leaf:
    diversity_count: 2
```

## Phase detection

The CLI `autotmr status` command reports the current phase based on which artifacts exist and whether leaf components are fully diversified.
