# Citation Graph Visual — Inline Generation

Generate Mermaid diagrams, Obsidian Canvas JSON, or relationship tables directly in the chat, without running scripts. Use when a quick visual is needed or when scripts are not available (e.g., on claude.ai).

---

## When to Use Inline Mode

- User provides a source list or crosswalk table in the chat
- Quick visualization before setting up a full project
- Running on claude.ai (no Claude Code)

---

## Relationship Types

| Symbol | Meaning |
|--------|---------|
| `CITES` | A cites B (standard reference) |
| `EXTENDS` | A builds on B's framework or method |
| `CONTRADICTS` | A's findings contradict B |
| `USES_METHOD` | A applies B's method |
| `VALIDATES` | A confirms or replicates B's result |
| `REVIEWS` | A is a systematic review or meta-analysis that includes B |
| `PRECEDES` | A chronologically precedes B |
| `APPLIES` | A applies a theory or standard from B |

---

## Format 1: Mermaid (Obsidian, GitHub, Markdown)

```mermaid
graph LR
    A["Author2020\n[SEMINAL]"] -->|CITES| B["Jones2018"]
    A -->|EXTENDS| C["Lee2019"]
    B -->|CONTRADICTS| D["Wang2021"]
    C -->|USES_METHOD| E["Brown2017"]

    style A fill:#ff9999,color:#000
    style B fill:#ffcc99,color:#000
```

**Node colors:**
- 🔴 `#ff9999` — Seminal / most cited
- 🟠 `#ffcc99` — Key papers
- 🟡 `#ffffe0` — Supporting papers
- 🟢 `#ccffcc` — Methods papers
- 🔵 `#cce5ff` — Recent papers (< 3 years)
- 🟣 `#e8ccff` — Standards / normative documents

---

## Format 2: Obsidian Canvas JSON (save as `.canvas`)

```json
{
  "nodes": [
    {
      "id": "author2020",
      "type": "text",
      "text": "## Author et al. (2020)\n**Topic:** ...\n**Journal:** ...\n**Key claim:** ...",
      "x": 0, "y": 0, "width": 280, "height": 120,
      "color": "1"
    },
    {
      "id": "jones2018",
      "type": "text",
      "text": "## Jones (2018)\n**Topic:** ...\n**Journal:** ...",
      "x": 350, "y": 0, "width": 280, "height": 120,
      "color": "2"
    }
  ],
  "edges": [
    {
      "id": "e1",
      "fromNode": "author2020", "fromSide": "right",
      "toNode": "jones2018", "toSide": "left",
      "label": "CITES"
    }
  ]
}
```

**Color IDs:** `"1"` = red, `"2"` = orange, `"3"` = yellow, `"4"` = green, `"5"` = blue, `"6"` = purple

---

## Format 3: Relationship Table (simplest, no tooling required)

| Source | Relationship | Target | Note |
|--------|-------------|--------|------|
| Author2020 | CITES | Jones2018 | Cites foundational framework |
| Author2020 | EXTENDS | Lee2019 | Extends to new context |
| Wang2021 | CONTRADICTS | Jones2018 | Disputes result X |

---

## Graph Summary Template

Always include a summary after generating a graph:

```
📊 CITATION GRAPH SUMMARY
==========================
Sources analyzed: [N]
Relationships mapped: [N]

🏛️ CENTRAL NODES (cited ≥ 3 times in this set):
  [Paper A] ← referenced by [N] sources
  [Paper B] ← referenced by [N] sources

📦 CLUSTERS:
  Cluster 1 "[Theme]": [Papers...]
  Cluster 2 "[Theme]": [Papers...]

⚔️ CONTRADICTIONS:
  [Paper X] ↔ [Paper Y]: [specific point of disagreement]

🕳️ GAPS:
  [Observation — e.g., no paper connects Cluster 1 and Cluster 2]

📋 FORMAT: [Mermaid / Canvas JSON / Table]
```
