# SART Research Operating Model

Use this reference when the user wants SART Research Graph Workflow to coordinate a complete research project rather than only generate graph files.

## Core Idea

SART is the evidence control plane for research writing. It does not replace specialized literature review, writing, or reviewer skills; it defines the artifacts and gates that keep those steps evidence-grounded.

## Modes

| Mode | Use when | Primary outputs |
|---|---|---|
| `intake` | Research question, scope, or intended manuscript section is unclear | `intake/research_question.md`, scope, inclusion/exclusion criteria, uncertainty list |
| `literature-review` | User needs source discovery, source screening, or review planning | search protocol, source matrix, bibliography manifest |
| `claim-audit` | There is a draft, section, or set of statements to verify | `citation_crosswalk_<section>.md`, unsupported-claim list |
| `graph-build` | Crosswalks or bibliographies exist and user wants a graph | `research_graph.json`, Mermaid, Cytoscape JSON/HTML, Obsidian notes |
| `writing-handoff` | User wants Related Work, Discussion, or reviewer-facing prose | section outline, allowed claim list, caveat map, reviewer-risk notes |
| `review-response` | User has peer-review comments or revision requirements | response map, claim-risk map, revision priorities |
| `final-integrity` | Before submission, sharing, or public release | provenance audit, evidence gaps, final graph/readiness report |
| `graphical-abstract` | User needs a visual summary for manuscript, presentation, or browser review | `graphical_abstract.html`, `graphical_abstract.svg`, provenance notes |

## Quality Gates

These are quality gates `G0-G7`, not pipeline stages. Pipeline stages use `S0-S10`; project folders use `D00-D13`. See `workflow-terminology.md` and `../shared/stage_registry.json`.

### G0: Intake Readiness

Proceed only when the project has a research question or review objective, a scope boundary, a target output, intended evidence types, and known exclusions or uncertainties.

### G1: Source Readiness

Proceed only when sources are inventoried or source gaps are explicit: `.bib`, CSL JSON, Zotero export, DOI list, PDF folder, notes folder, draft manuscript, or ingestion manifest.

### G2: Claim Readiness

Proceed only when claims have stable IDs, claim types, manuscript section or argument role, and study-result versus literature/background distinction.

### G3: Crosswalk Readiness

Proceed only when major claims have source title/key, location, evidence used, support status, and caveat. Unsupported claims may remain only as evidence gaps, questions, or hypotheses.

### G4: Graph Readiness

Proceed only when graph artifacts are generated or a reason is recorded: `05_Integrity/graph/research_graph.json`, at least one human-readable export, and provenance validation result.

### G5: Writing Handoff

Only draft from graph-backed claims. Preserve caveats and mark unsupported claims as excluded.

### G6: Review and Revision

When reviewer comments exist, map each reviewer issue to affected claim IDs, avoid rewriting unaffected claims, and produce comparison/audit notes for any meaning-changing revision.

### G7: Final Integrity and Release

Before final release, rerun provenance validation, inspect unsupported or contradiction edges, update Material Passport, and update `CHANGELOG.md` if workflow or public package changed.

Visual communication is pipeline stage `S9` under release gate `G7`, not a separate Gate 8. Before publishing a graphical abstract, confirm that all visible statements are supported by graph nodes or crosswalk entries. Visual simplification is allowed; claim strengthening is not.

## Output Pattern

For any SART run, report:

1. active mode and gate;
2. files read;
3. files generated or updated;
4. blocked claims or evidence gaps;
5. graph/export status;
6. next gate.
