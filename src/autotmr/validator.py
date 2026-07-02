"""Structural and schema validation for autoTMR projects."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from autotmr.manifest import load_manifest
from autotmr.structure import (
    COMPONENT_SPEC,
    CONTRACT_FILE,
    DIVERSITY_MATRIX,
    TESTS_DIR,
    VERSIONS_DIR,
    discover_component_tree,
    iter_leaf_nodes,
    list_version_dirs,
)


@dataclass
class ValidationIssue:
    """A single validation finding."""

    level: str  # error | warning
    path: str
    message: str


@dataclass
class ValidationResult:
    """Aggregated validation output."""

    issues: list[ValidationIssue] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not any(i.level == "error" for i in self.issues)

    def add(self, level: str, path: str, message: str) -> None:
        self.issues.append(ValidationIssue(level=level, path=path, message=message))


def _schemas_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "schemas"


def _load_json_schema(name: str) -> dict:
    return json.loads((_schemas_dir() / name).read_text(encoding="utf-8"))


def _parse_io_fields_from_spec(spec_text: str) -> tuple[set[str], set[str]]:
    """Extract input/output field names from markdown spec tables."""
    inputs: set[str] = set()
    outputs: set[str] = set()
    section: str | None = None

    for line in spec_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("## Inputs"):
            section = "inputs"
            continue
        if stripped.startswith("## Outputs"):
            section = "outputs"
            continue
        if stripped.startswith("## ") and section:
            section = None
            continue
        if section and stripped.startswith("|") and "`" in stripped:
            match = re.search(r"`([^`]+)`", stripped)
            if match and not stripped.lower().startswith("| name"):
                if section == "inputs":
                    inputs.add(match.group(1))
                else:
                    outputs.add(match.group(1))
    return inputs, outputs


def validate_project(root: Path) -> ValidationResult:
    """Run full validation on an autoTMR project."""
    result = ValidationResult()
    root = root.resolve()

    manifest_path = root / "autotmr.yaml"
    if not manifest_path.is_file():
        result.add("error", str(manifest_path), "Missing autotmr.yaml manifest")
        return result

    try:
        manifest = load_manifest(root)
    except Exception as exc:  # noqa: BLE001 — surface schema errors to user
        result.add("error", str(manifest_path), f"Invalid manifest: {exc}")
        return result

    system_spec = root / "spec" / "system.md"
    if not system_spec.is_file():
        result.add("warning", str(system_spec), "Missing system specification")

    system_design = root / "design" / "system-design.md"
    if not system_design.is_file():
        result.add("warning", str(system_design), "Missing system design document")

    nodes = discover_component_tree(root)
    if not nodes:
        result.add("warning", str(root / "components"), "No components defined yet")
        return result

    contract_schema = _load_json_schema("contract.schema.json")
    contract_validator = Draft202012Validator(contract_schema)

    for leaf in iter_leaf_nodes(nodes):
        comp_path = str(leaf.path.relative_to(root))
        spec_file = leaf.path / COMPONENT_SPEC
        matrix_file = leaf.path / DIVERSITY_MATRIX
        contract_file = leaf.path / TESTS_DIR / CONTRACT_FILE
        versions_path = leaf.path / VERSIONS_DIR

        if not spec_file.is_file():
            result.add("error", str(spec_file), "Leaf component missing spec.md")
        if not matrix_file.is_file():
            result.add("error", str(matrix_file), "Leaf component missing diversity-matrix.md")
        if not contract_file.is_file():
            result.add("error", str(contract_file), "Leaf component missing tests/contract.yaml")

        target_count = manifest.get_diversity_count(leaf.component_id)
        version_dirs = list_version_dirs(leaf.path)
        actual_count = len(version_dirs)

        if actual_count == 0:
            result.add(
                "error",
                str(versions_path),
                f"No version directories; expected {target_count} (v1..v{target_count})",
            )
        elif actual_count != target_count:
            result.add(
                "warning",
                str(versions_path),
                f"Found {actual_count} versions, expected {target_count} per manifest",
            )

        for vdir in version_dirs:
            readme = vdir / "README.md"
            if not readme.is_file():
                result.add(
                    "warning",
                    str(readme),
                    f"Version {vdir.name} missing README.md",
                )

        if contract_file.is_file() and spec_file.is_file():
            try:
                contract_data = yaml.safe_load(contract_file.read_text(encoding="utf-8")) or {}
                contract_validator.validate(contract_data)
                if contract_data.get("component") != leaf.component_id:
                    result.add(
                        "warning",
                        str(contract_file),
                        f"Contract component '{contract_data.get('component')}' "
                        f"!= '{leaf.component_id}'",
                    )
                spec_inputs, spec_outputs = _parse_io_fields_from_spec(
                    spec_file.read_text(encoding="utf-8")
                )
                for case in contract_data.get("cases") or []:
                    case_name = case.get("name", "?")
                    for key in (case.get("inputs") or {}).keys():
                        if spec_inputs and key not in spec_inputs:
                            result.add(
                                "warning",
                                str(contract_file),
                                f"Case '{case_name}': input '{key}' not in spec.md inputs table",
                            )
                    for key in (case.get("expected_outputs") or {}).keys():
                        if spec_outputs and key not in spec_outputs:
                            result.add(
                                "warning",
                                str(contract_file),
                                f"Case '{case_name}': output '{key}' not in spec.md outputs table",
                            )
            except Exception as exc:  # noqa: BLE001
                result.add("error", str(contract_file), f"Invalid contract: {exc}")

        if leaf.component_id not in manifest.components:
            result.add(
                "warning",
                comp_path,
                "Component not registered in autotmr.yaml components section",
            )
        elif actual_count > 0 and not manifest.has_invoke_config(leaf.component_id):
            result.add(
                "warning",
                comp_path,
                "Leaf has versions but no interface.invoke configured for fusion",
            )

    return result
