#!/usr/bin/env python3
"""
ingest_bibtex.py — SART BibTeX Ingester

Convert a .bib file into Paper nodes in a SART graph JSON file.

Usage:
    python ingest_bibtex.py --bib sources/bib/references.bib \
                            --out graph/bibliography_graph.json

    # Merge into existing graph:
    python ingest_bibtex.py --bib sources/bib/references.bib \
                            --merge-graph graph/research_graph.json \
                            --out graph/research_graph.json

Requirements: Python standard library only.
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "sart-research-graph-v1"

FIELD_MAP = {
    "title": "title",
    "author": "authors_raw",
    "year": "year",
    "journal": "journal",
    "booktitle": "booktitle",
    "doi": "doi",
    "url": "url",
    "abstract": "abstract",
    "volume": "volume",
    "number": "number",
    "pages": "pages",
    "publisher": "publisher",
    "address": "address",
    "issn": "issn",
    "isbn": "isbn",
    "note": "note",
}


def parse_bibtex(text: str) -> list[dict]:
    """Minimal BibTeX parser — handles common Zotero/Better BibTeX exports."""
    entries = []
    # Split on @type{ or @type(
    for match in re.finditer(
        r"@(\w+)\s*\{\s*([^,\s]+)\s*,\s*(.*?)\n\s*\}",
        text, re.DOTALL
    ):
        entry_type = match.group(1).lower()
        citekey = match.group(2).strip()
        body = match.group(3)

        fields: dict[str, str] = {}
        for fm in re.finditer(
            r"(\w+)\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}",
            body
        ):
            key = fm.group(1).lower()
            val = fm.group(2).strip()
            # Remove inner braces
            val = re.sub(r"\{([^{}]*)\}", r"\1", val)
            fields[key] = val

        entry = {"entry_type": entry_type, "citekey": citekey}
        for bib_key, mapped_key in FIELD_MAP.items():
            if bib_key in fields:
                entry[mapped_key] = fields[bib_key]
        entries.append(entry)
    return entries


def bibtex_to_nodes(entries: list[dict]) -> list[dict]:
    nodes = []
    for e in entries:
        authors_raw = e.pop("authors_raw", "")
        authors = [a.strip() for a in re.split(r"\s+and\s+", authors_raw)] if authors_raw else []
        year = e.get("year")
        try:
            year = int(year)
        except (TypeError, ValueError):
            year = None

        node = {
            "id": f"paper-{e['citekey']}",
            "type": "Paper",
            "citekey": e["citekey"],
            "entry_type": e.get("entry_type", "article"),
            "title": e.get("title", ""),
            "authors": authors,
            "year": year,
            "journal": e.get("journal") or e.get("booktitle"),
            "doi": e.get("doi"),
            "url": e.get("url"),
            "abstract": e.get("abstract"),
            "volume": e.get("volume"),
            "pages": e.get("pages"),
        }
        # Remove None values for cleaner JSON
        nodes.append({k: v for k, v in node.items() if v is not None})
    return nodes


def main():
    parser = argparse.ArgumentParser(description="Ingest BibTeX into SART graph JSON.")
    parser.add_argument("--bib", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--merge-graph", type=Path, default=None,
                        help="Existing graph JSON to merge Paper nodes into.")
    parser.add_argument("--manifest", type=Path, default=None,
                        help="Optional: write a manifest JSON listing ingested citekeys.")
    args = parser.parse_args()

    if not args.bib.exists():
        print(f"[ERROR] .bib file not found: {args.bib}", file=sys.stderr)
        sys.exit(1)

    text = args.bib.read_text(encoding="utf-8", errors="replace")
    entries = parse_bibtex(text)
    new_nodes = bibtex_to_nodes(entries)
    print(f"Parsed {len(new_nodes)} entries from {args.bib.name}")

    # Load or init graph
    if args.merge_graph and args.merge_graph.exists():
        graph = json.loads(args.merge_graph.read_text(encoding="utf-8"))
    else:
        graph = {
            "schema": SCHEMA_VERSION,
            "project": args.out.parent.parent.name,
            "created": datetime.now(timezone.utc).isoformat(),
            "nodes": [],
            "edges": [],
        }

    # Merge: skip duplicates by node ID
    existing_ids = {n["id"] for n in graph["nodes"]}
    added = 0
    for node in new_nodes:
        if node["id"] not in existing_ids:
            graph["nodes"].append(node)
            existing_ids.add(node["id"])
            added += 1
        else:
            # Update fields without overwriting existing data
            for n in graph["nodes"]:
                if n["id"] == node["id"]:
                    for k, v in node.items():
                        if k not in n:
                            n[k] = v

    print(f"Added {added} new Paper nodes ({len(new_nodes) - added} already present)")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(graph, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"✅  Graph written to: {args.out}")

    if args.manifest:
        manifest = {
            "source": str(args.bib),
            "created": datetime.now(timezone.utc).isoformat(),
            "entries": [{"citekey": n["citekey"], "title": n.get("title", "")} for n in new_nodes],
        }
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"   Manifest: {args.manifest}")


if __name__ == "__main__":
    main()
