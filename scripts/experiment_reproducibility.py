#!/usr/bin/env python3
"""Create or verify experiment provenance and reproducibility locks."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import platform
from pathlib import Path


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def resolve(root: Path, value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else root / path


def build_lock(root: Path, manifest: dict) -> dict:
    issues = []
    declaration = manifest.get("declaration")
    if declaration not in {"no_experiments_declared", "experiments_declared"}:
        issues.append("Manifest declaration must be no_experiments_declared or experiments_declared")
    if declaration == "experiments_declared" and not manifest.get("experiments"):
        issues.append("declaration is experiments_declared but experiments is empty")
    if declaration == "no_experiments_declared" and manifest.get("experiments"):
        issues.append("declaration is no_experiments_declared but experiment records are present")
    experiments = []
    for item in manifest.get("experiments", []):
        experiment_id = item.get("experiment_id")
        if not experiment_id:
            issues.append("Experiment missing experiment_id")
            continue
        files = []
        for role in ("data_files", "code_files", "output_files"):
            for value in item.get(role, []):
                path = resolve(root, value)
                files.append({"role": role, "path": value, "exists": path.is_file(), "sha256": digest(path) if path.is_file() else ""})
                if not path.is_file():
                    issues.append(f"{experiment_id}: missing {role} file {value}")
        for required in ("command", "planned_vs_executed", "known_limitations"):
            if required not in item:
                issues.append(f"{experiment_id}: missing {required}")
        experiments.append({**item, "files": files})
    return {
        "schema": "sart-reproducibility-lock-v1",
        "created_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "environment": {"python": platform.python_version(), "platform": platform.platform()},
        "declaration": declaration,
        "experiments": experiments,
        "issues": issues,
        "status": "locked" if not issues else "incomplete",
    }


def verify_lock(root: Path, lock: dict) -> dict:
    findings = []
    for experiment in lock.get("experiments", []):
        for item in experiment.get("files", []):
            path = resolve(root, item["path"])
            if not path.is_file():
                findings.append({"experiment_id": experiment.get("experiment_id"), "path": item["path"], "status": "missing"})
            else:
                current = digest(path)
                findings.append({"experiment_id": experiment.get("experiment_id"), "path": item["path"], "status": "unchanged" if current == item.get("sha256") else "changed", "locked_sha256": item.get("sha256"), "current_sha256": current})
    return {"schema": "sart-reproducibility-verification-v1", "findings": findings, "passed": all(f["status"] == "unchanged" for f in findings)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["lock", "verify"])
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--lock-file", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.command == "lock":
        if not args.manifest:
            parser.error("--manifest is required for lock")
        payload = build_lock(args.project, json.loads(args.manifest.read_text(encoding="utf-8")))
        args.lock_file.parent.mkdir(parents=True, exist_ok=True)
        args.lock_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(payload["status"])
        return 0 if payload["status"] == "locked" else 1
    lock = json.loads(args.lock_file.read_text(encoding="utf-8"))
    payload = verify_lock(args.project, lock)
    out = args.out or args.lock_file.with_name("reproducibility_verification.json")
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print("passed" if payload["passed"] else "failed")
    return 0 if payload["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
