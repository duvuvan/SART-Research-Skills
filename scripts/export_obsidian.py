#!/usr/bin/env python3
"""Export SART research graph JSON to Obsidian-style Markdown notes."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path


FOLDER_BY_TYPE = {
    "Claim": "claims",
    "Paper": "papers",
    "Evidence": "evidence",
    "ManuscriptSection": "sections",
    "Method": "methods",
    "Dataset": "datasets",
    "Manuscript": "manuscripts",
    "ManuscriptStatement": "statements",
    "EvidenceSpan": "evidence_spans",
    "CitationAct": "citation_acts",
}


def filename(text: str) -> str:
    text = re.sub(r"[^A-Za-z0-9_.-]+", "_", text.strip())
    return text.strip("_")[:120] or "node"


def yaml_value(value: str) -> str:
    return json.dumps(value or "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", required=True, help="Input research_graph.json")
    parser.add_argument("--out-dir", required=True, help="Output Obsidian vault/folder")
    args = parser.parse_args()

    graph = json.loads(Path(args.graph).read_text(encoding="utf-8"))
    nodes = {node["id"]: node for node in graph.get("nodes", [])}
    incoming: dict[str, list[dict]] = defaultdict(list)
    outgoing: dict[str, list[dict]] = defaultdict(list)
    for edge in graph.get("edges", []):
        outgoing[edge["source"]].append(edge)
        incoming[edge["target"]].append(edge)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for node in nodes.values():
        node_type = node.get("type", "Node")
        folder = out_dir / FOLDER_BY_TYPE.get(node_type, "nodes")
        folder.mkdir(parents=True, exist_ok=True)
        note_name = filename(node["id"])
        path = folder / f"{note_name}.md"
        data = node.get("data", {})

        lines = [
            "---",
            f"type: {yaml_value(node_type)}",
            f"node_id: {yaml_value(node['id'])}",
            f"label: {yaml_value(node.get('label', ''))}",
            "---",
            "",
            f"# {node.get('label', node['id'])}",
            "",
        ]

        if data:
            lines.extend(["## Metadata", ""])
            for key in sorted(data):
                if data[key]:
                    lines.append(f"- {key}: {data[key]}")
            lines.append("")

        if incoming[node["id"]]:
            lines.extend(["## Incoming", ""])
            for edge in incoming[node["id"]]:
                source = nodes.get(edge["source"], {"label": edge["source"]})
                lines.append(f"- {edge['type']} from [[{edge['source']}]] - {source.get('label', edge['source'])}")
            lines.append("")

        if outgoing[node["id"]]:
            lines.extend(["## Outgoing", ""])
            for edge in outgoing[node["id"]]:
                target = nodes.get(edge["target"], {"label": edge["target"]})
                lines.append(f"- {edge['type']} to [[{edge['target']}]] - {target.get('label', edge['target'])}")
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")

    print(f"Wrote Obsidian notes to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
