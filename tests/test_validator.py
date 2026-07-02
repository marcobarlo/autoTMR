"""Tests for autoTMR CLI and validation."""

from __future__ import annotations

import tempfile
from pathlib import Path

from autotmr.cli import main
from autotmr.status import collect_status
from autotmr.structure import init_project
from autotmr.validator import validate_project

FIXTURES = Path(__file__).parent / "fixtures"
MINIMAL = FIXTURES / "minimal-project"


def test_validate_minimal_project_passes() -> None:
    result = validate_project(MINIMAL)
    assert result.ok, [f"{i.level}: {i.message}" for i in result.issues]


def test_status_minimal_project_phase() -> None:
    status = collect_status(MINIMAL)
    assert status.has_manifest
    assert status.has_system_spec
    assert status.phase == "fuse"
    assert len(status.leaf_components) == 1
    leaf = status.leaf_components[0]
    assert leaf.version_count == 2
    assert leaf.diversity_target == 2
    assert leaf.has_invoke


def test_init_creates_scaffold() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        created = init_project(root)
        assert (root / "autotmr.yaml").exists()
        assert (root / "spec" / "system.md").exists()
        assert (root / "design" / "system-design.md").exists()
        assert len(created) >= 3


def test_cli_validate_exit_code() -> None:
    assert main(["validate", "-C", str(MINIMAL)]) == 0


def test_cli_status_runs() -> None:
    assert main(["status", "-C", str(MINIMAL)]) == 0


def test_validate_empty_project_reports_warnings() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        init_project(root)
        result = validate_project(root)
        assert any("No components" in i.message for i in result.issues)
