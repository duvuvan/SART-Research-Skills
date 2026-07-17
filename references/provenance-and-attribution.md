# Provenance and Attribution

## Purpose

This file records the conceptual sources, implementation boundaries, and professional claims behind SART Research Graph Workflow.

The workflow is an original Codex skill implementation. It learns from public tools and research-agent patterns, but it does not vendor, copy, or redistribute code from the external repositories listed below.

## Design Lineage

| Source | What was studied or used | How this workflow uses it |
|---|---|---|
| `duvuvan/SART-Research-Skills` | Public SART five-skill suite architecture: evidence graph, deep research, academic writing, peer review, and pipeline orchestration | Used as strategic architecture and SART brand direction for v1.1 operating-model consolidation. Not vendored into this Codex skill. |
| `Imbad0202/academic-research-skills-codex` | Codex-native academic research suite packaging, research workflow routing, human-in-the-loop research skill design | Used as workflow inspiration for modular Codex research skills. Not vendored. |
| `Imbad0202/academic-research-skills` | Claude Code academic research skill concepts: deep research, paper writing, reviewer workflow, academic pipeline | Used as conceptual background only. Not used directly in this Codex skill. |
| `docling-project/docling` | Document conversion and normalization for PDF, DOCX, XLSX, PPTX, HTML, Markdown, LaTeX, images, and Docling JSON | Integrated as an optional runtime dependency through `scripts/docling_ingest.py`. |
| `nexu-io/html-anything` | Agent-era HTML export philosophy, single-file reader surfaces, local-first HTML deliverables, and export UX concepts | Conceptual inspiration for SART browser-viewable HTML graph, notes, and project dashboard exports. Not vendored. |
| OpenAlex API | Scholarly metadata, works, DOI lookup, citation/reference metadata, concepts | Integrated through `scripts/enrich_scholarly_metadata.py` for optional metadata enrichment. |
| Semantic Scholar Academic Graph API | Paper metadata, authors, abstracts, citations, references, citation counts | Integrated through `scripts/enrich_scholarly_metadata.py` for optional metadata enrichment. |
| Crossref and arXiv public services | DOI and preprint identifier resolution | Used by `scripts/verify_citations.py` for deterministic citation-existence checks; not treated as claim evidence. |
| OpenAI-compatible model APIs | Optional independent review | Supported by a provider-neutral adapter with explicit consent; no provider SDK is bundled. |
| Pandoc | Optional DOCX/PDF document conversion | Invoked as a separately installed command-line runtime by `format_manuscript.py`; not bundled. |
| Cytoscape.js | Browser-oriented graph/network visualization data model | Export target through `scripts/export_cytoscape.py`. |
| Obsidian-style research workflows | Durable Markdown notes, wikilinks, knowledge graph navigation | Export target through `scripts/export_obsidian.py`. |
| `anoopkcn/obsidian-reference-map` | Citation map and cited/citing reference exploration patterns | Conceptual inspiration for reference-map navigation. Code not copied. |
| `noduslabs/infranodus-obsidian-plugin` | Text network analysis, topic clusters, graph-based idea/gap discovery | Conceptual inspiration for later graph analysis features. Code not copied. |
| `hardikpandya/stop-slop` | AI-like prose pattern detection and directness-focused editing concept | Conceptual inspiration for the SART Scientific Anti-Slop Writing Pass. Rules are adapted for scientific writing and not copied as-is. |
| Zotero / Better BibTeX / CSL JSON workflows | Reference manager export patterns and stable citekey workflows | Supported through BibTeX and CSL JSON ingestion scripts. |
| ALCE | Citation correctness and citation completeness as separate evaluation dimensions | Informs Claim Provenance v3 operational coverage metrics; benchmark code is not vendored. |
| SciFact | Scientific claim verification using support/refute labels and evidence rationales | Informs relation-aware, exact-rationale claim adjudication; dataset/code is not vendored. |
| W3C PROV-O | Entity/activity/agent provenance model | Informs source, evidence, hash, and audit lineage; SART does not claim PROV-O conformance. |
| CiTO | Factual and rhetorical characterization of citations | Informs explicit CitationAct and citation-role fields; SART uses a smaller local vocabulary and does not claim ontology conformance. |

## License and Use Boundaries

License labels and source links in this section were rechecked against the referenced public repositories on 2026-07-17. Recheck them before a later release because upstream licenses and service terms can change.

- `duvuvan/SART-Research-Skills` is treated as a public architecture reference for the SART suite direction. This Codex skill does not vendor the suite contents.
- `academic-research-skills-codex` is licensed under CC BY-NC 4.0. SART Research Graph Workflow treats it as an inspiration source only and does not redistribute its workflow content.
- `docling-project/docling` is MIT-licensed. This skill does not bundle Docling; it provides an optional adapter that imports Docling only when installed by the user.
- Research that materially uses Docling should also follow Docling's current citation guidance for the software or technical report.
- `nexu-io/html-anything` is Apache-2.0 licensed. This skill uses it as conceptual inspiration for HTML export design and does not vendor the upstream Next.js application.
- `obsidian-reference-map` is GPL-3.0. This skill does not copy its code or implementation.
- `infranodus-obsidian-plugin` is AGPL-3.0. This skill does not copy its code or implementation.
- `hardikpandya/stop-slop` is MIT-licensed. This skill uses the anti-slop concept as inspiration and adapts it conservatively for scientific writing.
- OpenAlex and Semantic Scholar enrichment depend on their public APIs, availability, rate limits, data quality, and terms of use.

## Claims Made by This Skill

The claims in `README.md`, `SKILL.md`, and reference files are workflow-design claims, not empirical scientific claims.

### Supported workflow claims

| Claim | Basis |
|---|---|
| Claim-source crosswalks improve auditability | Based on the explicit table structure mapping claims to source type, citation/key, source title/local file, location, evidence, and caveat. |
| Graphs should be a control layer, not decoration | Based on the workflow design: graph edges require provenance and are generated after crosswalk verification. |
| Metadata enrichment cannot replace evidence verification | Based on evidence hierarchy: citation counts, abstracts, and API metadata do not provide source-location support for manuscript claims. |
| Docling is useful as optional ingestion | Based on Docling's documented support for multiple input/output document formats and unified `DoclingDocument` representation. |
| Cytoscape JSON is useful for future interactive visualization | Based on Cytoscape.js using JSON elements for graph visualization and analysis. |
| Anti-slop polishing improves final prose only after evidence verification | Based on workflow order: style cleanup happens after crosswalk and graph verification, and must preserve caveats and citation support. |

### Claims intentionally avoided

This skill must not claim that:

- citation count proves scientific correctness.
- OpenAlex or Semantic Scholar metadata is always complete or accurate.
- Docling conversion preserves every table, formula, figure caption, or page layout perfectly.
- automated extraction can replace expert review.
- a graph node or edge is evidence unless it has source-location provenance.
- style polishing can remove uncertainty language or caveats required by the evidence.

## Professional Positioning

SART Research Graph Workflow is positioned as:

```text
An evidence-governed research workflow for turning literature, laboratory data, standards, and manuscript claims into auditable argument graphs and reviewer-ready scientific writing.
```

It is not positioned as:

- a generic AI writing bot.
- a substitute for peer review.
- a substitute for laboratory quality systems.
- an automated scientific truth engine.

## Source Links

- Academic Research Skills for Codex: https://github.com/Imbad0202/academic-research-skills-codex
- Academic Research Skills: https://github.com/Imbad0202/academic-research-skills
- SART Research Skills: https://github.com/duvuvan/SART-Research-Skills
- Docling: https://github.com/docling-project/docling
- Docling supported formats: https://docling-project.github.io/docling/usage/supported_formats/
- HTML Anything: https://github.com/nexu-io/html-anything
- OpenAlex Works API: https://docs.openalex.org/api-entities/works
- Semantic Scholar Academic Graph API: https://www.semanticscholar.org/product/api
- Cytoscape.js: https://js.cytoscape.org/
- Obsidian Reference Map: https://github.com/anoopkcn/obsidian-reference-map
- InfraNodus Obsidian Plugin: https://github.com/noduslabs/infranodus-obsidian-plugin
- Zotero data formats: https://www.zotero.org/support/dev/data_formats
- Better BibTeX exporting: https://retorque.re/zotero-better-bibtex/exporting/
- Stop Slop: https://github.com/hardikpandya/stop-slop
- ALCE: https://aclanthology.org/2023.emnlp-main.398/
- SciFact: https://aclanthology.org/2020.emnlp-main.609/
- W3C PROV-O: https://www.w3.org/TR/prov-o/
- CiTO: https://sparontologies.github.io/cito/current/cito.html
