#!/usr/bin/env python3
"""Create or update a SART decision profile for guided or delegated workflows."""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path


PRESETS = {
    "proposal-fast": {
        "source_depth": "<30",
        "commodity_count": "1-2",
        "research_maturity": "basic scoping / proposal concept",
        "graph_scope": "compact executive graph",
        "outputs": "concept note, evidence gap log, compact graph",
    },
    "proposal-standard": {
        "source_depth": "<50",
        "commodity_count": "3-5",
        "research_maturity": "applied proposal / research program design",
        "graph_scope": "compact + full evidence graph",
        "outputs": "concept note, source matrix, claim crosswalk, graph, product plan",
    },
    "manuscript-standard": {
        "source_depth": "<80",
        "commodity_count": "selected final scope",
        "research_maturity": "manuscript background and methods",
        "graph_scope": "full evidence graph",
        "outputs": "claim crosswalk, related work/discussion handoff, integrity report",
    },
    "systematic-map": {
        "source_depth": ">100",
        "commodity_count": "scope-defined",
        "research_maturity": "systematic mapping review",
        "graph_scope": "evidence map with screening log",
        "outputs": "search protocol, screening table, evidence map, PRISMA-lite log",
    },
    "validation-study": {
        "source_depth": "<80",
        "commodity_count": "method-validation scope",
        "research_maturity": "validation study / internal data package",
        "graph_scope": "method-evidence-data graph",
        "outputs": "validation protocol, uncertainty plan, QA/QC evidence graph",
    },
}


def choose(value: str, fallback: str) -> str:
    return value if value else fallback


def append_decision_log(project_root: Path, args: argparse.Namespace, defaults: dict[str, str]) -> Path:
    path = project_root / "08_ProcessRecord" / "decision_log.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(
            "# Decision Log\n\n"
            "| decision_id | date | decision | rationale | evidence | owner |\n"
            "|---|---|---|---|---|---|\n",
            encoding="utf-8",
        )
    now = datetime.now().astimezone()
    decision_id = f"D-{now.strftime('%Y%m%d-%H%M%S')}"
    decision = f"Decision profile set to {args.style} using preset {args.preset}"
    rationale = args.rationale or "Establish decision defaults before moving across SART gates."
    evidence = f"source_depth={choose(args.source_depth, defaults['source_depth'])}; commodity_count={choose(args.commodity_count, defaults['commodity_count'])}; autonomy={args.style}"
    owner = "user-approved" if args.approved else "agent-assumed / pending user approval"
    with path.open("a", encoding="utf-8") as handle:
        handle.write(f"| {decision_id} | {now.date()} | {decision} | {rationale} | {evidence} | {owner} |\n")
    return path


def write_profile(args: argparse.Namespace) -> tuple[Path, Path]:
    project_root = Path(args.project_root).resolve()
    process_dir = project_root / "08_ProcessRecord"
    process_dir.mkdir(parents=True, exist_ok=True)
    defaults = PRESETS[args.preset]
    now = datetime.now().astimezone().isoformat(timespec="seconds")

    profile_path = process_dir / "decision_profile.md"
    profile_path.write_text(
        "\n".join(
            [
                "# SART Decision Profile",
                "",
                f"- Last updated: {now}",
                f"- Operating style: {args.style}",
                f"- Delegated preset: {args.preset}",
                f"- Approval status: {'user-approved' if args.approved else 'pending user approval / agent-assumed'}",
                "",
                "## Scope Defaults",
                "",
                f"- Source depth target: {choose(args.source_depth, defaults['source_depth'])}",
                f"- Target commodity/product count: {choose(args.commodity_count, defaults['commodity_count'])}",
                f"- Research maturity: {choose(args.research_maturity, defaults['research_maturity'])}",
                f"- Graph scope: {choose(args.graph_scope, defaults['graph_scope'])}",
                f"- Primary outputs: {choose(args.outputs, defaults['outputs'])}",
                f"- Source mix: {args.source_mix or 'primary articles, reviews, standards/guidance, method papers, datasets where available'}",
                f"- Language scope: {args.language_scope or 'English + Vietnamese where relevant'}",
                "",
                "## Decision Questions Still Open",
                "",
                f"- {args.open_questions or 'Confirm target commodities, regions, funder/template constraints, and minimum evidence threshold per major claim.'}",
                "",
                "## Rationale",
                "",
                args.rationale or "The selected defaults balance research depth, feasibility, and reviewer traceability.",
                "",
                "## Risks / Uncertainty",
                "",
                args.risks or "Defaults may need revision after source search, stakeholder constraints, sample access, or target venue requirements become clear.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    log_path = append_decision_log(project_root, args, defaults)
    return profile_path, log_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--style", choices=["guided", "delegated", "hybrid", "audit-only"], default="hybrid")
    parser.add_argument("--preset", choices=sorted(PRESETS), default="proposal-standard")
    parser.add_argument("--source-depth", default="")
    parser.add_argument("--commodity-count", default="")
    parser.add_argument("--research-maturity", default="")
    parser.add_argument("--graph-scope", default="")
    parser.add_argument("--outputs", default="")
    parser.add_argument("--source-mix", default="")
    parser.add_argument("--language-scope", default="")
    parser.add_argument("--open-questions", default="")
    parser.add_argument("--rationale", default="")
    parser.add_argument("--risks", default="")
    parser.add_argument("--approved", action="store_true")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    profile_path, log_path = write_profile(args)
    print(profile_path)
    print(log_path)


if __name__ == "__main__":
    main()
