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
    else:
        payload = score_trajectory(args.scores)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
