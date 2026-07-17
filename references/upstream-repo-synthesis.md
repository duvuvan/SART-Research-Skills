# Upstream Repo Synthesis

Use this reference when maintaining SART Research Graph Workflow as a Codex-native synthesis of two public research-skill repositories.

## Sources Reviewed

| Repository | Observed role | Relevant design contribution | Integration stance |
|---|---|---|---|
| `duvuvan/SART-Research-Skills` | Five-skill SART suite for literature research, paper writing, peer review, pipeline orchestration, and SART graph evidence control | Positions SART as an evidence-governance layer; defines a full pipeline from research question to source library, claim extraction, crosswalk, argument graph, visualization, manuscript writing, and scientific anti-slop polish | Treat as the strategic product architecture and SART brand direction. Use the workflow concepts; keep Codex implementation clean and local. |
| `Imbad0202/academic-research-skills` | Mature Claude Code academic research suite with deep-research, academic-paper, academic-paper-reviewer, and academic-pipeline skills | Provides mature patterns for mode routing, Socratic planning, systematic review, multi-agent review, integrity gates, Material Passport continuity, stage checkpoints, style calibration, revision discipline, and changelog/version culture | Treat as upstream inspiration and conceptual prior art. Do not vendor content into this Codex skill unless license and attribution are deliberately changed. |
| Local `sart-research-graph-workflow` | Codex-native evidence graph workflow with deterministic Python scripts | Provides usable scripts, HTML graph viewer, Obsidian notes, citation crosswalk parsing, metadata enrichment, and provenance validation | Keep as the implementation core. Add operating-model references and version discipline around it. |

## Evaluation Summary

`duvuvan/SART-Research-Skills` is stronger as a product-level suite. It makes SART feel like a full research operating system: graph layer plus research, writing, review, and pipeline stages.

`Imbad0202/academic-research-skills` is stronger as a mature academic process architecture. Its key strengths are staged gates, mode routing, citation verification, revision discipline, cross-session continuity, reviewer simulation, compliance thinking, and extensive changelog practice.

The local Codex skill is stronger as a working implementation layer. It already has concrete scripts for graph build, metadata ingestion, Cytoscape/HTML visualization, Obsidian export, and provenance checks.

The implementation direction is therefore:

```text
ARS-style research operating discipline
        +
SART suite evidence-governance architecture
        +
Codex-native deterministic graph/export implementation
        =
SART Research Graph Workflow
```

## Capabilities to Consolidate

### Keep From Local Codex Skill

- Deterministic graph build from `citation_crosswalk_*.md`.
- BibTeX and CSL JSON ingestion.
- OpenAlex/Semantic Scholar enrichment.
- Docling adapter.
- Mermaid export.
- Cytoscape JSON and interactive HTML export.
- Obsidian-style Markdown and HTML export.
- Project-level HTML bundle.
- Provenance validation.
- Separate anti-slop draft and comparison/audit table.

### Add From SART Suite Architecture

- Make SART the first stage and final gate of the research pipeline.
- Treat graph/crosswalk artifacts as evidence control, not optional visualization.
- Make the workflow suitable for any future research topic, not only one manuscript.
- Include inline visualization fallback when scripts cannot run.
- Add templates for citation crosswalks and project handoff.
- Add versioned public package readiness.

### Adapt From Academic Research Skills

- Stage checkpoints with explicit user confirmation before major transitions.
- Material Passport for cross-session continuity.
- Research modes: `intake`, `literature-review`, `claim-audit`, `graph-build`, `writing-handoff`, `review-response`, and `final-integrity`.
- Integrity gates before writing and before final release.
- Socratic intake when the research question is underspecified.
- Revision discipline: avoid whole-manuscript rewriting when targeted revision is safer.
- Changelog/version culture for every public update.

## License and Attribution Boundary

Do not copy upstream text, agents, templates, or scripts into this skill without an explicit license decision.

For the current MIT-oriented Codex skill:

- describe upstream repositories as inspiration and comparative references;
- rewrite workflow rules in SART's own language;
- keep scripts clean-room unless a source file is explicitly vendored with compatible licensing;
- preserve public attribution in `references/provenance-and-attribution.md`;
- avoid claiming endorsement by upstream authors.

## v2.8 Audited Consolidation

The v2.8 audit compared the local executable package with the public `Imbad0202/academic-research-skills` v3.17.0 snapshot reviewed on 2026-07-17. It corrected three overbroad descriptions: local mode coverage was being described as equivalence, the legacy RoB/meta-analysis summary was not design-specific, and locator-plus-lexical claim checks were being described too close to semantic verification.

v2.8 adds bounded executable capability rather than asserting blanket parity: Claim Integrity v2, supported parallel-group effect-size calculations, RoB 2/ROBINS-I domain ledgers, declared GRADE decisions, sensitivity/publication-bias diagnostics, dynamic reviewer panels, script-level write scope, evidence-required concessions, and canonical blind cross-model handoffs. The stage registry also separates workflow steps, pipeline states, quality gates, and directory indexes.

This is capability-group coverage with explicit limits. It is not evidence that SART contains every upstream agent, prompt behavior, schema, command, provider integration, or future upstream change. Re-audit upstream at each SART minor release.

## Recommended SART Operating Principle

SART should not try to become a giant multi-agent clone inside one Codex skill. It should be the research control plane:

1. define the question;
2. normalize and inventory sources;
3. extract claims;
4. verify claim-source support;
5. build an argument graph;
6. expose gaps and contradictions;
7. hand off only verified material to writing/review;
8. preserve continuity through a Material Passport;
9. update version and changelog whenever the workflow contract changes.
