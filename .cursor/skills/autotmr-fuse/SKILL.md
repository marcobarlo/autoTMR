---
name: autotmr-fuse
description: >-
  Configure and run autoTMR fusion runtime: wire interface.invoke in autotmr.yaml,
  add run.sh per version, run autotmr invoke and autotmr fusion-test. Use when
  autotmr status reports phase fuse, or when setting up TMR voting/checking logic.
---

# autoTMR Fuse

Configure runtime fusion (majority vote for 3+ replicas, pairwise compare for 2) and validate fused behavior.

## Prerequisites

- Leaf component has `spec.md`, `diversity-matrix.md`, `versions/vN/`, and `tests/contract.yaml`
- Per-version equivalence already verified via **autotmr-verify**

## Step 1 — Configure manifest

Add to `autotmr.yaml` for each leaf:

```yaml
components:
  my/component:
    diversity_count: 3
    fusion:
      disagreement: fault        # or use_primary
      timeout_seconds: 30
      compare_fields: null       # or [valid, error]
    interface:
      type: cli
      output_format: json
      invoke:
        template: "components/my/component/versions/{version}/run.sh"
        args:
          input_field: --input
```

**Disagreement policies:**

| Policy | Behavior |
|--------|----------|
| `fault` | No fused output on mismatch / no quorum (exit 1) |
| `use_primary` | Return v1 output with warning metadata (exit 1) |

## Step 2 — Add run.sh per version

Each `versions/vN/run.sh` must:

1. Accept CLI flags mapped in `interface.invoke.args`
2. Print a **JSON object** to stdout (component output fields only)
3. Use non-zero exit code on internal failure

Optional per-version override: `versions/vN/invoke.yaml` (see `templates/invoke.yaml`).

Make scripts executable: `chmod +x versions/vN/run.sh`

## Step 3 — Test single invocation

```bash
autotmr invoke --component my/component \
  --inputs '{"input_field":"value"}' \
  --format json
```

Review:

- `status`: `agreed` (all match), `majority` (3+ vote), or `fault`
- `fusion.disagreement`: true if replicas differed
- `replicas`: per-version ok/error

## Step 4 — Run fusion contract tests

```bash
autotmr fusion-test --component my/component
```

Runs every case in `tests/contract.yaml` through the **fusion layer** (not individual replicas).

## Step 5 — Validate

```bash
autotmr validate
autotmr status
```

Phase stays `fuse` until invoke is configured for all leaves. Warnings clear when `interface.invoke.template` is set.

## Completion criteria

- [ ] `interface.invoke` configured in manifest
- [ ] Executable `run.sh` for each version
- [ ] `autotmr invoke` returns agreed/majority for nominal inputs
- [ ] `autotmr fusion-test` passes all contract cases

See [reference.md](reference.md).
