#!/usr/bin/env python3
"""Append an AI recommendation record to a SART project package."""

from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path


def md_escape(value: str) -> str:
    return (value or "").replace("\n", "<br>").replace("|", "\\|").strip()


def slugify(value: str, max_len: int = 48) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "-", value.lower()).strip("-")
    return (slug[:max_len].strip("-") or "recommendation")


def ensure_log(path: Path) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "# AI Recommendation Log\n\n"
        "| ID | Date/time | Stage | Recommendation | Evidence used | Assumptions | Uncertainty | User decision |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- |\n",
        encoding="utf-8",
    )


def append_recommendation(args: argparse.Namespace) -> tuple[Path, Path]:
    project_root = Path(args.project_root).resolve()
    memo_dir = project_root / "09_Analysis_Memo"
    memo_dir.mkdir(parents=True, exist_ok=True)

    now = datetime.now().astimezone()
    record_id = f"REC-{now.strftime('%Y%m%d-%H%M%S')}"
    log_path = memo_dir / "ai_recommendation_log.md"
    ensure_log(log_path)

    row = (
        f"| {record_id} | {md_escape(now.isoformat(timespec='seconds'))} | "
        f"{md_escape(args.stage)} | {md_escape(args.recommendation)} | "
        f"{md_escape(args.evidence)} | {md_escape(args.assumptions)} | "
        f"{md_escape(args.uncertainty)} | {md_escape(args.user_decision)} |\n"
    )
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(row)

    memo_path = memo_dir / f"{now.strftime('%Y%m%d_%H%M%S')}_{slugify(args.stage)}_{slugify(args.recommendation, 36)}.md"
    memo_path.write_text(
        "\n".join(
            [
                f"# AI Recommendation Memo: {record_id}",
                "",
                f"- Date/time: {now.isoformat(timespec='seconds')}",
                f"- Agent/tool: {args.agent}",
                f"- Workflow stage: {args.stage}",
                f"- Recommendation: {args.recommendation}",
                "",
                "## Evidence Used",
                args.evidence or "Not recorded.",
                "",
                "## Analysis",
                args.analysis or "Not recorded.",
                "",
                "## Assumptions",
                args.assumptions or "Not recorded.",
                "",
                "## Uncertainty",
                args.uncertainty or "Not recorded.",
                "",
                "## Risks",
                args.risks or "Not recorded.",
                "",
                "## Alternatives Considered",
                args.alternatives or "Not recorded.",
                "",
                "## User Decision / Approval Status",
                args.user_decision or "Pending user review.",
                "",
                "## Follow-up",
                args.follow_up or "Not recorded.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return log_path, memo_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, help="SART project package root")
    parser.add_argument("--stage", required=True, help="Workflow stage, e.g. intake, graph-build, writing-handoff")
    parser.add_argument("--recommendation", required=True, help="Recommendation text")
    parser.add_argument("--evidence", default="", help="Evidence, files, citations, or graph records used")
    parser.add_argument("--analysis", default="", help="Reasoning summary supporting the recommendation")
    parser.add_argument("--assumptions", default="", help="Assumptions behind the recommendation")
    parser.add_argument("--uncertainty", default="", help="Known uncertainty or confidence limits")
    parser.add_argument("--risks", default="", help="Risks if the recommendation is used")
    parser.add_argument("--alternatives", default="", help="Alternatives considered")
    parser.add_argument("--user-decision", default="Pending user review", help="Approval/rejection status")
    parser.add_argument("--follow-up", default="", help="Follow-up actions")
    parser.add_argument("--agent", default="Codex", help="Agent/tool name")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    log_path, memo_path = append_recommendation(args)
    print(log_path)
    print(memo_path)


if __name__ == "__main__":
    main()
