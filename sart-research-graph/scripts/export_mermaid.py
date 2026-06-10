#!/usr/bin/env python3
"""
export_mermaid.py — SART Mermaid Exporter

Convert research_graph.json to a Mermaid diagram (.mmd).

Usage:
    python export_mermaid.py --graph <project>/graph/research_graph.json \
                             --out   <project>/graph/argument_graph.mmd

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
    "Method": "#ccffcc",
    "Standard": "#e8ccff",
    "ManuscriptSection": "#fff9cc",
    "Dataset": "#d4edda",
    "Limitation": "#ffe5cc",
    "Recommendation": "#e2f0cb",
}

EDGE_STYLES = {
    "supports": "-->",
    "contradicts": "-.->",
    "qualifies": "-->",
    "derived_from": "-->",
    "belongs_to_section": "-->",
    "uses_method": "-->",
    "requires_caution": "-.->",
    "cites": "-->",
}


def safe_id(raw: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_]", "_", raw)


def node_label(node: dict) -> str:
    ntype = node.get("type", "")
    if ntype == "Paper":
        label = node.get("citekey") or node.get("title", node["id"])[:30]
    elif ntype == "Claim":
        text = node.get("text", "")
        label = (text[:40] + "...") if len(text) > 40 else text
    elif ntype in ("Standard",):
        label = node.get("identifier") or node.get("title", node["id"])[:30]
    else:
        label = node.get("name") or node.get("title") or node["id"]
        label = label[:35]
    label = label.replace('"', "'")
    return f'["{ntype}: {label}"]'


def build_mermaid(graph: dict) -> str:
    lines = ["graph LR"]

    # Node declarations with style
    node_ids = {n["id"] for n in graph.get("nodes", [])}
    for node in graph.get("nodes", []):
        nid = safe_id(node["id"])
        label = node_label(node)
        lines.append(f"    {nid}{label}")

    lines.append("")

    # Edges
    for edge in graph.get("edges", []):
        src = edge.get("source", "")
        tgt = edge.get("target", "")
        if src not in node_ids or tgt not in node_ids:
            continue
        arrow = EDGE_STYLES.get(edge.get("type", "supports"), "-->")
        rel = edge.get("type", "")
        loc = edge.get("location", "")
        label = f"|{rel}|" if not loc else f"|{rel}\\n{loc[:20]}|"
        lines.append(f"    {safe_id(src)} {arrow}{label} {safe_id(tgt)}")

    lines.append("")

    # Styles
    type_first = {}
    for node in graph.get("nodes", []):
        ntype = node.get("type", "")
        if ntype not in type_first:
            type_first[ntype] = safe_id(node["id"])

    for ntype, color in NODE_COLORS.items():
        nid = type_first.get(ntype)
        if nid:
            lines.append(f"    style {nid} fill:{color},color:#000")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Export research_graph.json to Mermaid .mmd")
    parser.add_argument("--graph", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    if not args.graph.exists():
        print(f"[ERROR] Graph not found: {args.graph}", file=sys.stderr)
        sys.exit(1)

    graph = json.loads(args.graph.read_text(encoding="utf-8"))
    mmd = build_mermaid(graph)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(mmd, encoding="utf-8")
    print(f"✅  Mermaid written to: {args.out}")
    print(f"   Nodes: {len(graph.get('nodes', []))}  Edges: {len(graph.get('edges', []))}")


if __name__ == "__main__":
    main()
