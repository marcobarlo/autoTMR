# System Design: {{SYSTEM_NAME}}

## Design Goals

- Decompose into independently testable components
- Enable diverse implementations per leaf component
- Define clear interfaces between components

## Architecture Overview

<!-- High-level diagram or description of major subsystems. -->

```mermaid
flowchart LR
    subgraph system [System]
        A[Component A]
        B[Component B]
    end
    A --> B
```

## Component Decomposition

| Component ID | Name | Type | Description |
|--------------|------|------|-------------|
| `{{id}}` | {{name}} | leaf \| composite | {{description}} |

## Data Flow

1. Input enters at ...
2. Component A processes ...
3. Output emitted at ...

## Interface Summary

| From | To | Data / Protocol |
|------|-----|-----------------|
|      |     |                |

## Decomposition Rationale

<!-- Why these boundaries? What alternatives were considered? -->

## Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| Common-cause failure across versions | Enforce diversity matrix per component |

## Open Design Decisions

- [ ] Decision 1
- [ ] Decision 2
