"""Project structure traversal and path conventions."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

COMPONENTS_DIR = "components"
SPEC_DIR = "spec"
DESIGN_DIR = "design"
SYSTEM_SPEC = "system.md"
SYSTEM_DESIGN = "system-design.md"
COMPONENT_SPEC = "spec.md"
COMPONENT_DESIGN = "design.md"
DIVERSITY_MATRIX = "diversity-matrix.md"
VERSIONS_DIR = "versions"
TESTS_DIR = "tests"
CONTRACT_FILE = "contract.yaml"


@dataclass
class ComponentNode:
    """A node in the component hierarchy."""

    component_id: str
    path: Path
    children: list[ComponentNode] = field(default_factory=list)

    @property
    def is_leaf(self) -> bool:
        return len(self.children) == 0


def project_root(start: Path | None = None) -> Path:
    """Resolve project root (defaults to cwd)."""
    return (start or Path.cwd()).resolve()


def components_root(root: Path) -> Path:
    return root / COMPONENTS_DIR


def list_version_dirs(component_path: Path) -> list[Path]:
    """Return sorted version directories (v1, v2, ...)."""
    versions_path = component_path / VERSIONS_DIR
    if not versions_path.is_dir():
        return []
    return sorted(
        [p for p in versions_path.iterdir() if p.is_dir() and p.name.startswith("v")],
        key=lambda p: p.name,
    )


def discover_component_tree(root: Path) -> list[ComponentNode]:
    """Build component tree from components/ directory."""
    base = components_root(root)
    if not base.is_dir():
        return []

    def walk(current: Path, rel_id: str) -> ComponentNode:
        child_dirs = sorted(
            [p for p in current.iterdir() if p.is_dir() and p.name not in (VERSIONS_DIR, TESTS_DIR)],
            key=lambda p: p.name,
        )
        child_nodes = [walk(p, f"{rel_id}/{p.name}" if rel_id else p.name) for p in child_dirs]
        return ComponentNode(component_id=rel_id or current.name, path=current, children=child_nodes)

    top_level = sorted(
        [p for p in base.iterdir() if p.is_dir()],
        key=lambda p: p.name,
    )
    return [walk(p, p.name) for p in top_level]


def iter_all_nodes(nodes: list[ComponentNode]) -> list[ComponentNode]:
    """Flatten component tree to all nodes (composite + leaf)."""
    result: list[ComponentNode] = []
    for node in nodes:
        result.append(node)
        result.extend(iter_all_nodes(node.children))
    return result


def iter_leaf_nodes(nodes: list[ComponentNode]) -> list[ComponentNode]:
    """Return only leaf component nodes."""
    return [n for n in iter_all_nodes(nodes) if n.is_leaf]


def find_component_node(root: Path, component_id: str) -> ComponentNode | None:
    """Find a component node by its ID."""
    for node in iter_all_nodes(discover_component_tree(root)):
        if node.component_id == component_id:
            return node
    return None


def component_path_slug(component_id: str) -> str:
    """Convert component ID to filesystem path under components/."""
    return str(Path("components") / component_id)


def expected_paths(root: Path) -> dict[str, Path]:
    """Standard top-level paths for an autoTMR project."""
    return {
        "manifest": root / "autotmr.yaml",
        "system_spec": root / SPEC_DIR / SYSTEM_SPEC,
        "system_design": root / DESIGN_DIR / SYSTEM_DESIGN,
        "components": root / COMPONENTS_DIR,
    }


def scaffold_directories(root: Path) -> None:
    """Create standard project directories."""
    for sub in (SPEC_DIR, DESIGN_DIR, COMPONENTS_DIR):
        (root / sub).mkdir(parents=True, exist_ok=True)


def copy_template(template_name: str, dest: Path) -> None:
    """Copy a template file from the package templates directory."""
    templates_dir = Path(__file__).resolve().parents[2] / "templates"
    src = templates_dir / template_name
    if not src.is_file():
        raise FileNotFoundError(f"Template not found: {src}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        dest.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")


def init_project(root: Path, spec_source: Path | None = None) -> list[str]:
    """Initialize a new autoTMR project. Returns list of created paths (as strings)."""
    root.mkdir(parents=True, exist_ok=True)
    created: list[str] = []

    scaffold_directories(root)

    manifest_path = root / "autotmr.yaml"
    if not manifest_path.exists():
        from autotmr.manifest import write_default_manifest

        write_default_manifest(root)
        created.append(str(manifest_path))

    system_spec = root / SPEC_DIR / SYSTEM_SPEC
    if spec_source and spec_source.is_file():
        system_spec.parent.mkdir(parents=True, exist_ok=True)
        system_spec.write_text(spec_source.read_text(encoding="utf-8"), encoding="utf-8")
        created.append(str(system_spec))
    elif not system_spec.exists():
        copy_template("system-spec.md", system_spec)
        created.append(str(system_spec))

    system_design = root / DESIGN_DIR / SYSTEM_DESIGN
    if not system_design.exists():
        copy_template("system-design.md", system_design)
        created.append(str(system_design))

    return created
