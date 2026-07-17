# SART Material Passport

Use this reference when a research project will span multiple Codex sessions, manuscript versions, reviewers, or graph revisions.

## Purpose

The Material Passport is a lightweight continuity record. It prevents future sessions from relying on memory, stale assumptions, or untracked manuscript versions.

Create or update:

```text
project_sart_passport.md
```

or, for structured workflows:

```text
sart_passport.yaml
```

## Minimum Markdown Template

```markdown
# SART Material Passport

## Project

- Title:
- Research question:
- Target output:
- Current SART mode:
- Current gate:
- Last updated:
- Skill version:

## Source Inventory

| Source set | Path / file | Status | Notes |
|---|---|---|---|
| Bibliography |  | pending / ingested / verified |  |
| PDFs / documents |  | pending / normalized / verified |  |
| Manuscript draft |  | pending / current / superseded |  |
| Crosswalks |  | pending / partial / verified |  |

## Claim and Graph State

| Artifact | Path | Status | Notes |
|---|---|---|---|
| Claim list |  |  |  |
| Crosswalk |  |  |  |
| Research graph |  |  |  |
| Mermaid |  |  |  |
| Cytoscape HTML |  |  |  |
| Obsidian notes |  |  |  |

## Integrity Notes

- Unsupported claims:
- Contradictions:
- Caveats that must be preserved:
- Claims excluded from writing:

## Writing / Review State

- Target section:
- Draft version:
- Reviewer comments:
- Revision status:
- Anti-slop draft:
- Comparison/audit file:

## Next Action

- Next SART mode:
- Next gate:
- Required user decision:
```

## Rules

- Update the passport whenever a major artifact changes.
- Do not mark a gate complete unless the required artifacts exist or the gap is explicitly recorded.
- Do not use passport claims as evidence; the passport only points to evidence.
- When resuming, read the passport before rebuilding context from chat memory.
