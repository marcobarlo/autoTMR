# System Specification: Sock Shop Payment Authorization

## Overview

Payment authorization microservice for the Sock Shop e-commerce demo. Based on the upstream [microservices-demo/payment](https://github.com/microservices-demo/payment) OpenAPI contract.

## Functional Requirements

### FR-1: Authorize payment amount

- **Description:** Given a purchase amount, decide whether payment is authorized.
- **Priority:** Must
- **Acceptance criteria:**
  - [ ] Positive amounts within the Sock Shop valid order range are authorized
  - [ ] Amounts above the valid order range are declined with a message
  - [ ] Zero or negative amounts return an error

## Sock Shop order context

- Most expensive catalog item: **$99.99**
- Typical shipping adds **$4.96**, so the largest realistic checkout total is **$104.95**
- Load tests and checkout flows use cart totals in the **$40–$105** range

## Reference API (upstream)

- OpenAPI: `POST /paymentAuth` with body `{"Amount": number}`
- Response: `{"authorised": boolean}` (plus optional message in implementations)

## Out of Scope

- Payment capture, refunds, card storage
