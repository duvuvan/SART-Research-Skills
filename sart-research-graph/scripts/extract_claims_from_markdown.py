#!/usr/bin/env python3
"""Extract candidate claims from normalized Markdown into a SART crosswalk scaffold."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path


CLAIM_HINTS = {
    "limitation": ["limit", "limitation", "uncertain", "uncertainty", "may not", "cannot", "however"],
    "recommendation": ["recommend", "should", "future work", "propose"],
    "method": ["method", "procedure", "protocol", "analysis", "measured", "calculated", "validated"],
    "result": ["found", "showed", "observed", "demonstrated", "increased", "decreased", "higher", "lower"],
    "mechanism": ["because", "due to", "driven by", "mechanism", "explains"],
}


def sentences(markdown: str) -> list[str]:
    text = re.sub(r"```.*?```", " ", markdown, flags=re.DOTALL)
    text = re.sub(r"`[^`]+`", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", text)
    text = re.sub(r"\[[^\]]+\]\([^)]+\)", " ", text)
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text)
    return [p.strip() for p in parts if 40 <= len(p.strip()) <= 420]


def classify(sentence: str) -> str:
    lower = sentence.lower()
    for claim_type, hints in CLAIM_HINTS.items():
        if any(hint in lower for hint in hints):
            return claim_type
    return "background"


def confidence(sentence: str) -> str:
    lower = sentence.lower()
    if any(term in lower for term in ["may", "might", "could", "suggest", "possible", "likely"]):
        return "cautious"
    if any(term in lower for term in ["must", "demonstrates", "confirms", "proves"]):
        return "strong"
    return "moderate"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Input Markdown file or folder")
    parser.add_argument("--out", required=True, help="Output citation_crosswalk_*.md scaffold")
    parser.add_argument("--section", default="extracted", help="Section slug/name")
    parser.add_argument("--max-claims", type=int, default=80, help="Maximum candidate claims")
    args = parser.parse_args()

    source = Path(args.input)
    paths = sorted(source.rglob("*.md")) if source.is_dir() else [source]
    rows: list[dict[str, str]] = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        for sent in sentences(text):
            rows.append(
                {
                    "claim_id": f"C-{len(rows) + 1:03d}",
                    "manuscript_claim": sent,
                    "claim_type": classify(sent),
                    "confidence": confidence(sent),
                    "source_type": "to-be-verified",
                    "citation_key": "",
                    "source_title": "",
                    "location": f"{path.name}: to be located",
                    "evidence_used": "",
                    "use_and_caveat": "Candidate claim extracted from Markdown; verify before graph build or writing.",
                    "status": "needs evidence",
                }
            )
            if len(rows) >= args.max_claims:
                break
        if len(rows) >= args.max_claims:
            break

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    headers = [
        "Claim ID",
        "Manuscript claim",
        "Claim type",
        "Confidence",
        "Source type",
        "Citation / key",
        "Source title",
        "Location",
        "Evidence used",
        "Use and caveat",
        "Status",
    ]
    lines = [f"# Citation Crosswalk - {args.section}", ""]
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("|" + "|".join(["---"] * len(headers)) + "|")
    for row in rows:
        values = [
            row["claim_id"],
            row["manuscript_claim"],
            row["claim_type"],
            row["confidence"],
            row["source_type"],
            row["citation_key"],
            row["source_title"],
            row["location"],
            row["evidence_used"],
            row["use_and_caveat"],
            row["status"],
        ]
        safe_values = [value.replace("|", "\\|").replace("\n", " ") for value in values]
        lines.append("| " + " | ".join(safe_values) + " |")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")

    csv_out = out.with_suffix(".csv")
    with csv_out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["claim_id"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {out} with {len(rows)} candidate claims")
    print(f"Wrote {csv_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
