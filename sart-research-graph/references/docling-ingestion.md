# Docling Ingestion Adapter

Use this adapter when the source library contains PDFs, DOCX, PPTX, XLSX, HTML, Markdown, LaTeX, images, or mixed document folders that need to be normalized before claim extraction.

Docling is optional. The SART workflow must still work from existing notes and `citation_crosswalk_*.md` files when Docling is not installed.

## Why Use Docling

Docling converts diverse document formats into a unified `DoclingDocument` representation and exports Markdown, JSON, HTML, plain text, and related formats. This fits SART because:

- Markdown is readable for claim extraction and human review.
- Docling JSON preserves more structure for provenance-sensitive workflows.
- PDF/DOCX/HTML sources can enter the same downstream crosswalk and graph pipeline.

## Install

Install only when document conversion is needed:

```bash
python -m pip install docling
```

For a locked project environment, install inside that environment instead of the global Python.

## SART Ingestion Layout

Recommended project layout:

```text
research_project/
  sources/
    papers/
    office/
    html/
  normalized/
    markdown/
    docling_json/
    manifest.json
```

## Run

Convert all supported files in a source folder:

```bash
python "<skill>/scripts/docling_ingest.py" --input "<project>/sources" --out-dir "<project>/normalized"
```

Convert one file:

```bash
python "<skill>/scripts/docling_ingest.py" --input "<project>/sources/papers/source.pdf" --out-dir "<project>/normalized"
```

## Output Contract

The adapter writes:

- `normalized/markdown/<source_stem>.md`
- `normalized/docling_json/<source_stem>.json`
- `normalized/manifest.json`

Each manifest entry records:

- source path.
- output Markdown path.
- output Docling JSON path.
- conversion status.
- error message if conversion failed.

## Provenance Rules

Use Docling output for extraction, but keep source auditability:

1. Keep the original source file path in crosswalks.
2. Prefer Docling JSON when page/layout/table provenance matters.
3. Use Markdown for fast reading and paragraph-level claim extraction.
4. Do not assume conversion is perfect. Check tables, formulas, figure captions, and OCR-heavy pages manually.
5. If Docling conversion fails or loses critical layout, mark the source as needing manual review.

## Downstream Use

After ingestion:

1. Read normalized Markdown to identify candidate claims.
2. Use Docling JSON or the original PDF/DOCX for source locations.
3. Create `citation_crosswalk_<section>.md` with evidence locations.
4. Build the SART graph from the crosswalk.

## When Not To Use

Skip Docling when:

- High-quality extracted notes already exist.
- The task only uses existing crosswalks.
- The source is a small plain-text or CSV file that can be read directly.
- The document contains critical equations/tables that require manual inspection before extraction.
