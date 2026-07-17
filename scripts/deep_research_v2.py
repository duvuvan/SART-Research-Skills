#!/usr/bin/env python3
"""Derive common effect sizes and validate RoB 2, ROBINS-I, GRADE, and synthesis diagnostics."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path


ROB2_DOMAINS = [
    "randomization_process",
    "deviations_from_intended_interventions",
    "missing_outcome_data",
    "measurement_of_outcome",
    "selection_of_reported_result",
]
ROBINS_I_DOMAINS = [
    "confounding",
    "participant_selection",
    "classification_of_interventions",
    "deviations_from_intended_interventions",
    "missing_data",
    "measurement_of_outcomes",
    "selection_of_reported_result",
]
ROB2_JUDGMENTS = {"low", "some_concerns", "high"}
ROBINS_I_JUDGMENTS = {"low", "moderate", "serious", "critical", "no_information"}
GRADE_DOWN = ["risk_of_bias", "inconsistency", "indirectness", "imprecision", "publication_bias"]
GRADE_UP = ["large_effect", "dose_response", "residual_confounding"]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return [{str(key).strip(): (value or "").strip() for key, value in row.items()} for row in csv.DictReader(handle)]


def number(row: dict, name: str) -> float:
    try:
        return float(row[name])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"missing or invalid {name}") from exc


def integer(row: dict, name: str) -> int:
    value = number(row, name)
    if not value.is_integer() or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return int(value)


def event_count(row: dict, name: str) -> int:
    value = number(row, name)
    if not value.is_integer() or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return int(value)


def continuous_effect(row: dict, measure: str) -> dict:
    nt, nc = integer(row, "n_treat"), integer(row, "n_control")
    mt, mc = number(row, "mean_treat"), number(row, "mean_control")
    sdt, sdc = number(row, "sd_treat"), number(row, "sd_control")
    if sdt <= 0 or sdc <= 0:
        raise ValueError("standard deviations must be positive")
    if measure == "md":
        effect = mt - mc
        variance = (sdt * sdt / nt) + (sdc * sdc / nc)
        details = {"mean_difference": effect}
    elif measure == "smd":
        df = nt + nc - 2
        if df <= 1:
            raise ValueError("insufficient degrees of freedom for SMD")
        pooled = math.sqrt(((nt - 1) * sdt * sdt + (nc - 1) * sdc * sdc) / df)
        if pooled == 0:
            raise ValueError("pooled standard deviation is zero")
        cohen_d = (mt - mc) / pooled
        correction = 1.0 - 3.0 / (4.0 * df - 1.0)
        effect = correction * cohen_d
        variance = correction * correction * ((nt + nc) / (nt * nc) + (cohen_d * cohen_d) / (2.0 * df))
        details = {"cohen_d": cohen_d, "hedges_correction": correction, "pooled_sd": pooled}
    else:
        raise ValueError(f"unsupported continuous measure: {measure}")
    return {"effect": effect, "variance": variance, "se": math.sqrt(variance), "measure": measure, "details": details}


def binary_effect(row: dict, measure: str) -> dict:
    nt, nc = integer(row, "n_treat"), integer(row, "n_control")
    et, ec = event_count(row, "events_treat"), event_count(row, "events_control")
    if et < 0 or ec < 0 or et > nt or ec > nc:
        raise ValueError("event counts must be between zero and group size")
    a, b, c, d = et, nt - et, ec, nc - ec
    correction = 0.5 if measure in {"log_rr", "log_or"} and min(a, b, c, d) == 0 else 0.0
    if correction:
        a += correction
        b += correction
        c += correction
        d += correction
    if measure == "log_rr":
        effect = math.log((a / (a + b)) / (c / (c + d)))
        variance = 1.0 / a - 1.0 / (a + b) + 1.0 / c - 1.0 / (c + d)
        transformed = math.exp(effect)
    elif measure == "log_or":
        effect = math.log((a * d) / (b * c))
        variance = 1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d
        transformed = math.exp(effect)
    elif measure == "risk_difference":
        pt, pc = et / nt, ec / nc
        effect = pt - pc
        variance = pt * (1.0 - pt) / nt + pc * (1.0 - pc) / nc
        transformed = effect
    else:
        raise ValueError(f"unsupported binary measure: {measure}")
    if variance <= 0:
        raise ValueError("computed variance is not positive")
    return {"effect": effect, "variance": variance, "se": math.sqrt(variance), "measure": measure, "transformed_effect": transformed, "continuity_correction": correction}


def derive_effects(rows: list[dict]) -> dict:
    effects, errors = [], []
    for index, row in enumerate(rows, 1):
        study_id = row.get("study_id") or f"study-{index}"
        design = (row.get("design") or "").lower()
        measure = (row.get("measure") or "").lower()
        try:
            if design == "continuous_parallel":
                result = continuous_effect(row, measure)
            elif design == "binary_parallel":
                result = binary_effect(row, measure)
            else:
                raise ValueError(f"unsupported design: {design}")
            effects.append({
                "study_id": study_id,
                "analysis_id": row.get("analysis_id", "primary") or "primary",
                "outcome_id": row.get("outcome_id", "primary") or "primary",
                "design": design,
                "subgroup": row.get("subgroup", ""),
                "rob_overall": row.get("rob_overall", ""),
                **result,
            })
        except ValueError as exc:
            errors.append({"row": index, "study_id": study_id, "error": str(exc)})
    return {"schema": "sart-effect-size-derivation-v2", "effects": effects, "errors": errors, "valid": bool(effects) and not errors, "scope": "Independent parallel-group continuous and binary outcomes only; paired, clustered, crossover, survival, diagnostic, and multilevel designs require specialist methods."}


def t_critical_975(df: int) -> float:
    table = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086, 21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060, 26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045, 30: 2.042}
    return table.get(max(1, df), 1.96)


def pool_effects(effects: list[dict]) -> dict:
    k = len(effects)
    if not k:
        return {"k": 0, "status": "no_valid_effects"}
    weights = [1.0 / item["variance"] for item in effects]
    sum_w = sum(weights)
    fixed = sum(weight * item["effect"] for weight, item in zip(weights, effects)) / sum_w
    fixed_se = math.sqrt(1.0 / sum_w)
    q = sum(weight * (item["effect"] - fixed) ** 2 for weight, item in zip(weights, effects))
    df = k - 1
    c_value = sum_w - sum(weight * weight for weight in weights) / sum_w
    tau2 = max(0.0, (q - df) / c_value) if df > 0 and c_value > 0 else 0.0
    random_weights = [1.0 / (item["variance"] + tau2) for item in effects]
    sum_rw = sum(random_weights)
    random_effect = sum(weight * item["effect"] for weight, item in zip(random_weights, effects)) / sum_rw
    random_se = math.sqrt(1.0 / sum_rw)
    i2 = max(0.0, (q - df) / q * 100.0) if q > 0 and df > 0 else 0.0
    critical = t_critical_975(df) if k < 30 else 1.96
    prediction_se = math.sqrt(tau2 + random_se * random_se)
    return {
        "k": k,
        "status": "computed",
        "model": "inverse-variance fixed effect and DerSimonian-Laird random effects",
        "fixed_effect": {"estimate": fixed, "se": fixed_se, "ci95": [fixed - 1.96 * fixed_se, fixed + 1.96 * fixed_se]},
        "random_effect": {"estimate": random_effect, "se": random_se, "ci95": [random_effect - critical * random_se, random_effect + critical * random_se]},
        "prediction_interval95": [random_effect - critical * prediction_se, random_effect + critical * prediction_se] if k >= 3 else None,
        "heterogeneity": {"Q": q, "df": df, "I2_percent": i2, "tau2_DL": tau2},
        "interval_note": "Random-effect and prediction intervals use a t critical value for k<30; tau2 uses DerSimonian-Laird.",
    }


def egger_test(effects: list[dict]) -> dict:
    if len(effects) < 10:
        return {"status": "not_run", "reason": "Egger regression requires at least 10 studies in this workflow"}
    x = [1.0 / item["se"] for item in effects]
    y = [item["effect"] / item["se"] for item in effects]
    n = len(x)
    mean_x, mean_y = sum(x) / n, sum(y) / n
    sxx = sum((value - mean_x) ** 2 for value in x)
    if sxx == 0:
        return {"status": "not_run", "reason": "precision has zero variance"}
    slope = sum((vx - mean_x) * (vy - mean_y) for vx, vy in zip(x, y)) / sxx
    intercept = mean_y - slope * mean_x
    residuals = [vy - (intercept + slope * vx) for vx, vy in zip(x, y)]
    residual_variance = sum(value * value for value in residuals) / max(1, n - 2)
    intercept_se = math.sqrt(residual_variance * (1.0 / n + mean_x * mean_x / sxx))
    z_value = intercept / intercept_se if intercept_se else 0.0
    p_approx = math.erfc(abs(z_value) / math.sqrt(2.0))
    return {"status": "computed", "intercept": intercept, "se": intercept_se, "z_normal_approx": z_value, "p_two_sided_normal_approx": p_approx, "signal": p_approx < 0.10, "caveat": "Funnel asymmetry is not proof of publication bias; regression assumptions and small-study effects require expert interpretation."}


def analyze_compatible_effects(valid: list[dict]) -> dict:
    primary = pool_effects(valid)
    leave_one_out = []
    if len(valid) >= 3:
        for omitted in valid:
            pooled = pool_effects([item for item in valid if item is not omitted])
            leave_one_out.append({"omitted_study_id": omitted["study_id"], "random_effect": pooled.get("random_effect", {}).get("estimate"), "I2_percent": pooled.get("heterogeneity", {}).get("I2_percent")})
    lower_risk = [item for item in valid if str(item.get("rob_overall", "")).lower().replace(" ", "_") not in {"high", "serious", "critical"}]
    sensitivity = {"leave_one_out": leave_one_out, "exclude_high_serious_critical_rob": pool_effects(lower_risk) if len(lower_risk) != len(valid) and lower_risk else {"status": "not_applicable"}}
    return {
        "primary": primary,
        "sensitivity": sensitivity,
        "publication_bias": {"egger": egger_test(valid), "funnel_data": [{"study_id": item["study_id"], "effect": item["effect"], "se": item["se"]} for item in valid]},
        "studies": valid,
        "valid": primary.get("status") == "computed",
    }


def meta_analysis(effects: list[dict]) -> dict:
    valid = [item for item in effects if item.get("variance", 0) > 0 and item.get("se", 0) > 0]
    groups: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for item in valid:
        key = (
            str(item.get("analysis_id") or "primary"),
            str(item.get("outcome_id") or "primary"),
            str(item.get("measure") or "declared"),
        )
        groups[key].append(item)
    analyses = []
    for (analysis_id, outcome_id, measure), rows in sorted(groups.items()):
        analyses.append({
            "analysis_id": analysis_id,
            "outcome_id": outcome_id,
            "measure": measure,
            **analyze_compatible_effects(rows),
        })
    result = {
        "schema": "sart-meta-analysis-v2",
        "analyses": analyses,
        "valid": bool(analyses) and all(item["valid"] for item in analyses),
        "limitations": [
            "Effects are pooled only within an identical analysis_id, outcome_id, and measure. These labels are declared inputs and must be reviewed.",
            "Effect compatibility, dependency, estimand, direction, multiplicity, and unit-of-analysis assumptions must be reviewed before use.",
            "Trim-and-fill is intentionally not implemented because its output can be misleading without specialist review.",
        ],
    }
    if len(analyses) == 1:
        result.update({key: analyses[0][key] for key in ("primary", "sensitivity", "publication_bias", "studies")})
    return result


def normalize(value: str) -> str:
    return value.strip().lower().replace("-", "_").replace(" ", "_")


def derive_rob_overall(tool: str, judgments: list[str]) -> str:
    if tool == "rob2":
        return "high" if "high" in judgments else "some_concerns" if "some_concerns" in judgments else "low"
    rank = {"low": 0, "moderate": 1, "serious": 2, "critical": 3, "no_information": 4}
    return max(judgments, key=lambda value: rank[value])


def assess_risk_of_bias(rows: list[dict]) -> dict:
    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in rows:
        tool = normalize(row.get("tool", ""))
        tool = {"rob_2": "rob2", "robins-i": "robins_i"}.get(tool, tool)
        grouped[(row.get("study_id", ""), tool)].append(row)
    studies, findings = [], []
    for (study_id, tool), items in grouped.items():
        required = ROB2_DOMAINS if tool == "rob2" else ROBINS_I_DOMAINS if tool == "robins_i" else []
        allowed = ROB2_JUDGMENTS if tool == "rob2" else ROBINS_I_JUDGMENTS if tool == "robins_i" else set()
        by_domain = {normalize(item.get("domain", "")): item for item in items}
        missing = [domain for domain in required if domain not in by_domain]
        invalid, domains = [], []
        for domain in required:
            row = by_domain.get(domain, {})
            judgment = normalize(row.get("judgment", ""))
            row_findings = []
            if judgment not in allowed:
                row_findings.append("invalid_judgment")
            if not row.get("rationale", "").strip():
                row_findings.append("missing_rationale")
            if not row.get("locator", "").strip():
                row_findings.append("missing_locator")
            invalid.extend(f"{domain}:{value}" for value in row_findings)
            domains.append({"domain": domain, "judgment": judgment, "rationale": row.get("rationale", ""), "locator": row.get("locator", ""), "source_id": row.get("source_id", ""), "findings": row_findings})
        judgments = [record["judgment"] for record in domains if record["judgment"] in allowed]
        overall = derive_rob_overall(tool, judgments) if required and len(judgments) == len(required) else "incomplete"
        assessor_flags = []
        if tool == "rob2" and judgments.count("some_concerns") >= 2 and "high" not in judgments:
            assessor_flags.append("multiple_some_concerns_require_assessor_overall_judgment")
        record = {"study_id": study_id, "tool": tool, "domains": domains, "missing_domains": missing, "validation_findings": invalid, "assessor_flags": assessor_flags, "overall": overall, "valid": bool(required) and not missing and not invalid}
        studies.append(record)
        findings.extend({"study_id": study_id, "finding": value} for value in [*missing, *invalid])
    return {"schema": "sart-risk-of-bias-v2", "studies": studies, "findings": findings, "valid": bool(studies) and not findings, "method": "Tool-domain completeness and mechanical overall judgment; domain judgments remain accountable expert inputs."}


def rating(row: dict, name: str, maximum: int) -> int:
    raw = row.get(name, "0") or "0"
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer") from exc
    if value < 0 or value > maximum:
        raise ValueError(f"{name} must be between 0 and {maximum}")
    return value


def grade_assessment(rows: list[dict]) -> dict:
    outcomes, findings = [], []
    labels = {4: "high", 3: "moderate", 2: "low", 1: "very_low"}
    for index, row in enumerate(rows, 1):
        outcome_id = row.get("outcome_id") or f"outcome-{index}"
        design = normalize(row.get("study_design", ""))
        start = 4 if design in {"randomized", "rct", "randomized_trial"} else 2 if design in {"observational", "nonrandomized", "non_randomized"} else None
        errors = []
        if start is None:
            errors.append("unsupported_or_missing_study_design")
            start = 2
        try:
            downgrades = {name: rating(row, name, 2) for name in GRADE_DOWN}
            upgrades = {name: rating(row, name, 1) for name in GRADE_UP}
        except ValueError as exc:
            errors.append(str(exc))
            downgrades = {name: 0 for name in GRADE_DOWN}
            upgrades = {name: 0 for name in GRADE_UP}
        if not row.get("rationale", "").strip():
            errors.append("missing_rationale")
        if not row.get("source_ids", "").strip():
            errors.append("missing_source_ids")
        score = max(1, min(4, start - sum(downgrades.values()) + sum(upgrades.values())))
        outcomes.append({"outcome_id": outcome_id, "study_design": design, "starting_level": labels[start], "downgrades": downgrades, "upgrades": upgrades, "certainty": labels[score], "certainty_score": score, "rationale": row.get("rationale", ""), "source_ids": [value.strip() for value in row.get("source_ids", "").split(";") if value.strip()], "validation_findings": errors, "valid": not errors})
        findings.extend({"outcome_id": outcome_id, "finding": error} for error in errors)
    return {"schema": "sart-grade-assessment-v2", "outcomes": outcomes, "findings": findings, "valid": bool(outcomes) and not findings, "method": "Mechanical application of declared GRADE ratings; the engine does not infer downgrade or upgrade judgments."}


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def bundle_reports(reports: dict[str, dict]) -> dict:
    required = {"effect_size", "meta_analysis", "risk_of_bias", "grade"}
    valid = required <= set(reports) and all(isinstance(reports[key], dict) and reports[key].get("valid") is True for key in required)
    return {
        "schema": "sart-deep-research-audit-v2",
        "reports": reports,
        "valid": valid,
        "passed": valid,
        "limitations": "Validity means required structure and calculations completed; it does not certify scientific appropriateness.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    effect = sub.add_parser("effect-size")
    effect.add_argument("--input", type=Path, required=True)
    effect.add_argument("--out", type=Path, required=True)
    meta = sub.add_parser("meta-analyze")
    meta.add_argument("--effects", type=Path, required=True)
    meta.add_argument("--out", type=Path, required=True)
    rob = sub.add_parser("risk-of-bias")
    rob.add_argument("--input", type=Path, required=True)
    rob.add_argument("--out", type=Path, required=True)
    grade = sub.add_parser("grade")
    grade.add_argument("--input", type=Path, required=True)
    grade.add_argument("--out", type=Path, required=True)
    bundle = sub.add_parser("bundle")
    bundle.add_argument("--effect-report", type=Path)
    bundle.add_argument("--meta-report", type=Path)
    bundle.add_argument("--rob-report", type=Path)
    bundle.add_argument("--grade-report", type=Path)
    bundle.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "effect-size":
        payload = derive_effects(read_csv(args.input))
    elif args.command == "meta-analyze":
        source = json.loads(args.effects.read_text(encoding="utf-8"))
        payload = meta_analysis(source.get("effects", source if isinstance(source, list) else []))
    elif args.command == "risk-of-bias":
        payload = assess_risk_of_bias(read_csv(args.input))
    elif args.command == "grade":
        payload = grade_assessment(read_csv(args.input))
    else:
        reports = {}
        for key, path in (("effect_size", args.effect_report), ("meta_analysis", args.meta_report), ("risk_of_bias", args.rob_report), ("grade", args.grade_report)):
            if path:
                reports[key] = json.loads(path.read_text(encoding="utf-8"))
        payload = bundle_reports(reports)
    write_json(args.out, payload)
    print(json.dumps({"schema": payload.get("schema"), "valid": payload.get("valid")}))
    return 0 if payload.get("valid", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
