#!/usr/bin/env python3
"""Build PRISMA counts, risk-of-bias summaries, and basic meta-analysis outputs."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path


def read_rows(path: Path | None) -> list[dict[str, str]]:
    if not path:
        return []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return [{k.strip(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(handle)]


def truthy(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "y", "include", "included"}


def prisma_summary(rows: list[dict[str, str]]) -> dict:
    stages = Counter((r.get("screening_stage") or r.get("stage") or "unspecified").lower() for r in rows)
    databases = Counter(r.get("database", "unspecified") or "unspecified" for r in rows)
    exclusions = Counter(r.get("exclusion_reason", "") for r in rows if r.get("exclusion_reason"))
    duplicate_count = sum(truthy(r.get("duplicate", "")) for r in rows)
    included = sum(
        truthy(r.get("included", "")) or (r.get("screening_stage") or "").lower() == "included"
        for r in rows
    )
    return {
        "records": len(rows),
        "duplicates_removed": duplicate_count,
        "records_after_deduplication": max(0, len(rows) - duplicate_count),
        "included": included,
        "by_stage": dict(stages),
        "by_database": dict(databases),
        "exclusion_reasons": dict(exclusions),
    }


def risk_of_bias_summary(rows: list[dict[str, str]]) -> dict:
    identity = {"study_id", "citation", "title", "notes", "overall"}
    domains = sorted({key for row in rows for key in row if key not in identity})
    counts = {domain: Counter() for domain in domains}
    studies = []
    for row in rows:
        judgments = {}
        for domain in domains:
            value = (row.get(domain) or "unclear").lower().replace(" ", "_")
            counts[domain][value] += 1
            judgments[domain] = value
        studies.append({"study_id": row.get("study_id") or row.get("citation") or row.get("title"), "judgments": judgments})
    return {"study_count": len(rows), "domains": {d: dict(c) for d, c in counts.items()}, "studies": studies}


def meta_analysis(rows: list[dict[str, str]]) -> dict:
    effects = []
    for row in rows:
        try:
            yi = float(row.get("effect") or row.get("yi") or "")
            se = float(row.get("se") or row.get("standard_error") or "")
        except ValueError:
            continue
        if se <= 0:
            continue
        effects.append({"study_id": row.get("study_id") or row.get("citation") or f"study-{len(effects)+1}", "effect": yi, "se": se})
    k = len(effects)
    if k == 0:
        return {"k": 0, "status": "no_valid_effects"}
    weights = [1.0 / (item["se"] ** 2) for item in effects]
    sum_w = sum(weights)
    fixed = sum(w * item["effect"] for w, item in zip(weights, effects)) / sum_w
    fixed_se = math.sqrt(1.0 / sum_w)
    q = sum(w * ((item["effect"] - fixed) ** 2) for w, item in zip(weights, effects))
    df = max(0, k - 1)
    c_value = sum_w - (sum(w * w for w in weights) / sum_w)
    tau2 = max(0.0, (q - df) / c_value) if c_value > 0 and df else 0.0
    random_weights = [1.0 / ((item["se"] ** 2) + tau2) for item in effects]
    sum_rw = sum(random_weights)
    random_effect = sum(w * item["effect"] for w, item in zip(random_weights, effects)) / sum_rw
    random_se = math.sqrt(1.0 / sum_rw)
    i2 = max(0.0, ((q - df) / q) * 100.0) if q > 0 and df else 0.0
    return {
        "k": k,
        "status": "computed",
        "model": "DerSimonian-Laird random effects",
        "effect_scale": rows[0].get("effect_scale", "user_declared_or_unspecified") if rows else "unspecified",
        "fixed_effect": {"estimate": fixed, "se": fixed_se, "ci95": [fixed - 1.96 * fixed_se, fixed + 1.96 * fixed_se]},
        "random_effect": {"estimate": random_effect, "se": random_se, "ci95": [random_effect - 1.96 * random_se, random_effect + 1.96 * random_se]},
        "heterogeneity": {"Q": q, "df": df, "I2_percent": i2, "tau2": tau2},
        "studies": effects,
        "caveat": "Statistical output requires domain review, compatible effect measures, and an appropriate model before manuscript use.",
    }


def render_markdown(payload: dict) -> str:
    p = payload["prisma"]
    m = payload["meta_analysis"]
    lines = ["# Systematic Review Audit", "", "## PRISMA Accounting", "", f"- Records: {p['records']}", f"- Duplicates removed: {p['duplicates_removed']}", f"- Included: {p['included']}", "", "## Risk of Bias", "", f"- Studies assessed: {payload['risk_of_bias']['study_count']}", "", "## Meta-analysis", ""]
    if m.get("status") == "computed":
        lines.extend([f"- Studies: {m['k']}", f"- Random-effects estimate: {m['random_effect']['estimate']:.6g}", f"- 95% CI: {m['random_effect']['ci95'][0]:.6g} to {m['random_effect']['ci95'][1]:.6g}", f"- I2: {m['heterogeneity']['I2_percent']:.2f}%", f"- tau2: {m['heterogeneity']['tau2']:.6g}"])
    else:
        lines.append("- No valid effect rows supplied.")
    lines.extend(["", "> This report checks accounting and computes declared effects; it does not establish clinical/scientific appropriateness or replace a statistician.", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screening", type=Path, help="PRISMA screening CSV")
    parser.add_argument("--risk-of-bias", type=Path, help="Risk-of-bias CSV")
    parser.add_argument("--effects", type=Path, help="Effect-size CSV with effect/yi and se columns")
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    payload = {
        "schema": "sart-systematic-review-v1",
        "prisma": prisma_summary(read_rows(args.screening)),
        "risk_of_bias": risk_of_bias_summary(read_rows(args.risk_of_bias)),
        "meta_analysis": meta_analysis(read_rows(args.effects)),
    }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "systematic_review_audit.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (args.out_dir / "systematic_review_audit.md").write_text(render_markdown(payload), encoding="utf-8")
    print(f"Wrote systematic-review outputs to {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
