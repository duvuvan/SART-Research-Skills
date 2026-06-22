# SART Research Skills

> **From research question to defensible scientific publication.**

[![Version](https://img.shields.io/badge/version-v1.2.0-blue)](https://github.com/your-org/SART-Research-Skills/releases/tag/v1.2.0)
[![License: CC BY-NC 4.0](https://img.shields.io/badge/license-CC%20BY--NC%204.0-lightgrey)](https://creativecommons.org/licenses/by-nc/4.0/)
[![Skills](https://img.shields.io/badge/skills-5-green)]()
[![Platform](https://img.shields.io/badge/platform-Claude.ai%20%7C%20Claude%20Code%20%7C%20Cowork-purple)]()

A suite of five integrated AI research skills for the complete academic research workflow — from literature review to publication-ready manuscript. Designed for rigorous academic and scientific writing across all disciplines.

---

## What Is SART?

**SART** (*Science and Reference Testing Department*) is an evidence-governance layer that sits between reading literature and writing prose. The central principle: **do not write manuscript claims until the evidence relationships are explicit and auditable**.

```
Research question
  → source library
  → claim extraction
  → claim-evidence crosswalk
  → argument graph
  → visualization / export
  → manuscript writing
  → scientific anti-slop polish
```

---

## The Five Skills

| Skill | Version | Role |
|-------|---------|------|
| [`sart-research-graph`](./sart-research-graph/) | v1.0.0 | **Evidence control layer** — argument graph, claim extraction, crosswalk verification, provenance, Mermaid/Obsidian/HTML export |
| [`deep-research`](./deep-research/) | v2.9.4 | 13-agent literature research — socratic guidance, PRISMA systematic review, fact-check |
| [`academic-paper`](./academic-paper/) | v3.2.0 | 12-agent paper writing — IMRaD/review/case study, LaTeX, bilingual abstract, revision coaching |
| [`academic-paper-reviewer`](./academic-paper-reviewer/) | v1.10.0 | 7-agent peer review — EIC + 3 reviewers + Devil's Advocate + calibration mode |
| [`academic-pipeline`](./academic-pipeline/) | v3.12.0 | 10-stage primary orchestrator with evidence-layer touchpoints (Stages 0, 1.5, 13) — research → integrity check → review → revise → finalize |

---

## SART Research Suite

```
sart-research-suite             Router/orchestrator
├── sart-deep-research          PRISMA, screening, RoB, meta-analysis
├── sart-research-graph         Claim/evidence/argument graph
├── sart-paper-writing          Drafting, format, revision, disclosure
├── sart-paper-reviewer         Multi-reviewer, calibration, re-review
├── sart-integrity              Citation/claim/data/figure verification
└── shared                      Schemas, passport, gates, templates
```

### Component feature summary

- `sart-research-suite` — router and orchestrator for the full SART workflow, enforcing stage boundaries, checkpoints, passport resume, audit gates, and cross-skill handoffs.
- `sart-deep-research` — systematic literature research with PRISMA screening, source triage, risk-of-bias assessment, evidence synthesis, and optional meta-analysis support.
- `sart-research-graph` — claim/evidence/argument graph builder with provenance validation, claim extraction, citation crosswalks, and Mermaid/Obsidian export.
- `sart-paper-writing` — manuscript drafting, outline and structure generation, revision support, formatting conversion, bilingual abstract drafting, and disclosure/reporting guidance.
- `sart-paper-reviewer` — multi-reviewer orchestration, reviewer calibration, Devil's Advocate analysis, review decision support, and re-review after revision.
- `sart-integrity` — verification gate for citations, claims, data, figures, and provenance across draft and final validation cycles.
- `shared` — shared schemas, Material Passport definitions, gating templates, cross-skill contracts, handoff standards, and reusable templates.

## SART Full Pipeline

> Note: `academic-pipeline` orchestrates the complete 13-stage sequence including `sart-research-graph` touchpoints at Stage 0, Stage 1.5, and Stage 13 to strengthen intake, claim verification, and anti-slop auditing.

```
[Stage 0]   sart-research-graph  ── Intake, evidence framing, scope definition
                ↕ (parallel / iterative)
[Stage 1]   deep-research        ── Literature search, Socratic guidance, synthesis
                ↓
[Stage 1.5] sart-research-graph  ── Claim extraction, crosswalk verification, graph build
                ↓
[Stage 2]   academic-paper       ── Draft manuscript from verified argument graph
                ↓
[Stage 2.5] academic-pipeline    ── Integrity verification (claim-source audit)
                ↓
[Stage 3]   academic-paper-reviewer ── 5-panel peer review
                ↓
[Stage 4]   academic-paper       ── Revision
                ↓
[Stage 3']  academic-paper-reviewer ── Verification review report: revision response checklist
                ↓
[Stage 4']  academic-paper       ── Second revised draft (if needed)
                ↓
[Stage 4.5] academic-pipeline    ── Final integrity check
                ↓
[Stage 5]   academic-paper       ── Format + finalize (MD → DOCX → LaTeX → PDF)
                ↓
[Stage 6]   academic-pipeline    ── Process summary (Paper creation record)
                ↓
[Stage 13]  sart-research-graph  ── Scientific anti-slop pass
```

---

## Quick Start

### Option A — Claude.ai Project Knowledge

1. Clone or download this repository
2. Create a **Project** on [claude.ai](https://claude.ai)
3. Open **Project Knowledge** → **Add Content** → **Upload Files**
4. Upload the `SKILL.md` from each skill folder you want to use
5. For best results, also upload the key `references/` files for each skill
6. Start chatting:

```
Use sart-research-graph to set up an evidence-governance workflow for my literature review on [topic].
```

```
Use deep-research to guide my research on [topic].
```

```
Use academic-pipeline to run the full research-to-publication workflow for my paper.
```

### Option B — Claude Code (CLI)

```bash
# Clone to your project's .claude/skills directory
cd /path/to/your/project
mkdir -p .claude/skills
git clone https://github.com/duvuvan/SART-Research-Skills.git .claude/skills/SART-Research-Skills
```

Each skill folder is auto-discovered by Claude Code. Start:

```bash
claude
> Use sart-research-graph to build an argument graph from my BibTeX file.
```

### Option C — Claude Cowork (Desktop)

1. Clone this repo to a local folder
2. Open Claude Desktop → **Cowork** tab
3. Select the cloned `SART-Research-Skills` folder as working directory
4. Skills auto-load from `SKILL.md` files

---

## Feature Highlights

### `sart-research-graph` — Evidence Layer

- **Argument graph** from `citation_crosswalk_*.md` files → `research_graph.json`
- **Inline visualization** (no scripts needed): Mermaid, Obsidian Canvas JSON, relationship tables
- **Obsidian-style notes** export with YAML frontmatter and `[[wikilinks]]`
- **Interactive HTML viewer** via Cytoscape.js (search, filter, provenance sidebar)
- **BibTeX / Zotero / CSL JSON ingestion** via Python scripts
- **OpenAlex + Semantic Scholar enrichment** (optional)
- **Docling PDF normalization** (optional, MIT-licensed adapter)
- **Scientific anti-slop pass** — separate draft + comparison table, user approval required

### `deep-research` — Literature Research

- 7 modes: `full`, `quick`, `socratic`, `lit-review`, `fact-check`, `systematic-review`, `review`
- PRISMA 2020-compliant systematic review with meta-analysis
- Socratic guided research with SCR (State-Challenge-Reflect) loop
- Citation graph module — auto-suggests after Phase 3

### `academic-paper` — Paper Writing

- 10 modes: `full`, `plan`, `outline-only`, `revision`, `revision-coach`, `abstract-only`, `lit-review`, `format-convert`, `citation-check`, `disclosure`
- Style Calibration — learn your writing voice from past papers
- Human Rewrite module — de-AI prose with before/after comparison
- LaTeX + DOCX (Pandoc) + PDF output; APA 7 / IEEE / Chicago / Vancouver

### `academic-paper-reviewer` — Peer Review

- 5 independent reviewers: EIC + Methodology + Domain + Perspective + Devil's Advocate
- 0–100 quality rubrics with decision mapping (Accept / Minor / Major / Reject)
- Calibration mode — measures reviewer FNR/FPR against gold set
- Sprint contract hard gate (v3.6.2) — paper-blind pre-commitment

### `academic-pipeline` — Full Orchestrator

- Core pipeline stages with mandatory integrity checks at Stage 2.5 and 4.5, plus evidence-layer touchpoints at Stage 0, 1.5, and 13
- Adaptive checkpoints (FULL / SLIM / MANDATORY)
- Cross-session resume via Material Passport
- Collaboration depth observer (advisory)
- Claim-source alignment audit (opt-in, `ARS_CLAIM_AUDIT=1`)

---

---

## Repository Structure

```
SART-Research-Skills/
│
├── README.md                          ← this file
├── CHANGELOG.md                       ← version history
├── LICENSE                            ← CC BY-NC 4.0
├── NOTICE.md                          ← attribution & provenance
├── QUICKSTART.md                      ← 5-minute setup guide
├── requirements-optional.txt          ← optional Python dependencies
│
├── sart-research-graph/               ← SART evidence layer (NEW)
│   ├── SKILL.md
│   ├── references/
│   │   ├── claim-taxonomy.md
│   │   ├── graph-schema.md
│   │   ├── citation-provenance-rules.md
│   │   ├── citation-graph-visual.md
│   │   ├── claim-source-linking.md
│   │   └── scientific-anti-slop-writing.md
│   ├── scripts/                       ← Python graph scripts (see QUICKSTART.md)
│   └── templates/
│
├── deep-research/                     ← ARS deep-research v2.9.4 + SART extensions
│   ├── SKILL.md
│   ├── agents/                        ← 13 agent definitions
│   ├── references/                    ← 25 reference files
│   └── templates/
│
├── academic-paper/                    ← ARS academic-paper v3.2.0 + SART extensions
│   ├── SKILL.md
│   ├── agents/                        ← 12 agent definitions
│   ├── references/                    ← 27 reference files
│   └── templates/
│
├── academic-paper-reviewer/           ← ARS academic-paper-reviewer v1.10.0
│   ├── SKILL.md
│   ├── agents/                        ← 7 agent definitions
│   ├── references/
│   └── templates/
│
├── academic-pipeline/                 ← ARS academic-pipeline v3.12.0 + SART extensions
│   ├── SKILL.md
│   ├── agents/                        ← 5 agent definitions
│   └── references/                    ← 18 reference files
│
└── shared/                            ← Cross-skill shared resources
    ├── handoff_schemas.md
    ├── style_calibration_protocol.md
    ├── collaboration_depth_rubric.md
    └── contracts/                     ← JSON schemas
```

---

## Routing Guide

| Your situation | Skill | Mode |
|---------------|-------|------|
| No research question yet — need guidance | `deep-research` | `socratic` |
| Have RQ, need comprehensive literature review | `deep-research` | `full` or `lit-review` |
| Need to build a citation/argument graph | `sart-research-graph` | full workflow |
| Quick Mermaid/Obsidian graph from a source list | `sart-research-graph` | inline mode |
| Audit citations in one section | `sart-research-graph` | claim-source-linking standalone |
| Ready to write a paper | `academic-paper` | `plan` → `full` |
| Have a draft, need peer review | `academic-paper-reviewer` | `full` |
| Have a draft, want to reduce AI-slop | `sart-research-graph` | anti-slop pass |
| Run the complete research → publication pipeline | `academic-pipeline` | full |

---

## Attribution & License

**SART Research Skills** is licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

This repository integrates and extends:

| Component | Source | License | Use in this repo |
|-----------|--------|---------|-----------------|
| `deep-research`, `academic-paper`, `academic-paper-reviewer`, `academic-pipeline` | [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) by Cheng-I Wu | CC BY-NC 4.0 | Preserved verbatim + SART extensions added |
| `sart-research-graph` workflow | SART Research Graph Workflow (original) | CC BY-NC 4.0 | Rebuilt as Claude skill |
| Citation graph, claim-source linking, human rewrite modules | Original additions | CC BY-NC 4.0 | New |

**Inspiration sources** (not vendored, not redistributed):
- [Imbad0202/academic-research-skills-codex](https://github.com/Imbad0202/academic-research-skills-codex) — Codex-native workflow packaging (CC BY-NC 4.0)
- [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) — Anti-AI-slop writing principles (MIT)
- [Cytoscape.js](https://cytoscape.org/) — Graph visualization target (MIT)
- OpenAlex API / Semantic Scholar API — Metadata enrichment (open APIs)
- Docling ([docling-project/docling](https://github.com/docling-project/docling)) — Document normalization (MIT, optional dependency)

Attribution format when citing this repo:

```
SART Research Skills v1.0.0
https://github.com/your-org/SART-Research-Skills
Based on Academic Research Skills by Cheng-I Wu (CC BY-NC 4.0)
https://github.com/Imbad0202/academic-research-skills
```

---

## Performance Notes

| Skill | Token estimate (typical run) |
|-------|------------------------------|
| `sart-research-graph` inline (no scripts) | 2,000–8,000 |
| `deep-research` full mode | 20,000–60,000 |
| `academic-paper` full mode | 80,000–200,000 |
| `academic-paper-reviewer` full | 30,000–80,000 |
| `academic-pipeline` complete run | 200,000–400,000+ |

Recommended model: **Claude Sonnet 4.6** (balanced) or **Claude Opus 4.6** (full pipeline). Max plan or API with extended context recommended for `academic-pipeline`.

---

## Version History

See [CHANGELOG.md](./CHANGELOG.md).

**v1.0.0** (2026-06-10) — Initial release. Full integration of SART Research Graph Workflow + Academic Research Skills suite.
