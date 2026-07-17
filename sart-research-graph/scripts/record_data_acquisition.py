#!/usr/bin/env python3
"""Record raw, scraped, processed, or external data acquisition in a SART project package."""

from __future__ import annotations

import argparse
import shutil
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse


DATA_SUBDIRS = {
    "raw": "raw",
    "scraped": "scraped",
    "processed": "processed",
    "external": "external",
}


def md_escape(value: str) -> str:
    return (value or "").replace("\n", "<br>").replace("|", "\\|").strip()


def ensure_table(path: Path, title: str, header: str) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# {title}\n\n{header}\n", encoding="utf-8")


def filename_from_url(url: str) -> str:
    parsed = urlparse(url)
    name = Path(parsed.path).name
    return name or "downloaded_source"


def acquire_file(args: argparse.Namespace, target_dir: Path) -> Path | None:
    if not args.local_file and not args.url:
        return None

    target_dir.mkdir(parents=True, exist_ok=True)
    if args.local_file:
        source_path = Path(args.local_file).resolve()
        if not source_path.exists():
            raise SystemExit(f"Local file not found: {source_path}")
        out_name = args.output_name or source_path.name
        target_path = target_dir / out_name
        shutil.copy2(source_path, target_path)
        return target_path

    out_name = args.output_name or filename_from_url(args.url)
    target_path = target_dir / out_name
    request = urllib.request.Request(args.url, headers={"User-Agent": args.user_agent})
    with urllib.request.urlopen(request, timeout=args.timeout) as response:
        target_path.write_bytes(response.read())
    return target_path


def append_logs(args: argparse.Namespace, stored_path: Path | None) -> tuple[Path, Path | None]:
    project_root = Path(args.project_root).resolve()
    data_root = project_root / "01_Data"
    target_dir = data_root / DATA_SUBDIRS[args.kind]
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    stored_rel = stored_path.relative_to(project_root).as_posix() if stored_path else ""

    provenance_path = data_root / "data_provenance_log.md"
    ensure_table(
        provenance_path,
        "Data Provenance Log",
        "| Date/time | Kind | Source | Stored path | Method | Query/filter | License/terms | Notes |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    )
    with provenance_path.open("a", encoding="utf-8") as handle:
        handle.write(
            f"| {md_escape(now)} | {md_escape(args.kind)} | {md_escape(args.source or args.url or args.local_file)} | "
            f"{md_escape(stored_rel)} | {md_escape(args.method)} | {md_escape(args.query_filter)} | "
            f"{md_escape(args.license_terms)} | {md_escape(args.notes)} |\n"
        )

    scraping_path = None
    if args.kind == "scraped" or args.url:
        scraping_path = data_root / "scraping_log.md"
        ensure_table(
            scraping_path,
            "Scraping / Retrieval Log",
            "| Date/time | URL/source | Tool/method | User agent | Query/filter | Stored path | Compliance notes |\n"
            "| --- | --- | --- | --- | --- | --- | --- |",
        )
        with scraping_path.open("a", encoding="utf-8") as handle:
            handle.write(
                f"| {md_escape(now)} | {md_escape(args.url or args.source)} | {md_escape(args.method)} | "
                f"{md_escape(args.user_agent)} | {md_escape(args.query_filter)} | {md_escape(stored_rel)} | "
                f"{md_escape(args.compliance_notes)} |\n"
            )
    return provenance_path, scraping_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, help="SART project package root")
    parser.add_argument("--kind", choices=sorted(DATA_SUBDIRS), default="raw", help="Data acquisition class")
    parser.add_argument("--source", default="", help="Human-readable source name")
    parser.add_argument("--method", required=True, help="Acquisition method, script, query, or manual process")
    parser.add_argument("--local-file", default="", help="Optional local file to copy into the project package")
    parser.add_argument("--url", default="", help="Optional URL to retrieve and store")
    parser.add_argument("--output-name", default="", help="Stored filename for copied/downloaded content")
    parser.add_argument("--query-filter", default="", help="Search query, filters, date range, or API parameters")
    parser.add_argument("--license-terms", default="", help="License, reuse terms, or access restrictions")
    parser.add_argument("--notes", default="", help="General provenance notes")
    parser.add_argument("--compliance-notes", default="", help="Robots.txt, API policy, privacy, or access notes")
    parser.add_argument("--user-agent", default="SART-Research-Graph-Workflow/2.x", help="User agent for URL retrieval")
    parser.add_argument("--timeout", type=int, default=30, help="URL retrieval timeout in seconds")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    project_root = Path(args.project_root).resolve()
    target_dir = project_root / "01_Data" / DATA_SUBDIRS[args.kind]
    stored_path = acquire_file(args, target_dir)
    provenance_path, scraping_path = append_logs(args, stored_path)
    print(provenance_path)
    if scraping_path:
        print(scraping_path)
    if stored_path:
        print(stored_path)


if __name__ == "__main__":
    main()
