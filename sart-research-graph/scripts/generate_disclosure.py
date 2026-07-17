#!/usr/bin/env python3
"""Generate an auditable disclosure draft from a completed disclosure record."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def sentence_list(values: list[str]) -> str:
    return "; ".join(value.strip() for value in values if value.strip())


def render(record: dict) -> str:
    tools = sentence_list(record.get("ai_tools", []))
    uses = sentence_list(record.get("uses", []))
    verification = sentence_list(record.get("human_verification", []))
    lines = ["# Disclosure Draft", "", f"- Venue: {record.get('venue', '')}", f"- Policy source: {record.get('policy_url', '')}", "", "## AI-Assistance Disclosure", ""]
    if tools:
        lines.append(f"AI-assisted tools used: {tools}.")
        lines.append(f"Purposes: {uses or 'not recorded' }.")
        lines.append(f"Human verification and responsibility: {verification or 'not recorded'}.")
    else:
        lines.append("No AI-assisted tool use was declared in the supplied record.")
    lines.extend(["", "## Data and Code", "", record.get("data_code_availability") or "Not recorded.", "", "## Funding", "", record.get("funding") or "Not recorded.", "", "## Conflicts of Interest", "", record.get("conflicts") or "Not recorded.", "", "> Draft only. Confirm wording against the current venue policy and actual process records before submission.", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    record = json.loads(args.record.read_text(encoding="utf-8"))
    if not record.get("venue") or not record.get("policy_url"):
        print("Disclosure record must include venue and policy_url")
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(record), encoding="utf-8")
    print(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
