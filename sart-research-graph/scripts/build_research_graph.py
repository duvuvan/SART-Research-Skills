#!/usr/bin/env python3
"""
build_research_graph.py — SART Research Graph Builder

Parse citation_crosswalk_*.md files into a research_graph.json file
conforming to the sart-research-graph-v1 schema.

Usage:
    python build_research_graph.py --crosswalk-dir <project> --out <project>/graph/research_graph.json

Requirements: Python standard library only.
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


SCHEMA_VERSION = "sart-research-graph-v1"

# Column header patterns (case-insensitive partial match)
COL_CLAIM = re.compile(r"manuscript claim|section role|claim", re.I)
COL_SOURCE_TYPE = re.compile(r"source type", re.I)
COL_CITATION = re.compile(r"citation|key|citekey", re.I)
COL_TITLE = re.compile(r"source title|title|local file", re.I)
COL_LOCATION = re.compile(r"location|page|loc", re.I)
COL_EVIDENCE = re.compile(r"evidence used|evidence", re.I)
COL_CAVEAT = re.compile(r"use and caveat|caveat|caveat/note", re.I)

EVIDENCE_STATUS_MAP = {
    "supported": "supported",
    "cautiously supported": "cautiously supported",
    "cautious": "cautiously supported",
    "unsupported": "unsupported",
    "contradictory": "contradictory",
    "needs evidence": "needs evidence",
    "needs": "needs evidence",
}


def parse_md_table(text: str) -> list[dict]:
    """Parse a Markdown pipe table into a list of dicts keyed by column header."""
    rows = []
    headers = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not headers:
            headers = cells
            continue
        if all(re.match(r"[-:]+$", c.replace(" ", "")) for c in cells if c):
            continue  # separator row
        if len(cells) >= len(headers):
            rows.append(dict(zip(headers, cells)))
    return rows


def find_col(headers: list[str], pattern: re.Pattern) -> str | None:
    for h in headers:
        if pattern.search(h):
            return h
    return None


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]


def infer_evidence_status(caveat: str, claim_text: str) -> str:
    caveat_lower = (caveat or "").lower()
    for key, val in EVIDENCE_STATUS_MAP.items():
        if key in caveat_lower:
            return val
    return "cautiously supported" if caveat_lower else "supported"


def process_crosswalk_file(filepath: Path, graph: dict, section_slug: str):
    text = filepath.read_text(encoding="utf-8", errors="replace")
    rows = parse_md_table(text)
    if not rows:
        return

    sample_keys = list(rows[0].keys()) if rows else []
    col_claim = find_col(sample_keys, COL_CLAIM)
    col_source_type = find_col(sample_keys, COL_SOURCE_TYPE)
    col_citation = find_col(sample_keys, COL_CITATION)
    col_title = find_col(sample_keys, COL_TITLE)
    col_location = find_col(sample_keys, COL_LOCATION)
    col_evidence = find_col(sample_keys, COL_EVIDENCE)
    col_caveat = find_col(sample_keys, COL_CAVEAT)

    # Ensure ManuscriptSection node exists
    section_id = f"section-{section_slug}"
    if not any(n["id"] == section_id for n in graph["nodes"]):
        graph["nodes"].append({
            "id": section_id,
            "type": "ManuscriptSection",
            "name": section_slug.replace("-", " ").title(),
            "source_file": filepath.name,
        })

    existing_node_ids = {n["id"] for n in graph["nodes"]}
    existing_edge_keys = {(e["source"], e["target"], e["type"]) for e in graph["edges"]}

    for i, row in enumerate(rows):
        claim_text = (row.get(col_claim) or "").strip() if col_claim else ""
        citation_key = (row.get(col_citation) or "").strip() if col_citation else ""
        source_title = (row.get(col_title) or "").strip() if col_title else ""
        location = (row.get(col_location) or "").strip() if col_location else ""
        evidence_text = (row.get(col_evidence) or "").strip() if col_evidence else ""
        caveat = (row.get(col_caveat) or "").strip() if col_caveat else ""
        source_type = (row.get(col_source_type) or "literature").strip() if col_source_type else "literature"

        if not claim_text or claim_text.startswith("---"):
            continue

        # Claim node
        claim_id = f"claim-{section_slug}-{i+1:03d}"
        status = infer_evidence_status(caveat, claim_text)
        claim_type = "mechanism" if any(kw in claim_text.lower() for kw in ["may", "could", "contribut", "suggest", "likely"]) else "background"
        if not any(n["id"] == claim_id for n in graph["nodes"]):
            graph["nodes"].append({
                "id": claim_id,
                "type": "Claim",
                "claim_type": claim_type,
                "text": claim_text,
                "status": status,
                "section": section_slug,
                "caveat": caveat or None,
                "source_file": filepath.name,
            })
            existing_node_ids.add(claim_id)

        # claim → section edge
        edge_key = (claim_id, section_id, "belongs_to_section")
        if edge_key not in existing_edge_keys:
            graph["edges"].append({"source": claim_id, "target": section_id, "type": "belongs_to_section"})
            existing_edge_keys.add(edge_key)

        if not citation_key:
            continue

        # Paper node (stub if not already present)
        paper_id = f"paper-{slugify(citation_key)}"
        if paper_id not in existing_node_ids:
            graph["nodes"].append({
                "id": paper_id,
                "type": "Paper",
                "citekey": citation_key,
                "title": source_title or citation_key,
                "source_type": source_type,
            })
            existing_node_ids.add(paper_id)

        # Evidence node
        ev_id = f"ev-{slugify(citation_key)}-{section_slug}-{i+1:03d}"
        if ev_id not in existing_node_ids:
            graph["nodes"].append({
                "id": ev_id,
                "type": "Evidence",
                "source_paper": paper_id,
                "location": location or None,
                "summary": evidence_text or None,
            })
            existing_node_ids.add(ev_id)

        # Evidence → Claim edge
        rel = "contradicts" if "contradict" in (caveat + evidence_text).lower() else "supports"
        edge_key = (ev_id, claim_id, rel)
        if edge_key not in existing_edge_keys:
            graph["edges"].append({
                "source": ev_id,
                "target": claim_id,
                "type": rel,
                "location": location or None,
                "strength": status,
            })
            existing_edge_keys.add(edge_key)

        # Paper → Evidence edge
        edge_key = (paper_id, ev_id, "derived_from")
        if edge_key not in existing_edge_keys:
            graph["edges"].append({"source": paper_id, "target": ev_id, "type": "derived_from"})
            existing_edge_keys.add(edge_key)


def build_graph(crosswalk_dir: Path, project_name: str = "") -> dict:
    graph = {
        "schema": SCHEMA_VERSION,
        "project": project_name or crosswalk_dir.name,
        "created": datetime.now(timezone.utc).isoformat(),
        "nodes": [],
        "edges": [],
    }

    files = sorted(crosswalk_dir.rglob("citation_crosswalk_*.md"))
    if not files:
        print(f"[WARN] No citation_crosswalk_*.md files found in {crosswalk_dir}", file=sys.stderr)
        return graph

    for f in files:
        section_slug = re.sub(r"^citation_crosswalk_", "", f.stem)
        print(f"  Processing: {f.name} → section '{section_slug}'")
        process_crosswalk_file(f, graph, section_slug)

    print(f"\n  Nodes: {len(graph['nodes'])}  Edges: {len(graph['edges'])}")
    return graph


def main():
    parser = argparse.ArgumentParser(
        description="Build SART research_graph.json from citation_crosswalk_*.md files."
    )
    parser.add_argument("--crosswalk-dir", required=True, type=Path,
                        help="Directory to search recursively for citation_crosswalk_*.md files.")
    parser.add_argument("--out", required=True, type=Path,
                        help="Output path for research_graph.json.")
    parser.add_argument("--project", default="", help="Project name to embed in graph metadata.")
    args = parser.parse_args()

    if not args.crosswalk_dir.exists():
        print(f"[ERROR] crosswalk-dir not found: {args.crosswalk_dir}", file=sys.stderr)
        sys.exit(1)

    print(f"Building research graph from: {args.crosswalk_dir}")
    graph = build_graph(args.crosswalk_dir, args.project)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(graph, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n✅  Graph written to: {args.out}")


if __name__ == "__main__":
    main()
