---
name: autotmr-intake
description: >-
  Intake phase for autoTMR: read spec/system.md, ask clarifying questions via AskQuestion,
  scaffold project with autotmr init, and resolve open questions. Use when starting a new
  autoTMR project, refining a system specification, or when autotmr status reports phase intake.
---

# autoTMR Intake

Transform a user's system specification into a refined, scaffolded autoTMR project.

## Step 1 — Initialize or locate project

If `autotmr.yaml` is missing:

```bash
autotmr init --spec spec/system.md
```

If the user provides a spec file elsewhere, copy it to `spec/system.md` first.

## Step 2 — Read system spec

Read `spec/system.md` completely. Extract:

- Functional requirements (FR-*)
- Non-functional requirements
- Constraints and out-of-scope items
- Open questions

## Step 3 — Clarify with AskQuestion

Use **AskQuestion** for ambiguities before decomposition. Ask about:

1. **Scope boundaries** — what is in vs out of scope
2. **Interface style** — CLI, HTTP, library module (language chosen later)
3. **Reliability target** — default diversity count (3) or per-component overrides
4. **Unresolved open questions** in the spec

Do not guess on decomposition boundaries here; that is the decompose phase.

## Step 4 — Update spec

After user answers:

- Resolve or remove answered items from **Open Questions**
- Add missing acceptance criteria to FR sections
- Ensure each FR has testable acceptance criteria

## Step 5 — Update manifest

Edit `autotmr.yaml` if the user specified non-default `diversity_count` or early component hints:

```yaml
version: "1"
defaults:
  diversity_count: 3
components: {}
```

## Step 6 — Validate

```bash
autotmr validate
autotmr status
```

Phase should remain `intake` until `design/system-design.md` exists, or advance to `decompose` if design stub exists but is empty.

## Completion criteria

- [ ] `spec/system.md` has no blocking open questions
- [ ] All FR items have acceptance criteria
- [ ] `autotmr.yaml` reflects user diversity preferences
- [ ] Project scaffold exists (`spec/`, `design/`, `components/`)

## Next step

Hand off to **autotmr-decompose** (via autotmr-orchestrate).

## Templates

Copy from repo `templates/system-spec.md` when creating new specs. See [reference.md](reference.md).
