#!/usr/bin/env python3
"""Ingest CSL JSON/Zotero export into SART research graph Paper nodes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from graph_utils import add_node, graph_indexes, load_graph, paper_id, write_graph


def name_to_text(author: dict) -> str:
    if "literal" in author:
        return author["literal"]
    parts = [author.get("given", ""), author.get("family", "")]
    return " ".join(part for part in parts if part).strip()


def csl_year(item: dict) -> str:
    for field in ("issued", "published", "accessed"):
        date = item.get(field, {})
        parts = date.get("date-parts") if isinstance(date, dict) else None
        if parts and parts[0]:
            return str(parts[0][0])
    return ""


def ingest_csl(csl_path: Path, graph: dict) -> dict:
    nodes, edges = graph_indexes(graph)
    data = json.loads(csl_path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        items = data.get("items", [data])
    else:
        items = data

    manifest: list[dict] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        citekey = item.get("citation-key") or item.get("id") or ""
        title = item.get("title", citekey)
        doi = item.get("DOI", item.get("doi", ""))
        node_id = paper_id(citekey=str(citekey), doi=str(doi), title=str(title))
        authors = [name_to_text(author) for author in item.get("author", []) if isinstance(author, dict)]
        source_type = item.get("type", "")
        data = {
            "citekey": citekey,
            "entry_type": source_type,
            "title": title,
            "authors": authors,
            "year": csl_year(item),
            "journal": item.get("container-title", ""),
            "doi": doi,
            "url": item.get("URL", item.get("url", "")),
            "abstract": item.get("abstract", ""),
            "publisher": item.get("publisher", ""),
            "source_file": str(csl_path),
            "source_format": "csl-json",
        }
        add_node(nodes, node_id, "Paper", str(title or citekey), data)
        manifest.append({"id": node_id, "citekey": citekey, "title": title, "doi": doi})

    return {"nodes": nodes, "edges": edges, "manifest": manifest}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csl", required=True, help="Input CSL JSON/Zotero export")
    parser.add_argument("--out", required=True, help="Output graph JSON")
    parser.add_argument("--merge-graph", help="Existing graph JSON to merge into")
    parser.add_argument("--manifest", help="Optional bibliography manifest JSON")
    args = parser.parse_args()

    graph = load_graph(args.merge_graph)
    result = ingest_csl(Path(args.csl), graph)
    write_graph(result["nodes"], result["edges"], args.out)
    if args.manifest:
        manifest_path = Path(args.manifest)
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(result["manifest"], ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {args.out} with {len(result['nodes'])} nodes and {len(result['edges'])} edges")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
