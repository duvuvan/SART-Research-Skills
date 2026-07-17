# Citation and Provenance Rules

## Evidence Hierarchy

1. Internal study data and analysis code support the paper's own results.
2. Standards and protocols support definitions, thresholds, and required procedures.
3. Primary research supports specific mechanisms, method behavior, or empirical comparisons.
4. Reviews support broad context and cautious rationale.
5. Regulations support compliance relevance, not analytical performance.

## Required Citation Data

For each literature-derived claim, capture:

- citation key or numeric citation.
- source title.
- authors when useful for auditability.
- DOI or stable URL when available.
- local PDF or note path when available.
- exact location: page, table, figure, section, line, or paragraph.
- evidence paraphrase.
- caveat and allowed wording.

## Internal Result Provenance

For each study-result claim, capture:

- data file path.
- sheet/table/column or analysis object.
- code file path and line/function when relevant.
- generated figure/table path when relevant.
- date/version if available.

## Writing Guardrails

Use direct language for direct study observations:

- The dataset contained...
- The analysis showed...
- The observed distribution...

Use cautious language for indirect mechanisms:

- may reflect
- could arise from
- is consistent with
- is compatible with
- supports follow-up investigation into

Avoid unsupported certainty:

- proved
- confirmed
- caused
- definitively indicated
- demonstrated the root cause

## Graph Guardrails

Do not create `supports`, `contradicts`, or `qualifies` edges without a source location.
Do not merge contradictory evidence into a generic related edge.
Do not let citation count substitute for claim support.
