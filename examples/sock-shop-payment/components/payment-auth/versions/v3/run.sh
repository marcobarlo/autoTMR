#!/usr/bin/env bash
# v3 — Python OOP state machine with Decimal precision
set -euo pipefail

AMOUNT=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --amount) AMOUNT="${2:-}"; shift 2 ;;
    *) shift ;;
  esac
done

exec python3 - "$AMOUNT" <<'PY'
import json
import sys
from decimal import Decimal, InvalidOperation
from enum import Enum, auto


class State(Enum):
    PARSE = auto()
    VALIDATE = auto()
    DECIDE = auto()
    DONE = auto()


class PaymentAuthorizer:
    """State-machine authorizer for Sock Shop payment amounts."""

    LIMIT = Decimal("104.95")

    def __init__(self, raw: str) -> None:
        self.raw = raw
        self.state = State.PARSE
        self.amount: Decimal | None = None
        self.result: dict = {}
        self.exit_code = 0

    def run(self) -> tuple[dict, int]:
        while self.state != State.DONE:
            if self.state == State.PARSE:
                self._parse()
            elif self.state == State.VALIDATE:
                self._validate()
            elif self.state == State.DECIDE:
                self._decide()
        return self.result, self.exit_code

    def _parse(self) -> None:
        try:
            self.amount = Decimal(self.raw)
        except (InvalidOperation, TypeError):
            self.result = {"error": "invalid_amount"}
            self.exit_code = 1
            self.state = State.DONE
            return
        self.state = State.VALIDATE

    def _validate(self) -> None:
        assert self.amount is not None
        if self.amount <= 0:
            self.result = {"error": "invalid_amount"}
            self.exit_code = 1
            self.state = State.DONE
            return
        self.state = State.DECIDE

    def _decide(self) -> None:
        assert self.amount is not None
        if self.amount <= self.LIMIT:
            self.result = {"authorised": True, "message": "Payment authorised"}
        else:
            self.result = {
                "authorised": False,
                "message": f"Amount exceeds Sock Shop checkout limit of ${self.LIMIT}",
            }
        self.state = State.DONE


authorizer = PaymentAuthorizer(sys.argv[1])
output, code = authorizer.run()
print(json.dumps(output))
sys.exit(code)
PY
