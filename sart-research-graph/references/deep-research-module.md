# Deep Research Module

## Modes

| Mode | Required output | Human checkpoint |
|---|---|---|
| `full` | Research frame, verified search, evidence synthesis, gap map | Approve RQ and synthesis boundary |
| `quick` | 500-1,500 word evidence brief with uncertainty | Confirm intended decision use |
| `review` | Structured assessment of supplied paper/source | Confirm review criteria |
| `lit-review` | Search log, literature matrix, thematic synthesis | Approve inclusion set |
| `three-way-scan` | WHY/HOW/WHAT comparison and shortlist | Select papers for deep reading |
| `fact-check` | Claim-by-claim verdict with locator and source | Resolve ambiguous claims |
| `socratic` | Guided research plan and decision log | User owns strategic choices |
| `systematic-review` | Protocol, PRISMA accounting, RoB, synthesis/meta-analysis | Approve protocol and deviations |

## Common Workflow

1. Record intent, research question, decision context, scope, exclusions, target output and evidence hierarchy.
2. Create reproducible database-specific search strings. Record dates, result counts, export files and deduplication method.
3. Preserve raw exports before normalization. Never reconstruct a search count from memory.
4. Screen with stable record IDs and explicit exclusion reasons. Use two reviewers or record why single-reviewer screening was used.
5. Extract study design, population/matrix, method, comparator, outcomes, limitations and source locators.
6. Separate reported evidence from SART interpretation. Record contradictions and unresolved uncertainty.
7. Verify identifiers with `verify_citations.py`; use local full text plus `audit_claim_faithfulness.py` before manuscript handoff.
8. Update the graph, Material Passport, process log and AI recommendation memo.

## Deterministic Execution

Use `scripts/deep_research_engine.py` for checks that must not depend on prose judgment:

```powershell
python "<skill>\scripts\deep_research_engine.py" validate-protocol `
  --protocol "<project>\03_Stage1_Research\systematic_review\protocol.md" `
  --search-log "<project>\03_Stage1_Research\systematic_review\search_log.csv" `
  --screening "<project>\03_Stage1_Research\systematic_review\screening.csv" `
  --out "<project>\03_Stage1_Research\systematic_review\protocol_audit.json"

python "<skill>\scripts\deep_research_engine.py" deduplicate `
  --input "records.csv" --out "records_deduplicated.csv" `
  --report "deduplication_audit.json"

python "<skill>\scripts\deep_research_engine.py" contradictions `
  --graph "<project>\05_Integrity\graph\research_graph.json" `
  --out "<project>\03_Stage1_Research\contradiction_inventory.json"

python "<skill>\scripts\deep_research_engine.py" monitor `
  --baseline "baseline_graph.json" --current "current_graph.json" `
  --out "literature_monitor.json"
```

Fuzzy title matches are candidates for audit, not automatic truth. Keep every deduplication decision and restore records when DOI, publication version, or document-family differences matter.

## Source Quality

Do not reduce source quality to citation count. Assess directness, design suitability, execution, reporting, precision, consistency, publication status, conflicts and applicability. Metadata enrichment is discovery context, not claim evidence.

## Failure Rules

- Do not claim exhaustive coverage without a documented search and screening record.
- Do not label a review PRISMA-compliant solely because a flow count exists.
- Do not pool incompatible outcomes or effect scales.
- Do not turn absence of evidence into evidence of absence.
- Do not use an abstract as support for details available only in full text.
- Do not hide contradictory evidence in a thematic average; preserve the claim-level contradiction inventory.
- Do not report search totals that cannot be reconciled to row-level records.
