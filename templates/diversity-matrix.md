# Diversity Matrix: {{COMPONENT_ID}}

Target diversity count: **{{DIVERSITY_COUNT}}** (from `autotmr.yaml`)

## Diversity Axes

Each version must differ on at least one axis from every other version:

1. **Library stack** — different standard or third-party libraries
2. **Algorithm** — different algorithmic approach to the same problem
3. **Design pattern** — different structural design (e.g. pipeline vs state machine)

**Rule:** No two versions may share the same (library + algorithm + design) triple unless unavoidable and documented below.

## Version Plan

| Version | Language | Library stack | Algorithm | Design pattern | Rationale |
|---------|----------|---------------|-----------|----------------|-----------|
| v1 | | | | | Baseline implementation |
| v2 | | | | | Different libraries and algorithm |
| v3 | | | | | Different design pattern |

## Differentiation Checklist

- [ ] v1 vs v2: libraries differ
- [ ] v1 vs v2: algorithm differs
- [ ] v1 vs v3: design pattern differs
- [ ] v2 vs v3: at least two axes differ
- [ ] All triples are unique (or exceptions documented)

## Unavoidable Similarities

<!-- Document any shared choices and why diversity was not possible -->

| Versions | Shared choice | Justification |
|----------|---------------|---------------|
| | | |

## Implementation Notes

<!-- Per-version build/run instructions summary; details in versions/vN/README.md -->
