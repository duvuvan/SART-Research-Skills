#!/usr/bin/env python3
"""Execute deterministic Deep Research protocol, deduplication, contradiction, and monitoring checks."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
from difflib import SequenceMatcher
from pathlib import Path


PROTOCOL_SECTIONS = [
    "research question", "eligibility", "information sources", "search", "selection process",
    "data collection", "data items", "risk of bias", "effect measure", "synthesis",
    "reporting bias", "certainty", "registration", "deviations",
]
SCREENING_STAGES = {"identified", "deduplicated", "title_abstract", "full_text", "included", "excluded"}


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames or [], [{key: (value or "").strip() for key, value in row.items()} for row in reader]


def normalize_doi(value: str) -> str:
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", value.strip(), flags=re.I).lower()


def normalize_title(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def normalize_stage(value: str) -> str:
    return re.sub(r"[^a-z]+", "_", value.lower()).strip("_")


def validate_protocol(protocol: Path, search_log: Path, screening: Path) -> dict:
    protocol_text = protocol.read_text(encoding="utf-8", errors="replace")
    headings = [re.sub(r"^#+\s*", "", line).strip().lower() for line in protocol_text.splitlines() if line.lstrip().startswith("#")]
    section_checks = {section: any(section in heading for heading in headings) for section in PROTOCOL_SECTIONS}
    search_fields, searches = read_csv(search_log)
    screening_fields, records = read_csv(screening)
    search_required = {"database", "query", "date", "results"}
    if "database/source" in search_fields:
        search_required.remove("database"); search_required.add("database/source")
    screening_required = {"record_id", "title", "screening_stage"}
    findings = []
    missing_search_fields = sorted(search_required - set(search_fields))
    missing_screening_fields = sorted(screening_required - set(screening_fields))
    if missing_search_fields:
        findings.append({"severity": "blocking", "code": "SEARCH_FIELDS", "detail": missing_search_fields})
    if missing_screening_fields:
        findings.append({"severity": "blocking", "code": "SCREENING_FIELDS", "detail": missing_screening_fields})
    empty_searches = [index + 2 for index, row in enumerate(searches) if any(not row.get(field, "") for field in search_required)]
    if empty_searches:
        findings.append({"severity": "blocking", "code": "INCOMPLETE_SEARCH_ROWS", "detail": empty_searches})
    ids = [row.get("record_id", "") for row in records]
    duplicate_ids = sorted({value for value in ids if value and ids.count(value) > 1})
    if duplicate_ids:
        findings.append({"severity": "blocking", "code": "DUPLICATE_RECORD_IDS", "detail": duplicate_ids})
    invalid_stages = sorted({normalize_stage(row.get("screening_stage", "")) for row in records if normalize_stage(row.get("screening_stage", "")) not in SCREENING_STAGES})
    if invalid_stages:
        findings.append({"severity": "blocking", "code": "INVALID_SCREENING_STAGE", "detail": invalid_stages})
    missing_reasons = [row.get("record_id") for row in records if normalize_stage(row.get("screening_stage", "")) == "excluded" and not row.get("exclusion_reason")]
    if missing_reasons:
        findings.append({"severity": "blocking", "code": "MISSING_EXCLUSION_REASON", "detail": missing_reasons})
    declared_results = 0
    for row in searches:
        try:
            declared_results += int(float(row.get("results", "0")))
        except ValueError:
            findings.append({"severity": "blocking", "code": "INVALID_SEARCH_COUNT", "detail": row.get("results")})
    if records and declared_results != len(records):
        findings.append({"severity": "blocking", "code": "IDENTIFICATION_COUNT_MISMATCH", "detail": {"search_results": declared_results, "row_level_records": len(records)}})
    missing_sections = [section for section, present in section_checks.items() if not present]
    if missing_sections:
        findings.append({"severity": "blocking", "code": "MISSING_PROTOCOL_SECTIONS", "detail": missing_sections})
    counts = {}
    for row in records:
        stage = normalize_stage(row.get("screening_stage", "unspecified"))
        counts[stage] = counts.get(stage, 0) + 1
    return {"schema": "sart-deep-research-protocol-audit-v1", "audited_at": dt.datetime.now(dt.timezone.utc).isoformat(), "protocol_sections": section_checks, "searches": len(searches), "screening_records": len(records), "stage_counts": counts, "declared_search_results": declared_results, "findings": findings, "passed": not any(item["severity"] == "blocking" for item in findings)}


def deduplicate(rows: list[dict[str, str]], threshold: float) -> tuple[list[dict[str, str]], list[dict]]:
    kept: list[dict[str, str]] = []
    audit: list[dict] = []
    for row in rows:
        doi = normalize_doi(row.get("doi", ""))
        title = normalize_title(row.get("title", ""))
        match_index = None
        reason = ""
        similarity = 0.0
        for index, existing in enumerate(kept):
            existing_doi = normalize_doi(existing.get("doi", ""))
            existing_title = normalize_title(existing.get("title", ""))
            if doi and existing_doi and doi == existing_doi:
                match_index, reason, similarity = index, "exact_doi", 1.0; break
            if title and existing_title:
                score = SequenceMatcher(None, title, existing_title).ratio()
                if score >= threshold and score > similarity:
                    match_index, reason, similarity = index, "fuzzy_title", score
        if match_index is None:
            kept.append(row)
        else:
            audit.append({"removed_record_id": row.get("record_id", ""), "kept_record_id": kept[match_index].get("record_id", ""), "reason": reason, "similarity": round(similarity, 4), "removed_title": row.get("title", ""), "kept_title": kept[match_index].get("title", "")})
    return kept, audit


def contradiction_inventory(graph: dict) -> dict:
    nodes = {node["id"]: node for node in graph.get("nodes", [])}
    records = []
    for claim_id, claim in nodes.items():
        if claim.get("type") != "Claim":
            continue
        related = [edge for edge in graph.get("edges", []) if edge.get("target") == claim_id and edge.get("type") in {"supports", "contradicts", "qualifies"}]
        grouped = {kind: [edge for edge in related if edge.get("type") == kind] for kind in ("supports", "contradicts", "qualifies")}
        status = "contested" if grouped["supports"] and grouped["contradicts"] else "contradicted_only" if grouped["contradicts"] else "supported_with_qualifiers" if grouped["supports"] and grouped["qualifies"] else "supported" if grouped["supports"] else "unresolved"
        records.append({"claim_id": claim_id, "claim": claim.get("label", ""), "status": status, **{key: [{"edge_id": edge["id"], "source": edge.get("source"), "source_label": nodes.get(edge.get("source"), {}).get("label", ""), "location": edge.get("data", {}).get("location", ""), "caveat": edge.get("data", {}).get("caveat", "")} for edge in value] for key, value in grouped.items()}})
    return {"schema": "sart-contradiction-inventory-v1", "records": records, "summary": {status: sum(item["status"] == status for item in records) for status in {item["status"] for item in records}}}


def paper_key(node: dict) -> str:
    data = node.get("data", {})
    doi = normalize_doi(str(data.get("doi", "")))
    return f"doi:{doi}" if doi else f"title:{normalize_title(str(data.get('title') or node.get('label', '')))}"


def monitor(baseline: dict, current: dict) -> dict:
    before = {paper_key(node): node for node in baseline.get("nodes", []) if node.get("type") == "Paper"}
    after = {paper_key(node): node for node in current.get("nodes", []) if node.get("type") == "Paper"}
    added = sorted(set(after) - set(before)); removed = sorted(set(before) - set(after))
    changed = []
    for key in sorted(set(before) & set(after)):
        old, new = before[key].get("data", {}), after[key].get("data", {})
        fields = {}
        for field in ("title", "year", "cited_by_count_openalex", "cited_by_count_semantic_scholar"):
            if old.get(field) != new.get(field):
                fields[field] = {"before": old.get(field), "after": new.get(field)}
        if fields:
            changed.append({"key": key, "changes": fields})
    return {"schema": "sart-literature-monitor-v1", "added": [{"key": key, "node": after[key]} for key in added], "removed": [{"key": key, "node": before[key]} for key in removed], "changed": changed, "summary": {"added": len(added), "removed": len(removed), "changed": len(changed)}}


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader(); writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate-protocol"); validate.add_argument("--protocol", type=Path, required=True); validate.add_argument("--search-log", type=Path, required=True); validate.add_argument("--screening", type=Path, required=True); validate.add_argument("--out", type=Path, required=True)
    dedup = sub.add_parser("deduplicate"); dedup.add_argument("--input", type=Path, required=True); dedup.add_argument("--out", type=Path, required=True); dedup.add_argument("--report", type=Path, required=True); dedup.add_argument("--threshold", type=float, default=0.92)
    contra = sub.add_parser("contradictions"); contra.add_argument("--graph", type=Path, required=True); contra.add_argument("--out", type=Path, required=True)
    watch = sub.add_parser("monitor"); watch.add_argument("--baseline", type=Path, required=True); watch.add_argument("--current", type=Path, required=True); watch.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "validate-protocol":
        payload = validate_protocol(args.protocol, args.search_log, args.screening); exit_code = 0 if payload["passed"] else 1
    elif args.command == "deduplicate":
        fields, rows = read_csv(args.input); kept, audit = deduplicate(rows, args.threshold); write_csv(args.out, fields, kept); payload = {"schema": "sart-deduplication-audit-v1", "input_records": len(rows), "kept_records": len(kept), "removed_records": len(audit), "matches": audit, "threshold": args.threshold}; args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"); print(json.dumps(payload["matches"])); return 0
    elif args.command == "contradictions":
        payload = contradiction_inventory(json.loads(args.graph.read_text(encoding="utf-8"))); exit_code = 0
    else:
        payload = monitor(json.loads(args.baseline.read_text(encoding="utf-8")), json.loads(args.current.read_text(encoding="utf-8"))); exit_code = 0
    args.out.parent.mkdir(parents=True, exist_ok=True); args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"); print(json.dumps(payload.get("summary", {"passed": payload.get("passed")})))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
