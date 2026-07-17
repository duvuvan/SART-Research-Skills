# Research Graph Schema

## Graph JSON Shape

```json
{
  "schema": "sart-research-graph-v1",
  "nodes": [
    {
      "id": "C-001",
      "type": "Claim",
      "label": "Short readable label",
      "data": {}
    }
  ],
  "edges": [
    {
      "id": "E-001_supports_C-001",
      "source": "E-001",
      "target": "C-001",
      "type": "supports",
      "data": {}
    }
  ]
}
```

## Node Types

| Node type | Purpose |
|---|---|
| ResearchQuestion | Primary question or subquestion |
| Paper | Published article, standard, regulation, review, book chapter |
| Claim | Manuscript or review claim |
| Evidence | Specific source location or internal data observation |
| CounterEvidence | Evidence that contradicts or limits a claim |
| Method | Analytical method, statistical method, protocol |
| Dataset | Internal dataset or derived analysis output |
| Standard | ISO, AOAC, Eurachem, regulatory, or guidance document |
| ManuscriptSection | Introduction, Related Work, Methods, Results, Discussion |
| Limitation | Known boundary or uncertainty |
| Recommendation | Actionable or future-work statement |
| Manuscript | Versioned manuscript document with a content hash |
| ManuscriptStatement | Exact statement position and text hash in the audited manuscript |
| CitationAct | In-text citation marker, key/style, role, and statement context |
| EvidenceSpan | Exact source substring used in a semantic judgment |

## Edge Types

| Edge type | Source -> Target | Meaning |
|---|---|---|
| cites | Paper -> Paper | Bibliographic citation |
| supports | Evidence/Paper/Dataset -> Claim | Supports claim |
| contradicts | Evidence/Paper/Dataset -> Claim | Contradicts claim |
| qualifies | Evidence/Limitation -> Claim | Narrows or caveats claim |
| motivates | Paper/Claim -> ResearchQuestion | Motivates study question |
| uses_method | Claim/Dataset -> Method | Depends on method |
| derived_from | Evidence -> Paper/Dataset | Evidence came from source |
| belongs_to_section | Claim -> ManuscriptSection | Claim used in section |
| requires_caution | Limitation -> Claim | Claim must be weakened |
| contains_section | Manuscript -> ManuscriptSection | Manuscript contains section |
| contains_statement | ManuscriptSection -> ManuscriptStatement | Section contains audited statement |
| expresses | ManuscriptStatement -> Claim | Statement expresses the mapped claim/subclaim |
| has_citation | ManuscriptStatement -> CitationAct | Statement contains this citation marker |
| cites_source | CitationAct -> Paper/Standard | Citation marker resolves to source |
| cites_for | CitationAct -> Claim | Citation is declared for this claim and relation |

## Required Provenance

Every support, contradicts, qualifies, or derived_from edge must preserve enough data to audit:

- source title or local file.
- location.
- evidence text or paraphrase.
- caveat.
- crosswalk file.

For Claim Provenance v3, the canonical graph additionally preserves:

- manuscript statement ID, line range, paragraph anchor, and text hash;
- citation-act ID, marker style, citation key, and citation role;
- evidence-link ID and intended relation;
- exact evidence span;
- source-file and locator-excerpt hashes;
- semantic verdict, caveat, qualified wording, and validation status;
- citation identity/status findings when available.

Use `sart-claim-provenance-graph-v3` for final manuscript audit. Keep `sart-research-graph-v1` for earlier crosswalk planning and bibliography exploration.

## Minimal Viable Graph

For a first pass, build only:

- Paper nodes.
- Claim nodes.
- Evidence nodes.
- ManuscriptSection nodes.
- supports/qualifies/contradicts/derived_from/belongs_to_section edges.

## Bibliography Ingestion

BibTeX and CSL JSON ingestion create `Paper` nodes before or after crosswalk graph generation.

Recommended `Paper.data` fields:

- `citekey`
- `entry_type`
- `title`
- `authors`
- `year`
- `journal`
- `doi`
- `url`
- `abstract`
- `source_file`
- `source_format`
- `openalex_id`
- `semantic_scholar_paper_id`
- `cited_by_count_openalex`
- `cited_by_count_semantic_scholar`
- `reference_count_semantic_scholar`
- `concepts`

When a crosswalk citation key matches a bibliography citekey, both scripts use the same Paper node ID pattern:

```text
P-<citekey>
```

This allows evidence edges from crosswalks to attach to enriched paper metadata.

## Scholarly Metadata Enrichment

OpenAlex and Semantic Scholar enrichment may add:

- bibliographic metadata normalization.
- citation counts.
- reference counts.
- external IDs.
- abstracts when available.
- OpenAlex concepts.
- optional citation/reference stub nodes.

Treat enrichment as context, not evidence. A `Paper` node being highly cited does not support a manuscript claim unless a specific evidence location is recorded in a crosswalk.
