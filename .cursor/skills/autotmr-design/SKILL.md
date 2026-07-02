---
name: autotmr-design
description: >-
  Write component-level design documents for autoTMR components before diversification.
  Defines interfaces, internal structure, and updates autotmr.yaml. Use when a component
  needs design.md before implementation, or when refining interfaces between subcomponents.
---

# autoTMR Design

Create detailed design for a component before diverse implementation.

## When to use

- Composite component needs internal structure documented
- Leaf component has complex logic requiring design choices before coding
- Interface between components is ambiguous
- User explicitly requests design review

Skip for trivial leaf components where `spec.md` is sufficient — proceed to diversify.

## Step 1 — Read component context

- Parent system design: `design/system-design.md`
- Component spec: `components/<id>/spec.md`
- Child specs if composite
- Manifest entry in `autotmr.yaml`

## Step 2 — AskQuestion for design choices

When multiple designs satisfy the spec, use **AskQuestion**:

- Algorithm families (e.g. regex vs parser combinator vs state machine)
- Error handling strategy (fail-fast vs result type)
- State management (stateless vs cached)

Record the user's choices; they inform the diversity matrix later.

## Step 3 — Write design.md

Create `components/<id>/design.md`:

```markdown
# Component Design: <id>

## Purpose
## Internal structure
## Algorithms and data structures
## Interface contract (must match spec.md)
## Error handling
## Dependencies
## Design decisions
| Decision | Choice | Alternatives considered |
## Open items
```

Ensure **Interface contract** matches `spec.md` inputs/outputs exactly.

## Step 4 — Update manifest interface

Sync `autotmr.yaml` interface block with spec:

```yaml
components:
  my/component:
    interface:
      type: cli
      inputs: [field_a, field_b]
      outputs: [result, error]
```

## Step 5 — Validate

```bash
autotmr validate
```

## Completion criteria

- [ ] `design.md` exists for targeted component(s)
- [ ] Interface in design matches spec.md
- [ ] Manifest interface fields updated
- [ ] Open design items resolved or tracked

## Next step

**autotmr-diversify** for leaf components with approved design.

See [reference.md](reference.md).
