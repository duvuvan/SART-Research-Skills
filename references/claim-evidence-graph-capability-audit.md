# Claim-Evidence Graph Capability Audit

Audit date: 2026-07-17

## Assessment Before Claim Provenance v3

| Capability | Prior state | Main risk |
|---|---|---|
| Citation existence | Four-provider identifier lookup | A real DOI could be attached to the wrong title; corrections/retractions were not preserved |
| Locator integrity | Line/page/literal extraction with hashes | Mostly normalized-text locators; no unified manuscript-to-source ledger |
| Semantic faithfulness | Exact-span, hash-bound human/model judgments | One source per claim was the practical default; counter-evidence was awkward |
| Claim atomicity | Candidate clause decomposition | Candidate review was separate from manuscript statement anchoring |
| Uncited assertions | Heuristic candidate scan plus dispositions | Position-based IDs and no direct graph node for the manuscript statement |
| Research graph | Claim, Evidence, Paper, Section | Graph was built from Markdown crosswalks rather than the semantic audit record |
| Citation placement | Not explicitly modeled | A citation could exist elsewhere in the paragraph without supporting the exact statement |
| End-to-end metrics | Partial coverage counts | No single traceability metric from sentence to source version |

## v3 Upgrade

| Capability | v3 implementation | Remaining boundary |
|---|---|---|
| Manuscript anchoring | Stable content-derived statement IDs, section path, line range, paragraph and text hashes | Markdown parser is conservative; DOCX/LaTeX should be normalized first |
| Multi-source claim audit | Multiple evidence links per subclaim with unique IDs | Human approval is still required for source selection and subclaim definition |
| Relation-aware adjudication | Supports/qualifies require support; declared contradiction requires a contradicted verdict | Semantic correctness depends on accountable adjudication quality |
| Citation acts | Citation marker, style, key, statement, source and claim are graph entities/relations | Numeric references require bibliography-number reconciliation |
| Evidence provenance | Exact evidence span, locator, excerpt hash and source hash | PDF coordinate provenance requires Docling/structured extraction integration |
| Source identity/status | Title similarity, Crossref updates/retractions and OpenAlex retraction flag where returned | Provider metadata can be incomplete or delayed |
| Unified graph | Manuscript -> statement -> claim -> evidence span -> source, plus citation-act edges | Graph topology does not establish evidence quality by itself |
| Release gate | Final integrity can require a complete v3 bundle for a manuscript claim inventory | Operational gold-set calibration remains project/domain specific |

## Conclusion

Claim Provenance v3 closes the largest architectural gap: the semantic audit becomes the source of truth for the browser graph instead of producing a separate report. The feature is suitable for rigorous assisted research workflows, but "top-tier" remains a development target until it is benchmarked on independently labeled, domain-representative manuscripts and compared against alternative systems using predefined error metrics.
