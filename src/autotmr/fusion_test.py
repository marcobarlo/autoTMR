"""Run contract tests through the fusion layer."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from autotmr.compare import outputs_match_expected
from autotmr.invoke import InvokeError, format_invoke_report, invoke_component, invoke_exit_code
from autotmr.fusion import fusion_success


@dataclass
class FusionCaseResult:
    """Result of one contract case through fusion."""

    name: str
    passed: bool
    fusion_status: str
    disagreement: bool
    error: str | None = None
    expected: dict[str, Any] = field(default_factory=dict)
    actual: dict[str, Any] | None = None


@dataclass
class FusionTestReport:
    """Aggregated fusion-test report."""

    component: str
    cases: list[FusionCaseResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.cases)


def load_contract(component_path: Path) -> dict[str, Any]:
    """Load contract.yaml for a component."""
    contract_file = component_path / "tests" / "contract.yaml"
    if not contract_file.is_file():
        raise InvokeError(f"Missing contract: {contract_file}")
    return yaml.safe_load(contract_file.read_text(encoding="utf-8")) or {}


def run_fusion_tests(root: Path, component_id: str) -> FusionTestReport:
    """Run all contract cases through fused invocation."""
    from autotmr.structure import find_component_node

    root = root.resolve()
    node = find_component_node(root, component_id)
    if node is None:
        raise InvokeError(f"Unknown component: {component_id}")

    contract = load_contract(node.path)
    if contract.get("component") and contract["component"] != component_id:
        raise InvokeError(
            f"Contract component '{contract['component']}' != '{component_id}'"
        )

    report = FusionTestReport(component=component_id)
    for case in contract.get("cases") or []:
        name = case.get("name", "unnamed")
        inputs = case.get("inputs") or {}
        expected = case.get("expected_outputs") or {}

        try:
            fusion_result = invoke_component(root, component_id, inputs)
        except InvokeError as exc:
            report.cases.append(
                FusionCaseResult(
                    name=name,
                    passed=False,
                    fusion_status="fault",
                    disagreement=True,
                    error=str(exc),
                    expected=expected,
                )
            )
            continue

        actual = fusion_result.output
        ok = fusion_success(fusion_result) and actual is not None and outputs_match_expected(
            actual, expected
        )
        report.cases.append(
            FusionCaseResult(
                name=name,
                passed=ok,
                fusion_status=fusion_result.status,
                disagreement=fusion_result.disagreement,
                error=None if ok else "output mismatch or fusion fault",
                expected=expected,
                actual=actual,
            )
        )

    return report


def format_fusion_test_report(report: FusionTestReport) -> dict[str, Any]:
    """Format fusion test report as JSON-serializable dict."""
    return {
        "component": report.component,
        "passed": report.passed,
        "cases": [
            {
                "name": c.name,
                "passed": c.passed,
                "fusion_status": c.fusion_status,
                "disagreement": c.disagreement,
                "error": c.error,
                "expected": c.expected,
                "actual": c.actual,
            }
            for c in report.cases
        ],
    }
