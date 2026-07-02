"""Tests for invoke command building and execution."""

from __future__ import annotations

from pathlib import Path

from autotmr.invoke import InvokeError, build_invoke_command, invoke_component, run_replica
from autotmr.manifest import load_manifest

FIXTURES = Path(__file__).parent / "fixtures"
MINIMAL = FIXTURES / "minimal-project"


def test_build_invoke_command() -> None:
    manifest = load_manifest(MINIMAL)
    cmd = build_invoke_command(
        MINIMAL,
        manifest,
        "demo/leaf",
        "v1",
        {"input_name": "example"},
    )
    assert cmd[0].endswith("run.sh")
    assert "--input" in cmd
    assert "example" in cmd


def test_run_replica_success() -> None:
    manifest = load_manifest(MINIMAL)
    result = run_replica(
        MINIMAL,
        manifest,
        "demo/leaf",
        "v1",
        {"input_name": "example"},
        timeout_seconds=10,
    )
    assert result.output == {"output_name": True}
    assert result.error is None


def test_invoke_component_agreed() -> None:
    result = invoke_component(MINIMAL, "demo/leaf", {"input_name": "example"})
    assert result.status == "agreed"
    assert result.output == {"output_name": True}


def test_build_invoke_missing_template() -> None:
    manifest = load_manifest(MINIMAL)
    try:
        build_invoke_command(MINIMAL, manifest, "unknown/comp", "v1", {})
        raise AssertionError("expected InvokeError")
    except InvokeError:
        pass
