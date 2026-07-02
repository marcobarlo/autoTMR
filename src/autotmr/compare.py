"""Semantic comparison of replica outputs."""

from __future__ import annotations

import json
from typing import Any


def canonicalize(value: Any) -> str:
    """Return a stable canonical string for voting/grouping."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def extract_compare_subset(output: dict[str, Any], compare_fields: list[str] | None) -> dict[str, Any]:
    """Extract fields used for fusion comparison."""
    if compare_fields is None:
        return output
    return {k: output[k] for k in compare_fields if k in output}


def outputs_equal(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """Return True if two output dicts are semantically equal."""
    return canonicalize(a) == canonicalize(b)


def outputs_match_expected(actual: dict[str, Any], expected: dict[str, Any]) -> bool:
    """Return True if actual contains all expected key/value pairs."""
    for key, value in expected.items():
        if key not in actual:
            return False
        if isinstance(value, dict) and isinstance(actual[key], dict):
            if not outputs_match_expected(actual[key], value):
                return False
        elif actual[key] != value:
            return False
    return True
