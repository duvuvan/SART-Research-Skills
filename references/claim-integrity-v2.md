# Claim Integrity v2

Claim Integrity v2 separates four questions:

1. Is the source and locator resolvable?
2. Is the claim atomic enough to audit?
3. Does a validated human/model judgment support the claim using exact spans from the locator excerpt?
4. Does the draft violate a negative constraint or contain a candidate uncited assertion?

Typical commands:

    python "<skill>\scripts\claim_integrity_v2.py" decompose --claims "<project>\05_Integrity\claim_integrity_v2\claims.json" --out "<project>\05_Integrity\claim_integrity_v2\subclaims.json"
    python "<skill>\scripts\claim_integrity_v2.py" audit --claims "<project>\05_Integrity\claim_integrity_v2\subclaims.json" --source-root "<project>\13_Project_References" --semantic-results "<project>\05_Integrity\claim_integrity_v2\semantic_judgments.json" --manuscript "<project>\04_Draft\draft_v0.md" --require-semantic --out "<project>\05_Integrity\claim_integrity_v2\claim_integrity_audit.json"

Use two passes. First run without `--require-semantic` to resolve locators and record `locator_excerpt_sha256`. Review and approve each candidate subclaim by setting `review_status` to `approved`, then create judgments carrying the same excerpt hash. Run again with `--require-semantic`. This prevents a stale judgment from being reused after source or locator changes.

Optional external semantic calls require --consent, endpoint/model configuration, and SART_CLAIM_AUDIT_API_KEY. Only the claim, declared constraints, and locator excerpt are sent. A returned evidence span must occur in the excerpt or the judgment is invalid. Every judgment also needs an accountable judge identifier and confidence from 0 to 1. `partially_supported` requires a caveat or qualified replacement claim.

Subclaim decomposition is candidate generation, not scientific interpretation. Approve or correct candidate units before relying on them.

One claim/subclaim may declare multiple `evidence_links`. Each link must have a unique `evidence_link_id` and should declare `citation_keys`, `citation_role`, and `intended_relation`. Semantic judgment records must use the matching `evidence_link_id`. A declared `contradicts` link passes relation validation only when the semantic verdict is `contradicted`; counter-evidence is preserved rather than silently converted to support.

After the semantic gate passes, use Claim Provenance v3 to bind each record to the exact statement and citation marker in the current manuscript.

Built-in constraints include no_causality, no_superiority, no_generalization, no_safety, and no_mechanism. Custom constraints should declare forbidden terms; semantic judgments may additionally declare violated constraints.

Uncited-assertion output is candidate detection. It does not block the crosswalk gate by itself. Before final integrity, rerun against the current manuscript and record every candidate in `uncited_assertion_dispositions.json` as `citation_added`, `non_assertion`, `supported_internal_result`, `allowed_uncited`, or `needs_citation`, with reviewer and rationale. The final gate requires complete review and zero unresolved candidates.

Calibration uses the versioned synthetic 20-case set under shared/templates/claim_integrity_v2/gold_set.json. Operational acceptance requires a domain-representative gold set, not only the synthetic fixture.
