# Individual Skill Equivalents

Use this reference when positioning SART Research Graph Workflow as a Codex-native alternative to the individual skills in `duvuvan/SART-Research-Skills` and `Imbad0202/academic-research-skills`.

## Design Position

SART Research Graph Workflow v2.7.0 is not a file-by-file port of either upstream repository. It is a consolidated clean-room Codex suite that covers the same principal user-facing workflow groups through explicit component contracts, routing, modes, gates, deterministic scripts, and handoff artifacts.

The guiding rule:

```text
One Codex skill, multiple research operating modes, one evidence graph as the control plane.
```

## Coverage Matrix

| Upstream individual skill / component | Upstream purpose | SART v2.7 equivalent | SART upgrade |
|---|---|---|---|
| `sart-research-graph` | Evidence-governance graph layer, claim extraction, crosswalk verification, graph export, anti-slop pass | Native core workflow: `claim-audit`, `graph-build`, `final-integrity`, anti-slop comparison | Stronger Codex implementation: deterministic Python graph scripts, Cytoscape HTML viewer, Obsidian HTML viewer, project HTML bundle, OpenAlex/Semantic Scholar enrichment, Docling adapter, graphical abstract export |
| `deep-research` | Research question planning, literature search, Socratic guidance, systematic review, fact-check | Eight SART research modes plus `systematic_review.py` | Adds PRISMA accounting, RoB summary, meta-analysis output, and direct graph handoff |
| `academic-paper` | Paper drafting, outline, revision, abstract, literature review, format/citation support | Eleven writing modes in `paper-writing-module.md` | Graph-gated generation, separate evaluation, and approval-controlled revision |
| `academic-paper-reviewer` | Multi-perspective peer review, methodology/domain critique, re-review, calibration | Seven-role manifest plus `reviewer_engine.py` | Independent role outputs, verified re-review locations, and FNR/FPR calibration |
| `academic-pipeline` | End-to-end orchestrator with integrity gates, checkpoints, resume state, finalization | `pipeline_gate.py`, Material Passport, and integrity modules | Executable state transitions with mandatory approvals and stored history |
| `commands/ars-*` style entrypoints | Fast user-facing commands for common tasks | Codex prompt recipes in README and mode selection rules | Avoids command/plugin dependency; works from Codex app or CLI with plain `$sart-research-graph-workflow` invocation |
| `Material Passport` / handoff schemas | Cross-session continuity and artifact provenance | `SART Material Passport` | Smaller and Codex-native; focuses on sources, claims, graph artifacts, writing/review state, and next gate |
| Style calibration / writing quality check | Personal voice and anti-AI prose cleanup | Scientific anti-slop pass | Requires separate draft plus comparison/audit table; original text is never overwritten without review |
| Citation verification / integrity gates | Citation existence and claim-source checks | Four-index identifier checks plus local locator audit | Existence and faithfulness are separate machine-readable reports |
| Experiment provenance / reproducibility | Experiment declaration, drift and result provenance | Experiment manifest plus SHA-256 lock/verify engine | Project-local files, commands, deviations, limitations and outputs are locked |
| Figure/table fidelity | Trace visuals to data, code and claims | Figure/table manifest and fidelity engine | Hashes, file lineage and graph claim IDs become auditable |
| Cross-model challenge | Independent model check | Consent-gated OpenAI-compatible adapter | Explicit privacy boundary and advisory-only status |
| Compliance/final readiness culture | Submission and policy checks in later ARS versions | `final-integrity` mode and GitHub/public package readiness | Adds release-facing `VERSION`, `CHANGELOG.md`, `GITHUB_READINESS.md`, and privacy scan discipline |

## Mode-to-Skill Mapping

| SART mode | Replaces or coordinates | When to use |
|---|---|---|
| `intake` | deep-research Socratic / plan mode | The research question, scope, output, or evidence boundary is unclear |
| `literature-review` | deep-research full, quick, lit-review, systematic-review, fact-check | The user needs source discovery, screening, evidence table, or review protocol |
| `claim-audit` | SART graph plus citation-check/integrity verification | There is draft prose or a list of claims that need source-location verification |
| `graph-build` | SART graph export capability | Crosswalks, BibTeX, CSL JSON, or source notes exist and the user wants graph artifacts |
| `writing-handoff` | academic-paper plan/full/revision support | The graph is verified and the user wants Related Work, Discussion, abstract, or reviewer-facing argument |
| `review-response` | academic-paper-reviewer plus academic-paper revision mode | Reviewer comments, re-review, response-to-reviewer, or revision planning is needed |
| `final-integrity` | academic-pipeline Stage 2.5/4.5/finalize discipline | Before submission, public sharing, or GitHub release |
| `graphical-abstract` | Visual communication/figure planning capability | When a journal, slide deck, or research brief needs a visual summary grounded in the graph |

## Required Public Positioning

When describing v2.7.0 publicly, use this framing:

```text
SART Research Graph Workflow is a Codex-native research operating workflow that provides capability-equivalent coverage for literature review, claim audit, evidence graphing, writing handoff, reviewer-response planning, and final integrity checks. It learns from public academic research skill suites but implements the control layer through clean-room instructions and deterministic local scripts.
```

Do not say:

- "This is a port of Academic Research Skills."
- "This includes all ARS agents."
- "This vendors upstream skill content."
- "This automatically verifies scientific truth."

## Remaining Gaps

SART v2.7.0 covers the principal user-facing workflow groups but does not claim byte-for-byte or model-behavior parity. Remaining optional engineering extensions are:

- graph diffing across manuscript versions;
- standalone React/Cytoscape UI;
- specialist meta-analysis models and effect-size derivation;
- native DOCX rendering without optional Pandoc;
- offline local-model reviewer and vision adapters.
