#!/usr/bin/env python3
"""Map manuscript statements through claims and exact evidence spans to sources and graph edges."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


PASSING = {"supported", "partially_supported"}
REQUIRED_DIMENSIONS = {"population", "intervention_or_exposure", "comparator", "outcome", "magnitude", "direction", "time", "conditions", "modality", "negation"}
INTERNAL_SOURCE_HINTS = {"internal", "dataset", "analysis code", "code", "study data", "raw data", "processed data"}
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have", "in",
    "is", "it", "of", "on", "or", "that", "the", "this", "to", "was", "were", "with",
}
VERB_HINTS = {
    "is", "are", "was", "were", "has", "have", "had", "shows", "show", "suggests", "suggest",
    "increases", "increase", "decreases", "decrease", "improves", "improve", "reduces", "reduce",
    "causes", "cause", "supports", "support", "predicts", "predict", "demonstrates", "demonstrate",
    "can", "may", "might", "should", "requires", "require", "indicates", "indicate",
}


def digest_id(prefix: str, *parts: object) -> str:
    normalized = "|".join(re.sub(r"\s+", " ", str(part)).strip().lower() for part in parts)
    return f"{prefix}-{hashlib.sha256(normalized.encode('utf-8')).hexdigest()[:14]}"


def normalize_text(text: str) -> str:
    text = re.sub(r"\[@[^\]]+\]", " ", text)
    text = re.sub(r"\[(?:\d+\s*(?:[-,;]\s*\d+)*)\]", " ", text)
    return " ".join(re.findall(r"[^\W_]+(?:\.\d+)?%?", text.lower(), flags=re.UNICODE))


def tokens(text: str) -> set[str]:
    return {token for token in normalize_text(text).split() if token not in STOPWORDS and len(token) > 2}


def similarity(left: str, right: str) -> float:
    a, b = tokens(left), tokens(right)
    return len(a & b) / len(a | b) if a and b else 0.0


def citation_key(value: str) -> str:
    return value.strip().lstrip("@").lower()


def extract_citations(text: str) -> list[dict]:
    records: list[dict] = []
    occupied: list[tuple[int, int]] = []
    for match in re.finditer(r"\[@([^\]]+)\]", text):
        keys = [citation_key(item) for item in re.findall(r"@([A-Za-z0-9_.:-]+)", match.group(0))]
        records.append({"style": "pandoc", "raw": match.group(0), "keys": keys, "start": match.start(), "end": match.end()})
        occupied.append((match.start(), match.end()))
    for match in re.finditer(r"\[((?:\d+\s*(?:[-,;]\s*\d+)*))\]", text):
        if any(start <= match.start() < end for start, end in occupied):
            continue
        numbers = re.findall(r"\d+", match.group(1))
        records.append({"style": "numeric", "raw": match.group(0), "keys": [f"ref-{number}" for number in numbers], "start": match.start(), "end": match.end()})
    for match in re.finditer(r"\(([A-Z][A-Za-z'-]+(?:\s+et\s+al\.)?,?\s+(?:19|20)\d{2}[a-z]?)\)", text):
        if any(start <= match.start() < end for start, end in occupied):
            continue
        key = "author-year-" + re.sub(r"[^a-z0-9]+", "-", match.group(1).lower()).strip("-")
        records.append({"style": "author-year", "raw": match.group(0), "keys": [key], "start": match.start(), "end": match.end()})
    return sorted(records, key=lambda row: row["start"])


def sentence_spans(text: str) -> list[tuple[int, int, str]]:
    records = []
    for match in re.finditer(r"\S(?:.*?\S)?(?:[.!?](?=\s|$)|$)", text):
        value = match.group(0).strip()
        if value:
            start = match.start() + len(match.group(0)) - len(match.group(0).lstrip())
            records.append((start, match.end(), value))
    return records


def assertive(text: str) -> bool:
    word_list = re.findall(r"[^\W_]+", text.lower(), flags=re.UNICODE)
    return bool(set(word_list) & VERB_HINTS) or bool(re.search(r"\b\w+(?:ed|ing)\b", text.lower())) or bool(re.search(r"(?<!\w)[-+]?\d+(?:\.\d+)?%?", text))


def scan_manuscript(text: str, source: str = "manuscript.md") -> dict:
    lines = text.splitlines()
    source_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    document_id = digest_id("DOC", source, source_hash)
    sections: list[dict] = []
    statements: list[dict] = []
    section_path: list[str] = ["Front matter"]
    section_id = digest_id("SEC", document_id, *section_path)
    sections.append({"section_id": section_id, "title": section_path[-1], "path": section_path.copy(), "line": 1})
    in_code = False
    block: list[tuple[int, str]] = []
    occurrences: Counter[str] = Counter()

    def flush() -> None:
        nonlocal block
        if not block:
            return
        paragraph_text = " ".join(value.strip() for _, value in block if value.strip())
        if not paragraph_text:
            block = []
            return
        paragraph_id = digest_id("PAR", section_id, block[0][0], paragraph_text)
        for start, end, sentence in sentence_spans(paragraph_text):
            normalized = normalize_text(sentence)
            occurrences[normalized] += 1
            statement_id = digest_id("MS", document_id, section_id, normalized, occurrences[normalized])
            citations = extract_citations(sentence)
            statements.append(
                {
                    "statement_id": statement_id,
                    "section_id": section_id,
                    "section_path": section_path.copy(),
                    "paragraph_id": paragraph_id,
                    "line_start": block[0][0],
                    "line_end": block[-1][0],
                    "paragraph_char_start": start,
                    "paragraph_char_end": end,
                    "text": sentence,
                    "text_sha256": hashlib.sha256(sentence.encode("utf-8")).hexdigest(),
                    "assertive": assertive(sentence),
                    "citation_markers": citations,
                }
            )
        block = []

    for line_number, raw in enumerate(lines, 1):
        stripped = raw.strip()
        if stripped.startswith("```"):
            flush()
            in_code = not in_code
            continue
        if in_code:
            continue
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*$", stripped)
        if heading:
            flush()
            level = len(heading.group(1))
            title = re.sub(r"\s+#+$", "", heading.group(2)).strip()
            section_path = section_path[: max(0, level - 1)] + [title]
            section_id = digest_id("SEC", document_id, *section_path)
            sections.append({"section_id": section_id, "title": title, "path": section_path.copy(), "line": line_number})
            continue
        if not stripped or stripped.startswith(("|", "<!--")):
            flush()
            continue
        cleaned = re.sub(r"^[-*+]\s+|^\d+[.)]\s+", "", stripped)
        block.append((line_number, cleaned))
    flush()
    return {
        "schema": "sart-manuscript-map-v3",
        "source": source,
        "source_sha256": source_hash,
        "document_id": document_id,
        "sections": sections,
        "statements": statements,
        "summary": {
            "sections": len(sections),
            "statements": len(statements),
            "assertive_statements": sum(row["assertive"] for row in statements),
            "statements_with_citations": sum(bool(row["citation_markers"]) for row in statements),
        },
    }


def relation_passes(record: dict) -> bool:
    semantic = record.get("semantic", {})
    if not semantic.get("valid"):
        return False
    relation = str(record.get("intended_relation", "supports")).lower()
    verdict = str(semantic.get("verdict", ""))
    return verdict == "contradicted" if relation == "contradicts" else verdict in PASSING


def match_statement(record: dict, statements: list[dict], by_id: dict[str, dict]) -> dict:
    explicit = str(record.get("manuscript_statement_id", "")).strip()
    if explicit:
        return {"statement": by_id.get(explicit), "method": "explicit_id", "confidence": 1.0, "approved": explicit in by_id}
    claim = str(record.get("claim_text", ""))
    normalized_claim = normalize_text(claim)
    exact = [row for row in statements if normalize_text(row["text"]) == normalized_claim]
    if len(exact) == 1:
        return {"statement": exact[0], "method": "exact_text", "confidence": 1.0, "approved": True}
    contained = [row for row in statements if normalized_claim and (normalized_claim in normalize_text(row["text"]) or normalize_text(row["text"]) in normalized_claim)]
    if len(contained) == 1 and similarity(claim, contained[0]["text"]) >= 0.8:
        return {"statement": contained[0], "method": "contained_text", "confidence": similarity(claim, contained[0]["text"]), "approved": True}
    ranked = sorted(((similarity(claim, row["text"]), row) for row in statements), key=lambda item: item[0], reverse=True)
    if ranked and ranked[0][0] >= 0.65 and (len(ranked) == 1 or ranked[0][0] - ranked[1][0] >= 0.08):
        return {"statement": ranked[0][1], "method": "fuzzy_candidate", "confidence": round(ranked[0][0], 4), "approved": False}
    return {"statement": None, "method": "unmatched", "confidence": 0.0, "approved": False}


def ratio(numerator: int, denominator: int) -> float | None:
    return round(numerator / denominator, 4) if denominator else None


def source_is_internal(record: dict) -> bool:
    source_type = str(record.get("source_type", "")).strip().lower()
    return any(hint in source_type for hint in INTERNAL_SOURCE_HINTS)


def source_status_map(payload: dict | None) -> dict[str, dict]:
    if not payload:
        return {}
    return {str(row.get("node_id") or row.get("source_id")): row for row in payload.get("records", [])}


def add_node(nodes: dict[str, dict], node_id: str, node_type: str, label: str, data: dict | None = None) -> None:
    if node_id not in nodes:
        nodes[node_id] = {"id": node_id, "type": node_type, "label": label[:240], "data": data or {}}
    elif data:
        nodes[node_id]["data"].update({key: value for key, value in data.items() if value not in (None, "", [])})


def add_edge(edges: dict[str, dict], source: str, target: str, relation: str, data: dict | None = None) -> None:
    edge_id = digest_id("R", source, relation, target, json.dumps(data or {}, sort_keys=True, ensure_ascii=False))
    edges[edge_id] = {"id": edge_id, "source": source, "target": target, "type": relation, "data": data or {}}


def build_bundle(manuscript_map: dict, claim_audit: dict, citation_verification: dict | None = None) -> dict:
    statements = manuscript_map.get("statements", [])
    by_statement = {row["statement_id"]: row for row in statements}
    status_by_source = source_status_map(citation_verification)
    findings: list[dict] = []
    ledger: list[dict] = []
    nodes: dict[str, dict] = {}
    edges: dict[str, dict] = {}
    doc_id = manuscript_map.get("document_id", "DOC-unknown")
    add_node(nodes, doc_id, "Manuscript", Path(str(manuscript_map.get("source", "manuscript"))).name, {"source_sha256": manuscript_map.get("source_sha256", "")})
    for section in manuscript_map.get("sections", []):
        add_node(nodes, section["section_id"], "ManuscriptSection", section["title"], {"path": section.get("path", []), "line": section.get("line")})
        add_edge(edges, doc_id, section["section_id"], "contains_section")
    citation_nodes: dict[tuple[str, str], str] = {}
    for statement in statements:
        sid = statement["statement_id"]
        add_node(nodes, sid, "ManuscriptStatement", statement["text"], {key: statement.get(key) for key in ("line_start", "line_end", "paragraph_id", "assertive", "text_sha256")})
        add_edge(edges, statement["section_id"], sid, "contains_statement")
        for marker_index, marker in enumerate(statement.get("citation_markers", []), 1):
            for key in marker.get("keys", []):
                act_id = digest_id("CA", sid, key, marker_index)
                citation_nodes[(sid, citation_key(key))] = act_id
                add_node(nodes, act_id, "CitationAct", marker["raw"], {"citation_key": key, "style": marker["style"], "manuscript_statement_id": sid})
                add_edge(edges, sid, act_id, "has_citation", {"raw": marker["raw"]})

    external_links = 0
    exact_trace_links = 0
    semantic_links = 0
    relation_passing_links = 0
    citation_aligned_links = 0
    source_identity_links = 0
    dimension_complete_links = 0
    mapped_claim_units: defaultdict[str, list[dict]] = defaultdict(list)
    matched_citation_acts: set[str] = set()

    for record in claim_audit.get("records", []):
        claim_id = str(record.get("subclaim_id") or record.get("claim_id"))
        evidence_link_id = str(record.get("evidence_link_id") or claim_id)
        match = match_statement(record, statements, by_statement)
        statement = match["statement"]
        source_id = str(record.get("source_id") or digest_id("SRC", record.get("source_file", ""), record.get("source_title", "")))
        semantic = record.get("semantic", {})
        relation = str(record.get("intended_relation", "supports")).lower()
        passing = relation_passes(record)
        internal = source_is_internal(record)
        keys = [citation_key(value) for value in record.get("citation_keys", []) if citation_key(value)]
        marker_ids = [citation_nodes[(statement["statement_id"], key)] for key in keys if statement and (statement["statement_id"], key) in citation_nodes]
        source_status = status_by_source.get(source_id, {})
        evidence_spans = [str(value) for value in semantic.get("evidence_spans", []) if str(value).strip()]
        importance = str(record.get("importance", "unspecified")).lower()
        dimensions = semantic.get("dimension_checks", {}) if isinstance(semantic.get("dimension_checks", {}), dict) else {}
        dimension_complete = importance != "major" or (REQUIRED_DIMENSIONS <= set(dimensions) and all(str(dimensions[key]) in {"supported", "not_applicable"} for key in REQUIRED_DIMENSIONS))
        identity_review = str(record.get("source_identity_review", "")).lower()
        manual_identity_ok = identity_review in {"manually_verified", "no_persistent_identifier", "update_reviewed"} and bool(str(record.get("source_identity_reviewer", "")).strip()) and bool(str(record.get("source_identity_rationale", "")).strip())
        provider_identity_ok = source_status.get("status") == "verified" and source_status.get("identity_status") != "metadata_mismatch" and source_status.get("integrity_status") != "retracted"
        source_identity_ok = internal or ((manual_identity_ok or provider_identity_ok) and source_status.get("integrity_status") != "retracted" and source_status.get("status") != "metadata_mismatch")
        citation_role_ok = internal or str(record.get("citation_role", "")).strip().lower() not in {"", "unspecified"}
        partial_applied = True
        if semantic.get("verdict") == "partially_supported":
            qualified = normalize_text(str(semantic.get("qualified_claim", "")))
            statement_text = normalize_text(statement.get("text", "")) if statement else ""
            partial_applied = bool(qualified and (qualified == statement_text or qualified in statement_text))
        complete = bool(
            match["approved"]
            and record.get("locator_status") == "located"
            and record.get("source_sha256")
            and semantic.get("valid")
            and passing
            and evidence_spans
            and dimension_complete
            and source_identity_ok
            and citation_role_ok
            and partial_applied
            and (internal or (keys and marker_ids))
        )
        ledger_row = {
            "claim_id": record.get("claim_id", claim_id),
            "subclaim_id": claim_id,
            "evidence_link_id": evidence_link_id,
            "claim_text": record.get("claim_text", ""),
            "importance": record.get("importance", "unspecified"),
            "claim_type": record.get("claim_type", "unspecified"),
            "manuscript_statement_id": statement.get("statement_id", "") if statement else "",
            "manuscript_match": {"method": match["method"], "confidence": match["confidence"], "approved": match["approved"]},
            "citation_keys": keys,
            "citation_role": record.get("citation_role", "unspecified"),
            "citation_act_ids": marker_ids,
            "source_id": source_id,
            "source_file": record.get("source_file", ""),
            "source_sha256": record.get("source_sha256", ""),
            "source_status": source_status,
            "source_identity_review": record.get("source_identity_review", ""),
            "source_identity_reviewer": record.get("source_identity_reviewer", ""),
            "source_identity_rationale": record.get("source_identity_rationale", ""),
            "source_identity_ok": source_identity_ok,
            "locator": record.get("locator", ""),
            "locator_status": record.get("locator_status", ""),
            "locator_excerpt_sha256": record.get("locator_excerpt_sha256", ""),
            "evidence_spans": evidence_spans,
            "semantic_verdict": semantic.get("verdict", ""),
            "semantic_valid": bool(semantic.get("valid")),
            "dimension_checks": dimensions,
            "dimension_checks_complete": dimension_complete,
            "intended_relation": relation,
            "relation_passes": passing,
            "partial_support_applied_to_manuscript": partial_applied,
            "negative_constraints": record.get("negative_constraints", []),
            "terminal_findings": record.get("terminal_findings", []),
            "traceability_complete": complete,
        }
        ledger.append(ledger_row)
        mapped_claim_units[claim_id].append(ledger_row)

        add_node(nodes, claim_id, "Claim", str(record.get("claim_text", claim_id)), {"claim_id": record.get("claim_id", claim_id), "subclaim_id": claim_id, "importance": record.get("importance", "unspecified"), "claim_type": record.get("claim_type", "unspecified")})
        add_node(nodes, source_id, "Paper" if not internal else "Dataset", str(record.get("source_title") or Path(str(record.get("source_file", source_id))).name), {"source_file": record.get("source_file", ""), "source_sha256": record.get("source_sha256", ""), "doi": record.get("doi", ""), "verification": source_status})
        if statement:
            add_edge(edges, statement["statement_id"], claim_id, "expresses", {"match_method": match["method"], "match_confidence": match["confidence"], "approved": match["approved"]})
        for span_index, span in enumerate(evidence_spans, 1):
            span_id = digest_id("ES", evidence_link_id, span_index, span, record.get("locator_excerpt_sha256", ""))
            add_node(nodes, span_id, "EvidenceSpan", span, {"evidence_link_id": evidence_link_id, "locator": record.get("locator", ""), "locator_excerpt_sha256": record.get("locator_excerpt_sha256", ""), "source_sha256": record.get("source_sha256", ""), "semantic_verdict": semantic.get("verdict", "")})
            add_edge(edges, span_id, source_id, "derived_from", {"location": record.get("locator", ""), "source_sha256": record.get("source_sha256", "")})
            add_edge(edges, span_id, claim_id, relation, {"location": record.get("locator", ""), "evidence_link_id": evidence_link_id, "semantic_verdict": semantic.get("verdict", ""), "semantic_valid": semantic.get("valid", False), "caveat": semantic.get("caveat", ""), "qualified_claim": semantic.get("qualified_claim", "")})
        for act_id in marker_ids:
            matched_citation_acts.add(act_id)
            add_edge(edges, act_id, source_id, "cites_source", {"citation_role": record.get("citation_role", "unspecified")})
            add_edge(edges, act_id, claim_id, "cites_for", {"intended_relation": relation, "evidence_link_id": evidence_link_id})

        if not match["approved"]:
            findings.append({"severity": "P1" if not statement else "P2", "code": "claim_manuscript_anchor_unapproved", "subclaim_id": claim_id, "evidence_link_id": evidence_link_id, "detail": match["method"]})
        if record.get("locator_status") != "located":
            findings.append({"severity": "P1", "code": "source_locator_not_resolved", "subclaim_id": claim_id, "evidence_link_id": evidence_link_id})
        if not semantic.get("valid") or not passing:
            findings.append({"severity": "P1", "code": "claim_source_relation_not_verified", "subclaim_id": claim_id, "evidence_link_id": evidence_link_id, "detail": semantic.get("verdict", "not_run")})
        if not evidence_spans:
            findings.append({"severity": "P1", "code": "exact_evidence_span_missing", "subclaim_id": claim_id, "evidence_link_id": evidence_link_id})
        if not dimension_complete:
            findings.append({"severity": "P1", "code": "semantic_dimension_checks_incomplete", "subclaim_id": claim_id, "evidence_link_id": evidence_link_id, "required_dimensions": sorted(REQUIRED_DIMENSIONS)})
        if not partial_applied:
            findings.append({"severity": "P1", "code": "partial_support_not_applied_to_manuscript", "subclaim_id": claim_id, "evidence_link_id": evidence_link_id})
        if not internal:
            external_links += 1
            if not citation_role_ok:
                findings.append({"severity": "P1", "code": "citation_role_missing", "subclaim_id": claim_id, "evidence_link_id": evidence_link_id})
            if not keys:
                findings.append({"severity": "P1", "code": "external_evidence_without_citation_key", "subclaim_id": claim_id, "evidence_link_id": evidence_link_id})
            elif not marker_ids:
                findings.append({"severity": "P1", "code": "citation_marker_not_found_at_statement", "subclaim_id": claim_id, "evidence_link_id": evidence_link_id, "citation_keys": keys})
            else:
                citation_aligned_links += 1
            if not source_identity_ok:
                findings.append({"severity": "P1", "code": "source_identity_not_verified", "subclaim_id": claim_id, "evidence_link_id": evidence_link_id, "source_id": source_id})
        integrity_status = str(source_status.get("integrity_status", ""))
        if source_status.get("status") in {"not_found", "metadata_mismatch"} or integrity_status == "retracted":
            findings.append({"severity": "P1", "code": "source_integrity_warning", "subclaim_id": claim_id, "evidence_link_id": evidence_link_id, "source_id": source_id, "detail": integrity_status or source_status.get("status")})
        elif integrity_status == "updated" and identity_review != "update_reviewed":
            findings.append({"severity": "P1", "code": "source_update_requires_review", "subclaim_id": claim_id, "evidence_link_id": evidence_link_id, "source_id": source_id})
        if semantic.get("valid"):
            semantic_links += 1
        if passing:
            relation_passing_links += 1
        if source_identity_ok:
            source_identity_links += 1
        if dimension_complete:
            dimension_complete_links += 1
        if complete:
            exact_trace_links += 1

    all_claim_units = sorted(mapped_claim_units)
    for claim_id, rows in mapped_claim_units.items():
        if not any(row["relation_passes"] and row["intended_relation"] != "contradicts" for row in rows):
            findings.append({"severity": "P1", "code": "claim_without_passing_support", "subclaim_id": claim_id})
    for (statement_id, key), act_id in citation_nodes.items():
        if act_id not in matched_citation_acts:
            findings.append({"severity": "P1", "code": "citation_without_claim_evidence_mapping", "manuscript_statement_id": statement_id, "citation_key": key})
    for assertion in claim_audit.get("uncited_assertions", []):
        if assertion.get("unresolved"):
            findings.append({"severity": "P1", "code": "unresolved_uncited_assertion", "assertion_id": assertion.get("assertion_id"), "line": assertion.get("line")})

    major_claims = {claim_id for claim_id, rows in mapped_claim_units.items() if any(str(row.get("importance", "")).lower() == "major" for row in rows)}
    major_supported = {claim_id for claim_id in major_claims if any(row["relation_passes"] and row["intended_relation"] != "contradicts" for row in mapped_claim_units[claim_id])}
    metrics = {
        "claim_units": len(all_claim_units),
        "major_claim_units": len(major_claims),
        "major_claim_support_completeness": ratio(len(major_supported), len(major_claims)),
        "evidence_links": len(ledger),
        "semantic_adjudication_coverage": ratio(semantic_links, len(ledger)),
        "claim_source_relation_pass_rate": ratio(relation_passing_links, len(ledger)),
        "external_evidence_links": external_links,
        "citation_statement_alignment": ratio(citation_aligned_links, external_links),
        "source_identity_coverage": ratio(source_identity_links, len(ledger)),
        "semantic_dimension_coverage": ratio(dimension_complete_links, len(ledger)),
        "end_to_end_traceability": ratio(exact_trace_links, len(ledger)),
        "citation_acts": len(citation_nodes),
        "citation_acts_with_claim_evidence_mapping": len(matched_citation_acts),
        "unresolved_findings": len(findings),
    }
    passed = not any(row["severity"] == "P1" for row in findings)
    graph = {"schema": "sart-claim-provenance-graph-v3", "nodes": list(nodes.values()), "edges": list(edges.values()), "metrics": metrics}
    return {
        "schema": "sart-claim-provenance-bundle-v3",
        "method": "deterministic manuscript mapping plus locator-bound semantic evidence ledger; metrics are operational audit measures, not estimates of scientific truth",
        "manuscript": {"document_id": doc_id, "source": manuscript_map.get("source", ""), "source_sha256": manuscript_map.get("source_sha256", "")},
        "ledger": ledger,
        "metrics": metrics,
        "findings": findings,
        "graph": graph,
        "passed": passed,
        "gate_ready": passed and not findings and bool(ledger) and metrics["end_to_end_traceability"] == 1.0,
    }


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan-manuscript")
    scan.add_argument("--manuscript", type=Path, required=True)
    scan.add_argument("--out", type=Path, required=True)
    build = sub.add_parser("build")
    build.add_argument("--manuscript-map", type=Path, required=True)
    build.add_argument("--claim-audit", type=Path, required=True)
    build.add_argument("--citation-verification", type=Path)
    build.add_argument("--out", type=Path, required=True)
    build.add_argument("--graph-out", type=Path)
    args = parser.parse_args()
    if args.command == "scan-manuscript":
        payload = scan_manuscript(args.manuscript.read_text(encoding="utf-8", errors="replace"), str(args.manuscript))
        write_json(args.out, payload)
        print(json.dumps(payload["summary"]))
        return 0
    citation_payload = json.loads(args.citation_verification.read_text(encoding="utf-8")) if args.citation_verification else None
    payload = build_bundle(json.loads(args.manuscript_map.read_text(encoding="utf-8")), json.loads(args.claim_audit.read_text(encoding="utf-8")), citation_payload)
    write_json(args.out, payload)
    if args.graph_out:
        write_json(args.graph_out, payload["graph"])
    print(json.dumps({"passed": payload["passed"], "gate_ready": payload["gate_ready"], **payload["metrics"]}))
    return 0 if payload["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
