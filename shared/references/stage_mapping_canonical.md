# Canonical Stage Mapping (v1.0)

**Source of truth:** This document defines the authoritative mapping of Stage numbers to skill/descriptions. All other files must reference this document and comply with this mapping.

**Last updated:** 2026-06-22  
**Applies to:** academic-pipeline v3.9.2+, sart-research-graph v1.2.0+

---

## Stage Inventory

| Stage | Skill | Description | Mandatory? |
|-------|-------|-------------|-----------|
| **0** | sart-research-graph | Intake, evidence framing, scope definition | Optional |
| **1** | deep-research | Literature search, Socratic guidance, synthesis | Recommended (Phase 0 of full pipeline) |
| **1.5** | sart-research-graph | Claim extraction, crosswalk verification, graph build | Optional (after Stage 1) |
| **2** | academic-paper | Draft manuscript from verified argument graph | Required (if Stage 1 completed) |
| **2.5** | academic-pipeline | Integrity verification (claim-source audit) | **MANDATORY** |
| **3** | academic-paper-reviewer | 5-panel peer review | Required (if Stage 2.5 passes) |
| **3'** | academic-paper-reviewer | Re-review (after Stage 4 revision) | Optional (if Major Revision) |
| **4** | academic-paper | Revision (address reviewer feedback) | Required (if reviewers request changes) |
| **4'** | academic-paper | Re-revision (second round after re-review) | Optional (if Stage 3' recommends) |
| **4.5** | academic-pipeline | Final integrity check | **MANDATORY** |
| **5** | academic-paper | Format + finalize (MD → DOCX → LaTeX → PDF) | Required (if Stage 4.5 passes) |
| **6** | academic-pipeline | Process summary (Paper creation record, AI Self-Reflection) | Required (end of pipeline) |
| **13** | sart-research-graph | Scientific anti-slop pass (detect hallucinations) | Optional (recommended pre-publication) |

---

## Integrity Gates (Non-Skippable)

Stages **2.5** and **4.5** are mandatory integrity gates per `academic-pipeline/SKILL.md` §3:

- **Stage 2.5 INTEGRITY**: Pre-review verification of all citations and claims
  - Input: Paper Draft (Stage 2 output)
  - Output: Verified Paper Draft + Integrity Report
  - Fail action: Return to Stage 2 for remediation
  - Cannot be skipped

- **Stage 4.5 FINAL INTEGRITY**: Final check after revision
  - Input: Revised Draft (Stage 4 output)
  - Output: Final Verified Draft + Final Integrity Report
  - Fail action: Return to Stage 4 for remediation, then re-check
  - Cannot be skipped

---

## Evidence-Layer Touchpoints

Per `sart-research-graph/SKILL.md`, these stages strengthen the pipeline with evidence verification:

- **Stage 0**: Framework intake (optional entry point)
- **Stage 1.5**: Claim extraction and crosswalk verification (optional, after research)
- **Stage 13**: Scientific anti-slop audit (optional, pre-publication)

---

## Canonical Phrasing

When referencing stages in documentation, use the format:

```
[Stage N] skill-name — Short description
```

Examples:
- `[Stage 0] sart-research-graph — Intake, evidence framing, scope definition`
- `[Stage 1] deep-research — Literature search, Socratic guidance, synthesis`
- `[Stage 2.5] academic-pipeline — Integrity verification (claim-source audit)`

---

## Normalization Rules

1. **Spacing**: Always use single space: `Stage 2.5` (not `Stage  2.5` or `Stage   2.5`)
2. **Primes**: Keep attached to number: `Stage 3'` (not `Stage 3 '`)
3. **Descriptions**: Use canonical descriptions above; avoid paraphrasing
4. **References**: Link to this document when discussing stage sequence

---

## See Also

- [academic-pipeline/SKILL.md](../../academic-pipeline/SKILL.md) — Orchestrator metadata
- [academic-pipeline/references/pipeline_state_machine.md](../../academic-pipeline/references/pipeline_state_machine.md) — Transition matrix
- [sart-research-graph/SKILL.md](../../sart-research-graph/SKILL.md) — Evidence-layer skill
