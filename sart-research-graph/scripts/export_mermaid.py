#!/usr/bin/env python3
"""Export SART research graph JSON to Mermaid."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def safe_id(node_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", node_id)


def label(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    text = text.replace('"', "'")
    return text[:90] + ("..." if len(text) > 90 else "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", required=True, help="Input research_graph.json")
    parser.add_argument("--out", required=True, help="Output .mmd path")
    args = parser.parse_args()

    graph = json.loads(Path(args.graph).read_text(encoding="utf-8"))
    nodes = {node["id"]: node for node in graph.get("nodes", [])}

    lines = ["graph TD"]
    for node in nodes.values():
        shape_open, shape_close = "[", "]"
        if node.get("type") == "Claim":
            shape_open, shape_close = "([", "])"
        elif node.get("type") == "Evidence":
            shape_open, shape_close = "[/", "/]"
        elif node.get("type") == "ManuscriptSection":
            shape_open, shape_close = "{{", "}}"
        lines.append(f'  {safe_id(node["id"])}{shape_open}"{label(node.get("label", node["id"]))}"{shape_close}')

    for edge in graph.get("edges", []):
        source = safe_id(edge["source"])
        target = safe_id(edge["target"])
        edge_type = label(edge.get("type", "relates_to"))
        lines.append(f"  {source} -->|{edge_type}| {target}")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
