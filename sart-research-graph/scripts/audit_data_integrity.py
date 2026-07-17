#!/usr/bin/env python3
"""Audit CSV structure, missingness, duplicates, numeric constraints, and provenance."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit_csv(path: Path, key_columns: list[str], numeric_columns: list[str]) -> dict:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fields = reader.fieldnames or []
    missing = {field: sum(not (row.get(field) or "").strip() for row in rows) for field in fields}
    duplicate_rows = len(rows) - len({tuple(row.get(field, "") for field in fields) for row in rows})
    duplicate_keys = 0
    if key_columns and all(column in fields for column in key_columns):
        key_counts = Counter(tuple(row.get(column, "") for column in key_columns) for row in rows)
        duplicate_keys = sum(count - 1 for count in key_counts.values() if count > 1)
    numeric = {}
    for column in numeric_columns:
        invalid = nonfinite = 0
        values = []
        for row in rows:
            raw = (row.get(column) or "").strip()
            if not raw:
                continue
            try:
                value = float(raw)
                nonfinite += not math.isfinite(value)
                if math.isfinite(value):
                    values.append(value)
            except ValueError:
                invalid += 1
        numeric[column] = {"invalid": invalid, "nonfinite": nonfinite, "n": len(values), "min": min(values) if values else None, "max": max(values) if values else None}
    issues = []
    for column in key_columns:
        if column not in fields:
            issues.append(f"missing key column: {column}")
    for column in numeric_columns:
        if column not in fields:
            issues.append(f"missing numeric column: {column}")
        elif numeric[column]["invalid"] or numeric[column]["nonfinite"]:
            issues.append(f"invalid numeric values in {column}")
    if duplicate_keys:
        issues.append(f"{duplicate_keys} duplicate key rows")
    return {"path": str(path), "sha256": sha256(path), "rows": len(rows), "columns": fields, "missing": missing, "duplicate_rows": duplicate_rows, "duplicate_keys": duplicate_keys, "numeric": numeric, "issues": issues, "passed": not issues}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path)
    source.add_argument("--manifest", type=Path, help="JSON manifest with datasets[].path/key_columns/numeric_columns")
    parser.add_argument("--key", action="append", default=[])
    parser.add_argument("--numeric", action="append", default=[])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    if args.manifest:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        base = args.manifest.parent
        audits = []
        for item in manifest.get("datasets", []):
            path = Path(item["path"])
            path = path if path.is_absolute() else base / path
            audits.append(audit_csv(path, item.get("key_columns", []), item.get("numeric_columns", [])))
    else:
        audits = [audit_csv(args.input, args.key, args.numeric)]
    payload = {"schema": "sart-data-integrity-v1", "audits": audits, "passed": bool(audits) and all(item["passed"] for item in audits), "limitations": ["Structural checks do not prove measurement validity, statistical assumptions, or absence of fabrication."]}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({"passed": payload["passed"], "datasets": len(audits), "issues": sum(len(item["issues"]) for item in audits)}))
    return 1 if args.strict and not payload["passed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
