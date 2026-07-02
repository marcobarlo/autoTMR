# autoTMR Design — Reference

## design.md vs spec.md

| Document | Focus |
|----------|-------|
| spec.md | What (requirements, I/O contract) |
| design.md | How (structure, algorithms, decisions) |

## Composite component design

Document how child components are orchestrated:

- Call order
- Data passed between children
- Failure propagation

## Link to diversity

Design decisions marked as "flexible" become diversity axes in the matrix.
Design decisions marked as "fixed" apply to all versions.
