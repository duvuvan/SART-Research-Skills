#!/usr/bin/env python3
"""Export a simple graphical abstract from a SART research graph."""

from __future__ import annotations

import argparse
import html
import json
import textwrap
from pathlib import Path


TYPE_ORDER = [
    ("ManuscriptSection", "Context"),
    ("Method", "Method"),
    ("Dataset", "Data"),
    ("Evidence", "Evidence"),
    ("Claim", "Claim"),
    ("Recommendation", "Implication"),
    ("Limitation", "Caveat"),
]


def shorten(text: str, limit: int = 120) -> str:
    cleaned = " ".join((text or "").split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 1].rstrip() + "..."


def pick_nodes(graph: dict, max_blocks: int) -> list[dict]:
    nodes = graph.get("nodes", [])
    picked: list[dict] = []
    used_ids: set[str] = set()
    for node_type, title in TYPE_ORDER:
        candidates = [n for n in nodes if n.get("type") == node_type and n.get("id") not in used_ids]
        if not candidates:
            continue
        node = candidates[0]
        used_ids.add(node.get("id", ""))
        picked.append(
            {
                "title": title,
                "type": node_type,
                "label": shorten(node.get("label") or node.get("id", "")),
                "id": node.get("id", ""),
            }
        )
        if len(picked) >= max_blocks:
            break
    if not picked:
        picked.append({"title": "Research", "type": "Project", "label": "No graph nodes found", "id": ""})
    return picked


def block_svg_text(text: str, x: int, y: int, width: int) -> str:
    lines: list[str] = []
    for paragraph in text.splitlines() or [text]:
        lines.extend(textwrap.wrap(paragraph, width=max(18, width // 8)) or [""])
    spans = []
    for idx, line in enumerate(lines[:4]):
        spans.append(f'<tspan x="{x}" y="{y + idx * 18}">{html.escape(line)}</tspan>')
    return "\n".join(spans)


def build_svg(blocks: list[dict], title: str) -> str:
    width = 1280
    height = 720
    margin = 70
    gap = 22
    block_count = len(blocks)
    block_w = int((width - 2 * margin - gap * (block_count - 1)) / block_count)
    block_h = 280
    y = 230
    palette = ["#2563eb", "#0891b2", "#16a34a", "#9333ea", "#f97316", "#64748b"]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(title)}">',
        '<rect width="1280" height="720" fill="#f8fafc"/>',
        '<text x="70" y="92" font-family="Arial, Helvetica, sans-serif" font-size="38" font-weight="700" fill="#111827">'
        + html.escape(title)
        + "</text>",
        '<text x="70" y="130" font-family="Arial, Helvetica, sans-serif" font-size="18" fill="#475569">Evidence-grounded visual summary generated from the SART research graph</text>',
    ]
    for i, block in enumerate(blocks):
        x = margin + i * (block_w + gap)
        color = palette[i % len(palette)]
        parts.extend(
            [
                f'<rect x="{x}" y="{y}" width="{block_w}" height="{block_h}" rx="16" fill="#ffffff" stroke="#dbe3ef" stroke-width="2"/>',
                f'<circle cx="{x + 36}" cy="{y + 40}" r="15" fill="{color}"/>',
                f'<text x="{x + 62}" y="{y + 47}" font-family="Arial, Helvetica, sans-serif" font-size="17" font-weight="700" fill="#111827">{html.escape(block["title"])}</text>',
                f'<text x="{x + 24}" y="{y + 96}" font-family="Arial, Helvetica, sans-serif" font-size="16" fill="#1f2937">',
                block_svg_text(block["label"], x + 24, y + 96, block_w - 48),
                "</text>",
                f'<text x="{x + 24}" y="{y + block_h - 28}" font-family="Arial, Helvetica, sans-serif" font-size="11" fill="#64748b">{html.escape(block["type"])} {html.escape(block["id"])}</text>',
            ]
        )
        if i < block_count - 1:
            ax = x + block_w + 6
            ay = y + block_h // 2
            parts.append(f'<path d="M {ax} {ay} L {ax + gap - 12} {ay}" stroke="#94a3b8" stroke-width="3" marker-end="url(#arrow)"/>')
    parts.insert(
        1,
        '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="7" refY="3" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L0,6 L8,3 z" fill="#94a3b8"/></marker></defs>',
    )
    parts.append('<text x="70" y="650" font-family="Arial, Helvetica, sans-serif" font-size="14" fill="#64748b">Review against the claim-source crosswalk before manuscript or journal submission use.</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def build_html(svg: str, blocks: list[dict], title: str) -> str:
    rows = "\n".join(
        f"<tr><td>{html.escape(b['title'])}</td><td>{html.escape(b['type'])}</td><td>{html.escape(b['id'])}</td><td>{html.escape(b['label'])}</td></tr>"
        for b in blocks
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <style>
    body {{ margin: 0; font-family: Arial, Helvetica, sans-serif; color: #111827; background: #f8fafc; }}
    main {{ max-width: 1280px; margin: 0 auto; padding: 24px; }}
    .canvas {{ background: white; border: 1px solid #dbe3ef; border-radius: 12px; overflow: auto; }}
    svg {{ display: block; width: 100%; height: auto; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 18px; background: white; }}
    th, td {{ border: 1px solid #dbe3ef; padding: 8px; text-align: left; vertical-align: top; font-size: 13px; }}
    th {{ background: #eef2f7; }}
    .note {{ color: #475569; font-size: 14px; line-height: 1.45; }}
  </style>
</head>
<body>
  <main>
    <div class="canvas">{svg}</div>
    <p class="note">This graphical abstract is generated from graph nodes. Verify wording, claim strength, and provenance before use in a manuscript or journal submission.</p>
    <table>
      <thead><tr><th>Block</th><th>Node type</th><th>Node ID</th><th>Visual text</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </main>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", required=True, help="Input research_graph.json")
    parser.add_argument("--out-html", required=True, help="Output browser-viewable HTML")
    parser.add_argument("--out-svg", default="", help="Optional output SVG")
    parser.add_argument("--title", default="SART Graphical Abstract", help="Graphical abstract title")
    parser.add_argument("--max-blocks", type=int, default=5, help="Maximum visual blocks")
    args = parser.parse_args()

    graph = json.loads(Path(args.graph).read_text(encoding="utf-8"))
    blocks = pick_nodes(graph, max(2, min(args.max_blocks, 6)))
    svg = build_svg(blocks, args.title)
    html_doc = build_html(svg, blocks, args.title)

    out_html = Path(args.out_html)
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_doc, encoding="utf-8")
    print(f"Wrote {out_html}")

    if args.out_svg:
        out_svg = Path(args.out_svg)
        out_svg.parent.mkdir(parents=True, exist_ok=True)
        out_svg.write_text(svg, encoding="utf-8")
        print(f"Wrote {out_svg}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
