#!/usr/bin/env python3
"""
validate_graph_provenance.py — SART Provenance Validator

Check that evidence-bearing edges have source locations, mechanism claims
have caveats, and there are no orphan nodes.

Usage:
    python validate_graph_provenance.py --graph <project>/graph/research_graph.json

Exit code: 0 = PASS, 1 = FAIL (blocking issues found).
Requirements: Python standard library only.
"""

import argparse
import json
import sys
from pathlib import Path


EVIDENCE_EDGE_TYPES = {"supports", "contradicts", "derived_from"}
MECHANISM_CLAIM_KEYWORDS = ["may", "could", "contribut", "suggest", "likely", "mechanism", "explain"]


def validate(graph: dict) -> tuple[list[str], list[str]]:
    errors = []   # blocking
    warnings = [] # non-blocking

    nodes_by_id = {n["id"]: n for n in graph.get("nodes", [])}
    edges = graph.get("edges", [])

    # Referenced node IDs
    referenced = set()
    for edge in edges:
        referenced.add(edge.get("source"))
        referenced.add(edge.get("target"))

    # Rule 1: Evidence edges must have location
    for edge in edges:
        if edge.get("type") in EVIDENCE_EDGE_TYPES:
            if not edge.get("location"):
                src = edge.get("source", "?")
                tgt = edge.get("target", "?")
                warnings.append(f"Edge {src} →[{edge.get('type')}]→ {tgt}: missing 'location' field")

    # Rule 2: Unsupported non-limitation claims are blocking
    for node in graph.get("nodes", []):
        if node.get("type") == "Claim":
            if node.get("status") == "unsupported" and node.get("claim_type") != "limitation":
                errors.append(f"Claim '{node['id']}': status=unsupported (non-limitation claims must be removed or weakened)")

    # Rule 3: Mechanism claims must have requires_caution edge
    mechanism_ids = set()
    for node in graph.get("nodes", []):
        if node.get("type") == "Claim" and (
            node.get("claim_type") == "mechanism" or
            any(kw in (node.get("text") or "").lower() for kw in MECHANISM_CLAIM_KEYWORDS)
        ):
            mechanism_ids.add(node["id"])

    caution_targets = {e["target"] for e in edges if e.get("type") == "requires_caution"}
    for mid in mechanism_ids:
        if mid not in caution_targets:
            node = nodes_by_id.get(mid, {})
            warnings.append(
                f"Mechanism claim '{mid}' has no 'requires_caution' edge. "
                f"Text: {(node.get('text') or '')[:60]}..."
            )

    # Rule 4: Evidence nodes must reference existing Paper nodes
    for node in graph.get("nodes", []):
        if node.get("type") == "Evidence":
            src_paper = node.get("source_paper")
            if src_paper and src_paper not in nodes_by_id:
                errors.append(f"Evidence '{node['id']}': source_paper '{src_paper}' not found in graph")

    # Rule 5: Orphan nodes (no edges)
    for node in graph.get("nodes", []):
        if node["id"] not in referenced:
            warnings.append(f"Orphan node: '{node['id']}' (type={node.get('type')}) — no edges connected")

    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description="Validate SART research graph provenance.")
    parser.add_argument("--graph", required=True, type=Path)
    args = parser.parse_args()

    if not args.graph.exists():
        print(f"[ERROR] Graph not found: {args.graph}", file=sys.stderr)
        sys.exit(1)

    graph = json.loads(args.graph.read_text(encoding="utf-8"))
    errors, warnings = validate(graph)

    print(f"Graph: {args.graph}")
    print(f"Nodes: {len(graph.get('nodes', []))}  Edges: {len(graph.get('edges', []))}\n")

    if warnings:
        print(f"⚠️  WARNINGS ({len(warnings)}) — non-blocking:")
        for w in warnings:
            print(f"   • {w}")
        print()

    if errors:
        print(f"❌  ERRORS ({len(errors)}) — BLOCKING:")
        for e in errors:
            print(f"   • {e}")
        print("\nProvenance validation: FAIL — resolve blocking errors before writing.")
        sys.exit(1)
    else:
        print("✅  Provenance validation: PASS")
        if warnings:
            print("   (warnings above are non-blocking but should be reviewed)")


if __name__ == "__main__":
    main()
