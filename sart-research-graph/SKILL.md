---
name: sart-research-graph
description: >
  SART Research Graph — evidence-governance layer between literature reading and manuscript writing.
  Builds auditable argument graphs from research questions, BibTeX/Zotero sources, PDF notes,
  citation crosswalks, and manuscript claims. Exports Mermaid diagrams, Obsidian Canvas/notes,
  Cytoscape interactive HTML, and browser-ready HTML bundles. Integrates with deep-research,
  academic-paper, academic-paper-reviewer, and academic-pipeline as the SART evidence control layer.
  ALWAYS use this skill when the user mentions: citation graph, argument graph, claim extraction,
  crosswalk, provenance, evidence map, Obsidian notes from sources, Mermaid from citations,
  BibTeX/Zotero ingestion, scientific anti-slop, claim-evidence linking, graph provenance,
  "SART", "build graph", "map my sources", "visualize citations", "evidence audit".
metadata:
  version: "1.0.0"
  base_workflow: "SART Research Graph Workflow (Structured Argument Research Toolkit)"
  integrated_with: "academic-research-skills v3.x (Cheng-I Wu, CC BY-NC 4.0)"
  last_updated: "2026-06-10"
---

# SART Research Graph

**Tagline:** *From literature to defensible scientific argument.*

SART Research Graph is the evidence control layer between reading sources and writing prose. It structures the relationship between claims and evidence before any manuscript text is drafted.

This skill is the **fifth component** of SART Research Skills, operating in parallel with:

| Skill | Role |
|-------|------|
| `deep-research` | Intake, literature search, Socratic guided research, PRISMA |
| `academic-paper` | Write manuscript from verified argument graph |
| `academic-paper-reviewer` | Peer review after manuscript is complete |
| `academic-pipeline` | 10-stage full orchestrator |
| **`sart-research-graph`** | **Evidence control layer: graph ↔ crosswalk ↔ provenance** |

---

## Core Rules

1. **No important claim without a source location** — every claim requires a specific page, table, figure, or line reference
2. **No citation without an evidence role** — every citation must state its evidentiary function
3. **No mechanism without a caveat unless directly tested** — mechanistic claims require a caveat unless confirmed by the study's own data
4. **No paragraph without an argument role** — every paragraph must serve a function in the argument
5. **No graph edge without provenance** — every graph relationship must have a traceable source

> ⚠️ **IRON RULE:** Do not draft manuscript prose until the crosswalk has passed and graph provenance has been validated.

---

## Position in the Extended SART Pipeline

```
[deep-research]         ← Stage 1: RQ, literature search, Socratic
        |
[sart-research-graph]  ← Evidence layer (runs in parallel with Stage 1–2)
  Intake → Source ingestion → Claim extraction → Crosswalk
  → Graph build → Provenance validation → Export
        |
[academic-paper]        ← Stage 2: Write from verified graph
        |
[academic-pipeline]     ← Stage 2.5–5: Integrity → Review → Revise → Finalize
```

---

## Workflow (13 Steps)

### Step 1: Intake

Define the research frame — save to `intake/`:

```
intake/
  research_question.md       ← main RQ, FINER criteria
  scope.md                   ← in-scope / out-of-scope
  inclusion_exclusion.md     ← inclusion/exclusion criteria
  search_strategy.md         ← Boolean strings, databases
  target_section.md          ← target manuscript section
  argument_hypothesis.md     ← expected argument direction
  evidence_types.md          ← permitted evidence types
  known_uncertainties.md     ← known uncertainties
```

**If the RQ is still vague:** trigger `deep-research` mode `socratic` first, then return here.

---

### Step 2: Source Ingestion

Collect source materials into `sources/`:

```
sources/
  papers/         ← PDF files
  bib/            ← .bib files (Better BibTeX / Zotero export)
  zotero/         ← CSL JSON exports
  notes/          ← PDF annotations, reading notes
  normalized/     ← Docling ingestion output
    markdown/
    docling_json/
    manifest.json
```

**Ingestion scripts:**

```bash
# BibTeX ingestion
python scripts/ingest_bibtex.py \
  --bib sources/bib/references.bib \
  --out graph/bibliography_graph.json \
  --manifest graph/bibliography_manifest.json

# Zotero/CSL JSON ingestion
python scripts/ingest_csl_json.py \
  --csl sources/zotero/references.json \
  --out graph/bibliography_graph.json

# Enrich with OpenAlex + Semantic Scholar (optional)
python scripts/enrich_scholarly_metadata.py \
  --graph graph/bibliography_graph.json \
  --out graph/bibliography_graph.json \
  --provider both \
  --report graph/enrichment_report.json

# Docling PDF/DOCX normalization (requires: pip install docling)
python scripts/docling_ingest.py \
  --input sources/ \
  --out-dir sources/normalized/
```

**Source hierarchy** (see `references/citation-provenance-rules.md`):
- Tier 1: Peer-reviewed journals (SCOPUS/WoS indexed), international standards, national metrology publications
- Tier 2: Reputable conference proceedings, validated datasets, institutional technical reports
- Tier 3: Preprints (arXiv, field-specific servers), grey literature
- Exclude: Blogs, unverified web sources, predatory journals

---

### Step 3: Claim Extraction

Extract claims into stable IDs (`C-001`, `C-002`, ...):

**Claim types** (see `references/claim-taxonomy.md`):

| Type | Meaning |
|------|---------|
| `background` | Field context, prior findings |
| `method` | Analytical method, protocol, standard, procedure |
| `result` | Current study observation or finding |
| `mechanism` | Explanatory claim — **MUST have caveat** |
| `limitation` | Boundary conditions, uncertainty, missing data |
| `recommendation` | Proposed practice or future work |
| `counterclaim` | Contradictory or alternative evidence |
| `definition` | Term, metric, or standard definition |

**Separate:** study-result claims (from internal data) from literature/background claims (from external sources).

---

### Step 4: Crosswalk Verification

Create or update `crosswalks/citation_crosswalk_<section>.md`:

```markdown
| Manuscript claim / section role | Source type | Citation / key | Source title | Location | Evidence used | Use and caveat |
|---|---|---|---|---|---|---|
| [claim text] | review | Author2023 | Source title | p. 4, Table 2 | Brief description of what the source says | supported / cautiously supported + any caveat |
```

**Evidence status:**
- `supported` — source confirms directly
- `cautiously supported` — source confirms indirectly or in a different context
- `unsupported` — no matching source found
- `contradictory` — source contradicts the claim
- `needs evidence` — important claim, no source yet

> **Standalone claim audit:** To audit a single passage without a full graph, use `references/claim-source-linking.md`.

---

### Step 5: Graph Build

```bash
python scripts/build_research_graph.py \
  --crosswalk-dir crosswalks/ \
  --out graph/research_graph.json
```

**Graph schema** (see `references/graph-schema.md`):

**Node types:** `Paper`, `Claim`, `Evidence`, `CounterEvidence`, `Method`, `Dataset`, `Standard`, `ManuscriptSection`, `Limitation`, `Recommendation`

**Edge types:** `supports`, `contradicts`, `qualifies`, `derived_from`, `belongs_to_section`, `uses_method`, `requires_caution`

---

### Step 6: Provenance Validation

```bash
python scripts/validate_graph_provenance.py \
  --graph graph/research_graph.json
```

**Pass criteria:**
- Every evidence edge has a source location
- No unsupported non-limitation claims
- All mechanism claims have a `requires_caution` edge

**FAIL → do not proceed to Steps 7 and 12.**

---

### Step 7: Export Mermaid

```bash
python scripts/export_mermaid.py \
  --graph graph/research_graph.json \
  --out graph/argument_graph.mmd
```

Renders in Obsidian, GitHub, and any Markdown viewer.

**Inline mode (no scripts):** When the user provides a crosswalk or source list, Claude can generate Mermaid directly in the chat using formats defined in `references/citation-graph-visual.md`.

---

### Step 8: Export Obsidian Notes

```bash
python scripts/export_obsidian.py \
  --graph graph/research_graph.json \
  --out-dir exports/obsidian/
```

Output:
```
exports/obsidian/
  claims/     ← one .md file per Claim node (YAML frontmatter + wikilinks)
  papers/     ← one .md file per Paper node
  evidence/
  sections/
  methods/
  datasets/
```

---

### Step 9: Export Cytoscape Interactive HTML

```bash
python scripts/export_cytoscape.py \
  --graph graph/research_graph.json \
  --out graph/cytoscape.json

python scripts/export_cytoscape_html.py \
  --cytoscape graph/cytoscape.json \
  --out graph/research_graph.html
```

HTML viewer: search, layout switching, node/edge type filters, label toggle, neighborhood focus, provenance sidebar, PNG export.

---

### Step 10: Export Obsidian Notes HTML

```bash
python scripts/export_obsidian_html.py \
  --notes-dir exports/obsidian/ \
  --out exports/obsidian_notes.html
```

---

### Step 11: Export Research HTML Bundle

```bash
python scripts/export_research_html_bundle.py \
  --project . \
  --out exports/research_html/index.html \
  --title "Project Research Bundle"
```

Single HTML dashboard linking graph viewer, notes viewer, crosswalks, Mermaid, and graph JSON.

---

### Step 12: Writing Integration

Only after provenance validation passes:

```
Use academic-paper to draft [section X] from the verified SART argument graph.
Use only claims with status "supported" or "cautiously supported".
Preserve all caveats. Do not introduce claims outside the graph.
```

**Required output from academic-paper:**
- Section outline with paragraph roles
- Revised prose
- Claim-evidence map
- Reviewer-risk notes

**After drafting:** run the Scientific Anti-Slop Pass (Step 13).

---

### Step 13: Scientific Anti-Slop Pass

After drafting from a verified graph, run the prose polish pass defined in `references/scientific-anti-slop-writing.md`.

**Mandatory procedure:**
1. Produce a **separate revised draft** — do not overwrite the original
2. Produce a **Markdown comparison/audit table** (before/after for each change)
3. **Wait for user review and explicit approval** before applying changes to the source manuscript
4. Run a crosswalk safety check if prose changes affect claim strength

---

## Recommended Project Layout

```
research_project/
  intake/
    research_question.md
    scope.md
    inclusion_exclusion.md
    search_strategy.md
  sources/
    papers/
    bib/
    zotero/
    notes/
    normalized/
  crosswalks/
    citation_crosswalk_introduction.md
    citation_crosswalk_methods.md
    citation_crosswalk_discussion.md
  graph/
    bibliography_graph.json
    research_graph.json
    argument_graph.mmd
    cytoscape.json
    research_graph.html
  manuscript/
  exports/
    obsidian/
    obsidian_notes.html
    research_html/
      index.html
```

---

## Output Contract

After each step, return:

1. Current workflow stage
2. Files read or generated
3. Claim/evidence gaps blocking progression
4. Graph/export artifacts produced
5. Recommended next action: verify sources / revise crosswalk / inspect graph / draft prose

---

## Integration with Other SART Skills

### sart-research-graph → deep-research
- **Handoff:** RQ from `intake/research_question.md` as input for `deep-research` socratic mode
- **Receive:** Annotated bibliography, synthesis report → ingest into graph

### deep-research → sart-research-graph
- **Handoff from deep-research:** Bibliography Agent output → `ingest_bibtex.py` or manual crosswalk
- **Trigger:** After Phase 3 (ANALYSIS) of deep-research, suggest building a citation graph

### sart-research-graph → academic-paper
- **Handoff:** Verified crosswalk + `research_graph.json` + `argument_graph.mmd`
- **IRON RULE:** academic-paper may only draft after graph provenance PASS

### academic-pipeline Stage 2.5/4.5
- **Claim-Source Linking** (Phase F) — see `references/claim-source-linking.md`
- **Integrity verification agent** reads SART crosswalk files as evidence baseline

---

## Quick Mode Guide

| Situation | Steps needed |
|-----------|-------------|
| Only need Mermaid/Obsidian from a source list | Steps 3 → 5 → 7/8 (inline, no scripts) |
| Audit citations in one passage | `references/claim-source-linking.md` standalone |
| Full workflow from BibTeX → graph → manuscript | Steps 1–13 |
| Anti-slop only (draft already exists) | Step 13 directly |
| Verify sources before submission | Step 4 (crosswalk) + Step 6 (validate) |

---

## Reference Files

| File | When to load |
|------|-------------|
| `references/claim-taxonomy.md` | Classifying claim types and statuses |
| `references/graph-schema.md` | Building or debugging graph JSON |
| `references/citation-provenance-rules.md` | Source tier hierarchy, writing guardrails |
| `references/scientific-anti-slop-writing.md` | Step 13: prose polish pass |
| `references/claim-source-linking.md` | Per-claim citation audit (standalone or Phase F) |
| `references/citation-graph-visual.md` | Inline Mermaid/Obsidian Canvas generation (no scripts) |

---

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/build_research_graph.py` | Parse crosswalk Markdown → `research_graph.json` |
| `scripts/ingest_bibtex.py` | `.bib` → Paper nodes |
| `scripts/ingest_csl_json.py` | Zotero/CSL JSON → Paper nodes |
| `scripts/enrich_scholarly_metadata.py` | Enrich Paper nodes via OpenAlex/Semantic Scholar |
| `scripts/docling_ingest.py` | PDF/DOCX/XLSX → normalized Markdown + Docling JSON |
| `scripts/export_mermaid.py` | Graph JSON → Mermaid `.mmd` |
| `scripts/export_cytoscape.py` | Graph JSON → Cytoscape elements JSON |
| `scripts/export_cytoscape_html.py` | Cytoscape JSON → interactive HTML viewer |
| `scripts/export_obsidian.py` | Graph JSON → Obsidian-style Markdown notes |
| `scripts/export_obsidian_html.py` | Obsidian notes → HTML browser viewer |
| `scripts/export_research_html_bundle.py` | Full project → HTML dashboard |
| `scripts/validate_graph_provenance.py` | Check provenance completeness |

---

## Quality Checklists

### Before Writing
- [ ] Research question is explicit
- [ ] Scope and exclusion criteria are defined
- [ ] Sources are organized in the project layout
- [ ] Major claims have stable IDs
- [ ] Crosswalk files include source locations
- [ ] Mechanistic claims include caveats
- [ ] Graph JSON is generated
- [ ] Provenance validation passes
- [ ] Mermaid or Obsidian export has been reviewed

### Before Final Manuscript Revision
- [ ] Unsupported claims are removed or weakened
- [ ] Study-result claims are supported by internal data
- [ ] Literature claims are supported by sources with locations
- [ ] Contradictory evidence is represented
- [ ] Each paragraph has an argument role
- [ ] AI-like filler phrases are removed
- [ ] Scientific caveats are preserved
- [ ] Anti-slop revisions reviewed in a separate draft before applying
- [ ] Citations follow the target journal style

---

## Limitations

- This skill does not replace expert scientific judgment — it improves structure, provenance, and writing discipline
- Markdown table parsing is intentionally simple — complex tables may need manual cleanup
- PDF conversion via Docling may lose layout for difficult documents
- OpenAlex/Semantic Scholar enrichment depends on API availability and rate limits
- Graph quality depends on crosswalk quality

---

## Attribution

SART Research Graph integrates:
- **SART Research Graph Workflow** (original, Structured Argument Research Toolkit)
- **Academic Research Skills** by Cheng-I Wu (CC BY-NC 4.0)
- Inspiration: Obsidian, Cytoscape.js, OpenAlex, Semantic Scholar, Docling (MIT), hardikpandya/stop-slop (MIT)
