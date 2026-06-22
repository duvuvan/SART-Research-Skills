#!/usr/bin/env python3
"""Normalize source documents with Docling into Markdown and Docling JSON."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".xlsx",
    ".pptx",
    ".html",
    ".xhtml",
    ".md",
    ".adoc",
    ".tex",
    ".csv",
    ".png",
    ".jpg",
    ".jpeg",
    ".tif",
    ".tiff",
    ".bmp",
    ".webp",
}


def safe_stem(path: Path) -> str:
    stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", path.stem).strip("_")
    return stem or "document"


def collect_inputs(input_path: Path) -> list[Path]:
    if input_path.is_file():
        return [input_path]
    files: list[Path] = []
    for path in input_path.rglob("*"):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            files.append(path)
    return sorted(files)


def unique_path(directory: Path, stem: str, suffix: str) -> Path:
    candidate = directory / f"{stem}{suffix}"
    index = 2
    while candidate.exists():
        candidate = directory / f"{stem}_{index}{suffix}"
        index += 1
    return candidate


def export_json(document) -> dict:
    if hasattr(document, "export_to_dict"):
        return document.export_to_dict()
    if hasattr(document, "model_dump"):
        return document.model_dump()
    raise TypeError("Docling document does not expose export_to_dict or model_dump")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Input file or directory")
    parser.add_argument("--out-dir", required=True, help="Output normalized directory")
    args = parser.parse_args()

    try:
        from docling.document_converter import DocumentConverter
    except ImportError:
        print("Docling is not installed. Install with: python -m pip install docling", file=sys.stderr)
        return 2

    input_path = Path(args.input)
    out_dir = Path(args.out_dir)
    markdown_dir = out_dir / "markdown"
    json_dir = out_dir / "docling_json"
    markdown_dir.mkdir(parents=True, exist_ok=True)
    json_dir.mkdir(parents=True, exist_ok=True)

    converter = DocumentConverter()
    manifest: list[dict] = []

    for source in collect_inputs(input_path):
        entry = {
            "source": str(source),
            "status": "pending",
            "markdown": "",
            "docling_json": "",
            "error": "",
        }
        try:
            result = converter.convert(str(source))
            document = result.document
            stem = safe_stem(source)

            markdown_path = unique_path(markdown_dir, stem, ".md")
            json_path = unique_path(json_dir, stem, ".json")

            markdown_path.write_text(document.export_to_markdown(), encoding="utf-8")
            json_path.write_text(json.dumps(export_json(document), ensure_ascii=False, indent=2), encoding="utf-8")

            entry.update(
                {
                    "status": "converted",
                    "markdown": str(markdown_path),
                    "docling_json": str(json_path),
                }
            )
        except Exception as exc:  # Conversion should continue across a batch.
            entry.update({"status": "failed", "error": str(exc)})
        manifest.append(entry)

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    converted = sum(1 for item in manifest if item["status"] == "converted")
    failed = sum(1 for item in manifest if item["status"] == "failed")
    print(f"Wrote {manifest_path}; converted={converted}; failed={failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
