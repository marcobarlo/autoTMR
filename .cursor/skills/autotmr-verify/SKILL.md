---
name: autotmr-verify
description: >-
  Verify behavioral equivalence across diverse autoTMR component versions using shared
  contract tests. Writes tests/contract.yaml, language-specific runners, and reports
  pass/fail per version. Use when autotmr status reports phase verify, or when validating
  TMR component equivalence under nominal conditions.
---

# autoTMR Verify

Ensure all diverse implementations behave identically under nominal conditions.

## Step 1 — Review contract

Read:

- `components/<id>/spec.md` — acceptance criteria, I/O fields
- `components/<id>/tests/contract.yaml` — shared test vectors

Create or extend contract from `templates/contract.yaml`. Every acceptance criterion needs at least one test case.

### Contract format

```yaml
component: <component-id>
cases:
  - name: descriptive_name
    description: Maps to AC-N or EC-N
    inputs:
      field_name: value
    expected_outputs:
      field_name: expected_value
```

Input/output keys must match `spec.md` tables.

## Step 2 — AskQuestion for coverage gaps

If acceptance criteria lack test cases, ask which edge cases to prioritize before running.

## Step 3 — Write test runner instructions

Create or update `components/<id>/tests/README.md`:

```markdown
# Contract Tests: <id>

## Contract file
tests/contract.yaml

## Run per version
### v1
<command to invoke v1 with contract inputs and compare outputs>

### v2
...
```

For **CLI interfaces**, document exact commands. Example:

```bash
./versions/v1/run.sh --input "value"
# compare JSON stdout to expected_outputs
```

## Step 4 — Execute tests

Run each version against every contract case. Record:

| Case | v1 | v2 | v3 |
|------|----|----|-----|
| nominal | pass/fail | ... | ... |

Report mismatches with actual vs expected output.

## Step 5 — Fix or document

- **Implementation bug:** fix the failing version
- **Ambiguous spec:** update spec.md and contract together; use AskQuestion
- **Known divergence:** not allowed for nominal cases — all versions must pass

## Step 6 — Validate project

```bash
autotmr validate
autotmr status
```

## Completion criteria

- [ ] Contract covers all nominal acceptance criteria
- [ ] All versions pass all contract cases
- [ ] `tests/README.md` documents how to re-run
- [ ] Equivalence report shared with user

## CLI-only helper (optional)

For CLI components, a shell loop can run contract cases:

```bash
# Pseudocode — adapt per project
for case in cases; do
  output=$(invoke_version v1 with inputs)
  assert output matches expected_outputs
done
```

## Next step

When all leaves pass per-version tests → **autotmr-fuse** to configure and run `autotmr invoke` / `autotmr fusion-test`.

For fused contract testing:

```bash
autotmr fusion-test --component <component-id>
```

See [reference.md](reference.md).
