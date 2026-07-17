#!/usr/bin/env python3
"""Convert manuscripts to Markdown, LaTeX, DOCX, or PDF with a reproducible log."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
from pathlib import Path

from compile_latex import build as compile_tex
from latex_render import latex_escape, load_profiles, render

def basic_latex(markdown: str) -> str:
    """Backward-compatible article renderer used by v2.5 callers."""
    return render(markdown, profile_name="article")[0]


def run_pandoc(args: argparse.Namespace) -> tuple[list[str], str]:
    pandoc = shutil.which("pandoc")
    if not pandoc:
        raise RuntimeError("Pandoc is required for DOCX/PDF conversion")
    command = [pandoc, str(args.input), "-o", str(args.out)]
    if args.format == "latex":
        profile = load_profiles()[args.latex_profile]
        command.extend(["--standalone", "-V", f"documentclass={profile['documentclass']}"])
        for option in profile.get("options", []):
            command.extend(["-V", f"classoption={option}"])
    if args.title:
        command.extend(["-M", f"title={args.title}"])
    for author in args.author:
        command.extend(["-M", f"author={author}"])
    if args.template:
        command.extend(["--reference-doc" if args.format == "docx" else "--template", str(args.template)])
    if args.bibliography:
        command.extend(["--bibliography", str(args.bibliography), "--citeproc"])
    if args.csl:
        command.extend(["--csl", str(args.csl)])
    if args.format == "pdf" and args.pdf_engine:
        command.extend(["--pdf-engine", args.pdf_engine])
    completed = subprocess.run(command, capture_output=True, text=True, timeout=args.timeout, check=False)
    if completed.returncode:
        raise RuntimeError(completed.stderr.strip() or f"Pandoc failed with exit code {completed.returncode}")
    return command, completed.stderr.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--format", choices=["md", "latex", "docx", "pdf"], required=True)
    parser.add_argument("--template", type=Path)
    parser.add_argument("--bibliography", type=Path)
    parser.add_argument("--csl", type=Path)
    parser.add_argument("--pdf-engine", default="tectonic")
    parser.add_argument("--latex-backend", choices=["auto", "native", "pandoc"], default="auto")
    parser.add_argument("--latex-profile", choices=sorted(load_profiles()), default="article")
    parser.add_argument("--title", default="")
    parser.add_argument("--author", action="append", default=[])
    parser.add_argument("--abstract-file", type=Path)
    parser.add_argument("--keywords", default="", help="Comma-separated keywords")
    parser.add_argument("--bibliography-engine", choices=["", "biber", "bibtex"], default="")
    parser.add_argument("--citation-style", default="")
    parser.add_argument("--compile", action="store_true", help="Compile LaTeX output to PDF")
    parser.add_argument("--latex-engine", choices=["auto", "tectonic", "xelatex", "lualatex", "pdflatex"], default="auto")
    parser.add_argument("--latex-report", type=Path, help="Optional path for the standalone LaTeX build report")
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--log", type=Path)
    args = parser.parse_args()
    if not args.input.is_file():
        parser.error("--input must exist")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    command: list[str] = []
    status = "completed"
    error = ""
    settings: dict = {}
    compile_report: dict = {}
    try:
        if args.format == "md":
            shutil.copy2(args.input, args.out)
            command = ["copy", str(args.input), str(args.out)]
        elif args.format in {"latex", "pdf"} and (args.latex_backend == "native" or (args.latex_backend == "auto" and not shutil.which("pandoc"))):
            tex_out = args.out if args.format == "latex" else args.out.with_suffix(".tex")
            abstract = args.abstract_file.read_text(encoding="utf-8") if args.abstract_file else ""
            bibliography_for_tex = ""
            if args.bibliography:
                local_bibliography = tex_out.parent / args.bibliography.name
                if args.bibliography.resolve() != local_bibliography.resolve():
                    shutil.copy2(args.bibliography, local_bibliography)
                bibliography_for_tex = local_bibliography.name
            tex, settings = render(
                args.input.read_text(encoding="utf-8"),
                profile_name=args.latex_profile,
                title=args.title,
                authors=args.author,
                abstract=abstract,
                keywords=[item.strip() for item in args.keywords.split(",") if item.strip()],
                bibliography=bibliography_for_tex,
                bibliography_engine=args.bibliography_engine,
                citation_style=args.citation_style,
            )
            tex_out.write_text(tex, encoding="utf-8")
            command = ["sart-native-latex", str(args.input), str(tex_out), f"--profile={args.latex_profile}"]
            if args.format == "pdf" or args.compile:
                compile_report = compile_tex(tex_out, args.latex_engine, args.bibliography_engine or "auto", args.out.parent, 3, args.timeout)
                if compile_report["status"] in {"failed", "tool_missing"}:
                    raise RuntimeError(str(compile_report.get("findings", {})))
        else:
            command, _ = run_pandoc(args)
            if args.format == "latex" and args.compile:
                compile_report = compile_tex(args.out, args.latex_engine, args.bibliography_engine or "auto", args.out.parent, 3, args.timeout)
                if compile_report["status"] in {"failed", "tool_missing"}:
                    raise RuntimeError(str(compile_report.get("findings", {})))
    except RuntimeError as exc:
        status, error = "failed", str(exc)
    if compile_report:
        latex_report = args.latex_report or args.out.with_suffix(".latex-build.json")
        latex_report.parent.mkdir(parents=True, exist_ok=True)
        latex_report.write_text(json.dumps(compile_report, ensure_ascii=False, indent=2), encoding="utf-8")
    payload = {"schema": "sart-format-run-v2", "created_at": dt.datetime.now(dt.timezone.utc).isoformat(), "input": str(args.input), "output": str(args.out), "format": args.format, "template": str(args.template or ""), "bibliography": str(args.bibliography or ""), "csl": str(args.csl or ""), "latex_backend": args.latex_backend, "latex_profile": args.latex_profile, "settings": settings, "command": command, "compile_report": compile_report, "status": status, "error": error}
    log = args.log or args.out.with_suffix(args.out.suffix + ".run.json")
    log.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({"status": status, "output": str(args.out), "log": str(log)}))
    return 0 if status == "completed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
