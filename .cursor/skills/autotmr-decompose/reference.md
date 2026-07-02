# autoTMR Decompose — Reference

## Recursion pattern

```
components/
└── token-validator/           # composite
    ├── spec.md
    ├── parser/                # leaf
    │   ├── spec.md
    │   ├── diversity-matrix.md   (later)
    │   ├── versions/             (later)
    │   └── tests/                (later)
    └── signature-checker/     # leaf
        └── spec.md
```

## Decomposition heuristics

- Split at **interface boundaries** (clear inputs/outputs)
- Split where **independent diversity** adds value
- Keep **cohesive logic** together if splitting would force identical implementations

## AskQuestion triggers

- More than one reasonable cut for a subsystem
- Unclear whether a node is leaf or composite
- Cross-cutting concerns (logging, config) — shared vs per-component
