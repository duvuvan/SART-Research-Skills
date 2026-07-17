#!/usr/bin/env python3
"""Audit claim-evidence edges against local source locators and lexical support."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


STOP = {"the", "a", "an", "and", "or", "of", "to", "in", "for", "with", "is", "are", "was", "were", "that", "this", "by", "on", "as", "at", "from"}


def tokens(text: str) -> set[str]:
    return {word for word in re.findall(r"[A-Za-z0-9][A-Za-z0-9_.-]+", text.lower()) if word not in STOP and len(word) > 2}


def overlap(left: str, right: str) -> float:
    wanted = tokens(left)
    return len(wanted & tokens(right)) / len(wanted) if wanted else 0.0


def source_path(data: dict, source_root: Path) -> Path | None:
    for key in ("local_file", "source_file", "file", "path"):
        value = data.get(key)
        if not value:
            continue
        path = Path(str(value))
        if not path.is_absolute():
            path = source_root / path
        return path
    return None


def locate(text: str, locator: str, evidence: str) -> tuple[bool, str]:
    lines = text.splitlines()
    locator_lower = locator.lower().strip()
    evidence_tokens = tokens(evidence)
    best = ""
    if locator_lower:
        for index, line in enumerate(lines):
            if locator_lower in line.lower():
                return True, "\n".join(lines[max(0, index - 2): index + 5])[:4000]
    best_score = 0.0
    for index in range(0, len(lines), 4):
        excerpt = "\n".join(lines[index:index + 8])
        score = len(evidence_tokens & tokens(excerpt)) / len(evidence_tokens) if evidence_tokens else 0.0
        if score > best_score:
            best_score, best = score, excerpt
    return False, best[:4000]


def audit(graph: dict, source_root: Path, threshold: float) -> dict:
    nodes = {node["id"]: node for node in graph.get("nodes", [])}
    records = []
    for edge in graph.get("edges", []):
        if edge.get("type") not in {"supports", "qualifies", "contradicts"}:
            continue
        source = nodes.get(edge.get("source"), {})
        claim = nodes.get(edge.get("target"), {})
        edge_data = edge.get("data", {})
        source_data = source.get("data", {})
        claim_text = claim.get("data", {}).get("claim") or claim.get("label", "")
        evidence = edge_data.get("evidence") or source_data.get("evidence") or source.get("label", "")
        locator = edge_data.get("location") or source_data.get("location") or ""
        path = source_path({**source_data, **edge_data}, source_root)
        record = {"edge_id": edge["id"], "claim_id": claim.get("id"), "relation": edge.get("type"), "locator": locator, "source_path": str(path) if path else ""}
        if not locator:
            record.update(status="anchorless", score=0.0, reason="No source locator is recorded")
        elif not path:
            record.update(status="source_unlinked", score=0.0, reason="Locator exists but no local source file is linked")
        elif not path.exists():
            record.update(status="source_missing", score=0.0, reason="Linked local source file does not exist")
        else:
            text = path.read_text(encoding="utf-8", errors="replace")
            locator_found, excerpt = locate(text, locator, evidence)
            evidence_score = overlap(evidence, excerpt)
            claim_score = overlap(claim_text, excerpt)
            score = max(evidence_score, claim_score)
            if locator_found and score >= threshold:
                status = "locator_supported"
            elif locator_found:
                status = "locator_found_low_support"
            elif score >= threshold:
                status = "support_found_locator_mismatch"
            else:
                status = "not_supported_by_local_text"
            record.update(status=status, score=round(score, 4), locator_found=locator_found, excerpt=excerpt)
        records.append(record)
    terminal = {
        "anchorless",
        "source_unlinked",
        "source_missing",
        "locator_found_low_support",
        "support_found_locator_mismatch",
        "not_supported_by_local_text",
    }
    return {"schema": "sart-claim-faithfulness-audit-v1", "method": "local locator plus lexical overlap; semantic scientific judgment remains human/independent-model work", "records": records, "summary": {"total": len(records), "terminal_findings": sum(r["status"] in terminal for r in records)}}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", type=Path, required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--threshold", type=float, default=0.35)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    payload = audit(json.loads(args.graph.read_text(encoding="utf-8")), args.source_root, args.threshold)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(payload["summary"]))
    return 1 if args.strict and payload["summary"]["terminal_findings"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
