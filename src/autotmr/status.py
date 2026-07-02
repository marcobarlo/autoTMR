"""Status reporting for autoTMR projects."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from autotmr.manifest import load_manifest
from autotmr.structure import (
    COMPONENT_SPEC,
    CONTRACT_FILE,
    DIVERSITY_MATRIX,
    TESTS_DIR,
    discover_component_tree,
    expected_paths,
    iter_leaf_nodes,
    list_version_dirs,
)


@dataclass
class ComponentStatus:
    """Status for a single component."""

    component_id: str
    is_leaf: bool
    diversity_target: int
    version_count: int
    has_spec: bool
    has_matrix: bool
    has_contract: bool
    has_invoke: bool = False
    contract_case_count: int = 0


@dataclass
class ProjectStatus:
    """Overall project status."""

    root: Path
    has_manifest: bool
    has_system_spec: bool
    has_system_design: bool
    components: list[ComponentStatus] = field(default_factory=list)

    @property
    def leaf_components(self) -> list[ComponentStatus]:
        return [c for c in self.components if c.is_leaf]

    @property
    def phase(self) -> str:
        paths = expected_paths(self.root)
        if not paths["system_spec"].is_file():
            return "intake"
        if not paths["system_design"].is_file():
            return "decompose"
        leaves = self.leaf_components
        if not leaves:
            return "decompose"
        if any(not c.has_spec for c in leaves):
            return "decompose"
        if any(not c.has_matrix or c.version_count == 0 for c in leaves):
            return "diversify"
        if any(c.version_count < c.diversity_target for c in leaves):
            return "diversify"
        if any(not c.has_contract for c in leaves):
            return "verify"
        if any(not c.has_invoke for c in leaves):
            return "fuse"
        return "fuse"


def collect_status(root: Path) -> ProjectStatus:
    """Collect project status from the filesystem."""
    root = root.resolve()
    paths = expected_paths(root)

    status = ProjectStatus(
        root=root,
        has_manifest=paths["manifest"].is_file(),
        has_system_spec=paths["system_spec"].is_file(),
        has_system_design=paths["system_design"].is_file(),
    )

    if not status.has_manifest:
        return status

    manifest = load_manifest(root)
    nodes = discover_component_tree(root)

    import yaml

    for node in iter_leaf_nodes(nodes):
        spec_file = node.path / COMPONENT_SPEC
        matrix_file = node.path / DIVERSITY_MATRIX
        contract_file = node.path / TESTS_DIR / CONTRACT_FILE
        version_count = len(list_version_dirs(node.path))
        case_count = 0
        if contract_file.is_file():
            data = yaml.safe_load(contract_file.read_text(encoding="utf-8")) or {}
            case_count = len(data.get("cases") or [])

        status.components.append(
            ComponentStatus(
                component_id=node.component_id,
                is_leaf=True,
                diversity_target=manifest.get_diversity_count(node.component_id),
                version_count=version_count,
                has_spec=spec_file.is_file(),
                has_matrix=matrix_file.is_file(),
                has_contract=contract_file.is_file(),
                has_invoke=manifest.has_invoke_config(node.component_id),
                contract_case_count=case_count,
            )
        )

    # Include composite nodes for visibility
    from autotmr.structure import iter_all_nodes

    for node in iter_all_nodes(nodes):
        if node.is_leaf:
            continue
        status.components.append(
            ComponentStatus(
                component_id=node.component_id,
                is_leaf=False,
                diversity_target=0,
                version_count=0,
                has_spec=(node.path / COMPONENT_SPEC).is_file(),
                has_matrix=False,
                has_contract=False,
            )
        )

    return status


def format_status_report(status: ProjectStatus) -> str:
    """Format status as human-readable text."""
    lines = [
        f"autoTMR Project Status: {status.root}",
        f"Phase: {status.phase}",
        "",
        "Artifacts:",
        f"  manifest:      {'yes' if status.has_manifest else 'no'}",
        f"  system spec:   {'yes' if status.has_system_spec else 'no'}",
        f"  system design: {'yes' if status.has_system_design else 'no'}",
        "",
    ]

    if not status.components:
        lines.append("Components: (none)")
        return "\n".join(lines)

    lines.append("Components:")
    for comp in sorted(status.components, key=lambda c: c.component_id):
        if comp.is_leaf:
            lines.append(
                f"  [leaf] {comp.component_id}: "
                f"versions {comp.version_count}/{comp.diversity_target}, "
                f"spec={'yes' if comp.has_spec else 'no'}, "
                f"matrix={'yes' if comp.has_matrix else 'no'}, "
                f"contract={comp.contract_case_count} cases, "
                f"invoke={'yes' if comp.has_invoke else 'no'}"
            )
        else:
            lines.append(
                f"  [composite] {comp.component_id}: "
                f"spec={'yes' if comp.has_spec else 'no'}"
            )

    return "\n".join(lines)
