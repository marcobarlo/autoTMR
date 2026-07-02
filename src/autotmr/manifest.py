"""Load and validate autoTMR project manifests."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator

from autotmr.fusion import FusionConfig

MANIFEST_FILENAME = "autotmr.yaml"


@dataclass
class ComponentConfig:
    """Per-component settings from the manifest."""

    component_id: str
    diversity_count: int | None = None
    interface: dict[str, Any] = field(default_factory=dict)
    fusion: dict[str, Any] = field(default_factory=dict)
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class Manifest:
    """Parsed autoTMR project manifest."""

    version: str
    defaults: dict[str, Any]
    components: dict[str, ComponentConfig]
    path: Path

    def get_diversity_count(self, component_id: str) -> int:
        """Return effective diversity count for a component."""
        default = int(self.defaults.get("diversity_count", 3))
        if component_id in self.components:
            override = self.components[component_id].diversity_count
            if override is not None:
                return override
        return default

    def get_fusion_config(self, component_id: str) -> FusionConfig:
        """Return merged fusion configuration for a component."""
        default_fusion = self.defaults.get("fusion") or {}
        component_fusion: dict[str, Any] = {}
        if component_id in self.components:
            component_fusion = self.components[component_id].fusion or {}

        merged = {**default_fusion, **component_fusion}
        disagreement = merged.get("disagreement", "fault")
        if disagreement not in ("fault", "use_primary"):
            disagreement = "fault"

        compare_fields = merged.get("compare_fields")
        if compare_fields is not None and not isinstance(compare_fields, list):
            compare_fields = None

        return FusionConfig(
            disagreement=disagreement,
            timeout_seconds=int(merged.get("timeout_seconds", 30)),
            compare_fields=compare_fields,
        )

    def get_component_interface(self, component_id: str) -> dict[str, Any]:
        """Return interface config for a component."""
        if component_id in self.components:
            return self.components[component_id].interface or {}
        return {}

    def has_invoke_config(self, component_id: str) -> bool:
        """Return True if component has CLI invoke configuration."""
        interface = self.get_component_interface(component_id)
        invoke = interface.get("invoke") or {}
        return bool(invoke.get("template"))


def _schema_path() -> Path:
    return Path(__file__).resolve().parents[2] / "schemas" / "autotmr-manifest.schema.json"


def load_manifest(root: Path) -> Manifest:
    """Load and validate autotmr.yaml from a project root."""
    manifest_path = root / MANIFEST_FILENAME
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing manifest: {manifest_path}")

    raw = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
    schema = yaml.safe_load(_schema_path().read_text(encoding="utf-8"))
    Draft202012Validator(schema).validate(raw)

    components: dict[str, ComponentConfig] = {}
    for comp_id, comp_data in (raw.get("components") or {}).items():
        comp_data = comp_data or {}
        components[comp_id] = ComponentConfig(
            component_id=comp_id,
            diversity_count=comp_data.get("diversity_count"),
            interface=comp_data.get("interface") or {},
            fusion=comp_data.get("fusion") or {},
            extra={
                k: v
                for k, v in comp_data.items()
                if k not in ("diversity_count", "interface", "fusion")
            },
        )

    return Manifest(
        version=str(raw.get("version", "1")),
        defaults=raw.get("defaults") or {},
        components=components,
        path=manifest_path,
    )


def write_default_manifest(root: Path) -> Path:
    """Write a default manifest file to the project root."""
    template_path = Path(__file__).resolve().parents[2] / "templates" / MANIFEST_FILENAME
    dest = root / MANIFEST_FILENAME
    dest.write_text(template_path.read_text(encoding="utf-8"), encoding="utf-8")
    return dest
