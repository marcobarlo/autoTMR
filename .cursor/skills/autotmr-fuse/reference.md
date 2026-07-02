# autoTMR Fuse — Reference

## Fusion modes

| diversity_count | Mode | Rule |
|-----------------|------|------|
| 2 | compare | Both replicas must agree |
| 3+ | vote | Majority quorum (`ceil(N/2)`) wins |

Failed replicas (timeout, crash, invalid JSON) do not contribute to any vote bucket.

## invoke JSON report

```json
{
  "status": "majority",
  "output": {"valid": true},
  "fusion": {
    "mode": "vote",
    "replica_count": 3,
    "quorum": 2,
    "votes": {"abc123": 2, "def456": 1},
    "disagreement": true,
    "policy_applied": null
  },
  "replicas": [
    {"version": "v1", "ok": true},
    {"version": "v2", "ok": true},
    {"version": "v3", "ok": false, "error": "timeout"}
  ]
}
```

## Exit codes

- `0`: consensus without disagreement
- `1`: disagreement, fault, or `use_primary` fallback (output may still be present)

## compare_fields

When set, only listed output keys participate in voting. Useful to ignore diagnostic fields that differ cosmetically.
