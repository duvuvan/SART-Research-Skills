#!/usr/bin/env python3
"""Ingest BibTeX into SART research graph Paper nodes."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from graph_utils import add_node, graph_indexes, load_graph, paper_id, write_graph


FIELD_RE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9_-]*)\s*=\s*(.+?)\s*,?\s*$", re.DOTALL)


def strip_wrappers(value: str) -> str:
    value = value.strip().rstrip(",").strip()
    if len(value) >= 2 and ((value[0] == "{" and value[-1] == "}") or (value[0] == '"' and value[-1] == '"')):
        value = value[1:-1]
    value = value.replace("\n", " ")
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def split_entries(text: str) -> list[tuple[str, str, str]]:
    entries: list[tuple[str, str, str]] = []
    i = 0
    while True:
        at = text.find("@", i)
        if at == -1:
            break
        match = re.match(r"@([A-Za-z]+)\s*[{(]\s*", text[at:])
        if not match:
            i = at + 1
            continue
        entry_type = match.group(1)
        start = at + match.end()
        comma = text.find(",", start)
        if comma == -1:
            break
        key = text[start:comma].strip()
        depth = 1
        quote = False
        j = comma + 1
        closing = "}" if text[at + match.end() - 1] != "(" else ")"
        while j < len(text):
            char = text[j]
            if char == '"' and text[j - 1] != "\\":
                quote = not quote
            elif not quote:
                if char in "{(":
                    depth += 1
                elif char in "})":
                    depth -= 1
                    if depth == 0 and char == closing:
                        break
            j += 1
        body = text[comma + 1 : j].strip()
        entries.append((entry_type, key, body))
        i = j + 1
    return entries


def parse_fields(body: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    current = ""
    depth = 0
    quote = False
    chunks: list[str] = []
    for char in body:
        if char == '"' and (not current or current[-1] != "\\"):
            quote = not quote
        elif not quote:
            if char in "{(":
                depth += 1
            elif char in "})" and depth > 0:
                depth -= 1
            elif char == "," and depth == 0:
                chunks.append(current)
                current = ""
                continue
        current += char
    if current.strip():
        chunks.append(current)

    for chunk in chunks:
        match = FIELD_RE.match(chunk)
        if match:
            fields[match.group(1).lower()] = strip_wrappers(match.group(2))
    return fields


def authors_to_list(author_field: str) -> list[str]:
    if not author_field:
        return []
    return [re.sub(r"\s+", " ", author).strip() for author in re.split(r"\s+and\s+", author_field) if author.strip()]


def ingest_bibtex(bib_path: Path, graph: dict) -> dict:
    nodes, edges = graph_indexes(graph)
    text = bib_path.read_text(encoding="utf-8-sig")
    manifest: list[dict] = []

    for entry_type, citekey, body in split_entries(text):
        fields = parse_fields(body)
        title = fields.get("title", citekey)
        doi = fields.get("doi", "")
        node_id = paper_id(citekey=citekey, doi=doi, title=title)
        data = {
            "citekey": citekey,
            "entry_type": entry_type.lower(),
            "title": title,
            "authors": authors_to_list(fields.get("author", "")),
            "year": fields.get("year", fields.get("date", ""))[:4],
            "journal": fields.get("journal", fields.get("journaltitle", "")),
            "doi": doi,
            "url": fields.get("url", ""),
            "abstract": fields.get("abstract", ""),
            "source_file": str(bib_path),
            "source_format": "bibtex",
        }
        add_node(nodes, node_id, "Paper", title or citekey, data)
        manifest.append({"id": node_id, "citekey": citekey, "title": title, "doi": doi})

    return {"nodes": nodes, "edges": edges, "manifest": manifest}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bib", required=True, help="Input .bib file")
    parser.add_argument("--out", required=True, help="Output graph JSON")
    parser.add_argument("--merge-graph", help="Existing graph JSON to merge into")
    parser.add_argument("--manifest", help="Optional bibliography manifest JSON")
    args = parser.parse_args()

    graph = load_graph(args.merge_graph)
    result = ingest_bibtex(Path(args.bib), graph)
    write_graph(result["nodes"], result["edges"], args.out)
    if args.manifest:
        manifest_path = Path(args.manifest)
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(result["manifest"], ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {args.out} with {len(result['nodes'])} nodes and {len(result['edges'])} edges")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
