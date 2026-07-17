# Claim Provenance v3

## Purpose

Claim Provenance v3 joins manuscript statements, atomic claims, citation acts, exact evidence spans, source locators, source hashes, semantic verdicts, caveats, and graph edges in one audit ledger. It is the preferred final-integrity path for a manuscript with AI-assisted writing.

The design separates five questions:

1. **Existence and identity:** does the referenced object resolve, and does its metadata match the intended source?
2. **Completeness:** are the important assertive statements represented by auditable claim units?
3. **Correctness:** does the cited locator support, qualify, or contradict the claim in the declared way?
4. **Placement:** is the citation marker attached to the manuscript statement that uses the evidence?
5. **Provenance:** can the graph trace the statement through a claim and evidence span to a source version and audit verdict?

The operational metrics borrow the distinction between citation correctness and completeness used by citation-evaluation research, while the evidence rationale pattern follows scientific claim-verification work. W3C PROV-O and CiTO inform the provenance and citation-act vocabulary. These are design influences, not claims of standards conformance.

## Canonical Chain

```text
Manuscript
  -> ManuscriptSection
  -> ManuscriptStatement
  -> Claim/Subclaim
  -> EvidenceSpan
  -> Paper, Standard, Dataset, or Code

ManuscriptStatement
  -> CitationAct
  -> cited source

Audit verdict
  -> supports, qualifies, or contradicts
```

Each complete external evidence link requires:

- an approved or exact deterministic manuscript-statement match;
- a stable claim/subclaim ID and evidence-link ID;
- citation key and citation marker at the same statement;
- source identity and local file;
- source file hash;
- resolvable locator;
- locator excerpt hash;
- exact evidence span;
- valid semantic judgment;
- complete dimension checks for population, intervention/exposure, comparator, outcome, magnitude, direction, time, conditions, modality, and negation for major claims;
- declared citation role and intended relation;
- provider-based identity/status verification or an accountable manual identity disposition;
- no unresolved terminal finding.

Internal data/code evidence may omit a bibliographic citation marker, but it still requires a project-owned source, locator, hash, and valid claim-source judgment.

If a verdict is `partially_supported`, the semantic record must provide qualified wording and that wording must be applied to the mapped manuscript statement before the v3 gate can pass.

## Workflow

1. Scan the current manuscript:

```powershell
python "<skill>\scripts\claim_provenance_v3.py" scan-manuscript `
  --manuscript "<project>\04_Draft\draft_v0.md" `
  --out "<project>\05_Integrity\claim_provenance_v3\manuscript_map.json"
```

2. Copy statement IDs into the claim inventory and declare one or more `evidence_links`. Use `shared/templates/claim_provenance_v3/claims_with_evidence_links.json` as the field reference.

3. Run Claim Integrity v2 in its two-pass mode. Semantic judgments for multiple sources must use `evidence_link_id`, not only `subclaim_id`.

4. Build the canonical ledger and graph:

```powershell
python "<skill>\scripts\claim_provenance_v3.py" build `
  --manuscript-map "<project>\05_Integrity\claim_provenance_v3\manuscript_map.json" `
  --claim-audit "<project>\05_Integrity\claim_integrity_v2\claim_integrity_audit.json" `
  --citation-verification "<project>\05_Integrity\reports\citation_verification.json" `
  --out "<project>\05_Integrity\claim_provenance_v3\claim_provenance_bundle.json" `
  --graph-out "<project>\05_Integrity\graph\claim_provenance_graph.json"
```

5. Export and inspect the browser graph:

```powershell
python "<skill>\scripts\export_cytoscape.py" `
  --graph "<project>\05_Integrity\graph\claim_provenance_graph.json" `
  --out "<project>\05_Integrity\graph\claim_provenance_cytoscape.json"

python "<skill>\scripts\export_cytoscape_html.py" `
  --cytoscape "<project>\05_Integrity\graph\claim_provenance_cytoscape.json" `
  --out "<project>\05_Integrity\graph\claim_provenance_viewer.html" `
  --title "SART Claim Provenance"
```

## Metrics

The bundle reports:

- major-claim support completeness;
- semantic-adjudication coverage;
- semantic-dimension coverage;
- claim-source relation pass rate;
- citation-to-statement alignment;
- source-identity coverage;
- end-to-end traceability;
- unmatched citation acts and unresolved findings.

These are workflow audit metrics. They are not estimates of scientific truth, evidence certainty, or reviewer acceptance probability.

## Hard Boundaries

- Exact text spans prove that the cited words occur in the audited excerpt, not that the source is scientifically correct.
- A DOI that resolves may still point to the wrong article; title reconciliation and source-status checks must be reviewed.
- Correction/retraction metadata can be incomplete or delayed across providers.
- Automatic statement matching is accepted only for explicit IDs or unambiguous exact/contained text. Fuzzy matches remain review candidates.
- A graph edge is an auditable assertion about a relationship, not independent proof of that relationship.
- Operational calibration requires domain-representative, independently labeled claim-evidence cases.

## Design References

- ALCE citation correctness/completeness: https://aclanthology.org/2023.emnlp-main.398/
- SciFact scientific claims, evidence labels, and rationales: https://aclanthology.org/2020.emnlp-main.609/
- W3C PROV-O: https://www.w3.org/TR/prov-o/
- CiTO citation characterization: https://sparontologies.github.io/cito/current/cito.html
- Docling source provenance: https://docling-project.github.io/docling/reference/docling_document/
- Crossref corrections and retractions: https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/
