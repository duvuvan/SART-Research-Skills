#!/usr/bin/env python3
"""Export SART research graph JSON to Cytoscape.js element JSON."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", required=True, help="Input research_graph.json")
    parser.add_argument("--out", required=True, help="Output Cytoscape JSON")
    args = parser.parse_args()

    graph = json.loads(Path(args.graph).read_text(encoding="utf-8"))
    elements: list[dict] = []

    for node in graph.get("nodes", []):
        elements.append(
            {
                "group": "nodes",
                "data": {
                    "id": node["id"],
                    "label": node.get("label", node["id"]),
                    "type": node.get("type", "Node"),
                    **node.get("data", {}),
                },
            }
        )

    for edge in graph.get("edges", []):
        elements.append(
            {
                "group": "edges",
                "data": {
                    "id": edge["id"],
                    "source": edge["source"],
                    "target": edge["target"],
                    "label": edge.get("type", "relates_to"),
                    "type": edge.get("type", "relates_to"),
                    **edge.get("data", {}),
                },
            }
        )

    output = {
        "format": "cytoscape-elements-v1",
        "source_schema": graph.get("schema", ""),
        "elements": elements,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out} with {len(elements)} elements")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
