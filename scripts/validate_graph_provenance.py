#!/usr/bin/env python3
"""Validate provenance completeness in a SART research graph."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


PROVENANCE_EDGE_TYPES = {"supports", "contradicts", "qualifies", "derived_from"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", required=True, help="Input research_graph.json")
    parser.add_argument("--out", help="Optional machine-readable JSON report")
    args = parser.parse_args()

    graph = json.loads(Path(args.graph).read_text(encoding="utf-8"))
    nodes = {node["id"]: node for node in graph.get("nodes", [])}
    issues: list[str] = []

    for edge in graph.get("edges", []):
        if edge.get("type") not in PROVENANCE_EDGE_TYPES:
            continue
        data = edge.get("data", {})
        if not data.get("location"):
            issues.append(f"Missing location on {edge['type']} edge {edge['id']}")
        if edge.get("source") not in nodes:
            issues.append(f"Missing source node {edge.get('source')} for edge {edge['id']}")
        if edge.get("target") not in nodes:
            issues.append(f"Missing target node {edge.get('target')} for edge {edge['id']}")

    for node in graph.get("nodes", []):
        if node.get("type") == "Claim":
            claim_edges = [edge for edge in graph.get("edges", []) if edge.get("target") == node["id"]]
            if not any(edge.get("type") in {"supports", "qualifies", "contradicts"} for edge in claim_edges):
                issues.append(f"Claim has no evidence relation: {node['id']} - {node.get('label', '')}")

    payload = {
        "schema": "sart-graph-provenance-report-v1",
        "graph": str(Path(args.graph)),
        "passed": not issues,
        "issue_count": len(issues),
        "issues": issues,
    }
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    if issues:
        print("Graph provenance issues:")
        for issue in issues:
            print(f"- {issue}")
        return 1

    print("Graph provenance validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
