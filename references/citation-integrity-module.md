# Citation Existence and Claim-Faithfulness

These are separate questions:

1. **Existence:** does an identifier resolve to a real indexed record?
2. **Faithfulness:** does the cited source at the recorded locator support the manuscript claim?
3. **Identity/status:** does the resolved metadata match the intended source, and is a correction, update, or retraction recorded?
4. **Placement/completeness:** is the citation attached to the statement it supports, and are all important claims represented?

Run `verify_citations.py` for DOI/arXiv existence checks using Crossref, OpenAlex, Semantic Scholar and arXiv. Results are `verified`, `not_found`, or `unresolvable`; only identifier-keyed misses across applicable providers become `not_found`. Cache entries default to 90 days.

Run `audit_claim_faithfulness.py` against project-owned normalized full text. It verifies that the local file and locator exist and reports lexical support. This deterministic pass is a triage gate, not a semantic truth judge. Low-support and contradictory cases require human reading or optional independent cross-model review.

For manuscript final integrity, use Claim Provenance v3 after Claim Integrity v2. Citation existence, identity/status, semantic relation, and statement placement are separate verdicts and must not be collapsed into one boolean.

Never infer claim support from title similarity, abstract metadata, citation count or successful DOI resolution.
