# Obsidian Export Format

## Folder Layout

```text
obsidian/
  claims/
  papers/
  evidence/
  sections/
  methods/
  datasets/
```

## Claim Note

```markdown
---
type: claim
claim_id: C-001
status: supported
confidence: moderate
---

# C-001 - Claim label

## Claim

Claim text.

## Supported By

- [[E-001]]
- [[Smith2024]]

## Caveat

Use cautious wording if evidence is indirect.

## Used In

- [[Discussion]]
```

## Paper Note

```markdown
---
type: paper
citekey: Smith2024
year: 2024
---

# Smith2024

## Claims Supported

- [[C-001]]

## Evidence Locations

- [[E-001]]
```

## Evidence Note

```markdown
---
type: evidence
evidence_id: E-001
source: Smith2024
location: page 6, Table 2
---

# E-001

Evidence paraphrase.

Supports:
- [[C-001]]
```

## Export Rule

Keep notes plain Markdown with YAML frontmatter. Use wikilinks for graph navigation and avoid relying on proprietary Obsidian-only data formats.
