# System Design: Sock Shop Payment

## Component Decomposition

| Component ID | Type | Description |
|--------------|------|-------------|
| `payment-auth` | leaf | Authorize payment amount |

## Data Flow

1. Checkout sends amount to payment-auth
2. Component returns authorised boolean and optional message
