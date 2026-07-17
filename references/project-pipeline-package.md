# SART Project Pipeline Package

Use this reference whenever a new study, manuscript, review, or research topic starts. Every research run should live in its own project/pipeline folder.

## Purpose

The project package is the evidence and reproducibility record that a reviewer, editor, auditor, collaborator, or future AI agent may ask for later.

The package must preserve:

- raw data;
- downloaded/scraped data;
- data provenance and scraping method;
- cleaning and analysis code;
- figures and tables;
- source evidence;
- claim-source crosswalks;
- AI analysis memos and recommendation rationale;
- manuscript drafts and revisions;
- integrity/review records;
- final submission materials;
- supplementary information.

## Required Folder Structure

The numeric prefixes are directory indexes `D00-D13`, not workflow stages. `03_Stage1_Research` is a legacy-compatible directory name, and `13_Project_References` is directory `D13`, not Stage 13. Machine stages are `S0-S10`; quality gates are `G0-G7`.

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

Claim Integrity v2 records belong under `05_Integrity/claim_integrity_v2/`. Claim Provenance v3 manuscript maps and canonical ledgers belong under `05_Integrity/claim_provenance_v3/`, with the browser graph under `05_Integrity/graph/`. Deep Research v2 records belong under `03_Stage1_Research/systematic_review/v2/`. Dynamic-panel, concession, and cross-model handoff records belong under `06_Review/` and `08_ProcessRecord/handoffs/`.

## Folder Contracts

### `00_Submission_Package_[version]/`

Use for submission-ready bundles.

Minimum contents:

- `submission_checklist.md`
- `cover_letter.md` or placeholder
- `manuscript_final.*`
- `figures_final/`
- `supplementary_final/`
- `response_to_reviewers.md` when applicable
- `package_manifest.md`

### `01_Data/`

Use for everything related to data provenance and computation.

Recommended structure:

```text
01_Data/
  raw/
  scraped/
  processed/
  external/
  code/
  outputs/
  data_dictionary.md
  data_provenance_log.md
  scraping_log.md
  analysis_environment.md
  data_integrity_manifest.json
```

Requirements:

- Never overwrite raw data.
- Store scraping scripts or API query details.
- Record download date, URL/API, access date, filters, credentials status, and license/terms notes.
- Store data cleaning and analysis scripts in `code/`.
- Record Python/R/package versions where practical.
- Declare datasets, key columns, and numeric columns in the integrity manifest and retain the generated audit report.

### `02_Figures/`

Use for all generated visual artifacts.

Recommended structure:

```text
02_Figures/
  source/
  generated/
  graphical_abstract/
  figure_captions.md
  figure_provenance.md
```

Requirements:

- Every figure should link to data/code that generated it.
- Graphical abstract files should include provenance notes.

### `03_Stage1_Research/`

Use for intake, search strategy, literature matrix, source evidence, and research notes.

Recommended contents:

- `research_question.md`
- `scope.md`
- `inclusion_exclusion.md`
- `search_strategy.md`
- `literature_matrix.md`
- `evidence_gap_log.md`
- `source_inventory.md`
- `prisma_lite_screening.md` when relevant
- `systematic_review/protocol.md`, `search_log.csv`, `screening.csv`, and passing `protocol_audit.json` for systematic reviews
- `contradiction_inventory.json` and literature-monitor outputs when evidence changes over time

### `04_Draft/`

Use for manuscript drafts and section-level writing.

Recommended contents:

- `draft_v0.md`
- section drafts;
- outlines;
- claim maps;
- anti-slop drafts;
- comparison/audit files.

Do not overwrite prior drafts without preserving versions.

### `05_Integrity/`

Use for claim-source checks, graph validation, citation verification, and final integrity checks.

Recommended contents:

- `citation_crosswalk_*.md`
- `research_graph.json`
- `argument_graph.mmd`
- `cytoscape.json`
- `research_graph.html`
- `graph_provenance_report.md`
- `integrity_check_stage2_5.md`
- `integrity_check_final.md`
- `experiment_manifest.json` and reproducibility locks when experiments are declared
- `figure_table_manifest.json` and fidelity report when visual/table artifacts are declared
- `reports/data_integrity.json` when project data files exist
- `reports/citation_verification.json` and `reports/claim_faithfulness.json`

### `06_Review/`

Use for peer review, simulated review, supervisor comments, reviewer response, and re-review.

Recommended contents:

- `reviewer_comments_original.md`
- `review_report.md`
- `reviewer_issue_map.md`
- `review_sprint_contract.json`
- paper-blind reviewer precommitments and paper-visible reports
- `editorial_synthesis.json`
- `review_score_trajectory.csv` and trajectory report
- `revision_plan.md`
- `response_to_reviewers_draft.md`
- `re_review_report.md`

### `07_Final/`

Use for final accepted/approved materials before packaging.

Recommended contents:

- `manuscript_final.md`
- `manuscript_final.docx` or generated format if available
- `figures_final/`
- `tables_final/`
- `graphical_abstract_final.*`
- `final_claim_map.md`

### `08_ProcessRecord/`

Use for chronological workflow record and reproducibility notes.

Recommended contents:

- `project_sart_passport.md`
- `process_log.md`
- `decision_log.md`
- `version_log.md`
- `tool_run_log.md`
- `environment_log.md`
- `pipeline_state.json`
- `handoffs/` containing schema-backed suite handoffs

Every important Codex/AI action should be summarized here.

### `09_Analysis_Memo/`

Use for AI and human analytical memos.

Required behavior:

- Every AI recommendation must be recorded with rationale.
- Distinguish observation, inference, recommendation, and uncertainty.
- State what evidence was used.
- State what could change the recommendation.

Recommended files:

- `ai_recommendation_log.md`
- `analysis_memo_YYYYMMDD.md`
- `assumption_register.md`
- `risk_register.md`

### `10_Supplementary/`

Use for supplementary information and appendices.

Recommended contents:

- `disclosure_record.json`
- `disclosure_draft.md`

- SI draft;
- methods appendix;
- data/code availability statement;
- extended tables;
- extended figures;
- reviewer-requested appendices.

### `11_Abstract_GraphicalAbstract/`

Use for abstract variants and graphical abstract materials.

Recommended structure:

```text
11_Abstract_GraphicalAbstract/
  abstract_versions/
  graphical_abstract/
  visual_assets/
  abstract_requirements.md
  graphical_abstract_provenance.md
```

Recommended contents:

- structured abstract;
- unstructured abstract;
- conference abstract;
- journal-specific abstract variants;
- graphical abstract HTML/SVG/PNG/PPTX drafts;
- visual provenance notes;
- claim-source check for abstract statements.

### `12_Templates/`

Use for journal, conference, funder, institution, or preprint templates.

Recommended structure:

```text
12_Templates/
  journal/
  conference/
  cover_letter/
  response_to_reviewers/
  graphical_abstract/
  template_inventory.md
```

Requirements:

- Record the venue/source and download date for every template.
- Preserve original template files when redistribution is allowed.
- If templates are copyrighted or not redistributable, store only a local note or link unless permitted.
- Keep filled submission files separate from blank templates.

### `13_Project_References/`

Use for references specific to this project.

Recommended structure:

```text
13_Project_References/
  bibliography/
  pdfs/
  notes/
  standards/
  regulations/
  reference_exports/
  reference_inventory.md
  citation_style_notes.md
```

Recommended contents:

- `.bib` files;
- CSL JSON/Zotero exports;
- PDF/source notes if redistribution is permitted;
- local reading notes;
- reference inventory;
- citation style requirements;
- source-access limitations.

## AI Recommendation Memo Format

Every AI recommendation should be recorded like this:

```markdown
## Recommendation ID: REC-YYYYMMDD-001

- Date/time:
- Agent/tool:
- Workflow stage:
- Recommendation:
- Evidence used:
- Analysis:
- Assumptions:
- Uncertainty:
- Risks:
- Alternatives considered:
- User decision:
- Follow-up action:
```

## Initialization Script

Use:

```powershell
python "<skill>\scripts\init_sart_project.py" `
  --project-root "<workspace>\my-study" `
  --title "My Study Title" `
  --version "v0.1"
```

The script creates the folder structure, starter logs, Material Passport, and README files.

## Traceability Utility Scripts

Use `record_data_acquisition.py` whenever a data file, scraped record, API export, or external dataset is added to the project package:

```powershell
python "<skill>\scripts\record_data_acquisition.py" `
  --project-root "<workspace>\my-study" `
  --kind "raw" `
  --source "Laboratory worksheet export" `
  --method "Manual export from controlled system" `
  --local-file "<source-file>" `
  --notes "Original file copied without transformation."
```

Use `record_ai_recommendation.py` whenever Codex or another AI agent recommends a research decision that may affect methods, interpretation, writing, review response, or visual presentation:

```powershell
python "<skill>\scripts\record_ai_recommendation.py" `
  --project-root "<workspace>\my-study" `
  --stage "writing-handoff" `
  --recommendation "Move this claim from Results to Discussion and add caveat." `
  --evidence "05_Integrity/crosswalks/citation_crosswalk_results.md; 05_Integrity/graph/research_graph.json" `
  --user-decision "Pending user review"
```
