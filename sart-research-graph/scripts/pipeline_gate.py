#!/usr/bin/env python3
"""Evaluate and advance the SART research pipeline state machine."""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path


STAGES = ["intake", "research", "claim_audit", "crosswalk", "graph", "writing", "review", "revision", "final_integrity", "visual_communication", "complete"]
REQUIREMENTS = {
    "intake": ["03_Stage1_Research/research_question.md", "03_Stage1_Research/scope.md", "03_Stage1_Research/inclusion_exclusion.md"],
    "research": ["03_Stage1_Research/search_strategy.md", "03_Stage1_Research/source_inventory.md", "03_Stage1_Research/literature_matrix.md"],
    "claim_audit": ["05_Integrity/crosswalks"],
    "crosswalk": ["05_Integrity/crosswalks"],
    "graph": ["05_Integrity/graph/research_graph.json", "05_Integrity/reports/graph_provenance_report.json"],
    "writing": ["04_Draft/draft_v0.md"],
    "review": ["06_Review/reports/review_manifest.json", "06_Review/reports/review_sprint_contract.json", "06_Review/reports/editorial_synthesis.json"],
    "revision": ["06_Review/reports/re_review_report.json"],
    "final_integrity": ["05_Integrity/reports/citation_verification.json", "05_Integrity/reports/claim_faithfulness.json", "05_Integrity/reports/final_integrity_approval.md"],
    "visual_communication": ["11_Abstract_GraphicalAbstract/graphical_abstract_provenance.md"],
}
MANDATORY = {"graph", "final_integrity"}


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
        if summary.get("not_found", 0) or summary.get("terminal_findings", 0):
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
    if stage == "final_integrity":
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
    return {"stage": stage, "mandatory": stage in MANDATORY, "passed": passed, "checks": checks}


def load_state(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"schema": "sart-pipeline-state-v1", "current_stage": "intake", "history": []}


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
        state.setdefault("history", []).append(result)
    state["last_evaluation"] = result
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
