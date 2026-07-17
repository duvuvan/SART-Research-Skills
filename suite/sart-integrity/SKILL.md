---
name: sart-integrity
description: Verify citations, claim locators, data quality, experiment locks, figure/table lineage, model-assisted visual findings, and final release readiness.
---

# SART Integrity

Run deterministic checks before model review: graph provenance, citation existence, local claim-faithfulness triage, tabular data integrity, experiment lock verification, and figure/table lineage. For major manuscript claims, use `claim_integrity_v2.py` in two passes: resolve locators/hashes; approve candidate subclaims; then require validated human/model judgments carrying the matching excerpt hash and exact evidence spans. Check negative constraints, inventory candidate uncited assertions, and retain calibration scope.

Optional external semantic, cross-model, and vision reviews require explicit consent and remain advisory. A service error is never verification. A hash proves file identity, not scientific validity. Lexical overlap alone is never semantic verification. Final approval records unresolved limitations and the accountable reviewer/user.

For a manuscript with a populated claim inventory, run Claim Provenance v3 after Claim Integrity v2. Require an approved or exact statement anchor, citation placement, exact evidence span, source locator/hash, relation-aware verdict, and source identity/status review for every external evidence link. Use its ledger as the canonical final-integrity trace and its graph as the browser-facing audit surface.
