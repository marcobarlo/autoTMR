"""Command-line interface for autoTMR."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from autotmr.fusion_test import format_fusion_test_report, run_fusion_tests
from autotmr.invoke import InvokeError, format_invoke_report, invoke_component, invoke_exit_code
from autotmr.status import collect_status, format_status_report
from autotmr.structure import init_project, project_root
from autotmr.validator import validate_project


def _cmd_init(args: argparse.Namespace) -> int:
    root = project_root(Path(args.directory))
    spec = Path(args.spec) if args.spec else None
    created = init_project(root, spec_source=spec)
    if created:
        print("Created:")
        for path in created:
            print(f"  {path}")
    else:
        print(f"Project already initialized at {root}")
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    root = project_root(Path(args.directory))
    result = validate_project(root)
    for issue in result.issues:
        prefix = "ERROR" if issue.level == "error" else "WARN"
        print(f"{prefix} [{issue.path}] {issue.message}")
    if result.ok:
        print("Validation passed.")
        return 0
    print(f"Validation failed with {sum(1 for i in result.issues if i.level == 'error')} error(s).")
    return 1


def _cmd_status(args: argparse.Namespace) -> int:
    root = project_root(Path(args.directory))
    status = collect_status(root)
    print(format_status_report(status))
    return 0


def _parse_inputs(raw: str | None, inputs_file: str | None) -> dict:
    if inputs_file:
        return json.loads(Path(inputs_file).read_text(encoding="utf-8"))
    if raw:
        return json.loads(raw)
    return {}


def _cmd_invoke(args: argparse.Namespace) -> int:
    root = project_root(Path(args.directory))
    try:
        inputs = _parse_inputs(args.inputs, args.inputs_file)
        result = invoke_component(root, args.component, inputs)
        report = format_invoke_report(result, args.component)
    except (InvokeError, json.JSONDecodeError, FileNotFoundError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr if args.format == "json" else sys.stdout)
        return 1

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(f"status: {report['status']}")
        print(f"output: {report['output']}")
        if report["fusion"]["disagreement"]:
            print(f"disagreement: policy={report['fusion'].get('policy_applied')}")

    return invoke_exit_code(result)


def _cmd_fusion_test(args: argparse.Namespace) -> int:
    root = project_root(Path(args.directory))
    try:
        report = run_fusion_tests(root, args.component)
        payload = format_fusion_test_report(report)
    except InvokeError as exc:
        print(json.dumps({"error": str(exc)}))
        return 1

    if args.format == "json":
        print(json.dumps(payload, indent=2))
    else:
        for case in payload["cases"]:
            mark = "PASS" if case["passed"] else "FAIL"
            print(f"{mark} {case['name']} ({case['fusion_status']})")
        print(f"Overall: {'PASS' if payload['passed'] else 'FAIL'}")

    return 0 if payload["passed"] else 1


def _add_directory_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--directory",
        "-C",
        default=".",
        help="Project root directory (default: current directory)",
    )


def main(argv: list[str] | None = None) -> int:
    """Entry point for the autotmr CLI."""
    parser = argparse.ArgumentParser(
        prog="autotmr",
        description="autoTMR: diverse component generation framework",
    )
    _add_directory_arg(parser)
    sub = parser.add_subparsers(dest="command", required=True)

    init_p = sub.add_parser("init", help="Initialize a new autoTMR project")
    _add_directory_arg(init_p)
    init_p.add_argument("--spec", help="Path to initial system specification markdown")
    init_p.set_defaults(func=_cmd_init)

    validate_p = sub.add_parser("validate", help="Validate project structure and schemas")
    _add_directory_arg(validate_p)
    validate_p.set_defaults(func=_cmd_validate)

    status_p = sub.add_parser("status", help="Show project phase and component status")
    _add_directory_arg(status_p)
    status_p.set_defaults(func=_cmd_status)

    invoke_p = sub.add_parser("invoke", help="Invoke all replicas and fuse outputs")
    _add_directory_arg(invoke_p)
    invoke_p.add_argument("--component", required=True, help="Component ID")
    invoke_p.add_argument("--inputs", help="JSON inputs object")
    invoke_p.add_argument("--inputs-file", help="Path to JSON inputs file")
    invoke_p.add_argument("--format", choices=["text", "json"], default="json")
    invoke_p.set_defaults(func=_cmd_invoke)

    fusion_test_p = sub.add_parser(
        "fusion-test",
        help="Run contract cases through the fusion layer",
    )
    _add_directory_arg(fusion_test_p)
    fusion_test_p.add_argument("--component", required=True, help="Component ID")
    fusion_test_p.add_argument("--format", choices=["text", "json"], default="text")
    fusion_test_p.set_defaults(func=_cmd_fusion_test)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
