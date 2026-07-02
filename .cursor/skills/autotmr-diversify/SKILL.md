---
name: autotmr-diversify
description: >-
  Generate diverse implementations for autoTMR leaf components. Fills diversity-matrix.md,
  creates versions/v1..vN with different libraries, algorithms, and design patterns.
  Use when autotmr status reports phase diversify, or when implementing redundant component versions.
---

# autoTMR Diversify

Implement N diverse versions of each leaf component to reduce common-cause failures.

## Prerequisites

- Leaf `spec.md` complete with inputs/outputs
- `design.md` exists if component is non-trivial
- `diversity_count` set in `autotmr.yaml` (default 3)

## Step 1 — Plan diversity

Create or update `components/<id>/diversity-matrix.md` from `templates/diversity-matrix.md`.

For each version v1..vN, assign **unique** combinations across:

| Axis | Examples |
|------|----------|
| Library stack | stdlib only / PyJWT / jose / hand-rolled |
| Algorithm | recursive descent / regex / table-driven |
| Design pattern | procedural / functional / OOP state machine |

**Rule:** No two versions share the same (library + algorithm + design) triple unless documented in **Unavoidable Similarities**.

Use **AskQuestion** to confirm language per version (language-agnostic projects may mix languages).

## Step 2 — Create version directories

```bash
mkdir -p components/<id>/versions/v{1..N}
```

Each version gets:

- Implementation source files (language of user's choice)
- `README.md` with build, run, and interface invocation instructions

## Step 3 — Implement versions

Each version MUST:

1. Implement the **same interface** defined in `spec.md`
2. Accept the same inputs and produce the same output field names
3. Differ from other versions on at least one diversity axis
4. Document its diversity choices in its README

Do not copy-paste one implementation with trivial renames — that defeats the purpose.

## Step 4 — Verify structure

```bash
autotmr validate
autotmr status
```

Version count must match `diversity_count` (warnings if not).

## Step 5 — Stub contract tests

If `tests/contract.yaml` missing, create from `templates/contract.yaml` covering all acceptance criteria from `spec.md`.

## Completion criteria

- [ ] `diversity-matrix.md` filled with unique triples per version
- [ ] `versions/v1..vN/` exist with README each
- [ ] Each version implements spec interface
- [ ] Matrix checklist items checked

## Next step

**autotmr-verify** — run contract tests across all versions.

See [reference.md](reference.md) for diversity examples.
