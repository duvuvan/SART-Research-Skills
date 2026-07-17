# SART Research Skills — Quick Start Guide

Get up and running in 5 minutes.

---

## Method 1: Claude.ai Project Knowledge (Recommended — no install)

**Minimum viable setup (upload 5 files):**

1. Go to [claude.ai](https://claude.ai) → **Projects** → **Create Project** → name it "SART Research"
2. Open the project → **Project Knowledge** → **Add Content** → **Upload Files**
3. Upload these 5 `SKILL.md` files:
   - `sart-research-graph/SKILL.md`
   - `deep-research/SKILL.md`
   - `academic-paper/SKILL.md`
   - `academic-paper-reviewer/SKILL.md`
   - `academic-pipeline/SKILL.md`
4. Start a conversation in the project

**For best results, also upload these reference files:**

```
sart-research-graph/references/domain-profile.md
sart-research-graph/references/claim-taxonomy.md
sart-research-graph/references/graph-schema.md
sart-research-graph/references/scientific-anti-slop-writing.md
deep-research/references/socratic_mode_protocol.md
academic-paper/references/writing_quality_check.md
academic-paper/references/human_rewrite_module.md
```

> **Note:** claude.ai Project Knowledge has a 200 KB per-file limit. All SKILL.md files in this repo are under that limit.

---

## Method 2: Claude Code (CLI)

```bash
# Navigate to your project
cd /path/to/your/project

# Create skills directory
mkdir -p .claude/skills

# Clone SART Research Skills
git clone https://github.com/your-org/SART-Research-Skills.git \
  .claude/skills/SART-Research-Skills

# Start Claude Code
claude
```

Skills are auto-discovered from `SKILL.md` files.

---

## Method 3: Claude Cowork (Desktop)

1. Clone this repo locally:
   ```bash
   git clone https://github.com/your-org/SART-Research-Skills.git ~/SART-Research-Skills
   ```
2. Open Claude Desktop → **Cowork** tab
3. Select `~/SART-Research-Skills` as working directory
4. Skills auto-load — say:
   ```
   Use sart-research-graph to start a new research project.
   ```

---

## First Prompts

### Start a new research project (evidence-first approach)
```
Use sart-research-graph to set up a new research project on [topic].
Define the research question, scope, and evidence requirements.
```

### Quick citation graph from a source list
```
Use sart-research-graph to build a Mermaid citation graph from these sources:
[paste your reference list]
```

### Guided literature search
```
Use deep-research to guide my research on [topic].
I'm not sure what my exact research question is yet.
```

### Full pipeline (research → paper)
```
Use academic-pipeline to run the complete workflow for a paper on [topic].
```

### Audit citations in a manuscript section
```
Use sart-research-graph to audit the citations in this passage:
[paste passage + reference list]
```

### Anti-slop polish pass
```
Use sart-research-graph to run the scientific anti-slop pass on this section.
Produce a separate revised draft and comparison table.
[paste section]
```

---

## Optional Python Scripts

The `sart-research-graph/scripts/` directory contains Python scripts for local graph generation. These require Python 3.8+ and no external dependencies (standard library only), except for optional features:

```bash
# Optional dependencies
pip install docling    # PDF/DOCX normalization
pip install pyyaml     # YAML-based project manifests
```

Core scripts work without any installation:
- `build_research_graph.py` — parse crosswalk Markdown → graph JSON
- `ingest_bibtex.py` — BibTeX → Paper nodes
- `export_mermaid.py` — graph → Mermaid
- `export_cytoscape_html.py` — graph → interactive HTML viewer
- `validate_graph_provenance.py` — provenance integrity check

See script headers for usage examples.

---

## Project Layout (recommended)

```
my_research_project/
  intake/
    research_question.md
    scope.md
  sources/
    bib/references.bib
    zotero/references.json
    papers/
  crosswalks/
    citation_crosswalk_introduction.md
    citation_crosswalk_discussion.md
  graph/
    research_graph.json
    argument_graph.mmd
    research_graph.html
  manuscript/
  exports/
    obsidian/
    research_html/
```

---

## Troubleshooting

**Skills not triggering?**
- Make sure SKILL.md files are in Project Knowledge, not just uploaded as regular files
- Use explicit skill names in prompts: `"Use sart-research-graph to..."`

**File size limit on claude.ai?**
- Each file must be under 200 KB — all SKILL.md files in this repo qualify
- For large reference files, upload the most relevant ones first

**Scripts not running?**
- Scripts require Claude Code or Cowork (not claude.ai web)
- In claude.ai, Claude can generate graph content inline without scripts
