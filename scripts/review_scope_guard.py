#!/usr/bin/env python3
"""Validate SART reviewer writes against a project-scoped read-only policy."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


DEFAULT_ALLOWED = ("06_Review", "08_ProcessRecord/handoffs", "09_Analysis_Memo")
PROTECTED = ("00_Submission_Package_", "01_Data", "02_Figures", "03_Stage1_Research", "04_Draft", "05_Integrity", "07_Final", "10_Supplementary", "11_Abstract_GraphicalAbstract", "12_Templates", "13_Project_References")


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def evaluate(project: Path, target: Path, operation: str, allowed: tuple[str, ...] = DEFAULT_ALLOWED) -> dict:
    root = project.resolve()
    resolved = target.resolve()
    relative = str(resolved.relative_to(root)) if is_within(resolved, root) else ""
    findings = []
    if not is_within(resolved, root):
        findings.append("target_outside_project")
    if operation in {"delete", "move", "rename"}:
        findings.append("destructive_operation_denied")
    if operation != "read":
        allowed_roots = [(root / value).resolve() for value in allowed]
        if not any(is_within(resolved, candidate) for candidate in allowed_roots):
            findings.append("target_outside_reviewer_write_scope")
        first = Path(relative).parts[0] if relative else ""
        if any(first == value or (value.endswith("_") and first.startswith(value)) for value in PROTECTED):
            findings.append("protected_research_or_submission_artifact")
    return {
        "schema": "sart-review-scope-decision-v2",
        "project": str(root),
        "target": str(resolved),
        "relative_target": relative,
        "operation": operation,
        "allowed_roots": list(allowed),
        "findings": sorted(set(findings)),
        "allowed": not findings,
        "boundary": "Reads are allowed only inside the declared project. Writes are restricted to allowed roots. This validator governs participating SART reviewer scripts and is not a global Codex filesystem hook.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--operation", choices=["read", "write", "create", "delete", "move", "rename"], default="write")
    parser.add_argument("--allowed-root", action="append", default=[])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    allowed = tuple(args.allowed_root) if args.allowed_root else DEFAULT_ALLOWED
    payload = evaluate(args.project, args.target, args.operation, allowed)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0 if payload["allowed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
