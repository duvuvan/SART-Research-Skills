# HTML Anything Export Patterns for SART

## Purpose

Use this reference when improving SART HTML exports. It adapts ideas from `nexu-io/html-anything` for research graph outputs without vendoring the upstream Next.js application.

`html-anything` is an Apache-2.0 project that treats HTML as the reader-facing deliverable, not merely a technical byproduct. Its strongest concepts for SART are:

- HTML is the final human-readable artifact.
- Markdown/JSON are intermediate authoring and data formats.
- Outputs should be browser-viewable without manual formatting.
- A polished HTML file should be shareable as-is.
- Export surfaces should support inspection and screenshot/PNG workflows.
- The viewer should be local-first and avoid uploading research content.

## Integration Boundary

Do not vendor `html-anything` into this skill. It is a full pnpm/Next.js workspace with agent adapters, template pickers, preview surfaces, and browser tests. SART only adopts the export philosophy and some UI/product principles.

SART keeps its own Python exporters:

- `export_cytoscape_html.py`
- `export_obsidian_html.py`
- `export_research_html_bundle.py`

## SART HTML Export Principles

### 1. HTML Is The Reader Surface

Every generated HTML artifact should be useful when opened directly in a browser:

```text
05_Integrity/graph/research_graph.html
05_Integrity/graph/obsidian_notes.html
05_Integrity/graph/research_html/index.html
```

Do not require users to inspect raw JSON, raw Markdown, or Cytoscape elements unless they are debugging.

### 2. Single-Purpose Viewers

Keep each viewer focused:

| Viewer | Purpose |
|---|---|
| `research_graph.html` | Interactive network exploration |
| `obsidian_notes.html` | Searchable note and wikilink navigation |
| `research_html/index.html` | Project-level dashboard linking graph, notes, crosswalks, and source artifacts |

### 3. Local-First

Generated HTML should run from local files. It must not upload source text, graph data, notes, manuscript drafts, or metadata.

CDN dependencies are acceptable only when documented. If a CDN fails, the viewer should display a clear error rather than a blank page.

### 4. No Escaped JSON Payloads

When embedding data, use:

```html
<script id="graph-data" type="application/json">...</script>
```

Then parse with:

```javascript
const payload = JSON.parse(document.getElementById('graph-data').textContent);
```

Do not HTML-escape the JSON payload with `&quot;`. Only escape `</script>` and JavaScript line separators.

### 5. Research-Specific Controls

For network graphs, prefer controls that help interpretation:

- node-type filters.
- label toggle.
- search over metadata.
- neighborhood focus.
- provenance sidebar.
- layout switching.
- PNG export.

Avoid decorative animation that makes dense scientific graphs harder to read.

### 6. Reader-Ready Dashboard

For a project-level HTML bundle, include:

- project title.
- artifact status.
- links to graph, notes, Mermaid, Cytoscape JSON, and research graph JSON.
- embedded preview panels when local browser security allows it.
- clear note that claim evidence remains governed by `citation_crosswalk_*.md`.

## Recommended Workflow

After graph and note exports:

```bash
python "<skill>/scripts/export_cytoscape_html.py" --cytoscape "<project>/05_Integrity/graph/cytoscape.json" --out "<project>/05_Integrity/graph/research_graph.html"
python "<skill>/scripts/export_obsidian_html.py" --notes-dir "<project>/05_Integrity/graph/obsidian" --out "<project>/05_Integrity/graph/obsidian_notes.html"
python "<skill>/scripts/export_research_html_bundle.py" --project "<project>" --out "<project>/05_Integrity/graph/research_html/index.html"
```

## Attribution

When describing this integration, say:

```text
SART Research Graph Workflow adopts HTML export principles inspired by nexu-io/html-anything, especially the idea that HTML is the final reader-facing artifact. It does not vendor or redistribute html-anything.
```
