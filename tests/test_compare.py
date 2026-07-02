"""Tests for output comparison utilities."""

from __future__ import annotations

from autotmr.compare import (
    canonicalize,
    extract_compare_subset,
    outputs_equal,
    outputs_match_expected,
)


def test_canonicalize_sorts_keys() -> None:
    assert canonicalize({"b": 1, "a": 2}) == canonicalize({"a": 2, "b": 1})


def test_outputs_equal_nested() -> None:
    a = {"valid": True, "header": {"alg": "HS256"}}
    b = {"header": {"alg": "HS256"}, "valid": True}
    assert outputs_equal(a, b)


def test_outputs_equal_lists_order_sensitive() -> None:
    assert not outputs_equal({"items": [1, 2]}, {"items": [2, 1]})


def test_extract_compare_subset() -> None:
    output = {"valid": True, "error": None, "meta": "ignore"}
    subset = extract_compare_subset(output, ["valid", "error"])
    assert subset == {"valid": True, "error": None}
    assert "meta" not in subset


def test_outputs_match_expected_partial() -> None:
    actual = {"valid": True, "header": {"alg": "HS256"}, "extra": "ok"}
    expected = {"valid": True, "header": {"alg": "HS256"}}
    assert outputs_match_expected(actual, expected)


def test_outputs_match_expected_fails_on_missing_key() -> None:
    assert not outputs_match_expected({"valid": True}, {"valid": True, "error": "x"})
