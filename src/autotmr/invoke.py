"""Subprocess invocation of diverse component replicas."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import yaml

from autotmr.fusion import FusionConfig, FusionResult, ReplicaResult, fuse_replicas, fusion_success
from autotmr.manifest import Manifest, load_manifest
from autotmr.structure import (
    find_component_node,
    list_version_dirs,
)


class InvokeError(Exception):
    """Raised when a component cannot be invoked."""


def build_invoke_command(
    root: Path,
    manifest: Manifest,
    component_id: str,
    version: str,
    inputs: dict[str, Any],
) -> list[str]:
    """Build subprocess command for a replica version."""
    interface = manifest.get_component_interface(component_id)
    if interface.get("type") != "cli":
        raise InvokeError(f"Component '{component_id}': only cli interface is supported in v1")

    invoke = interface.get("invoke") or {}
    template = invoke.get("template")
    if not template:
        raise InvokeError(f"Component '{component_id}': missing interface.invoke.template")

    component_path = template.format(
        component_path=component_id,
        version=version,
    )
    script_path = (root / component_path).resolve()
    if not script_path.is_file():
        raise InvokeError(f"Invoke script not found: {script_path}")

    args_mapping: dict[str, str] = dict(invoke.get("args") or {})
    version_dir = script_path.parent
    override_path = version_dir / "invoke.yaml"
    if override_path.is_file():
        override = yaml.safe_load(override_path.read_text(encoding="utf-8")) or {}
        args_mapping.update(override.get("args") or {})
        if override.get("command"):
            cmd = [str(c) for c in override["command"]]
            return _append_input_args(cmd, args_mapping, inputs)

    cmd = [str(script_path)]
    return _append_input_args(cmd, args_mapping, inputs)


def _append_input_args(
    cmd: list[str],
    args_mapping: dict[str, str],
    inputs: dict[str, Any],
) -> list[str]:
    result = list(cmd)
    for input_name, flag in args_mapping.items():
        if input_name not in inputs:
            continue
        value = inputs[input_name]
        if value is None:
            continue
        if isinstance(value, (dict, list)):
            result.extend([flag, json.dumps(value)])
        elif isinstance(value, bool):
            result.extend([flag, "true" if value else "false"])
        else:
            result.extend([flag, str(value)])
    return result


def run_replica(
    root: Path,
    manifest: Manifest,
    component_id: str,
    version: str,
    inputs: dict[str, Any],
    timeout_seconds: int,
) -> ReplicaResult:
    """Execute one replica and parse JSON stdout."""
    try:
        cmd = build_invoke_command(root, manifest, component_id, version, inputs)
    except InvokeError as exc:
        return ReplicaResult(version=version, output=None, error=str(exc), exit_code=127)

    try:
        completed = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            cwd=str(root),
        )
    except subprocess.TimeoutExpired:
        return ReplicaResult(version=version, output=None, error="timeout", exit_code=124)
    except OSError as exc:
        return ReplicaResult(version=version, output=None, error=str(exc), exit_code=126)

    if completed.returncode != 0:
        err = completed.stderr.strip() or completed.stdout.strip() or f"exit {completed.returncode}"
        return ReplicaResult(
            version=version,
            output=None,
            error=err,
            exit_code=completed.returncode,
        )

    stdout = completed.stdout.strip()
    if not stdout:
        return ReplicaResult(version=version, output=None, error="empty stdout", exit_code=1)

    try:
        output = json.loads(stdout)
    except json.JSONDecodeError as exc:
        return ReplicaResult(version=version, output=None, error=f"invalid json: {exc}", exit_code=1)

    if not isinstance(output, dict):
        return ReplicaResult(version=version, output=None, error="stdout must be a JSON object", exit_code=1)

    return ReplicaResult(version=version, output=output, error=None, exit_code=0)


def invoke_component(
    root: Path,
    component_id: str,
    inputs: dict[str, Any],
) -> FusionResult:
    """Invoke all replicas and fuse their outputs."""
    root = root.resolve()
    manifest = load_manifest(root)

    node = find_component_node(root, component_id)
    if node is None:
        raise InvokeError(f"Unknown component: {component_id}")
    if not node.is_leaf:
        raise InvokeError(f"Component '{component_id}' is not a leaf")

    fusion_cfg = manifest.get_fusion_config(component_id)
    diversity_count = manifest.get_diversity_count(component_id)
    version_dirs = list_version_dirs(node.path)
    if not version_dirs:
        raise InvokeError(f"Component '{component_id}' has no versions")

    replicas: list[ReplicaResult] = []
    for version_dir in version_dirs:
        version = version_dir.name
        replicas.append(
            run_replica(root, manifest, component_id, version, inputs, fusion_cfg.timeout_seconds)
        )

    return fuse_replicas(replicas, diversity_count=diversity_count, config=fusion_cfg)


def format_invoke_report(result: FusionResult, component_id: str) -> dict[str, Any]:
    """Format fusion result as CLI JSON report."""
    replica_count = len(result.replicas)
    return {
        "component": component_id,
        "status": result.status,
        "output": result.output,
        "fusion": {
            "mode": result.mode,
            "replica_count": replica_count,
            "quorum": result.quorum,
            "votes": result.votes,
            "disagreement": result.disagreement,
            "policy_applied": result.policy_applied,
            "winning_hash": result.winning_hash,
            **result.fusion_meta,
        },
        "replicas": [
            {
                "version": r.version,
                "ok": r.output is not None and r.error is None,
                "error": r.error,
                "exit_code": r.exit_code,
            }
            for r in result.replicas
        ],
    }


def invoke_exit_code(result: FusionResult) -> int:
    """Return CLI exit code for a fusion result."""
    if fusion_success(result) and not result.disagreement:
        return 0
    if fusion_success(result) and result.disagreement:
        return 1
    return 1
