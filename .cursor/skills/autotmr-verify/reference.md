# autoTMR Verify — Reference

## Nominal vs non-nominal

Contract tests prove **nominal** equivalence. Fault injection and adversarial testing are out of v1 scope.

## Equivalence report template

```markdown
# Equivalence Report: <component-id>
Date: ...
Contract cases: N

| Case | v1 | v2 | v3 |
|------|----|----|-----|
| valid_input | PASS | PASS | PASS |

Summary: ALL PASS / N FAILURES
```

## Cross-version output comparison

Outputs must match **exactly** on field names and values for nominal cases. Order of JSON keys may vary; compare semantically.

## Updating contracts

When spec changes:

1. Update spec.md acceptance criteria
2. Update contract.yaml cases
3. Re-run all versions
4. Run `autotmr validate`
