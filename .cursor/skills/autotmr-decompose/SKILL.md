---
name: autotmr-decompose
description: >-
  Decompose an autoTMR system into a hierarchical component tree with high-level design,
  nested folders, and spec.md per component. Use when autotmr status reports phase decompose,
  or when creating subcomponents from a system specification.
---

# autoTMR Decompose

Produce high-level design and a recursive component hierarchy from `spec/system.md`.

## Step 1 — Read inputs

- `spec/system.md` — functional requirements
- `autotmr.yaml` — diversity defaults
- `design/system-design.md` — update or create

## Step 2 — High-level design

Write or update `design/system-design.md` using template `templates/system-design.md`:

- Architecture overview (mermaid diagram)
- Component decomposition table
- Data flow between components
- Decomposition rationale

Use **AskQuestion** when multiple valid decomposition strategies exist. Present 2–3 options with trade-offs.

## Step 3 — Create component tree

For each component in the decomposition table:

```
components/<component-id>/
├── spec.md          # required for every node
└── <child-id>/      # nested for composite components
```

**Component ID rules:** lowercase, hyphen-separated path (e.g. `token-validator/parser`).

### Composite vs leaf

- **Composite:** has child component directories; may omit `versions/` and `tests/contract.yaml`
- **Leaf:** no child components; will need diversity matrix and versions later

Ask the user to confirm leaf boundaries before creating deep trees.

## Step 4 — Write component specs

For **every** component node (composite and leaf), create `spec.md` from `templates/component-spec.md`:

Required sections:

- Functional Requirements (derived from system FRs)
- **Inputs** table with named fields
- **Outputs** table with named fields
- Interface type (function | cli | http | module)
- Acceptance Criteria
- Dependencies (upstream/downstream component IDs)

Input/output field names must be stable — contract tests reference them.

## Step 5 — Register in manifest

Add each leaf to `autotmr.yaml`:

```yaml
components:
  token-validator/parser:
    diversity_count: 3
    interface:
      type: cli
      inputs: [token]
      outputs: [header, payload, valid]
```

## Step 6 — Validate

```bash
autotmr validate
autotmr status
```

## Completion criteria

- [ ] `design/system-design.md` complete with decomposition table
- [ ] Every component in table has folder + `spec.md`
- [ ] Every leaf has inputs/outputs tables populated
- [ ] Leaf components registered in `autotmr.yaml`

## Next step

- Composite components needing detailed design → **autotmr-design**
- Leaf components ready for implementation → **autotmr-diversify**

See [reference.md](reference.md) for recursion rules.
