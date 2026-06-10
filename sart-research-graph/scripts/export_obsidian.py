#!/usr/bin/env python3
"""
export_obsidian.py — SART Obsidian Notes Exporter

Convert research_graph.json to Obsidian-style Markdown notes with
YAML frontmatter and [[wikilinks]].

Usage:
    python export_obsidian.py --graph <project>/graph/research_graph.json \
                              --out-dir <project>/exports/obsidian/

Output folders:
    obsidian/claims/       <- one note per Claim node
    obsidian/papers/       <- one note per Paper node
    obsidian/evidence/     <- one note per Evidence node
    obsidian/sections/     <- one note per ManuscriptSection node
    obsidian/methods/      <- one note per Method/Standard node
    obsidian/datasets/     <- one note per Dataset node

Requirements: Python standard library only.
"""

import argparse
import json
import re
import sys
from pathlib import Path

TYPE_FOLDER = {
    "Claim": "claims",
    "Paper": "papers",
    "Evidence": "evidence",
    "CounterEvidence": "evidence",
    "ManuscriptSection": "sections",
    "Method": "methods",
    "Standard": "methods",
    "Dataset": "datasets",
    "Limitation": "claims",
    "Recommendation": "claims",
}


def safe_filename(text: str) -> str:
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", text)[:80]


def build_note(node: dict, edges: list[dict], nodes_by_id: dict[str, dict]) -> str:
    ntype = node.get("type", "")
    nid = node["id"]

    # YAML frontmatter
    meta_lines = [
        "---",
        f'id: "{nid}"',
        f'type: "{ntype}"',
    ]
    if node.get("citekey"):
        meta_lines.append(f'citekey: "{node["citekey"]}"')
    if node.get("year"):
        meta_lines.append(f'year: {node["year"]}')
    if node.get("doi"):
        meta_lines.append(f'doi: "{node["doi"]}"')
    if node.get("status"):
        meta_lines.append(f'status: "{node["status"]}"')
    if node.get("claim_type"):
        meta_lines.append(f'claim_type: "{node["claim_type"]}"')
    meta_lines.append("---")
    meta_lines.append("")

    # Title
    if ntype == "Paper":
        title = node.get("title") or node.get("citekey", nid)
        body = [f"# {title}", ""]
        authors = node.get("authors", [])
        if authors:
            body.append(f"**Authors:** {', '.join(authors)}")
        if node.get("year"):
            body.append(f"**Year:** {node['year']}")
        if node.get("journal"):
            body.append(f"**Journal:** {node['journal']}")
        if node.get("doi"):
            body.append(f"**DOI:** [{node['doi']}](https://doi.org/{node['doi']})")
        if node.get("abstract"):
            body.extend(["", "## Abstract", "", node["abstract"][:500] + ("..." if len(node.get("abstract","")) > 500 else "")])
    elif ntype == "Claim":
        body = [f"# Claim: {nid}", "", node.get("text", ""), ""]
        if node.get("caveat"):
            body.extend([f"**Caveat:** {node['caveat']}", ""])
        if node.get("status"):
            body.extend([f"**Evidence status:** {node['status']}", ""])
    elif ntype == "Evidence":
        src = node.get("source_paper", "")
        src_note = f"[[{src}]]" if src else "unknown"
        body = [f"# Evidence: {nid}", "", f"**Source:** {src_note}", ""]
        if node.get("location"):
            body.append(f"**Location:** {node['location']}")
        if node.get("summary"):
            body.extend(["", "## Summary", "", node["summary"]])
    elif ntype == "ManuscriptSection":
        body = [f"# Section: {node.get('name', nid)}", ""]
    else:
        body = [f"# {ntype}: {node.get('name') or node.get('title') or nid}", ""]

    body.append("")

    # Backlinks section
    outgoing = [(e["target"], e["type"]) for e in edges if e["source"] == nid]
    incoming = [(e["source"], e["type"]) for e in edges if e["target"] == nid]

    if outgoing:
        body.append("## Links →")
        for tgt_id, rel in outgoing:
            tgt = nodes_by_id.get(tgt_id, {})
            tgt_label = tgt.get("citekey") or tgt.get("name") or tgt.get("title") or tgt_id
            body.append(f"- `{rel}` → [[{tgt_id}|{tgt_label}]]")
        body.append("")

    if incoming:
        body.append("## ← Linked from")
        for src_id, rel in incoming:
            src = nodes_by_id.get(src_id, {})
            src_label = src.get("citekey") or src.get("name") or src.get("title") or src_id
            body.append(f"- [[{src_id}|{src_label}]] `{rel}`")
        body.append("")

    return "\n".join(meta_lines + body)


def main():
    parser = argparse.ArgumentParser(description="Export SART graph to Obsidian-style Markdown notes.")
    parser.add_argument("--graph", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()

    if not args.graph.exists():
        print(f"[ERROR] Graph not found: {args.graph}", file=sys.stderr)
        sys.exit(1)

    graph = json.loads(args.graph.read_text(encoding="utf-8"))
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    nodes_by_id = {n["id"]: n for n in nodes}

    written = 0
    for node in nodes:
        ntype = node.get("type", "Other")
        folder = TYPE_FOLDER.get(ntype, "other")
        out_dir = args.out_dir / folder
        out_dir.mkdir(parents=True, exist_ok=True)

        note = build_note(node, edges, nodes_by_id)
        label = node.get("citekey") or node.get("name") or node.get("title") or node["id"]
        filename = safe_filename(f"{node['id']}") + ".md"
        (out_dir / filename).write_text(note, encoding="utf-8")
        written += 1

    print(f"✅  Wrote {written} Obsidian notes to: {args.out_dir}")


if __name__ == "__main__":
    main()
