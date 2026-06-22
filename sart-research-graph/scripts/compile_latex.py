#!/usr/bin/env python3
"""Compile LaTeX reproducibly and emit a machine-readable build/quality report."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
from pathlib import Path


ENGINE_ORDER = ["tectonic", "xelatex", "lualatex", "pdflatex"]


def select_engine(requested: str) -> str:
    if requested != "auto":
        return requested if shutil.which(requested) else ""
    return next((engine for engine in ENGINE_ORDER if shutil.which(engine)), "")


def detect_bibliography_engine(tex: str, requested: str) -> str:
    if requested != "auto":
        return requested
    if "\\addbibresource" in tex or "backend=biber" in tex:
        return "biber"
    if "\\bibliography{" in tex:
        return "bibtex"
    return "none"


def run(command: list[str], cwd: Path, timeout: int, env: dict[str, str]) -> dict:
    completed = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False, env=env)
    return {"command": command, "returncode": completed.returncode, "stdout_tail": completed.stdout[-6000:], "stderr_tail": completed.stderr[-6000:]}


def parse_log(text: str) -> dict:
    patterns = {
        "undefined_citations": r"Citation [`']?[^\n]+ undefined|There were undefined citations",
        "undefined_references": r"Reference [`']?[^\n]+ undefined|There were undefined references",
        "overfull_boxes": r"Overfull \\[hv]box",
        "underfull_boxes": r"Underfull \\[hv]box",
        "latex_warnings": r"LaTeX Warning:",
        "package_warnings": r"Package [^\n]+ Warning:",
        "errors": r"^! .+|^.+:\d+: .+Error:",
    }
    return {key: len(re.findall(pattern, text, flags=re.I | re.M)) for key, pattern in patterns.items()}


def build(tex_path: Path, engine_request: str, bibliography_request: str, out_dir: Path, runs: int, timeout: int) -> dict:
    tex_path = tex_path.resolve()
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    engine = select_engine(engine_request)
    tex = tex_path.read_text(encoding="utf-8", errors="replace")
    bibliography_engine = detect_bibliography_engine(tex, bibliography_request)
    payload = {"schema": "sart-latex-build-v1", "created_at": dt.datetime.now(dt.timezone.utc).isoformat(), "tex": str(tex_path), "engine": engine_request, "resolved_engine": engine, "bibliography_engine": bibliography_engine, "commands": [], "runs": [], "status": "failed", "findings": {}, "pdf": ""}
    if not engine:
        payload["status"] = "tool_missing"
        payload["findings"] = {"errors": 1, "message": f"LaTeX engine not found: {engine_request}"}
        return payload
    env = os.environ.copy()
    separator = ";" if os.name == "nt" else ":"
    env["TEXINPUTS"] = str(tex_path.parent) + separator + env.get("TEXINPUTS", "")
    job = tex_path.stem

    def engine_command() -> list[str]:
        if engine == "tectonic":
            return [engine, "--keep-logs", "--keep-intermediates", "--outdir", str(out_dir), str(tex_path)]
        return [engine, "-interaction=nonstopmode", "-halt-on-error", "-file-line-error", f"-output-directory={out_dir}", str(tex_path)]

    first = run(engine_command(), tex_path.parent, timeout, env)
    payload["commands"].append(first["command"]); payload["runs"].append(first)
    if first["returncode"]:
        payload["findings"] = parse_log(first["stdout_tail"] + "\n" + first["stderr_tail"])
        return payload
    if bibliography_engine in {"biber", "bibtex"}:
        tool = shutil.which(bibliography_engine)
        if not tool:
            payload["status"] = "tool_missing"
            payload["findings"] = {"errors": 1, "message": f"Bibliography engine not found: {bibliography_engine}"}
            return payload
        command = [tool]
        if bibliography_engine == "biber":
            command.extend(["--input-directory", str(out_dir), "--output-directory", str(out_dir), job])
        else:
            command.append(str(out_dir / job))
        bib_run = run(command, tex_path.parent, timeout, env)
        payload["commands"].append(command); payload["runs"].append(bib_run)
        if bib_run["returncode"]:
            payload["findings"] = {"errors": 1, "message": bib_run["stderr_tail"] or bib_run["stdout_tail"]}
            return payload
    for _ in range(max(1, runs - 1)):
        result = run(engine_command(), tex_path.parent, timeout, env)
        payload["commands"].append(result["command"]); payload["runs"].append(result)
        if result["returncode"]:
            payload["findings"] = parse_log(result["stdout_tail"] + "\n" + result["stderr_tail"])
            return payload
    log_path = out_dir / f"{job}.log"
    log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else "\n".join(item["stdout_tail"] + item["stderr_tail"] for item in payload["runs"])
    findings = parse_log(log_text)
    pdf = out_dir / f"{job}.pdf"
    terminal = findings["errors"] + findings["undefined_citations"] + findings["undefined_references"]
    warnings = findings["overfull_boxes"] + findings["underfull_boxes"] + findings["latex_warnings"] + findings["package_warnings"]
    payload["findings"] = findings
    payload["pdf"] = str(pdf) if pdf.exists() else ""
    payload["status"] = "failed" if terminal or not pdf.exists() else "completed_with_warnings" if warnings else "completed"
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tex", type=Path, required=True)
    parser.add_argument("--engine", choices=["auto", *ENGINE_ORDER], default="auto")
    parser.add_argument("--bibliography-engine", choices=["auto", "none", "biber", "bibtex"], default="auto")
    parser.add_argument("--out-dir", type=Path)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--strict-warnings", action="store_true")
    args = parser.parse_args()
    out_dir = args.out_dir or args.tex.parent
    payload = build(args.tex, args.engine, args.bibliography_engine, out_dir, args.runs, args.timeout)
    report = args.report or out_dir / f"{args.tex.stem}.latex-build.json"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": payload["status"], "pdf": payload["pdf"], "report": str(report), "findings": payload["findings"]}))
    if payload["status"] in {"failed", "tool_missing"}:
        return 1
    if args.strict_warnings and payload["status"] == "completed_with_warnings":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
