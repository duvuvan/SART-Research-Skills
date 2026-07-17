#!/usr/bin/env python3
"""Evaluate and advance the SART research pipeline state machine."""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path


REGISTRY_PATH = Path(__file__).resolve().parents[1] / "shared" / "stage_registry.json"


def load_stage_registry() -> tuple[list[str], dict[str, str]]:
    payload = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    rows = payload["pipeline_stages"]
    return [row["name"] for row in rows], {row["name"]: row["id"] for row in rows}


STAGES, STAGE_IDS = load_stage_registry()
REQUIREMENTS = {
    "intake": ["03_Stage1_Research/research_question.md", "03_Stage1_Research/scope.md", "03_Stage1_Research/inclusion_exclusion.md"],
    "research": ["03_Stage1_Research/search_strategy.md", "03_Stage1_Research/source_inventory.md", "03_Stage1_Research/literature_matrix.md"],
    "claim_audit": [],
    "crosswalk": ["05_Integrity/crosswalks"],
    "graph": ["05_Integrity/graph/research_graph.json", "05_Integrity/reports/graph_provenance_report.json"],
    "writing": ["04_Draft/draft_v0.md"],
    "review": ["06_Review/reports/review_manifest.json", "06_Review/reports/review_sprint_contract.json", "06_Review/reports/editorial_synthesis.json"],
    "revision": ["06_Review/reports/re_review_report.json"],
    "final_integrity": ["05_Integrity/reports/citation_verification.json", "05_Integrity/reports/claim_faithfulness.json", "05_Integrity/reports/final_integrity_approval.md"],
    "visual_communication": ["11_Abstract_GraphicalAbstract/graphical_abstract_provenance.md"],
}
MANDATORY = {"claim_audit", "crosswalk", "graph", "final_integrity"}


def json_rows(path: Path, key: str) -> list:
    if not path.is_file():
        return []
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    rows = payload.get(key, [])
    return rows if isinstance(rows, list) else []


def csv_has_rows(path: Path) -> bool:
    return path.is_file() and len([line for line in path.read_text(encoding="utf-8", errors="ignore").splitlines() if line.strip()]) > 1


def meaningful(path: Path) -> bool:
    if path.is_dir():
        return any(child.is_file() and child.stat().st_size > 0 for child in path.rglob("*"))
    if not path.is_file() or path.stat().st_size == 0:
        return False
    text = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix.lower() == ".json":
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            return False
        if payload.get("passed") is False or payload.get("status") in {"pending", "failed", "incomplete", "service_error"}:
            return False
        if payload.get("valid") is False or payload.get("panel_complete") is False:
            return False
        summary = payload.get("summary", {})
        if summary.get("not_found", 0) or summary.get("metadata_mismatch", 0) or summary.get("retracted", 0) or summary.get("terminal_findings", 0):
            return False
        return bool(payload)
    if "status: pending" in text.lower():
        return False
    placeholders = {"", "pending", "# graph provenance report\n\nstatus: pending"}
    if text.strip().lower() in placeholders:
        return False
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    table_rows = [line for line in lines if line.startswith("|") and not set(line.replace("|", "").replace("-", "").replace(":", "").strip()) == set()]
    if table_rows:
        return len(table_rows) > 1
    substantive = [
        line for line in lines
        if not line.startswith("#")
        and not line.endswith(":")
        and not line.lower().startswith("title:")
        and line not in {"-", "*"}
    ]
    return bool(substantive)


def claim_inventory_ready(path: Path) -> bool:
    rows = json_rows(path, "claims")
    return bool(rows) and all(
        str(row.get("claim_id", "")).strip()
        and str(row.get("text") or row.get("claim") or "").strip()
        for row in rows
        if isinstance(row, dict)
    ) and all(isinstance(row, dict) for row in rows)


def claim_integrity_gate_ready(path: Path, require_manuscript: bool = False) -> bool:
    if not path.is_file():
        return False
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    ready = (
        payload.get("schema") == "sart-claim-integrity-audit-v2"
        and payload.get("require_semantic") is True
        and payload.get("gate_ready") is True
        and payload.get("passed") is True
        and payload.get("summary", {}).get("semantic_coverage") == 1.0
        and not payload.get("terminal_findings")
    )
    if require_manuscript:
        summary = payload.get("summary", {})
        ready = ready and payload.get("manuscript_scanned") is True and summary.get("uncited_assertions_reviewed") == summary.get("uncited_assertion_candidates") and summary.get("uncited_assertions_unresolved") == 0
    return ready


def claim_provenance_gate_ready(path: Path) -> bool:
    if not path.is_file():
        return False
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    metrics = payload.get("metrics", {})
    return (
        payload.get("schema") == "sart-claim-provenance-bundle-v3"
        and payload.get("passed") is True
        and payload.get("gate_ready") is True
        and bool(payload.get("ledger"))
        and metrics.get("end_to_end_traceability") == 1.0
        and metrics.get("unresolved_findings") == 0
    )


def deep_research_gate_ready(path: Path) -> bool:
    if not path.is_file():
        return False
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    required = {"effect_size", "meta_analysis", "risk_of_bias", "grade"}
    reports = payload.get("reports", {})
    return (
        payload.get("schema") == "sart-deep-research-audit-v2"
        and payload.get("valid") is True
        and payload.get("passed") is True
        and required <= set(reports)
        and all(isinstance(reports[key], dict) and reports[key].get("valid") is True for key in required)
    )


def dynamic_panel_gate_ready(path: Path) -> bool:
    if not path.is_file():
        return False
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    roles = payload.get("roles", [])
    ids = [row.get("id") for row in roles if isinstance(row, dict)]
    return (
        payload.get("schema") == "sart-dynamic-review-panel-v2"
        and payload.get("valid") is True
        and payload.get("independence_required") is True
        and payload.get("read_only_reviewers") is True
        and 5 <= len(ids) <= 7
        and len(ids) == len(set(ids))
        and "editor" in ids
        and not payload.get("deferred_requested_roles", [])
    )


def evaluate(root: Path, stage: str) -> dict:
    checks = []
    for relative in REQUIREMENTS.get(stage, []):
        path = root / relative
        checks.append({"path": relative, "passed": meaningful(path), "exists": path.exists()})
    if stage == "research":
        screening = root / "03_Stage1_Research/systematic_review/screening.csv"
        if screening.is_file() and len([line for line in screening.read_text(encoding="utf-8", errors="ignore").splitlines() if line.strip()]) > 1:
            path = root / "03_Stage1_Research/systematic_review/protocol_audit.json"
            checks.append({"path": "03_Stage1_Research/systematic_review/protocol_audit.json", "passed": meaningful(path), "exists": path.exists(), "conditional": "systematic-review screening records exist"})
        v2_root = root / "03_Stage1_Research/systematic_review/v2"
        if any(csv_has_rows(v2_root / name) for name in ("raw_effects.csv", "risk_of_bias_long.csv", "grade_outcomes.csv")):
            path = v2_root / "deep_research_audit.json"
            checks.append({"path": "03_Stage1_Research/systematic_review/v2/deep_research_audit.json", "passed": deep_research_gate_ready(path), "exists": path.exists(), "conditional": "Deep Research v2 input rows exist"})
    if stage == "claim_audit":
        claims_path = root / "05_Integrity/claim_integrity_v2/claims.json"
        checks.append({"path": "05_Integrity/claim_integrity_v2/claims.json", "passed": claim_inventory_ready(claims_path), "exists": claims_path.exists(), "conditional": "claim inventory and atomicity readiness"})
    if stage == "crosswalk":
        claims_path = root / "05_Integrity/claim_integrity_v2/claims.json"
        if json_rows(claims_path, "claims"):
            path = root / "05_Integrity/claim_integrity_v2/claim_integrity_audit.json"
            checks.append({"path": "05_Integrity/claim_integrity_v2/claim_integrity_audit.json", "passed": claim_integrity_gate_ready(path), "exists": path.exists(), "conditional": "Claim Integrity v2 claim records exist; semantic gate required"})
    if stage == "review":
        panel_path = root / "06_Review/reports/dynamic_panel.json"
        if panel_path.exists():
            checks.append({"path": "06_Review/reports/dynamic_panel.json", "passed": dynamic_panel_gate_ready(panel_path), "exists": True, "conditional": "Reviewer v2 scaffold is present"})
    if stage == "final_integrity":
        claims_path = root / "05_Integrity/claim_integrity_v2/claims.json"
        if json_rows(claims_path, "claims"):
            path = root / "05_Integrity/claim_integrity_v2/claim_integrity_audit.json"
            manuscript_exists = any(candidate.is_file() for candidate in (root / "04_Draft").rglob("*.md")) if (root / "04_Draft").exists() else False
            checks.append({"path": "05_Integrity/claim_integrity_v2/claim_integrity_audit.json", "passed": claim_integrity_gate_ready(path, require_manuscript=manuscript_exists), "exists": path.exists(), "conditional": "Claim Integrity v2 claim records exist; final manuscript scan required when a draft exists"})
            if manuscript_exists:
                path = root / "05_Integrity/claim_provenance_v3/claim_provenance_bundle.json"
                checks.append({"path": "05_Integrity/claim_provenance_v3/claim_provenance_bundle.json", "passed": claim_provenance_gate_ready(path), "exists": path.exists(), "conditional": "Claim inventory and manuscript exist; complete statement-to-source provenance is required"})
        data_files = [path for folder in ("01_Data/raw", "01_Data/processed", "01_Data/external") for path in (root / folder).rglob("*") if path.is_file()]
        if data_files:
            path = root / "05_Integrity/reports/data_integrity.json"
            checks.append({"path": "05_Integrity/reports/data_integrity.json", "passed": meaningful(path), "exists": path.exists(), "conditional": "project data files exist"})
        experiment_path = root / "05_Integrity/experiment_manifest.json"
        if experiment_path.is_file():
            try:
                experiment_manifest = json.loads(experiment_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                experiment_manifest = {}
            if experiment_manifest.get("declaration") == "experiments_declared":
                for relative in ("05_Integrity/locks/reproducibility_lock.json", "05_Integrity/locks/reproducibility_verification.json"):
                    path = root / relative
                    checks.append({"path": relative, "passed": meaningful(path), "exists": path.exists(), "conditional": "experiments declared"})
        figure_path = root / "05_Integrity/figure_table_manifest.json"
        if figure_path.is_file():
            try:
                figure_manifest = json.loads(figure_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                figure_manifest = {}
            if figure_manifest.get("artifacts"):
                path = root / "05_Integrity/reports/figure_table_fidelity.json"
                checks.append({"path": "05_Integrity/reports/figure_table_fidelity.json", "passed": meaningful(path), "exists": path.exists(), "conditional": "figure/table artifacts declared"})
        latex_files = list((root / "07_Final").rglob("*.tex")) if (root / "07_Final").exists() else []
        if latex_files:
            reports = list((root / "07_Final").rglob("*.latex-build.json")) + list((root / "05_Integrity/reports").glob("*latex*build*.json"))
            passed_report = next((path for path in reports if meaningful(path)), None)
            checks.append({"path": str(passed_report.relative_to(root)) if passed_report else "05_Integrity/reports/latex_build.json", "passed": passed_report is not None, "exists": bool(reports), "conditional": "final LaTeX source exists"})
    passed = all(check["passed"] for check in checks)
    return {"stage": stage, "stage_id": STAGE_IDS[stage], "mandatory": stage in MANDATORY, "passed": passed, "checks": checks}


def load_state(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"schema": "sart-pipeline-state-v1", "current_stage": "intake", "current_stage_id": STAGE_IDS["intake"], "stage_registry": "shared/stage_registry.json", "history": []}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--stage", choices=STAGES[:-1])
    parser.add_argument("--advance", action="store_true")
    parser.add_argument("--approval", choices=["user", "delegated", "none"], default="none")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    state_path = args.out or args.project / "08_ProcessRecord" / "pipeline_state.json"
    state = load_state(state_path)
    stage = args.stage or state["current_stage"]
    result = evaluate(args.project, stage)
    result["approval"] = args.approval
    result["evaluated_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
    if args.advance:
        if stage != state["current_stage"]:
            result["passed"] = False
            result["reason"] = f"Cannot advance {stage}; current stage is {state['current_stage']}"
            print(json.dumps(result, indent=2))
            return 1
        if not result["passed"]:
            print(json.dumps(result, indent=2))
            return 1
        if stage in MANDATORY and args.approval == "none":
            result["passed"] = False
            result["reason"] = "Mandatory gate requires recorded user or delegated approval"
            print(json.dumps(result, indent=2))
            return 1
        current_index = STAGES.index(stage)
        state["current_stage"] = STAGES[current_index + 1]
        state["current_stage_id"] = STAGE_IDS[state["current_stage"]]
        state.setdefault("history", []).append(result)
    state["last_evaluation"] = result
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
