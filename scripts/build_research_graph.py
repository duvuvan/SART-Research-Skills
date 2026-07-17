#!/usr/bin/env python3
"""Build a SART research graph from citation_crosswalk_*.md files."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from graph_utils import paper_id


SCHEMA = "sart-research-graph-v1"


def slug(text: str, prefix: str) -> str:
    cleaned = re.sub(r"\s+", " ", text or "").strip()
    digest = hashlib.sha1(cleaned.encode("utf-8")).hexdigest()[:10]
    return f"{prefix}-{digest}"


def clean_cell(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace("<br>", " ").replace("<br/>", " ")).strip()


def split_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [clean_cell(part) for part in line.split("|")]


def is_separator_row(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell.strip()) for cell in cells)


def parse_markdown_tables(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines) - 1:
        if not lines[i].lstrip().startswith("|"):
            i += 1
            continue

        headers = split_row(lines[i])
        sep = split_row(lines[i + 1])
        if not is_separator_row(sep):
            i += 1
            continue

        i += 2
        while i < len(lines) and lines[i].lstrip().startswith("|"):
            cells = split_row(lines[i])
            if len(cells) == len(headers):
                rows.append({headers[j]: cells[j] for j in range(len(headers))})
            i += 1
    return rows


def first_value(row: dict[str, str], names: list[str]) -> str:
    lowered = {key.lower(): value for key, value in row.items()}
    for name in names:
        for key, value in lowered.items():
            if name in key and value:
                return value
    return ""


def classify_relation(use_and_caveat: str, source_type: str) -> str:
    text = f"{use_and_caveat} {source_type}".lower()
    if any(term in text for term in ["contradict", "conflict", "counter"]):
        return "contradicts"
    if any(term in text for term in ["caveat", "limit", "cautious", "qualif"]):
        return "qualifies"
    return "supports"


def add_node(nodes: dict[str, dict], node_id: str, node_type: str, label: str, data: dict) -> None:
    if node_id not in nodes:
        nodes[node_id] = {"id": node_id, "type": node_type, "label": label[:160], "data": data}
    else:
        nodes[node_id]["data"].update({k: v for k, v in data.items() if v})


def add_edge(edges: dict[str, dict], source: str, target: str, edge_type: str, data: dict) -> None:
    edge_id = slug(f"{source}|{edge_type}|{target}|{data.get('crosswalk_file', '')}", "R")
    edges[edge_id] = {"id": edge_id, "source": source, "target": target, "type": edge_type, "data": data}


def build_graph(crosswalk_dir: Path) -> dict:
    nodes: dict[str, dict] = {}
    edges: dict[str, dict] = {}

    files = sorted(crosswalk_dir.rglob("citation_crosswalk_*.md"))
    for path in files:
        section_name = path.stem.replace("citation_crosswalk_", "").replace("_", " ").title()
        section_id = slug(section_name, "S")
        add_node(nodes, section_id, "ManuscriptSection", section_name, {"crosswalk_file": str(path)})

        for row in parse_markdown_tables(path):
            claim = first_value(row, ["manuscript claim", "claim", "discussion use", "current role"])
            source_type = first_value(row, ["source type"])
            citation = first_value(row, ["citation", "key", "source / key"])
            source_title = first_value(row, ["source title", "local file", "primary source", "source"])
            location = first_value(row, ["location", "check path"])
            evidence = first_value(row, ["evidence used", "verified information", "evidence"])
            caveat = first_value(row, ["use and caveat", "caveat", "citation guidance"])

            if not claim:
                continue

            claim_id = slug(claim, "C")
            add_node(
                nodes,
                claim_id,
                "Claim",
                claim,
                {
                    "claim": claim,
                    "source_type": source_type,
                    "crosswalk_file": str(path),
                },
            )
            add_edge(edges, claim_id, section_id, "belongs_to_section", {"crosswalk_file": str(path)})

            source_label = source_title or citation or "Unspecified source"
            citekey = citation if citation and re.fullmatch(r"[A-Za-z0-9_.:-]+", citation) else ""
            source_id = paper_id(citekey=citekey, title=source_label)
            add_node(
                nodes,
                source_id,
                "Paper",
                source_label,
                {
                    "citation": citation,
                    "source_type": source_type,
                    "source_title": source_title,
                    "crosswalk_file": str(path),
                },
            )

            evidence_label = evidence or f"Evidence from {source_label}"
            evidence_id = slug(f"{claim}|{source_label}|{location}|{evidence}", "E")
            add_node(
                nodes,
                evidence_id,
                "Evidence",
                evidence_label,
                {
                    "evidence": evidence,
                    "location": location,
                    "caveat": caveat,
                    "source_type": source_type,
                    "crosswalk_file": str(path),
                },
            )
            add_edge(edges, evidence_id, source_id, "derived_from", {"location": location, "crosswalk_file": str(path)})
            relation = classify_relation(caveat, source_type)
            add_edge(
                edges,
                evidence_id,
                claim_id,
                relation,
                {
                    "location": location,
                    "evidence": evidence,
                    "caveat": caveat,
                    "crosswalk_file": str(path),
                },
            )

    return {"schema": SCHEMA, "nodes": list(nodes.values()), "edges": list(edges.values())}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crosswalk-dir", required=True, help="Directory containing citation_crosswalk_*.md files")
    parser.add_argument("--out", required=True, help="Output graph JSON path")
    args = parser.parse_args()

    graph = build_graph(Path(args.crosswalk_dir))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out} with {len(graph['nodes'])} nodes and {len(graph['edges'])} edges")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
