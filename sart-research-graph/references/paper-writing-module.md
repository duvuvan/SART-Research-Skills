# Academic Paper Module

## Eleven Modes

| Mode | Deliverable | Required gate |
|---|---|---|
| `full` | Complete evidence-grounded manuscript draft | Graph gate passed |
| `plan` | Section plan, argument roles, claim allocation | Research frame approved |
| `outline-only` | Detailed outline and evidence map | Claim inventory exists |
| `revision` | Separate revised draft, change audit, response table | Original preserved |
| `revision-coach` | Prioritized roadmap and response skeleton | Reviewer comments parsed |
| `abstract-only` | Structured/unstructured abstract variants and keywords | Results locked |
| `lit-review` | Literature-review manuscript or section | Screening/synthesis traceable |
| `format-convert` | Venue-formatted MD/DOCX/LaTeX/PDF package | Target template recorded |
| `citation-check` | Citation existence and claim-faithfulness reports | Source identifiers/locators available |
| `disclosure` | Venue-specific AI/data/code/conflict disclosures | Actual use log reviewed |
| `rebuttal-audit` | Coverage and risk audit of an existing rebuttal | Comments and rebuttal supplied |

## Generator-Evaluator Contract

For every drafted section record purpose, paragraph roles, allowed claim IDs, excluded claims, mandatory caveats and evidence locations. Draft generation and evaluation must be separate passes. Evaluation checks claim strength, unsupported transitions, numerical consistency, citation placement, limitation preservation and venue requirements.

## Revision Rule

Never overwrite the original. Produce `*_proposed.md` plus a comparison table containing original text, proposed text, change category, rationale, affected claim IDs, citation impact and approval status. Apply only user-approved changes.

## Format Conversion

Formatting is not complete until the rendered output is inspected. Preserve source files, command line, tool versions, template/license record and output. Bibliography conversion must not silently invent missing fields. For LaTeX, use `references/latex-formatting.md`, `format_manuscript.py`, and `compile_latex.py`; retain the build report as an integrity artifact.
