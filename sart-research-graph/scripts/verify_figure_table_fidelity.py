#!/usr/bin/env python3
"""Verify figure/table provenance manifests and graph claim references."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def path_info(root: Path, value: str) -> dict:
    path = Path(value)
    path = path if path.is_absolute() else root / path
    return {"path": value, "exists": path.is_file(), "sha256": sha256(path) if path.is_file() else ""}


def audit(root: Path, manifest: dict, graph: dict) -> dict:
    claim_ids = {node["id"] for node in graph.get("nodes", []) if node.get("type") == "Claim"}
    records = []
    for artifact in manifest.get("artifacts", []):
        checks = {
            "artifact": path_info(root, artifact.get("path", "")),
            "source_data": [path_info(root, value) for value in artifact.get("source_data", [])],
            "source_code": [path_info(root, value) for value in artifact.get("source_code", [])],
            "claim_ids_valid": all(value in claim_ids for value in artifact.get("claim_ids", [])),
            "caption_present": bool(artifact.get("caption", "").strip()),
            "interpretation_present": bool(artifact.get("interpretation", "").strip()),
        }
        files = [checks["artifact"], *checks["source_data"], *checks["source_code"]]
        passed = bool(artifact.get("artifact_id")) and all(item["exists"] for item in files) and checks["claim_ids_valid"] and checks["caption_present"]
        records.append({"artifact_id": artifact.get("artifact_id"), "type": artifact.get("type"), "passed": passed, "checks": checks, "caveat": "This gate verifies lineage and declared claim linkage; visual/statistical interpretation still requires expert or vision-model review."})
    return {"schema": "sart-figure-table-fidelity-v1", "records": records, "passed": bool(records) and all(r["passed"] for r in records)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--graph", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    payload = audit(args.project, json.loads(args.manifest.read_text(encoding="utf-8")), json.loads(args.graph.read_text(encoding="utf-8")))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print("passed" if payload["passed"] else "failed")
    return 0 if payload["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
