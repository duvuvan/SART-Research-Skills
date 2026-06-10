# Graph Schema — sart-research-graph-v1

## Top-Level Structure

```json
{
  "schema": "sart-research-graph-v1",
  "project": "project-name",
  "created": "ISO8601 date",
  "nodes": [],
  "edges": []
}
```

---

## Node Types

### Paper
```json
{
  "id": "paper-Author2023",
  "type": "Paper",
  "citekey": "Author2023",
  "title": "Full paper title",
  "authors": ["Author, A.", "Coauthor, B."],
  "year": 2023,
  "journal": "Journal Name",
  "doi": "10.xxxx/xxxxx",
  "tier": 1
}
```

### Claim
```json
{
  "id": "C-B-001",
  "type": "Claim",
  "claim_type": "background",
  "text": "Full claim text as it appears or is paraphrased from the manuscript.",
  "confidence": "medium",
  "status": "supported",
  "section": "discussion",
  "caveat": null
}
```

### Evidence
```json
{
  "id": "ev-Author2023-p4t2",
  "type": "Evidence",
  "source_paper": "paper-Author2023",
  "location": "p. 4, Table 2",
  "summary": "Brief description of what the source says at this location."
}
```

### Standard
```json
{
  "id": "std-ISO-XXXXX",
  "type": "Standard",
  "identifier": "ISO XXXXX:YYYY",
  "title": "Full standard title",
  "issuer": "ISO",
  "year": 2023
}
```

### Method
```json
{
  "id": "method-name",
  "type": "Method",
  "name": "Method name or identifier",
  "scope": "Brief description of scope",
  "standard_ref": "std-ISO-XXXXX"
}
```

### ManuscriptSection
```json
{
  "id": "section-discussion",
  "type": "ManuscriptSection",
  "name": "Discussion",
  "argument_role": "Interpret results in context of literature"
}
```

---

## Edge Types

| Type | From | To | Meaning |
|------|------|-----|---------|
| `supports` | Evidence | Claim | Evidence confirms the claim |
| `contradicts` | Evidence | Claim | Evidence contradicts the claim |
| `qualifies` | Limitation | Claim | Limits the scope of the claim |
| `derived_from` | Claim | Evidence | Claim is drawn from this evidence |
| `belongs_to_section` | Claim | ManuscriptSection | Claim belongs to this section |
| `uses_method` | Result Claim | Method | Result was produced using this method |
| `requires_caution` | Claim | Limitation | Claim requires this caveat |
| `cites` | Paper | Paper | Citation relationship (from enrichment) |

### Edge with provenance
```json
{
  "source": "ev-Author2023-p4t2",
  "target": "C-B-001",
  "type": "supports",
  "strength": "cautious",
  "location": "p. 4, Table 2",
  "note": "Context differs from study matrix — applies cautiously"
}
```

---

## Provenance Validation Rules

`validate_graph_provenance.py` checks:

1. Every `supports` / `contradicts` / `derived_from` edge has a `location` field
2. No `Claim` node with `status: unsupported` and `claim_type` other than `limitation`
3. Every `mechanism` claim has at least one `requires_caution` edge
4. Every `Evidence` node references a `Paper` node that exists in the graph
5. No orphan nodes (nodes with no connected edges)
