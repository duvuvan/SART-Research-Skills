#!/usr/bin/env python3
"""Prepare multi-reviewer packets, re-review issue maps, and calibration metrics."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


PERSONAS = [
    ("editor", "Contribution, venue fit, reporting completeness, and decision synthesis"),
    ("evidence", "Claim-source alignment, citation integrity, and overstatement"),
    ("method", "Design, validation, statistics, uncertainty, and reproducibility"),
    ("domain", "Field-specific correctness, standards context, and practical relevance"),
    ("perspective", "Alternative explanations, generalizability, and stakeholder impact"),
    ("skeptical", "Premise challenges, hidden assumptions, and strongest counterargument"),
    ("integrity", "Data/code/figure provenance, disclosure, and unresolved blocking risks"),
]
ROLE_CATALOG = {
    "editor": "Venue fit, contribution, panel completeness, and accountable decision synthesis",
    "evidence": "Claim-source alignment, locator quality, negative constraints, and overstatement",
    "method": "Study design, validation, uncertainty, bias, and reproducibility",
    "domain": "Field-specific correctness, standards context, and practical relevance",
    "skeptical": "Premise challenges, hidden assumptions, and strongest counterargument",
    "integrity": "Data, code, figure, disclosure, and provenance controls",
    "statistics": "Estimands, model assumptions, multiplicity, sensitivity, and statistical reporting",
    "systematic_review": "Search, screening, RoB, synthesis, GRADE, and reporting-bias methods",
    "ethics": "Human/animal research ethics, consent, privacy, and vulnerable populations",
    "qualitative": "Sampling, reflexivity, coding, triangulation, and interpretive validity",
    "reporting": "Reporting-guideline completeness and submission readability",
    "reproducibility": "Data/code environment, experiment lineage, and computational replay boundaries",
    "perspective": "Alternative explanations, generalizability, and stakeholder impact",
}
RUBRIC = {
    "contribution": 15,
    "evidence_integrity": 20,
    "methodological_rigor": 20,
    "analysis_validity": 15,
    "interpretation": 10,
    "reproducibility": 10,
    "clarity_and_reporting": 10,
}
SEVERITY_RANK = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}


def prepare(manuscript: Path, graph: Path | None) -> dict:
    return {"schema": "sart-review-manifest-v2", "manuscript": str(manuscript), "graph": str(graph) if graph else "", "personas": [{"id": key, "mandate": mandate, "phase1_output": f"precommitment_{key}.json", "phase2_output": f"review_{key}.json"} for key, mandate in PERSONAS], "rubric": RUBRIC, "required_issue_fields": ["issue_id", "reviewer", "severity", "section", "claim_id", "finding", "evidence", "recommended_action", "confidence"], "blind_precommitment_required": True, "decision_rule": "The editor synthesizes only after independent persona reports exist; P0/P1 findings require disposition and dissent is preserved."}


def select_panel(manuscript_text: str, study_type: str, requested_roles: list[str], max_size: int) -> dict:
    text = manuscript_text.lower()
    selected = ["editor", "evidence", "method", "domain", "skeptical"]
    reasons = {role: "core independent review role" for role in selected}
    signals = [
        ("statistics", ("regression", "confidence interval", "p-value", "anova", "meta-analysis", "effect size", "uncertainty"), "quantitative analysis detected"),
        ("systematic_review", ("prisma", "systematic review", "risk of bias", "grade", "database search"), "systematic-review methods detected"),
        ("ethics", ("participants", "informed consent", "institutional review board", "ethics approval", "animal study"), "human/animal research signal detected"),
        ("qualitative", ("interview", "focus group", "thematic analysis", "coding framework", "reflexivity"), "qualitative methods detected"),
        ("reproducibility", ("source code", "repository", "random seed", "container", "dataset", "laboratory method"), "computational or laboratory reproducibility signal detected"),
        ("integrity", ("figure", "table", "supplementary", "raw data", "data availability"), "artifact-integrity surface detected"),
        ("reporting", ("consort", "strobe", "prisma", "arrive", "reporting guideline"), "reporting-guideline signal detected"),
    ]
    normalized_type = study_type.lower().replace("-", "_").replace(" ", "_")
    if normalized_type in {"systematic_review", "meta_analysis"}:
        selected.append("systematic_review")
        reasons["systematic_review"] = f"declared study type: {study_type}"
    for role, keywords, reason in signals:
        if any(keyword in text for keyword in keywords) and role not in selected:
            selected.append(role)
            reasons[role] = reason
    unknown = []
    for role in requested_roles:
        if role not in ROLE_CATALOG:
            unknown.append(role)
        elif role not in selected:
            selected.append(role)
            reasons[role] = "explicitly requested"
    max_size = min(7, max(5, max_size))
    required = [role for role in selected if role in {"editor", "evidence", "method", "domain", "skeptical"}]
    optional = [role for role in selected if role not in required]
    selected = required + optional[:max(0, max_size - len(required))]
    deferred_requested = [role for role in requested_roles if role in ROLE_CATALOG and role not in selected]
    roles = [{"id": role, "mandate": ROLE_CATALOG[role], "selection_reason": reasons[role], "read_only": role != "editor"} for role in selected]
    return {
        "schema": "sart-dynamic-review-panel-v2",
        "study_type": study_type or "unspecified",
        "roles": roles,
        "panel_size": len(roles),
        "unknown_requested_roles": unknown,
        "deferred_requested_roles": deferred_requested,
        "independence_required": True,
        "read_only_reviewers": True,
        "valid": 5 <= len(roles) <= 7 and roles[0]["id"] == "editor" and not unknown and not deferred_requested,
        "scope_note": "Keyword routing selects review expertise; it does not establish subject-matter competence.",
    }


def concession_protocol(original: dict, response: dict) -> dict:
    responses = {item.get("issue_id"): item for item in response.get("responses", response.get("issues", []))}
    records = []
    for issue in original.get("issues", []):
        issue_id = issue.get("issue_id")
        reply = responses.get(issue_id, {})
        verification = str(reply.get("verification_status", "not_verified")).lower()
        location = str(reply.get("change_location", "")).strip()
        evidence = str(reply.get("evidence", "")).strip()
        severity_before = str(issue.get("severity", "P3")).upper()
        severity_after = str(reply.get("requested_severity", severity_before)).upper()
        reduction_requested = SEVERITY_RANK.get(severity_after, 9) > SEVERITY_RANK.get(severity_before, 9)
        reduction_supported = verification == "verified" and bool(location) and bool(evidence) and bool(reply.get("severity_change_justification"))
        if verification == "verified" and location and evidence:
            disposition = "concede"
        elif verification in {"partially_verified", "partial"} and (location or evidence):
            disposition = "partially_concede"
        elif verification in {"contradicted", "new_risk"}:
            disposition = "escalate"
        else:
            disposition = "maintain"
        protocol_violation = reduction_requested and not reduction_supported
        if reduction_requested and not reduction_supported:
            severity_after = severity_before
        intensity_preserved = SEVERITY_RANK.get(severity_after, 9) <= SEVERITY_RANK.get(severity_before, 9)
        records.append({
            "issue_id": issue_id,
            "severity_before": severity_before,
            "severity_after": severity_after,
            "disposition": disposition,
            "verification_status": verification,
            "change_location": location,
            "evidence": evidence,
            "conditions_for_withdrawal": issue.get("conditions_for_withdrawal", "Verified change location and evidence addressing the finding"),
            "reduction_requested": reduction_requested,
            "reduction_approved": reduction_requested and reduction_supported,
            "protocol_violation": protocol_violation,
            "intensity_preserved": intensity_preserved,
        })
    known = {item.get("issue_id") for item in original.get("issues", [])}
    for issue_id in sorted(set(responses) - known):
        records.append({"issue_id": issue_id, "disposition": "escalate", "reason": "response references an unknown issue", "intensity_preserved": True})
    return {
        "schema": "sart-review-concession-v2",
        "records": records,
        "passed": all(item.get("disposition") != "escalate" and item.get("intensity_preserved", False) and not item.get("protocol_violation", False) for item in records),
        "rule": "A reviewer may concede after verified evidence. Severity cannot be weakened solely to reach consensus.",
    }


def auc_score(labels: list[bool], scores: list[float]) -> float | None:
    positives = [score for label, score in zip(labels, scores) if label]
    negatives = [score for label, score in zip(labels, scores) if not label]
    if not positives or not negatives:
        return None
    wins = sum(1 if positive > negative else 0.5 if positive == negative else 0 for positive in positives for negative in negatives)
    return wins / (len(positives) * len(negatives))


def calibrate(path: Path) -> dict:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    tp = fp = tn = fn = 0
    labels: list[bool] = []
    scores: list[float] = []
    for row in rows:
        gold = row.get("gold", "").strip().lower() in {"1", "true", "issue", "positive"}
        predicted = row.get("predicted", "").strip().lower() in {"1", "true", "issue", "positive"}
        try:
            score = float(row.get("score") or row.get("confidence") or (1 if predicted else 0))
        except ValueError:
            score = 1.0 if predicted else 0.0
        labels.append(gold); scores.append(score)
        tp += gold and predicted
        fp += (not gold) and predicted
        tn += (not gold) and (not predicted)
        fn += gold and (not predicted)
    recall = tp / (tp + fn) if tp + fn else 0.0
    fpr = fp / (fp + tn) if fp + tn else 0.0
    precision = tp / (tp + fp) if tp + fp else 0.0
    specificity = tn / (tn + fp) if tn + fp else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    denominator = ((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)) ** 0.5
    mcc = ((tp * tn) - (fp * fn)) / denominator if denominator else 0.0
    return {"schema": "sart-reviewer-calibration-v2", "n": len(rows), "confusion": {"tp": tp, "fp": fp, "tn": tn, "fn": fn}, "recall": recall, "specificity": specificity, "balanced_accuracy": (recall + specificity) / 2, "false_negative_rate": 1 - recall, "false_positive_rate": fpr, "precision": precision, "f1": f1, "mcc": mcc, "auc": auc_score(labels, scores), "accepted": len(rows) >= 20 and (1 - recall) < 0.15 and fpr < 0.10, "scope_warning": "Calibration applies only to material comparable with the supplied gold set."}


def rereview(original: Path, revised: Path) -> dict:
    old = json.loads(original.read_text(encoding="utf-8"))
    new = json.loads(revised.read_text(encoding="utf-8"))
    new_by_id = {item["issue_id"]: item for item in new.get("issues", [])}
    records = []
    for item in old.get("issues", []):
        current = new_by_id.get(item["issue_id"])
        status = current.get("status", "not_resolved") if current else "not_resolved"
        if status == "resolved" and (not current.get("change_location") or not current.get("evidence")):
            status = "partially_resolved"
        records.append({"issue_id": item["issue_id"], "original_severity": item.get("severity"), "status": status, "verified_change_location": current.get("change_location", "") if current else "", "evidence": current.get("evidence", "") if current else ""})
    known = {r["issue_id"] for r in records}
    for item in new.get("issues", []):
        if item["issue_id"] not in known:
            records.append({"issue_id": item["issue_id"], "status": "new_risk", "evidence": item.get("evidence", "")})
    return {"schema": "sart-re-review-v1", "records": records, "passed": all(r["status"] == "resolved" for r in records if r["status"] != "new_risk") and not any(r["status"] == "new_risk" for r in records)}


def sprint_contract(panel_size: int, acceptance_dimensions: list[str], failure_conditions: list[dict], mode: str) -> dict:
    unknown = sorted(set(acceptance_dimensions) - set(RUBRIC))
    return {"schema": "sart-review-sprint-contract-v1", "mode": mode, "panel_size": panel_size, "rubric": RUBRIC, "acceptance_dimensions": acceptance_dimensions, "failure_conditions": failure_conditions, "blind_precommitment_required": mode not in {"quick", "guided"}, "valid": panel_size > 0 and not unknown and bool(failure_conditions), "validation_findings": [f"unknown rubric dimension: {value}" for value in unknown]}


def synthesize(reports: list[dict], contract: dict) -> dict:
    issues = []
    scores: dict[str, list[float]] = {dimension: [] for dimension in RUBRIC}
    reviewer_ids = set()
    for wrapper in reports:
        report = wrapper.get("report", wrapper)
        wrapper_role = wrapper.get("role", "")
        reviewer = report.get("reviewer") or report.get("role")
        reviewer = reviewer or wrapper_role
        if reviewer:
            reviewer_ids.add(reviewer)
        for issue in report.get("issues", []):
            issues.append({**issue, "reviewer": issue.get("reviewer") or reviewer})
        for dimension, score in report.get("scores", {}).items():
            if dimension in scores:
                try:
                    scores[dimension].append(float(score))
                except (TypeError, ValueError):
                    pass
    issue_counts = {severity: sum(str(issue.get("severity", "")).upper() == severity for issue in issues) for severity in SEVERITY_RANK}
    failures = []
    for condition in contract.get("failure_conditions", []):
        severity = condition.get("severity", "P1").upper()
        minimum = int(condition.get("minimum_count", 1))
        reviewer_minimum = int(condition.get("reviewer_count", 1))
        matching = [issue for issue in issues if str(issue.get("severity", "")).upper() == severity]
        distinct = len({issue.get("reviewer") for issue in matching})
        triggered = len(matching) >= minimum and distinct >= reviewer_minimum
        failures.append({**condition, "matching_issues": len(matching), "distinct_reviewers": distinct, "triggered": triggered})
    weighted_points = 0.0
    covered_weight = 0
    dimension_scores = {}
    for dimension, weight in RUBRIC.items():
        values = scores[dimension]
        mean = sum(values) / len(values) if values else None
        dimension_scores[dimension] = mean
        if mean is not None:
            weighted_points += (mean / 100.0) * weight
            covered_weight += weight
    triggered = [item for item in failures if item["triggered"]]
    decision = "Reject" if issue_counts["P0"] else "Major Revision" if issue_counts["P1"] or triggered else "Minor Revision" if issue_counts["P2"] else "Accept" if issues or reports else "Insufficient Evidence"
    dissent = [{"dimension": dimension, "range": [min(values), max(values)]} for dimension, values in scores.items() if len(values) > 1 and max(values) - min(values) >= 25]
    weighted_score = (weighted_points / covered_weight) * 100 if covered_weight else 0.0
    return {"schema": "sart-editorial-synthesis-v1", "reviewers": sorted(value for value in reviewer_ids if value), "panel_complete": len(reviewer_ids) >= contract.get("panel_size", 0), "issue_counts": issue_counts, "dimension_scores": dimension_scores, "weighted_score": round(weighted_score, 2), "score_coverage_weight": covered_weight, "failure_conditions": failures, "decision": decision, "dissent": dissent, "issues": sorted(issues, key=lambda item: SEVERITY_RANK.get(str(item.get("severity", "P3")).upper(), 9))}


def score_trajectory(path: Path) -> dict:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    by_dimension: dict[str, list[dict]] = {}
    for row in rows:
        try:
            item = {"round": int(row["round"]), "score": float(row["score"])}
        except (KeyError, ValueError):
            continue
        by_dimension.setdefault(row.get("dimension", "overall"), []).append(item)
    trajectories = []
    regressions = []
    for dimension, values in by_dimension.items():
        values.sort(key=lambda item: item["round"])
        deltas = []
        for before, after in zip(values, values[1:]):
            delta = after["score"] - before["score"]
            record = {"from_round": before["round"], "to_round": after["round"], "delta": delta}
            deltas.append(record)
            if delta < -3:
                regressions.append({"dimension": dimension, **record})
        trajectories.append({"dimension": dimension, "values": values, "deltas": deltas})
    return {"schema": "sart-review-score-trajectory-v1", "trajectories": trajectories, "regressions": regressions, "passed": not regressions}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare"); p.add_argument("--manuscript", type=Path, required=True); p.add_argument("--graph", type=Path); p.add_argument("--out", type=Path, required=True)
    c = sub.add_parser("calibrate"); c.add_argument("--gold", type=Path, required=True); c.add_argument("--out", type=Path, required=True)
    r = sub.add_parser("rereview"); r.add_argument("--original", type=Path, required=True); r.add_argument("--revised", type=Path, required=True); r.add_argument("--out", type=Path, required=True)
    sc = sub.add_parser("sprint-contract"); sc.add_argument("--panel-size", type=int, default=5); sc.add_argument("--mode", default="full"); sc.add_argument("--acceptance-dimension", action="append", default=list(RUBRIC)); sc.add_argument("--failure-conditions", type=Path, required=True); sc.add_argument("--out", type=Path, required=True)
    sy = sub.add_parser("synthesize"); sy.add_argument("--reviews-dir", type=Path, required=True); sy.add_argument("--contract", type=Path, required=True); sy.add_argument("--out", type=Path, required=True)
    tr = sub.add_parser("trajectory"); tr.add_argument("--scores", type=Path, required=True); tr.add_argument("--out", type=Path, required=True)
    sp = sub.add_parser("select-panel"); sp.add_argument("--manuscript", type=Path, required=True); sp.add_argument("--study-type", default=""); sp.add_argument("--role", action="append", default=[]); sp.add_argument("--max-size", type=int, default=7); sp.add_argument("--out", type=Path, required=True)
    cp = sub.add_parser("concession"); cp.add_argument("--original", type=Path, required=True); cp.add_argument("--response", type=Path, required=True); cp.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        payload = prepare(args.manuscript, args.graph)
    elif args.command == "calibrate":
        payload = calibrate(args.gold)
    elif args.command == "rereview":
        payload = rereview(args.original, args.revised)
    elif args.command == "sprint-contract":
        conditions = json.loads(args.failure_conditions.read_text(encoding="utf-8")); payload = sprint_contract(args.panel_size, args.acceptance_dimension, conditions, args.mode)
    elif args.command == "synthesize":
        reports = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(args.reviews_dir.glob("*.json"))]; payload = synthesize(reports, json.loads(args.contract.read_text(encoding="utf-8")))
    elif args.command == "select-panel":
        payload = select_panel(args.manuscript.read_text(encoding="utf-8", errors="replace"), args.study_type, args.role, args.max_size)
    elif args.command == "concession":
        payload = concession_protocol(json.loads(args.original.read_text(encoding="utf-8")), json.loads(args.response.read_text(encoding="utf-8")))
    else:
        payload = score_trajectory(args.scores)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
