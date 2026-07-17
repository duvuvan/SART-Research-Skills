# Quick Start

This guide creates a new SART research project and verifies the local skill package. For the full operating contract, read `SKILL.md` and `references/project-pipeline-package.md`.

## Requirements

- Codex app or Codex CLI with local skill support.
- Python 3.10, 3.11, or 3.12.
- Optional: Docling for document normalization, Pandoc for DOCX conversion, and a TeX engine for compiled PDF output.

Core graph, integrity, review-control, and test scripts use the Python standard library.

## Install

Place the repository at:

```text
<CODEX_HOME>/skills/sart-research-graph-workflow
```

On a default Windows installation, `<CODEX_HOME>` is commonly `%USERPROFILE%\.codex`.

## Validate

```powershell
$skill = "$env:USERPROFILE\.codex\skills\sart-research-graph-workflow"

python "$env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py" $skill
python "$skill\scripts\validate_public_package.py" --root $skill
python -m unittest discover -s "$skill\tests" -v
```

## Create A Study

```powershell
$project = "<workspace>\my-study"

python "$skill\scripts\init_sart_project.py" `
  --project-root $project `
  --title "My Study Title" `
  --version "v0.1" `
  --skill-version "2.9.0"
```

Then invoke Codex:

```text
Use $sart-research-graph-workflow to inspect this project, report the current SART stage and gate, and complete intake without advancing until the research question, scope, inclusion criteria, exclusions, and evidence boundary are explicit.
```

## First Integrity Check

After claims and source crosswalks exist:

```text
Use $sart-research-graph-workflow to run the two-pass Claim Integrity v2 workflow, preserve the locator excerpts and hashes, and stop for approval of candidate subclaims before semantic adjudication.
```

After semantic adjudication, bind the current manuscript to the verified evidence:

```text
Use $sart-research-graph-workflow to run Claim Provenance v3, verify citation identity and placement, build the statement-to-source ledger and browser graph, and report every chain that is not end-to-end traceable.
```

Do not treat a passing script as proof that a scientific interpretation, risk-of-bias judgment, or meta-analytic model is correct. The documented human and specialist review boundaries still apply.
