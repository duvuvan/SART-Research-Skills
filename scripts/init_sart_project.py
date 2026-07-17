#!/usr/bin/env python3
"""Initialize a reviewer-ready SART research project folder."""

from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path


ROOT_FOLDERS = [
    "01_Data/raw",
    "01_Data/scraped",
    "01_Data/processed",
    "01_Data/external",
    "01_Data/code",
    "01_Data/outputs",
    "02_Figures/source",
    "02_Figures/generated",
    "02_Figures/graphical_abstract",
    "03_Stage1_Research/sources",
    "03_Stage1_Research/notes",
    "03_Stage1_Research/systematic_review",
    "03_Stage1_Research/systematic_review/v2",
    "04_Draft/sections",
    "04_Draft/revisions",
    "05_Integrity/crosswalks",
    "05_Integrity/graph",
    "05_Integrity/reports",
    "05_Integrity/locks",
    "05_Integrity/claim_integrity_v2",
    "05_Integrity/claim_provenance_v3",
    "06_Review/comments",
    "06_Review/reports",
    "06_Review/cross_model",
    "07_Final/figures_final",
    "07_Final/tables_final",
    "07_Final/latex_build",
    "08_ProcessRecord",
    "08_ProcessRecord/handoffs",
    "09_Analysis_Memo",
    "10_Supplementary/tables",
    "10_Supplementary/figures",
    "11_Abstract_GraphicalAbstract/abstract_versions",
    "11_Abstract_GraphicalAbstract/graphical_abstract",
    "11_Abstract_GraphicalAbstract/visual_assets",
    "12_Templates/journal",
    "12_Templates/conference",
    "12_Templates/cover_letter",
    "12_Templates/response_to_reviewers",
    "12_Templates/graphical_abstract",
    "12_Templates/latex",
    "13_Project_References/bibliography",
    "13_Project_References/pdfs",
    "13_Project_References/notes",
    "13_Project_References/standards",
    "13_Project_References/regulations",
    "13_Project_References/reference_exports",
]


def safe_version(version: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", version.strip() or "v0.1")
    return cleaned.strip("_") or "v0.1"


def write_if_missing(path: Path, text: str) -> None:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, help="Output project folder")
    parser.add_argument("--title", default="", help="Study title")
    parser.add_argument("--version", default="v0.1", help="Submission/package version label")
    parser.add_argument("--skill-version", default="", help="SART skill version")
    args = parser.parse_args()

    root = Path(args.project_root)
    version = safe_version(args.version)
    title = args.title or root.name
    today = dt.date.today().isoformat()
    skill_version = args.skill_version or "unknown"

    folders = [f"00_Submission_Package_{version}", *ROOT_FOLDERS]
    for folder in folders:
        (root / folder).mkdir(parents=True, exist_ok=True)

    write_if_missing(
        root / "README.md",
        f"""# {title}

SART research project package initialized on {today}.

This project folder is designed to preserve raw data, scraping methods, analysis code, evidence, AI analysis memos, integrity checks, review records, final submission materials, and supplementary information.

The numeric prefixes below are directory-order indexes (D00-D13), not workflow stage numbers. In particular, 13_Project_References is directory D13, not "Stage 13". Pipeline stages use stable IDs S0-S10; quality gates use G0-G7.

## Folder Structure

- `00_Submission_Package_{version}/`
- `01_Data/`
- `02_Figures/`
- `03_Stage1_Research/`
- `04_Draft/`
- `05_Integrity/`
- `06_Review/`
- `07_Final/`
- `08_ProcessRecord/`
- `09_Analysis_Memo/`
- `10_Supplementary/`
- `11_Abstract_GraphicalAbstract/`
- `12_Templates/`
- `13_Project_References/`
""",
    )

    write_if_missing(root / "01_Data/data_dictionary.md", "# Data Dictionary\n\n| field | meaning | unit | source | notes |\n|---|---|---|---|---|\n")
    write_if_missing(root / "01_Data/data_provenance_log.md", "# Data Provenance Log\n\n| data_id | file/path | source | acquisition date | method | license/terms | notes |\n|---|---|---|---|---|---|---|\n")
    write_if_missing(root / "01_Data/scraping_log.md", "# Scraping / Download Log\n\n| run_id | date | URL/API/source | script/query | filters | output file | terms/robots note | notes |\n|---|---|---|---|---|---|---|---|\n")
    write_if_missing(root / "01_Data/analysis_environment.md", "# Analysis Environment\n\n- OS:\n- Python/R version:\n- Package manager:\n- Key packages:\n- Random seeds:\n- Reproducibility notes:\n")
    write_if_missing(root / "01_Data/data_integrity_manifest.json", '{\n  "schema": "sart-data-integrity-manifest-v1",\n  "datasets": []\n}\n')

    write_if_missing(root / "02_Figures/figure_captions.md", "# Figure Captions\n\n| figure | caption | data source | code source | status |\n|---|---|---|---|---|\n")
    write_if_missing(root / "02_Figures/figure_provenance.md", "# Figure Provenance\n\n| figure | generated from | script | parameters | reviewer notes |\n|---|---|---|---|---|\n")

    write_if_missing(root / "03_Stage1_Research/research_question.md", f"# Research Question\n\nTitle: {title}\n\nResearch question:\n\nScope:\n\nExclusions:\n")
    write_if_missing(root / "03_Stage1_Research/scope.md", "# Scope\n\n## In scope\n\n## Out of scope\n")
    write_if_missing(root / "03_Stage1_Research/inclusion_exclusion.md", "# Inclusion / Exclusion Criteria\n\n| criterion | include/exclude | rationale |\n|---|---|---|\n")
    write_if_missing(root / "03_Stage1_Research/search_strategy.md", "# Search Strategy\n\n| database/source | query | date | results | notes |\n|---|---|---|---|---|\n")
    write_if_missing(root / "03_Stage1_Research/literature_matrix.md", "# Literature Matrix\n\n| source_id | citation/key | study type | method/data | main claim | evidence strength | caveat | graph role |\n|---|---|---|---|---|---|---|---|\n")
    write_if_missing(root / "03_Stage1_Research/evidence_gap_log.md", "# Evidence Gap Log\n\n| gap_id | claim/topic | missing evidence | risk | action |\n|---|---|---|---|---|\n")
    write_if_missing(root / "03_Stage1_Research/source_inventory.md", "# Source Inventory\n\n| source_id | file/path/url | type | status | notes |\n|---|---|---|---|---|\n")
    write_if_missing(root / "03_Stage1_Research/prisma_lite_screening.md", "# PRISMA-Lite Screening\n\n| record_id | title | database | screening_stage | exclusion_reason | graph_candidate |\n|---|---|---|---|---|---|\n")
    write_if_missing(root / "03_Stage1_Research/systematic_review/search_log.csv", "database,query,date,results,export_file,notes\n")
    write_if_missing(root / "03_Stage1_Research/systematic_review/screening.csv", "record_id,title,doi,database,query,screening_stage,duplicate,included,exclusion_reason,reviewer_note\n")
    write_if_missing(root / "03_Stage1_Research/systematic_review/risk_of_bias.csv", "study_id,selection,performance,detection,attrition,reporting,other,overall,notes\n")
    write_if_missing(root / "03_Stage1_Research/systematic_review/effect_sizes.csv", "study_id,effect,se,effect_scale,subgroup,notes\n")
    write_if_missing(root / "03_Stage1_Research/systematic_review/v2/raw_effects.csv", "study_id,analysis_id,outcome_id,design,measure,n_treat,mean_treat,sd_treat,n_control,mean_control,sd_control,events_treat,events_control,subgroup,rob_overall,notes\n")
    write_if_missing(root / "03_Stage1_Research/systematic_review/v2/risk_of_bias_long.csv", "study_id,tool,domain,judgment,rationale,locator,source_id\n")
    write_if_missing(root / "03_Stage1_Research/systematic_review/v2/grade_outcomes.csv", "outcome_id,study_design,risk_of_bias,inconsistency,indirectness,imprecision,publication_bias,large_effect,dose_response,residual_confounding,rationale,source_ids\n")
    write_if_missing(root / "03_Stage1_Research/systematic_review/v2/deep_research_audit.json", '{\n  "schema": "sart-deep-research-audit-v2",\n  "reports": {},\n  "valid": false,\n  "passed": false,\n  "status": "pending",\n  "limitations": "Pending declared-input validation and synthesis review."\n}\n')
    write_if_missing(root / "03_Stage1_Research/systematic_review/protocol.md", "# Systematic Review Protocol\n\n## Research Question\n\n## Registration\n\n## Deviations\n\n## Eligibility\n\n## Information Sources\n\n## Search\n\n## Selection Process\n\n## Data Collection\n\n## Data Items\n\n## Risk of Bias\n\n## Effect Measure\n\n## Synthesis\n\n## Reporting Bias\n\n## Certainty\n")
    write_if_missing(root / "03_Stage1_Research/systematic_review/protocol_audit.json", '{\n  "schema": "sart-deep-research-protocol-audit-v1",\n  "passed": false,\n  "status": "pending"\n}\n')
    write_if_missing(root / "03_Stage1_Research/contradiction_inventory.json", '{\n  "schema": "sart-contradiction-inventory-v1",\n  "records": []\n}\n')

    write_if_missing(root / "04_Draft/draft_v0.md", f"# Draft v0\n\nTitle: {title}\n")
    write_if_missing(root / "05_Integrity/graph_provenance_report.md", "# Graph Provenance Report\n\nStatus: pending\n")
    write_if_missing(root / "05_Integrity/reports/graph_provenance_report.json", '{\n  "schema": "sart-graph-provenance-report-v1",\n  "passed": false,\n  "status": "pending"\n}\n')
    write_if_missing(root / "05_Integrity/reports/citation_verification.json", '{\n  "schema": "sart-citation-verification-v2",\n  "records": [],\n  "summary": {},\n  "status": "pending"\n}\n')
    write_if_missing(root / "05_Integrity/reports/claim_faithfulness.json", '{\n  "schema": "sart-claim-faithfulness-audit-v1",\n  "records": [],\n  "summary": {"terminal_findings": 0},\n  "status": "pending"\n}\n')
    write_if_missing(root / "05_Integrity/experiment_manifest.json", '{\n  "schema": "sart-experiment-manifest-v1",\n  "declaration": "no_experiments_declared",\n  "experiments": []\n}\n')
    write_if_missing(root / "05_Integrity/figure_table_manifest.json", '{\n  "schema": "sart-figure-table-manifest-v1",\n  "artifacts": []\n}\n')
    write_if_missing(root / "05_Integrity/claim_integrity_v2/claims.json", '{\n  "schema": "sart-claim-set-v2",\n  "claims": []\n}\n')
    write_if_missing(root / "05_Integrity/claim_integrity_v2/semantic_judgments.json", '{\n  "schema": "sart-semantic-judgments-v2",\n  "judgments": []\n}\n')
    write_if_missing(root / "05_Integrity/claim_integrity_v2/uncited_assertion_dispositions.json", '{\n  "schema": "sart-uncited-assertion-dispositions-v2",\n  "judgments": []\n}\n')
    write_if_missing(root / "05_Integrity/claim_integrity_v2/claim_integrity_audit.json", '{\n  "schema": "sart-claim-integrity-audit-v2",\n  "require_semantic": true,\n  "records": [],\n  "uncited_assertions": [],\n  "terminal_findings": [],\n  "summary": {"atomic_units": 0, "semantic_coverage": 0, "terminal_findings": 0},\n  "passed": false,\n  "gate_ready": false,\n  "status": "pending"\n}\n')
    write_if_missing(root / "05_Integrity/claim_provenance_v3/manuscript_map.json", '{\n  "schema": "sart-manuscript-map-v3",\n  "sections": [],\n  "statements": [],\n  "summary": {},\n  "status": "pending"\n}\n')
    write_if_missing(root / "05_Integrity/claim_provenance_v3/claim_provenance_bundle.json", '{\n  "schema": "sart-claim-provenance-bundle-v3",\n  "ledger": [],\n  "metrics": {},\n  "findings": [],\n  "graph": {"schema": "sart-claim-provenance-graph-v3", "nodes": [], "edges": [], "metrics": {}},\n  "passed": false,\n  "gate_ready": false,\n  "status": "pending"\n}\n')
    write_if_missing(root / "05_Integrity/reports/final_integrity_approval.md", "# Final Integrity Approval\n\nStatus: pending\n\nApproved by:\n\nDate:\n\nOpen limitations:\n")
    write_if_missing(root / "06_Review/reviewer_comments_original.md", "# Reviewer Comments Original\n\n")
    write_if_missing(root / "06_Review/reviewer_calibration_gold.csv", "case_id,gold,predicted,score,confidence,notes\n")
    write_if_missing(root / "06_Review/review_score_trajectory.csv", "round,dimension,score,reviewer,notes\n")
    write_if_missing(root / "06_Review/review_failure_conditions.json", '[\n  {"id": "FC-P0", "severity": "P0", "minimum_count": 1, "reviewer_count": 1, "description": "Any submission-blocking finding"},\n  {"id": "FC-P1-CONSENSUS", "severity": "P1", "minimum_count": 2, "reviewer_count": 2, "description": "Major findings from at least two reviewers"}\n]\n')
    write_if_missing(root / "06_Review/reports/reviewer_issues.json", '{\n  "schema": "sart-review-issues-v1",\n  "issues": []\n}\n')
    write_if_missing(root / "06_Review/reports/review_manifest.json", '{\n  "schema": "sart-review-manifest-v2",\n  "personas": [],\n  "status": "pending"\n}\n')
    write_if_missing(root / "06_Review/reports/review_sprint_contract.json", '{\n  "schema": "sart-review-sprint-contract-v1",\n  "valid": false,\n  "status": "pending"\n}\n')
    write_if_missing(root / "06_Review/reports/editorial_synthesis.json", '{\n  "schema": "sart-editorial-synthesis-v1",\n  "panel_complete": false,\n  "status": "pending"\n}\n')
    write_if_missing(root / "06_Review/reports/dynamic_panel.json", '{\n  "schema": "sart-dynamic-review-panel-v2",\n  "roles": [],\n  "panel_size": 0,\n  "independence_required": true,\n  "read_only_reviewers": true,\n  "valid": false,\n  "status": "pending"\n}\n')
    write_if_missing(root / "06_Review/reports/concession_report.json", '{\n  "schema": "sart-review-concession-v2",\n  "records": [],\n  "passed": false,\n  "status": "pending",\n  "rule": "No finding is weakened without verified evidence."\n}\n')
    write_if_missing(root / "06_Review/review_scope_policy.json", '{\n  "schema": "sart-review-scope-policy-v2",\n  "allowed_write_roots": ["06_Review", "08_ProcessRecord/handoffs", "09_Analysis_Memo"],\n  "destructive_operations_allowed": false,\n  "manuscript_and_evidence_are_read_only": true,\n  "boundary": "Enforced by SART reviewer scripts in strict-scope mode; not a global Codex filesystem hook."\n}\n')
    write_if_missing(root / "07_Final/final_claim_map.md", "# Final Claim Map\n\n| claim_id | final text location | evidence source | status |\n|---|---|---|---|\n")

    write_if_missing(
        root / "08_ProcessRecord/project_sart_passport.md",
        f"""# SART Material Passport

## Project

- Title: {title}
- Research question:
- Target output:
- Current SART mode: intake
- Current pipeline stage: S0 intake
- Current gate: G0
- Last updated: {today}
- Skill version: {skill_version}
- Package version: {version}

## Source Inventory

| Source set | Path / file | Status | Notes |
|---|---|---|---|
| Raw data | `01_Data/raw/` | pending |  |
| Scraped data | `01_Data/scraped/` | pending |  |
| Bibliography |  | pending |  |
| Manuscript draft | `04_Draft/draft_v0.md` | initialized |  |
| Crosswalks | `05_Integrity/crosswalks/` | pending |  |

## Next Action

- Next SART mode: intake
- Next pipeline stage: S0 intake
- Next gate: G0
- Required user decision:
""",
    )
    write_if_missing(root / "08_ProcessRecord/process_log.md", f"# Process Log\n\n| date | stage | action | files/artifacts | actor | notes |\n|---|---|---|---|---|---|\n| {today} | initialization | created SART project package | folder scaffold | Codex |  |\n")
    write_if_missing(root / "08_ProcessRecord/decision_log.md", "# Decision Log\n\n| decision_id | date | decision | rationale | evidence | owner |\n|---|---|---|---|---|---|\n")
    write_if_missing(root / "08_ProcessRecord/version_log.md", "# Version Log\n\n| date | artifact | version | change | notes |\n|---|---|---|---|---|\n")
    write_if_missing(root / "08_ProcessRecord/tool_run_log.md", "# Tool Run Log\n\n| run_id | date | tool/script | command | input | output | status |\n|---|---|---|---|---|---|---|\n")
    write_if_missing(root / "08_ProcessRecord/environment_log.md", "# Environment Log\n\n| date | environment | versions | notes |\n|---|---|---|---|\n")
    write_if_missing(root / "08_ProcessRecord/pipeline_state.json", '{\n  "schema": "sart-pipeline-state-v1",\n  "current_stage": "intake",\n  "current_stage_id": "S0",\n  "stage_registry": "shared/stage_registry.json",\n  "history": []\n}\n')
    write_if_missing(root / "08_ProcessRecord/stage_terminology.md", "# Stage Terminology\n\n- Pipeline stages: S0-S10.\n- Quality gates: G0-G7.\n- Workflow instruction steps: W0-W10.\n- Directory indexes: D00-D13; these are not stages.\n- 13_Project_References means directory D13, not Stage 13.\n")

    write_if_missing(root / "09_Analysis_Memo/ai_recommendation_log.md", "# AI Recommendation Log\n\n| rec_id | date | stage | recommendation | evidence used | assumptions | uncertainty | user decision |\n|---|---|---|---|---|---|---|---|\n")
    write_if_missing(root / "09_Analysis_Memo/analysis_memo_template.md", "# Analysis Memo\n\n## Recommendation ID: REC-YYYYMMDD-001\n\n- Date/time:\n- Agent/tool:\n- Workflow stage:\n- Recommendation:\n- Evidence used:\n- Analysis:\n- Assumptions:\n- Uncertainty:\n- Risks:\n- Alternatives considered:\n- User decision:\n- Follow-up action:\n")
    write_if_missing(root / "09_Analysis_Memo/assumption_register.md", "# Assumption Register\n\n| assumption_id | assumption | basis | risk | status |\n|---|---|---|---|---|\n")
    write_if_missing(root / "09_Analysis_Memo/risk_register.md", "# Risk Register\n\n| risk_id | risk | affected claim/artifact | severity | mitigation |\n|---|---|---|---|---|\n")

    write_if_missing(root / "10_Supplementary/SI_draft.md", "# Supplementary Information Draft\n\n")
    write_if_missing(root / "10_Supplementary/data_code_availability.md", "# Data and Code Availability\n\n")
    write_if_missing(root / "10_Supplementary/disclosure_record.json", '{\n  "schema": "sart-disclosure-record-v1",\n  "venue": "",\n  "policy_url": "",\n  "ai_tools": [],\n  "uses": [],\n  "human_verification": [],\n  "content_not_sent": [],\n  "data_code_availability": "",\n  "conflicts": "",\n  "funding": ""\n}\n')
    write_if_missing(root / "11_Abstract_GraphicalAbstract/abstract_requirements.md", "# Abstract Requirements\n\n| venue | abstract type | word limit | structure | keywords | notes |\n|---|---|---|---|---|---|\n")
    write_if_missing(root / "11_Abstract_GraphicalAbstract/abstract_versions/abstract_v0.md", f"# Abstract v0\n\nTitle: {title}\n\n")
    write_if_missing(root / "11_Abstract_GraphicalAbstract/graphical_abstract_provenance.md", "# Graphical Abstract Provenance\n\n| version | file | source graph/crosswalk | visible claims | caveats | status |\n|---|---|---|---|---|---|\n")
    write_if_missing(root / "12_Templates/template_inventory.md", "# Template Inventory\n\n| template_id | venue/source | file/link | downloaded/accessed | redistribution allowed | notes |\n|---|---|---|---|---|---|\n")
    write_if_missing(root / "12_Templates/latex/latex_profile.md", "# LaTeX Profile\n\n- Profile: article\n- Document class: article\n- Engine: auto\n- Bibliography engine: auto\n- Citation style:\n- Venue template path:\n- Template license/redistribution terms:\n- Rendering review status: pending\n")
    write_if_missing(root / "12_Templates/response_to_reviewers/review_issue_template.json", '{\n  "schema": "sart-review-issues-v1",\n  "issues": [{\n    "issue_id": "R-001",\n    "reviewer": "method",\n    "severity": "P1",\n    "section": "Methods",\n    "claim_id": "",\n    "finding": "",\n    "evidence": "",\n    "recommended_action": "",\n    "status": "open",\n    "change_location": ""\n  }]\n}\n')
    write_if_missing(root / "13_Project_References/reference_inventory.md", "# Project Reference Inventory\n\n| ref_id | citation/key | file/link | type | access status | notes |\n|---|---|---|---|---|---|\n")
    write_if_missing(root / "13_Project_References/citation_style_notes.md", "# Citation Style Notes\n\n- Target venue:\n- Citation style:\n- Bibliography format:\n- Special requirements:\n")
    write_if_missing(root / f"00_Submission_Package_{version}/submission_checklist.md", "# Submission Checklist\n\n- [ ] Final manuscript\n- [ ] Final figures\n- [ ] Graphical abstract\n- [ ] Supplementary information\n- [ ] Data/code availability statement\n- [ ] Integrity check completed\n- [ ] Reviewer response included if applicable\n")
    write_if_missing(root / f"00_Submission_Package_{version}/package_manifest.md", "# Package Manifest\n\n| artifact | path | version | status | notes |\n|---|---|---|---|---|\n")

    print(f"Initialized SART project package: {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
