#!/usr/bin/env python3
"""Create a browser-viewable SART research HTML dashboard."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path


HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <style>
    :root {{
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      --bg: #f6f7f9;
      --panel: #ffffff;
      --text: #1f2937;
      --muted: #667085;
      --border: #d8dee9;
      --accent: #2563eb;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--bg); color: var(--text); }}
    header {{
      padding: 22px 28px;
      background: var(--panel);
      border-bottom: 1px solid var(--border);
    }}
    h1 {{ margin: 0; font-size: 22px; line-height: 1.2; }}
    .subtitle {{ margin-top: 6px; color: var(--muted); font-size: 14px; }}
    main {{ max-width: 1180px; margin: 0 auto; padding: 22px; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
    }}
    .card {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 16px;
      min-height: 116px;
    }}
    .card h2 {{ margin: 0 0 8px; font-size: 16px; }}
    .card p {{ margin: 0 0 12px; color: var(--muted); font-size: 13px; line-height: 1.45; }}
    .links {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    a.button {{
      display: inline-flex;
      align-items: center;
      min-height: 32px;
      padding: 0 10px;
      border: 1px solid var(--border);
      border-radius: 6px;
      color: var(--accent);
      background: #f8fbff;
      text-decoration: none;
      font-size: 13px;
    }}
    a.button.missing {{
      color: var(--muted);
      background: #f5f5f5;
      pointer-events: none;
    }}
    .status {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 10px;
      margin-bottom: 14px;
    }}
    .stat {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px;
    }}
    .stat b {{ display: block; font-size: 20px; }}
    .stat span {{ color: var(--muted); font-size: 12px; }}
    iframe {{
      width: 100%;
      height: 580px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: white;
    }}
    .preview {{
      margin-top: 16px;
      display: grid;
      gap: 14px;
    }}
    .note {{
      margin-top: 16px;
      color: var(--muted);
      font-size: 13px;
      line-height: 1.5;
    }}
    @media (max-width: 860px) {{
      .grid, .status {{ grid-template-columns: 1fr; }}
      main {{ padding: 14px; }}
      iframe {{ height: 460px; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>{title}</h1>
    <div class="subtitle">Reader-ready HTML bundle for claim-evidence graph review.</div>
  </header>
  <main>
    <section class="status">
      <div class="stat"><b>{node_count}</b><span>graph nodes</span></div>
      <div class="stat"><b>{edge_count}</b><span>graph edges</span></div>
      <div class="stat"><b>{note_count}</b><span>exported notes</span></div>
      <div class="stat"><b>{crosswalk_count}</b><span>crosswalk files</span></div>
    </section>

    <section class="grid">
      {cards}
    </section>

    <section class="preview">
      {previews}
    </section>

    <p class="note">
      This dashboard is an HTML reading surface. It does not replace citation crosswalk review.
      Claims remain governed by source-location evidence in <code>citation_crosswalk_*.md</code>.
    </p>
  </main>
</body>
</html>
"""


def rel(out: Path, target: Path) -> str:
    try:
        return target.resolve().relative_to(out.parent.resolve()).as_posix()
    except ValueError:
        return target.resolve().as_posix()


def button(out: Path, path: Path, label: str) -> str:
    if path.exists():
        return f'<a class="button" href="{html.escape(rel(out, path))}">{html.escape(label)}</a>'
    return f'<a class="button missing">{html.escape(label)} missing</a>'


def card(out: Path, title: str, description: str, links: list[tuple[Path, str]]) -> str:
    link_html = "\n".join(button(out, path, label) for path, label in links)
    return f"""
      <article class="card">
        <h2>{html.escape(title)}</h2>
        <p>{html.escape(description)}</p>
        <div class="links">{link_html}</div>
      </article>
    """


def iframe(out: Path, path: Path, title: str) -> str:
    if not path.exists():
        return ""
    return f"""
      <article>
        <h2>{html.escape(title)}</h2>
        <iframe src="{html.escape(rel(out, path))}" title="{html.escape(title)}"></iframe>
      </article>
    """


def graph_counts(path: Path) -> tuple[int, int]:
    if not path.exists():
        return 0, 0
    graph = json.loads(path.read_text(encoding="utf-8"))
    return len(graph.get("nodes", [])), len(graph.get("edges", []))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="Research project directory")
    parser.add_argument("--out", required=True, help="Output index.html path")
    parser.add_argument("--title", default="SART Research HTML Bundle", help="Dashboard title")
    args = parser.parse_args()

    project = Path(args.project)
    out = Path(args.out)
    graph_json = project / "graph" / "research_graph.json"
    cytoscape_json = project / "graph" / "cytoscape.json"
    graph_html = project / "graph" / "research_graph.html"
    mermaid = project / "graph" / "argument_graph.mmd"
    obsidian_dir = project / "exports" / "obsidian"
    obsidian_html = project / "exports" / "obsidian_notes.html"
    graphical_abstract = project / "exports" / "graphical_abstract.html"
    graphical_abstract_svg = project / "exports" / "graphical_abstract.svg"
    enrichment_report = project / "graph" / "enrichment_report.json"
    crosswalks = sorted(project.rglob("citation_crosswalk_*.md"))
    node_count, edge_count = graph_counts(graph_json)
    note_count = len(list(obsidian_dir.rglob("*.md"))) if obsidian_dir.exists() else 0

    cards = [
        card(
            out,
            "Interactive Graph",
            "Inspect claim, evidence, paper, and section relationships in a browser.",
            [(graph_html, "Open graph HTML"), (cytoscape_json, "Cytoscape JSON"), (graph_json, "Research graph JSON")],
        ),
        card(
            out,
            "Research Notes",
            "Browse exported Obsidian-style notes and wikilinks without opening raw Markdown.",
            [(obsidian_html, "Open notes HTML"), (obsidian_dir, "Notes folder")],
        ),
        card(
            out,
            "Crosswalks",
            "Review claim-source tables before approving manuscript prose.",
            [(path, path.name) for path in crosswalks[:4]],
        ),
        card(
            out,
            "Supporting Artifacts",
            "Open Mermaid graph and enrichment reports when available.",
            [(mermaid, "Mermaid graph"), (enrichment_report, "Enrichment report")],
        ),
        card(
            out,
            "Graphical Abstract",
            "Open the evidence-grounded visual summary generated from the research graph.",
            [(graphical_abstract, "Graphical abstract HTML"), (graphical_abstract_svg, "Graphical abstract SVG")],
        ),
    ]
    previews = [
        iframe(out, graph_html, "Graph Preview"),
        iframe(out, graphical_abstract, "Graphical Abstract Preview"),
        iframe(out, obsidian_html, "Notes Preview"),
    ]

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        HTML_TEMPLATE.format(
            title=html.escape(args.title),
            node_count=node_count,
            edge_count=edge_count,
            note_count=note_count,
            crosswalk_count=len(crosswalks),
            cards="\n".join(cards),
            previews="\n".join(previews),
        ),
        encoding="utf-8",
    )
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
