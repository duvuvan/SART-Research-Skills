# SART Research Graph Workflow

Current version: `2.9.0`. See `VERSION` and `CHANGELOG.md` for release history.

SART Research Graph Workflow is a reusable Codex skill for turning research sources, manuscript claims, citation crosswalks, and reviewer concerns into an evidence-grounded argument graph.

The workflow is designed for academic and applied scientific writing where claims must be auditable: literature reviews, Related Work, Discussion sections, proficiency testing studies, analytical chemistry, ISO-aligned method discussions, food safety, isotope provenance, metrology, and quality-system research.

In this public release, `SART` is used as a project/workflow name and may be read as `Structured Argument Research Toolkit`. 
Project resources:

- Start with [QUICKSTART.md](QUICKSTART.md).
- Cite the software using [CITATION.cff](CITATION.cff).
- Review maturity and validation boundaries in [VALIDATION.md](VALIDATION.md).
- Read contribution and security policies in [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).
- Review third-party context in [NOTICE.md](NOTICE.md) and [references/provenance-and-attribution.md](references/provenance-and-attribution.md).

Research software status: active independent development. This project is not certified software and does not replace accountable scientific, statistical, ethical, editorial, or accreditation review.

## Contents

- [What Is SART?](#what-is-sart)
- [Professional Suite Positioning](#professional-suite-positioning)
- [Capability Mapping and Boundaries](#capability-mapping-and-boundaries)
- [Architecture and Modes](#architecture-and-modes)
- [Quick Start With Codex](#quick-start-with-codex)
- [Feature Highlights](#feature-highlights)
- [Provenance and External Influences](#provenance-and-external-influences)
- [Recommended Project Layout](#recommended-project-layout)
- [Main Workflow](#main-workflow)
- [Script Reference](#script-reference)
- [Quality Checklist](#quality-checklist)
- [Limitations](#limitations)
- [Citation and Governance](#citation-and-governance)

Tagline:

```text
From literature to defensible scientific argument.
```

## What Is SART?

SART means `Structured Argument Research Toolkit` in this public Codex skill. It is an evidence-governance layer that sits between research reading and research writing.

The central principle:

```text
Do not write manuscript claims until evidence relationships are explicit, located, caveated, and auditable.
```

### Flagship Capability: Claim-to-Source Provenance

SART's distinguishing control layer is Claim Provenance v3. It checks and visualizes the complete chain:

```text
manuscript statement
  -> atomic claim/subclaim
  -> citation act and declared citation role
  -> exact evidence span
  -> source locator and source-file hash
  -> semantic support/qualification/contradiction verdict
  -> caveat or qualified wording
```

The resulting graph shows where each audited statement appears, which source is cited there, what exact source text was used, how the source relates to the claim, and which integrity findings remain unresolved. For an external evidence link, a resolvable identifier alone is insufficient: the workflow also checks source-title identity, citation placement, locator integrity, exact evidence spans, and correction/retraction metadata when available.

This is an audit and decision-support system. It does not turn citation presence, graph connectivity, or model agreement into proof of scientific truth. See `references/claim-provenance-v3.md` and `references/claim-evidence-graph-capability-audit.md`.

SART v2.9.0 is a consolidated Codex-native research suite. It combines graph-first evidence governance with executable deep research, writing, review, integrity, reproducibility, LaTeX/formatting, disclosure, and routing gates:

```text
Intake
  -> literature review planning
  -> source ingestion
  -> claim audit
  -> claim-evidence crosswalk
  -> research graph
  -> provenance validation
  -> writing handoff
  -> reviewer response
  -> final integrity
  -> public/release readiness
```

## Professional Suite Positioning

SART Research Graph Workflow v2.9.0 is informed by useful public research-workflow patterns while retaining a clean-room Codex implementation:

| Source | What it contributes conceptually | SART v2.9.0 response |
|---|---|---|
| `duvuvan/SART-Research-Skills` | Five-skill suite: SART graph, deep research, academic paper, paper reviewer, academic pipeline | Consolidates the suite into one Codex-native control plane with graph-first evidence governance |
| `Imbad0202/academic-research-skills` | Mature academic workflow architecture: research, write, review, revise, finalize, integrity gates, changelog discipline | Adapts the workflow discipline into SART modes, stage gates, Material Passport, and final integrity checks |

This repository does not vendor upstream agents, prompts, templates, or code. It provides executable coverage across the principal workflow groups, but it does not claim overall behavioral, agent-level, or assurance parity. See `references/capability-claims-audit.md`.

## Capability Mapping and Boundaries

| Upstream workflow group | SART v2.9.0 coverage | SART-specific extension |
|---|---|---|
| `sart-research-graph` | Native graph/control-plane core | Deterministic graph scripts, Cytoscape HTML viewer, Obsidian HTML viewer, project HTML bundle, graphical abstract export |
| `deep-research` | Eight modes, PRISMA records, supported effect derivation, RoB 2/ROBINS-I validation, declared GRADE ratings, and synthesis diagnostics | Search, screening, calculations and graph handoff are artifact-backed with explicit statistical limits |
| `academic-paper` | Eleven writing modes | Graph gate, generator/evaluator separation and non-destructive revision |
| `academic-paper-reviewer` | Six reviewer modes, dynamic panel selection, independent roles, re-review, concession, and calibration | Strict script-level write scope and canonical blind cross-model envelope |
| `academic-pipeline` | Executable state machine plus Material Passport | Mandatory graph/final-integrity approvals and append-only history |
| ARS command aliases | README prompt recipes and mode routing | Works in Codex without Claude plugin command infrastructure |
| Material Passport / handoff schemas | SART Material Passport | Smaller project passport focused on sources, claims, graph artifacts, writing state, and next gate |
| Style calibration / writing quality | Scientific anti-slop pass | Separate draft plus comparison/audit table; no overwrite without approval |
| Citation/integrity checks | Four-index existence verification, metadata identity/status checks, local locator triage, Claim Integrity v2, and Claim Provenance v3 | Exact statement-to-claim-to-evidence-to-source chains, citation acts, multi-source/counter-evidence links, negative constraints, uncited candidates, and calibration remain explicit |

For the full mapping, see `references/individual-skill-equivalents.md`.

## Architecture and Modes

```text
sart-research-suite             Router/orchestrator
|-- sart-deep-research          PRISMA, screening, RoB, meta-analysis
|-- sart-research-graph         Claim/evidence/argument graph
|-- sart-paper-writing          Drafting, format, revision, disclosure
|-- sart-paper-reviewer         Multi-reviewer, calibration, re-review
|-- sart-integrity              Citation/claim/data/figure verification
`-- shared                      Schemas, passport, gates, templates
```

The public invocation remains `$sart-research-graph-workflow`. `suite_router.py` writes a structured handoff to the selected internal component, preserving compatibility with existing projects and prompts.

| Mode | Use when | Main artifact |
|---|---|---|
| `intake` | The research question or scope is still vague | intake files and uncertainty list |
| `literature-review` | The user needs source discovery, screening, or evidence matrix | source matrix and bibliography graph |
| `claim-audit` | A draft or claim list needs citation verification | `citation_crosswalk_*.md` |
| `graph-build` | Crosswalk or bibliography data exists | `research_graph.json` and visual exports |
| `writing-handoff` | The user wants manuscript prose | verified claim list and writing constraints |
| `review-response` | Reviewer comments or revision requests exist | reviewer issue to claim/evidence map |
| `final-integrity` | Before submission or public release | provenance audit and readiness notes |
| `graphical-abstract` | The user needs a journal-style visual summary | `graphical_abstract.html` and `graphical_abstract.svg` |

## Quick Start With Codex

### Start a New Research Project

Every study should start in its own SART project/pipeline package. This preserves raw data, scraped data, code, evidence, AI analysis memos, process records, review records, final files, and supplementary materials.

```powershell
$skill = "$env:USERPROFILE\.codex\skills\sart-research-graph-workflow"

python "$skill\scripts\init_sart_project.py" `
  --project-root "<workspace>\my-study" `
  --title "My Study Title" `
  --version "v0.1" `
  --skill-version "2.9.0"
```

Minimum project structure:

```text
00_Submission_Package_[version]/
01_Data/
02_Figures/
03_Stage1_Research/
04_Draft/
05_Integrity/
06_Review/
07_Final/
08_ProcessRecord/
09_Analysis_Memo/
10_Supplementary/
11_Abstract_GraphicalAbstract/
12_Templates/
13_Project_References/
```

These prefixes are directory indexes `D00-D13`, not workflow stages. `13_Project_References` is directory `D13`, not Stage 13. Pipeline stages are `S0-S10` and quality gates are `G0-G7`; see `shared/stage_registry.json`.

Record all AI recommendations in `09_Analysis_Memo/ai_recommendation_log.md` or a dated analysis memo. The goal is to preserve enough context for reviewer questions, methodology reconstruction, supplementary information, and future re-analysis.


Install or place the skill under:

```powershell
$env:USERPROFILE\.codex\skills\sart-research-graph-workflow
```

Then invoke:

```text
Use $sart-research-graph-workflow to set up a research workflow for my topic, create a Material Passport, and define the first evidence-control gate.
```

For a graph from existing crosswalk files:

```text
Use $sart-research-graph-workflow to build a research graph from citation_crosswalk_*.md, validate provenance, and export Cytoscape HTML plus Obsidian notes.
```

For reviewer response:

```text
Use $sart-research-graph-workflow in review-response mode to map these reviewer comments to claim IDs, evidence gaps, and revision risks before drafting a response.
```

For a graphical abstract:

```text
Use $sart-research-graph-workflow to create an evidence-grounded graphical abstract from 05_Integrity/graph/research_graph.json and export browser-viewable HTML plus SVG.
```

### v2.9 Claim Provenance, Claim Integrity, Deep Research, Reviewer, and LaTeX Commands

```powershell
# Route a request and create a structured handoff
python "$skill\scripts\suite_router.py" `
  --project "<project>" `
  --request "Run a PRISMA systematic review and meta-analysis"

# PRISMA accounting, risk of bias, and declared-effect meta-analysis
python "$skill\scripts\systematic_review.py" `
  --screening "<project>\03_Stage1_Research\systematic_review\screening.csv" `
  --risk-of-bias "<project>\03_Stage1_Research\systematic_review\risk_of_bias.csv" `
  --effects "<project>\03_Stage1_Research\systematic_review\effect_sizes.csv" `
  --out-dir "<project>\03_Stage1_Research\systematic_review\outputs"

# Validate protocol/search/screening and create a blocking audit
python "$skill\scripts\deep_research_engine.py" validate-protocol `
  --protocol "<project>\03_Stage1_Research\systematic_review\protocol.md" `
  --search-log "<project>\03_Stage1_Research\systematic_review\search_log.csv" `
  --screening "<project>\03_Stage1_Research\systematic_review\screening.csv" `
  --out "<project>\03_Stage1_Research\systematic_review\protocol_audit.json"

# Create the reviewer sprint contract before paper-visible review
python "$skill\scripts\reviewer_engine.py" sprint-contract `
  --panel-size 5 --mode full `
  --failure-conditions "<project>\06_Review\review_failure_conditions.json" `
  --out "<project>\06_Review\reports\review_sprint_contract.json"

# Citation existence and local claim-faithfulness are separate checks
python "$skill\scripts\verify_citations.py" `
  --graph "<project>\05_Integrity\graph\research_graph.json" `
  --out "<project>\05_Integrity\reports\citation_verification.json" --strict

python "$skill\scripts\audit_claim_faithfulness.py" `
  --graph "<project>\05_Integrity\graph\research_graph.json" `
  --source-root "<project>\13_Project_References" `
  --out "<project>\05_Integrity\reports\claim_faithfulness.json" --strict

# Claim Integrity v2: create reviewable subclaims, then run locator/semantic checks
python "$skill\scripts\claim_integrity_v2.py" decompose `
  --claims "<project>\05_Integrity\claim_integrity_v2\claims.json" `
  --out "<project>\05_Integrity\claim_integrity_v2\subclaims.json"

# Locator preparation: inspect excerpts/hashes, then approve or correct subclaims
python "$skill\scripts\claim_integrity_v2.py" audit `
  --claims "<project>\05_Integrity\claim_integrity_v2\subclaims.json" `
  --source-root "<project>\13_Project_References" `
  --out "<project>\05_Integrity\claim_integrity_v2\locator_preparation.json"

# Semantic gate: judgments must carry the matching locator_excerpt_sha256
python "$skill\scripts\claim_integrity_v2.py" audit `
  --claims "<project>\05_Integrity\claim_integrity_v2\subclaims.json" `
  --source-root "<project>\13_Project_References" `
  --judgments "<project>\05_Integrity\claim_integrity_v2\semantic_judgments.json" `
  --manuscript "<project>\04_Draft\draft_v0.md" `
  --uncited-dispositions "<project>\05_Integrity\claim_integrity_v2\uncited_assertion_dispositions.json" `
  --out "<project>\05_Integrity\claim_integrity_v2\claim_integrity_audit.json" `
  --require-semantic

# Claim Provenance v3: bind the current manuscript to the verified audit and graph
python "$skill\scripts\claim_provenance_v3.py" scan-manuscript `
  --manuscript "<project>\04_Draft\draft_v0.md" `
  --out "<project>\05_Integrity\claim_provenance_v3\manuscript_map.json"

python "$skill\scripts\claim_provenance_v3.py" build `
  --manuscript-map "<project>\05_Integrity\claim_provenance_v3\manuscript_map.json" `
  --claim-audit "<project>\05_Integrity\claim_integrity_v2\claim_integrity_audit.json" `
  --citation-verification "<project>\05_Integrity\reports\citation_verification.json" `
  --out "<project>\05_Integrity\claim_provenance_v3\claim_provenance_bundle.json" `
  --graph-out "<project>\05_Integrity\graph\claim_provenance_graph.json"

# Deep Research v2: derive supported effect sizes, synthesize, and audit RoB/GRADE
python "$skill\scripts\deep_research_v2.py" effect-size `
  --input "<project>\03_Stage1_Research\systematic_review\v2\raw_effects.csv" `
  --out "<project>\03_Stage1_Research\systematic_review\v2\effect_sizes.json"

python "$skill\scripts\deep_research_v2.py" meta-analyze `
  --effects "<project>\03_Stage1_Research\systematic_review\v2\effect_sizes.json" `
  --out "<project>\03_Stage1_Research\systematic_review\v2\meta_analysis.json"

python "$skill\scripts\deep_research_v2.py" risk-of-bias `
  --input "<project>\03_Stage1_Research\systematic_review\v2\risk_of_bias_long.csv" `
  --out "<project>\03_Stage1_Research\systematic_review\v2\risk_of_bias.json"

python "$skill\scripts\deep_research_v2.py" grade `
  --input "<project>\03_Stage1_Research\systematic_review\v2\grade_outcomes.csv" `
  --out "<project>\03_Stage1_Research\systematic_review\v2\grade.json"

python "$skill\scripts\deep_research_v2.py" bundle `
  --effect-report "<project>\03_Stage1_Research\systematic_review\v2\effect_sizes.json" `
  --meta-report "<project>\03_Stage1_Research\systematic_review\v2\meta_analysis.json" `
  --rob-report "<project>\03_Stage1_Research\systematic_review\v2\risk_of_bias.json" `
  --grade-report "<project>\03_Stage1_Research\systematic_review\v2\grade.json" `
  --out "<project>\03_Stage1_Research\systematic_review\v2\deep_research_audit.json"

# Reviewer v2: choose a scoped panel before running external reviewers
python "$skill\scripts\reviewer_engine.py" select-panel `
  --manuscript "<project>\04_Draft\draft_v0.md" `
  --study-type systematic-review `
  --out "<project>\06_Review\reports\dynamic_panel.json"

python "$skill\scripts\run_reviewer_team.py" `
  --manuscript "<project>\04_Draft\draft_v0.md" `
  --panel "<project>\06_Review\reports\dynamic_panel.json" `
  --project-root "<project>" --strict-scope `
  --out "<project>\06_Review\reports\review_manifest.json" `
  --handoff-out "<project>\06_Review\cross_model\editorial_handoff.json" `
  --consent

# Evaluate or advance only the current pipeline stage
python "$skill\scripts\pipeline_gate.py" --project "<project>"
python "$skill\scripts\pipeline_gate.py" --project "<project>" --advance --approval user

# Native LaTeX conversion and PDF build
python "$skill\scripts\format_manuscript.py" `
  --input "<project>\04_Draft\draft_v0.md" `
  --out "<project>\07_Final\latex_build\manuscript.tex" `
  --format latex --latex-backend native --latex-profile achemso `
  --title "Manuscript title" --author "First Author" `
  --bibliography "<project>\13_Project_References\bibliography\references.bib" `
  --compile --latex-engine auto `
  --latex-report "<project>\05_Integrity\reports\latex_build.json"
```

## Feature Highlights

- **Research operating modes** for intake, literature review, claim audit, graph build, writing handoff, review response, final integrity, and graphical abstract generation.
- **Claim-source crosswalk control** before manuscript drafting.
- **Argument graph generation** from `citation_crosswalk_*.md`.
- **Cytoscape.js interactive HTML viewer** with search, layout switching, node type filters, label toggle, provenance sidebar, neighborhood focus, and PNG export.
- **Obsidian-style Markdown and HTML notes** for source/claim exploration.
- **BibTeX and CSL JSON/Zotero ingestion** into Paper nodes.
- **OpenAlex and Semantic Scholar enrichment** as optional metadata expansion, not evidence replacement.
- **Docling adapter** for optional document normalization.
- **Scientific anti-slop pass** that produces a separate revised draft and comparison/audit file.
- **Material Passport** for cross-session project continuity.
- **Graphical abstract export** to browser-viewable HTML and SVG from the verified research graph.
- **Version and changelog discipline** for public GitHub releases.
- **Legacy systematic-review summary** for PRISMA accounting and already-derived effects, retained for backward compatibility.
- **Deep Research v2** for supported parallel-group effect-size derivation, RoB 2/ROBINS-I domain validation, declared GRADE ratings, fixed/random-effects estimates, prediction intervals, leave-one-out sensitivity, high-risk-study exclusion, funnel data, and Egger signals.
- **Deep Research execution engine** for protocol completeness, search/screening reconciliation, auditable deduplication, contradiction inventory, and literature monitoring.
- **Flagship claim-to-source provenance** using Claim Integrity v2 plus Claim Provenance v3 to connect manuscript statements, citation acts, claims, exact evidence spans, locators, hashes, source identity/status, caveats, and browser graph paths.
- **Reproducibility gates** for experiment manifests, SHA-256 locks, figure/table lineage, and drift detection.
- **Reviewer v2 operation** with dynamic panel selection, strict script-level write scope, concession control, canonical blind cross-model handoff, re-review verification, and calibration metrics.
- **Reviewer sprint contracts and blind precommitment** with deterministic synthesis, dissent preservation, 100-point rubric, trajectory regression checks, and extended calibration statistics.
- **Pipeline state machine** with mandatory approvals and fail-closed artifact checks.
- **Cross-model adapter** requiring explicit consent and an OpenAI-compatible endpoint.
- **Suite router and handoff manifests** for deterministic dispatch across five specialist components.
- **Shared JSON Schemas** for pipeline state, handoff, experiments, figures/tables, data integrity, and reviewer issues.
- **Formatting engine** for Markdown, built-in LaTeX, and optional Pandoc DOCX/PDF conversion with command logs.
- **First-class LaTeX pipeline** with article, APA 7, IEEE, Elsevier, ACM, and ACS `achemso` profiles; native conversion; bibliography settings; PDF compilation; and log-quality reports.
- **Disclosure generator** grounded in venue policy and actual AI/data/code process records.
- **Data integrity audit** for CSV hashes, missingness, duplicate keys/rows, and numeric validity.
- **Independent reviewer runtime and vision audit** through consent-gated compatible model endpoints.

## What This Skill Solves

Typical AI research workflows produce notes or prose too early. This skill puts a structured control layer between reading and writing:

```text
Research question
  -> source library
  -> claim extraction
  -> claim-evidence crosswalk
  -> argument graph
  -> visualization/export
  -> manuscript writing
  -> scientific anti-slop polish
```

The central idea is simple: do not write manuscript claims until the evidence relationships are explicit.

## Maintainer and Professional Context

This public version is maintained by an analytical science and laboratory quality systems practitioner. The maintainer profile is intentionally generalized for public sharing.

The workflow is designed around practical experience with analytical verification/validation, reference testing, proficiency testing (PT/ILC), reference material production (RM/CRM), and international laboratory quality systems.

The domain profile includes ISO/IEC 17025, ISO/IEC 17043, ISO 17034, and ISO 13528/33400-aligned practices; food authenticity; pesticide residue analysis; analytical method validation; uncertainty evaluation; and laboratory information systems (LIMS).

The workflow is therefore positioned as a professional evidence-governance layer for scientific writing, not as a generic AI writing tool.

## Core Principles

1. No important claim without a source location.
2. No citation without an evidence role.
3. No mechanism without a caveat unless directly tested.
4. No paragraph without an argument role.
5. No graph edge without provenance.

## How It Fits With Other Skills

This skill is intended to work with three research-writing layers:

| Skill | Role |
|---|---|
| `academic-research-suite` | Intake, literature review planning, research pipeline design |
| `research-claim-crosswalk` | Evidence verification and claim-source audit tables |
| `research-paper-writing` | Reviewer-friendly prose after claims are evidence-locked |
| `sart-research-graph-workflow` | Graph, argument map, provenance structure, Obsidian/Mermaid exports |

Use this skill after research planning begins and before final prose drafting.

## Provenance and External Influences

SART Research Graph Workflow is an original Codex skill implementation. It uses clean-room scripts written for this skill and does not vendor or copy code from the external projects listed below.

The workflow studied or integrates ideas from these public tools and services:

| Source | Role in this workflow | Use boundary |
|---|---|---|
| `Imbad0202/academic-research-skills-codex` | Codex-native academic research workflow packaging and human-in-the-loop research design | Conceptual workflow inspiration only; not vendored. |
| `Imbad0202/academic-research-skills` | Claude Code academic skill concepts for deep research, paper writing, review, and pipeline design | Conceptual background only; not used directly. |
| `docling-project/docling` | Optional document normalization for PDFs, DOCX, office files, HTML, Markdown, LaTeX, images, and Docling JSON | Optional runtime dependency through `docling_ingest.py`; not bundled. |
| OpenAlex API | Scholarly metadata, DOI lookup, works, concepts, citation/reference metadata | Optional enrichment through `enrich_scholarly_metadata.py`. |
| Semantic Scholar Academic Graph API | Paper metadata, abstracts, authors, citations, references, citation counts | Optional enrichment through `enrich_scholarly_metadata.py`. |
| Cytoscape.js | Graph/network visualization element model | Export target through `export_cytoscape.py`. |
| Obsidian-style Markdown workflows | Durable notes, wikilinks, graph navigation | Export target through `export_obsidian.py`. |
| `anoopkcn/obsidian-reference-map` | Citation-map and cited/citing reference exploration pattern | Visualization concept inspiration only; code not copied. |
| `noduslabs/infranodus-obsidian-plugin` | Text-network analysis, topical clusters, graph-based gap discovery | Conceptual inspiration for future graph analysis; code not copied. |
| `hardikpandya/stop-slop` | AI-like prose pattern detection and directness-focused editing concept | Conceptual inspiration for the SART Scientific Anti-Slop Writing Pass; content adapted for scientific writing. |
| Zotero / Better BibTeX / CSL JSON | Reference manager export patterns and stable citekey workflows | Supported through BibTeX and CSL JSON ingestion. |

License and compliance notes:

- `academic-research-skills-codex` is licensed under CC BY-NC 4.0, so this workflow treats it as inspiration and does not redistribute its content.
- `docling-project/docling` is MIT-licensed; this skill only provides an optional adapter.
- `obsidian-reference-map` is GPL-3.0; this skill does not copy its implementation.
- `infranodus-obsidian-plugin` is AGPL-3.0; this skill does not copy its implementation.
- `hardikpandya/stop-slop` is MIT-licensed; this workflow uses it as inspiration for a conservative scientific prose checklist.
- OpenAlex and Semantic Scholar outputs depend on API availability, rate limits, terms, and metadata quality.

See:

```text
references/provenance-and-attribution.md
references/author-profile.md
```

For a step-by-step Codex app runbook, see:

```text
references/codex-app-usage-guide.md
```

## Recommended Project Layout

For each research project, use this layout:

```text
research_project/
  intake/
    research_question.md
    scope.md
    inclusion_exclusion_criteria.md
    search_strategy.md
  sources/
    papers/
    bib/
    zotero/
    notes/
  normalized/
    markdown/
    docling_json/
    manifest.json
  crosswalks/
    citation_crosswalk_introduction.md
    citation_crosswalk_discussion.md
  graph/
    bibliography_graph.json
    research_graph.json
    argument_graph.mmd
    cytoscape.json
    research_graph.html
  manuscript/
  exports/
    obsidian/
    obsidian_notes.html
    research_html/
      index.html
```

The minimum viable input is one or more `citation_crosswalk_*.md` files.

## Installation Path

For local Codex use, copy this skill folder to:

```text
~/.codex/skills/sart-research-graph-workflow
```

On Windows PowerShell:

```powershell
$skill = "$skill"
```

Inside a cloned repository, use:

```powershell
$repo = "<repo-path>"
```

## Main Workflow

### 1. Intake

Define the research frame:

- research question.
- scope.
- inclusion/exclusion criteria.
- target manuscript section.
- expected argument.
- evidence types allowed.
- known uncertainties.

For broad literature review planning, start with:

```text
Use $academic-research-suite to define the research question, scope, inclusion/exclusion criteria, and search strategy.
```

### 2. Source Ingestion

Collect source materials:

- `.bib` files.
- Zotero/CSL JSON exports.
- PDFs.
- DOCX/PPTX/XLSX/HTML/LaTeX documents.
- PDF notes.
- manuscript drafts.
- existing `citation_crosswalk_*.md` files.

For documents that need normalization, use the optional Docling adapter.

Ingest BibTeX from Zotero/Better BibTeX:

```bash
python "$skill\scripts\ingest_bibtex.py" ^
  --bib "<project>\13_Project_References\bibliography\references.bib" ^
  --out "<project>\05_Integrity\graph\bibliography_graph.json" ^
  --manifest "<project>\05_Integrity\graph\bibliography_manifest.json"
```

Ingest CSL JSON/Zotero export:

```bash
python "$skill\scripts\ingest_csl_json.py" ^
  --csl "<project>\13_Project_References\zotero\references.json" ^
  --out "<project>\05_Integrity\graph\bibliography_graph.json" ^
  --manifest "<project>\05_Integrity\graph\bibliography_manifest.json"
```

After building a crosswalk graph, merge bibliography metadata into it:

```bash
python "$skill\scripts\ingest_bibtex.py" ^
  --bib "<project>\13_Project_References\bibliography\references.bib" ^
  --merge-graph "<project>\05_Integrity\graph\research_graph.json" ^
  --out "<project>\05_Integrity\graph\research_graph.json"
```

Optionally enrich Paper nodes with OpenAlex or Semantic Scholar:

```bash
python "$skill\scripts\enrich_scholarly_metadata.py" ^
  --graph "<project>\05_Integrity\graph\research_graph.json" ^
  --out "<project>\05_Integrity\graph\research_graph.json" ^
  --provider both ^
  --report "<project>\05_Integrity\graph\enrichment_report.json"
```

Add citation/reference stubs only when the graph needs citation-network exploration:

```bash
python "$skill\scripts\enrich_scholarly_metadata.py" ^
  --graph "<project>\05_Integrity\graph\research_graph.json" ^
  --out "<project>\05_Integrity\graph\research_graph.json" ^
  --provider openalex ^
  --include-references ^
  --max-related 20
```

Use `SEMANTIC_SCHOLAR_API_KEY` or `--semantic-scholar-api-key` if you have a Semantic Scholar API key. OpenAlex can use `--openalex-mailto you@example.com` for the polite pool.

Important: enrichment metadata is for discovery, deduplication, and citation-network context. It does not replace source-location evidence in `citation_crosswalk_*.md`.

Install Docling only when needed:

```bash
python -m pip install docling
```

Run ingestion:

```bash
python "$skill\scripts\docling_ingest.py" ^
  --input "<project>\sources" ^
  --out-dir "<project>\normalized"
```

Docling output:

```text
normalized/
  markdown/
  docling_json/
  manifest.json
```

Use Markdown for quick reading and claim extraction. Use Docling JSON or the original source file when page/layout/table provenance matters.

### 3. Claim Extraction

Extract claims into stable IDs:

```text
C-001
C-002
C-003
```

Use the taxonomy in:

```text
references/claim-taxonomy.md
```

Main claim types:

| Claim type | Meaning |
|---|---|
| background | field context or prior findings |
| method | analytical method, protocol, procedure, standard |
| result | current study observation |
| mechanism | explanation for why something may happen |
| limitation | boundary, uncertainty, missing data |
| recommendation | proposed practice or future work |
| counterclaim | contradictory or alternative evidence |
| definition | term, metric, standard definition |

### 4. Crosswalk Verification

Before writing, use `research-claim-crosswalk` to create or update files like:

```text
crosswalks/citation_crosswalk_discussion.md
```

Each major claim should have:

- claim or section role.
- source type.
- citation key or numeric citation.
- source title or local file.
- location: page, table, figure, sheet, line, or code path.
- evidence used.
- caveat.

Example:

```markdown
| Manuscript claim / section role | Source type | Citation / key | Source title or local file | Location | Evidence used | Use and caveat |
|---|---|---|---|---|---|---|
| Matrix effects may contribute to interlaboratory variability. | review | Nguyen2022 | Matrix effects in trace element analysis | p. 4 | The review describes matrix suppression as a common source of analytical bias. | Cautiously supports a plausible mechanism. |
```

### 5. Graph Build

Build the research graph from crosswalk files:

```bash
python "$skill\scripts\build_research_graph.py" ^
  --crosswalk-dir "<project>\05_Integrity\crosswalks" ^
  --out "<project>\05_Integrity\graph\research_graph.json"
```

The graph uses this basic structure:

```json
{
  "schema": "sart-research-graph-v1",
  "nodes": [],
  "edges": []
}
```

Main node types:

- `Paper`
- `Claim`
- `Evidence`
- `CounterEvidence`
- `Method`
- `Dataset`
- `Standard`
- `ManuscriptSection`
- `Limitation`
- `Recommendation`

Main edge types:

- `supports`
- `contradicts`
- `qualifies`
- `derived_from`
- `belongs_to_section`
- `uses_method`
- `requires_caution`

### 6. Validate Provenance

Check whether evidence-bearing graph edges have source locations:

```bash
python "$skill\scripts\validate_graph_provenance.py" ^
  --graph "<project>\05_Integrity\graph\research_graph.json"
```

A passing graph means the basic provenance structure is intact. It does not mean the science is automatically correct; source interpretation still requires expert review.

### 7. Export Mermaid

Export a Mermaid graph:

```bash
python "$skill\scripts\export_mermaid.py" ^
  --graph "<project>\05_Integrity\graph\research_graph.json" ^
  --out "<project>\05_Integrity\graph\argument_graph.mmd"
```

Mermaid output is useful for quick review inside Markdown-compatible tools.

### 8. Export Obsidian Notes

Export Obsidian-style Markdown notes:

```bash
python "$skill\scripts\export_obsidian.py" ^
  --graph "<project>\05_Integrity\graph\research_graph.json" ^
  --out-dir "<project>\05_Integrity\graph\obsidian"
```

Expected folders:

```text
05_Integrity/graph/obsidian/
  claims/
  papers/
  evidence/
  sections/
  methods/
  datasets/
```

Each note contains YAML frontmatter and wikilinks for graph navigation.

### 9. Export Cytoscape JSON

Export Cytoscape.js element JSON for interactive graph visualization:

```bash
python "$skill\scripts\export_cytoscape.py" ^
  --graph "<project>\05_Integrity\graph\research_graph.json" ^
  --out "<project>\05_Integrity\graph\cytoscape.json"
```

This output can be loaded by a later React/Cytoscape UI or other Cytoscape-compatible tools.

Export a browser-viewable interactive HTML graph:

```bash
python "$skill\scripts\export_cytoscape_html.py" ^
  --cytoscape "<project>\05_Integrity\graph\cytoscape.json" ^
  --out "<project>\05_Integrity\graph\research_graph.html"
```

Open `research_graph.html` in a browser to inspect, search, relayout, filter by node type, toggle labels, focus node neighborhoods, inspect node/edge provenance in a sidebar, and export PNG. The HTML viewer uses smaller labels below nodes and a force layout tuned to reduce label overlap. It loads Cytoscape.js from a CDN, so internet access is required unless Cytoscape is bundled locally.

### 10. Export Obsidian Notes HTML

After exporting Obsidian-style Markdown notes, create a browser-viewable note index:

```bash
python "$skill\scripts\export_obsidian_html.py" ^
  --notes-dir "<project>\05_Integrity\graph\obsidian" ^
  --out "<project>\05_Integrity\graph\obsidian_notes.html"
```

Open `obsidian_notes.html` in a browser to search notes and click wikilinks without opening Obsidian or reading raw Markdown files.

### 11. Export Research HTML Bundle

Create a project-level HTML dashboard inspired by `nexu-io/html-anything` principles:

```bash
python "$skill\scripts\export_research_html_bundle.py" ^
  --project "<project>" ^
  --out "<project>\05_Integrity\graph\research_html\index.html" ^
  --title "SART Research HTML Bundle"
```

Open `05_Integrity/graph/research_html/index.html` to access graph HTML, notes HTML, crosswalks, Mermaid, Cytoscape JSON, and research graph JSON from one reader-facing page. This adopts the `html-anything` idea that HTML is the human-facing artifact while Markdown/JSON remain intermediate data.

### 12. Graphical Abstract Export

Create an evidence-grounded visual summary from the research graph:

```powershell
python "$skill\scripts\export_graphical_abstract.py" `
  --graph "<project>\05_Integrity\graph\research_graph.json" `
  --out-html "<project>\11_Abstract_GraphicalAbstract\graphical_abstract\graphical_abstract.html" `
  --out-svg "<project>\11_Abstract_GraphicalAbstract\graphical_abstract\graphical_abstract.svg" `
  --title "Graphical Abstract"
```

Open `graphical_abstract.html` in a browser. Treat it as a draft: verify all visual statements against the crosswalk before journal submission or presentation use.

### 13. Writing Integration

Only after the graph and crosswalk are acceptable, draft prose:

```text
Use $research-paper-writing to draft the Discussion from the verified SART argument graph and citation crosswalks. Only use supported or cautiously supported claims. Preserve caveats and do not introduce new claims outside the graph.
```

Good writing output should include:

- compact section outline.
- paragraph roles.
- revised prose.
- claim-evidence map.
- reviewer-risk notes.

## Script Reference

### `init_sart_project.py`

Initializes a reviewer-ready SART project package with raw/scraped/processed data folders, code and environment logs, research stage files, integrity folders, review records, final package folders, process logs, AI recommendation memos, and supplementary folders.

### `create_decision_profile.py`

Creates or updates `08_ProcessRecord/decision_profile.md` so the workflow can operate in guided, delegated, hybrid, or audit-only mode.

Typical use when the user delegates the next stage:

```powershell
python "$skill\scripts\create_decision_profile.py" `
  --project-root ".\my-study" `
  --style "delegated" `
  --preset "proposal-standard" `
  --source-depth "<50" `
  --commodity-count "3-5" `
  --rationale "The project is at proposal stage and needs enough evidence for defensible scoping without becoming a systematic review."
```

Use `references/decision-dialogue-module.md` for the question set and preset definitions.

### `record_ai_recommendation.py`

Appends a structured AI recommendation record to `09_Analysis_Memo/ai_recommendation_log.md` and creates a dated memo for reviewer-facing reconstruction.

Use it whenever Codex recommends a research decision, analysis interpretation, exclusion decision, graph change, writing change, reviewer-response strategy, or graphical abstract simplification.

```powershell
python "$skill\scripts\record_ai_recommendation.py" `
  --project-root ".\my-study" `
  --stage "graph-build" `
  --recommendation "Treat the comparison result as a limitation, not a main conclusion." `
  --evidence "05_Integrity\graph\research_graph.json; citation_crosswalk_discussion.md" `
  --analysis "The supporting evidence is method-specific and does not cover all matrix classes." `
  --uncertainty "Moderate; depends on final inclusion set." `
  --user-decision "Pending user review"
```

### `record_data_acquisition.py`

Records raw, scraped, processed, or external data provenance under `01_Data/`. It can also copy a local source file into the project package or retrieve a URL into `01_Data/scraped/`.

```powershell
python "$skill\scripts\record_data_acquisition.py" `
  --project-root ".\my-study" `
  --kind "scraped" `
  --source "OpenAlex works search" `
  --method "API query recorded by Codex" `
  --query-filter "heavy metal proficiency testing z-score ISO 13528" `
  --license-terms "OpenAlex public metadata; verify downstream source licenses" `
  --notes "Used for search traceability, not as direct evidence without source verification."
```

### `docling_ingest.py`

Normalizes source documents into Markdown and Docling JSON.

Input:

```text
PDF, DOCX, XLSX, PPTX, HTML, Markdown, LaTeX, CSV, images
```

Output:

```text
normalized/markdown/
normalized/docling_json/
normalized/manifest.json
```

Docling is optional. If it is not installed, the script prints:

```text
Docling is not installed. Install with: python -m pip install docling
```

### `ingest_bibtex.py`

Converts `.bib` files into graph `Paper` nodes.

Typical fields captured:

- citekey.
- entry type.
- title.
- authors.
- year.
- journal.
- DOI.
- URL.
- abstract when present.

Use `--merge-graph` to add bibliography metadata into an existing `research_graph.json`.

### `ingest_csl_json.py`

Converts CSL JSON or Zotero JSON export into graph `Paper` nodes.

Typical fields captured:

- citation key or ID.
- CSL item type.
- title.
- authors.
- year.
- container title.
- DOI.
- URL.
- abstract when present.

Use this when Zotero export is easier than Better BibTeX.

### `extract_claims_from_markdown.py`

Extracts candidate claims from normalized Markdown into `citation_crosswalk_*.md` and `.csv` scaffolds for human verification. This is a triage step, not final evidence verification.

### `enrich_scholarly_metadata.py`

Enriches graph `Paper` nodes through OpenAlex and/or Semantic Scholar.

Supported modes:

```bash
--provider openalex
--provider semanticscholar
--provider both
```

Common metadata added:

- OpenAlex ID.
- Semantic Scholar paper ID.
- citation counts.
- reference counts.
- authors.
- publication year/date.
- abstract when available.
- DOI/URL normalization.
- OpenAlex concepts.
- optional references/citations/related-work stubs.

Use these options carefully:

```bash
--include-references
--include-citations
--include-related
--max-related 20
```

These options expand the graph and can create many stub `Paper` nodes.

### `build_research_graph.py`

Parses `citation_crosswalk_*.md` files and creates `research_graph.json`.

It reads Markdown tables with columns such as:

- `Manuscript claim / section role`
- `Source type`
- `Citation / key`
- `Source title or local file`
- `Location`
- `Evidence used`
- `Use and caveat`

### `validate_graph_provenance.py`

Checks whether important evidence edges have:

- valid source node.
- valid target node.
- location metadata.
- evidence relationship for each claim.

### `export_mermaid.py`

Converts graph JSON to Mermaid.

### `export_cytoscape.py`

Converts graph JSON to Cytoscape.js element JSON.

### `export_cytoscape_html.py`

Converts Cytoscape element JSON into a browser-viewable interactive graph. The generated HTML supports search, layout switching, node/edge metadata inspection, fit-to-view, and PNG export.

### `export_obsidian.py`

Converts graph JSON to Obsidian-style Markdown notes.

### `export_obsidian_html.py`

Builds a browser-viewable HTML index for Obsidian-style Markdown notes. The generated HTML supports note search and clickable wikilinks for exported notes.

### `export_research_html_bundle.py`

Builds a project-level HTML dashboard that links and previews generated HTML graph and note viewers. This is the SART adaptation of the HTML Anything principle: ship a browser-ready HTML surface for readers instead of asking them to inspect raw Markdown or JSON.

### `export_graphical_abstract.py`

Builds browser-viewable HTML and SVG graphical abstract drafts from `research_graph.json`.

### `systematic_review.py`

Reconciles screening records, summarizes risk-of-bias domains, and computes transparent fixed/random-effects summaries from declared effect sizes and standard errors.

### `deep_research_engine.py`

Validates protocol sections, search logs, row-level screening and exclusion reasons; reconciles counts; deduplicates by DOI/fuzzy title with an audit trail; inventories contested claims; and monitors bibliography graph changes.

### `verify_citations.py` and `audit_claim_faithfulness.py`

Separate bibliographic existence from claim support. Citation verification uses Crossref, OpenAlex, Semantic Scholar, arXiv and an SQLite cache; it also reconciles titles and preserves registered update/retraction signals when returned. Faithfulness audit checks local source files, locators, and lexical support.

### `pipeline_gate.py`

Evaluates and advances the fail-closed pipeline state machine. Graph and final-integrity stages require recorded approval.

### `experiment_reproducibility.py` and `verify_figure_table_fidelity.py`

Create and verify experiment hash locks, detect file drift, and verify figure/table lineage plus graph claim linkage.

### `reviewer_engine.py`

Selects a dynamic five-to-seven-role panel from a documented role catalog, prepares sprint contracts, verifies re-review issue disposition, applies the concession protocol, synthesizes independent findings against failure conditions, tracks score trajectories, and computes calibration metrics from a gold set.

### `claim_integrity_v2.py`

Creates human-reviewable candidate subclaims; resolves line, page, or literal locators; validates exact evidence spans and semantic judgments; checks negative constraints; inventories candidate uncited assertions; and measures a classifier against a labeled calibration set. It does not infer scientific truth from lexical overlap.

### `claim_provenance_v3.py`

Scans versioned manuscript statements and citation markers, then joins them to Claim Integrity evidence links, exact source spans, locators, hashes, citation roles, semantic relations, source-status checks, and browser-graph edges. It reports operational completeness and traceability metrics and blocks final integrity when the statement-to-source chain is incomplete.

### `deep_research_v2.py`

Derives effect sizes for explicitly supported parallel-group continuous and binary designs; validates RoB 2/ROBINS-I long-form assessments; records GRADE downgrade/upgrade decisions; and produces fixed/random-effects, leave-one-out, risk-exclusion, funnel, and eligible Egger analyses. Unsupported designs must be handled in validated specialist software.

### `review_scope_guard.py` and `cross_model_handoff.py`

Constrain Reviewer v2 script writes to declared review/process locations and create hashed, blind, canonical cross-model handoff envelopes. The scope guard applies to participating SART scripts; it is not a global filesystem policy for Codex or third-party programs.

### `cross_model_verify.py`

Runs consent-gated independent review through a configured OpenAI-compatible model endpoint.

### `suite_router.py`

Routes a request to a suite component and records a schema-backed handoff manifest under `08_ProcessRecord/handoffs/`.

### `format_manuscript.py` and `generate_disclosure.py`

Convert Markdown with native or Pandoc LaTeX backends, optional Pandoc DOCX/PDF, document-class profiles, bibliography settings and run logs; generate disclosure drafts from recorded venue policy and actual tool use.

### `compile_latex.py` and `latex_render.py`

Render structured native LaTeX and compile through Tectonic, XeLaTeX, LuaLaTeX, or pdfLaTeX with biber/BibTeX support, repeated passes, PDF output, and machine-readable error/warning findings.

### `audit_data_integrity.py`

Audits one CSV or a dataset manifest for hashes, missingness, duplicates, numeric validity, and declared key integrity.

### `run_reviewer_team.py` and `vision_figure_audit.py`

Run optional consent-gated independent reviewer roles/editor synthesis and semantic figure inspection through compatible external model endpoints.

## Reference Files

| File | Purpose |
|---|---|
| `SKILL.md` | Codex-facing instruction and trigger metadata |
| `QUICKSTART.md` | concise installation, validation, project initialization, and first-run guide |
| `VERSION` | canonical package version |
| `CHANGELOG.md` | release and update history |
| `CITATION.cff` | machine-readable software citation metadata |
| `VALIDATION.md` | research-software maturity, tested scope, and explicit non-claims |
| `CONTRIBUTING.md` | contribution, scientific-boundary, privacy, and test requirements |
| `SECURITY.md` | vulnerability reporting and external-service security boundaries |
| `NOTICE.md` | third-party context and non-endorsement notice |
| `GITHUB_READINESS.md` | public release checklist |
| `references/author-profile.md` | generalized public maintainer profile and domain fit |
| `references/provenance-and-attribution.md` | external influences, attribution boundaries, license notes, claim discipline |
| `references/upstream-repo-synthesis.md` | comparison and clean-room synthesis plan for upstream research-skill repos |
| `references/individual-skill-equivalents.md` | capability-group mapping, executable boundaries, and non-parity statement |
| `references/capability-claims-audit.md` | audit of overstated, ambiguous, and corrected public claims |
| `references/workflow-terminology.md` | canonical W/S/G/D numbering and Stage 13 clarification |
| `references/claim-provenance-v3.md` | flagship manuscript-to-source ledger, graph, metrics, workflow, and boundaries |
| `references/claim-evidence-graph-capability-audit.md` | gap analysis before v3, implemented controls, and remaining validation needs |
| `references/claim-integrity-v2.md` | semantic locator, subclaim, negative-constraint, uncited-assertion, and calibration contract |
| `references/deep-research-v2.md` | supported effect sizes, RoB 2/ROBINS-I, GRADE, sensitivity, and bias-analysis boundaries |
| `references/reviewer-v2.md` | dynamic panel, scope enforcement, concession, and cross-model handoff contract |
| `references/deep-research-module.md` | eight modes, protocol/search/screening gates, deduplication, contradictions, monitoring, and evidence handoff |
| `references/systematic-review-meta-analysis.md` | PRISMA, risk-of-bias, synthesis, and meta-analysis gates |
| `references/paper-writing-module.md` | eleven graph-gated manuscript modes and revision discipline |
| `references/latex-formatting.md` | native/Pandoc LaTeX profiles, compilation, bibliography, validation, and final inspection |
| `references/reviewer-module.md` | reviewer roles, six modes, blind precommitment, sprint contract, synthesis, re-review, trajectory, and calibration |
| `references/integrity-pipeline-module.md` | executable state machine, stage artifacts, and mandatory integrity gates |
| `references/citation-integrity-module.md` | citation existence and local claim-faithfulness verification |
| `references/experiment-and-figure-integrity.md` | experiment locks and figure/table lineage |
| `references/cross-model-verification.md` | consent-gated independent model review boundary |
| `references/graphical-abstract-module.md` | evidence-safe graphical abstract workflow |
| `references/project-pipeline-package.md` | mandatory per-study project package, data provenance, process record, and AI memo contract |
| `references/research-operating-model.md` | consolidated SART modes, gates, and output discipline |
| `references/material-passport.md` | cross-session continuity record for long-running projects |
| `references/versioning-and-update-log.md` | versioning rules and update procedure |
| `references/codex-app-usage-guide.md` | end-to-end Codex app installation and workflow runbook |
| `references/sart-research-graph-workflow.md` | full workflow and stage gates |
| `references/scientific-anti-slop-writing.md` | scientific prose cleanup pass adapted from anti-AI-slop writing principles |
| `references/claim-taxonomy.md` | claim types, statuses, confidence labels |
| `references/graph-schema.md` | graph JSON schema, node types, edge types |
| `references/citation-provenance-rules.md` | source hierarchy and writing guardrails |
| `references/docling-ingestion.md` | optional Docling ingestion adapter |
| `references/html-anything-export-patterns.md` | HTML export principles adapted from `nexu-io/html-anything` |
| `references/obsidian-export-format.md` | Markdown note format for Obsidian-style exports |
| `suite/` | explicit router, deep-research, graph, writing, reviewer, and integrity contracts |
| `shared/` | router registry, JSON Schemas, and reusable templates |
| `scripts/validate_public_package.py` | release audit for metadata, version consistency, local links, and personal paths |

## Typical Codex Prompts

Start a new research project:

```text
Use $sart-research-graph-workflow to set up a reusable research graph workflow for this project. Start with intake and define the project folder structure.
```

Build graph from crosswalks:

```text
Use $sart-research-graph-workflow to build a research graph from all citation_crosswalk_*.md files in this project, then export Mermaid and Obsidian notes.
```

Start a specific study with Zotero/BibTeX metadata:

```text
Use $sart-research-graph-workflow to ingest my BibTeX or CSL JSON library, build Paper nodes, then merge them with the citation crosswalk graph for this study.
```

Prepare a Discussion:

```text
Use $sart-research-graph-workflow with $research-claim-crosswalk and $research-paper-writing to turn the verified claims into a Discussion section. Do not introduce unsupported claims.
```

Polish a verified section:

```text
Use $sart-research-graph-workflow to run the SART Scientific Anti-Slop Writing Pass on this drafted section. Remove AI-like filler and formulaic prose while preserving citations, caveats, uncertainty language, and claim-evidence alignment. Produce a separate revised draft and Markdown comparison table. Do not replace the original unless I explicitly approve.
```

Normalize source PDFs/DOCX:

```text
Use $sart-research-graph-workflow to ingest the source documents with Docling, then identify candidate claims for the literature review.
```

## Quality Checklist

Before writing:

- [ ] Research question is explicit.
- [ ] Scope and exclusion criteria are defined.
- [ ] Sources are organized.
- [ ] Important documents are normalized or manually reviewed.
- [ ] Major claims have stable IDs.
- [ ] Crosswalk files include source locations.
- [ ] Mechanistic claims include caveats.
- [ ] Graph JSON is generated.
- [ ] Provenance validation passes.
- [ ] Mermaid or Obsidian export has been reviewed.
- [ ] Browser-viewable HTML graph has been reviewed when visual inspection is needed.

Before final manuscript revision:

- [ ] Unsupported claims are removed or weakened.
- [ ] Study-result claims are supported by internal data/code.
- [ ] Literature claims are supported by sources with locations.
- [ ] Contradictory evidence is represented.
- [ ] Each paragraph has a role.
- [ ] AI-like filler, vague declaratives, formulaic contrasts, and empty intensifiers are removed.
- [ ] Scientific caveats and technical qualifiers are preserved.
- [ ] Anti-slop revisions are reviewed in a separate draft and comparison file before replacing any source text.
- [ ] Citations follow the target journal style.

## Limitations

This skill does not replace expert scientific judgment. It improves structure, provenance, and writing discipline.

The claims in this README and the skill instructions are workflow-design claims, not scientific findings. For example, the workflow claims that evidence crosswalks and graph provenance improve auditability; it does not claim that graph metadata, citation counts, or automated extraction prove scientific truth.

Known limitations:

- Markdown table parsing is intentionally simple.
- Complex PDF conversion still requires manual inspection.
- Docling output can lose or alter layout for difficult PDFs.
- Graph generation depends on crosswalk quality.
- OpenAlex/Semantic Scholar enrichment depends on public API availability, identifiers, rate limits, and metadata quality.
- BibTeX parsing is dependency-free and handles common Zotero/Better BibTeX exports, but unusual nested macros may need manual cleanup.
- External projects listed under provenance are credited as influences or optional integrations only. They should not be described as bundled components unless installed separately by the user.
- The legacy `systematic_review.py` accepts already-derived effects and standard errors. Deep Research v2 derives only documented parallel-group continuous and binary effects; clustered, crossover, paired, survival, diagnostic-accuracy, multilevel, and dependent-effect designs require validated specialist methods.
- DerSimonian-Laird, leave-one-out, risk-exclusion, funnel, and Egger outputs are diagnostic summaries, not proof that a model is appropriate or that publication bias exists. Egger is omitted when fewer than ten studies are available.
- Legacy claim-faithfulness lexical scoring is triage. Claim Integrity v2 reaches a semantic verdict only from a validated human or explicitly consented model judgment tied to an exact locator excerpt.
- Candidate subclaims and candidate uncited assertions are review queues; they are not automatically accepted claims or final citation findings. Final integrity requires every detected uncited-assertion candidate to have an accountable disposition.
- The bundled calibration gold set is synthetic and tests plumbing only. Operational acceptance requires a representative, domain-labeled set and the documented false-negative/false-positive thresholds.
- Figure/table fidelity verifies lineage and graph links; rendered interpretation still requires expert or optional vision-model inspection.
- Cross-model verification sends selected content to an external provider and therefore requires explicit consent.
- DOCX conversion requires a separately installed Pandoc runtime. Native PDF output requires an installed TeX engine and the document class/packages selected by the profile.
- Reviewer-team and vision outputs depend on external model capability and are advisory even when every call completes.
- Reviewer scope enforcement is limited to SART commands that invoke `review_scope_guard.py`; it does not sandbox arbitrary shell commands, Codex actions, or third-party tools.
- Cross-model agreement is not consensus truth. Divergent decisions are preserved and escalated to the accountable owner rather than averaged.
- Data-integrity checks detect declared structural problems but cannot establish authenticity, causal validity, or freedom from selective reporting.

## Suggested Next Improvements

Useful future extensions:

1. Add graph diffing across manuscript revisions.
2. Add DOI/citekey duplicate clustering across bibliography formats.
3. Add validated clustered, crossover, paired, survival, diagnostic-accuracy, multilevel, and dependent-effect synthesis adapters.
4. Add an optional offline Cytoscape asset bundle.
5. Add offline local-model reviewer and vision adapters.

## Maintenance Notes

Validate the skill after edits:

```bash
python "$env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py" ^
  "$skill"
```

Compile scripts and run tests:

```bash
python -m compileall -q "$skill\scripts"
python -m unittest discover -s "$skill\tests" -v
```

## Current Status

Implemented:

- Mandatory per-study project package scaffold.
- AI recommendation memo and process record contract.
- Abstract/graphical abstract package folders.
- Venue template package folders.
- Project-specific reference package folders.
- Codex skill metadata and instruction file.
- Generalized public maintainer profile and professional domain positioning.
- Provenance/attribution file for external influences and license boundaries.
- SART workflow reference.
- Claim taxonomy.
- Graph schema.
- Citation provenance rules.
- Scientific anti-slop writing pass.
- Optional Docling ingestion adapter.
- BibTeX ingestion.
- CSL JSON/Zotero ingestion.
- OpenAlex/Semantic Scholar enrichment.
- Obsidian export format.
- Graph builder from citation crosswalk Markdown.
- Mermaid export.
- Cytoscape JSON export.
- Obsidian-style Markdown export.
- Cytoscape HTML graph viewer.
- Obsidian-style notes HTML viewer.
- Provenance validator.
- Public synthetic study example for graph/export smoke testing.
- Synthetic LaTeX example with metadata, citation, mathematics, table, bibliography, and PDF-build coverage.
- Synthetic Deep Research/Reviewer example covering protocol audit, contradiction inventory, sprint contract, synthesis, dissent, and score trajectory.
- Optional dependency list for Docling and YAML-oriented local manifests.
- Version file and changelog.
- Upstream repo synthesis reference.
- Capability-group mapping with explicit non-parity boundaries.
- Deep research module.
- Paper writing module.
- Reviewer module.
- Integrity pipeline module.
- Graphical abstract module and export script.
- Candidate claim extraction from normalized Markdown.
- Research operating model and Material Passport reference.
- Eight-mode deep-research contract.
- Legacy PRISMA/declared-effect summary plus Deep Research v2 effect-size, RoB 2/ROBINS-I, GRADE, sensitivity, and eligible publication-bias analyses.
- Eleven academic-paper modes.
- Dynamic reviewer panel preparation, re-review, concession, synthesis, and calibration engine.
- Enforced pipeline state machine and mandatory approval gates.
- Crossref/OpenAlex/Semantic Scholar/arXiv citation existence verification and cache.
- Legacy locator/lexical claim triage plus Claim Integrity v2 semantic locator, subclaim, negative-constraint, uncited-assertion, and calibration workflows.
- Claim Provenance v3 statement anchoring, citation-act modeling, multi-source/counter-evidence links, exact-span ledger, source identity/status checks, end-to-end traceability metrics, and canonical browser graph.
- Experiment provenance and reproducibility locks.
- Figure/table lineage and claim-link verification.
- Consent-gated cross-model verification with canonical blind handoff and divergence preservation.
- Unit tests and GitHub Actions CI.
- Backward-compatible suite router and five specialist component contracts.
- Shared router registry, JSON Schemas, gates, and templates.
- Structured cross-component handoff manifests.
- Markdown/LaTeX and optional Pandoc DOCX/PDF formatting with run logs.
- Venue-policy-linked disclosure generator.
- Dataset-manifest integrity audit and conditional final data gate.
- Consent-gated independent reviewer runtime and editor synthesis.
- Consent-gated semantic vision figure audit.
- Native and optional Pandoc LaTeX conversion with six venue/class profiles.
- Tectonic/XeLaTeX/LuaLaTeX/pdfLaTeX compilation, biber/BibTeX orchestration, and build-log integrity reports.
- Deep Research protocol/search/screening gate, auditable deduplication, contradiction inventory, and literature monitoring.
- Reviewer sprint contract, paper-blind precommitment, deterministic synthesis, score trajectory, and extended calibration.
- Canonical W/S/G/D terminology registry preventing directory numbers from being reported as pipeline stages.
- Reviewer v2 script-level write scope and evidence-required concession protocol.

Future optional enhancements:

- Standalone React/Cytoscape UI remains optional because the current Cytoscape HTML viewer already provides browser interaction.

## Citation and Governance

Use [CITATION.cff](CITATION.cff) for machine-readable software citation metadata. A persistent identifier is intentionally not shown until a repository release is archived by a DOI-issuing service.

Contributions should follow [CONTRIBUTING.md](CONTRIBUTING.md). Report sensitive vulnerabilities through the private process described in [SECURITY.md](SECURITY.md), not through a public issue. Release maturity and test boundaries are documented in [VALIDATION.md](VALIDATION.md).

The source code and original documentation in this repository are released under the [MIT License](LICENSE). Separately installed software, web services, standards, and upstream projects retain their own licenses and terms; see [NOTICE.md](NOTICE.md) and [references/provenance-and-attribution.md](references/provenance-and-attribution.md).
