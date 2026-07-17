#!/usr/bin/env python3
"""Validate public-release metadata, local links, versions, and private paths."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


REQUIRED = {
    ".gitattributes",
    ".gitignore",
    ".github/workflows/ci.yml",
    "SKILL.md",
    "README.md",
    "QUICKSTART.md",
    "VALIDATION.md",
    "CITATION.cff",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "NOTICE.md",
    "LICENSE",
    "VERSION",
    "CHANGELOG.md",
    "GITHUB_READINESS.md",
    "agents/openai.yaml",
    "requirements-optional.txt",
    "shared/stage_registry.json",
    "suite/README.md",
}
TEXT_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".cff", ".txt", ".csv"}
MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\((?!https?://|mailto:|#)([^)]+)\)")
PRIVATE_PATHS = {
    "personal_windows_user_path": re.compile(r"(?i)\b[A-Z]:\\Users\\[^<%$\s\\]+"),
    "private_sart_drive_path": re.compile(r"(?i)\bI:\\SART(?:\\|\b)"),
}


def text_files(root: Path) -> list[Path]:
    return [
        path
        for path in root.rglob("*")
        if path.is_file()
        and path.suffix.lower() in TEXT_SUFFIXES
        and "__pycache__" not in path.parts
        and ".git" not in path.parts
    ]


def validate(root: Path) -> dict:
    root = root.resolve()
    findings: list[dict[str, str]] = []
    for relative in sorted(REQUIRED):
        if not (root / relative).is_file():
            findings.append({"code": "missing_required_file", "path": relative})

    version_path = root / "VERSION"
    version = version_path.read_text(encoding="utf-8").strip() if version_path.is_file() else ""
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        findings.append({"code": "invalid_semantic_version", "path": "VERSION"})

    version_targets = {
        "README.md": rf"Current version:\s*`{re.escape(version)}`",
        "CITATION.cff": rf"(?m)^version:\s*[\"']?{re.escape(version)}[\"']?\s*$",
        "CHANGELOG.md": rf"(?m)^## \[{re.escape(version)}\]",
        "QUICKSTART.md": rf"--skill-version\s+[\"']?{re.escape(version)}[\"']?",
        "VALIDATION.md": rf"Version\s+`{re.escape(version)}`",
    }
    for relative, pattern in version_targets.items():
        path = root / relative
        if path.is_file() and not re.search(pattern, path.read_text(encoding="utf-8")):
            findings.append({"code": "version_not_synchronized", "path": relative})

    for path in text_files(root):
        text = path.read_text(encoding="utf-8", errors="replace")
        relative = path.relative_to(root).as_posix()
        for code, pattern in PRIVATE_PATHS.items():
            if pattern.search(text):
                findings.append({"code": code, "path": relative})
        if path.suffix.lower() != ".md":
            continue
        for match in MARKDOWN_LINK.finditer(text):
            raw = match.group(1).strip().strip("<>")
            target_text = raw.split("#", 1)[0]
            if not target_text or target_text.startswith("/"):
                continue
            target = (path.parent / target_text).resolve()
            if not target.exists():
                findings.append({"code": "broken_local_markdown_link", "path": relative, "target": raw})

    user_agent = re.compile(r"SART-Research-Graph-Workflow/(\d+\.\d+\.\d+)")
    scripts_root = root / "scripts"
    if scripts_root.is_dir():
        for path in scripts_root.rglob("*.py"):
            for found in user_agent.findall(path.read_text(encoding="utf-8", errors="replace")):
                if found != version:
                    findings.append(
                        {
                            "code": "user_agent_version_not_synchronized",
                            "path": path.relative_to(root).as_posix(),
                            "found": found,
                        }
                    )

    return {
        "schema": "sart-public-package-audit-v1",
        "root": str(root),
        "version": version,
        "required_files": len(REQUIRED),
        "findings": findings,
        "passed": not findings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    payload = validate(args.root)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if payload["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
