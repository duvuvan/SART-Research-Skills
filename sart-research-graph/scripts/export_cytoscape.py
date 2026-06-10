#!/usr/bin/env python3
"""
export_cytoscape.py — SART Cytoscape.js Exporter

Convert research_graph.json to Cytoscape.js element JSON for
interactive graph visualization.

Usage:
    python export_cytoscape.py --graph <project>/graph/research_graph.json \
                               --out   <project>/graph/cytoscape.json

Requirements: Python standard library only.
"""

import argparse
import json
import re
import sys
from pathlib import Path

NODE_COLORS = {
    "Paper": "#ffcc99",
    "Claim": "#cce5ff",
    "Evidence": "#ccffcc",
    "CounterEvidence": "#ffcccc",
    "Method": "#b3ffd9",
    "Standard": "#e8ccff",
    "ManuscriptSection": "#fff9cc",
    "Dataset": "#d4edda",
    "Limitation": "#ffe5cc",
    "Recommendation": "#e2f0cb",
}

EDGE_COLORS = {
    "supports": "#28a745",
    "contradicts": "#dc3545",
    "qualifies": "#fd7e14",
    "derived_from": "#6c757d",
    "belongs_to_section": "#17a2b8",
    "uses_method": "#6610f2",
    "requires_caution": "#ffc107",
    "cites": "#adb5bd",
}


def node_label(node: dict) -> str:
    ntype = node.get("type", "")
    if ntype == "Paper":
        return node.get("citekey") or (node.get("title") or "")[:30]
    elif ntype == "Claim":
        return (node.get("text") or "")[:35] + ("…" if len(node.get("text") or "") > 35 else "")
    elif ntype == "Standard":
        return node.get("identifier") or (node.get("title") or "")[:30]
    return node.get("name") or node.get("title") or node["id"]


def build_cytoscape(graph: dict) -> dict:
    elements = {"nodes": [], "edges": []}
    node_ids = {n["id"] for n in graph.get("nodes", [])}

    for node in graph.get("nodes", []):
        ntype = node.get("type", "Other")
        elements["nodes"].append({
            "data": {
                "id": node["id"],
                "label": node_label(node),
                "type": ntype,
                "color": NODE_COLORS.get(ntype, "#eeeeee"),
                # Pass through useful metadata for sidebar
                "title": node.get("title") or node.get("text") or "",
                "status": node.get("status") or "",
                "location": node.get("location") or "",
                "doi": node.get("doi") or "",
                "year": str(node.get("year") or ""),
                "caveat": node.get("caveat") or "",
            }
        })

    edge_counter = 0
    for edge in graph.get("edges", []):
        if edge.get("source") not in node_ids or edge.get("target") not in node_ids:
            continue
        etype = edge.get("type", "supports")
        edge_counter += 1
        elements["edges"].append({
            "data": {
                "id": f"e{edge_counter}",
                "source": edge["source"],
                "target": edge["target"],
                "type": etype,
                "color": EDGE_COLORS.get(etype, "#999999"),
                "label": etype,
                "location": edge.get("location") or "",
            }
        })

    return elements


def main():
    parser = argparse.ArgumentParser(description="Export SART graph to Cytoscape.js JSON.")
    parser.add_argument("--graph", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    if not args.graph.exists():
        print(f"[ERROR] Graph not found: {args.graph}", file=sys.stderr)
        sys.exit(1)

    graph = json.loads(args.graph.read_text(encoding="utf-8"))
    cy = build_cytoscape(graph)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(cy, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"✅  Cytoscape JSON written to: {args.out}")
    print(f"   Nodes: {len(cy['nodes'])}  Edges: {len(cy['edges'])}")


if __name__ == "__main__":
    main()
