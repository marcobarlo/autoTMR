---
name: autotmr-orchestrate
description: >-
  Master workflow router for autoTMR projects. Reads project phase via autotmr status,
  routes to intake, decompose, design, diversify, verify, or fuse skills. Use when the user
  says run autoTMR, start TMR workflow, orchestrate diverse components, or continue
  the autoTMR pipeline.
---

# autoTMR Orchestrate

Route the user through the autoTMR workflow based on current project state.

## Prerequisites

- Project root contains or will contain `autotmr.yaml`
- CLI installed: `pip install -e .` from the autoTMR repo (or project with autotmr)

## Step 1 — Assess state

Run from project root:

```bash
autotmr status
autotmr validate
```

Read the **Phase** line from status output:

| Phase | Next skill | Action |
|-------|------------|--------|
| `intake` | autotmr-intake | Parse/refine system spec, scaffold project |
| `decompose` | autotmr-decompose | HLD + component tree |
| `diversify` | autotmr-diversify | Diverse implementations per leaf |
| `verify` | autotmr-verify | Contract tests + per-version equivalence |
| `fuse` | autotmr-fuse | Configure invoke, run fusion voting/checking |

If a composite component lacks `design.md` before diversification, route to **autotmr-design** first.

## Step 2 — Present checklist

Copy and track this checklist; update as phases complete:

```
autoTMR Progress:
- [ ] spec/system.md reviewed and questions resolved
- [ ] design/system-design.md approved
- [ ] all leaf components have spec.md (inputs/outputs)
- [ ] all leaf components have design.md (if needed)
- [ ] diversity-matrix.md filled for each leaf
- [ ] versions/ count matches diversity_count in autotmr.yaml
- [ ] tests/contract.yaml covers acceptance criteria
- [ ] all versions pass contract tests (nominal conditions)
- [ ] interface.invoke configured and run.sh present per version
- [ ] autotmr fusion-test passes for each leaf
```

## Step 3 — Route

Tell the user the current phase and **read the corresponding skill** before proceeding:

- `.cursor/skills/autotmr-intake/SKILL.md`
- `.cursor/skills/autotmr-decompose/SKILL.md`
- `.cursor/skills/autotmr-design/SKILL.md`
- `.cursor/skills/autotmr-diversify/SKILL.md`
- `.cursor/skills/autotmr-verify/SKILL.md`
- `.cursor/skills/autotmr-fuse/SKILL.md`

Do not skip phases. Use **AskQuestion** when the user must choose between valid next steps.

## Step 4 — Re-validate

After each phase, run:

```bash
autotmr validate
autotmr status
```

Report errors and warnings. Only mark checklist items complete when validation passes for that artifact.

## Reference

See [reference.md](reference.md) for folder layout and manifest conventions.
