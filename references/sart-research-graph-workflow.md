# SART Research Graph Workflow

Tagline: From literature to defensible scientific argument.

## Brand Position

SART Research Graph Workflow is a research operating workflow for building manuscripts, literature reviews, and scientific discussions from verified claims rather than from unstructured notes.

The workflow is designed for projects that require auditability: proficiency testing, analytical chemistry, ISO-aligned method discussion, food safety, isotope provenance, metrology, quality systems, and related applied science domains.

In this public release, `SART` is used as a project/workflow name and may be read as `Structured Argument Research Toolkit`. The maintainer profile is intentionally generalized while preserving the workflow's professional focus on analytical verification/validation, reference testing, PT/ILC, RM/CRM workflows, ISO-aligned laboratory quality systems, food authenticity, pesticide residues, uncertainty evaluation, and LIMS-supported research operations.

## Project Layout

The abbreviated layout below is retained only as a conceptual view. New projects must use the canonical `D00-D13` package in `project-pipeline-package.md`; machine stages are `S0-S10` and quality gates are `G0-G7`.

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
    research_graph.json
    argument_graph.mmd
    cytoscape.json
  manuscript/
  exports/
    obsidian/
```

## Graph Module Checks

These four checks are local graph-module checks nested within the canonical quality gates. They must not be reported as pipeline Stage 1-4 or as additional global gates.

### Graph Check A: Research Frame

Proceed only when these are clear:

- Primary research question.
- Scope and exclusion criteria.
- Target manuscript section or review output.
- Minimum acceptable evidence types.
- Known limitations.

### Graph Check B: Evidence Lock

Proceed to writing only when each major claim has:

- Claim ID.
- Source title or local file.
- Source location: page, table, figure, line, sheet, or code path.
- Evidence role: supports, contradicts, qualifies, motivates, contextualizes.
- Caveat.

If sources were converted through Docling, evidence lock must point back to the original source file and, when useful, the normalized Markdown or Docling JSON artifact.

### Graph Check C: Argument Graph

Proceed to synthesis only when the graph separates:

- What the study data show.
- What literature supports.
- What literature contradicts.
- What remains uncertain.
- What can be recommended.

### Graph Check D: Reviewer-Ready Writing

Proceed to final prose only when:

- Unsupported claims are removed or weakened.
- Mechanistic statements are cautious unless directly tested.
- Each paragraph has an argument role.
- Citations match the intended journal style.

## Recommended Use With Other Skills

Use `academic-research-suite` to plan and search.
Use the optional Docling adapter to normalize PDFs, DOCX, HTML, office files, images, or mixed source folders before claim extraction.
Use `research-claim-crosswalk` to verify evidence before writing.
Use `research-paper-writing` to turn verified argument structures into prose.

## Naming Conventions

- Claims: `C-001`, `C-002`, `C-003`.
- Evidence: `E-001`, `E-002`, `E-003`.
- Papers: citekey when available, otherwise normalized title-year.
- Sections: `introduction`, `related_work`, `methods`, `results`, `discussion`, `limitations`, `conclusion`.

## Decision Principle

If a claim cannot be mapped to a source or internal result, do not use it as a manuscript claim. It may remain as a hypothesis, question, or TODO.

## Attribution Boundary

Use `provenance-and-attribution.md` when documenting external influences. The workflow is an original implementation and should not be described as a fork or redistributed version of any external academic research skill, Obsidian plugin, or graph visualization project.
