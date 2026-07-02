# Component Specification: {{COMPONENT_ID}}

## Overview

<!-- Brief description of this component's role in the system. -->

## Functional Requirements

### Derived from system spec

- FR-1:
- FR-2:

### Component-specific

- CR-1:

## Inputs

| Name | Type | Required | Constraints | Example |
|------|------|----------|-------------|---------|
| `input_name` | string | yes | max 256 chars | `"example"` |

## Outputs

| Name | Type | Required | Constraints | Example |
|------|------|----------|-------------|---------|
| `output_name` | boolean | yes | | `true` |

## Interface

**Type:** function | cli | http | module

**Description:**

<!-- How each version must expose behavior, e.g. CLI: `component --input X` → JSON on stdout -->

### CLI example (if applicable)

```bash
{{component-cli}} --input "value"
# stdout: {"output_name": true}   ← JSON object required for fusion runtime
```

### Function signature (descriptive, language-agnostic)

```
process(input_name: string) -> { output_name: boolean }
```

## Acceptance Criteria

### Nominal conditions

- [ ] AC-1: Given valid input, returns expected output
- [ ] AC-2:

### Edge cases

- [ ] EC-1: Empty input handled gracefully
- [ ] EC-2: Invalid input returns structured error

## Dependencies

### Upstream (consumes output from)

- `component-id` — description

### Downstream (provides input to)

- `component-id` — description

## Notes

<!-- Implementation hints, standards, or references -->
