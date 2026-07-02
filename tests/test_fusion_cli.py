"""Tests for fusion CLI commands."""

from __future__ import annotations

from pathlib import Path

from autotmr.cli import main

FIXTURES = Path(__file__).parent / "fixtures"
MINIMAL = FIXTURES / "minimal-project"
EXAMPLE = Path(__file__).parent.parent / "examples" / "token-validator"


def test_invoke_cli_json() -> None:
    code = main(
        [
            "invoke",
            "-C",
            str(MINIMAL),
            "--component",
            "demo/leaf",
            "--inputs",
            '{"input_name":"example"}',
            "--format",
            "json",
        ]
    )
    assert code == 0


def test_fusion_test_cli_minimal() -> None:
    code = main(
        [
            "fusion-test",
            "-C",
            str(MINIMAL),
            "--component",
            "demo/leaf",
            "--format",
            "json",
        ]
    )
    assert code == 0


def test_fusion_test_token_validator_parser() -> None:
    code = main(
        [
            "fusion-test",
            "-C",
            str(EXAMPLE),
            "--component",
            "token-validator/parser",
            "--format",
            "text",
        ]
    )
    assert code == 0
