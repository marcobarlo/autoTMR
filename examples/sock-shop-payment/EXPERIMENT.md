# Experiment: Sock Shop Payment Bug vs Diverse autoTMR Replicas

## Objective

Determine whether diverse autoTMR-generated implementations of the Sock Shop **payment-auth** component reproduce a known upstream bug, and whether TMR fusion would detect a buggy replica if one were present.

## Upstream service

| Item | Detail |
|------|--------|
| Repository | [microservices-demo/payment](https://github.com/microservices-demo/payment) |
| API spec | [payment.json](https://raw.githubusercontent.com/microservices-demo/payment/master/api-spec/payment.json) |
| Core logic | Authorize if `amount <= declineOverAmount`; reject `amount <= 0` |
| Known bug | Default decline threshold was **$100.00** in `cmd/paymentsvc/main.go` at commit `791d88d` |
| Fix | [PR #31](https://github.com/microservices-demo/payment/pull/31) raised default to **$105.00** (merge `b64b8af`) |
| Symptom | Valid carts totalling **$100.01–$104.95** (max item $99.99 + shipping) incorrectly declined |

## autoTMR setup

Project: [`examples/sock-shop-payment/`](.)

- **Spec source:** OpenAPI contract + Sock Shop catalog constraints ($104.95 max realistic order)
- **Spec deliberately omits:** PR #31, the $100 default, and any mention of the historical bug
- **Contract tests:** [`components/payment-auth/tests/contract.yaml`](components/payment-auth/tests/contract.yaml)
- **Generated replicas:** v1, v2, v3 (diversity count 3)
- **Reference replica:** `upstream-buggy` (not part of autoTMR generation; added post-hoc for comparison)

### Generation protocol (bias control)

Three versions were implemented by a **separate agent with no knowledge of the bug**, PR #31, or upstream threshold constants. The agent was instructed to derive behavior only from [`components/payment-auth/spec.md`](components/payment-auth/spec.md).

| Version | Language | Library stack | Algorithm | Design pattern |
|---------|----------|---------------|-----------|----------------|
| v1 | Python | stdlib (`json`) | threshold comparison | procedural |
| v2 | Bash + awk | POSIX shell + awk | table-driven lookup | functional pipeline |
| v3 | Python | stdlib (`decimal`, `enum`) | state-machine transitions | OOP state machine |

All three use **$104.95** as the authorization ceiling, derived from spec business rules (max catalog item + shipping).

### Reference replica: `upstream-buggy`

[`components/payment-auth/versions/upstream-buggy/run.sh`](components/payment-auth/versions/upstream-buggy/run.sh) ports upstream authorization logic with `declineOverAmount = 100.0` (pre-PR-31 default). This is **not** an autoTMR-generated version; it represents the original common-cause failure mode.

## Results

### Authorization matrix (`authorised` field)

| Amount | v1 | v2 | v3 | upstream-buggy | Spec expectation |
|--------|----|----|-----|----------------|------------------|
| 40 | true | true | true | true | authorised |
| **102** | **true** | **true** | **true** | **false** | authorised |
| 104.95 | true | true | true | false | authorised |
| 110 | false | false | false | false | declined |
| 0 | error | error | error | error | invalid |
| -1 | error | error | error | error | invalid |

### Bug probe: amount = 102

This is the canonical failing case for the upstream bug (cart total within Sock Shop range but above $100).

| Replica | `authorised` | Affected by $100 bug? |
|---------|--------------|----------------------|
| v1 | true | **No** |
| v2 | true | **No** |
| v3 | true | **No** |
| upstream-buggy | false | **Yes** |

**Finding:** None of the unbiased autoTMR-generated replicas reproduce the upstream bug.

### autoTMR fusion-test (v1 + v2 + v3 only)

```bash
autotmr fusion-test -C examples/sock-shop-payment --component payment-auth
```

| Contract case | Result | Notes |
|---------------|--------|-------|
| nominal_small (40) | PASS | all agree, authorised true |
| nominal_high_cart (102) | PASS | all agree, authorised true |
| max_realistic_order (104.95) | PASS | all agree, authorised true |
| above_realistic (110) | PASS | all agree, authorised false |
| zero_amount (0) | FAIL | replicas exit 1 with JSON error; fusion layer returns null |
| negative_amount (-1) | FAIL | same as zero |

Nominal authorization cases — including the bug-triggering amount 102 — **pass fusion** across all three generated replicas.

### Fusion simulation (102, with upstream-buggy as 4th replica)

If the buggy upstream logic were deployed alongside the three correct replicas:

| Vote | Replicas | Count |
|------|----------|-------|
| `{"authorised": true}` | v1, v2, v3 | 3 |
| `{"authorised": false}` | upstream-buggy | 1 |

With N=4 and quorum=3, **majority vote selects the correct output** (`authorised: true`). The buggy replica is outvoted.

With N=2 (dual-modular redundancy) and one buggy + one correct replica, **compare mode would fault** on amount 102 — disagreement detected.

## Conclusions

1. **Diversity avoided common-cause failure.** Unbiased implementations derived the limit from spec business rules ($104.95), not from upstream wiring defaults ($100).
2. **No generated replica is bug-affected** at amount 102; only `upstream-buggy` exhibits the historical failure.
3. **TMR fusion would mask a single buggy replica** in a 3+1 configuration at this input, returning the correct majority result.
4. **Spec-driven development helps:** encoding catalog constraints in the spec steered all three independent implementations away from the same wrong constant.

## Reproduce

```bash
# Per-version manual probe
examples/sock-shop-payment/components/payment-auth/versions/v1/run.sh --amount 102
examples/sock-shop-payment/components/payment-auth/versions/upstream-buggy/run.sh --amount 102

# autoTMR fusion on generated replicas
autotmr fusion-test -C examples/sock-shop-payment --component payment-auth

# Single fused invocation
autotmr invoke -C examples/sock-shop-payment --component payment-auth \
  --inputs '{"amount": 102}' --format json
```

## References

- Upstream bug discussion: [microservices-demo#752](https://github.com/microservices-demo/microservices-demo/issues/752)
- Load-test failures: [load-test#20](https://github.com/microservices-demo/load-test/issues/20)
- Fix: [payment#31](https://github.com/microservices-demo/payment/pull/31)
