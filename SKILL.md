---
name: sart-research-graph-workflow
description: Build reusable SART-branded academic research workflows and per-study project packages that convert research questions, raw/scraped data, project references, templates, source evidence, analysis code, manuscript claims, abstracts, graphical abstracts, citation crosswalks, reviewer concerns, research-pipeline state, and visual communication needs into evidence-grounded argument graphs, Obsidian-style notes, Mermaid/Cytoscape exports, writing-ready claim-evidence maps, review-response plans, final integrity checks, process records, and supplementary/submission packages. Use when starting a new research project, planning literature reviews, auditing citations, mapping scientific arguments, preparing abstracts, graphical abstracts, Related Work or Discussion sections, responding to reviewers, coordinating research-to-publication workflows, recording AI analysis memos, managing venue templates, or turning PDFs/BibTeX/Zotero exports/citation_crosswalk_*.md files into a defensible manuscript workflow.
---

# SART Research Graph Workflow

Current package version: read `VERSION`. For changes and release notes, read `CHANGELOG.md`.

## Purpose

Use this skill to run the SART research workflow: move from research question to evidence library, claim extraction, crosswalk verification, argument graph, visualization export, manuscript writing, review response, and final integrity checks.

In this public release, `SART` is used as a project/workflow name and may be read as `Structured Argument Research Toolkit`. The maintainer profile is intentionally generalized for public sharing. See `references/author-profile.md` when the user's task needs professional positioning or biography.

This Codex skill is a clean-room, Codex-native evidence graph and research suite informed by public research-workflow patterns and implemented with SART-owned scripts. It provides documented capability-group coverage, not blanket behavioral or assurance parity with another repository. Use `references/capability-claims-audit.md` before making comparative claims.

This skill pairs with:

- `research-claim-crosswalk` for claim-source verification before prose edits.
- `research-paper-writing` for reviewer-friendly manuscript sections after the graph is evidence-locked.

An external `academic-research-suite` may be coordinated when installed, but it is not bundled or required.

## Core Rule

Do not treat graph visualization as decoration. Build the graph as a scientific control layer:

1. No important claim without a source location.
2. No citation without an evidence role.
3. No mechanism without a caveat unless directly tested.
4. No paragraph without an argument role.
5. No graph edge without provenance.
6. No external citation is complete until the citation marker, claim, exact evidence span, locator, and source version are connected.

## Workflow

Read `references/workflow-terminology.md` before reporting status. Workflow items below are instruction steps W0-W10, not pipeline stage numbers. Pipeline stages are S0-S10, quality gates are G0-G7, and project directories are D00-D13. `13_Project_References` is directory D13, not Stage 13.

Before any research-specific work, create or select a project/pipeline package. Use `references/project-pipeline-package.md`. For a new study, run:

```bash
python "<skill>/scripts/init_sart_project.py" --project-root "<workspace>/<study-folder>" --title "<study title>" --version "v0.1" --skill-version "<current VERSION>"
```

Do not store raw data, scraping outputs, code, AI memos, or reviewer-facing artifacts only in chat. Put them in the project package.

0. **Mode, decision style, and continuity check**
   - Treat the package as the backward-compatible SART Research Suite described in `suite/README.md`.
   - Route substantial requests with `scripts/suite_router.py` to `sart-deep-research`, `sart-research-graph`, `sart-paper-writing`, `sart-paper-reviewer`, or `sart-integrity`; retain the top-level skill as orchestrator.
   - Save the generated handoff under `08_ProcessRecord/handoffs/` and read the selected component contract under `suite/<component>/SKILL.md`.
   - Choose the operating mode from `references/research-operating-model.md`: `intake`, `literature-review`, `claim-audit`, `graph-build`, `writing-handoff`, `review-response`, `final-integrity`, or `graphical-abstract`.
   - Choose the decision style from `references/decision-dialogue-module.md`: `guided`, `delegated`, `hybrid`, or `audit-only`.
   - If the user has not chosen a style, default to `hybrid`: ask for strategic decisions, self-select operational details, and record assumptions.
   - If the user delegates the full pipeline, select a conservative preset from `references/decision-dialogue-module.md`, create/update `08_ProcessRecord/decision_profile.md`, and proceed while recording assumptions.
   - If the project will continue across sessions, create or update the SART Material Passport from `references/material-passport.md`.
   - Record the active skill version from `VERSION` in the passport or run notes.
   - Record important AI recommendations with `scripts/record_ai_recommendation.py` or in `09_Analysis_Memo/ai_recommendation_log.md`.

At every major gate, challenge unclear scope before proceeding. Ask concise questions such as source depth (`<30`, `<50`, `<80`, `<100`, `>100`), commodity/product count (`1-2`, `3-5`, `6-10`, `>10`), evidence threshold, graph scope, and autonomy level. If the user says to proceed, use the closest delegated preset and record it.

1. **Intake**
   - Define research question, scope, inclusion/exclusion criteria, target section, and expected argument.
   - If the task is broad literature planning, use `references/deep-research-module.md`; optionally coordinate with an external academic research suite only when it is installed and explicitly selected.
   - Save or ask for an intake file when the project will continue across sessions.
   - Do not leave intake until `G0` in `references/research-operating-model.md` is satisfied or gaps are explicit.
   - Select the deep-research mode from `references/deep-research-module.md`: `full`, `quick`, `review`, `lit-review`, `three-way-scan`, `fact-check`, `socratic`, or `systematic-review`.

2. **Source ingestion**
   - Gather `.bib`, CSL JSON/Zotero exports, PDF notes, manuscript drafts, and existing `citation_crosswalk_*.md`.
   - Ingest bibliography metadata into Paper nodes with `scripts/ingest_bibtex.py` or `scripts/ingest_csl_json.py`.
   - Optionally enrich Paper nodes through OpenAlex or Semantic Scholar with `scripts/enrich_scholarly_metadata.py`.
   - For PDFs, DOCX, PPTX, XLSX, HTML, LaTeX, Markdown, images, or mixed document folders, use the optional Docling adapter in `references/docling-ingestion.md`.
   - Record raw, scraped, processed, or external data acquisition with `scripts/record_data_acquisition.py`.
   - Prefer local, project-owned sources over web-only recall.
   - For unknown or current bibliographic metadata, verify through primary metadata services when needed.
   - For systematic reviews, use `references/systematic-review-meta-analysis.md`, preserve raw exports, and populate the project screening, risk-of-bias, and effect-size CSVs.
   - Run `scripts/deep_research_engine.py validate-protocol` before treating screening outputs as complete. Preserve deduplication audits, contradiction inventories, and literature-monitor deltas.
   - Run `scripts/systematic_review.py` only after effect definitions and pooling assumptions are recorded.
   - For effect-size derivation, RoB 2/ROBINS-I validation, GRADE, sensitivity analysis, or publication-bias signals, load `references/deep-research-v2.md` and use `scripts/deep_research_v2.py`. Treat expert judgments and model choice as accountable inputs.

3. **Claim extraction**
   - Extract claims into the taxonomy in `references/claim-taxonomy.md`.
   - Assign stable claim IDs such as `C-001`, `C-002`, etc.
   - Separate study-result claims from literature/background claims.
   - Use `scripts/claim_integrity_v2.py decompose` to create candidate atomic subclaims; require human review before accepting the split.
   - For normalized Markdown drafts or notes, generate a candidate crosswalk scaffold:

```bash
python "<skill>/scripts/extract_claims_from_markdown.py" --input "<project>/normalized/markdown" --out "<project>/crosswalks/citation_crosswalk_extracted.md"
```

4. **Crosswalk verification**
   - Use `research-claim-crosswalk` before revising manuscript prose.
   - Create or update `citation_crosswalk_<section_slug>.md`.
   - Mark each major claim as supported, cautiously supported, unsupported, contradictory, or needs evidence.
   - Treat this as the mandatory pre-writing integrity gate.
   - Run `scripts/verify_citations.py` for identifier existence and `scripts/audit_claim_faithfulness.py` for local full-text locator support. Do not merge these verdicts.
   - For major manuscript claims, run Claim Integrity v2 in two passes: resolve locators and excerpt hashes; review/approve candidate subclaims; then run with `--require-semantic` using judgments tied to the same `locator_excerpt_sha256`. Validate exact evidence spans, negative constraints, and candidate uncited assertions. A missing, stale, or invalid semantic judgment is not verification.
   - When one claim uses multiple sources or counter-evidence, declare `evidence_links` with a unique `evidence_link_id`, citation role, and intended relation for each source.

5. **Graph build**
   - Use `references/graph-schema.md` for node and edge types.
   - For MVP graph generation from crosswalk files, run:

```bash
python "<skill>/scripts/build_research_graph.py" --crosswalk-dir "<project>/05_Integrity/crosswalks" --out "<project>/05_Integrity/graph/research_graph.json"
```

   - Run provenance validation before any writing handoff:

```bash
python "<skill>/scripts/validate_graph_provenance.py" --graph "<project>/05_Integrity/graph/research_graph.json" --out "<project>/05_Integrity/reports/graph_provenance_report.json"
```
   - Store the machine-readable report under `05_Integrity/reports/` and advance the mandatory graph gate only through `scripts/pipeline_gate.py` with recorded approval.
   - For a manuscript, prefer Claim Provenance v3 over a crosswalk-only graph. Scan the manuscript, build the v3 bundle from the semantic audit, and export `claim_provenance_graph.json`. The v3 graph is the canonical statement-to-source view; the crosswalk graph remains useful for early planning.

6. **Visualization export**
   - Export Mermaid for quick Markdown review:

```bash
python "<skill>/scripts/export_mermaid.py" --graph "<project>/05_Integrity/graph/research_graph.json" --out "<project>/05_Integrity/graph/argument_graph.mmd"
```

   - Export Obsidian-style notes:

```bash
python "<skill>/scripts/export_obsidian.py" --graph "<project>/05_Integrity/graph/research_graph.json" --out-dir "<project>/05_Integrity/graph/obsidian"
```

   - Export Cytoscape.js elements for interactive visualization:

```bash
python "<skill>/scripts/export_cytoscape.py" --graph "<project>/05_Integrity/graph/research_graph.json" --out "<project>/05_Integrity/graph/cytoscape.json"
```

   - Export browser-viewable HTML when the user wants immediate visual inspection:

```bash
python "<skill>/scripts/export_cytoscape_html.py" --cytoscape "<project>/05_Integrity/graph/cytoscape.json" --out "<project>/05_Integrity/graph/research_graph.html"
python "<skill>/scripts/export_obsidian_html.py" --notes-dir "<project>/05_Integrity/graph/obsidian" --out "<project>/05_Integrity/graph/obsidian_notes.html"
python "<skill>/scripts/export_research_html_bundle.py" --project "<project>" --out "<project>/05_Integrity/graph/research_html/index.html"
```

7. **Writing integration**
   - Use `references/paper-writing-module.md` and optionally `research-paper-writing` only after supported claims and caveats are visible.
   - Draft from the graph and crosswalk, not from memory.
   - Keep the output contract: section outline, revised paragraphs, claim-evidence map, reviewer-risk notes.
   - For reviewer comments or revision tasks, enter `review-response` mode, use `references/reviewer-module.md`, and map each requested change back to affected claim IDs before rewriting.
   - Select one of the eleven modes in `references/paper-writing-module.md`. Keep generator and evaluator passes separate.
   - For `format-convert` to LaTeX, load `references/latex-formatting.md`; choose a profile, preserve the official template source, compile when a TeX engine exists, inspect the PDF, and retain the build report.
   - Prepare independent reviewer roles with `scripts/reviewer_engine.py`; use its re-review and calibration commands when applicable.
   - For Reviewer v2, select a dynamic panel, enable strict project scope, preserve reviewer intensity until verified evidence supports concession, and use the canonical blind cross-model envelope for optional independent checkpoints. Load `references/reviewer-v2.md`.
   - For full/methodology review, require a valid sprint contract and paper-blind precommitment before paper-visible review. Run deterministic synthesis and score-trajectory checks before editorial disposition.

8. **Scientific anti-slop pass**
   - After drafting, use `references/scientific-anti-slop-writing.md` to remove AI-like prose patterns.
   - Preserve citations, caveats, technical terms, uncertainty language, and claim-evidence alignment.
   - Produce a separate revised draft and Markdown comparison/audit; do not overwrite the original.
   - Require user review and explicit approval before applying the proposed revision to the source manuscript.
   - Run a final crosswalk safety check if prose changed claim strength.

9. **Integrity pipeline and graphical abstract**
   - For full research-to-publication orchestration, follow `references/integrity-pipeline-module.md`.
   - For visual communication, use `references/graphical-abstract-module.md`.
   - Use `references/experiment-and-figure-integrity.md` for experiment declarations, reproducibility locks, and figure/table lineage.
   - Use `references/cross-model-verification.md` only with explicit consent; cross-model output is advisory and never replaces deterministic gates.
   - If project data files exist, run `scripts/audit_data_integrity.py`; final integrity will require its passing report.
   - Use `scripts/vision_figure_audit.py` only as an optional semantic layer after deterministic figure/table lineage checks.
   - Advance stages with `scripts/pipeline_gate.py`. Graph and final-integrity approvals are mandatory.
   - When a populated claim inventory and manuscript draft both exist, final integrity requires a gate-ready Claim Provenance v3 bundle with complete end-to-end traceability.
   - Generate a browser-viewable graphical abstract draft when graph data exists:

```bash
python "<skill>/scripts/export_graphical_abstract.py" --graph "<project>/05_Integrity/graph/research_graph.json" --out-html "<project>/11_Abstract_GraphicalAbstract/graphical_abstract/graphical_abstract.html" --out-svg "<project>/11_Abstract_GraphicalAbstract/graphical_abstract/graphical_abstract.svg"
```

10. **Version and update log**
   - When the skill itself changes, update `VERSION` and `CHANGELOG.md`.
   - For public releases, follow `references/versioning-and-update-log.md` and `GITHUB_READINESS.md`.

## Reference Files

Load only the needed reference:

- Public maintainer profile and professional positioning: `references/author-profile.md`
- Provenance, attribution, and external inspiration boundaries: `references/provenance-and-attribution.md`
- Upstream repository comparison and clean-room synthesis plan: `references/upstream-repo-synthesis.md`
- Comparative claim corrections and prohibited overclaims: `references/capability-claims-audit.md`
- Canonical stage, gate, workflow-step, and directory terminology: `references/workflow-terminology.md`
- Capability mapping and explicit boundaries: `references/individual-skill-equivalents.md`
- Decision dialogue, user steering, and delegated pipeline presets: `references/decision-dialogue-module.md`
- Consolidated research operating model and stage gates: `references/research-operating-model.md`
- Deep research operating module: `references/deep-research-module.md`
- Deep Research v2 calculations, RoB 2/ROBINS-I, GRADE, sensitivity, and publication-bias boundaries: `references/deep-research-v2.md`
- Systematic review, PRISMA, risk-of-bias, and meta-analysis: `references/systematic-review-meta-analysis.md`
- Paper writing operating module: `references/paper-writing-module.md`
- LaTeX formatting, profile, build, and inspection workflow: `references/latex-formatting.md`
- Reviewer operating module: `references/reviewer-module.md`
- Reviewer v2 dynamic panel, scope enforcement, concession, and cross-model handoff: `references/reviewer-v2.md`
- Integrity pipeline operating module: `references/integrity-pipeline-module.md`
- Citation existence and claim-faithfulness: `references/citation-integrity-module.md`
- Claim Integrity v2 semantic locator audit, subclaims, constraints, uncited assertions, and calibration: `references/claim-integrity-v2.md`
- Claim Provenance v3 manuscript-to-source ledger, metrics, graph, and gate: `references/claim-provenance-v3.md`
- Claim/evidence graph capability assessment and remaining limits: `references/claim-evidence-graph-capability-audit.md`
- Experiment/reproducibility and figure/table fidelity: `references/experiment-and-figure-integrity.md`
- Cross-model verification and privacy boundary: `references/cross-model-verification.md`
- Graphical abstract module: `references/graphical-abstract-module.md`
- Project/pipeline package contract: `references/project-pipeline-package.md`
- Cross-session continuity record: `references/material-passport.md`
- Versioning and update-log procedure: `references/versioning-and-update-log.md`
- Public maturity and validation boundaries: `VALIDATION.md`
- Public release checklist: `GITHUB_READINESS.md`
- Codex app installation and end-to-end runbook: `references/codex-app-usage-guide.md`
- Workflow details: `references/sart-research-graph-workflow.md`
- Scientific anti-slop writing pass: `references/scientific-anti-slop-writing.md`
- Claim categories and statuses: `references/claim-taxonomy.md`
- Graph data model: `references/graph-schema.md`
- Citation and provenance rules: `references/citation-provenance-rules.md`
- Docling-based document normalization: `references/docling-ingestion.md`
- HTML export patterns inspired by `nexu-io/html-anything`: `references/html-anything-export-patterns.md`
- Obsidian export conventions: `references/obsidian-export-format.md`
- Suite component contracts and router overview: `suite/README.md`
- Shared router registry, schemas, and templates: `shared/`

## Script Use

Use scripts when the user asks to generate artifacts or when enough local crosswalk data exists:

- `scripts/init_sart_project.py`: initialize the required per-study SART project package with data, process, memo, integrity, review, final, and supplementary folders.
- `scripts/create_decision_profile.py`: create/update the workflow decision profile, including decision style, delegated preset, source-depth target, commodity count, outputs, open questions, and approval status.
- `scripts/record_ai_recommendation.py`: append an AI recommendation record and create a dated analysis memo with evidence, assumptions, uncertainty, risks, alternatives, and user decision status.
- `scripts/record_data_acquisition.py`: record raw/scraped/processed/external data provenance, optionally copy a local file, optionally retrieve a URL, and update scraping/retrieval logs.
- `scripts/build_research_graph.py`: parse `citation_crosswalk_*.md` into graph JSON.
- `scripts/docling_ingest.py`: optionally convert source documents into Markdown, Docling JSON, and an ingestion manifest.
- `scripts/ingest_bibtex.py`: convert `.bib` references into graph Paper nodes.
- `scripts/ingest_csl_json.py`: convert CSL JSON/Zotero exports into graph Paper nodes.
- `scripts/extract_claims_from_markdown.py`: extract candidate claims from normalized Markdown into a crosswalk scaffold for human verification.
- `scripts/enrich_scholarly_metadata.py`: optionally enrich Paper nodes with OpenAlex/Semantic Scholar metadata and citation/reference stubs.
- `scripts/export_mermaid.py`: convert graph JSON to Mermaid.
- `scripts/export_cytoscape.py`: convert graph JSON to Cytoscape.js element JSON.
- `scripts/export_cytoscape_html.py`: convert Cytoscape JSON to browser-viewable interactive HTML with node-type filters, label toggle, search, neighborhood focus, provenance sidebar, layout switching, and PNG export.
- `scripts/export_obsidian.py`: export graph nodes as Markdown notes with backlinks.
- `scripts/export_obsidian_html.py`: build a browser-viewable HTML index for exported Obsidian-style notes.
- `scripts/export_research_html_bundle.py`: build a reader-ready project HTML dashboard inspired by HTML Anything export principles.
- `scripts/export_graphical_abstract.py`: create browser-viewable HTML and SVG graphical abstract drafts from `research_graph.json`.
- `scripts/validate_graph_provenance.py`: check missing source locations, unsupported claims, and weak graph edges.
- `scripts/systematic_review.py`: produce PRISMA accounting, risk-of-bias summaries, and basic meta-analysis outputs.
- `scripts/deep_research_v2.py`: derive supported parallel-group effect sizes, validate RoB 2/ROBINS-I and GRADE inputs, and produce sensitivity/publication-bias diagnostics with explicit boundaries.
- `scripts/deep_research_engine.py`: validate review protocols/search/screening, deduplicate records with audit, inventory contradictions, and monitor literature changes.
- `scripts/verify_citations.py`: verify DOI/arXiv existence through four indexes with caching.
- `scripts/audit_claim_faithfulness.py`: audit source locators and local textual support.
- `scripts/claim_integrity_v2.py`: generate candidate subclaims, validate locator-bound semantic judgments, check negative constraints, detect candidate uncited assertions, and calibrate against a versioned gold set.
- `scripts/claim_provenance_v3.py`: scan manuscript statements and build the canonical statement-to-claim-to-evidence-to-source ledger and graph with citation-placement and traceability metrics.
- `scripts/pipeline_gate.py`: enforce pipeline transitions and mandatory approvals.
- `scripts/experiment_reproducibility.py`: create/verify experiment provenance locks.
- `scripts/verify_figure_table_fidelity.py`: verify artifact lineage and claim links.
- `scripts/reviewer_engine.py`: prepare reviewer roles and sprint contracts, synthesize reports, verify re-review, calculate calibration metrics, and track score trajectories.
- `scripts/review_scope_guard.py`: enforce project-scoped reviewer script outputs; it is not a global Codex write hook.
- `scripts/cross_model_handoff.py`: create, validate, and route canonical blind cross-model checkpoint envelopes.
- `scripts/cross_model_verify.py`: optional consent-gated independent model audit.
- `scripts/suite_router.py`: route requests and create structured module handoffs.
- `scripts/format_manuscript.py`: produce Markdown, native/Pandoc LaTeX, native TeX-compiled PDF, or optional Pandoc DOCX/PDF with run logs.
- `scripts/latex_render.py`: native Markdown-to-LaTeX renderer with metadata, citations, math, lists, code, and tables.
- `scripts/compile_latex.py`: compile and validate LaTeX with TeX/bibliography engines and machine-readable findings.
- `scripts/generate_disclosure.py`: generate venue-linked disclosure drafts from actual use records.
- `scripts/audit_data_integrity.py`: audit CSV/data-manifest structure, hashes, duplicates, missingness, and numeric validity.
- `scripts/run_reviewer_team.py`: optional consent-gated independent reviewer runtime and editor synthesis.
- `scripts/vision_figure_audit.py`: optional consent-gated semantic figure inspection.
- `scripts/validate_public_package.py`: audit a shareable repository copy for required release files, version drift, broken local Markdown links, and personal Windows paths.

## Output Contract

When applying this workflow, return:

1. Current workflow stage.
2. Current skill version when relevant.
3. Files read or generated.
4. Claim/evidence gaps that block writing.
5. Graph/export artifacts generated.
6. Material Passport and project package updates.
7. AI analysis memo or recommendation log updates when recommendations were made.
8. Recommended next action: verify sources, revise crosswalk, inspect graph, draft prose, respond to reviewers, create graphical abstract, or run final integrity.

## Attribution Rule

When describing this skill publicly or in project documentation, state that SART Research Graph Workflow is an original Codex skill implementation that uses clean-room scripts and learns from public research-tool patterns. Do not imply endorsement by, or code reuse from, external repositories unless such reuse is explicitly present in the local files.
