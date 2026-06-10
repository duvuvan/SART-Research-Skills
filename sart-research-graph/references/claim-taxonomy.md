# Claim Taxonomy

## Claim Types

| Type | ID prefix | Meaning | Caveat required? |
|------|-----------|---------|-----------------|
| `background` | C-B-xxx | Field context, prior findings, established knowledge | No (verify currency) |
| `method` | C-M-xxx | Analytical method, protocol, standard, procedure | If evidence level C–E |
| `result` | C-R-xxx | Current study observation from internal data | Uncertainty range recommended |
| `mechanism` | C-X-xxx | Explanatory claim (why something may occur) | **REQUIRED** unless directly tested |
| `limitation` | C-L-xxx | Boundary conditions, uncertainty, missing data | — |
| `recommendation` | C-RC-xxx | Proposed practice or future work | Conditional caveat |
| `counterclaim` | C-CC-xxx | Contradictory or alternative evidence | — |
| `definition` | C-D-xxx | Term, metric, or standard definition | — |

---

## Evidence Status

| Status | Meaning | Action |
|--------|---------|--------|
| `supported` | Source confirms directly with location | ✅ Use in manuscript |
| `cautiously supported` | Source confirms indirectly or in a different context | ⚠️ Add caveat in prose |
| `unsupported` | No matching source found | ❌ Remove or weaken |
| `contradictory` | Source contradicts the claim | ❌ Represent both sides or remove |
| `needs evidence` | Important claim, no source yet | 🔍 Find source before proceeding |

---

## Confidence Labels

| Label | Meaning |
|-------|---------|
| `high` | Multiple Tier-1 sources agree; location verified |
| `medium` | Single Tier-1 source or multiple Tier-2 |
| `low` | Tier-3 source or logical inference |
| `speculative` | No direct evidence; logical reasoning only |

---

## Claim ID Format

```
C-{TYPE_PREFIX}-{PROJECT_CODE}-{SEQ}

Examples:
C-B-001    ← background claim #001
C-M-005    ← method claim #005
C-R-012    ← result claim from internal data
C-X-003    ← mechanism claim (MUST have caveat)
```

---

## Study-Result vs Literature Claims

| Type | Source | Verification |
|------|--------|-------------|
| **Study-result** | Internal data/code | Reproducibility from raw data |
| **Literature** | External source (journal, standard, dataset) | Source location: page/table/figure |

These two types must **not be mixed** in the same crosswalk row.
