#!/usr/bin/env python3
"""Route a request to a SART suite component and emit a handoff manifest."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path


HERE = Path(__file__).resolve().parents[1]
REGISTRY = HERE / "shared" / "router_registry.json"
COMPONENTS = ["sart-deep-research", "sart-research-graph", "sart-paper-writing", "sart-paper-reviewer", "sart-integrity"]
IO = {
    "sart-deep-research": (["03_Stage1_Research/research_question.md", "03_Stage1_Research/scope.md"], ["03_Stage1_Research/search_strategy.md", "03_Stage1_Research/literature_matrix.md"], ["intake"]),
    "sart-research-graph": (["05_Integrity/crosswalks", "13_Project_References"], ["05_Integrity/graph/research_graph.json", "05_Integrity/reports/graph_provenance_report.json"], ["crosswalk"]),
    "sart-paper-writing": (["05_Integrity/graph/research_graph.json", "05_Integrity/reports/graph_provenance_report.json"], ["04_Draft/sections", "04_Draft/revisions"], ["graph"]),
    "sart-paper-reviewer": (["04_Draft", "05_Integrity/graph/research_graph.json"], ["06_Review/reports/review_manifest.json", "06_Review/reports/reviewer_issues.json"], ["writing"]),
    "sart-integrity": (["05_Integrity/graph/research_graph.json", "06_Review/reports/reviewer_issues.json"], ["05_Integrity/reports", "05_Integrity/locks"], ["graph", "review"]),
}


def route(text: str, registry: dict) -> tuple[str, str, list[dict]]:
    lowered = text.lower()
    scores = []
    for component, config in registry["components"].items():
        matches = [keyword for keyword in config["keywords"] if keyword.lower() in lowered]
        scores.append({"component": component, "score": len(matches), "matches": matches})
    scores.sort(key=lambda item: (-item["score"], COMPONENTS.index(item["component"])))
    selected = scores[0]["component"] if scores and scores[0]["score"] else "sart-deep-research"
    mode = registry["components"][selected]["default_mode"]
    mode_patterns = {
        "systematic-review": ["systematic review", "prisma", "meta-analysis"],
        "fact-check": ["fact-check", "verify claim"],
        "re-review": ["re-review", "check revision"],
        "calibration": ["calibration", "false negative", "false positive"],
        "disclosure": ["disclosure", "ai statement"],
        "format-convert": ["format", "docx", "latex", "pdf"],
        "revision": ["revise", "revision"],
    }
    for candidate, patterns in mode_patterns.items():
        if any(pattern in lowered for pattern in patterns):
            mode = candidate
            break
    return selected, mode, scores


def handoff(project: Path, request: str, component: str, mode: str, source: str, decision_style: str) -> dict:
    required, outputs, gates = IO[component]
    timestamp = dt.datetime.now(dt.timezone.utc)
    return {
        "schema": "sart-handoff-v1",
        "handoff_id": "HO-" + timestamp.strftime("%Y%m%dT%H%M%SZ") + "-" + re.sub(r"[^a-z0-9]+", "-", component.lower()).strip("-"),
        "project": str(project),
        "request": request,
        "source_component": source,
        "target_component": component,
        "mode": mode,
        "required_inputs": required,
        "expected_outputs": outputs,
        "blocking_gates": gates,
        "decision_style": decision_style,
        "created_at": timestamp.isoformat(),
        "skill_version": (HERE / "VERSION").read_text(encoding="utf-8").strip(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--request", required=True)
    parser.add_argument("--component", choices=COMPONENTS)
    parser.add_argument("--mode")
    parser.add_argument("--source-component", default="sart-research-suite")
    parser.add_argument("--decision-style", choices=["guided", "delegated", "hybrid", "audit-only"], default="hybrid")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    selected, detected_mode, scores = route(args.request, registry)
    component = args.component or selected
    mode = args.mode or (detected_mode if component == selected else registry["components"][component]["default_mode"])
    payload = handoff(args.project, args.request, component, mode, args.source_component, args.decision_style)
    payload["routing_scores"] = scores
    out = args.out or args.project / "08_ProcessRecord" / "handoffs" / f"{payload['handoff_id']}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"component": component, "mode": mode, "handoff": str(out)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
