# Changelog

All notable changes to SART Research Graph Workflow are documented here.

This project uses semantic versioning for the Codex skill package:

- `MAJOR`: workflow contract or graph schema changes that require migration.
- `MINOR`: new workflow capabilities, scripts, references, or output artifacts.
- `PATCH`: documentation, compatibility, or bug-fix updates that preserve the workflow contract.

## [2.7.0] - 2026-06-18

### Added

- `deep_research_engine.py` with protocol/search/screening validation, count reconciliation, DOI/title deduplication audit, claim-level contradiction inventory, and literature graph monitoring.
- Required systematic-review protocol sections, search log, row-level screening controls, exclusion-reason checks, and conditional research-stage protocol gate.
- Reviewer sprint-contract engine with weighted 100-point rubric, explicit failure conditions, and paper-blind precommitment requirement.
- Deterministic editorial synthesis preserving dissent, panel completeness, severity findings, triggered failure conditions, and decision mapping.
- Reviewer score-trajectory engine with regression detection across revision rounds.
- Extended calibration metrics: specificity, balanced accuracy, F1, MCC, and AUC in addition to precision/recall/FNR/FPR.
- Re-review hardening: `resolved` requires both changed location and verification evidence.
- Two-phase external reviewer runtime: paper-blind precommitment followed by paper-visible review and editor synthesis.
- Three new JSON Schemas, reviewer failure-condition template, expanded project scaffold, and synthetic deep-research/reviewer integration example.
- Eleven Deep Research/Reviewer tests, bringing the suite to 41 tests.

### Changed

- Review-stage pipeline gate now requires a valid sprint contract and complete editorial synthesis.
- Systematic-review projects with screening rows now require a passing protocol audit before the research stage can pass.

## [2.6.0] - 2026-06-18

### Added

- Native Markdown-to-LaTeX renderer supporting frontmatter metadata, headings, paragraphs, emphasis, inline code, links, citekeys, lists, quotations, fenced code, display mathematics, and pipe tables.
- Six versioned LaTeX profiles: `article`, `apa7`, `ieee`, `elsevier`, `acm`, and `achemso`.
- `compile_latex.py` with automatic Tectonic/XeLaTeX/LuaLaTeX/pdfLaTeX selection, biber/BibTeX orchestration, repeated TeX passes, PDF production, and machine-readable log findings.
- LaTeX build JSON Schema and `references/latex-formatting.md` runbook.
- Project scaffold folders and profile record for venue LaTeX templates and final build artifacts.
- Conditional final-integrity gate requiring a successful LaTeX build report when final `.tex` files exist.
- Ten LaTeX renderer/build regression tests, bringing the suite to 30 tests.

### Changed

- `format_manuscript.py` now supports native or Pandoc LaTeX backends, document profiles, metadata, bibliography engines/styles, direct PDF compilation, and standalone build reports.
- LaTeX is now a first-class formatting path and no longer only a minimal no-Pandoc fallback.

### Compatibility

- Existing v2.5.1 commands remain valid. The default article renderer is backward compatible; new profile and compile options are additive.

## [2.5.1] - 2026-06-18

### Added

- Backward-compatible suite layer with explicit router, deep-research, graph, paper-writing, paper-reviewer, and integrity contracts under `suite/`.
- `shared/` router registry, versioned JSON Schemas, and disclosure template.
- `suite_router.py` for deterministic request routing and structured handoff manifests.
- `format_manuscript.py` for Markdown/LaTeX conversion and optional Pandoc DOCX/PDF output with run logs.
- `generate_disclosure.py` for venue-policy-linked disclosure drafts from actual use records.
- `audit_data_integrity.py` for CSV hashes, missingness, duplicate keys/rows, numeric validity, and manifest batches.
- `run_reviewer_team.py` for consent-gated independent reviewer calls and editor synthesis.
- `vision_figure_audit.py` for consent-gated semantic figure inspection by a vision-capable compatible model.
- Conditional final-integrity gates for project data, declared experiments, and declared figures/tables.
- Twenty unit tests covering v2.5 and v2.5.1 engines and shared JSON assets.

### Changed

- New projects now include handoff storage, data-integrity manifest, and disclosure record.
- The top-level skill remains the compatible invocation surface; suite contracts are internal modules and may also be packaged separately later.

## [2.5.0] - 2026-06-18

### Added

- Eight deep-research modes and a systematic-review contract with protocol, screening, PRISMA accounting, risk-of-bias, synthesis, and meta-analysis artifacts.
- Eleven academic-paper modes with generator/evaluator separation and non-destructive revision approval.
- Seven-role reviewer manifest, re-review verification, and reviewer calibration metrics.
- Executable research pipeline state machine with mandatory graph and final-integrity approvals.
- Four-index citation existence verification with SQLite caching and strict/advisory operation.
- Local locator and lexical claim-faithfulness audit engine.
- Experiment provenance and SHA-256 reproducibility locks with drift verification.
- Figure/table lineage and claim-link fidelity gate.
- Consent-gated OpenAI-compatible cross-model verification adapter.
- Fourteen unit tests and GitHub Actions CI across Python 3.10-3.12.

### Changed

- Expanded every new project with systematic-review CSVs, experiment and figure manifests, integrity locks, reviewer calibration data, and pipeline state.
- Replaced documentation-only parity claims with executable gates and explicit limitations.

### Compatibility

- Graph schema remains `sart-research-graph-v1`; existing v2.4 projects can adopt the new artifacts without graph migration.

## [2.4.0] - 2026-06-16

### Added

- Added `references/decision-dialogue-module.md` for guided, delegated, hybrid, and audit-only decision styles.
- Added gate-level decision prompts for source depth, commodity/product count, evidence thresholds, graph scope, writing posture, review mode, and final package type.
- Added delegated pipeline presets: `proposal-fast`, `proposal-standard`, `manuscript-standard`, `systematic-map`, and `validation-study`.
- Added `scripts/create_decision_profile.py` to create/update `08_ProcessRecord/decision_profile.md` and append decision-log records.

### Changed

- SART workflows now require an explicit decision style or a recorded default before crossing major gates.

## [2.3.0] - 2026-06-16

### Added

- Added `scripts/record_ai_recommendation.py` to append AI recommendation records and create dated analysis memos under `09_Analysis_Memo/`.
- Added `scripts/record_data_acquisition.py` to record raw, scraped, processed, or external data provenance, optionally copy local files, optionally retrieve URLs, and append scraping/retrieval logs.

### Changed

- Strengthened reviewer-traceability practice by making AI recommendation logging and data acquisition logging executable steps rather than documentation-only requirements.

## [2.2.0] - 2026-06-16

### Added

- Added `11_Abstract_GraphicalAbstract/` for abstract variants, graphical abstract drafts, visual assets, and visual provenance.
- Added `12_Templates/` for journal/conference/cover-letter/response/graphical-abstract templates and template inventory.
- Added `13_Project_References/` for project-specific bibliographies, PDFs, reading notes, standards, regulations, exports, reference inventory, and citation style notes.

### Changed

- Updated the project package scaffold and package contract so every new study separates abstracts, templates, and project references from draft, supplementary, and research-stage folders.

## [2.1.0] - 2026-06-16

### Added

- Added mandatory project/pipeline package contract for every new research study.
- Added `references/project-pipeline-package.md` defining the reviewer-ready folder structure from `00_Submission_Package_[version]` through `10_Supplementary`.
- Added `scripts/init_sart_project.py` to initialize a full SART project package with data provenance logs, scraping logs, process records, AI recommendation memo templates, Material Passport, integrity folders, review folders, and submission package scaffold.

### Changed

- New research workflows must start by creating or selecting a project package before ingestion, claim audit, graph build, writing, or review work.
- AI recommendations must be recorded in `09_Analysis_Memo/ai_recommendation_log.md` or a dated analysis memo with evidence, assumptions, uncertainty, risks, alternatives, and user decision.

## [2.0.0] - 2026-06-16

### Added

- Added deep research module with exploratory research, Socratic intake, literature review, PRISMA-lite screening, fact-checking, and source quality triage.
- Added paper writing module with section drafting contracts, graph-gated writing handoff, revision discipline, and style calibration lite.
- Added reviewer module with evidence, method, domain, skeptical, and editor lenses plus reviewer issue mapping and re-review workflow.
- Added integrity pipeline module with a complete SART v2.0 research-to-publication stage model and mandatory pre-writing/final checks.
- Added graphical abstract module for evidence-safe visual communication.
- Added `scripts/export_graphical_abstract.py` to generate browser-viewable HTML and SVG graphical abstract drafts from `research_graph.json`.
- Added `scripts/extract_claims_from_markdown.py` to generate candidate claim/crosswalk scaffolds from normalized Markdown.

### Changed

- Promoted SART from a capability-equivalent control plane to a full Codex-native research suite workflow.
- Expanded the workflow contract to cover deep research, writing, reviewer response, integrity orchestration, visual communication, and final release readiness.

### Notes

- v2.0.0 provides feature-parity coverage at the Codex workflow level for the main individual skills in the reviewed upstream repositories.
- Deterministic implementation is strongest in graph, provenance, ingestion, HTML export, and graphical abstract generation. Some advanced upstream behaviors remain workflow-governed rather than separate agent-team implementations.

## [1.2.0] - 2026-06-16

### Added

- Added `references/individual-skill-equivalents.md` to map the individual skills/components from `duvuvan/SART-Research-Skills` and `Imbad0202/academic-research-skills` to SART Codex-native modes and artifacts.
- Added README sections for professional suite positioning, capability coverage, individual skill equivalents, architecture/modes, and public-safe differentiation from upstream repositories.

### Changed

- Repositioned SART Research Graph Workflow from a graph-focused skill to a consolidated Codex-native research operating workflow.
- Updated public documentation to make clear that SART v1.2.0 provides equivalent or upgraded coverage for literature review, paper writing handoff, peer-review response, pipeline integrity, graph visualization, provenance validation, and versioned release practice.

### Notes

- This release still does not vendor upstream ARS/SART suite content.
- The integration model is capability-equivalence through local modes, gates, references, and deterministic scripts.

## [1.1.0] - 2026-06-16

### Added

- Added `VERSION` as the canonical package version file.
- Added this `CHANGELOG.md` as the release/update log for GitHub and local skill maintenance.
- Added `references/upstream-repo-synthesis.md` comparing `duvuvan/SART-Research-Skills`, `Imbad0202/academic-research-skills`, and the Codex-native SART graph workflow.
- Added `references/research-operating-model.md` for consolidated SART modes, stage gates, and output discipline.
- Added `references/material-passport.md` as a lightweight Codex-native continuity record for long-running research projects.
- Added `references/versioning-and-update-log.md` with release rules, update procedure, and required maintenance checks.

### Changed

- Updated `SKILL.md` to position this skill as the Codex-native evidence graph and research operating layer synthesized from the SART suite design and Academic Research Skills workflow patterns.
- Added gate-aware operation for intake, source ingestion, claim extraction, crosswalk verification, graph provenance validation, writing handoff, review response, anti-slop comparison, and final release readiness.
- Extended the output contract to include version/log awareness and Material Passport updates for continuing projects.

### Notes

- This release does not vendor or redistribute upstream `academic-research-skills` content.
- Upstream ideas are adapted as clean-room workflow patterns into Codex-native instructions and local scripts.
- Existing graph JSON schema remains compatible with v1.0.x artifacts.

## [1.0.0] - 2026-06-10

### Added

- Initial Codex-native SART Research Graph Workflow skill.
- Claim taxonomy, graph schema, provenance rules, Docling ingestion notes, Obsidian export format, and HTML export guidance.
- Scripts for BibTeX/CSL ingestion, OpenAlex/Semantic Scholar enrichment, research graph build, Mermaid export, Cytoscape JSON/HTML export, Obsidian Markdown/HTML export, project HTML bundle export, and provenance validation.
- Scientific anti-slop writing pass with separate draft and comparison/audit requirement.
- Public-safe maintainer profile and provenance/attribution notes.
