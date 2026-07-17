#!/usr/bin/env python3
"""Export Cytoscape.js element JSON to a browser-viewable HTML graph."""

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
  <script src="https://unpkg.com/cytoscape@3.29.2/dist/cytoscape.min.js"></script>
  <style>
    html, body {{
      height: 100%;
      margin: 0;
      font-family: Arial, Helvetica, sans-serif;
      color: #1f2933;
      background: #f6f7f9;
    }}
    body {{
      display: grid;
      grid-template-columns: 320px minmax(0, 1fr);
      min-height: 100vh;
    }}
    aside {{
      border-right: 1px solid #d9dee7;
      background: #ffffff;
      padding: 16px;
      overflow: auto;
      z-index: 2;
    }}
    main {{
      position: relative;
      min-width: 0;
      min-height: 100vh;
    }}
    #cy {{
      position: absolute;
      inset: 0;
      background: #fbfcfe;
    }}
    h1 {{
      font-size: 18px;
      line-height: 1.25;
      margin: 0 0 8px;
    }}
    .meta {{
      color: #5d6978;
      font-size: 13px;
      margin-bottom: 14px;
    }}
    label {{
      display: block;
      font-size: 12px;
      font-weight: 700;
      color: #344054;
      margin: 12px 0 6px;
    }}
    input, select {{
      width: 100%;
      box-sizing: border-box;
      padding: 8px 9px;
      border: 1px solid #cbd3df;
      border-radius: 6px;
      font-size: 13px;
      background: #ffffff;
    }}
    button {{
      width: 100%;
      margin-top: 8px;
      padding: 8px 10px;
      border: 1px solid #aab6c7;
      border-radius: 6px;
      background: #f2f5f9;
      cursor: pointer;
      font-size: 13px;
    }}
    button:hover {{ background: #e8edf5; }}
    .stats {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin: 12px 0;
    }}
    .stat {{
      border: 1px solid #dde3ec;
      border-radius: 6px;
      padding: 8px;
      background: #fafbfc;
    }}
    .stat b {{
      display: block;
      font-size: 18px;
    }}
    .stat span {{
      font-size: 11px;
      color: #667085;
    }}
    #details {{
      margin-top: 12px;
      border-top: 1px solid #e4e8ef;
      padding-top: 12px;
      font-size: 13px;
      white-space: pre-wrap;
      word-break: break-word;
      line-height: 1.35;
    }}
    .legend {{
      display: grid;
      gap: 6px;
      margin-top: 12px;
      font-size: 12px;
    }}
    .legend div {{
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .dot {{
      width: 12px;
      height: 12px;
      border-radius: 999px;
      display: inline-block;
      border: 1px solid rgba(0,0,0,.12);
      flex: 0 0 auto;
    }}
    .filter-list {{
      display: grid;
      gap: 6px;
      margin-top: 6px;
      font-size: 12px;
    }}
    .check-row {{
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 5px 6px;
      border: 1px solid #e5eaf2;
      border-radius: 6px;
      background: #fafbfc;
    }}
    .check-row input {{
      width: auto;
      margin: 0;
    }}
    .check-row span {{
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}
    .error {{
      position: absolute;
      left: 24px;
      right: 24px;
      top: 24px;
      z-index: 10;
      border: 1px solid #f0b4b4;
      background: #fff4f4;
      color: #842029;
      padding: 14px;
      border-radius: 8px;
      display: none;
    }}
    @media (max-width: 860px) {{
      body {{ grid-template-columns: 1fr; grid-template-rows: auto 70vh; }}
      aside {{ border-right: 0; border-bottom: 1px solid #d9dee7; max-height: 44vh; }}
      main {{ min-height: 70vh; }}
    }}
  </style>
</head>
<body>
  <aside>
    <h1>{title}</h1>
    <div class="meta">Claim-evidence research graph</div>

    <div class="stats">
      <div class="stat"><b id="nodeCount">0</b><span>nodes</span></div>
      <div class="stat"><b id="edgeCount">0</b><span>edges</span></div>
    </div>

    <label for="search">Search label / id / metadata</label>
    <input id="search" placeholder="e.g. PCA, QC Score, Abstract">

    <button id="fitBtn">Fit graph</button>
    <button id="clearBtn">Clear highlight</button>
    <button id="labelBtn">Hide labels</button>
    <button id="pngBtn">Export PNG</button>

    <label for="layout">Layout</label>
    <select id="layout">
      <option value="cose">Cose</option>
      <option value="breadthfirst">Breadthfirst</option>
      <option value="circle">Circle</option>
      <option value="grid">Grid</option>
    </select>

    <label>Node type filter</label>
    <div class="filter-list" id="nodeTypeFilters"></div>

    <div class="legend">
      <div><span class="dot" style="background:#2563eb"></span>Claim</div>
      <div><span class="dot" style="background:#16a34a"></span>Evidence</div>
      <div><span class="dot" style="background:#9333ea"></span>Paper / source</div>
      <div><span class="dot" style="background:#f97316"></span>Manuscript section</div>
      <div><span class="dot" style="background:#dc2626"></span>Counter-evidence</div>
      <div><span class="dot" style="background:#0891b2"></span>Method / dataset</div>
      <div><span class="dot" style="background:#0e7490"></span>Manuscript statement</div>
      <div><span class="dot" style="background:#22c55e"></span>Exact evidence span</div>
      <div><span class="dot" style="background:#db2777"></span>Citation act</div>
    </div>

    <div id="details">Click a node or edge to inspect provenance.</div>
  </aside>

  <main>
    <div id="cy"></div>
    <div class="error" id="error"></div>
  </main>

  <script id="graph-data" type="application/json">{graph_json}</script>
  <script>
    function showError(message) {{
      const error = document.getElementById('error');
      error.textContent = message;
      error.style.display = 'block';
    }}

    let payload = null;
    try {{
      payload = JSON.parse(document.getElementById('graph-data').textContent);
    }} catch (err) {{
      showError(`Could not parse embedded graph JSON: ${{err.message}}`);
    }}

    const elements = payload ? (payload.elements || payload) : [];
    const nodeElements = elements.filter(e => e.group === 'nodes' || !e.data?.source);
    const edgeElements = elements.filter(e => e.group === 'edges' || e.data?.source);

    document.getElementById('nodeCount').textContent = nodeElements.length;
    document.getElementById('edgeCount').textContent = edgeElements.length;

    const colorByType = {{
      Claim: '#2563eb',
      Evidence: '#16a34a',
      Paper: '#9333ea',
      ManuscriptSection: '#f97316',
      CounterEvidence: '#dc2626',
      Limitation: '#64748b',
      Method: '#0891b2',
      Dataset: '#0f766e',
      Standard: '#7c3aed',
      Recommendation: '#ca8a04',
      Manuscript: '#334155',
      ManuscriptStatement: '#0e7490',
      EvidenceSpan: '#22c55e',
      CitationAct: '#db2777'
    }};

    if (!payload) {{
      document.getElementById('cy').style.display = 'none';
    }} else if (!window.cytoscape) {{
      showError('Cytoscape.js did not load. Open this file with internet access or bundle Cytoscape locally.');
    }} else {{
      const cy = cytoscape({{
        container: document.getElementById('cy'),
        elements,
        wheelSensitivity: 0.18,
        minZoom: 0.08,
        maxZoom: 3,
        style: [
          {{
            selector: 'node',
            style: {{
              'background-color': ele => colorByType[ele.data('type')] || '#6b7280',
              'label': ele => ele.data('label') || ele.data('id'),
              'font-size': 8,
              'text-wrap': 'wrap',
              'text-max-width': 118,
              'color': '#111827',
              'text-valign': 'bottom',
              'text-halign': 'center',
              'text-margin-y': 5,
              'text-background-color': '#ffffff',
              'text-background-opacity': 0.78,
              'text-background-padding': 2,
              'width': ele => ['Manuscript', 'ManuscriptSection'].includes(ele.data('type')) ? 34 : ele.data('type') === 'ManuscriptStatement' ? 28 : 22,
              'height': ele => ['Manuscript', 'ManuscriptSection'].includes(ele.data('type')) ? 34 : ele.data('type') === 'ManuscriptStatement' ? 28 : 22,
              'border-width': 1,
              'border-color': '#ffffff'
            }}
          }},
          {{
            selector: 'edge',
            style: {{
              'width': 1.2,
              'line-color': '#aab4c3',
              'target-arrow-color': '#aab4c3',
              'target-arrow-shape': 'triangle',
              'curve-style': 'bezier',
              'opacity': 0.62,
              'label': ''
            }}
          }},
          {{ selector: 'edge[type = "supports"]', style: {{ 'line-color': '#16a34a', 'target-arrow-color': '#16a34a' }} }},
          {{ selector: 'edge[type = "contradicts"]', style: {{ 'line-color': '#dc2626', 'target-arrow-color': '#dc2626' }} }},
          {{ selector: 'edge[type = "qualifies"]', style: {{ 'line-color': '#f97316', 'target-arrow-color': '#f97316' }} }},
          {{ selector: 'edge[type = "cites_for"], edge[type = "cites_source"]', style: {{ 'line-color': '#db2777', 'target-arrow-color': '#db2777', 'line-style': 'dashed' }} }},
          {{
            selector: '.highlight',
            style: {{
              'background-color': '#facc15',
              'line-color': '#facc15',
              'target-arrow-color': '#facc15',
              'opacity': 1,
              'z-index': 999,
              'border-width': 3,
              'border-color': '#111827'
            }}
          }},
          {{ selector: '.faded', style: {{ 'opacity': 0.08 }} }}
          ,
          {{ selector: '.typeHidden', style: {{ 'display': 'none' }} }},
          {{ selector: 'node.labelsHidden', style: {{ 'label': '' }} }}
        ],
        layout: {{
          name: 'cose',
          animate: false,
          fit: true,
          padding: 55,
          nodeRepulsion: 10000,
          nodeOverlap: 18,
          idealEdgeLength: 115,
          edgeElasticity: 90,
          nestingFactor: 1.2,
          gravity: 0.18,
          numIter: 1600
        }}
      }});

      function showDetails(ele) {{
        const data = ele.data();
        document.getElementById('details').textContent = JSON.stringify(data, null, 2);
      }}

      function clearHighlight() {{
        cy.elements().removeClass('highlight faded focusDim');
      }}

      function currentSelectedTypes() {{
        return new Set(Array.from(document.querySelectorAll('[data-type-filter]'))
          .filter(input => input.checked)
          .map(input => input.value));
      }}

      function updateVisibleCounts() {{
        document.getElementById('nodeCount').textContent = cy.nodes().filter(n => !n.hasClass('typeHidden')).length;
        document.getElementById('edgeCount').textContent = cy.edges().filter(e => !e.hasClass('typeHidden')).length;
      }}

      function applyTypeFilters() {{
        const selected = currentSelectedTypes();
        cy.batch(() => {{
          cy.nodes().forEach(node => {{
            const visible = selected.has(node.data('type') || 'Other');
            node.toggleClass('typeHidden', !visible);
          }});
          cy.edges().forEach(edge => {{
            const hidden = edge.source().hasClass('typeHidden') || edge.target().hasClass('typeHidden');
            edge.toggleClass('typeHidden', hidden);
          }});
        }});
        updateVisibleCounts();
        applySearch(false);
      }}

      function buildTypeFilters() {{
        const types = Array.from(new Set(cy.nodes().map(node => node.data('type') || 'Other'))).sort();
        const container = document.getElementById('nodeTypeFilters');
        container.innerHTML = types.map(type => `
          <label class="check-row" title="${{type}}">
            <input type="checkbox" data-type-filter value="${{type}}" checked>
            <span><span class="dot" style="background:${{colorByType[type] || '#6b7280'}}"></span>${{type}}</span>
          </label>
        `).join('');
        container.querySelectorAll('[data-type-filter]').forEach(input => input.addEventListener('change', applyTypeFilters));
      }}

      function visibleElements() {{
        return cy.elements().filter(ele => !ele.hasClass('typeHidden'));
      }}

      function applySearch(shouldFit = true) {{
        clearHighlight();
        const q = document.getElementById('search').value.trim().toLowerCase();
        if (!q) return;

        const hits = visibleElements().filter(ele =>
          JSON.stringify(ele.data()).toLowerCase().includes(q)
        );

        visibleElements().addClass('faded');
        hits.removeClass('faded').addClass('highlight');
        hits.connectedEdges().removeClass('faded').addClass('highlight');
        hits.connectedEdges().connectedNodes().filter(ele => !ele.hasClass('typeHidden')).removeClass('faded');

        if (shouldFit && hits.length) {{
          cy.fit(hits.union(hits.connectedEdges().connectedNodes()), 70);
        }}
      }}

      function focusNeighborhood(node) {{
        clearHighlight();
        const neighborhood = node.closedNeighborhood().filter(ele => !ele.hasClass('typeHidden'));
        visibleElements().addClass('faded');
        neighborhood.removeClass('faded').addClass('highlight');
        cy.fit(neighborhood, 70);
      }}

      function runLayout(name) {{
        const opts = name === 'cose'
          ? {{
              name,
              animate: false,
              fit: true,
              padding: 55,
              nodeRepulsion: 10000,
              nodeOverlap: 18,
              idealEdgeLength: 115,
              edgeElasticity: 90,
              nestingFactor: 1.2,
              gravity: 0.18,
              numIter: 1600
            }}
          : {{ name, animate: false, fit: true, padding: 55 }};
        cy.layout(opts).run();
      }}

      buildTypeFilters();
      updateVisibleCounts();

      cy.on('tap', 'node', e => {{
        showDetails(e.target);
        focusNeighborhood(e.target);
      }});
      cy.on('tap', 'edge', e => showDetails(e.target));
      cy.on('tap', e => {{
        if (e.target === cy) {{
          document.getElementById('search').value = '';
          clearHighlight();
          applyTypeFilters();
        }}
      }});
      document.getElementById('search').addEventListener('input', () => applySearch(true));
      document.getElementById('clearBtn').addEventListener('click', () => {{
        document.getElementById('search').value = '';
        clearHighlight();
        applyTypeFilters();
        cy.fit(visibleElements(), 55);
      }});
      document.getElementById('fitBtn').addEventListener('click', () => cy.fit(visibleElements(), 55));
      document.getElementById('labelBtn').addEventListener('click', event => {{
        const labelsHidden = !cy.nodes()[0]?.hasClass('labelsHidden');
        cy.nodes().toggleClass('labelsHidden', labelsHidden);
        event.target.textContent = labelsHidden ? 'Show labels' : 'Hide labels';
      }});
      document.getElementById('pngBtn').addEventListener('click', () => {{
        const a = document.createElement('a');
        a.href = cy.png({{ full: true, scale: 2, bg: '#ffffff' }});
        a.download = 'research-graph.png';
        a.click();
      }});
      document.getElementById('layout').addEventListener('change', e => runLayout(e.target.value));
    }}
  </script>
</body>
</html>
"""


def json_for_script(value: object) -> str:
    """Serialize JSON safely for an application/json script tag."""
    return (
        json.dumps(value, ensure_ascii=False)
        .replace("</", "<\\/")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cytoscape", required=True, help="Input cytoscape.json from export_cytoscape.py")
    parser.add_argument("--out", required=True, help="Output HTML file")
    parser.add_argument("--title", default="SART Research Graph Viewer", help="HTML page title")
    args = parser.parse_args()

    payload = json.loads(Path(args.cytoscape).read_text(encoding="utf-8"))
    rendered = HTML_TEMPLATE.format(
        title=html.escape(args.title),
        graph_json=json_for_script(payload),
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(rendered, encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
