# Citation Existence and Claim-Faithfulness

These are separate questions:

1. **Existence:** does an identifier resolve to a real indexed record?
2. **Faithfulness:** does the cited source at the recorded locator support the manuscript claim?

Run `verify_citations.py` for DOI/arXiv existence checks using Crossref, OpenAlex, Semantic Scholar and arXiv. Results are `verified`, `not_found`, or `unresolvable`; only identifier-keyed misses across applicable providers become `not_found`. Cache entries default to 90 days.

Run `audit_claim_faithfulness.py` against project-owned normalized full text. It verifies that the local file and locator exist and reports lexical support. This deterministic pass is a triage gate, not a semantic truth judge. Low-support and contradictory cases require human reading or optional independent cross-model review.

Never infer claim support from title similarity, abstract metadata, citation count or successful DOI resolution.
